"""Control-layer artifacts — the symbolic narrative control layer (paper §5.1-5.3).

Premise dossier, act landmarks + trajectory constraints, causal event graph
(with kernel/satellite typing, plot units, and intentionality frames), and the
dynamic chapter frontier. These are constraints the planner must satisfy; per
build-plan A6, obligations are hard and structure is model-owned.
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import (
    ArtifactModel,
    EntityRef,
    KernelSatellite,
    Provenance,
    StoryTime,
)

# --------------------------------------------------------------------------- #
# 1. Premise dossier (paper §5.1)
# --------------------------------------------------------------------------- #


class QualityProfile(ArtifactModel):
    """Quality dial + deal-breakers (build-plan A11/A12; notes.md quality continuum).

    `quality_target` is a free string in v0 (e.g. "slop"/"competent"/"sublime");
    `forbidden_failure_modes` are Q's first-class failure tags.
    """

    quality_target: str
    forbidden_failure_modes: list[str] = Field(default_factory=list)
    notes: str | None = None


class DomainRule(ArtifactModel):
    """A checkable world constraint (physics, fleet logistics). Enters the world ledger
    as a rule, not prose decoration (build-plan A12)."""

    rule_id: str
    statement: str
    domain: str | None = None


class CastSketch(ArtifactModel):
    """An initial cast sketch — the writer's development-notebook character note (§5.1)."""

    entity: EntityRef
    sketch: str
    role: str | None = None


class PremiseDossier(ArtifactModel):
    """The development notebook, not an outline (paper §5.1; Paton 2008).

    Interpreter output produced from Q's messy brief; states what the novel is about,
    what world it inhabits, what tensions it explores, and what domain facts later
    modules may rely on.
    """

    premise: str
    genre: str | None = None
    target_length_words: int | None = None
    themes: list[str] = Field(default_factory=list)
    thematic_questions: list[str] = Field(default_factory=list)
    setting_constraints: list[str] = Field(default_factory=list)
    domain_rules: list[DomainRule] = Field(default_factory=list)
    cast_sketches: list[CastSketch] = Field(default_factory=list)
    ending_pressures: list[str] = Field(default_factory=list)
    quality_profile: QualityProfile | None = None
    provenance: Provenance | None = None


# --------------------------------------------------------------------------- #
# 2. Act landmarks & trajectory constraints (paper §5.2; Porteous — 05 §2)
# --------------------------------------------------------------------------- #


class TrajectoryKind(str, Enum):
    """Porteous & Cavazza declarative trajectory-constraint operators (05 §2)."""

    sometime = "sometime"
    sometime_before = "sometime_before"
    at_end = "at_end"


class TrajectoryConstraint(ArtifactModel):
    """A declarative author-intent constraint held separately from the world model
    (Porteous & Cavazza — reports/build-synthesis/05 §2).

    For `sometime_before`, `reference` names the proposition/landmark that
    `proposition` must precede.
    """

    constraint_id: str
    kind: TrajectoryKind
    proposition: str
    reference: str | None = None


class ActLandmark(ArtifactModel):
    """An act as a landmark-bearing constraint zone, not a mere label (paper §5.2).

    Obligations are hard (build-plan A6); the planner may satisfy them many ways but
    may not ignore them.
    """

    act_id: str
    index: int
    dramatic_function: str | None = None
    word_budget: int | None = None
    turning_point_obligations: list[str] = Field(default_factory=list)
    entering_tensions: list[str] = Field(default_factory=list)
    closure_conditions: list[str] = Field(default_factory=list)
    trajectory_constraints: list[TrajectoryConstraint] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
# 3. Causal event graph, plot units, intentionality frames (paper §5.3; 05 §2)
# --------------------------------------------------------------------------- #


class CausalEvent(ArtifactModel):
    """A node in the causal graph. Every event is typed kernel/satellite — the A1
    importance weight (Chatman/Barthes; build-plan §5)."""

    id: str  # evt_*
    summary: str
    kernel_satellite: KernelSatellite
    story_time: StoryTime | None = None
    agents: list[EntityRef] = Field(default_factory=list)
    location: EntityRef | None = None


class CausalEdgeKind(str, Enum):
    """Relation types between events."""

    enables = "enables"
    prevents = "prevents"
    motivates = "motivates"
    reveals = "reveals"


class CausalEdge(ArtifactModel):
    """A directed relation between two events.

    `counterfactual_necessity` marks a load-bearing dependency: had `source` not
    occurred, `target` would not (Trabasso & van den Broek causal necessity — 05 §2).
    """

    source: str  # evt_*
    target: str  # evt_*
    kind: CausalEdgeKind
    counterfactual_necessity: bool = False


class PlotUnitLabel(ArtifactModel):
    """A Lehnert plot unit typed over a set of event nodes (paper §5.3): competition,
    retaliation, bargain, failed_request, hidden_blessing, reversal, ... (`unit_type`
    is free text in v0)."""

    label_id: str  # pu_*
    unit_type: str
    event_ids: list[str] = Field(default_factory=list)


class IntentionalityStatus(str, Enum):
    """Status of a frame of commitment. `failed`/`abandoned` are required — CPOCL:
    conflict and failure must be representable (05 §2)."""

    planned = "planned"
    active = "active"
    achieved = "achieved"
    failed = "failed"
    abandoned = "abandoned"


class IntentionalityFrame(ArtifactModel):
    """IPOCL frame of commitment (character -> goal -> motivating event -> actions).

    An action with no traceable frame is a character-believability defect (05 §2).
    `status` can record non-executed / failed attempts (CPOCL).
    """

    frame_id: str  # int_*
    character: EntityRef
    goal: str
    motivating_event_id: str | None = None
    actions: list[str] = Field(default_factory=list)
    status: IntentionalityStatus = IntentionalityStatus.planned


class CausalEventGraph(ArtifactModel):
    """The macro-plot backbone: events, counterfactual-necessity edges, plot-unit
    labels, and intentionality frames (paper §5.3).

    Validation targets (not enforced here — these are documents): unbroken kernel
    chain setup->resolution, no unmotivated actions, no dead-end subplots.
    """

    events: list[CausalEvent] = Field(default_factory=list)
    edges: list[CausalEdge] = Field(default_factory=list)
    plot_units: list[PlotUnitLabel] = Field(default_factory=list)
    intentionality_frames: list[IntentionalityFrame] = Field(default_factory=list)
    provenance: Provenance | None = None


# --------------------------------------------------------------------------- #
# 4. Dynamic chapter frontier (paper §5.2; DOME dynamic outline)
# --------------------------------------------------------------------------- #


class ChapterPlan(ArtifactModel):
    """One chapter at implementation grade."""

    chapter_id: str  # ch_*
    index: int
    objective: str
    obligations: list[str] = Field(default_factory=list)
    entering_tensions: list[str] = Field(default_factory=list)
    word_budget: int | None = None


class ChapterFrontier(ArtifactModel):
    """DOME-style dynamic plan: only the next 1-3 chapters at implementation grade,
    regenerated after each accepted chapter against accumulated state (paper §5.2)."""

    act_id: str | None = None
    chapters: list[ChapterPlan] = Field(default_factory=list)
    provenance: Provenance | None = None
