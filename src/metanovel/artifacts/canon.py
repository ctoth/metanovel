"""Layered canon (paper §5; 05 §7).

The reader's world-knowledge stack, ordered by precedence, plus the accidental-vs-
intentional contradiction distinction so a continuity checker never "fixes" a
deliberate unreliable-narrator move (Lewis minimal departure; Ryan 2025 —
reports/build-synthesis/05 §7). v0 is deliberately thin; the distinction flag is
what matters (build-plan §2 artifact 7).
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel, DiscourseSpan, Provenance


class CanonLayerKind(str, Enum):
    """The minimal-departure default stack (Ryan 2025 — 05 §7). Genre defaults override
    actual-world defaults where they conflict; source canon applies to series work."""

    fictional_actual = "fictional_actual"
    actual_default = "actual_default"
    genre_default = "genre_default"
    source_canon = "source_canon"


class CanonLayer(ArtifactModel):
    """One layer of the default stack. `precedence` orders conflict resolution: higher
    wins (e.g. genre_default overrides actual_default). `facts` are free-text in v0."""

    kind: CanonLayerKind
    precedence: int
    facts: list[str] = Field(default_factory=list)


class ContradictionKind(str, Enum):
    """accidental contradictions are repaired; intentional ones are preserved — the
    checker must not "fix" a deliberate move (Ryan 2025 — 05 §7)."""

    accidental = "accidental"
    intentional = "intentional"


class ContradictionFlag(ArtifactModel):
    """A flagged contradiction with its accidental/intentional disposition."""

    flag_id: str
    description: str
    kind: ContradictionKind
    involved_layers: list[CanonLayerKind] = Field(default_factory=list)
    span: DiscourseSpan | None = None


class LayeredCanon(ArtifactModel):
    """The layered canon: default-stack layers + contradiction flags (paper §5)."""

    layers: list[CanonLayer] = Field(default_factory=list)
    contradiction_flags: list[ContradictionFlag] = Field(default_factory=list)
    provenance: Provenance | None = None
