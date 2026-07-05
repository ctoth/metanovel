"""Forward extraction pass: chapter prose -> typed ledger-ready atoms (build-plan §3).

`extract_chapter` windows a chapter into overlapping segments, runs the LLM decomposer
per segment against the frozen :class:`ExtractionResult` schema, assigns global ids, and
merges the per-segment results (deduping overlap). The adapter is dependency-injected;
this module never constructs one. A backend/validation failure surfaces as
:class:`ExtractionError` — nothing is invented (A4/A9).
"""

from __future__ import annotations

from pathlib import Path

from metanovel.adapters.base import Adapter
from metanovel.artifacts.common import EntityRef, KernelSatellite, StoryTime
from metanovel.artifacts.promises import PromiseStatus
from metanovel.artifacts.state import WorldStateLedger

from .ids import IdCounters, assign_ids, counters_from_ledger
from .models import (
    EntityUpdates,
    ExtractionError,
    ExtractionResult,
    ItemStateTransition,
)

# Windowing knobs (build-plan A10: small, stateful sections).
SEGMENT_WORDS = 1500
OVERLAP_WORDS = 200

_PROMPT_PATH = (
    Path(__file__).resolve().parents[3] / "prompts" / "extraction" / "chapter-state-extract.md"
)


# --------------------------------------------------------------------------- #
# Prompt loading
# --------------------------------------------------------------------------- #


def load_prompt(
    *,
    chapter_text: str,
    chapter_index: int,
    story_time_json: str,
    cast_hint_json: str,
) -> str:
    """Render the extraction prompt by string-replacing {{tokens}} in the template."""
    template = _PROMPT_PATH.read_text(encoding="utf-8")
    replacements = {
        "{{chapter_text}}": chapter_text,
        "{{chapter_index}}": str(chapter_index),
        "{{story_time_json}}": story_time_json,
        "{{cast_hint_json}}": cast_hint_json,
    }
    for token, value in replacements.items():
        template = template.replace(token, value)
    return template


# --------------------------------------------------------------------------- #
# Windowing
# --------------------------------------------------------------------------- #


def window_text(
    text: str, segment_words: int = SEGMENT_WORDS, overlap_words: int = OVERLAP_WORDS
) -> list[str]:
    """Split `text` into overlapping word-windows.

    Each window is `segment_words` words; consecutive windows advance by
    `segment_words - overlap_words` (the stride) so they share `overlap_words` of context.
    The final window always reaches the end of the text. Text at or below one segment
    returns a single window.
    """
    if segment_words <= 0:
        raise ValueError("segment_words must be positive")
    if not 0 <= overlap_words < segment_words:
        raise ValueError("overlap_words must be in [0, segment_words)")

    words = text.split()
    if not words:
        return []
    stride = segment_words - overlap_words
    segments: list[str] = []
    start = 0
    n = len(words)
    while start < n:
        segments.append(" ".join(words[start : start + segment_words]))
        if start + segment_words >= n:
            break
        start += stride
    return segments


# --------------------------------------------------------------------------- #
# Normalization (deterministic, this-chapter anchoring)
# --------------------------------------------------------------------------- #


def normalize_result(result: ExtractionResult, story_time: StoryTime) -> ExtractionResult:
    """Force satellite events / open promises and backfill missing story-time anchors.

    Anchoring to the chapter's `story_time` is deterministic and factual: this chapter is
    the observation point. It does not invent narrative content; it records *when* the
    atom was extracted where the LLM left the anchor unset.
    """
    new_facts = [
        f.model_copy(update={"valid_from": f.valid_from or story_time}) for f in result.new_facts
    ]

    upd = result.entity_updates
    new_entities = [
        e.model_copy(
            update={
                "first_seen": e.first_seen or story_time,
                "last_updated": story_time,
            }
        )
        for e in upd.new_entities
    ]
    transitions = [
        t.model_copy(update={"at": t.at or story_time}) for t in upd.item_state_transitions
    ]
    entity_updates = EntityUpdates(
        new_entities=new_entities, item_state_transitions=transitions
    )

    knowledge = [
        kd.model_copy(update={"as_of": kd.as_of or story_time}) for kd in result.knowledge_deltas
    ]
    affect = [a.model_copy(update={"as_of": a.as_of or story_time}) for a in result.affect_deltas]

    events = [
        e.model_copy(
            update={
                "kernel_satellite": KernelSatellite.satellite,
                "story_time": e.story_time or story_time,
            }
        )
        for e in result.event_candidates
    ]
    promises = [
        p.model_copy(update={"status": PromiseStatus.open}) for p in result.promise_candidates
    ]

    return result.model_copy(
        update={
            "new_facts": new_facts,
            "entity_updates": entity_updates,
            "knowledge_deltas": knowledge,
            "affect_deltas": affect,
            "event_candidates": events,
            "promise_candidates": promises,
        }
    )


