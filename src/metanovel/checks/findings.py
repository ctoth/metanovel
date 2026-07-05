"""The `CheckFinding` contract every symbolic checker emits.

These are the *primary* error detectors (build-plan-2026-07-04.md axiom A4: symbolic
checks detect, the LLM only decomposes). A finding is a located inconsistency over the
typed artifacts, addressed by the ids of the artifacts it implicates rather than char
offsets into prose (contrast `metanovel.evals.findings.Finding`, which is span-based and
operates on drafted text). The two finding shapes are deliberately parallel so both can
later feed one located-defect revision loop (A3).

`check_id` is a stable dotted string (`<checker>.<case>`) so the runner can enable or
disable individual checks per the quality dial (A11), and so downstream tooling can
route findings by id.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel

from metanovel.artifacts.common import StoryTime


class Severity(str, Enum):
    """How the checker classifies a finding.

    error = a hard consistency violation (a revived destroyed object, an interval-overlap
    contradiction, a focalization leak) — should block acceptance;
    warning = a likely defect that needs a human/LLM look (a recovered lost object with no
    on-page recovery, a long-dangling promise);
    info = an advisory observation (a satellite event with no intentionality frame) that is
    frequently fine and is surfaced only for review.
    """

    error = "error"
    warning = "warning"
    info = "info"


class CheckFinding(BaseModel):
    """One located inconsistency emitted by a symbolic checker.

    `subjects` are the artifact ids implicated (fact ids, event ids, entity ids, promise
    ids, chapter ids — whatever the check reasons over); order is meaningful where a check
    relates a pair (e.g. the two contradicting facts, or a `from`/`to` transition).
    `story_time` is the fabula position the finding is anchored to, when one applies.
    """

    check_id: str
    severity: Severity
    subjects: list[str]
    note: str
    story_time: StoryTime | None = None
