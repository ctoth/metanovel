"""Antigravity adapter wrapping the PTY-backed agy print-mode connection."""

from __future__ import annotations

from typing import Callable, Optional

from .antigravity_connection import AntigravityConnection, AntigravityRunResult
from .base import Adapter


class AntigravityAdapter(Adapter):
    """Adapter over :class:`AntigravityConnection` (agy --print under a PTY)."""

    backend = "antigravity"

    def __init__(
        self,
        model: Optional[str] = None,
        working_dir: Optional[str] = None,
        sandbox: Optional[str] = None,
        approval_policy: Optional[str] = None,
        resume_session: Optional[str] = None,
        print_timeout: Optional[str] = None,
        antigravity_bin: Optional[str] = None,
        runner: Optional[Callable[..., AntigravityRunResult]] = None,
    ) -> None:
        super().__init__()
        self._model = model
        self._working_dir = working_dir
        self._sandbox = sandbox
        self._approval_policy = approval_policy
        self._resume_session = resume_session
        self._print_timeout = print_timeout
        self._antigravity_bin = antigravity_bin
        self._runner = runner

    def _make_connection(self) -> AntigravityConnection:
        return AntigravityConnection(
            working_dir=self._working_dir,
            resume_session=self._resume_session,
            model=self._model,
            sandbox=self._sandbox,
            approval_policy=self._approval_policy,
            antigravity_bin=self._antigravity_bin,
            print_timeout=self._print_timeout,
            runner=self._runner,
        )
