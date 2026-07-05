"""Assemble the drafting context bundle (build-plan §3, A2, A10).

A10's Gurung bundle: the scene writer is conditioned on *selections* from the typed
artifacts, never on the whole book. This module renders those selections into one text
block and — because prompts have a finite budget — trims it to a word budget by salience.

Salience order (build-plan task spec: "cited facts first, then bundle extras"): the
scene instruction and its discourse plan are load-bearing and never trimmed; the cited
ledger facts and active promises are the A4 grounding and are trimmed last; the Gurung
"extras" (prior-chapter summaries, previous-scene text, dossier/act framing, style bible)
are trimmed first when the bundle overflows. Trimming truncates a section's tail and
leaves a visible marker rather than silently dropping content, so a trimmed bundle is
diagnosable in the run directory.

The bundle carries the dynamic *context*; the static craft directives and the discourse
parameters live in the scene-draft prompt template itself (see prompts/drafting/).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from metanovel.artifacts.control import ActLandmark, ChapterPlan, PremiseDossier
from metanovel.artifacts.discourse import StyleBible
from metanovel.artifacts.generation import ScenePacket
from metanovel.artifacts.promises import PromiseLedger, PromiseStatus
from metanovel.artifacts.state import WorldStateLedger

# Higher priority = kept longer when trimming. The scene instruction/discourse plan are
# injected via the prompt template (not here); within the bundle the cited state is the
# most load-bearing content and the Gurung framing extras are the most disposable.
_PRIORITY_STATE_FACTS = 90
_PRIORITY_ACTIVE_PROMISES = 85
_PRIORITY_STYLE = 60
_PRIORITY_STORY = 50
_PRIORITY_ACT_CHAPTER = 45
_PRIORITY_PRIOR_SUMMARIES = 30
_PRIORITY_PREVIOUS_SCENE = 20


def _word_count(text: str) -> int:
    return len(text.split())


@dataclass
class BundleSection:
    """One titled block of the context bundle.

    `trimmable=False` sections are never shortened; among trimmable sections the lowest
    `priority` is truncated first.
    """

    name: str
    body: str
    priority: int
    trimmable: bool = True

    def render(self) -> str:
        return f"## {self.name}\n{self.body}".strip()

    def word_count(self) -> int:
        return _word_count(self.body)


@dataclass
class ContextBundle:
    """The assembled, budget-aware drafting context.

    `sections` are stored in salience (priority) order for trimming; `render()` emits them
    in a stable reading order. `word_budget` is a soft ceiling on the rendered body words
    (a word-count proxy for tokens — build-plan §5: "token-budget aware (word-count
    proxy)").
    """

    sections: list[BundleSection] = field(default_factory=list)
    word_budget: int | None = None

    def word_count(self) -> int:
        return sum(s.word_count() for s in self.sections)

    def render(self) -> str:
        kept = [s for s in self.sections if s.body.strip()]
        # Stable reading order: most load-bearing first (matches salience order).
        kept.sort(key=lambda s: -s.priority)
        return "\n\n".join(s.render() for s in kept)


def _truncate_words(text: str, keep: int) -> str:
    """Keep the first `keep` words of `text`, appending a visible trim marker."""
    words = text.split()
    if keep <= 0:
        dropped = len(words)
        return f"[... {dropped} words trimmed for budget ...]"
    if len(words) <= keep:
        return text
    dropped = len(words) - keep
    return " ".join(words[:keep]) + f" [... {dropped} words trimmed for budget ...]"


def trim_to_budget(sections: list[BundleSection], word_budget: int) -> list[BundleSection]:
    """Return sections trimmed so their combined body is <= `word_budget` words.

    Truncates the lowest-priority trimmable sections first, tail-first; only ever touches
    a higher-priority section once every lower-priority trimmable section is fully spent.
    Non-trimmable sections are preserved whole even if that overshoots the budget (the
    scene must still be writable). Deterministic.
    """
    total = sum(s.word_count() for s in sections)
    if total <= word_budget:
        return sections

    overage = total - word_budget
    # Non-trimmable words are a fixed floor; trimmable sections absorb the overage,
    # lowest priority first.
    trimmable = sorted(
        [s for s in sections if s.trimmable],
        key=lambda s: s.priority,
    )
    reductions: dict[int, int] = {}  # id(section) -> new keep-count
    for section in trimmable:
        if overage <= 0:
            break
        wc = section.word_count()
        cut = min(wc, overage)
        reductions[id(section)] = wc - cut
        overage -= cut

    out: list[BundleSection] = []
    for section in sections:
        if id(section) in reductions:
            keep = reductions[id(section)]
            out.append(
                BundleSection(
                    name=section.name,
                    body=_truncate_words(section.body, keep),
                    priority=section.priority,
                    trimmable=section.trimmable,
                )
            )
        else:
            out.append(section)
    return out


def _expand_cited_facts(packet: ScenePacket, ledger: WorldStateLedger | None) -> str:
    """Expand the packet's `state_citations` (fact ids) to their ledger statements (A4).

    The packet cites facts by id; the writer needs the statements. Unknown ids are listed
    verbatim so a broken citation is visible rather than silently dropped.
    """
    if not packet.state_citations:
        return "(no cited facts)"
    by_id = {f.fact_id: f for f in (ledger.facts if ledger else [])}
    lines: list[str] = []
    for fid in packet.state_citations:
        fact = by_id.get(fid)
        if fact is None:
            lines.append(f"- [{fid}] (not found in ledger)")
        else:
            lines.append(f"- {fact.statement}")
    return "\n".join(lines)


def _active_promises_text(packet: ScenePacket, promises: PromiseLedger | None) -> str:
    """Render the packet's active promises with pay-early flags (build-plan §5).

    Open promises carry DO-NOT-PAY-EARLY (the premature-payoff guard, A1); triggered ones
    are ELIGIBLE. Promise ids the ledger does not know are surfaced, not hidden.
    """
    if not packet.active_promise_ids:
        return "(no active promises)"
    by_id = {p.promise_id: p for p in (promises.promises if promises else [])}
    lines: list[str] = []
    for pid in packet.active_promise_ids:
        promise = by_id.get(pid)
        if promise is None:
            lines.append(f"- [{pid}] (not found in promise ledger)")
            continue
        if promise.status == PromiseStatus.triggered:
            flag = "ELIGIBLE (may be paid off)"
        else:
            flag = "DO-NOT-PAY-EARLY"
        lines.append(f"- {flag}: {promise.latent_proposition} "
                     f"(trigger: {promise.trigger_condition})")
    return "\n".join(lines)


def _dossier_text(dossier: PremiseDossier | None) -> str:
    if dossier is None:
        return ""
    parts = [f"Premise: {dossier.premise}"]
    if dossier.genre:
        parts.append(f"Genre: {dossier.genre}")
    if dossier.themes:
        parts.append("Themes: " + ", ".join(dossier.themes))
    if dossier.setting_constraints:
        parts.append("Setting constraints:\n" + "\n".join(f"- {c}" for c in dossier.setting_constraints))
    if dossier.domain_rules:
        parts.append("Domain rules:\n" + "\n".join(f"- {r.statement}" for r in dossier.domain_rules))
    return "\n".join(parts)


def _act_chapter_text(chapter_plan: ChapterPlan | None, landmark: ActLandmark | None) -> str:
    parts: list[str] = []
    if landmark is not None:
        if landmark.dramatic_function:
            parts.append(f"Act function: {landmark.dramatic_function}")
        if landmark.entering_tensions:
            parts.append("Act tensions:\n" + "\n".join(f"- {t}" for t in landmark.entering_tensions))
    if chapter_plan is not None:
        parts.append(f"Chapter objective: {chapter_plan.objective}")
        if chapter_plan.entering_tensions:
            parts.append("Chapter tensions:\n" + "\n".join(f"- {t}" for t in chapter_plan.entering_tensions))
    return "\n".join(parts)


def _style_text(style: StyleBible | None) -> str:
    if style is None:
        return ""
    lines: list[str] = []
    for card in style.feature_cards:
        val = f": {card.target_value}" if card.target_value else ""
        contrast = f" (vs default: {card.contrast_note})" if card.contrast_note else ""
        lines.append(f"- {card.feature}{val}{contrast}")
    for pair in style.claim_evidence_sheet:
        lines.append(f"- [{pair.dimension.value}] {pair.claim} — e.g. {pair.evidence}")
    for voice in style.voice_cards:
        lines.append(f"- Voice ({voice.pov}): {voice.description}")
    return "\n".join(lines)


def build_context_bundle(
    *,
    packet: ScenePacket,
    dossier: PremiseDossier | None = None,
    landmark: ActLandmark | None = None,
    chapter_plan: ChapterPlan | None = None,
    ledger: WorldStateLedger | None = None,
    promises: PromiseLedger | None = None,
    style_bible: StyleBible | None = None,
    prior_chapter_summaries: list[str] | None = None,
    previous_scene_text: str | None = None,
    word_budget: int | None = None,
) -> ContextBundle:
    """Assemble the drafting context bundle from the typed artifacts, trimmed to budget.

    Cited facts and active promises (the A4 grounding) survive trimming; the Gurung
    framing extras (prior-chapter summaries, previous-scene text, act/chapter framing,
    style bible) are trimmed first. The scene instruction and discourse plan are NOT part
    of the bundle — they are injected directly into the prompt template.
    """
    raw: list[BundleSection] = [
        BundleSection(
            "Established facts (do not contradict)",
            _expand_cited_facts(packet, ledger),
            _PRIORITY_STATE_FACTS,
            trimmable=False,
        ),
        BundleSection(
            "Open promises",
            _active_promises_text(packet, promises),
            _PRIORITY_ACTIVE_PROMISES,
            trimmable=False,
        ),
    ]
    style_body = _style_text(style_bible)
    if style_body:
        raw.append(BundleSection("Style bible", style_body, _PRIORITY_STYLE))
    dossier_body = _dossier_text(dossier)
    if dossier_body:
        raw.append(BundleSection("Story", dossier_body, _PRIORITY_STORY))
    act_body = _act_chapter_text(chapter_plan, landmark)
    if act_body:
        raw.append(BundleSection("Act / chapter", act_body, _PRIORITY_ACT_CHAPTER))
    if prior_chapter_summaries:
        raw.append(
            BundleSection(
                "Story so far (prior chapters)",
                "\n".join(f"- {s}" for s in prior_chapter_summaries),
                _PRIORITY_PRIOR_SUMMARIES,
            )
        )
    if previous_scene_text:
        raw.append(
            BundleSection(
                "Previous scene (immediately before this one)",
                previous_scene_text,
                _PRIORITY_PREVIOUS_SCENE,
            )
        )

    sections = raw if word_budget is None else trim_to_budget(raw, word_budget)
    return ContextBundle(sections=sections, word_budget=word_budget)
