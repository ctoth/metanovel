"""Bounded, located-defect critique-and-revise loop (build-plan A3, A7).

Gains from self-refinement concentrate in rounds 1-2 and coherence *degrades* past round
2-3; 61% of self-refine failures are wrong-fix feedback (A7). So this loop:

  * runs <= `max_rounds` revision rounds (default 2);
  * feeds the reviser ONLY located defects — each with a location, a defect, and evidence
    (never a vague "make it better"; that is A3's whole point — Re3's bolt-on Edit pass
    gave zero gain, R²'s located refinement worked);
  * scores every round (round 0 = the un-revised draft included) with the same
    deterministic composite the drafter's reranker uses, plus the judge's error-free
    proportion when a judge is supplied; and
  * SELECTS THE BEST round, not the last (accept-best) — an over-revision that scores
    worse than the original loses to the original.

Located defects come from three sources, all already located:
  * Layer A craft detectors (evals.runner.analyze) filtered to a register floor;
  * TIGERScore structured errors (needs a judge adapter);
  * the symbolic state checks (checks.check_all) — only when `cheap_mode` is False and a
    prior ledger + story-time are supplied, since they require an extraction pass.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from metanovel.adapters.base import Adapter
from metanovel.artifacts.common import DiscourseSpan, StoryTime
from metanovel.artifacts.control import ChapterPlan
from metanovel.artifacts.discourse import PlanForNarrating
from metanovel.artifacts.generation import Critique, RevisionPair, ScenePacket, Severity
from metanovel.artifacts.state import WorldStateLedger
from metanovel.checks.findings import Severity as CheckSeverity
from metanovel.checks.runner import CheckConfig, check_all
from metanovel.evals.findings import Severity as LayerASeverity
from metanovel.evals.judges.booookscore_pass import booookscore_pass
from metanovel.evals.judges.figurative_pass import figurative_pass
from metanovel.evals.judges.protocols import FigurativeFigure, JudgeSeverity
from metanovel.evals.judges.tigerscore_pass import tigerscore_pass
from metanovel.evals.runner import analyze
from metanovel.extraction import apply, extract_chapter

from .scene_draft import RerankWeights, score_candidate

# Layer A severity ordering, for the register-floor filter ("findings above register band").
_LAYER_A_ORDER: dict[LayerASeverity, int] = {
    LayerASeverity.low: 0,
    LayerASeverity.medium: 1,
    LayerASeverity.high: 2,
}

_LAYER_A_TO_CRITIQUE: dict[LayerASeverity, Severity] = {
    LayerASeverity.high: Severity.major,
    LayerASeverity.medium: Severity.minor,
    LayerASeverity.low: Severity.info,
}

_TIGER_TO_CRITIQUE: dict[JudgeSeverity, Severity] = {
    JudgeSeverity.major: Severity.major,
    JudgeSeverity.minor: Severity.minor,
}

_CHECK_TO_CRITIQUE: dict[CheckSeverity, Severity] = {
    CheckSeverity.error: Severity.blocker,
    CheckSeverity.warning: Severity.major,
    CheckSeverity.info: Severity.info,
}

_REVISE_PROMPT = "scene-revise"

# Figures per 1000 words above which the density guard fires (T3.6 mannerism budget).
# Human fiction runs a modest figurative density; a spike is the "prose performing" signal.
DEFAULT_FIGURATIVE_DENSITY_CEILING = 8.0


@dataclass
class CritiqueRound:
    """One round of the loop: its text, the defects found IN it, and its score."""

    round_index: int
    text: str
    critiques: list[Critique]
    score: float
    composite: float
    error_free_proportion: float | None
    revision_pair: RevisionPair | None  # None for round 0 (no prior to pair against)


@dataclass
class CritiqueLoopResult:
    """The bounded loop's outcome: every round, the best one, and all artifacts."""

    scene_id: str
    rounds: list[CritiqueRound]
    best_round_index: int
    critiques: list[Critique] = field(default_factory=list)
    revision_pairs: list[RevisionPair] = field(default_factory=list)

    @property
    def best_round(self) -> CritiqueRound:
        return self.rounds[self.best_round_index]

    @property
    def best_text(self) -> str:
        return self.best_round.text


# --------------------------------------------------------------------------- #
# Defect gathering (all sources produce located Critiques)
# --------------------------------------------------------------------------- #


