"""Promise ledger — the Foreshadow-Trigger-Payoff pool (paper §5; 05 §5).

A persistent pool of open commitments with trigger conditions and scheduled payoffs.
Detects both failure modes: premature payoff (spoils suspense) and missing payoff
(dangling setup). Mean setup->payoff distance is 20.9 sentences (max 230) — far
beyond reliable in-context tracking, which is exactly why an external ledger is
required (Yun 2026 CFPG — reports/build-synthesis/05 §5).
"""

from __future__ import annotations

from enum import Enum

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel, DiscourseSpan, Provenance


class PromiseStatus(str, Enum):
    """Lifecycle of a promise. `codify` gate promotes open->triggered; only triggered
    promises may be paid; unresolved ones may be deliberately abandoned."""

    open = "open"
    triggered = "triggered"
    paid = "paid"
    abandoned = "abandoned"


class PromiseClassification(str, Enum):
    """Whether the promise was deliberately planted by the author or is an inference the
    reader is expected to draw (distinguishes intended debts from emergent ones)."""

    planted = "planted"
    reader_inferred = "reader_inferred"


class Promise(ArtifactModel):
    """An executable Foreshadow-Trigger-Payoff triple (Yun 2026 CFPG — 05 §5).

    - `setup_span` + `latent_proposition`: the foreshadow (the causal debt).
    - `trigger_condition`: when the payoff becomes eligible.
    - `payoff` / `payoff_event_id`: the resolving span/event; both None while open.
    """

    promise_id: str  # prm_*
    setup_span: DiscourseSpan
    latent_proposition: str
    trigger_condition: str
    payoff: DiscourseSpan | None = None
    payoff_event_id: str | None = None
    status: PromiseStatus = PromiseStatus.open
    classification: PromiseClassification = PromiseClassification.planted


class PromiseLedger(ArtifactModel):
    """The persistent Foreshadow Pool of all open (and resolved) commitments."""

    promises: list[Promise] = Field(default_factory=list)
    provenance: Provenance | None = None
