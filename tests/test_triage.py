"""Promise-triage pass tests — the codify gate that finally moves promise statuses.

`triage_promises` applies LLM verdicts under strict legal-transition rules (illegal ignored,
adapter failure fails loud); `endgame_release` is the deterministic final-quarter backstop.
A `FakeAdapter` returns scripted verdicts by echoing a canned `PromiseTriageResponse` JSON so
the transition logic is exercised without a live model.
"""

from __future__ import annotations

import json
import logging
import time

import pytest

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.artifacts.common import DiscourseSpan, StoryTime
from metanovel.artifacts.promises import (
    Promise,
    PromiseLedger,
    PromiseStatus,
)
from metanovel.extraction.triage import (
    PromiseTriageResponse,
    TriageError,
    endgame_release,
    triage_promises,
)


# --------------------------------------------------------------------------- #
# Fakes / fixtures
# --------------------------------------------------------------------------- #


class FakeAdapter(Adapter):
    """Returns a scripted verdict list as a validated PromiseTriageResponse.

    `error` forces the adapter to fail (the fail-loud path). `verdicts` is the raw list of
    verdict dicts to echo back regardless of prompt.
    """

    backend = "faketriage"

    def __init__(self, verdicts: list[dict] | None = None, *, error: str | None = None) -> None:
        super().__init__()
        self._verdicts = verdicts or []
        self._error = error
        self.calls = 0

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):  # noqa: ANN001
        self.calls += 1
        now = time.time()
        if self._error is not None:
            return AdapterResult(self.backend, "s", "", None, now, now, 0.0, self._error, 0)
        text = json.dumps({"verdicts": self._verdicts})
        parsed, error = parse_and_validate(text, schema)
        return AdapterResult(self.backend, "s", text, parsed, now, now, 0.0, error, 0)


def _promise(pid: str, status: PromiseStatus = PromiseStatus.open) -> Promise:
    return Promise(
        promise_id=pid,
        setup_span=DiscourseSpan(chapter=1),
        latent_proposition=f"proposition {pid}",
        trigger_condition=f"trigger {pid}",
        status=status,
    )


def _ledger(*promises: Promise) -> PromiseLedger:
    return PromiseLedger(promises=list(promises))


def _story_time(chapter: int = 2) -> StoryTime:
    return StoryTime(chapter_index=chapter)


def _triage(adapter, ledger, *, remaining=5, chapter=2):
    return triage_promises(
        adapter,
        ledger,
        chapter_summary="the audit tightens",
        chapter_text_tail="the officer reached for the manifest",
        story_time=_story_time(chapter),
        remaining_chapters=remaining,
        timeout_s=10,
    )


# --------------------------------------------------------------------------- #
# triage_promises — legal transitions
# --------------------------------------------------------------------------- #


def test_legal_transition_open_to_triggered_is_applied():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.open))
    adapter = FakeAdapter([{"promise_id": "prm_0001", "new_status": "triggered"}])

    out = _triage(adapter, ledger)

    assert out.promises[0].status is PromiseStatus.triggered
    assert adapter.calls == 1
    # Input ledger is never mutated.
    assert ledger.promises[0].status is PromiseStatus.open


def test_paid_verdict_sets_payoff_span_never_event_id():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.triggered))
    adapter = FakeAdapter(
        [{"promise_id": "prm_0001", "new_status": "paid",
          "evidence": "the crate is opened on the page", "payoff_chapter": 4}]
    )

    out = _triage(adapter, ledger, chapter=5)
    paid = out.promises[0]

    assert paid.status is PromiseStatus.paid
    assert paid.payoff == DiscourseSpan(chapter=4, note="the crate is opened on the page")
    assert paid.payoff_event_id is None


def test_paid_without_payoff_chapter_anchors_to_current_chapter():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.triggered))
    adapter = FakeAdapter([{"promise_id": "prm_0001", "new_status": "paid"}])

    out = _triage(adapter, ledger, chapter=7)

    assert out.promises[0].payoff is not None
    assert out.promises[0].payoff.chapter == 7  # fell back to story_time.chapter_index


