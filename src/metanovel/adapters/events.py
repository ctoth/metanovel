"""Event dataclasses for LLM CLI stream parsing.

Vendored from ``mongoose/bridge/events.py`` (production-tested). Behavior is
preserved; the two MOO-domain dataclasses (``MudOutput``/``UserInput``) that the
connection classes never reference were dropped, since they carry no adapter
behavior and only the shared callback event set below is used here.
"""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class MessageStart:
    """Assistant starts a new message."""
    message_id: str
    role: str


@dataclass
class TextChunk:
    """Text content chunk within a content block."""
    content_index: int
    text: str


@dataclass
class ToolUseStart:
    """Tool use begins."""
    content_index: int
    tool_id: str
    tool_name: str


@dataclass
class ToolUseComplete:
    """Tool use input complete."""
    content_index: int
    tool_id: str
    tool_name: str
    tool_input: Dict[str, Any]


@dataclass
class ToolResult:
    """Tool execution result."""
    tool_use_id: str
    content: str
    is_error: bool


@dataclass
class MessageComplete:
    """Message finished."""
    message_id: str
    stop_reason: str  # "end_turn" | "tool_use"


@dataclass
class SessionInit:
    """Session initialized."""
    session_id: str
