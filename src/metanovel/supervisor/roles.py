"""Role → adapter wiring for the supervisor (build-plan §7 subscription runtime; A5).

The loop asks for an adapter by role ("planner" / "drafter" / "judge" / "extractor");
this module lazily builds one per role from an injected ``adapter_factory`` and caches it
for the whole run, so a role reuses a single persistent connection (build-plan §7: one
connection per role instance) and every adapter is closed at run end.

``adapter_factory`` is ``Callable[[str], Adapter]`` — the single seam the tests exploit to
inject fakes. :func:`default_adapter_factory` builds real :class:`ClaudeAdapter`s per the
config's per-role backend map (A5: routing is a throughput/cost lever, not a plot-diversity
one, so only claude is wired here; other backends are a later experiment).
"""

from __future__ import annotations

from typing import Callable

from metanovel.adapters.base import Adapter

from .config import RunConfig

AdapterFactory = Callable[[str], Adapter]


def default_adapter_factory(config: RunConfig, *, working_dir: str | None = None) -> AdapterFactory:
    """Build a factory that returns a fresh :class:`ClaudeAdapter` per role.

    Only the ``claude`` backend is wired (build-plan §7 default). A role configured for a
    different backend raises, rather than silently falling back — routing is an explicit
    experiment (C6), not an accident.
    """
    from metanovel.adapters import ClaudeAdapter

    def factory(role: str) -> Adapter:
        backend = config.backend_for(role)
        if backend != "claude":
            raise NotImplementedError(
                f"role {role!r} requests backend {backend!r}; only 'claude' is wired "
                "in default_adapter_factory (multi-backend routing is the C6 experiment)"
            )
        # Model is pinned explicitly — never inherit the CLI session default.
        # (2026-07-08: unpinned adapters inherited the user's session model — Fable —
        # and burned its quota for every pipeline call. Default is sonnet.)
        return ClaudeAdapter(
            working_dir=working_dir,
            allowed_tools=[],
            model=config.model_for(role),
        )

    return factory


class RoleAdapters:
    """Lazily instantiates and caches one adapter per role; closes them all at run end."""

    def __init__(self, factory: AdapterFactory) -> None:
        self._factory = factory
        self._cache: dict[str, Adapter] = {}

    def get(self, role: str) -> Adapter:
        adapter = self._cache.get(role)
        if adapter is None:
            adapter = self._factory(role)
            self._cache[role] = adapter
        return adapter

    def close_all(self) -> None:
        for adapter in self._cache.values():
            close = getattr(adapter, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:  # pragma: no cover - defensive: one bad close must not mask others
                    pass
        self._cache.clear()

    def __enter__(self) -> "RoleAdapters":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close_all()