def test_triggered_may_demote_back_to_open():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.triggered))
    adapter = FakeAdapter(
        [{"promise_id": "prm_0001", "new_status": "open", "evidence": "fired in error"}]
    )

    out = _triage(adapter, ledger)

    assert out.promises[0].status is PromiseStatus.open


# --------------------------------------------------------------------------- #
# triage_promises — illegal / ignored verdicts
# --------------------------------------------------------------------------- #


def test_illegal_transition_from_terminal_status_is_ignored_and_noted(caplog):
    # One live promise makes the call happen; the LLM then hallucinates verdicts for the
    # terminal promises (which were never sent to it) — those must be caught and ignored.
    ledger = _ledger(
        _promise("prm_0001", PromiseStatus.open),
        _promise("prm_0002", PromiseStatus.paid),
        _promise("prm_0003", PromiseStatus.abandoned),
    )
    adapter = FakeAdapter(
        [
            {"promise_id": "prm_0001", "new_status": "triggered"},
            {"promise_id": "prm_0002", "new_status": "open"},
            {"promise_id": "prm_0003", "new_status": "triggered"},
        ]
    )

    with caplog.at_level(logging.WARNING):
        out = _triage(adapter, ledger)

    # The legal verdict applied; the terminal ones are immutable and ignored.
    assert out.promises[0].status is PromiseStatus.triggered
    assert out.promises[1].status is PromiseStatus.paid
    assert out.promises[2].status is PromiseStatus.abandoned
    assert caplog.text.count("illegal transition") == 2


def test_verdict_for_unknown_promise_id_is_ignored_and_noted(caplog):
    ledger = _ledger(_promise("prm_0001", PromiseStatus.open))
    adapter = FakeAdapter([{"promise_id": "prm_9999", "new_status": "triggered"}])

    with caplog.at_level(logging.WARNING):
        out = _triage(adapter, ledger)

    assert out.promises[0].status is PromiseStatus.open  # untouched
    assert "unknown promise id" in caplog.text


def test_no_open_or_triggered_promises_skips_the_llm_call():
    ledger = _ledger(
        _promise("prm_0001", PromiseStatus.paid),
        _promise("prm_0002", PromiseStatus.abandoned),
    )
    adapter = FakeAdapter([{"promise_id": "prm_0001", "new_status": "open"}])

    out = _triage(adapter, ledger)

    assert adapter.calls == 0  # nothing eligible — no wasted call
    assert out is ledger


# --------------------------------------------------------------------------- #
# triage_promises — fail loud (A9)
# --------------------------------------------------------------------------- #


def test_adapter_error_fails_loud():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.open))
    adapter = FakeAdapter(error="backend error: boom")

    with pytest.raises(TriageError, match="promise triage failed"):
        _triage(adapter, ledger)


# --------------------------------------------------------------------------- #
# endgame_release — deterministic final-quarter backstop
# --------------------------------------------------------------------------- #


def test_endgame_release_promotes_only_open_promises_in_final_quarter():
    ledger = _ledger(
        _promise("prm_0001", PromiseStatus.open),
        _promise("prm_0002", PromiseStatus.triggered),
        _promise("prm_0003", PromiseStatus.paid),
    )
    # total 10, threshold = max(1, round(2.5)) = 2; remaining 2 <= 2 -> fires.
    out = endgame_release(ledger, remaining_chapters=2, total_chapters=10)

    assert out.promises[0].status is PromiseStatus.triggered  # open -> triggered
    assert out.promises[1].status is PromiseStatus.triggered  # unchanged
    assert out.promises[2].status is PromiseStatus.paid        # unchanged


def test_endgame_release_is_a_noop_before_the_final_quarter():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.open))
    # threshold = 2; remaining 3 > 2 -> does not fire.
    out = endgame_release(ledger, remaining_chapters=3, total_chapters=10)

    assert out is ledger
    assert out.promises[0].status is PromiseStatus.open


def test_endgame_release_returns_same_ledger_when_nothing_open():
    ledger = _ledger(_promise("prm_0001", PromiseStatus.triggered))
    out = endgame_release(ledger, remaining_chapters=0, total_chapters=4)

    assert out is ledger  # in final quarter, but no open promise to move
