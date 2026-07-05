"""Drive one chapter's scenes serially through draft -> critique, then gate (build-plan §3).

Serial section writing beats parallel by ~6% coherence (A10). Each scene is drafted
(candidates + rerank), revised (bounded located-defect loop), and its chosen text becomes
the "previous scene" context for the next — the running-state conditioning of A10. The
scenes are concatenated and the whole chapter faces a gate:

  * BooookScore error-free proportion >= a configurable threshold (Layer B); and
  * the symbolic state checks (checks.check_all) over the chapter's extracted state.

On gate failure `draft_chapter` returns ``accepted=False`` with the gate evidence — it
does NOT silently retry (the caller decides what to do; build-plan §3). Criteria that
could not be evaluated (e.g. no judge adapter, no story-time for extraction) are recorded
in the evidence rather than silently treated as passes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from metanovel.adapters.base import Adapter
from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.control import ActLandmark, ChapterPlan, PremiseDossier
from metanovel.artifacts.discourse import PlanForNarrating, StyleBible
from metanovel.artifacts.generation import ScenePacket
from metanovel.artifacts.promises import PromiseLedger
from metanovel.artifacts.state import WorldStateLedger
from metanovel.checks.findings import CheckFinding
from metanovel.checks.findings import Severity as CheckSeverity
from metanovel.checks.runner import CheckConfig, check_all
from metanovel.evals.echo import EchoIndex, echo_score
from metanovel.evals.findings import Severity as LayerASeverity
from metanovel.evals.judges.booookscore_pass import booookscore_pass
from metanovel.evals.judges.protocols import ChapterGateReport
from metanovel.extraction import apply, extract_chapter

from .context_bundle import build_context_bundle
from .critique_loop import CritiqueLoopResult, run_critique_loop
from .scene_draft import DraftResult, RerankWeights, draft_scene

_DEFAULT_SCENE_WORDS = 1000


@dataclass
class DraftingConfig:
    """Run parameters for chapter drafting (A11: process is configuration)."""

    n_candidates: int = 4
    max_critique_rounds: int = 2
    cheap_mode: bool = True
    register_floor: LayerASeverity = LayerASeverity.medium
    gate_error_free_threshold: float = 0.8
    context_word_budget: int | None = None
    weights: RerankWeights = field(default_factory=RerankWeights)
    # Advisory cross-chapter echo threshold (A5). echo_score above this raises a gate
    # WARNING (not a hard fail). Default 0.10 sits just below the Phase 4 novella's worst
    # chapter (ch5 = 0.102 against ch1-4); ch2-4 (0.048-0.074) stay quiet.
    echo_warn_threshold: float = 0.10


@dataclass
class SceneOutcome:
    """One scene's full record: the drafted candidate set, the critique loop, chosen text."""

    scene_id: str
    draft: DraftResult
    critique: CritiqueLoopResult
    word_budget: int

    @property
    def text(self) -> str:
        return self.critique.best_text


@dataclass
class ChapterResult:
    """One chapter's assembled text plus its gate verdict and full artifact trail."""

    chapter_id: str
    text: str
    scenes: list[SceneOutcome]
    accepted: bool
    gate_evidence: list[str] = field(default_factory=list)
    gate_report: ChapterGateReport | None = None
    error_free_proportion: float | None = None
    check_findings: list[CheckFinding] = field(default_factory=list)