def _layer_a_critiques(
    text: str, *, floor: LayerASeverity, scene_id: str, round_index: int, start_seq: int
) -> list[Critique]:
    threshold = _LAYER_A_ORDER[floor]
    out: list[Critique] = []
    seq = start_seq
    for f in analyze(text).findings:
        if _LAYER_A_ORDER[f.severity] < threshold:
            continue
        out.append(
            Critique(
                critique_id=f"crit_{scene_id}_r{round_index}_{seq}",
                location=DiscourseSpan(note=f"chars {f.span.start}-{f.span.end} ({f.detector_id})"),
                defect=f.note,
                evidence=f.span.excerpt,
                severity=_LAYER_A_TO_CRITIQUE[f.severity],
            )
        )
        seq += 1
    return out


def _tiger_critiques(
    text: str,
    judge_adapter: Adapter,
    *,
    scene_id: str,
    round_index: int,
    start_seq: int,
    packet: ScenePacket,
    chapter_plan: ChapterPlan | None,
    timeout_s: float,
) -> list[Critique]:
    report = tigerscore_pass(
        text,
        judge_adapter,
        chapter_plan=chapter_plan,
        scene_packets=[packet],
        timeout_s=timeout_s,
    )
    out: list[Critique] = []
    for seq, e in enumerate(report.errors, start=start_seq):
        out.append(
            Critique(
                critique_id=f"crit_{scene_id}_r{round_index}_{seq}",
                location=DiscourseSpan(note=e.location),
                defect=f"[{e.aspect}] {e.explanation}",
                evidence=e.explanation,
                severity=_TIGER_TO_CRITIQUE[e.severity],
            )
        )
    return out


def _symbolic_critiques(
    text: str,
    extract_adapter: Adapter,
    *,
    scene_id: str,
    round_index: int,
    start_seq: int,
    ledger: WorldStateLedger,
    story_time: StoryTime,
    check_config: CheckConfig | None,
    timeout_s: float,
) -> list[Critique]:
    result = extract_chapter(extract_adapter, text, story_time, prior_state=ledger, timeout_s=timeout_s)
    new_ledger = apply(ledger, result)
    findings = check_all(ledger=new_ledger, config=check_config)
    out: list[Critique] = []
    for seq, cf in enumerate(findings, start=start_seq):
        out.append(
            Critique(
                critique_id=f"crit_{scene_id}_r{round_index}_{seq}",
                location=DiscourseSpan(note=f"{cf.check_id}: {', '.join(cf.subjects)}"),
                defect=cf.note,
                evidence=cf.check_id,
                severity=_CHECK_TO_CRITIQUE[cf.severity],
            )
        )
    return out


def _figurative_critiques(
    text: str,
    judge_adapter: Adapter,
    *,
    scene_id: str,
    round_index: int,
    start_seq: int,
    density_ceiling: float,
    timeout_s: float,
) -> list[Critique]:
    """Figurative-language defects (HAUSER; A8 style enforcement).

    Each failing figure — incoherent, stock-vehicle, or paying no weight in a register
    that doesn't excuse it — becomes a located defect whose suggested repair is the
    figure's `plain_alternative` (CUT is the default for decoration). An over-budget
    figurative density (T3.6) adds ONE further defect naming the three weakest figures.
    """
    report = figurative_pass(text, judge_adapter, timeout_s=timeout_s)
    out: list[Critique] = []
    seq = start_seq
    for fig in report.defects():
        # Incoherent figures damage the sentence; stock/decorative ones are local blemishes.
        severity = Severity.major if not fig.coherent else Severity.minor
        out.append(
            Critique(
                critique_id=f"crit_{scene_id}_r{round_index}_{seq}",
                location=DiscourseSpan(note=f'figure: "{fig.span_excerpt}"'),
                defect=(
                    f"figurative language fails HAUSER ({fig.defect_reason()}). "
                    f"Default fix: CUT. Plain alternative: {fig.plain_alternative}"
                ),
                evidence=fig.span_excerpt,
                severity=severity,
            )
        )
        seq += 1

    if report.density_per_1000w > density_ceiling:
        # Rank figures by how many gates they fail (weakest first), name the worst three.
        def _weakness(f: FigurativeFigure) -> int:
            return sum(
                (not f.coherent, f.stock_vehicle, not f.pays_weight, not f.register_fit)
            )

        weakest = sorted(report.figures, key=_weakness, reverse=True)[:3]
        named = "; ".join(f'"{f.span_excerpt}"' for f in weakest)
        out.append(
            Critique(
                critique_id=f"crit_{scene_id}_r{round_index}_{seq}",
                location=DiscourseSpan(note="whole scene"),
                defect=(
                    f"figurative density {report.density_per_1000w:.1f}/1000w over budget "
                    f"({density_ceiling:.1f}) for register — cut the weakest figures. "
                    f"Weakest: {named}"
                ),
                evidence=f"{len(report.figures)} figures over {density_ceiling:.1f}/1000w ceiling",
                severity=Severity.minor,
            )
        )
    return out


