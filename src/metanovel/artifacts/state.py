"""State-layer artifacts — the world-state ledger (paper §5.4; 03-memory five layers).

Novel-length consistency is at least five problems; no single representation covers
them (reports/build-synthesis/03 TL;DR). The ledger is a layered store, each layer
earning its place by preventing a distinct, empirically-documented failure:

    (a) EntityRecord      — typed attrs + categorical item state (SCORE)
    (b) AtomicFact        — pre/post facts with validity intervals (FACTTRACK)
    (c) CharacterKnowledge — per-character epistemic state (CoSER thought channel)
    (d) CharacterAffect   — emotion/motivation (Brahman, MLD-EA)
    (e) SalienceIndex     — Zwaan's five dimensions (Indexter)
    (f) ActiveThreat      — endangered plans/goals (paper §5.4)
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import (
    ArtifactModel,
    Confidence,
    DiscourseSpan,
    EntityRef,
    Provenance,
    StoryTime,
)

# --------------------------------------------------------------------------- #
# (a) Canonical entity records — SCORE item state (03 §6)
# --------------------------------------------------------------------------- #


class ItemState(str, Enum):
    """SCORE categorical item state. Monotonic constraint: destroyed/lost/transformed
    do not return to `active` without an explicit narrative cause — the cheapest
    high-ROI consistency check (reports/build-synthesis/03 §6)."""

    active = "active"
    lost = "lost"
    destroyed = "destroyed"
    transformed = "transformed"


class EntityRecord(ArtifactModel):
    """A canonical entity with typed attributes. `item_state` applies to objects and
    prevents revived-dead-object errors (SCORE — 03 §6)."""

    entity: EntityRef
    attributes: dict[str, str] = Field(default_factory=dict)
    item_state: ItemState | None = None
    first_seen: StoryTime | None = None
    last_updated: StoryTime | None = None


# --------------------------------------------------------------------------- #
# (b) Time-aware atomic facts — FACTTRACK pre/post + validity interval (03 §6)
# --------------------------------------------------------------------------- #


class PreOrPost(str, Enum):
    """FACTTRACK directional fact: a pre-fact holds before an event, a post-fact after."""

    pre = "pre"
    post = "post"


class AtomicFact(ArtifactModel):
    """A directional atomic fact with a validity interval over story time.

    Contradiction detection = interval overlap on both checkpoints (FACTTRACK —
    reports/build-synthesis/03 §6). The validity interval is expressed as StoryTime
    bounds rather than FACTTRACK's normalized [0,1] floats so it stays diffable.
    """

    fact_id: str  # fact_*
    statement: str
    subject: EntityRef
    pre_or_post: PreOrPost
    valid_from: StoryTime | None = None
    valid_until: StoryTime | None = None
    source: DiscourseSpan | None = None
    confidence: Confidence | None = None
    # Structured decomposition (v0.1): enables symbolic contradiction detection.
    # Free-text-only facts have ZERO contradiction recall by construction
    # (checks/facts.py honesty note); the extraction pass should populate these.
    # `predicate` is a stable key ("location", "alive", "owner"); `negated` flips it.
    predicate: str | None = None
    value: str | None = None
    negated: bool = False


# --------------------------------------------------------------------------- #
# (c) Epistemic layer — who knows what (CoSER thought channel; Yu — 03 §2)
# --------------------------------------------------------------------------- #


class TruthStatus(str, Enum):
    """Truth-status of a private belief, evaluated against the fabula. Enables dramatic
    irony and unreliable narration (a false belief held with conviction)."""

    true = "true"
    false = "false"
    unknown = "unknown"
    contested = "contested"


class PrivateBelief(ArtifactModel):
    """A belief a character privately holds, tagged with its truth-status vs the fabula."""

    proposition: str
    truth_status: TruthStatus = TruthStatus.unknown


class CharacterKnowledge(ArtifactModel):
    """Per-character epistemic state: known fact ids + private beliefs.

    Prevents information leakage in non-linear narration — a character must not "know"
    what they never witnessed (Yu fabula-then-syuzhet — 03 §2).
    """

    character: EntityRef
    known_fact_ids: list[str] = Field(default_factory=list)
    private_beliefs: list[PrivateBelief] = Field(default_factory=list)
    as_of: StoryTime | None = None


# --------------------------------------------------------------------------- #
# (d) Emotional / motivational layer (Brahman arcs; MLD-EA — 03 §2)
# --------------------------------------------------------------------------- #


class CharacterAffect(ArtifactModel):
    """Emotional/motivational state: arc valence, active goals, active fears (paper §5.4).

    Prevents flat affect and unmotivated action. `valence` is a -1..1 arc reading.
    """

    character: EntityRef
    valence: float | None = Field(default=None, ge=-1.0, le=1.0)
    active_goals: list[str] = Field(default_factory=list)
    fears: list[str] = Field(default_factory=list)
    as_of: StoryTime | None = None


# --------------------------------------------------------------------------- #
# (e) Salience index — Zwaan's five dimensions (Indexter — 03 §5)
# --------------------------------------------------------------------------- #


class SalienceIndex(ArtifactModel):
    """Zwaan's five situation-model dimensions per event, each scored 0-1.

    Used as a retrieval prior and a foreground/compress signal (Indexter — 03 §5).
    The five dimensions are empirically independent predictors of reader event-linking.
    """

    event_id: str  # evt_*
    time: float = Field(ge=0.0, le=1.0)
    space: float = Field(ge=0.0, le=1.0)
    protagonist: float = Field(ge=0.0, le=1.0)
    causality: float = Field(ge=0.0, le=1.0)
    intentionality: float = Field(ge=0.0, le=1.0)


# --------------------------------------------------------------------------- #
# (f) Active-threats table (paper §5.4)
# --------------------------------------------------------------------------- #


class ActiveThreat(ArtifactModel):
    """An endangered plan/goal. The ledger tracks not only "what is true" but "what
    plans are under threat" — a chapter can be factually consistent and dramatically
    dead (paper §5.4). `status` is free text in v0 (e.g. open/escalating/resolved).
    """

    threat_id: str  # thr_*
    endangered_goal: str
    endangering_factor: str | None = None
    characters: list[EntityRef] = Field(default_factory=list)
    stakes: str | None = None
    status: str | None = None


# --------------------------------------------------------------------------- #
# Container
# --------------------------------------------------------------------------- #


class WorldStateLedger(ArtifactModel):
    """The layered state store (paper §5.4; 03-memory five layers + threats).

    `narrative_perspective` is first-class because perspective (1st vs 3rd person)
    determines valid social-network topology — a checker must be perspective-aware or
    it flags correct structure as wrong (Elson — 03 §2).
    """

    entities: list[EntityRecord] = Field(default_factory=list)
    facts: list[AtomicFact] = Field(default_factory=list)
    character_knowledge: list[CharacterKnowledge] = Field(default_factory=list)
    character_affect: list[CharacterAffect] = Field(default_factory=list)
    salience: list[SalienceIndex] = Field(default_factory=list)
    threats: list[ActiveThreat] = Field(default_factory=list)
    narrative_perspective: str | None = None
    provenance: Provenance | None = None