def _scene_word_budget(chapter_plan: ChapterPlan, n_scenes: int) -> int:
    total = chapter_plan.word_budget or (n_scenes * _DEFAULT_SCENE_WORDS)
    return max(1, total // max(1, n_scenes))


def draft_chapter(
    draft_adapter: Adapter,
    *,
    chapter_plan: ChapterPlan,
    packets: list[ScenePacket],
    narrating: list[PlanForNarrating],
    judge_adapter: Adapter | None = None,
    dossier: PremiseDossier | None = None,
    landmark: ActLandmark | None = None,
    ledger: WorldStateLedger | None = None,
    promises: PromiseLedger | None = None,
    style_bible: StyleBible | None = None,
    prior_chapter_summaries: list[str] | None = None,
    extract_adapter: Adapter | None = None,
    story_time: StoryTime | None = None,
    check_config: CheckConfig | None = None,
    config: DraftingConfig | None = None,
    echo_index: EchoIndex | None = None,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> ChapterResult:
    """Draft one chapter scene-by-scene, then gate the assembled chapter.

    `packets[i]` and `narrating[i]` are aligned by scene (as produced by the scene-packet
    stage). Returns a :class:`ChapterResult`; on gate failure `accepted` is False and the
    reasons are in `gate_evidence` (no silent retry).
    """
    if len(packets) != len(narrating):
        raise ValueError(
            f"packets ({len(packets)}) and narrating ({len(narrating)}) must align by scene"
        )
    if not packets:
        raise ValueError("draft_chapter needs at least one scene packet")

    cfg = config or DraftingConfig()
    forbidden = (
        dossier.quality_profile.forbidden_failure_modes
        if dossier and dossier.quality_profile
        else []
    )
    per_scene_words = _scene_word_budget(chapter_plan, len(packets))

    scenes: list[SceneOutcome] = []
    previous_scene_text: str | None = None
    for packet, plan in zip(packets, narrating):
        bundle = build_context_bundle(
            packet=packet,
            dossier=dossier,
            landmark=landmark,
            chapter_plan=chapter_plan,
            ledger=ledger,
            promises=promises,
            style_bible=style_bible,
            prior_chapter_summaries=prior_chapter_summaries,
            previous_scene_text=previous_scene_text,
            word_budget=cfg.context_word_budget,
        )
        draft = draft_scene(
            draft_adapter,
            packet=packet,
            plan=plan,
            bundle=bundle,
            word_budget=per_scene_words,
            n_candidates=cfg.n_candidates,
            forbidden_failure_modes=forbidden,
            weights=cfg.weights,
            echo_index=echo_index,
            timeout_s=timeout_s,
            timestamp=timestamp,
            model=model,
        )
        critique = run_critique_loop(
            draft_adapter,
            initial_text=draft.chosen_text,
            packet=packet,
            plan=plan,
            word_budget=per_scene_words,
            judge_adapter=judge_adapter,
            chapter_plan=chapter_plan,
            max_rounds=cfg.max_critique_rounds,
            cheap_mode=cfg.cheap_mode,
            register_floor=cfg.register_floor,
            weights=cfg.weights,
            extract_adapter=extract_adapter,
            ledger=ledger,
            story_time=story_time,
            check_config=check_config,
            timeout_s=timeout_s,
        )
        outcome = SceneOutcome(
            scene_id=packet.scene_id, draft=draft, critique=critique, word_budget=per_scene_words
        )
        scenes.append(outcome)
        previous_scene_text = outcome.text

    chapter_text = "\n\n".join(s.text for s in scenes)

    accepted = True
    evidence: list[str] = []
    gate_report: ChapterGateReport | None = None
    efp: float | None = None
    check_findings: list[CheckFinding] = []

    # BooookScore coherence gate (Layer B).
    if judge_adapter is not None:
        gate_report = booookscore_pass(chapter_text, judge_adapter, timeout_s=timeout_s)
        efp = gate_report.error_free_proportion
        if efp < cfg.gate_error_free_threshold:
            accepted = False
            evidence.append(
                f"BooookScore error-free proportion {efp:.3f} < threshold "
                f"{cfg.gate_error_free_threshold:.3f}; error counts: {gate_report.error_counts()}"
            )
        else:
            evidence.append(f"BooookScore error-free proportion {efp:.3f} OK")
    else:
        evidence.append("BooookScore gate not evaluated (no judge adapter)")

    # Symbolic state gate (checks.check_all over extracted chapter state).
    state_adapter = extract_adapter or judge_adapter or draft_adapter
    if story_time is not None:
        prior = ledger or WorldStateLedger()
        result = extract_chapter(state_adapter, chapter_text, story_time, prior_state=prior, timeout_s=timeout_s)
        new_ledger = apply(prior, result)
        check_findings = check_all(ledger=new_ledger, config=check_config)
        errors = [f for f in check_findings if f.severity == CheckSeverity.error]
        if errors:
            accepted = False
            evidence.append(
                f"symbolic checks: {len(errors)} error-severity finding(s): "
                + "; ".join(f"{f.check_id} ({', '.join(f.subjects)})" for f in errors)
            )
        else:
            evidence.append(f"symbolic checks: no error-severity findings ({len(check_findings)} total)")
    else:
        evidence.append("symbolic state gate not evaluated (no story_time supplied)")

    # Advisory cross-chapter echo check (A5). This is a WARNING, never a hard fail: a
    # chapter can legitimately reprise phrasing, and the rerank/avoid-list already push
    # against echo during drafting. Surfaced so the trajectory is visible in the trail.
    if echo_index is not None and not echo_index.is_empty:
        es = echo_score(chapter_text, echo_index)
        if es >= cfg.echo_warn_threshold:
            top = "; ".join(f'"{p}" ({c}x)' for p, c in echo_index.top_phrases(limit=5))
            evidence.append(
                f"WARNING: cross-chapter echo_score {es:.3f} >= threshold "
                f"{cfg.echo_warn_threshold:.3f} (top prior echoes: {top})"
            )
        else:
            evidence.append(f"cross-chapter echo_score {es:.3f} OK")
    else:
        evidence.append("cross-chapter echo not evaluated (no prior chapters)")

    return ChapterResult(
        chapter_id=chapter_plan.chapter_id,
        text=chapter_text,
        scenes=scenes,
        accepted=accepted,
        gate_evidence=evidence,
        gate_report=gate_report,
        error_free_proportion=efp,
        check_findings=check_findings,
    )
