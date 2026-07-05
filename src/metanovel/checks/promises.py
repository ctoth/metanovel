"""Foreshadow-Trigger-Payoff pool checks over `promises.PromiseLedger`.

Setup->payoff distance runs to hundreds of sentences (Yun 2026 CFPG — 05 §5), far beyond
reliable in-context tracking, which is why the ledger exists. This checker enforces the
promise lifecycle over the ledger's *current* state.

WHAT v0 CAN CATCH
  - dangling_setup: an `open` promise whose setup is more than `dangling_after_chapters`
    old relative to `current_chapter` (warning), or any `open`/`triggered` promise still
    unresolved at end of book (`at_end=True`, error).
  - premature_payoff: a promise that carries a payoff (span or event id) while its status
    is still `open` — the payoff exists but the promise never advanced past `open`.
  - stale_trigger: a `triggered` promise with no payoff after `stale_trigger_after_chapters`
    (warning), or still unpaid at end of book (error).
  - paid_without_payoff: a `paid` promise carrying neither payoff span nor payoff event id.

WHAT v0 CANNOT CATCH
  - True status *history*. `Promise` records only its current `status`, not the states it
    passed through, so "payoff present but never triggered" is approximated as "payoff
    present while status is still `open`". A promise that was correctly triggered, paid,
    then edited back to a stale `paid` state without a payoff is caught by
    paid_without_payoff, but out-of-order transitions that leave a consistent-looking final
    status are invisible. A real event-log-backed lifecycle would tighten this.
  - Whether a payoff *actually pays off* the setup on the page (semantic adequacy) — only
    the presence of a payoff span/event is checked, not its content.
  - Age when `setup_span.chapter` or `current_chapter` is unknown: age-based checks
    (dangling, stale_trigger) simply do not fire without both numbers; only the `at_end`
    and structural checks run.
"""

from __future__ import annotations

from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.promises import Promise, PromiseLedger, PromiseStatus
from metanovel.checks.findings import CheckFinding, Severity

DANGLING_CHECK_ID = "promises.dangling_setup"
PREMATURE_PAYOFF_CHECK_ID = "promises.premature_payoff"
STALE_TRIGGER_CHECK_ID = "promises.stale_trigger"
PAID_WITHOUT_PAYOFF_CHECK_ID = "promises.paid_without_payoff"


def _has_payoff(promise: Promise) -> bool:
    return promise.payoff is not None or promise.payoff_event_id is not None


def _setup_time(promise: Promise) -> StoryTime | None:
    chapter = promise.setup_span.chapter
    if chapter is None:
        return None
    return StoryTime(chapter_index=chapter, scene_index=promise.setup_span.scene)


def check_promises(
    ledger: PromiseLedger,
    *,
    current_chapter: int | None = None,
    at_end: bool = False,
    dangling_after_chapters: int = 3,
    stale_trigger_after_chapters: int = 2,
) -> list[CheckFinding]:
    """Run all promise-pool checks over the ledger.

    `current_chapter` enables age-based checks; `at_end=True` promotes unresolved
    promises to errors (the book is over — nothing more can pay them off).
    """
    findings: list[CheckFinding] = []
    for promise in ledger.promises:
        findings += _check_one(
            promise,
            current_chapter=current_chapter,
            at_end=at_end,
            dangling_after_chapters=dangling_after_chapters,
            stale_trigger_after_chapters=stale_trigger_after_chapters,
        )
    return findings


def _age(promise: Promise, current_chapter: int | None) -> int | None:
    setup_chapter = promise.setup_span.chapter
    if setup_chapter is None or current_chapter is None:
        return None
    return current_chapter - setup_chapter


def _check_one(
    promise: Promise,
    *,
    current_chapter: int | None,
    at_end: bool,
    dangling_after_chapters: int,
    stale_trigger_after_chapters: int,
) -> list[CheckFinding]:
    findings: list[CheckFinding] = []
    setup_time = _setup_time(promise)
    age = _age(promise, current_chapter)

    if promise.status is PromiseStatus.open:
        if _has_payoff(promise):
            findings.append(
                CheckFinding(
                    check_id=PREMATURE_PAYOFF_CHECK_ID,
                    severity=Severity.error,
                    subjects=[promise.promise_id],
                    note=(
                        f"Promise {promise.promise_id} carries a payoff while still "
                        "'open' — the payoff appears before the promise was triggered "
                        "(premature payoff)."
                    ),
                    story_time=setup_time,
                )
            )
        if at_end:
            findings.append(
                CheckFinding(
                    check_id=DANGLING_CHECK_ID,
                    severity=Severity.error,
                    subjects=[promise.promise_id],
                    note=(
                        f"Promise {promise.promise_id} is still open at end of book "
                        "(dangling setup, never paid off)."
                    ),
                    story_time=setup_time,
                )
            )
        elif age is not None and age > dangling_after_chapters:
            findings.append(
                CheckFinding(
                    check_id=DANGLING_CHECK_ID,
                    severity=Severity.warning,
                    subjects=[promise.promise_id],
                    note=(
                        f"Promise {promise.promise_id} has been open for {age} chapters "
                        f"(> {dangling_after_chapters}) with no payoff (dangling setup)."
                    ),
                    story_time=setup_time,
                )
            )

    elif promise.status is PromiseStatus.triggered and not _has_payoff(promise):
        if at_end:
            findings.append(
                CheckFinding(
                    check_id=STALE_TRIGGER_CHECK_ID,
                    severity=Severity.error,
                    subjects=[promise.promise_id],
                    note=(
                        f"Promise {promise.promise_id} was triggered but never paid off "
                        "by end of book."
                    ),
                    story_time=setup_time,
                )
            )
        elif age is not None and age > stale_trigger_after_chapters:
            findings.append(
                CheckFinding(
                    check_id=STALE_TRIGGER_CHECK_ID,
                    severity=Severity.warning,
                    subjects=[promise.promise_id],
                    note=(
                        f"Promise {promise.promise_id} has been triggered for {age} "
                        f"chapters (> {stale_trigger_after_chapters}) with no payoff."
                    ),
                    story_time=setup_time,
                )
            )

    elif promise.status is PromiseStatus.paid and not _has_payoff(promise):
        findings.append(
            CheckFinding(
                check_id=PAID_WITHOUT_PAYOFF_CHECK_ID,
                severity=Severity.error,
                subjects=[promise.promise_id],
                note=(
                    f"Promise {promise.promise_id} is marked paid but records neither a "
                    "payoff span nor a payoff event id."
                ),
                story_time=setup_time,
            )
        )
    return findings
