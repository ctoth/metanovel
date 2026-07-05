"""Tests for the forward extraction pass (src/metanovel/extraction).

Unit tests drive `extract_chapter` and its helpers with a scripted FakeAdapter (no real
LLM): windowing math + overlap, id continuation, assign purity, merge/dedupe with
reference remapping, ledger-apply purity, and malformed-output surfacing. One live
integration test (marked `integration`) runs the pass through ClaudeAdapter on a real
Thrawn chapter and prints a sample for the human reviewer.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from metanovel.adapters.base import AdapterResult
from metanovel.artifacts.common import (
    DiscourseSpan,
    EntityKind,
    EntityRef,
    KernelSatellite,
    StoryTime,
)
from metanovel.artifacts.control import CausalEvent
from metanovel.artifacts.promises import Promise, PromiseStatus
from metanovel.artifacts.state import (
    AtomicFact,
    CharacterAffect,
    EntityRecord,
    ItemState,
    PreOrPost,
    WorldStateLedger,
)
from metanovel.extraction import (
    EntityUpdates,
    ExtractionError,
    ExtractionResult,
    ItemStateTransition,
    KnowledgeDelta,
    apply,
    assign_ids,
    counters_from_ledger,
    extract_chapter,
    merge_results,
    normalize_result,
    window_text,
)


# --------------------------------------------------------------------------- #
# Fakes and builders
# --------------------------------------------------------------------------- #


class FakeAdapter:
    """Scripted stand-in for `Adapter`: each `run` pops the next prepared AdapterResult."""

    def __init__(self, results: list[AdapterResult]) -> None:
        self._results = list(results)
        self.prompts: list[str] = []

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):  # noqa: ANN001
        self.prompts.append(prompt)
        return self._results.pop(0)


def _ok(parsed: ExtractionResult) -> AdapterResult:
    return AdapterResult(
        backend="fake",
        session_id="fake-session",
        text=parsed.model_dump_json(),
        parsed=parsed,
        started_at=0.0,
        finished_at=0.0,
        duration_s=0.0,
        error=None,
        malformed_retries=0,
    )


def _err(message: str) -> AdapterResult:
    return AdapterResult(
        backend="fake",
        session_id="fake-session",
        text="not json",
        parsed=None,
        started_at=0.0,
        finished_at=0.0,
        duration_s=0.0,
        error=message,
        malformed_retries=1,
    )


def _fact(
    fact_id: str,
    subject_id: str,
    statement: str,
    *,
    predicate: str | None = None,
    value: str | None = None,
    negated: bool = False,
) -> AtomicFact:
    return AtomicFact(
        fact_id=fact_id,
        statement=statement,
        subject=EntityRef(id=subject_id, kind=EntityKind.character),
        pre_or_post=PreOrPost.post,
        predicate=predicate,
        value=value,
        negated=negated,
    )


def _words(n: int) -> str:
    return " ".join(f"w{i}" for i in range(n))


# --------------------------------------------------------------------------- #
# Windowing
# --------------------------------------------------------------------------- #


def test_window_empty_text() -> None:
    assert window_text("") == []


def test_window_single_segment_at_or_below_size() -> None:
    assert len(window_text(_words(1500))) == 1
    assert len(window_text(_words(800))) == 1


def test_window_two_segments_and_overlap() -> None:
    segs = window_text(_words(1600))
    assert len(segs) == 2
    # stride = 1500 - 200 = 1300; segment 2 starts at word 1300.
    assert segs[1].split()[0] == "w1300"
    # The 200-word overlap: tail of segment 1 == head of segment 2.
    tail = segs[0].split()[-200:]
    head = segs[1].split()[:200]
    assert tail == head
    # Last segment reaches the end.
    assert segs[-1].split()[-1] == "w1599"


def test_window_three_segments() -> None:
    # 2801 words: starts at 0, 1300, 2600 -> 3 segments.
    assert len(window_text(_words(2801))) == 3


def test_window_small_custom_knobs() -> None:
    # 25 words, size 10, overlap 3 -> stride 7 -> starts 0,7,14,21 -> 4 segments.
    segs = window_text(_words(25), segment_words=10, overlap_words=3)
    assert len(segs) == 4
    assert segs[0].split()[-3:] == segs[1].split()[:3]  # 3-word overlap
    assert segs[-1].split()[-1] == "w24"


def test_window_rejects_bad_knobs() -> None:
    with pytest.raises(ValueError):
        window_text("a b c", segment_words=5, overlap_words=5)
    with pytest.raises(ValueError):
        window_text("a b c", segment_words=0)


# --------------------------------------------------------------------------- #
# Id assignment / continuation
# --------------------------------------------------------------------------- #


def _prior_with_facts(*fact_ids: str) -> WorldStateLedger:
    return WorldStateLedger(
        facts=[_fact(fid, "chr_a", f"statement {fid}") for fid in fact_ids]
    )


def test_counters_from_ledger_reads_fact_max() -> None:
    prior = _prior_with_facts("fact_0001", "fact_0003", "fact_0002")
    counters = counters_from_ledger(prior)
    assert counters.fact == 3
    assert counters.event == 0 and counters.promise == 0


def test_counters_from_none() -> None:
    assert counters_from_ledger(None).fact == 0


def test_assign_ids_continues_and_remaps() -> None:
    result = ExtractionResult(
        chapter_summary="s",
        new_facts=[_fact("f1", "chr_a", "one"), _fact("f2", "chr_b", "two")],
        event_candidates=[
            CausalEvent(id="e1", summary="ev", kernel_satellite=KernelSatellite.satellite)
        ],
        promise_candidates=[
            Promise(
                promise_id="p1",
                setup_span=DiscourseSpan(chapter=1),
                latent_proposition="lp",
                trigger_condition="tc",
            )
        ],
        knowledge_deltas=[
            KnowledgeDelta(
                character=EntityRef(id="chr_a"),
                learned_fact_ids=["f1", "fact_0002"],  # local + prior-ledger ref
            )
        ],
    )
    counters = counters_from_ledger(_prior_with_facts("fact_0001", "fact_0002", "fact_0003"))
    out = assign_ids(result, counters)

    assert [f.fact_id for f in out.new_facts] == ["fact_0004", "fact_0005"]
    assert out.event_candidates[0].id == "evt_0001"
    assert out.promise_candidates[0].promise_id == "prm_0001"
    # f1 remapped to its new global id; the prior-ledger ref passes through untouched.
    assert out.knowledge_deltas[0].learned_fact_ids == ["fact_0004", "fact_0002"]
    assert (counters.fact, counters.event, counters.promise) == (5, 1, 1)


def test_assign_ids_is_pure_on_input() -> None:
    result = ExtractionResult(chapter_summary="s", new_facts=[_fact("f1", "chr_a", "one")])
    assign_ids(result, counters_from_ledger(None))
    assert result.new_facts[0].fact_id == "f1"  # input untouched


# --------------------------------------------------------------------------- #
# Normalization
# --------------------------------------------------------------------------- #


def test_normalize_forces_satellite_open_and_backfills_time() -> None:
    st = StoryTime(chapter_index=7)
    result = ExtractionResult(
        chapter_summary="s",
        new_facts=[_fact("f1", "chr_a", "one")],
        entity_updates=EntityUpdates(
            new_entities=[EntityRecord(entity=EntityRef(id="chr_a"))],
            item_state_transitions=[
                ItemStateTransition(entity_id="obj_x", to_state=ItemState.destroyed)
            ],
        ),
        affect_deltas=[CharacterAffect(character=EntityRef(id="chr_a"))],
        event_candidates=[
            CausalEvent(id="e1", summary="ev", kernel_satellite=KernelSatellite.kernel)
        ],
        promise_candidates=[
            Promise(
                promise_id="p1",
                setup_span=DiscourseSpan(chapter=7),
                latent_proposition="lp",
                trigger_condition="tc",
                status=PromiseStatus.triggered,
            )
        ],
    )
    out = normalize_result(result, st)
    assert out.event_candidates[0].kernel_satellite == KernelSatellite.satellite
    assert out.event_candidates[0].story_time == st
    assert out.promise_candidates[0].status == PromiseStatus.open
    assert out.new_facts[0].valid_from == st
    assert out.entity_updates.new_entities[0].first_seen == st
    assert out.entity_updates.item_state_transitions[0].at == st
    assert out.affect_deltas[0].as_of == st


# --------------------------------------------------------------------------- #
# Merge / dedupe
# --------------------------------------------------------------------------- #


def test_merge_dedupes_facts_and_remaps_knowledge_refs() -> None:
    r1 = ExtractionResult(
        chapter_summary="First half.",
        new_facts=[_fact("fact_0001", "chr_pell", "Pellaeon is captain of the Chimaera")],
        event_candidates=[
            CausalEvent(id="evt_0001", summary="Scouts arrive", kernel_satellite=KernelSatellite.satellite)
        ],
    )
    r2 = ExtractionResult(
        chapter_summary="Second half.",
        # Same fact, different casing/punctuation and a fresh global id -> should dedupe.
        new_facts=[_fact("fact_0002", "chr_pell", "pellaeon is captain of the chimaera.")],
        event_candidates=[
            CausalEvent(id="evt_0002", summary="scouts arrive", kernel_satellite=KernelSatellite.satellite)
        ],
        knowledge_deltas=[
            KnowledgeDelta(character=EntityRef(id="chr_thrawn"), learned_fact_ids=["fact_0002"])
        ],
    )
    merged = merge_results([r1, r2])

    assert len(merged.new_facts) == 1
    assert merged.new_facts[0].fact_id == "fact_0001"
    assert len(merged.event_candidates) == 1
    # The dropped duplicate's id was remapped to the survivor.
    assert merged.knowledge_deltas[0].learned_fact_ids == ["fact_0001"]
    assert merged.chapter_summary == "First half. Second half."


def test_merge_dedupes_identical_triples() -> None:
    r1 = ExtractionResult(
        chapter_summary="a",
        new_facts=[
            _fact("fact_0001", "chr_pell", "Pellaeon is aboard the Chimaera",
                  predicate="aboard", value="Chimaera")
        ],
    )
    r2 = ExtractionResult(
        chapter_summary="b",
        new_facts=[
            # Different prose, SAME triple -> dedupe.
            _fact("fact_0002", "chr_pell", "Captain Pellaeon stands aboard his ship, the Chimaera.",
                  predicate="aboard", value="Chimaera")
        ],
    )
    merged = merge_results([r1, r2])
    assert len(merged.new_facts) == 1
    assert merged.new_facts[0].fact_id == "fact_0001"


def test_merge_keeps_conflicting_same_predicate_values() -> None:
    # Same subject + predicate, DIFFERENT value: a candidate contradiction that must
    # survive merge so the checker can see both sides.
    r1 = ExtractionResult(
        chapter_summary="a",
        new_facts=[_fact("fact_0001", "chr_pell", "aboard Chimaera", predicate="aboard", value="Chimaera")],
    )
    r2 = ExtractionResult(
        chapter_summary="b",
        new_facts=[_fact("fact_0002", "chr_pell", "aboard Judicator", predicate="aboard", value="Judicator")],
    )
    merged = merge_results([r1, r2])
    assert len(merged.new_facts) == 2
    assert {f.value for f in merged.new_facts} == {"Chimaera", "Judicator"}


def test_merge_unions_entity_attributes() -> None:
    r1 = ExtractionResult(
        chapter_summary="a",
        entity_updates=EntityUpdates(
            new_entities=[
                EntityRecord(entity=EntityRef(id="chr_pell"), attributes={"rank": "captain"})
            ]
        ),
    )
    r2 = ExtractionResult(
        chapter_summary="b",
        entity_updates=EntityUpdates(
            new_entities=[
                EntityRecord(entity=EntityRef(id="chr_pell"), attributes={"ship": "Chimaera"})
            ]
        ),
    )
    merged = merge_results([r1, r2])
    assert len(merged.entity_updates.new_entities) == 1
    assert merged.entity_updates.new_entities[0].attributes == {
        "rank": "captain",
        "ship": "Chimaera",
    }


def test_merge_single_result_is_identity() -> None:
    r = ExtractionResult(chapter_summary="only")
    assert merge_results([r]) is r


# --------------------------------------------------------------------------- #
# Ledger apply (purity)
# --------------------------------------------------------------------------- #


def test_apply_is_pure_and_folds_state() -> None:
    prior = WorldStateLedger(
        entities=[
            EntityRecord(
                entity=EntityRef(id="obj_saber", kind=EntityKind.object),
                item_state=ItemState.active,
            )
        ],
        facts=[_fact("fact_0001", "chr_a", "existing fact")],
    )
    result = ExtractionResult(
        chapter_summary="s",
        new_facts=[_fact("fact_0002", "chr_a", "new fact")],
        entity_updates=EntityUpdates(
            new_entities=[EntityRecord(entity=EntityRef(id="chr_b"))],
            item_state_transitions=[
                ItemStateTransition(entity_id="obj_saber", to_state=ItemState.destroyed)
            ],
        ),
        knowledge_deltas=[
            KnowledgeDelta(character=EntityRef(id="chr_a"), learned_fact_ids=["fact_0002"])
        ],
        affect_deltas=[CharacterAffect(character=EntityRef(id="chr_a"), valence=-0.5)],
    )
    updated = apply(prior, result)

    # Folded correctly.
    assert len(updated.facts) == 2
    saber = next(e for e in updated.entities if e.entity.id == "obj_saber")
    assert saber.item_state == ItemState.destroyed
    assert any(e.entity.id == "chr_b" for e in updated.entities)
    assert updated.character_knowledge[0].known_fact_ids == ["fact_0002"]
    assert updated.character_affect[0].valence == -0.5

    # Prior is untouched (purity).
    assert len(prior.facts) == 1
    prior_saber = next(e for e in prior.entities if e.entity.id == "obj_saber")
    assert prior_saber.item_state == ItemState.active
    assert prior.character_knowledge == []


def test_apply_stubs_unknown_item_transition() -> None:
    prior = WorldStateLedger()
    result = ExtractionResult(
        chapter_summary="s",
        entity_updates=EntityUpdates(
            item_state_transitions=[
                ItemStateTransition(entity_id="obj_ghost", to_state=ItemState.lost)
            ]
        ),
    )
    updated = apply(prior, result)
    stub = next(e for e in updated.entities if e.entity.id == "obj_ghost")
    assert stub.item_state == ItemState.lost
    assert stub.entity.kind == EntityKind.object


# --------------------------------------------------------------------------- #
# extract_chapter (windowing + merge + fail-loud), scripted
# --------------------------------------------------------------------------- #


def test_extract_chapter_windows_merges_and_continues_ids() -> None:
    # Both segments extract the SAME fact (chr_a, "A is present") to exercise cross-segment
    # dedupe, each with its own local id.
    seg_result = lambda: ExtractionResult(  # noqa: E731
        chapter_summary="Half.",
        new_facts=[_fact("f1", "chr_a", "A is present")],
    )
    adapter = FakeAdapter([_ok(seg_result()), _ok(seg_result())])
    prior = _prior_with_facts("fact_0001", "fact_0002")  # counter continues from 2

    out = extract_chapter(
        adapter,
        chapter_text=_words(1600),  # -> 2 segments
        story_time=StoryTime(chapter_index=3),
        prior_state=prior,
    )

    assert len(adapter.prompts) == 2  # windowed into 2 segments
    # Per-segment ids continued from prior (fact_0003, fact_0004) then deduped to one.
    assert len(out.new_facts) == 1
    assert out.new_facts[0].fact_id in {"fact_0003", "fact_0004"}
    assert out.new_facts[0].valid_from == StoryTime(chapter_index=3)


def test_extract_chapter_raises_on_adapter_error() -> None:
    adapter = FakeAdapter([_err("timeout after 300s")])
    with pytest.raises(ExtractionError) as excinfo:
        extract_chapter(
            adapter,
            chapter_text=_words(50),
            story_time=StoryTime(chapter_index=1),
        )
    assert "timeout" in str(excinfo.value)


def test_extract_chapter_empty_text_returns_empty() -> None:
    adapter = FakeAdapter([])
    out = extract_chapter(adapter, chapter_text="   ", story_time=StoryTime(chapter_index=1))
    assert out.new_facts == []
    assert adapter.prompts == []  # no segments -> no calls


# --------------------------------------------------------------------------- #
# Live integration
# --------------------------------------------------------------------------- #

_CHAPTER = (
    Path(__file__).resolve().parents[1]
    / "thrawn_markdown"
    / "heir-to-the-empire"
    / "004-chapter-1.md"
)


def _strip_header(markdown: str) -> str:
    """Drop the leading title + metadata bullet block, keeping the chapter body."""
    lines = markdown.splitlines()
    body: list[str] = []
    started = False
    for line in lines:
        if not started:
            if line.startswith("#") or line.startswith("- ") or not line.strip():
                continue
            started = True
        body.append(line)
    return "\n".join(body).strip()


@pytest.mark.integration
@pytest.mark.slow
def test_extract_chapter_live_thrawn() -> None:
    from metanovel.adapters import ClaudeAdapter

    chapter_text = _strip_header(_CHAPTER.read_text(encoding="utf-8"))
    assert chapter_text, "chapter body should be non-empty after header strip"

    adapter = ClaudeAdapter(working_dir=str(_CHAPTER.parents[2]), allowed_tools=[])
    try:
        result = extract_chapter(
            adapter,
            chapter_text=chapter_text,
            story_time=StoryTime(chapter_index=1),
            timeout_s=600,
        )
    finally:
        adapter.close()

    n_facts = len(result.new_facts)
    n_entities = len(result.entity_updates.new_entities)
    n_events = len(result.event_candidates)
    n_promises = len(result.promise_candidates)
    n_triples = sum(1 for f in result.new_facts if f.predicate)
    fill_rate = (n_triples / n_facts) if n_facts else 0.0

    print("\n=== LIVE EXTRACTION: Heir to the Empire, Chapter 1 ===")
    print(f"chapter_summary: {result.chapter_summary}")
    print(
        f"counts: facts={n_facts} entities={n_entities} events={n_events} "
        f"promises={n_promises} notes={len(result.extraction_notes)}"
    )
    print(f"triple fill rate: {n_triples}/{n_facts} = {fill_rate:.0%} (gates R1)")
    for i, fact in enumerate(result.new_facts[:3]):
        triple = (
            f"  <{fact.predicate}={fact.value}{' NEG' if fact.negated else ''}>"
            if fact.predicate
            else "  <no triple>"
        )
        print(
            f"  fact[{i}] ({fact.pre_or_post.value}) "
            f"[{fact.fact_id} / {fact.subject.id}]: {fact.statement}{triple}"
        )
    for i, ent in enumerate(result.entity_updates.new_entities[:5]):
        print(f"  entity[{i}] {ent.entity.id} ({ent.entity.kind.value}): {ent.entity.name}")

    assert n_facts > 0, "expected at least one atomic fact from a real chapter"
    assert n_entities > 0, "expected at least one entity from a real chapter"
    # Global ids were assigned.
    assert all(f.fact_id.startswith("fact_") for f in result.new_facts)
