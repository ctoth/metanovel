"""LLM backend adapters for metanovel.

Vendored from the production-tested mongoose bridge connection classes and
wrapped behind a synchronous :class:`Adapter` contract that returns an
:class:`AdapterResult`. See :mod:`metanovel.adapters.base` for the run() semantics
(persistent connection reuse, prompt-enforced JSON schema, single repair retry).
"""

from .antigravity import AntigravityAdapter
from .base import Adapter, AdapterResult, parse_and_validate, schema_instruction
from .claude import ClaudeAdapter
from .claude_connection import ClaudeCallbacks
from .codex import CodexAdapter

__all__ = [
    "Adapter",
    "AdapterResult",
    "AntigravityAdapter",
    "ClaudeAdapter",
    "ClaudeCallbacks",
    "CodexAdapter",
    "parse_and_validate",
    "schema_instruction",
]
