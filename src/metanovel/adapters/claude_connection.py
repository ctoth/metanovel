"""Claude CLI connection with persistent stdin for multi-turn conversation.

Vendored from ``mongoose/bridge/claude_connection.py`` (production-tested).
Behavior is preserved verbatim; only this origin note was added. The connection
drives a persistent ``claude --print --input-format stream-json
--output-format stream-json`` subprocess and normalizes stream-json events onto
the shared :class:`ClaudeCallbacks` callback set.
"""

import json
import subprocess
import shutil
import os
import logging
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass

log = logging.getLogger(__name__)

from .events import (
    MessageStart,
    TextChunk,
    ToolUseStart,
    ToolUseComplete,
    ToolResult,
    MessageComplete,
    SessionInit,
)


@dataclass
class ClaudeCallbacks:
    """Callbacks for Claude events."""
    on_session_init: Optional[Callable[[SessionInit], None]] = None
    on_message_start: Optional[Callable[[MessageStart], None]] = None
    on_text_chunk: Optional[Callable[[TextChunk], None]] = None
    on_tool_use_start: Optional[Callable[[ToolUseStart], None]] = None
    on_tool_use_complete: Optional[Callable[[ToolUseComplete], None]] = None
    on_tool_result: Optional[Callable[[ToolResult], None]] = None
    on_message_complete: Optional[Callable[[MessageComplete], None]] = None
    on_context_reset: Optional[Callable[[], None]] = None  # Called after compact/resume


