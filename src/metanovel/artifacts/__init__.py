"""metanovel v0 artifact schemas.

Typed, versioned documents on disk — the spine of the system (build-plan-2026-07-04.md
§2). Every model forbids extra fields and can round-trip through JSON via
`ArtifactModel.to_json_file` / `from_json_file`. These are documents: no behavior
beyond validation.
"""

from metanovel.artifacts.canon import (
    CanonLayer,
    CanonLayerKind,
    ContradictionFlag,
    ContradictionKind,
    LayeredCanon,
)
from metanovel.artifacts.common import (
    ArtifactModel,
    Confidence,
    DiscourseSpan,
    EntityKind,
    EntityRef,
    KernelSatellite,
    Provenance,
    StoryTime,
)
from metanovel.artifacts.control import (
    ActLandmark,
    CastSketch,
    CausalEdge,
    CausalEdgeKind,
    CausalEvent,
    CausalEventGraph,
    ChapterFrontier,
    ChapterPlan,
    DomainRule,
    IntentionalityFrame,
    IntentionalityStatus,
    PlotUnitLabel,
    PremiseDossier,
    QualityProfile,
    TrajectoryConstraint,
    TrajectoryKind,
)
from metanovel.artifacts.discourse import (
    Anachrony,
    ClaimEvidencePair,
    DiscourseModeMix,
    DurationMode,
    Frequency,
    NarrativeOrder,
    PlanForNarrating,
    StyleBible,
    StyleDimension,
    StyleFeatureCard,
    TensionCurve,
    TensionPoint,
    VoiceCard,
)
from metanovel.artifacts.generation import (
    Candidate,
    CandidateSet,
    Critique,
    RevisionPair,
    ScenePacket,
    Severity,
)
from metanovel.artifacts.promises import (
    Promise,
    PromiseClassification,
    PromiseLedger,
    PromiseStatus,
)
from metanovel.artifacts.state import (
    ActiveThreat,
    AtomicFact,
    CharacterAffect,
    CharacterKnowledge,
    EntityRecord,
    ItemState,
    PreOrPost,
    PrivateBelief,
    SalienceIndex,
    TruthStatus,
    WorldStateLedger,
)

__all__ = [
    # common
    "ArtifactModel",
    "Confidence",
    "DiscourseSpan",
    "EntityKind",
    "EntityRef",
    "KernelSatellite",
    "Provenance",
    "StoryTime",
    # control
    "ActLandmark",
    "CastSketch",
    "CausalEdge",
    "CausalEdgeKind",
    "CausalEvent",
    "CausalEventGraph",
    "ChapterFrontier",
    "ChapterPlan",
    "DomainRule",
    "IntentionalityFrame",
    "IntentionalityStatus",
    "PlotUnitLabel",
    "PremiseDossier",
    "QualityProfile",
    "TrajectoryConstraint",
    "TrajectoryKind",
    # state
    "ActiveThreat",
    "AtomicFact",
    "CharacterAffect",
    "CharacterKnowledge",
    "EntityRecord",
    "ItemState",
    "PreOrPost",
    "PrivateBelief",
    "SalienceIndex",
    "TruthStatus",
    "WorldStateLedger",
    # promises
    "Promise",
    "PromiseClassification",
    "PromiseLedger",
    "PromiseStatus",
    # discourse
    "Anachrony",
    "DiscourseModeMix",
    "DurationMode",
    "Frequency",
    "NarrativeOrder",
    "PlanForNarrating",
    "StyleBible",
    "ClaimEvidencePair",
    "StyleDimension",
    "StyleFeatureCard",
    "TensionCurve",
    "TensionPoint",
    "VoiceCard",
    # generation
    "Candidate",
    "CandidateSet",
    "Critique",
    "RevisionPair",
    "ScenePacket",
    "Severity",
    # canon
    "CanonLayer",
    "CanonLayerKind",
    "ContradictionFlag",
    "ContradictionKind",
    "LayeredCanon",
]
