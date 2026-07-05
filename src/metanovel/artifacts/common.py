"""Shared primitives for metanovel v0 artifact schemas.

Every artifact is a typed, versioned document on disk (build-plan-2026-07-04.md §2).
These models are *documents*: they carry no behavior beyond validation and JSON
(de)serialization. All cross-artifact references are plain string ids with the
conventions documented on `EntityRef` and the individual artifacts.

ID conventions (documented once, used everywhere):
    evt_*   causal event            fact_*  atomic fact
    prm_*   promise                 chr_*   character
    obj_*   object                  loc_*   location
    fac_*   faction                 ent_*   generic entity
    scn_*   scene                   ch_*    chapter
    act_*   act                     thr_*   active threat
    pu_*    plot-unit label         int_*   intentionality frame
    crit_*  critique                cand_*  draft candidate
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Self

from pydantic import BaseModel, ConfigDict, Field


class ArtifactModel(BaseModel):
    """Base for every artifact model.

    Sets `extra="forbid"` (build-plan §2: schemas are frozen contracts, unknown keys
    are bugs) and provides the shared JSON file (de)serialization helpers so every
    container can be persisted into the run directory.
    """

    model_config = ConfigDict(extra="forbid")

    def to_json_file(self, path: str | Path) -> None:
        """Write this artifact to `path` as indented UTF-8 JSON."""
        Path(path).write_text(self.model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def from_json_file(cls, path: str | Path) -> Self:
        """Load and validate an artifact of this type from a JSON file."""
        return cls.model_validate_json(Path(path).read_text(encoding="utf-8"))


class EntityKind(str, Enum):
    """Coarse type of a referenced entity."""

    character = "character"
    object = "object"
    location = "location"
    faction = "faction"
    other = "other"


class KernelSatellite(str, Enum):
    """Chatman/Barthes importance typing — the A1 importance weight (build-plan §5).

    kernel = load-bearing branching event (removal breaks story logic);
    satellite = removable elaboration (permission to be quiet).
    """

    kernel = "kernel"
    satellite = "satellite"


class EntityRef(ArtifactModel):
    """Reference to a world entity by id. `id` follows the chr_/obj_/loc_/fac_/ent_
    conventions above; `name` is a display convenience, not the identity."""

    id: str
    kind: EntityKind = EntityKind.other
    name: str | None = None


class StoryTime(ArtifactModel):
    """Position in *fabula* time — where an event sits in chronological story order.

    Distinct from discourse/telling order (see `DiscourseSpan`); the fabula/discourse
    split is the story-layer separation from reports/build-synthesis/05 §1.
    Ordinal chapter/scene indices anchor the timeline; `in_world_timestamp` is an
    optional free-form in-world clock/date string (caller-supplied).
    """

    chapter_index: int
    scene_index: int | None = None
    in_world_timestamp: str | None = None


class DiscourseSpan(ArtifactModel):
    """Anchor into the telling (discourse order): chapter / scene / paragraph.

    Used to locate setups, payoffs, and critiques in the produced prose.
    """

    chapter: int | None = None
    scene: int | None = None
    paragraph: int | None = None
    note: str | None = None


class Provenance(ArtifactModel):
    """Which pipeline step produced an artifact, with what model.

    `timestamp` is a caller-supplied string (ISO 8601 by convention). There are no
    `datetime.now()` defaults anywhere in these schemas (build-plan §2): time is
    injected by the orchestrator so runs are reproducible and diffable.
    """

    step: str
    model: str | None = None
    timestamp: str | None = None
    note: str | None = None


class Confidence(ArtifactModel):
    """Scalar 0-1 confidence with an optional basis note.

    Attached to LLM-decomposed facts/edges: the LLM decomposes and scores, the
    symbolic layer detects (build-plan A4).
    """

    value: float = Field(ge=0.0, le=1.0)
    basis: str | None = None
