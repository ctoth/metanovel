"""SCORE item-state monotonicity over `state.ItemState` histories.

The cheapest high-ROI consistency check (build-plan §5.5; SCORE — 03 §6): categorical
item state changes monotonically. Once destroyed, an object does not become active again
without an explicit on-page cause; a lost object reappearing is suspicious but legal.

`EntityRecord` holds only the object's *current* `item_state`, not a history, so this
checker takes the per-entity sequence of `(StoryTime, ItemState)` transitions that the
orchestrator assembles as it accepts chapters. It reasons purely over the categorical
state machine.

WHAT v0 CAN CATCH
  - Illegal categorical transitions: destroyed -> anything (revived / mutated after
    destruction), lost -> active (recovery), transformed -> active (reversion). These are
    detected from the state sequence alone, no prose needed.

WHAT v0 CANNOT CATCH
  - Whether a *legal-looking* transition is actually justified on the page. lost -> active
    is emitted as a warning precisely because the recovery may be narratively earned or
    may be an error; the checker cannot read the draft to tell which (that is a
    downstream LLM/human judgment).
  - Wrong or missing state extraction: if the extraction pass never records that an object
    was destroyed, no transition exists to flag. Recall is bounded by extraction quality,
    measured later (R1).
  - Semantic identity confusion (two objects sharing a name, an object legitimately
    replaced by a duplicate) — histories are keyed by entity id, so identity is the
    caller's responsibility.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.state import ItemState
from metanovel.checks.findings import CheckFinding, Severity
from metanovel.checks.intervals import story_time_ordinal

# (from_state, to_state) -> (check_id, severity, note-fragment). Any pair absent from this
# table is a legal transition (including same-state and the ordinary
# active -> lost/destroyed/transformed decays).
_RULES: dict[tuple[ItemState, ItemState], tuple[str, Severity, str]] = {
    (ItemState.destroyed, ItemState.active): (
        "items.revived_object",
        Severity.error,
        "revived after being destroyed",
    ),
    (ItemState.destroyed, ItemState.lost): (
        "items.post_destruction_change",
        Severity.error,
        "changed state after being destroyed (destroyed is terminal)",
    ),
    (ItemState.destroyed, ItemState.transformed): (
        "items.post_destruction_change",
        Severity.error,
        "changed state after being destroyed (destroyed is terminal)",
    ),
    (ItemState.lost, ItemState.active): (
        "items.recovered_lost",
        Severity.warning,
        "recovered after being lost — verify an on-page recovery exists",
    ),
    (ItemState.transformed, ItemState.active): (
        "items.reverted_transformation",
        Severity.warning,
        "reverted to active after being transformed — verify on-page",
    ),
}


def check_item_monotonicity(
    histories: Mapping[str, Sequence[tuple[StoryTime, ItemState]]],
) -> list[CheckFinding]:
    """Flag illegal SCORE state transitions per entity.

    `histories` maps `entity_id -> [(story_time, item_state), ...]`. Each history is
    sorted by story time, then consecutive states are checked against `_RULES`. The
    finding's `story_time` is the time of the offending (destination) state.
    """
    findings: list[CheckFinding] = []
    for entity_id, history in histories.items():
        ordered = sorted(history, key=lambda pair: story_time_ordinal(pair[0]))
        for (_, prev_state), (to_time, next_state) in zip(ordered, ordered[1:]):
            rule = _RULES.get((prev_state, next_state))
            if rule is None:
                continue
            check_id, severity, fragment = rule
            findings.append(
                CheckFinding(
                    check_id=check_id,
                    severity=severity,
                    subjects=[entity_id],
                    note=f"Object {entity_id} {fragment} "
                    f"({prev_state.value} -> {next_state.value}).",
                    story_time=to_time,
                )
            )
    return findings
