"""Codex app-server connection with queued multi-turn conversation handling.

Vendored from ``mongoose/bridge/codex_connection.py`` (production-tested).
Behavior is preserved verbatim; only this origin note was added. The connection
drives the ``openai_codex`` Python SDK over the Codex app-server (threads / turns
/ steer / interrupt), with a local SDK fallback at
``~/src/codex/sdk/python/src``, and normalizes turn stream events onto the
shared :class:`ClaudeCallbacks` callback set.
"""

from __future__ import annotations

import logging
import os
import shutil
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from typing import Callable, Optional

from pydantic import BaseModel, ConfigDict, Field

from .claude_connection import ClaudeCallbacks
from .events import MessageComplete, MessageStart, SessionInit, TextChunk

log = logging.getLogger(__name__)


class _BridgeThreadGoal(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    objective: str
    status: str
    token_budget: Optional[int] = Field(default=None, alias="tokenBudget")
    tokens_used: int = Field(default=0, alias="tokensUsed")
    time_used_seconds: int = Field(default=0, alias="timeUsedSeconds")


class _BridgeThreadGoalSetResponse(BaseModel):
    goal: _BridgeThreadGoal


class _BridgeThreadGoalGetResponse(BaseModel):
    goal: Optional[_BridgeThreadGoal] = None


class _BridgeThreadGoalClearResponse(BaseModel):
    cleared: bool = False


def _default_codex_bin() -> Optional[str]:
    """Resolve a Codex executable that Python can launch on this platform."""
    if os.name == "nt":
        return (
            shutil.which("codex.cmd")
            or shutil.which("codex.exe")
            or shutil.which("codex")
        )
    return shutil.which("codex")


def _require_codex_bin(codex_bin: Optional[str]) -> str:
    resolved = codex_bin or _default_codex_bin()
    if not resolved:
        raise RuntimeError("codex CLI not found in PATH")
    return resolved


def _load_codex_sdk() -> SimpleNamespace:
    """Import the Codex Python SDK.

    Prefer an installed package, but fall back to the checked-out local repo under
    ~/src/codex/sdk/python/src when available. The SDK was renamed from
    codex_app_server to openai_codex; support both surfaces so the bridge can run
    against the local Codex checkout and older test doubles.
    """
    sdk_src = Path.home() / "src" / "codex" / "sdk" / "python" / "src"

    try:
        from openai_codex import (
            ApprovalMode,
            Codex,
            CodexConfig,
            Sandbox,
            TextInput,
        )
        from openai_codex.api import ReasoningEffort

        return SimpleNamespace(
            api="openai_codex",
            ApprovalMode=ApprovalMode,
            AppServerConfig=CodexConfig,
            Codex=Codex,
            ReasoningEffort=ReasoningEffort,
            Sandbox=Sandbox,
            TextInput=TextInput,
            ThreadGoalClearResponse=_BridgeThreadGoalClearResponse,
            ThreadGoalGetResponse=_BridgeThreadGoalGetResponse,
            ThreadGoalSetResponse=_BridgeThreadGoalSetResponse,
        )
    except ImportError:
        if sdk_src.exists() and str(sdk_src) not in sys.path:
            sys.path.insert(0, str(sdk_src))

        try:
            from openai_codex import (
                ApprovalMode,
                Codex,
                CodexConfig,
                Sandbox,
                TextInput,
            )
            from openai_codex.api import ReasoningEffort
        except ImportError:
            pass
        else:
            return SimpleNamespace(
                api="openai_codex",
                ApprovalMode=ApprovalMode,
                AppServerConfig=CodexConfig,
                Codex=Codex,
                ReasoningEffort=ReasoningEffort,
                Sandbox=Sandbox,
                TextInput=TextInput,
                ThreadGoalClearResponse=_BridgeThreadGoalClearResponse,
                ThreadGoalGetResponse=_BridgeThreadGoalGetResponse,
                ThreadGoalSetResponse=_BridgeThreadGoalSetResponse,
            )

        try:
            from codex_app_server import AppServerConfig, Codex, TextInput
        except ImportError as exc:
            raise RuntimeError(
                "Codex Python SDK not found. Install openai_codex or ensure "
                f"{sdk_src} exists."
            ) from exc

        return SimpleNamespace(
            api="codex_app_server",
            AppServerConfig=AppServerConfig,
            Codex=Codex,
            TextInput=TextInput,
        )


class CodexConnection:
    """Persistent connection to Codex app-server with serialized turns."""

    display_name = "Codex"
    uses_stdio_reader = False
    supports_active_turn_input = True

    def __init__(
        self,
        working_dir: Optional[str] = None,
        resume_session: Optional[str] = None,
        model: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        approval_policy: Optional[str] = None,
        sandbox: Optional[str] = None,
        codex_bin: Optional[str] = None,
    ):
        self.working_dir = working_dir
        self.session_id: Optional[str] = resume_session
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.approval_policy = approval_policy or "never"
        self.sandbox = sandbox or "workspace-write"
        self.codex_bin = _require_codex_bin(codex_bin)

        self.callbacks = ClaudeCallbacks()
        self.process = None

        self._sdk: Optional[SimpleNamespace] = None
        self._codex = None
        self._thread = None
        self._active_turn = None
        self._ready_for_input = True
        self._pending_messages: list[str] = []
        self._lock = threading.Lock()
        self._closed = False

    def _uses_openai_codex_sdk(self) -> bool:
        return getattr(self._sdk, "api", "codex_app_server") == "openai_codex"

    def _approval_mode(self):
        if self.approval_policy == "never":
            return self._sdk.ApprovalMode.deny_all
        return self._sdk.ApprovalMode.auto_review

    def _sandbox_mode(self):
        sandbox_map = {
            "read-only": self._sdk.Sandbox.read_only,
            "workspace-write": self._sdk.Sandbox.workspace_write,
            "danger-full-access": self._sdk.Sandbox.full_access,
            "full-access": self._sdk.Sandbox.full_access,
        }
        return sandbox_map.get(self.sandbox, self._sdk.Sandbox.workspace_write)

    def _reasoning_effort(self):
        if not self.reasoning_effort:
            return None
        try:
            return self._sdk.ReasoningEffort(self.reasoning_effort)
        except ValueError:
            return self.reasoning_effort

    def start(self, system_prompt: Optional[str] = None) -> None:
        """Start Codex app-server and open or resume the backing thread."""
        self._closed = False
        self._ready_for_input = True
        self._sdk = _load_codex_sdk()

        app_config_kwargs = {
            "codex_bin": self.codex_bin,
            "cwd": self.working_dir,
        }
        if self._uses_openai_codex_sdk():
            app_config_kwargs["config_overrides"] = ("features.goals=true",)
        app_config = self._sdk.AppServerConfig(**app_config_kwargs)
        self._codex = self._sdk.Codex(config=app_config)

        thread_kwargs = {
            "cwd": self.working_dir,
            "developer_instructions": system_prompt,
            "model": self.model,
        }

        if self._uses_openai_codex_sdk():
            thread_kwargs["approval_mode"] = self._approval_mode()
            thread_kwargs["sandbox"] = self._sandbox_mode()
            if self.reasoning_effort:
                thread_kwargs["config"] = {"model_reasoning_effort": self.reasoning_effort}
        else:
            thread_kwargs["approval_policy"] = self.approval_policy
            thread_kwargs["sandbox"] = self.sandbox
            if self.reasoning_effort:
                thread_kwargs["config"] = {"model_reasoning_effort": self.reasoning_effort}

        if self.session_id:
            self._thread = self._codex.thread_resume(self.session_id, **thread_kwargs)
        else:
            self._thread = self._codex.thread_start(**thread_kwargs)

        self.session_id = self._thread.id
        if self.callbacks.on_session_init:
            self.callbacks.on_session_init(SessionInit(session_id=self.session_id))

    def send(self, text: str) -> None:
        """Send a message to Codex.

        If Codex is busy processing a turn, steer the message into that active
        turn. If the turn handle is not available yet, queue it until the handle
        exists or the turn completes.
        """
        if self._thread is None or self._closed:
            raise RuntimeError("Not started")

        with self._lock:
            if not self._ready_for_input:
                turn = self._active_turn
                if turn is None:
                    self._queue_pending_locked(text)
                    return
            else:
                self._send_now_locked(text)
                return

        if self._steer_active_turn(turn, text):
            return

        with self._lock:
            if not self._ready_for_input:
                self._queue_pending_locked(text)
                return

            self._send_now_locked(text)

    def _queue_pending_locked(self, text: str) -> None:
        """Queue input until an active turn can accept it or a new turn starts."""
        log.info(
            "QUEUED (Codex busy, queue size now %s): %s...",
            len(self._pending_messages) + 1,
            text[:80],
        )
        self._pending_messages.append(text)

    def _steer_active_turn(self, turn: object, text: str) -> bool:
        """Send input to the active Codex turn via turn/steer when available."""
        steer = getattr(turn, "steer", None)
        if steer is None:
            return False

        try:
            steer(text)
        except Exception as exc:
            log.warning("Codex turn steer failed: %s", exc)
            return False

        log.info("STEERED INTO ACTIVE CODEX TURN: %s...", text[:80])
        return True

    def _steer_pending_into_active_turn(self) -> None:
        """Move queued input into the active turn once its handle exists."""
        with self._lock:
            if not self._pending_messages or self._active_turn is None:
                return

            turn = self._active_turn
            combined = "\n".join(self._pending_messages)
            num_pending = len(self._pending_messages)
            self._pending_messages.clear()

        log.info(
            "STEERING %s PENDING MESSAGES INTO ACTIVE CODEX TURN (%s chars)",
            num_pending,
            len(combined),
        )
        if self._steer_active_turn(turn, combined):
            return

        with self._lock:
            self._pending_messages.insert(0, combined)

    def _send_now_locked(self, text: str) -> None:
        """Start processing a single Codex turn.

        Caller must hold ``self._lock``.
        """
        self._ready_for_input = False
        log.info(f"SENDING NOW (Codex): {text[:80]}...")
        threading.Thread(
            target=self._run_turn,
            args=(text,),
            daemon=True,
        ).start()

    def handle_slash_command(
        self,
        text: str,
        emit: Optional[Callable[[str], None]] = None,
    ) -> bool:
        """Handle Codex slash commands that are TUI-local rather than model turns."""
        if text != "/goal" and not text.startswith("/goal "):
            return False

        try:
            message = self._handle_goal_slash(text)
        except Exception as exc:
            message = f"Failed to handle /goal: {exc}"

        if emit is not None:
            emit(message)
        else:
            self._emit_local_message("codex-slash-goal", message)
        return True

    def _handle_goal_slash(self, text: str) -> str:
        if self._thread is None or self._sdk is None or self._closed:
            raise RuntimeError("Not started")

        args = text[len("/goal"):].strip()
        lowered = args.lower()

        if not args:
            response = self._thread_goal_get()
            goal = getattr(response, "goal", None)
            if goal is None:
                return "Usage: /goal <objective>\nNo goal is currently set."
            return self._format_goal(goal)

        if lowered == "clear":
            response = self._thread_goal_clear()
            if getattr(response, "cleared", False):
                return "Goal cleared"
            return "No goal to clear"

        if lowered == "pause":
            response = self._thread_goal_set(status="paused")
            return self._format_goal_update(response.goal)

        if lowered == "resume":
            response = self._thread_goal_set(status="active")
            return self._format_goal_update(response.goal)

        if lowered == "edit":
            return "Goal editing is interactive in Codex TUI. In the bridge, use /goal <objective>."

        objective = args.strip()
        if not objective:
            return "Goal objective must not be empty.\nUsage: /goal <objective>"
        if len(objective) > 4000:
            return (
                f"Goal objective is too long: {len(objective)} characters. "
                "Limit: 4000 characters. Put longer instructions in a file and refer to that file."
            )

        response = self._thread_goal_set(objective=objective, status="active")
        return self._format_goal_update(response.goal)

    def _thread_goal_get(self):
        return self._goal_request(
            "thread/goal/get",
            {"threadId": self._thread.id},
            "ThreadGoalGetResponse",
        )

    def _thread_goal_clear(self):
        return self._goal_request(
            "thread/goal/clear",
            {"threadId": self._thread.id},
            "ThreadGoalClearResponse",
        )

    def _thread_goal_set(
        self,
        *,
        objective: Optional[str] = None,
        status: Optional[str] = None,
    ):
        params = {"threadId": self._thread.id}
        if objective is not None:
            params["objective"] = objective
        if status is not None:
            params["status"] = status
        return self._goal_request("thread/goal/set", params, "ThreadGoalSetResponse")

    def _goal_request(self, method: str, params: dict, response_model_name: str):
        client = getattr(self._thread, "_client", None)
        response_model = getattr(self._sdk, response_model_name, None)
        if client is None or not hasattr(client, "request") or response_model is None:
            raise RuntimeError("Codex SDK does not expose thread goal RPCs")
        return client.request(method, params, response_model=response_model)

    def _emit_local_message(self, message_id: str, text: str) -> None:
        if self.callbacks.on_message_start:
            self.callbacks.on_message_start(MessageStart(message_id=message_id, role="assistant"))
        if self.callbacks.on_text_chunk:
            self.callbacks.on_text_chunk(TextChunk(content_index=0, text=text))
        if self.callbacks.on_message_complete:
            self.callbacks.on_message_complete(
                MessageComplete(message_id=message_id, stop_reason="end_turn")
            )

    def _format_goal_update(self, goal: object) -> str:
        return "\n".join(
            [
                f"Goal {self._goal_status_label(self._goal_field(goal, 'status'))}",
                f"Objective: {self._goal_field(goal, 'objective')}",
                f"Tokens used: {self._goal_field(goal, 'tokens_used', 'tokensUsed')}",
            ]
        )

    def _format_goal(self, goal: object) -> str:
        lines = [
            f"Goal {self._goal_status_label(self._goal_field(goal, 'status'))}",
            f"Objective: {self._goal_field(goal, 'objective')}",
            f"Time used: {self._goal_field(goal, 'time_used_seconds', 'timeUsedSeconds')}s",
            f"Tokens used: {self._goal_field(goal, 'tokens_used', 'tokensUsed')}",
        ]
        token_budget = self._goal_field(goal, "token_budget", "tokenBudget", default=None)
        if token_budget is not None:
            lines.append(f"Token budget: {token_budget}")
        return "\n".join(lines)

    @staticmethod
    def _goal_field(goal: object, *names: str, default=None):
        for name in names:
            if isinstance(goal, dict) and name in goal:
                return goal[name]
            if hasattr(goal, name):
                return getattr(goal, name)
        return default

    @staticmethod
    def _goal_status_label(status: object) -> str:
        value = getattr(status, "value", status)
        return str(value).replace("_", " ").replace("-", " ")

    def _flush_pending(self) -> None:
        """Send the next queued message, if any."""
        with self._lock:
            if not self._pending_messages or not self._ready_for_input:
                return

            combined = "\n".join(self._pending_messages)
            num_pending = len(self._pending_messages)
            self._pending_messages.clear()
            log.info(f"FLUSHING {num_pending} PENDING MESSAGES TO CODEX ({len(combined)} chars)")
            self._send_now_locked(combined)

    def _run_turn(self, text: str) -> None:
        """Execute one Codex turn and forward stream events to bridge callbacks."""
        if self._thread is None or self._sdk is None:
            return

        turn_id = ""
        message_started = False
        active_agent_message_id: Optional[str] = None

        def start_agent_message(message_id: str) -> None:
            nonlocal active_agent_message_id, message_started

            if active_agent_message_id == message_id:
                return

            complete_agent_message()
            active_agent_message_id = message_id
            if self.callbacks.on_message_start:
                self.callbacks.on_message_start(
                    MessageStart(message_id=message_id, role="assistant")
                )
            message_started = True

        def complete_agent_message(stop_reason: str = "end_turn") -> None:
            nonlocal active_agent_message_id

            if active_agent_message_id is None:
                return

            if self.callbacks.on_message_complete:
                self.callbacks.on_message_complete(
                    MessageComplete(
                        message_id=active_agent_message_id,
                        stop_reason=stop_reason,
                    )
                )
            active_agent_message_id = None

        def payload_thread_item(payload: object) -> object:
            item = getattr(payload, "item", None)
            return getattr(item, "root", item)

        try:
            if self._uses_openai_codex_sdk():
                turn_kwargs = {
                    "approval_mode": self._approval_mode(),
                    "cwd": self.working_dir,
                    "model": self.model,
                    "sandbox": self._sandbox_mode(),
                }
                if self.reasoning_effort:
                    turn_kwargs["effort"] = self._reasoning_effort()
            else:
                turn_kwargs = {
                    "approval_policy": self.approval_policy,
                    "cwd": self.working_dir,
                    "model": self.model,
                }
                if self.reasoning_effort:
                    turn_kwargs["effort"] = self.reasoning_effort

            turn = self._thread.turn(self._sdk.TextInput(text), **turn_kwargs)
            turn_id = turn.id
            with self._lock:
                self._active_turn = turn

            self._steer_pending_into_active_turn()

            for event in turn.stream():
                method = event.method
                payload = event.payload

                if method == "item/agentMessage/delta":
                    delta = getattr(payload, "delta", "")
                    item_id = getattr(payload, "item_id", None)
                    if delta:
                        start_agent_message(item_id or turn_id or "codex-agent-message")
                        if self.callbacks.on_text_chunk:
                            self.callbacks.on_text_chunk(TextChunk(content_index=0, text=delta))
                elif method == "item/completed":
                    item = payload_thread_item(payload)
                    item_id = getattr(item, "id", None)
                    item_type = getattr(item, "type", None)
                    if (
                        active_agent_message_id
                        and item_id == active_agent_message_id
                        and (item_type in (None, "agentMessage"))
                    ):
                        complete_agent_message()
                elif method == "thread/compacted":
                    if self.callbacks.on_context_reset:
                        self.callbacks.on_context_reset()

            complete_agent_message()
        except Exception as exc:
            log.warning(f"Codex turn failed: {exc}")

            if not message_started and self.callbacks.on_message_start:
                synthetic_id = turn_id or "codex-error"
                self.callbacks.on_message_start(
                    MessageStart(message_id=synthetic_id, role="assistant")
                )
                turn_id = synthetic_id

            if self.callbacks.on_text_chunk:
                self.callbacks.on_text_chunk(
                    TextChunk(content_index=0, text=f"[Codex error] {exc}")
                )

            if self.callbacks.on_message_complete:
                self.callbacks.on_message_complete(
                    MessageComplete(
                        message_id=turn_id or "codex-error",
                        stop_reason="error",
                    )
                )
        finally:
            with self._lock:
                if self._active_turn is not None and getattr(self._active_turn, "id", None) == turn_id:
                    self._active_turn = None
                self._ready_for_input = True

            self._flush_pending()

    def interrupt_current_turn(self) -> bool:
        """Interrupt the active Codex turn, keeping the app-server alive."""
        with self._lock:
            turn = self._active_turn
            self._pending_messages.clear()

        if turn is None:
            return False

        turn.interrupt()
        return True

    def close(self) -> None:
        """Close Codex app-server."""
        self._closed = True
        with self._lock:
            self._active_turn = None
            self._pending_messages.clear()
            self._ready_for_input = True
        if self._codex is not None:
            try:
                self._codex.close()
            except Exception:
                pass
            self._codex = None
        self._thread = None

    @property
    def is_running(self) -> bool:
        return not self._closed and self._codex is not None and self._thread is not None