# --------------------------------------------------------------------------- #
# Merge / dedupe
# --------------------------------------------------------------------------- #


def _norm(text: str) -> str:
    """Normalize a statement for dedupe: lowercased, whitespace-collapsed, no trailing dot.

    v0 weakness: this catches only exact/near-exact restatements (overlap duplicates), not
    paraphrases. Semantic dedupe (embeddings/NLI) is deferred — noted for the R1 experiment.
    """
    return " ".join(text.lower().split()).rstrip(".")


def _fact_key(fact) -> tuple:  # noqa: ANN001 - AtomicFact
    """Dedupe key for an atomic fact.

    When the LLM decomposed the fact into a triple, key on (subject, predicate, value,
    negated) so identical triples restated across the overlap collapse while DIFFERING
    values survive — a same-subject/same-predicate/different-value pair is a candidate
    contradiction and must reach the checker, not be silently merged. Facts without a
    predicate fall back to normalized-statement match.
    """
    if fact.predicate:
        return ("triple", fact.subject.id, fact.predicate.strip().lower(), _norm(fact.value or ""), fact.negated)
    return ("text", fact.subject.id, _norm(fact.statement))


def merge_results(results: list[ExtractionResult]) -> ExtractionResult:
    """Merge per-segment extraction results into one, deduping overlap.

    Dropped-fact ids are remapped to their surviving duplicate across all knowledge
    deltas so no `learned_fact_ids` reference dangles.
    """
    if not results:
        return ExtractionResult(chapter_summary="")
    if len(results) == 1:
        return results[0]

    fact_survivor: dict[str, str] = {}  # dropped fact_id -> kept fact_id
    facts_by_key: dict[tuple, object] = {}
    for r in results:
        for fact in r.new_facts:
            key = _fact_key(fact)
            kept = facts_by_key.get(key)
            if kept is None:
                facts_by_key[key] = fact
            else:
                fact_survivor[fact.fact_id] = kept.fact_id  # type: ignore[attr-defined]

    entities_by_id: dict[str, object] = {}
    for r in results:
        for ent in r.entity_updates.new_entities:
            existing = entities_by_id.get(ent.entity.id)
            if existing is None:
                entities_by_id[ent.entity.id] = ent
            else:
                merged_attrs = {**ent.attributes, **existing.attributes}  # type: ignore[attr-defined]
                entities_by_id[ent.entity.id] = existing.model_copy(  # type: ignore[attr-defined]
                    update={"attributes": merged_attrs}
                )

    transitions: list[ItemStateTransition] = []
    seen_trans: set[tuple] = set()
    for r in results:
        for t in r.entity_updates.item_state_transitions:
            marker = (t.entity_id, t.to_state, t.at.model_dump_json() if t.at else None)
            if marker not in seen_trans:
                seen_trans.add(marker)
                transitions.append(t)

    events_by_key: dict[str, object] = {}
    for r in results:
        for ev in r.event_candidates:
            events_by_key.setdefault(_norm(ev.summary), ev)

    promises_by_key: dict[str, object] = {}
    for r in results:
        for pr in r.promise_candidates:
            promises_by_key.setdefault(_norm(pr.latent_proposition), pr)

    # Knowledge deltas: union per character, remapping dropped fact ids to survivors.
    knowledge_by_char: dict[str, object] = {}
    for r in results:
        for kd in r.knowledge_deltas:
            remapped = [fact_survivor.get(fid, fid) for fid in kd.learned_fact_ids]
            existing = knowledge_by_char.get(kd.character.id)
            if existing is None:
                knowledge_by_char[kd.character.id] = kd.model_copy(
                    update={"learned_fact_ids": remapped}
                )
            else:
                union_ids = list(dict.fromkeys([*existing.learned_fact_ids, *remapped]))  # type: ignore[attr-defined]
                beliefs = [*existing.new_beliefs, *kd.new_beliefs]  # type: ignore[attr-defined]
                knowledge_by_char[kd.character.id] = existing.model_copy(  # type: ignore[attr-defined]
                    update={"learned_fact_ids": union_ids, "new_beliefs": beliefs}
                )

    affect_by_char: dict[str, object] = {}
    for r in results:
        for a in r.affect_deltas:
            affect_by_char[a.character.id] = a  # last wins

    summary = " ".join(r.chapter_summary.strip() for r in results if r.chapter_summary.strip())
    notes: list[str] = []
    for r in results:
        notes.extend(r.extraction_notes)

    return ExtractionResult(
        chapter_summary=summary,
        new_facts=list(facts_by_key.values()),  # type: ignore[arg-type]
        entity_updates=EntityUpdates(
            new_entities=list(entities_by_id.values()),  # type: ignore[arg-type]
            item_state_transitions=transitions,
        ),
        knowledge_deltas=list(knowledge_by_char.values()),  # type: ignore[arg-type]
        affect_deltas=list(affect_by_char.values()),  # type: ignore[arg-type]
        event_candidates=list(events_by_key.values()),  # type: ignore[arg-type]
        promise_candidates=list(promises_by_key.values()),  # type: ignore[arg-type]
        extraction_notes=notes,
    )


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #


