"""Dramatic-pressure check over `state.ActiveThreat` + `control.ChapterFrontier`.

A chapter can be factually consistent and still dramatically dead (paper §5.4): if none of
its obligations engage an endangered plan, there is no pressure on the page. This flags
chapters that touch no *active* threat.

WHAT v0 CAN CATCH
  - With `chapter_threat_links` supplied (chapter_id -> set of threat ids the orchestrator
    asserts the chapter engages), a chapter that engages no active threat (warning). This
    is the reliable path.
  - Without links, a coarse fallback: a chapter whose objective/obligations/entering-tensions
    text shares no significant word with any active threat's goal, endangering factor, or id.

WHAT v0 CANNOT CATCH / CAVEATS
  - No artifact carries an explicit chapter->threat reference, so the fallback is
    keyword-overlap and is genuinely weak: it will miss a chapter that raises pressure with
    different vocabulary, and can be fooled by incidental word matches. Prefer supplying
    `chapter_threat_links`. This is a *pressure* heuristic, not a consistency proof.
  - "Active" is inferred from the free-text `ActiveThreat.status` (None = active; a small
    set of closed-ish words counts as inactive); an unusual status string will be treated
    as active.
  - Whether pressure is *felt* by the reader is not measurable here — that is Layer C
    tension-curve territory (build-plan §4), not a symbolic check.
"""

from __future__ import annotations

import re
from collections.abc import Mapping

from metanovel.artifacts.control import ChapterFrontier, ChapterPlan
from metanovel.artifacts.state import ActiveThreat
from metanovel.checks.findings import CheckFinding, Severity

INERT_CHAPTER_CHECK_ID = "threats.inert_chapter"

# Free-text ActiveThreat.status values that mean the threat is no longer live.
_INACTIVE_STATUSES = {"resolved", "closed", "dropped", "defused", "neutralized", "past"}
_WORD_RE = re.compile(r"[a-z]{4,}")


def _is_active(threat: ActiveThreat) -> bool:
    if threat.status is None:
        return True
    return threat.status.strip().casefold() not in _INACTIVE_STATUSES


def _threat_keywords(threat: ActiveThreat) -> set[str]:
    words: set[str] = {threat.threat_id.casefold()}
    for field in (threat.endangered_goal, threat.endangering_factor, threat.stakes):
        if field:
            words.update(_WORD_RE.findall(field.casefold()))
    return words


def _chapter_text(chapter: ChapterPlan) -> str:
    parts = [chapter.objective, *chapter.obligations, *chapter.entering_tensions]
    return " ".join(parts).casefold()


def check_inert_chapters(
    frontier: ChapterFrontier,
    threats: list[ActiveThreat],
    *,
    chapter_threat_links: Mapping[str, set[str]] | None = None,
) -> list[CheckFinding]:
    """Flag frontier chapters that engage no active threat (see module docstring)."""
    active = [t for t in threats if _is_active(t)]
    active_ids = {t.threat_id for t in active}
    findings: list[CheckFinding] = []

    for chapter in frontier.chapters:
        if chapter_threat_links is not None:
            engaged = chapter_threat_links.get(chapter.chapter_id, set()) & active_ids
        else:
            text = _chapter_text(chapter)
            text_words = set(_WORD_RE.findall(text)) | {
                w for w in text.split() if w  # include short/id tokens verbatim
            }
            engaged = {
                t.threat_id
                for t in active
                if _threat_keywords(t) & text_words
            }
        if not engaged:
            findings.append(
                CheckFinding(
                    check_id=INERT_CHAPTER_CHECK_ID,
                    severity=Severity.warning,
                    subjects=[chapter.chapter_id],
                    note=(
                        f"Chapter {chapter.chapter_id} engages no active threat — "
                        "dramatically inert (factually fine, no pressure)."
                    ),
                )
            )
    return findings
