"""Epistemic-boundary checks over `state.CharacterKnowledge` and intentionality frames.

Two distinct guards (build-plan §5.4 epistemic layer; Yu fabula-then-syuzhet — 03 §2):

  (a) Focalization leak: prose focalized through a character must not reference facts that
      character does not (yet) know. Given the scene focalizer and the fact ids a draft's
      extraction referenced, flag any referenced fact outside the focalizer's known set.

  (b) Acting on knowledge one lacks: a character pursuing a goal whose motivating event
      they could not know is a believability defect. NOTE the deliberate non-error: a
      `PrivateBelief` with truth_status=false is drama (dramatic irony / an honest
      mistake), never flagged here.

WHAT v0 CAN CATCH
  - (a) A focalizer referencing a fact id absent from their `known_fact_ids`, given the
    scene's focalizer and the draft's referenced fact ids (both from the extraction pass).
  - (b) With a supplied `event_known_to` witness map, a character acting on a motivating
    event they are not among the knowers of (error). Without that map, the weaker fallback:
    an executed frame (active/achieved) with NO motivating event recorded at all (warning).

WHAT v0 CANNOT CATCH
  - (a) Whether the *prose itself* leaks knowledge beyond the fact ids the extractor
    surfaced — the check trusts the extraction's referenced-fact list; a leak the extractor
    missed is invisible here.
  - (a) Missing focalizer knowledge record: if no `CharacterKnowledge` exists for the
    focalizer we cannot judge leaks and emit a single info note instead of silently passing.
  - (b) Event/fact id mismatch: `known_fact_ids` are fact ids while motivating events are
    event ids, so membership can only be tested through the caller-supplied
    `event_known_to` map. Without it, precise "acted on an event they didn't witness"
    detection is not possible in v0.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.control import IntentionalityFrame, IntentionalityStatus
from metanovel.artifacts.state import CharacterKnowledge
from metanovel.checks.findings import CheckFinding, Severity

LEAK_CHECK_ID = "knowledge.focalization_leak"
NO_FOCALIZER_RECORD_CHECK_ID = "knowledge.focalizer_unknown"
ACTS_ON_UNKNOWN_CHECK_ID = "knowledge.acts_on_unknown_event"

_EXECUTED_STATUSES = (IntentionalityStatus.active, IntentionalityStatus.achieved)


def check_focalization_leak(
    focalizer_id: str,
    referenced_fact_ids: Iterable[str],
    knowledge: list[CharacterKnowledge],
    *,
    story_time: StoryTime | None = None,
) -> list[CheckFinding]:
    """Flag facts a draft references that the scene's focalizer does not know.

    `referenced_fact_ids` are the fact ids the extraction pass found in the draft;
    `knowledge` is the ledger's per-character knowledge. Returns one finding per leaked
    fact, plus (if the focalizer has no knowledge record) a single info finding since
    leaks cannot then be judged.
    """
    record = next(
        (k for k in knowledge if k.character.id == focalizer_id),
        None,
    )
    if record is None:
        return [
            CheckFinding(
                check_id=NO_FOCALIZER_RECORD_CHECK_ID,
                severity=Severity.info,
                subjects=[focalizer_id],
                note=(
                    f"No knowledge record for focalizer {focalizer_id}; cannot check for "
                    "focalization leaks in this scene."
                ),
                story_time=story_time,
            )
        ]
    known = set(record.known_fact_ids)
    findings: list[CheckFinding] = []
    for fact_id in referenced_fact_ids:
        if fact_id not in known:
            findings.append(
                CheckFinding(
                    check_id=LEAK_CHECK_ID,
                    severity=Severity.error,
                    subjects=[focalizer_id, fact_id],
                    note=(
                        f"Scene focalized through {focalizer_id} references fact "
                        f"{fact_id}, which is not in that character's known set "
                        "(focalization leak)."
                    ),
                    story_time=story_time or record.as_of,
                )
            )
    return findings


def check_acting_on_unknown(
    frames: list[IntentionalityFrame],
    *,
    event_known_to: Mapping[str, set[str]] | None = None,
) -> list[CheckFinding]:
    """Flag characters acting on a motivating event they could not know.

    With `event_known_to` (event_id -> set of character ids who know it), an executed
    frame whose character is not among the motivating event's knowers is an error. Without
    it, the fallback flags any executed frame that records no motivating event at all
    (warning): the action has no traceable cause the character can be acting on.
    """
    findings: list[CheckFinding] = []
    for frame in frames:
        if frame.status not in _EXECUTED_STATUSES:
            continue
        char_id = frame.character.id
        if frame.motivating_event_id is None:
            findings.append(
                CheckFinding(
                    check_id=ACTS_ON_UNKNOWN_CHECK_ID,
                    severity=Severity.warning,
                    subjects=[frame.frame_id, char_id],
                    note=(
                        f"{char_id} is executing goal '{frame.goal}' "
                        f"(frame {frame.frame_id}) with no motivating event recorded — "
                        "cannot confirm the character acts on something they know."
                    ),
                )
            )
            continue
        if event_known_to is None:
            continue
        knowers = event_known_to.get(frame.motivating_event_id, set())
        if char_id not in knowers:
            findings.append(
                CheckFinding(
                    check_id=ACTS_ON_UNKNOWN_CHECK_ID,
                    severity=Severity.error,
                    subjects=[frame.frame_id, char_id, frame.motivating_event_id],
                    note=(
                        f"{char_id} acts on goal '{frame.goal}' motivated by "
                        f"{frame.motivating_event_id}, but is not among that event's "
                        "knowers (acting on knowledge they lack)."
                    ),
                )
            )
    return findings
