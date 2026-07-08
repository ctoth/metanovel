"""Claude adapter wrapping the persistent Claude CLI connection."""

from __future__ import annotations

from typing import Optional

from .base import Adapter
from .claude_connection import ClaudeConnection


class ClaudeAdapter(Adapter):
    """Adapter over :class:`ClaudeConnection` (stream-json stdin/stdout)."""

    backend = "claude"

    def __init__(
        self,
        # Default pinned to sonnet — an unpinned adapter inherits the user's CLI
        # session default (Fable during 2026-07 runs) and burns its quota. Pass an
        # explicit model to override; pass model=None ONLY if you truly want the
        # session default.
        model: Optional[str] = "sonnet",
        working_dir: Optional[str] = None,
        permission_mode: str = "default",
        resume_session: Optional[str] = None,
        max_budget_usd: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        allowed_tools: Optional[list[str]] = None,
        add_dirs: Optional[list[str]] = None,
    ) -> None:
        super().__init__()
        self._model = model
        self._working_dir = working_dir
        self._permission_mode = permission_mode
        self._resume_session = resume_session
        self._max_budget_usd = max_budget_usd
        self._reasoning_effort = reasoning_effort
        self._allowed_tools = allowed_tools
        self._add_dirs = add_dirs

    def _make_connection(self) -> ClaudeConnection:
        return ClaudeConnection(
            permission_mode=self._permission_mode,
            working_dir=self._working_dir,
            resume_session=self._resume_session,
            model=self._model,
            reasoning_effort=self._reasoning_effort,
            max_budget_usd=self._max_budget_usd,
            allowed_tools=self._allowed_tools,
            add_dirs=self._add_dirs,
        )
