"""Extraction-pass result models — the LLM's per-chapter decomposition (build-plan A4).

The forward extraction pass reads a just-written chapter and DECOMPOSES it into typed
atoms (facts, entity/item-state deltas, knowledge/affect deltas, event and promise
candidates). It does *not* detect contradictions — that is the job of `checks/`
(A4: the LLM is a decomposer, not a judge). Everything extracted is applied to the
ledger; the symbolic checkers flag conflicts afterwards.

The result reuses the frozen state/control/promise artifact models verbatim; it adds
only the thin delta wrappers narrative extraction needs (item-state transitions,
per-character knowledge deltas). Ids emitted by the LLM are *local* placeholders;
`ids.py` rewrites them to global `fact_`/`evt_`/`prm_` ids continued from the prior
ledger (deterministic, no randomness).
"""

from __future__ import annotations

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel, EntityRef, StoryTime
from metanovel.artifacts.control import CausalEvent
from metanovel.artifacts.promises import Promise
from metanovel.artifacts.state import (
    AtomicFact,
    CharacterAffect,
    EntityRecord,
    ItemState,
    PrivateBelief,
)


class ExtractionError(RuntimeError):
    """Raised when the adapter fails to produce a valid extraction for a segment.

    Fail-loud channel (build-plan A9): a backend/timeout/validation failure surfaces
    as this error rather than a partial or invented result.
    """


class ItemStateTransition(ArtifactModel):
    """A categorical item-state change observed in the chapter (SCORE — state §a).

    `at` is the story-time the transition is observed; left optional so the LLM need
    not know the chapter index — the pass backfills it from the chapter's `StoryTime`.
    """

    entity_id: str
    to_state: ItemState
    at: StoryTime | None = None


class EntityUpdates(ArtifactModel):
    """New canonical entities plus item-state transitions extracted from the chapter."""

    new_entities: list[EntityRecord] = Field(default_factory=list)
    item_state_transitions: list[ItemStateTransition] = Field(default_factory=list)


class KnowledgeDelta(ArtifactModel):
    """Per-character epistemic delta: facts the character learned + new private beliefs.

    `learned_fact_ids` reference `AtomicFact.fact_id`s — either new facts from this same
    extraction (local ids, rewritten by `ids.py`) or facts already in the prior ledger.
    """

    character: EntityRef
    learned_fact_ids: list[str] = Field(default_factory=list)
    new_beliefs: list[PrivateBelief] = Field(default_factory=list)
    as_of: StoryTime | None = None


class ExtractionResult(ArtifactModel):
    """One chapter decomposed into ledger-ready atoms (build-plan §3 extract step).

    The March `novel_world_state_keeper` predecessor emitted chapter_summary /
    stable_facts / characters / causal_commitments / state_conflicts; this is the
    schema-typed successor mapping those onto the frozen v0 artifact models.
    """

    chapter_summary: str
    new_facts: list[AtomicFact] = Field(default_factory=list)
    entity_updates: EntityUpdates = Field(default_factory=EntityUpdates)
    knowledge_deltas: list[KnowledgeDelta] = Field(default_factory=list)
    affect_deltas: list[CharacterAffect] = Field(default_factory=list)
    event_candidates: list[CausalEvent] = Field(default_factory=list)
    promise_candidates: list[Promise] = Field(default_factory=list)
    extraction_notes: list[str] = Field(default_factory=list)