def find_defects(
    text: str,
    *,
    scene_id: str,
    round_index: int,
    packet: ScenePacket,
    register_floor: LayerASeverity = LayerASeverity.medium,
    judge_adapter: Adapter | None = None,
    chapter_plan: ChapterPlan | None = None,
    cheap_mode: bool = True,
    use_figurative: bool = False,
    figurative_density_ceiling: float = DEFAULT_FIGURATIVE_DENSITY_CEILING,
    extract_adapter: Adapter | None = None,
    ledger: WorldStateLedger | None = None,
    story_time: StoryTime | None = None,
    check_config: CheckConfig | None = None,
    timeout_s: float = 300,
) -> list[Critique]:
    """Gather all located defects in `text` from the enabled sources (see module docstring).

    Layer A always runs (cheap, offline). TIGERScore runs when a `judge_adapter` is
    supplied. The figurative-language pass runs when `use_figurative` is set AND a
    `judge_adapter` is supplied (one extra adapter call per round). The symbolic state
    checks run only when `cheap_mode` is False AND a prior `ledger` + `story_time` are
    supplied (they require an extraction pass).
    """
    critiques = _layer_a_critiques(
        text, floor=register_floor, scene_id=scene_id, round_index=round_index, start_seq=0
    )
    if judge_adapter is not None:
        critiques += _tiger_critiques(
            text,
            judge_adapter,
            scene_id=scene_id,
            round_index=round_index,
            start_seq=len(critiques),
            packet=packet,
            chapter_plan=chapter_plan,
            timeout_s=timeout_s,
        )
    if use_figurative and judge_adapter is not None:
        critiques += _figurative_critiques(
            text,
            judge_adapter,
            scene_id=scene_id,
            round_index=round_index,
            start_seq=len(critiques),
            density_ceiling=figurative_density_ceiling,
            timeout_s=timeout_s,
        )
    if not cheap_mode and ledger is not None and story_time is not None:
        adapter = extract_adapter or judge_adapter
        if adapter is not None:
            critiques += _symbolic_critiques(
                text,
                adapter,
                scene_id=scene_id,
                round_index=round_index,
                start_seq=len(critiques),
                ledger=ledger,
                story_time=story_time,
                check_config=check_config,
                timeout_s=timeout_s,
            )
    return critiques


# --------------------------------------------------------------------------- #
# Revision prompt
# --------------------------------------------------------------------------- #


def _render_located_defects(critiques: list[Critique]) -> str:
    lines: list[str] = []
    for c in critiques:
        loc = c.location.note or "(unlocated)"
        lines.append(f"- AT [{loc}] — DEFECT: {c.defect} | EVIDENCE: {c.evidence}")
    return "\n".join(lines)


def render_revise_prompt(
    *,
    current_draft: str,
    critiques: list[Critique],
    packet: ScenePacket,
    plan: PlanForNarrating,
    word_budget: int,
) -> str:
    from .prompts import render_prompt  # local import: keep module import graph shallow

    focalizer = plan.focalizer.name or plan.focalizer.id if plan.focalizer else "the POV character"
    return render_prompt(
        _REVISE_PROMPT,
        scene_objective=packet.objective,
        duration_mode=plan.duration.value,
        psychic_distance=str(plan.psychic_distance or "unspecified"),
        focalizer=focalizer,
        word_budget=str(word_budget),
        located_defects=_render_located_defects(critiques),
        current_draft=current_draft,
    )


# --------------------------------------------------------------------------- #
# The loop
# --------------------------------------------------------------------------- #


