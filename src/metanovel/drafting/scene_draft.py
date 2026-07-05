"""Draft one scene: generate N candidates, rerank deterministically, pick the best.

Build-plan §3 (the load-bearing candidate+rerank mechanism) and A10 (serial, small,
stateful generation; a scene is <= its word budget). Q6 of 02-architectures: 4-8
candidates reranked per passage (Re3's single most critical module).

The reranker is a DETERMINISTIC composite of three cheap, LLM-free signals so the choice
is reproducible and auditable (A9 forbids gating on a single scalar LLM score; this is
not an LLM score at all):

  (a) Layer A findings, severity-weighted, per 1000 words (evals.runner.analyze) — the
      craft-defect signal (A8: critics enforce craft);
  (b) obligation coverage — a lexical-containment heuristic over the packet's scene-scoped
      constraints (documented weakness below);
  (c) length-budget adherence — overage beyond the scene budget is penalized hard (A10),
      deviation from the duration-mode target penalized softly.

Composite = w_obligation*coverage - w_findings*findings_per_1000w - w_length*length_penalty.
Higher is better; ties break by candidate id (fully deterministic).

Weakness (obligation coverage): pure case-insensitive content-word containment. It
detects whether a constraint's *vocabulary* appears in the draft, NOT whether the
obligation was actually fulfilled, and it is blind to paraphrase. It is a cheap in-loop
tie-breaker, not a semantic check — real obligation satisfaction is a Layer B / judge
concern (tigerscore in the critique loop). Kept LLM-free on purpose.

Weakness (candidate diversity): Adapter.run has no temperature parameter and the backing
connection is a persistent session, so N candidates are N turns in one conversation and
can converge. We (a) pass a `temperature` kwarg when the adapter's `run` accepts one, and
(b) otherwise vary each candidate's prompt with a distinct-angle directive (structural
diversity, A5). Neither is as strong as independent-sample decoding; logged as a risk.
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass

from metanovel.adapters.base import Adapter
from metanovel.artifacts.discourse import DurationMode, PlanForNarrating
from metanovel.artifacts.generation import Candidate, CandidateSet, ScenePacket
from metanovel.evals.echo import EchoIndex, echo_score
from metanovel.evals.findings import Severity
from metanovel.evals.runner import analyze
from metanovel.pipeline._stage import provenance

from .context_bundle import ContextBundle
from .prompts import render_prompt

_DRAFT_PROMPT = "scene-draft"

# Layer A severity -> rerank weight (high-confidence defects hurt most).
_SEVERITY_WEIGHT: dict[Severity, float] = {
    Severity.high: 3.0,
    Severity.medium: 2.0,
    Severity.low: 1.0,
}

# Duration-mode target as a fraction of the scene word budget (build-plan §5 pacing
# budget: summary/ellipsis get *permission to be short*).
_DURATION_TARGET_FRACTION: dict[DurationMode, float] = {
    DurationMode.pause: 0.7,
    DurationMode.stretch: 1.0,
    DurationMode.scene: 1.0,
    DurationMode.summary: 0.5,
    DurationMode.ellipsis: 0.3,
}

_DURATION_GUIDANCE: dict[DurationMode, str] = {
    DurationMode.pause: "Story-time is frozen — this is description or reflection; little or nothing 'happens'.",
    DurationMode.stretch: "Slow the clock below real time — dwell on a charged moment beat by beat.",
    DurationMode.scene: "Real time — dialogue and action unfold moment to moment, no compression.",
    DurationMode.summary: "Compress — cover more story-time than page-time; report rather than dramatize.",
    DurationMode.ellipsis: "Skip story-time — cover the span in a few lines; leave the gap for the reader.",
}


def _psychic_distance_guidance(band: int | None) -> str:
    if band is None:
        return "Choose a distance that fits the beat and hold it."
    if band <= 2:
        return "Distant — report from outside; little or no interiority."
    if band == 3:
        return "Middle — some access to the focalizer's thoughts, still narrated."
    return "Deep interior — free indirect thought, the focalizer's felt experience."


class DraftingError(RuntimeError):
    """Raised when scene drafting cannot produce any usable candidate (A9)."""


@dataclass
class ScoredCandidate:
    """One drafted candidate with its deterministic rerank score and the breakdown."""

    candidate_id: str
    text: str
    score: float
    word_count: int
    findings_count: int
    findings_penalty_per_1000w: float
    obligation_coverage: float
    length_penalty: float
    echo_score: float = 0.0


@dataclass
class DraftResult:
    """The outcome of drafting one scene: scored candidates + the chosen one + artifact."""

    scene_id: str
    scored: list[ScoredCandidate]
    chosen_id: str
    candidate_set: CandidateSet

    @property
    def chosen(self) -> ScoredCandidate:
        return next(c for c in self.scored if c.candidate_id == self.chosen_id)

    @property
    def chosen_text(self) -> str:
        return self.chosen.text


# --------------------------------------------------------------------------- #
# Scoring (pure, deterministic)
# --------------------------------------------------------------------------- #


def _content_words(text: str) -> set[str]:
    return {w for w in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(w) > 3}


def obligation_coverage(text: str, constraints: list[str]) -> float:
    """Mean fraction of each constraint's content words present in `text` (0-1).

    No constraints -> 1.0 (nothing to satisfy). See module docstring for the weakness.
    """
    if not constraints:
        return 1.0
    draft_words = _content_words(text)
    per: list[float] = []
    for constraint in constraints:
        needed = _content_words(constraint)
        if not needed:
            per.append(1.0)
            continue
        hit = sum(1 for w in needed if w in draft_words)
        per.append(hit / len(needed))
    return sum(per) / len(per)


def length_penalty(word_count: int, word_budget: int, duration: DurationMode) -> float:
    """Overage beyond `word_budget` (hard, A10) + deviation from the duration target (soft)."""
    if word_budget <= 0:
        return 0.0
    overage_frac = max(0, word_count - word_budget) / word_budget
    target = max(1.0, word_budget * _DURATION_TARGET_FRACTION.get(duration, 1.0))
    target_dev = abs(word_count - target) / target
    return 2.0 * overage_frac + target_dev


@dataclass
class RerankWeights:
    """Composite rerank weights (v0 heuristic — tune against benchmark runs).

    `echo` weights the cross-chapter echo penalty (A5); it only bites when an EchoIndex
    with prior chapters is supplied, so chapter-scale runs (empty index) are unaffected.
    """

    obligation: float = 1.0
    findings: float = 0.15
    length: float = 0.5
    echo: float = 1.0


def score_candidate(
    text: str,
    *,
    constraints: list[str],
    word_budget: int,
    duration: DurationMode,
    weights: RerankWeights,
    echo_index: EchoIndex | None = None,
) -> ScoredCandidate:
    """Compute the deterministic composite score for one candidate (higher = better).

    When `echo_index` carries prior chapters, the candidate's share of already-seen
    non-domain n-grams (:func:`~metanovel.evals.echo.echo_score`) is subtracted — the
    structural anti-echo term (A5). Against an empty/absent index it is zero.
    """
    report = analyze(text)
    wc = report.metrics.word_count
    penalty_sum = sum(_SEVERITY_WEIGHT[f.severity] for f in report.findings)
    per_1000 = penalty_sum * 1000.0 / wc if wc else 0.0
    coverage = obligation_coverage(text, constraints)
    lp = length_penalty(wc, word_budget, duration)
    echo = echo_score(text, echo_index) if echo_index is not None else 0.0
    composite = (
        weights.obligation * coverage
        - weights.findings * per_1000
        - weights.length * lp
        - weights.echo * echo
    )
    return ScoredCandidate(
        candidate_id="",  # filled by the caller
        text=text,
        score=composite,
        word_count=wc,
        findings_count=len(report.findings),
        findings_penalty_per_1000w=per_1000,
        obligation_coverage=coverage,
        length_penalty=lp,
        echo_score=echo,
    )


def rerank(
    candidates: list[tuple[str, str]],
    *,
    packet: ScenePacket,
    word_budget: int,
    duration: DurationMode,
    weights: RerankWeights | None = None,
    echo_index: EchoIndex | None = None,
) -> list[ScoredCandidate]:
    """Score `(candidate_id, text)` pairs and return them best-first (deterministic).

    Ties in score break by candidate id ascending, so the ordering is reproducible.
    """
    w = weights or RerankWeights()
    scored: list[ScoredCandidate] = []
    for cid, text in candidates:
        sc = score_candidate(
            text,
            constraints=packet.constraints,
            word_budget=word_budget,
            duration=duration,
            weights=w,
            echo_index=echo_index,
        )
        sc.candidate_id = cid
        scored.append(sc)
    scored.sort(key=lambda c: (-c.score, c.candidate_id))
    return scored


# --------------------------------------------------------------------------- #
# Prompt rendering + candidate generation
# --------------------------------------------------------------------------- #


def _ref_or(entity, fallback: str) -> str:
    if entity is None:
        return fallback
    return entity.name or entity.id


def _avoid_echo_block(phrases: list[str]) -> str:
    """Render the AVOID-ECHO block from prior-chapter repeated phrases (empty -> "")."""
    if not phrases:
        return ""
    listed = "\n".join(f'- "{p}"' for p in phrases)
    return (
        "# Phrases already used in earlier chapters — do NOT reuse\n"
        "These exact phrasings have recurred across prior chapters. They are stylistic "
        "echoes, not required terminology. Find fresh phrasing; do not reach for any of "
        "these:\n"
        f"{listed}\n"
    )


def render_draft_prompt(
    *,
    packet: ScenePacket,
    plan: PlanForNarrating,
    bundle: ContextBundle,
    word_budget: int,
    forbidden_failure_modes: list[str] | None = None,
    variation_directive: str = "",
    avoid_echo_phrases: list[str] | None = None,
) -> str:
    """Render the scene-draft prompt from the packet, discourse plan, and context bundle."""
    obligations = "\n".join(f"- {o}" for o in packet.causal_obligations) or "(none stated)"
    constraints = "\n".join(f"- {c}" for c in packet.constraints) or "(none)"
    forbidden = "\n".join(f"- {m}" for m in (forbidden_failure_modes or [])) or "(none stated)"
    # State facts + active promises come rendered inside the bundle; the bundle also
    # carries them as their own titled sections. Pull them into the prompt via the bundle.
    return render_prompt(
        _DRAFT_PROMPT,
        scene_objective=packet.objective,
        obligations=obligations,
        constraints=constraints,
        state_facts="(see Working context below)",
        active_promises="(see Working context below)",
        forbidden_failure_modes=forbidden,
        duration_mode=plan.duration.value,
        duration_guidance=_DURATION_GUIDANCE.get(plan.duration, ""),
        psychic_distance=str(plan.psychic_distance or "unspecified"),
        psychic_distance_guidance=_psychic_distance_guidance(plan.psychic_distance),
        focalizer=_ref_or(plan.focalizer, "the scene's point-of-view character"),
        order=plan.order.value,
        reveal_policy=plan.reveal_policy or "(none specified)",
        word_budget=str(word_budget),
        context_bundle=bundle.render(),
        variation_directive=variation_directive,
        avoid_echo=_avoid_echo_block(avoid_echo_phrases or []),
    )


def _adapter_supports_temperature(adapter: Adapter) -> bool:
    try:
        sig = inspect.signature(adapter.run)
    except (TypeError, ValueError):  # pragma: no cover - defensive
        return False
    return "temperature" in sig.parameters


def _variation_directive(index: int) -> str:
    if index == 0:
        return ""
    return (
        f"(This is alternative draft #{index + 1}. Commit to a distinct angle from an "
        "obvious first take — a different entry point, register, or beat emphasis — while "
        "obeying every constraint above.)"
    )


def draft_scene(
    adapter: Adapter,
    *,
    packet: ScenePacket,
    plan: PlanForNarrating,
    bundle: ContextBundle,
    word_budget: int,
    n_candidates: int = 4,
    forbidden_failure_modes: list[str] | None = None,
    weights: RerankWeights | None = None,
    echo_index: EchoIndex | None = None,
    max_avoid_echo_phrases: int = 15,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> DraftResult:
    """Generate `n_candidates` drafts of one scene, rerank them, and choose the best.

    Candidate texts are carried on the returned `ScoredCandidate`s; the `CandidateSet`
    artifact records ids + rerank scores with `ref == candidate_id` (persistence rewrites
    refs to file paths). Raises :class:`DraftingError` if every candidate call fails.

    When `echo_index` carries prior chapters, the top repeated non-domain phrases are
    injected into each prompt as an AVOID-ECHO block and the rerank subtracts an echo
    penalty (A5). With no/empty index both are no-ops (chapter-scale runs unaffected).
    """
    if n_candidates < 1:
        raise ValueError(f"n_candidates must be >= 1, got {n_candidates}")

    avoid_phrases: list[str] = []
    if echo_index is not None and not echo_index.is_empty:
        avoid_phrases = [
            phrase
            for phrase, _count in echo_index.top_phrases(
                min_n=3, min_count=2, limit=max_avoid_echo_phrases
            )
        ]

    supports_temp = _adapter_supports_temperature(adapter)
    generated: list[tuple[str, str]] = []
    errors: list[str] = []
    for i in range(n_candidates):
        cid = f"cand_{i + 1}"
        prompt = render_draft_prompt(
            packet=packet,
            plan=plan,
            bundle=bundle,
            word_budget=word_budget,
            forbidden_failure_modes=forbidden_failure_modes,
            variation_directive="" if supports_temp else _variation_directive(i),
            avoid_echo_phrases=avoid_phrases,
        )
        kwargs: dict = {"timeout_s": timeout_s}
        if supports_temp:
            # Spread temperatures for diversity when the backend accepts it.
            kwargs["temperature"] = 0.7 + 0.15 * i
        result = adapter.run(prompt, **kwargs)
        if result.error is not None or not result.text.strip():
            errors.append(f"{cid}: {result.error or 'empty output'}")
            continue
        generated.append((cid, result.text.strip()))

    if not generated:
        raise DraftingError(
            f"scene {packet.scene_id}: all {n_candidates} candidate(s) failed: "
            + "; ".join(errors)
        )

    scored = rerank(
        generated,
        packet=packet,
        word_budget=word_budget,
        duration=plan.duration,
        weights=weights,
        echo_index=echo_index,
    )
    chosen_id = scored[0].candidate_id
    candidate_set = CandidateSet(
        candidates=[
            Candidate(candidate_id=c.candidate_id, ref=c.candidate_id, rerank_score=c.score)
            for c in scored
        ],
        chosen_id=chosen_id,
        provenance=provenance(_DRAFT_PROMPT, adapter, model=model, timestamp=timestamp),
    )
    return DraftResult(
        scene_id=packet.scene_id,
        scored=scored,
        chosen_id=chosen_id,
        candidate_set=candidate_set,
    )
