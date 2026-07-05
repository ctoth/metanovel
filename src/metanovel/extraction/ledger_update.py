"""Pure ledger update: fold an :class:`ExtractionResult` into a `WorldStateLedger`.

`apply` produces a NEW ledger; the prior is never mutated. It appends facts, adds/updates
entity records and item states, and merges knowledge/affect deltas. It does NOT resolve
conflicts (build-plan A4: detection belongs to `checks/`) — everything is applied and the
checkers flag whatever contradicts. An item-state transition on an unknown entity creates
a minimal stub record so the monotonicity checker can still see the object (v0 weakness:
the stub carries only id + state; the checker, not this pass, decides if the jump is legal).
"""

from __future__ import annotations

from metanovel.artifacts.common import EntityKind, EntityRef
from metanovel.artifacts.state import (
    CharacterKnowledge,
    EntityRecord,
    WorldStateLedger,
)

from .models import ExtractionResult


def apply(prior: WorldStateLedger, result: ExtractionResult) -> WorldStateLedger:
    """Return a new ledger with `result` folded in; `prior` is left unchanged."""
    entities = {e.entity.id: e.model_copy(deep=True) for e in prior.entities}

    # New / updated canonical entities (union attributes; incoming values win).
    for record in result.entity_updates.new_entities:
        existing = entities.get(record.entity.id)
        if existing is None:
            entities[record.entity.id] = record.model_copy(deep=True)
        else:
            entities[record.entity.id] = existing.model_copy(
                update={
                    "attributes": {**existing.attributes, **record.attributes},
                    "item_state": record.item_state or existing.item_state,
                    "last_updated": record.last_updated or existing.last_updated,
                }
            )

    # Item-state transitions (stub-create when the entity is unknown).
    for transition in result.entity_updates.item_state_transitions:
        existing = entities.get(transition.entity_id)
        if existing is None:
            entities[transition.entity_id] = EntityRecord(
                entity=EntityRef(id=transition.entity_id, kind=EntityKind.object),
                item_state=transition.to_state,
                first_seen=transition.at,
                last_updated=transition.at,
            )
        else:
            entities[transition.entity_id] = existing.model_copy(
                update={"item_state": transition.to_state, "last_updated": transition.at}
            )

    facts = [f.model_copy(deep=True) for f in prior.facts]
    facts.extend(f.model_copy(deep=True) for f in result.new_facts)

    # Merge per-character knowledge deltas into the epistemic layer.
    knowledge = {ck.character.id: ck.model_copy(deep=True) for ck in prior.character_knowledge}
    for delta in result.knowledge_deltas:
        existing = knowledge.get(delta.character.id)
        if existing is None:
            knowledge[delta.character.id] = CharacterKnowledge(
                character=delta.character.model_copy(deep=True),
                known_fact_ids=list(delta.learned_fact_ids),
                private_beliefs=[b.model_copy(deep=True) for b in delta.new_beliefs],
                as_of=delta.as_of,
            )
        else:
            union_ids = list(dict.fromkeys([*existing.known_fact_ids, *delta.learned_fact_ids]))
            knowledge[delta.character.id] = existing.model_copy(
                update={
                    "known_fact_ids": union_ids,
                    "private_beliefs": [
                        *existing.private_beliefs,
                        *(b.model_copy(deep=True) for b in delta.new_beliefs),
                    ],
                    "as_of": delta.as_of or existing.as_of,
                }
            )

    # Affect: latest snapshot per character wins.
    affect = {a.character.id: a.model_copy(deep=True) for a in prior.character_affect}
    for delta in result.affect_deltas:
        affect[delta.character.id] = delta.model_copy(deep=True)

    return WorldStateLedger(
        entities=list(entities.values()),
        facts=facts,
        character_knowledge=list(knowledge.values()),
        character_affect=list(affect.values()),
        salience=[s.model_copy(deep=True) for s in prior.salience],
        threats=[t.model_copy(deep=True) for t in prior.threats],
        narrative_perspective=prior.narrative_perspective,
        provenance=prior.provenance.model_copy(deep=True) if prior.provenance else None,
    )