def _best_index(rounds: list[CritiqueRound]) -> int:
    """Index of the highest-scoring round; ties keep the earliest (prefer not revising)."""
    best = 0
    for i in range(1, len(rounds)):
        if rounds[i].score > rounds[best].score:
            best = i
    return best


def run_critique_loop(
    draft_adapter: Adapter,
    *,
    initial_text: str,
    packet: ScenePacket,
    plan: PlanForNarrating,
    word_budget: int,
    judge_adapter: Adapter | None = None,
    chapter_plan: ChapterPlan | None = None,
    max_rounds: int = 2,
    cheap_mode: bool = True,
    register_floor: LayerASeverity = LayerASeverity.medium,
    use_figurative: bool = False,
    figurative_density_ceiling: float = DEFAULT_FIGURATIVE_DENSITY_CEILING,
    weights: RerankWeights | None = None,
    extract_adapter: Adapter | None = None,
    ledger: WorldStateLedger | None = None,
    story_time: StoryTime | None = None,
    check_config: CheckConfig | None = None,
    timeout_s: float = 300,
) -> CritiqueLoopResult:
    """Run the bounded critique-and-revise loop and return the best round (accept-best).

    Round 0 is the un-revised `initial_text`. Each subsequent round is produced by feeding
    the previous round's located defects to the revise prompt; the loop stops early when a
    round has no defects. The best-scoring round (composite + judge error-free proportion)
    wins, ties resolving to the earliest round.
    """
    w = weights or RerankWeights()

    def _score(text: str) -> tuple[float, float, float | None]:
        composite = score_candidate(
            text,
            constraints=packet.constraints,
            word_budget=word_budget,
            duration=plan.duration,
            weights=w,
        ).score
        efp: float | None = None
        if judge_adapter is not None:
            efp = booookscore_pass(text, judge_adapter, timeout_s=timeout_s).error_free_proportion
        total = composite + (efp if efp is not None else 0.0)
        return total, composite, efp

    def _defects(text: str, round_index: int) -> list[Critique]:
        return find_defects(
            text,
            scene_id=packet.scene_id,
            round_index=round_index,
            packet=packet,
            register_floor=register_floor,
            judge_adapter=judge_adapter,
            chapter_plan=chapter_plan,
            cheap_mode=cheap_mode,
            use_figurative=use_figurative,
            figurative_density_ceiling=figurative_density_ceiling,
            extract_adapter=extract_adapter or draft_adapter,
            ledger=ledger,
            story_time=story_time,
            check_config=check_config,
            timeout_s=timeout_s,
        )

    total0, comp0, efp0 = _score(initial_text)
    defects0 = _defects(initial_text, 0)
    rounds = [
        CritiqueRound(
            round_index=0,
            text=initial_text,
            critiques=defects0,
            score=total0,
            composite=comp0,
            error_free_proportion=efp0,
            revision_pair=None,
        )
    ]
    all_critiques: list[Critique] = list(defects0)
    revision_pairs: list[RevisionPair] = []

    for r in range(1, max_rounds + 1):
        prev = rounds[-1]
        if not prev.critiques:
            break  # nothing located to fix — revising would be a vague "make it better"
        prompt = render_revise_prompt(
            current_draft=prev.text,
            critiques=prev.critiques,
            packet=packet,
            plan=plan,
            word_budget=word_budget,
        )
        result = draft_adapter.run(prompt, timeout_s=timeout_s)
        if result.error is not None or not result.text.strip():
            break  # revision failed; keep the best of what we already have (bounded, A7)
        revised = result.text.strip()
        pair = RevisionPair(
            pre_ref=f"{packet.scene_id}:round{r - 1}",
            post_ref=f"{packet.scene_id}:round{r}",
            critique_ids=[c.critique_id for c in prev.critiques],
        )
        revision_pairs.append(pair)
        defects = _defects(revised, r)
        total, comp, efp = _score(revised)
        rounds.append(
            CritiqueRound(
                round_index=r,
                text=revised,
                critiques=defects,
                score=total,
                composite=comp,
                error_free_proportion=efp,
                revision_pair=pair,
            )
        )
        all_critiques += defects

    return CritiqueLoopResult(
        scene_id=packet.scene_id,
        rounds=rounds,
        best_round_index=_best_index(rounds),
        critiques=all_critiques,
        revision_pairs=revision_pairs,
    )
