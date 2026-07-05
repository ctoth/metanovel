"""Promise-triage pass — advance the Foreshadow-Trigger-Payoff pool each chapter.

The forward extraction pass (:mod:`metanovel.extraction.pass_`) only ever *adds* open
promise candidates to the pool. Nothing promotes them, so without this pass every promise
stays ``open`` forever: the premature-payoff guard (DO-NOT-PAY-EARLY) never lifts, no payoff
is ever permitted, and a novel-length run can never pay off its own setups — the promise
channel's "state is decorative" failure. This pass runs Yun 2026's CFPG **Select-Generate-
Update** loop's *update* half: a ``codify`` gate that promotes ``triggered``, retires
``paid``/``abandoned``, and can demote a mis-fired ``triggered`` back to ``open``. It
distinguishes the two CFPG failure modes — premature payoff (fired early) and missing payoff
(dangling) — and is deliberately CONSERVATIVE about triggering (05 §5).

Two knobs move the pool:

- :func:`triage_promises` — one LLM call per chapter returning per-promise verdicts, applied
  under strict legal-transition rules (illegal verdicts ignored + logged, adapter failure
  fails loud per A9). Only the LLM sets ``paid`` (it must witness the resolution on the page).
- :func:`endgame_release` — a deterministic, no-LLM backstop: once the run enters its final
  quarter, every still-``open`` promise is force-promoted to ``triggered`` so late payoffs
  become eligible. By then Barthes' "distortion" has finished stretching — forbidding a
  payoff this late is worse than allowing one.
"""

from __future__ import annotations

import json
import logging

from pydantic import Field

from metanovel.adapters.base import Adapter
from metanovel.artifacts.common import ArtifactModel, DiscourseSpan, StoryTime
from metanovel.artifacts.promises import Promise, PromiseLedger, PromiseStatus

from .pass_ import _PROMPT_PATH  # reuse the extraction prompt-dir anchor

logger = logging.getLogger(__name__)

_TRIAGE_PROMPT_PATH = _PROMPT_PATH.parent / "promise-triage.md"

# Legal *changes* per current status (a no-op verdict, new == current, is always allowed and
# applied silently). ``paid``/``abandoned`` are terminal: any change is illegal and ignored.
_LEGAL_TRANSITIONS: dict[PromiseStatus, set[PromiseStatus]] = {
    PromiseStatus.open: {PromiseStatus.triggered, PromiseStatus.paid, PromiseStatus.abandoned},
    PromiseStatus.triggered: {PromiseStatus.paid, PromiseStatus.abandoned, PromiseStatus.open},
    PromiseStatus.paid: set(),
    PromiseStatus.abandoned: set(),
}


class TriageError(RuntimeError):
    """Raised when the adapter fails to produce a valid triage verdict.

    Fail-loud channel (build-plan A9): a backend/timeout/validation failure surfaces here
    rather than silently leaving the pool un-triaged.
    """


class PromiseVerdict(ArtifactModel):
    """One promise's triage outcome from the LLM.

    ``payoff_chapter`` is honoured only for a ``paid`` verdict (it anchors the payoff span);
    ``evidence`` is a short quote/reason and is logged, never invented into the artifact.
    """

    promise_id: str
    new_status: PromiseStatus
    evidence: str = ""
    payoff_chapter: int | None = None


class PromiseTriageResponse(ArtifactModel):
    """The LLM's per-promise verdicts for one chapter's triage pass."""

    verdicts: list[PromiseVerdict] = Field(default_factory=list)


def _promises_json(promises: list[Promise]) -> str:
    """Render the open/triggered promises the LLM must rule on (id + the fields it needs)."""
    payload = [
        {
            "promise_id": p.promise_id,
            "latent_proposition": p.latent_proposition,
            "trigger_condition": p.trigger_condition,
            "status": p.status.value,
        }
        for p in promises
    ]
    return json.dumps(payload, ensure_ascii=False)


def _load_prompt(
    *,
    promises_json: str,
    chapter_index: int,
    chapter_summary: str,
    chapter_text_tail: str,
    remaining_chapters: int,
) -> str:
    template = _TRIAGE_PROMPT_PATH.read_text(encoding="utf-8")
    replacements = {
        "{{promises_json}}": promises_json,
        "{{chapter_index}}": str(chapter_index),
        "{{chapter_summary}}": chapter_summary,
        "{{chapter_text_tail}}": chapter_text_tail,
        "{{remaining_chapters}}": str(remaining_chapters),
    }
    for token, value in replacements.items():
        template = template.replace(token, value)
    return template