def _cast_hint_json(cast_hint: list[EntityRef] | None) -> str:
    if not cast_hint:
        return "[]"
    return "[" + ", ".join(ref.model_dump_json() for ref in cast_hint) + "]"


def extract_chapter(
    adapter: Adapter,
    chapter_text: str,
    story_time: StoryTime,
    prior_state: WorldStateLedger | None = None,
    cast_hint: list[EntityRef] | None = None,
    *,
    timeout_s: float = 300,
) -> ExtractionResult:
    """Decompose one chapter into a merged, globally-id'd :class:`ExtractionResult`.

    Windows the chapter, runs the injected `adapter` per segment against the
    `ExtractionResult` schema, normalizes + assigns global ids per segment (counters
    continued from `prior_state`), then merges. Raises :class:`ExtractionError` on any
    adapter failure — nothing partial or invented is returned.
    """
    segments = window_text(chapter_text)
    if not segments:
        return ExtractionResult(chapter_summary="")

    counters: IdCounters = counters_from_ledger(prior_state)
    story_time_json = story_time.model_dump_json()
    cast_json = _cast_hint_json(cast_hint)

    per_segment: list[ExtractionResult] = []
    for index, segment in enumerate(segments):
        prompt = load_prompt(
            chapter_text=segment,
            chapter_index=story_time.chapter_index,
            story_time_json=story_time_json,
            cast_hint_json=cast_json,
        )
        outcome = adapter.run(prompt, schema=ExtractionResult, timeout_s=timeout_s)
        if outcome.error is not None or outcome.parsed is None:
            raise ExtractionError(
                f"extraction failed on segment {index + 1}/{len(segments)} "
                f"(chapter {story_time.chapter_index}): {outcome.error or 'no parsed result'}"
            )
        result = outcome.parsed
        if not isinstance(result, ExtractionResult):  # pragma: no cover - schema guarantees type
            raise ExtractionError(
                f"adapter returned {type(result).__name__}, expected ExtractionResult"
            )
        result = normalize_result(result, story_time)
        result = assign_ids(result, counters)
        per_segment.append(result)

    return merge_results(per_segment)
