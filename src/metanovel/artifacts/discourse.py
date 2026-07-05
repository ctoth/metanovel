"""Discourse-layer artifacts (paper §5.6; theory §1, §4).

The story layer that current systems collapse into the prose prompt: per-scene
Plan-for-Narrating (Genette/Montfort), the tension & pacing curve (Reagan/Wen), and
the style bible (CAT-LLM/Kumar). This is the single biggest missing layer in current
pipelines (reports/build-synthesis/05 §1).
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel, EntityRef, Provenance

# --------------------------------------------------------------------------- #
# Plan-for-Narrating (Genette three axes; Montfort PFN — 05 §1)
# --------------------------------------------------------------------------- #


class NarrativeOrder(str, Enum):
    """Genette order axis: chronological vs anachrony (analepsis=flashback,
    prolepsis=flash-forward)."""

    chronological = "chronological"
    analepsis = "analepsis"
    prolepsis = "prolepsis"


class Anachrony(ArtifactModel):
    """Reach (how far from the present moment) and span (how much story-time is
    covered) of an analepsis/prolepsis (Genette — 05 §1). Free-text in v0."""

    reach: str | None = None
    span: str | None = None


class DurationMode(str, Enum):
    """Genette duration axis — the five pacing modes (05 §1)."""

    pause = "pause"  # story-time frozen (description)
    stretch = "stretch"  # slow motion
    scene = "scene"  # real-time (dialogue)
    summary = "summary"  # compression
    ellipsis = "ellipsis"  # story-time skipped


class Frequency(str, Enum):
    """Genette frequency axis (05 §1)."""

    singulative = "singulative"  # tell once what happened once
    repetitive = "repetitive"  # tell N times what happened once
    iterative = "iterative"  # tell once what happened N times


class DiscourseModeMix(ArtifactModel):
    """Target proportions over Song's five discourse modes; quality correlates with
    mode variety (05 §4). Values are advisory targets in 0-1, not an enforced sum."""

    narration: float | None = Field(default=None, ge=0.0, le=1.0)
    description: float | None = Field(default=None, ge=0.0, le=1.0)
    exposition: float | None = Field(default=None, ge=0.0, le=1.0)
    argument: float | None = Field(default=None, ge=0.0, le=1.0)
    interiority: float | None = Field(default=None, ge=0.0, le=1.0)


class PlanForNarrating(ArtifactModel):
    """Per-scene story-layer plan (Montfort's Plan for Narrating — 05 §1).

    The missing middle layer between "what happens" and "the words": telling order,
    duration, frequency, focalizer, narrator distance, discourse-mode mix, and reveal
    policy. `psychic_distance` is Gardner's 1-5 band (1=most distant, 5=deep interior).
    """

    scene_id: str  # scn_*
    order: NarrativeOrder = NarrativeOrder.chronological
    anachrony: Anachrony | None = None
    duration: DurationMode = DurationMode.scene
    frequency: Frequency = Frequency.singulative
    focalizer: EntityRef | None = None
    psychic_distance: int | None = Field(default=None, ge=1, le=5)
    mode_mix: DiscourseModeMix | None = None
    reveal_policy: str | None = None


# --------------------------------------------------------------------------- #
# Tension & pacing curve (Reagan shapes; Wen per-scene targets — paper §5)
# --------------------------------------------------------------------------- #


class TensionPoint(ArtifactModel):
    """A single point on a tension curve. `position` is fractional (0-1) along the
    span; `tension` is a 0-1 reading."""

    position: float = Field(ge=0.0, le=1.0)
    tension: float = Field(ge=0.0, le=1.0)
    label: str | None = None


class TensionCurve(ArtifactModel):
    """Target arc (Reagan's six shapes as presets) decomposed to per-scene targets,
    plus a measured curve computed from the draft for closed-loop comparison.

    Advisory band, not a hard gate (weak R^2; build-plan A9). `shape_preset` names a
    Reagan shape (e.g. "man_in_a_hole", "icarus").
    """

    shape_preset: str | None = None
    target_points: list[TensionPoint] = Field(default_factory=list)
    measured_points: list[TensionPoint] = Field(default_factory=list)
    provenance: Provenance | None = None


# --------------------------------------------------------------------------- #
# Style bible (CAT-LLM feature cards; Kumar Claim-Evidence — paper §5.6)
# --------------------------------------------------------------------------- #


class StyleFeatureCard(ArtifactModel):
    """A quantitative style feature (CAT-LLM taxonomy: word-level before sentence-level)
    built by contrasting the target voice against average-LLM output (paper §5.6).

    `target_value` holds a value or range as a string in v0; `contrast_note` records
    how the target differs from the average-LLM default (build-plan A8: style is
    critic-enforced because strong models override style specs).
    """

    feature: str
    target_value: str | None = None
    contrast_note: str | None = None


class StyleDimension(str, Enum):
    """Kumar 2025 four-category narrative taxonomy for author style profiling."""

    plot = "plot"
    creativity = "creativity"
    development = "development"
    language_use = "language_use"


class ClaimEvidencePair(ArtifactModel):
    """One entry of a Kumar 2025 Author Writing Sheet: a claim about the target
    voice backed by concrete evidence (a quoted excerpt or observed pattern),
    organized by the four-dimension taxonomy (build-plan artifact 10; 06 report:
    the sheet is built by contrasting the target voice against average-LLM output).
    """

    dimension: StyleDimension
    claim: str
    evidence: str


class VoiceCard(ArtifactModel):
    """A per-POV voice specification. `pov` is a character id or "narrator"."""

    pov: str
    description: str
    features: list[StyleFeatureCard] = Field(default_factory=list)


class StyleBible(ArtifactModel):
    """Quantitative feature cards + per-POV voice cards, with an opaque embedding anchor
    for voice-drift detection (LUAR-style; build-plan artifact 10).

    `anchor_embedding_ref` is an opaque string handle to an embedding stored elsewhere;
    the schema does not carry vectors.
    """

    feature_cards: list[StyleFeatureCard] = Field(default_factory=list)
    claim_evidence_sheet: list[ClaimEvidencePair] = Field(default_factory=list)
    voice_cards: list[VoiceCard] = Field(default_factory=list)
    anchor_embedding_ref: str | None = None
    provenance: Provenance | None = None
