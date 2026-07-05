"""Generation artifacts (paper §5.5, §5.7).

Scene packets (the director's instruction to writers), and the drafts/critiques/
revisions record. Per build-plan A3/A7 every critique names a location + defect +
evidence, and every revision pairs pre/post; candidate sets with rerank scores are
preserved (the load-bearing candidate+rerank mechanism, build-plan §3).

Draft prose itself lives as files in the run directory; these artifacts reference it
by opaque string refs (path or artifact id) rather than embedding the text.
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import (
    ArtifactModel,
    DiscourseSpan,
    EntityRef,
    Provenance,
)

# --------------------------------------------------------------------------- #
# Scene packet (IBSEN director instruction — paper §5.5)
# --------------------------------------------------------------------------- #


class ScenePacket(ArtifactModel):
    """The director's instruction for one scene — objective, participants, setting,
    obligations and citations — without dictating lines (IBSEN; paper §5.5).

    `causal_obligations` reference event ids from the causal graph; `state_citations`
    reference fact ids from the world-state ledger; `active_promise_ids` reference the
    promise ledger.
    """

    scene_id: str  # scn_*
    objective: str
    participants: list[EntityRef] = Field(default_factory=list)
    setting: EntityRef | None = None
    causal_obligations: list[str] = Field(default_factory=list)  # evt_*
    state_citations: list[str] = Field(default_factory=list)  # fact_*
    active_promise_ids: list[str] = Field(default_factory=list)  # prm_*
    constraints: list[str] = Field(default_factory=list)
    provenance: Provenance | None = None


# --------------------------------------------------------------------------- #
# Critiques & revisions (paper §5.7; build-plan A3/A7)
# --------------------------------------------------------------------------- #


class Severity(str, Enum):
    """Critique severity. `blocker` gates acceptance; lower levels are advisory."""

    info = "info"
    minor = "minor"
    major = "major"
    blocker = "blocker"


class Critique(ArtifactModel):
    """A located defect. Feedback must name a location and a defect (build-plan A7);
    grounded revision repairs a concrete defect with retrieved context (A3, R^2 HAR)."""

    critique_id: str  # crit_*
    location: DiscourseSpan
    defect: str
    evidence: str
    severity: Severity = Severity.minor


class RevisionPair(ArtifactModel):
    """A pre/post revision pair grounded in the critiques it addresses (build-plan A3).

    `pre_ref` / `post_ref` are opaque refs (path or artifact id) to the preserved
    draft text.
    """

    pre_ref: str
    post_ref: str
    critique_ids: list[str] = Field(default_factory=list)


class Candidate(ArtifactModel):
    """One draft candidate with its rerank score. `ref` points to preserved text."""

    candidate_id: str  # cand_*
    ref: str
    rerank_score: float | None = None


class CandidateSet(ArtifactModel):
    """A set of 4-8 candidates with rerank scores; the chosen one is recorded but all
    are preserved (candidate+rerank is a load-bearing mechanism — build-plan §3)."""

    candidates: list[Candidate] = Field(default_factory=list)
    chosen_id: str | None = None
    provenance: Provenance | None = None
