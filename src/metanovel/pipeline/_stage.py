"""Shared plumbing for the planning-pipeline stages (build-plan §3, Phase 3).

Every stage is the same shape: render a prompt, run a dependency-injected
:class:`~metanovel.adapters.base.Adapter` against a frozen artifact schema, and
fail loud on any backend/validation failure (A9 — nothing partial or invented is
returned). Provenance is filled in code, not trusted from the model, so runs stay
reproducible and diffable (build-plan §2: no ``datetime.now()`` in schemas).
"""

from __future__ import annotations

from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

from metanovel.adapters.base import AdapterResult
from metanovel.artifacts.common import Provenance

T = TypeVar("T", bound=BaseModel)


class AdapterLike(Protocol):
    """The single method the stages depend on (the base Adapter contract)."""

    backend: str

    def run(
        self,
        prompt: str,
        system_prompt: str | None = None,
        schema: Any | None = None,
        timeout_s: float = 300,
    ) -> AdapterResult: ...


class PipelineError(RuntimeError):
    """A planning stage could not produce a valid artifact.

    Fail-loud channel (build-plan A9): a backend/timeout/validation failure surfaces
    as this error rather than a degenerate or invented artifact.
    """


def run_schema(
    adapter: AdapterLike,
    prompt: str,
    schema: type[T],
    *,
    step: str,
    timeout_s: float = 300,
) -> T:
    """Run one adapter turn against ``schema``; raise :class:`PipelineError` on failure.

    Returns the validated model instance (never ``None``). The adapter itself already
    issues one repair retry (see ``Adapter.run``); this only enforces the contract.
    """
    outcome = adapter.run(prompt, schema=schema, timeout_s=timeout_s)
    if outcome.error is not None or outcome.parsed is None:
        raise PipelineError(
            f"{step} failed: {outcome.error or 'no parsed result'}"
        )
    if not isinstance(outcome.parsed, schema):  # pragma: no cover - schema guarantees type
        raise PipelineError(
            f"{step}: adapter returned {type(outcome.parsed).__name__}, "
            f"expected {schema.__name__}"
        )
    return outcome.parsed


def provenance(
    step: str,
    adapter: AdapterLike | None = None,
    *,
    model: str | None = None,
    timestamp: str | None = None,
    note: str | None = None,
) -> Provenance:
    """Build a :class:`Provenance` for a stage output.

    ``model`` defaults to the adapter's backend name (e.g. ``"claude"``) when an
    adapter is supplied and no explicit model is given.
    """
    resolved = model or (getattr(adapter, "backend", None) if adapter else None)
    return Provenance(step=step, model=resolved, timestamp=timestamp, note=note)