class ClaudeConnection:
    """Persistent connection to Claude CLI."""

    display_name = "Claude"
    uses_stdio_reader = True

    def __init__(
        self,
        permission_mode: str = "default",
        working_dir: Optional[str] = None,
        resume_session: Optional[str] = None,
        model: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        max_budget_usd: Optional[str] = None,
        allowed_tools: Optional[List[str]] = None,
        add_dirs: Optional[List[str]] = None,
    ):
        self.claude_path = shutil.which("claude")
        if not self.claude_path:
            raise RuntimeError("Claude CLI not found in PATH")

        self.permission_mode = permission_mode
        self.working_dir = working_dir
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.max_budget_usd = max_budget_usd
        self.allowed_tools = allowed_tools or []
        self.add_dirs = add_dirs or []
        self.process: Optional[subprocess.Popen] = None
        self.session_id: Optional[str] = resume_session
        self.callbacks = ClaudeCallbacks()

        # Parsing state
        self._content_blocks: Dict[int, Dict[str, Any]] = {}
        self._partial_tool_inputs: Dict[int, str] = {}
        self._current_message_id: Optional[str] = None
        self._current_stop_reason: Optional[str] = None

        # Deduplication: track message IDs already processed via streaming
        # to skip duplicate assistant messages
        self._streamed_message_ids: set[str] = set()

        # Turn-level dedup: track ALL assistant message IDs processed this turn
        # Cleared on 'result' event. Prevents same message ID being processed twice.
        self._processed_message_ids: set[str] = set()

        # Turn management - don't send while Claude is processing
        self._ready_for_input = True
        self._pending_messages: List[str] = []

    def start(self, system_prompt: Optional[str] = None) -> None:
        """Start Claude CLI subprocess."""
        cmd: List[str] = [
            self.claude_path,
            "--print",
            "--output-format", "stream-json",
            "--input-format", "stream-json",  # Multi-turn streaming input!
            "--verbose",
            "--permission-mode", self.permission_mode,
        ]

        if self.model:
            cmd.extend(["--model", self.model])

        if self.reasoning_effort:
            cmd.extend(["--effort", self.reasoning_effort])

        if self.max_budget_usd:
            cmd.extend(["--max-budget-usd", self.max_budget_usd])

        # Add directories to allow file access
        for dir_path in self.add_dirs:
            cmd.extend(["--add-dir", dir_path])

        # Add allowed tools (bare names like "Write", "Read", "Edit")
        if self.allowed_tools:
            cmd.extend(["--allowedTools", " ".join(self.allowed_tools)])

        # Resume existing session if we have one
        if self.session_id:
            cmd.extend(["--resume", self.session_id])

        if system_prompt:
            # Use append to add our MOO context to the default system prompt
            cmd.extend(["--append-system-prompt", system_prompt])

        self.process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
            cwd=self.working_dir,
        )

    def fileno(self) -> int:
        """Return stdout fd for select()."""
        if self.process is None or self.process.stdout is None:
            raise RuntimeError("Not started")
        return self.process.stdout.fileno()

    def send(self, text: str) -> None:
        """Send a message to Claude using stream-json input format.

        If Claude is busy processing, queue the message.
        """
        if self.process is None or self.process.stdin is None:
            raise RuntimeError("Not started")

        if not self._ready_for_input:
            # Claude is busy - queue this message
            log.info(f"QUEUED (Claude busy, queue size now {len(self._pending_messages) + 1}): {text[:80]}...")
            self._pending_messages.append(text)
            return

        log.info(f"SENDING NOW: {text[:80]}...")
        self._send_now(text)

    def _send_now(self, text: str) -> None:
        """Actually send a message to Claude."""
        if self.process is None or self.process.stdin is None:
            raise RuntimeError("Not started")

        # Stream-json input format: JSONL with specific structure
        msg_obj = {
            "type": "user",
            "message": {
                "role": "user",
                "content": [{"type": "text", "text": text}]
            }
        }
        # Include session_id if we have one
        if self.session_id:
            msg_obj["session_id"] = self.session_id

        msg = json.dumps(msg_obj)
        log.debug(f"STDIN TO CLAUDE CLI: {msg}")
        try:
            self.process.stdin.write(msg + "\n")
            self.process.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            log.warning(f"Failed to send to Claude (pipe broken): {e}")
            return
        self._ready_for_input = False  # Now busy until we get result
        log.info(f"TURN_STATE: busy (sent message)")

    def _flush_pending(self) -> None:
        """Send next pending message if any."""
        if self._pending_messages and self._ready_for_input:
            # Combine all pending messages into one
            combined = "\n".join(self._pending_messages)
            num_pending = len(self._pending_messages)
            self._pending_messages.clear()
            log.info(f"FLUSHING {num_pending} PENDING MESSAGES ({len(combined)} chars)")
            self._send_now(combined)

    def read_events(self) -> bool:
        """
        Read and process available events from stdout.
        Returns False if process ended, True otherwise.
        Non-blocking - reads what's available.
        """
        if self.process is None or self.process.stdout is None:
            return False

        # Check if process is still running
        if self.process.poll() is not None:
            return False

        # Try to read a line (this will block until newline or EOF)
        # For true non-blocking, we'd need to use select() or set O_NONBLOCK
        try:
            line = self.process.stdout.readline()
            if not line:
                return False
            self._process_line(line.strip())
            return True
        except Exception:
            return False

    def _process_line(self, line: str) -> None:
        """Process a single JSON line from Claude."""
        if not line:
            return

        log.debug(f"STDOUT FROM CLAUDE CLI: {line[:500]}{'...' if len(line) > 500 else ''}")

        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            log.warning(f"Failed to parse JSON from Claude: {line[:200]}")
            return

        msg_type = data.get("type")
        subtype = data.get("subtype")
        log.info(f"CLAUDE_EVENT type={msg_type} subtype={subtype} msg_id={data.get('message', {}).get('id', data.get('id', '-'))}")

        # Session init
        if msg_type == "system" and subtype == "init":
            self.session_id = data.get("session_id")
            if self.callbacks.on_session_init and self.session_id:
                self.callbacks.on_session_init(SessionInit(session_id=self.session_id))

        # Hook responses - detect compact/resume to reinject context
        elif msg_type == "system" and subtype == "hook_response":
            hook_name = data.get("hook_name", "")
            log.info(f"Hook response: {hook_name}")
            # SessionStart:compact or SessionStart:resume means context was reset
            if "compact" in hook_name or "resume" in hook_name:
                # CLEAR pending messages - old context is gone, old messages are stale
                if self._pending_messages:
                    log.info(f"COMPACTION: Clearing {len(self._pending_messages)} stale pending messages")
                    self._pending_messages.clear()
                if self.callbacks.on_context_reset:
                    self.callbacks.on_context_reset()

        # Result means turn is complete - ready for next input
        elif msg_type == "result":
            log.info(f"TURN_STATE: ready (result received)")
            self._ready_for_input = True
            self._processed_message_ids.clear()
            self._flush_pending()

        # Stream events
        elif msg_type == "stream_event":
            self._handle_stream_event(data.get("event", {}))

        # Assistant message (non-streaming format from stream-json input mode)
        elif msg_type == "assistant":
            self._handle_assistant_message(data)

        # Tool results (user messages)
        elif msg_type == "user":
            self._handle_user_message(data)

    def _handle_stream_event(self, event: Dict[str, Any]) -> None:
        """Handle a stream event from Claude."""
        event_type = event.get("type")

        if event_type == "message_start":
            message = event.get("message", {})
            self._current_message_id = message.get("id")
            role = message.get("role")
            # Track this message ID for turn-level dedup
            if self._current_message_id:
                self._processed_message_ids.add(self._current_message_id)
            if self.callbacks.on_message_start and self._current_message_id:
                self.callbacks.on_message_start(
                    MessageStart(message_id=self._current_message_id, role=role)
                )

        elif event_type == "content_block_start":
            index = event.get("index")
            content_block = event.get("content_block", {})
            block_type = content_block.get("type")

            self._content_blocks[index] = {"type": block_type, "index": index}

            if block_type == "tool_use":
                tool_id = content_block.get("id")
                tool_name = content_block.get("name")
                self._content_blocks[index]["id"] = tool_id
                self._content_blocks[index]["name"] = tool_name
                self._partial_tool_inputs[index] = ""

                if self.callbacks.on_tool_use_start and tool_id and tool_name:
                    self.callbacks.on_tool_use_start(
                        ToolUseStart(
                            content_index=index,
                            tool_id=tool_id,
                            tool_name=tool_name,
                        )
                    )

        elif event_type == "content_block_delta":
            index = event.get("index")
            delta = event.get("delta", {})
            delta_type = delta.get("type")

            if delta_type == "text_delta":
                text = delta.get("text", "")
                if text and self.callbacks.on_text_chunk:
                    self.callbacks.on_text_chunk(TextChunk(content_index=index, text=text))

            elif delta_type == "input_json_delta":
                partial_json = delta.get("partial_json", "")
                if index in self._partial_tool_inputs:
                    self._partial_tool_inputs[index] += partial_json

        elif event_type == "content_block_stop":
            index = event.get("index")

            if (
                index in self._content_blocks
                and self._content_blocks[index].get("type") == "tool_use"
            ):
                if index in self._partial_tool_inputs:
                    try:
                        tool_input = json.loads(self._partial_tool_inputs[index])
                        tool_id = self._content_blocks[index].get("id", "")
                        tool_name = self._content_blocks[index].get("name", "")

                        if self.callbacks.on_tool_use_complete:
                            self.callbacks.on_tool_use_complete(
                                ToolUseComplete(
                                    content_index=index,
                                    tool_id=tool_id,
                                    tool_name=tool_name,
                                    tool_input=tool_input,
                                )
                            )
                    except json.JSONDecodeError:
                        pass

        elif event_type == "message_delta":
            delta = event.get("delta", {})
            self._current_stop_reason = delta.get("stop_reason")

        elif event_type == "message_stop":
            if self.callbacks.on_message_complete and self._current_message_id:
                # Record this message ID so the duplicate assistant message is skipped
                self._streamed_message_ids.add(self._current_message_id)
                self.callbacks.on_message_complete(
                    MessageComplete(
                        message_id=self._current_message_id,
                        stop_reason=self._current_stop_reason or "unknown",
                    )
                )
            # Reset state
            self._current_message_id = None
            self._current_stop_reason = None
            self._content_blocks = {}
            self._partial_tool_inputs = {}

    def _handle_assistant_message(self, data: Dict[str, Any]) -> None:
        """Handle assistant message (non-streaming format).

        Skip if this message was already processed via streaming events.
        """
        message = data.get("message", {})
        message_id = message.get("id", "")
        content = message.get("content", [])

        # Skip thinking-only messages: if content has no text or tool_use blocks,
        # don't process or track the message. This prevents thinking-only emissions
        # from polluting the dedup set and blocking the subsequent real emission.
        has_actionable_content = any(block.get("type") in ("text", "tool_use") for block in content)
        if not has_actionable_content:
            log.debug(f"THINKING_ONLY msg_id={message_id} (skipping, no text/tool_use content)")
            return

        # DEDUP: Skip if we already processed this message via streaming
        if message_id and message_id in self._streamed_message_ids:
            log.info(f"DEDUP_SKIP msg_id={message_id} (already streamed)")
            self._streamed_message_ids.discard(message_id)
            return

        # DEDUP: Skip if this message ID was already processed this turn
        # (covers case where Claude CLI emits same assistant msg_id multiple times)
        if message_id and message_id in self._processed_message_ids:
            log.info(f"DEDUP_MSGID_SKIP msg_id={message_id} (already processed this turn)")
            return

        log.info(f"DEDUP_PROCESS msg_id={message_id or 'NONE'} (not streamed, processing assistant)")

        # Track this message ID for turn-level dedup
        if message_id:
            self._processed_message_ids.add(message_id)

        # Signal message start
        if self.callbacks.on_message_start and message_id:
            self.callbacks.on_message_start(
                MessageStart(message_id=message_id, role="assistant")
            )

        # Process content blocks
        for idx, block in enumerate(content):
            block_type = block.get("type")

            if block_type == "text":
                text = block.get("text", "")
                if text and self.callbacks.on_text_chunk:
                    self.callbacks.on_text_chunk(TextChunk(content_index=idx, text=text))

            elif block_type == "tool_use":
                tool_id = block.get("id", "")
                tool_name = block.get("name", "")
                tool_input = block.get("input", {})

                if self.callbacks.on_tool_use_start and tool_id:
                    self.callbacks.on_tool_use_start(
                        ToolUseStart(content_index=idx, tool_id=tool_id, tool_name=tool_name)
                    )
                if self.callbacks.on_tool_use_complete and tool_id:
                    self.callbacks.on_tool_use_complete(
                        ToolUseComplete(
                            content_index=idx,
                            tool_id=tool_id,
                            tool_name=tool_name,
                            tool_input=tool_input,
                        )
                    )

        # Signal message complete
        stop_reason = message.get("stop_reason", "end_turn")
        if self.callbacks.on_message_complete and message_id:
            self.callbacks.on_message_complete(
                MessageComplete(message_id=message_id, stop_reason=stop_reason)
            )

    def _handle_user_message(self, data: Dict[str, Any]) -> None:
        """Handle user message (tool results)."""
        message = data.get("message", {})
        content = message.get("content", [])

        # content can be a string (simple text) or list of content blocks
        if isinstance(content, str):
            return

        for item in content:
            if item.get("type") == "tool_result":
                tool_use_id = item.get("tool_use_id")
                result_content = item.get("content", "")
                is_error = item.get("is_error", False)

                if self.callbacks.on_tool_result and tool_use_id:
                    self.callbacks.on_tool_result(
                        ToolResult(
                            tool_use_id=tool_use_id,
                            content=result_content,
                            is_error=is_error,
                        )
                    )

    def close(self) -> None:
        """Terminate Claude process."""
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self.process.kill()
            # Close pipes explicitly before releasing the Popen object.
            # Without this, TextIOWrapper finalization can raise OSError
            # when the process is already dead and the pipe fd is invalid.
            for pipe in (self.process.stdin, self.process.stdout, self.process.stderr):
                if pipe:
                    try:
                        pipe.close()
                    except OSError:
                        pass
            self.process = None

    @property
    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None
