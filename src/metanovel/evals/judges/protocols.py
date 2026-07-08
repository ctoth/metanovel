"""Report models for the Layer B chapter-gate and Layer D panel judges.

Phase 1 of plans/build-plan-2026-07-04.md (§4 Layers B and D). These are the typed
outputs of the LLM-judge passes. Three axioms shape them:

* **A9 (evaluation discipline).** Every pass records which model produced it, from
  which prompt, and how many malformed-output repair retries the adapter issued
  (`JudgeMeta`). Judge reliability is logged, never assumed. Passes fail loudly on
  adapter error rather than fabricating annotations.
* **A7 (bounded, located critique).** TIGERScore-style `LocatedError`s name a
  location, an aspect, and a penalty so they can feed the located-defect revision
  loop (A3) — the same shape as `metanovel.evals.findings.Finding`.
* **Anti-gaming (04-evaluation §4).** `AspectRating` puts keywords *before* the
  rationale *before* the score (CoKe: the keywords carry the score signal, the
  rationale is where positivity bias leaks in). `PanelResult` records per-item
  votes, a seed, the presentation order actually shown to each judge, and a
  verbosity flag — never a bare scalar.

These are plain report documents (like `evals/findings.py` and `evals/runner.py`),
not on-disk artifacts, so they subclass `pydantic.BaseModel` rather than
`ArtifactModel`.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

# --------------------------------------------------------------------------- #
# Failure signalling (A9: fail loudly, never invent data)
# --------------------------------------------------------------------------- #


class JudgeError(RuntimeError):
    """Raised when a judge pass cannot produce a trustworthy report.

    The adapter surfaced an error (timeout, backend error, or JSON that failed
    validation after the one repair retry). Per build-plan A9 a judge pass must
    surface this rather than fabricate annotations.
    """


# --------------------------------------------------------------------------- #
# Provenance (A9)
# --------------------------------------------------------------------------- #


class JudgeMeta(BaseModel):
    """Which model produced a report, from which prompt, with what reliability.

    `malformed_retries` sums the adapter's per-call repair retries across every
    call the pass made (BooookScore batches into windows, so it can exceed 1).
    """

    model: str
    prompt_path: str
    malformed_retries: int = 0
    calls: int = 1


# --------------------------------------------------------------------------- #
# Layer B — BooookScore sentence-by-sentence coherence pass (Chang 2024)
# --------------------------------------------------------------------------- #


class ErrorType(str, Enum):
    """The BooookScore 8-error coherence taxonomy (Chang 2024; 04-evaluation §6).

    Omissions dominate in practice; `salience` flags trivial-detail inclusion (the
    A1 uniform-salience handle); `inconsistency` and `discontinuity` are the
    causal/temporal errors cheap metrics miss (OpenMEVA).
    """

    entity_omission = "entity_omission"
    event_omission = "event_omission"
    causal_omission = "causal_omission"
    discontinuity = "discontinuity"
    salience = "salience"
    language = "language"
    inconsistency = "inconsistency"
    duplication = "duplication"


class SentenceError(BaseModel):
    """One BooookScore error located on a single sentence."""

    error_type: ErrorType
    explanation: str


class SentenceAnnotation(BaseModel):
    """A sentence with its (possibly empty) list of coherence errors.

    `index` is the sentence's position in the chapter-wide sentence list (0-based),
    not a within-window index. An empty `errors` list means the sentence is
    error-free (the BooookScore metric numerator).
    """

    index: int
    text: str
    errors: list[SentenceError] = Field(default_factory=list)

    @property
    def is_error_free(self) -> bool:
        return not self.errors


class ChapterGateReport(BaseModel):
    """The BooookScore chapter-gate result: per-sentence annotations + the metric.

    `error_free_proportion` is BooookScore's headline number (fraction of sentences
    with no error), validated to human precision and length-independent (Chang 2024).
    """

    sentences: list[SentenceAnnotation] = Field(default_factory=list)
    meta: JudgeMeta

    @property
    def error_free_proportion(self) -> float:
        if not self.sentences:
            return 1.0
        free = sum(1 for s in self.sentences if s.is_error_free)
        return free / len(self.sentences)

    def error_counts(self) -> dict[str, int]:
        """Count of each error type across all sentences."""
        counts: dict[str, int] = {}
        for s in self.sentences:
            for e in s.errors:
                counts[e.error_type.value] = counts.get(e.error_type.value, 0) + 1
        return counts


# --------------------------------------------------------------------------- #
# Layer B — TIGERScore located structured errors (Jiang 2023)
# --------------------------------------------------------------------------- #


class JudgeSeverity(str, Enum):
    """TIGERScore severity band. `major` errors carry the heavier penalties."""

    major = "major"
    minor = "minor"


class LocatedError(BaseModel):
    """A TIGERScore structured error — the actionable feed to the reviser (A3).

    Same shape as `metanovel.evals.findings.Finding` (location + aspect + severity +
    explanation) plus TIGERScore's `penalty` in [-5.0, -0.5]; the chapter score is
    the sum of penalties.
    """

    location: str
    aspect: str
    severity: JudgeSeverity
    explanation: str
    penalty: float = Field(le=-0.5, ge=-5.0)


class TigerScoreReport(BaseModel):
    """Located structured errors for one chapter, with the summed penalty score."""

    errors: list[LocatedError] = Field(default_factory=list)
    meta: JudgeMeta

    @property
    def total_penalty(self) -> float:
        return sum(e.penalty for e in self.errors)


# --------------------------------------------------------------------------- #
# Layer B — CoKe keyword-first aspect ratings (Joshi 2025; StoryER aspects)
# --------------------------------------------------------------------------- #


class AspectRating(BaseModel):
    """A CoKe keyword-first aspect rating (Joshi 2025).

    Field order is load-bearing: `keywords` are produced *before* the `rationale`
    *before* the `score`. CoKe's finding is that the keywords carry the score signal
    while the free-text rationale is where standard-CoT positivity bias leaks in;
    presenting the fields in this order in the schema steers the judge to commit to
    keywords first.
    """

    aspect: str
    keywords: list[str] = Field(default_factory=list)
    rationale: str
    score: float = Field(ge=1.0, le=5.0)


class CoKeReport(BaseModel):
    """Keyword-first aspect ratings across the StoryER aspects for one chapter."""

    ratings: list[AspectRating] = Field(default_factory=list)
    meta: JudgeMeta


# --------------------------------------------------------------------------- #
# Layer B — figurative-language QC (He 2023, HAUSER; 06-prose-craft §5)
# --------------------------------------------------------------------------- #


class FigurativeFigure(BaseModel):
    """One extracted figure (metaphor/simile/personification) with its HAUSER verdicts.

    Decomposed per CMDAG into tenor (what is described) and vehicle (what it is likened
    to); then judged on four independent gates (06-prose-craft §5.2):

    * `pays_weight` — does the figure carry scene-functional information a plain phrasing
      would not? The test is COMPARATIVE: `plain_alternative` states the flat rewrite and
      `note` says what is lost without the figure. If nothing is lost, this is False.
    * `stock_vehicle` — is the vehicle a print/LLM commonplace (machines drinking/breathing
      data, the weight of abstractions, oceans of emotion, tapestries, symphonies)? This is
      HAUSER's inverse-frequency cliché signal expressed as a boolean (Orwell R1).
    * `register_fit` — does the figure belong in this scene's register? A plain, technical
      register can *exempt* a modest non-paying figure; a purple one in a spare scene is
      mannerism (G4).
    * `coherent` — does the figure parse at all? Catches collapsed cleverness — a
      metaphor whose two halves do not actually connect.
    """

    span_excerpt: str
    tenor: str
    vehicle: str
    pays_weight: bool
    stock_vehicle: bool
    register_fit: bool
    coherent: bool
    plain_alternative: str
    note: str

    @property
    def is_defect(self) -> bool:
        """A figure is a located defect when it fails ANY HAUSER gate.

        Incoherent (collapsed cleverness) always fails. A stock vehicle always fails
        (dead metaphor). A figure that pays no weight fails *unless* the register
        exempts it (a plain figure in a plain scene is not mannerism). See §5.2.
        """
        if not self.coherent:
            return True
        if self.stock_vehicle:
            return True
        if not (self.pays_weight or self.register_fit):
            return True
        return False

    def defect_reason(self) -> str:
        """Human-readable reason(s) this figure is a defect (empty if it is clean)."""
        reasons: list[str] = []
        if not self.coherent:
            reasons.append("incoherent (the figure does not parse — collapsed cleverness)")
        if self.stock_vehicle:
            reasons.append("stock vehicle (a metaphor you would already expect in print)")
        if not self.pays_weight and not self.register_fit:
            reasons.append("pays no weight (a plain phrasing would lose nothing here)")
        return "; ".join(reasons)


class FigurativeReport(BaseModel):
    """Figurative-language audit for one scene/chapter: every figure + the density.

    `density_per_1000w` is figures per 1000 words — the mannerism budget (T3.6). Human
    fiction runs a modest figurative density; a spike over the register ceiling is the
    signal that the prose is performing rather than serving (G4).
    """

    figures: list[FigurativeFigure] = Field(default_factory=list)
    density_per_1000w: float
    meta: JudgeMeta

    def defects(self) -> list[FigurativeFigure]:
        return [f for f in self.figures if f.is_defect]


# --------------------------------------------------------------------------- #
# Layer D — system-level pairwise panel (04-evaluation §4 anti-gaming)
# --------------------------------------------------------------------------- #


Choice = Literal["A", "B", "tie"]


class ChecklistItem(BaseModel):
    """One TTCW-style binary checklist item, supplied as panel config.

    The judge answers, per item, which candidate better satisfies it — a binary
    decomposition that removes the length dial verbosity bias exploits.
    """

    id: str
    question: str


class ItemVote(BaseModel):
    """One judge's verdict on one checklist item, normalized to A/B/tie.

    Already de-swapped: `winner` refers to the caller's canonical A/B labels, not
    the shuffled "Story 1 / Story 2" the judge saw.
    """

    item_id: str
    winner: Choice


class JudgeVerdict(BaseModel):
    """One panelist's verdict: per-item votes plus an overall pick.

    `overall` is the majority of this judge's item votes (ties broken to "tie").
    `persona` records which persona prompt produced it (Layer D persona panel).
    """

    persona: str | None
    item_votes: list[ItemVote] = Field(default_factory=list)
    overall: Choice
    note: str | None = None


class PanelResult(BaseModel):
    """Aggregate of a persona panel over one A/B comparison.

    Records everything needed to audit and reproduce the judgment (A9): the seed,
    the presentation order shown to each panelist, per-item vote tallies (not a
    scalar), the two candidate lengths, and a verbosity flag raised when the winner
    is materially longer than the loser.
    """

    verdicts: list[JudgeVerdict] = Field(default_factory=list)
    overall_winner: Choice
    item_tallies: dict[str, dict[str, int]] = Field(default_factory=dict)
    seed: int
    presentation_orders: list[list[str]] = Field(default_factory=list)
    length_a_words: int
    length_b_words: int
    length_ratio: float
    verbosity_flag: bool
    metas: list[JudgeMeta] = Field(default_factory=list)
