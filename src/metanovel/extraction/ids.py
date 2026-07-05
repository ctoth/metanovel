"""Deterministic id assignment for extracted atoms (no randomness, no timestamps).

The LLM emits *local* placeholder ids (e.g. ``f1``, ``e1``, ``p1``) within a single
segment's output; this module rewrites them to global, zero-padded ids
(``fact_0004``, ``evt_0001``, ``prm_0002``) with counters continued from the prior
ledger. References that point at newly-created facts (``KnowledgeDelta.learned_fact_ids``)
are remapped in lockstep; references that don't match a new local id are left untouched
(they name facts already in the prior ledger).

Known v0 limitation: the fact counter continues from the prior `WorldStateLedger`, but
that container holds no events or promises, so the event/promise counters restart at 0
per call. A future orchestrator that also carries the causal graph and promise ledger
should seed :class:`IdCounters` from their maxima; :func:`assign_ids` accepts an explicit
counter for exactly that reason.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from metanovel.artifacts.state import WorldStateLedger

from .models import ExtractionResult

_TRAILING_INT = re.compile(r"(\d+)$")


def _max_index(ids: list[str], prefix: str) -> int:
    """Largest trailing integer among ids sharing `prefix` (0 if none)."""
    highest = 0
    for value in ids:
        if value and value.startswith(prefix):
            match = _TRAILING_INT.search(value)
            if match:
                highest = max(highest, int(match.group(1)))
    return highest


@dataclass
class IdCounters:
    """Running maxima already assigned. `assign_ids` advances these in place so the
    caller can thread one counter set across a chapter's segments."""

    fact: int = 0
    event: int = 0
    promise: int = 0


def counters_from_ledger(prior: WorldStateLedger | None) -> IdCounters:
    """Seed counters from a prior ledger's fact ids (events/promises restart at 0)."""
    if prior is None:
        return IdCounters()
    return IdCounters(fact=_max_index([f.fact_id for f in prior.facts], "fact_"))


def _fmt(prefix: str, n: int) -> str:
    return f"{prefix}{n:04d}"


def assign_ids(result: ExtractionResult, counters: IdCounters) -> ExtractionResult:
    """Return a copy of `result` with global ids; advance `counters` in place.

    Pure with respect to `result` (no field of the input is mutated); `counters` is the
    intentional running-state side effect.
    """
    fact_map: dict[str, str] = {}
    new_facts = []
    for fact in result.new_facts:
        counters.fact += 1
        gid = _fmt("fact_", counters.fact)
        fact_map[fact.fact_id] = gid
        new_facts.append(fact.model_copy(update={"fact_id": gid}))

    new_events = []
    for event in result.event_candidates:
        counters.event += 1
        new_events.append(event.model_copy(update={"id": _fmt("evt_", counters.event)}))

    new_promises = []
    for promise in result.promise_candidates:
        counters.promise += 1
        new_promises.append(
            promise.model_copy(update={"promise_id": _fmt("prm_", counters.promise)})
        )

    new_knowledge = [
        kd.model_copy(
            update={"learned_fact_ids": [fact_map.get(fid, fid) for fid in kd.learned_fact_ids]}
        )
        for kd in result.knowledge_deltas
    ]

    return result.model_copy(
        update={
            "new_facts": new_facts,
            "event_candidates": new_events,
            "promise_candidates": new_promises,
            "knowledge_deltas": new_knowledge,
        }
    )