def _apply_verdict(promise: Promise, verdict: PromiseVerdict, current_chapter: int) -> Promise:
    """Return ``promise`` with the verdict's legal transition applied.

    A ``paid`` verdict sets a payoff :class:`DiscourseSpan` (anchored to ``payoff_chapter``
    or the current chapter) with the evidence as its note; ``payoff_event_id`` is never
    invented. Other transitions only change the status.
    """
    if verdict.new_status is PromiseStatus.paid:
        chapter = verdict.payoff_chapter or current_chapter
        note = verdict.evidence.strip() or None
        return promise.model_copy(
            update={
                "status": PromiseStatus.paid,
                "payoff": DiscourseSpan(chapter=chapter, note=note),
            }
        )
    return promise.model_copy(update={"status": verdict.new_status})


def triage_promises(
    adapter: Adapter,
    promises: PromiseLedger,
    *,
    chapter_summary: str,
    chapter_text_tail: str,
    story_time: StoryTime,
    remaining_chapters: int,
    timeout_s: float = 300,
) -> PromiseLedger:
    """Advance the promise pool from this chapter's evidence via one LLM triage call.

    Sends every ``open``/``triggered`` promise (paid/abandoned are terminal) with this
    chapter's summary and the tail of its prose, and applies the returned verdicts under
    :data:`_LEGAL_TRANSITIONS`. Illegal transitions and verdicts for unknown ids are ignored
    with a logged warning; an adapter/validation failure raises :class:`TriageError` (A9).
    Returns a new :class:`PromiseLedger`; the input is never mutated.
    """
    live = [p for p in promises.promises if p.status in (PromiseStatus.open, PromiseStatus.triggered)]
    if not live:
        return promises  # nothing eligible to triage — skip the call

    prompt = _load_prompt(
        promises_json=_promises_json(live),
        chapter_index=story_time.chapter_index,
        chapter_summary=chapter_summary,
        chapter_text_tail=chapter_text_tail,
        remaining_chapters=remaining_chapters,
    )
    outcome = adapter.run(prompt, schema=PromiseTriageResponse, timeout_s=timeout_s)
    if outcome.error is not None or outcome.parsed is None:
        raise TriageError(
            f"promise triage failed (chapter {story_time.chapter_index}): "
            f"{outcome.error or 'no parsed result'}"
        )
    response = outcome.parsed
    if not isinstance(response, PromiseTriageResponse):  # pragma: no cover - schema guarantees type
        raise TriageError(
            f"adapter returned {type(response).__name__}, expected PromiseTriageResponse"
        )

    by_id = {p.promise_id: p for p in promises.promises}
    verdict_by_id: dict[str, PromiseVerdict] = {}
    for verdict in response.verdicts:
        promise = by_id.get(verdict.promise_id)
        if promise is None:
            logger.warning(
                "promise triage: verdict for unknown promise id %r (chapter %d) — ignored",
                verdict.promise_id, story_time.chapter_index,
            )
            continue
        if verdict.new_status is not promise.status and (
            verdict.new_status not in _LEGAL_TRANSITIONS[promise.status]
        ):
            logger.warning(
                "promise triage: illegal transition %s -> %s for %s (chapter %d) — ignored",
                promise.status.value, verdict.new_status.value, promise.promise_id,
                story_time.chapter_index,
            )
            continue
        verdict_by_id[verdict.promise_id] = verdict

    updated = [
        _apply_verdict(p, verdict_by_id[p.promise_id], story_time.chapter_index)
        if p.promise_id in verdict_by_id and verdict_by_id[p.promise_id].new_status is not p.status
        else p
        for p in promises.promises
    ]
    return promises.model_copy(update={"promises": updated})


def endgame_release(
    promises: PromiseLedger, *, remaining_chapters: int, total_chapters: int
) -> PromiseLedger:
    """Force still-``open`` promises to ``triggered`` once the run enters its final quarter.

    Deterministic, no LLM: fires when ``remaining_chapters <= max(1, round(total_chapters *
    0.25))``. A late payoff beats a dangling setup this close to the end (05 §5). Returns a
    new ledger; only ``open`` promises move.
    """
    threshold = max(1, round(total_chapters * 0.25))
    if remaining_chapters > threshold:
        return promises

    updated: list[Promise] = []
    changed = False
    for p in promises.promises:
        if p.status is PromiseStatus.open:
            logger.info(
                "endgame release: promise %s -> triggered (final act)", p.promise_id
            )
            updated.append(p.model_copy(update={"status": PromiseStatus.triggered}))
            changed = True
        else:
            updated.append(p)
    if not changed:
        return promises
    return promises.model_copy(update={"promises": updated})
