"""Codex adapter wrapping the persistent Codex app-server connection."""

from __future__ import annotations

from typing import Optional

from .base import Adapter
from .codex_connection import CodexConnection


class CodexAdapter(Adapter):
    """Adapter over :class:`CodexConnection` (openai_codex SDK app-server)."""

    backend = "codex"

    def __init__(
        self,
        model: Optional[str] = None,
        working_dir: Optional[str] = None,
        sandbox: Optional[str] = None,
        approval_policy: Optional[str] = None,
        resume_session: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        codex_bin: Optional[str] = None,
    ) -> None:
        super().__init__()
        self._model = model
        self._working_dir = working_dir
        self._sandbox = sandbox
        self._approval_policy = approval_policy
        self._resume_session = resume_session
        self._reasoning_effort = reasoning_effort
        self._codex_bin = codex_bin

    def _make_connection(self) -> CodexConnection:
        return CodexConnection(
            working_dir=self._working_dir,
            resume_session=self._resume_session,
            model=self._model,
            reasoning_effort=self._reasoning_effort,
            approval_policy=self._approval_policy,
            sandbox=self._sandbox,
            codex_bin=self._codex_bin,
        )
