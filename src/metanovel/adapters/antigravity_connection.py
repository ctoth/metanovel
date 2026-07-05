"""Antigravity CLI connection using PTY-backed print-mode turns.

Vendored from ``mongoose/bridge/antigravity_connection.py`` (production-tested).
Behavior is preserved verbatim; only this origin note was added. The connection
runs ``agy --print`` under a Windows PTY (pywinpty), synchronizes each turn with
an ``<<AGY_TURN:...>>`` marker, resumes via ``--conversation``, extracts quota
errors from the agy log, tree-kills on timeout, and normalizes output onto the
shared :class:`ClaudeCallbacks` callback set.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from .claude_connection import ClaudeCallbacks
from .events import MessageComplete, MessageStart, SessionInit, TextChunk

log = logging.getLogger(__name__)


ANSI_RE = re.compile(
    r"""
    \x1b\][^\x07]*(?:\x07|\x1b\\)  |  # OSC sequence
    \x1b[@-Z\\-_]                    |  # 7-bit C1 Fe
    \x1b\[[0-?]*[ -/]*[@-~]             # CSI sequence
    """,
    re.VERBOSE,
)


@dataclass
class AntigravityRunResult:
    """Captured result from one agy invocation."""

    stdout: str
    exit_code: int
    timed_out: bool = False


def _default_antigravity_bin() -> Optional[str]:
    """Resolve the Antigravity CLI executable."""
    if os.name == "nt":
        return (
            shutil.which("agy.exe")
            or shutil.which("agy.cmd")
            or shutil.which("agy")
        )
    return shutil.which("agy")


def _require_antigravity_bin(antigravity_bin: Optional[str]) -> str:
    resolved = antigravity_bin or _default_antigravity_bin()
    if not resolved:
        raise RuntimeError("Antigravity CLI (agy) not found in PATH")
    return resolved


def strip_terminal_control(text: str) -> str:
    """Remove terminal control sequences emitted by agy under a PTY."""
    text = ANSI_RE.sub("", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x1b", "")
    return text


def _print_timeout_seconds(value: str) -> float:
    """Parse agy's duration strings well enough for a watchdog margin."""
    value = value.strip()
    if not value:
        return 300.0

    total = 0.0
    matched = False
    for amount, unit in re.findall(r"(\d+(?:\.\d+)?)(ms|s|m|h)", value):
        matched = True
        number = float(amount)
        if unit == "ms":
            total += number / 1000.0
        elif unit == "s":
            total += number
        elif unit == "m":
            total += number * 60.0
        elif unit == "h":
            total += number * 3600.0

    if matched:
        return total

    try:
        return float(value)
    except ValueError:
        return 300.0


def run_agy_print_pty(
    args: list[str],
    *,
    cwd: Optional[str],
    timeout_seconds: float,
) -> AntigravityRunResult:
    """Run agy through a Windows PTY and capture terminal output."""
    if os.name != "nt":
        raise RuntimeError("Antigravity PTY runner currently requires Windows")

    try:
        from winpty import PTY
    except ImportError as exc:
        raise RuntimeError("pywinpty is required for Antigravity CLI support") from exc

    pty = PTY(120, 30)
    cmdline = subprocess.list2cmdline(args[1:])
    pty.spawn(args[0], cmdline, cwd=cwd)

    chunks: list[str] = []
    deadline = time.time() + timeout_seconds
    timed_out = False
    trust_confirmed = False

    while True:
        try:
            chunk = pty.read(blocking=False)
        except Exception:
            if not pty.isalive():
                break
            raise
        if chunk:
            chunks.append(chunk)
            if not trust_confirmed and _looks_like_trust_prompt("".join(chunks)):
                log.info("Antigravity requested workspace trust; confirming configured cwd")
                pty.write("\r")
                trust_confirmed = True

        if not pty.isalive():
            break

        if time.time() > deadline:
            timed_out = True
            log.warning("Antigravity turn timed out; terminating pid=%s", pty.pid)
            try:
                subprocess.run(
                    ["taskkill", "/PID", str(pty.pid), "/T", "/F"],
                    check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            finally:
                break

        time.sleep(0.05)

    # Drain anything that arrived between process exit and the last read.
    drain_deadline = time.time() + 0.5
    while time.time() < drain_deadline:
        try:
            chunk = pty.read(blocking=False)
        except Exception:
            break
        if chunk:
            chunks.append(chunk)
            continue
        break

    exit_code = -1 if timed_out else pty.get_exitstatus()
    return AntigravityRunResult(stdout="".join(chunks), exit_code=exit_code, timed_out=timed_out)


def _looks_like_trust_prompt(text: str) -> bool:
    clean = strip_terminal_control(text)
    return (
        "Do you trust the contents of this project?" in clean
        and "Yes, I trust this folder" in clean
    )


class AntigravityConnection:
    """Connection adapter for Antigravity CLI print-mode turns."""

    display_name = "Antigravity"
    uses_stdio_reader = False

    def __init__(
        self,
        working_dir: Optional[str] = None,
        resume_session: Optional[str] = None,
        model: Optional[str] = None,
        sandbox: Optional[str] = None,
        approval_policy: Optional[str] = None,
        antigravity_bin: Optional[str] = None,
        print_timeout: Optional[str] = None,
        runner: Optional[Callable[..., AntigravityRunResult]] = None,
    ):
        self.working_dir = working_dir
        self.session_id: Optional[str] = resume_session
        self.model = model
        self.sandbox = sandbox
        self.approval_policy = approval_policy
        self.antigravity_bin = _require_antigravity_bin(antigravity_bin)
        self.print_timeout = print_timeout or "5m0s"
        self.callbacks = ClaudeCallbacks()
        self.process = None

        self._runner = runner or run_agy_print_pty
        self._system_prompt: Optional[str] = None
        self._system_prompt_sent = bool(resume_session)
        self._ready_for_input = True
        self._pending_messages: list[str] = []
        self._active_turn_id: Optional[str] = None
        self._closed = True
        self._lock = threading.Lock()

    def start(self, system_prompt: Optional[str] = None) -> None:
        """Mark the logical Antigravity conversation as available."""
        self._closed = False
        self._ready_for_input = True
        self._system_prompt = system_prompt
        self._system_prompt_sent = bool(self.session_id)

        if self.session_id and self.callbacks.on_session_init:
            self.callbacks.on_session_init(SessionInit(session_id=self.session_id))

    def send(self, text: str) -> None:
        """Send one turn to Antigravity, queueing while a turn is active."""
        if self._closed:
            raise RuntimeError("Not started")

        with self._lock:
            if not self._ready_for_input:
                log.info(
                    "QUEUED (Antigravity busy, queue size now %s): %s...",
                    len(self._pending_messages) + 1,
                    text[:80],
                )
                self._pending_messages.append(text)
                return

            self._send_now_locked(text)

    def _send_now_locked(self, text: str) -> None:
        self._ready_for_input = False
        turn_id = f"agy-{uuid.uuid4()}"
        self._active_turn_id = turn_id
        log.info("SENDING NOW (Antigravity): %s...", text[:80])
        threading.Thread(target=self._run_turn, args=(turn_id, text), daemon=True).start()

    def _build_args(self, prompt: str, log_file: Optional[Path] = None) -> list[str]:
        args = [self.antigravity_bin]
        if log_file is not None:
            args.extend(["--log-file", str(log_file)])
        if self.session_id:
            args.extend(["--conversation", self.session_id])
        if self.model:
            args.extend(["--model", self.model])
        if self._sandbox_enabled():
            args.append("--sandbox")
        if self._skip_permissions_enabled():
            args.append("--dangerously-skip-permissions")
        args.extend(["--print-timeout", self.print_timeout, "--print", prompt])
        return args

    def _sandbox_enabled(self) -> bool:
        if not self.sandbox:
            return False
        return self.sandbox.lower() in {"1", "true", "yes", "on", "enabled", "sandbox"}

    def _skip_permissions_enabled(self) -> bool:
        if not self.approval_policy:
            return False
        return self.approval_policy.lower() in {
            "always-proceed",
            "dangerously-skip-permissions",
            "skip-permissions",
        }

    def _prompt_for_turn(self, turn_id: str, text: str) -> str:
        parts = [
            "For bridge synchronization, begin your answer with this exact marker on its own line:",
            f"<<AGY_TURN:{turn_id}>>",
            "Do not put MOO commands on the marker line.",
            "",
        ]
        if self._system_prompt and not self._system_prompt_sent:
            parts.extend([
                self._system_prompt,
                "",
                "Now handle this bridge message:",
                "",
            ])
            self._system_prompt_sent = True
        parts.append(text)
        return "\n".join(parts)

    def _run_turn(self, turn_id: str, text: str) -> None:
        message_started = False
        log_error: Optional[str] = None
        try:
            prompt = self._prompt_for_turn(turn_id, text)
            timeout_seconds = _print_timeout_seconds(self.print_timeout) + 30.0
            log_file = self._log_file_for_turn(turn_id)
            result = self._runner(
                self._build_args(prompt, log_file=log_file),
                cwd=self.working_dir,
                timeout_seconds=timeout_seconds,
            )

            self._refresh_session_id()
            response_text = self._extract_turn_text(turn_id, result.stdout)
            log_error = self._extract_log_error(log_file)
            if result.timed_out:
                response_text = "[Antigravity error] agy --print timed out"
            elif result.exit_code != 0:
                response_text = (
                    f"[Antigravity error] agy exited with status {result.exit_code}\n"
                    f"{response_text}".rstrip()
                )
            elif not response_text and log_error:
                response_text = f"[Antigravity error] {log_error}"

            if self.callbacks.on_message_start:
                self.callbacks.on_message_start(MessageStart(message_id=turn_id, role="assistant"))
                message_started = True
            if response_text and self.callbacks.on_text_chunk:
                self.callbacks.on_text_chunk(TextChunk(content_index=0, text=response_text))
            if self.callbacks.on_message_complete:
                self.callbacks.on_message_complete(
                    MessageComplete(
                        message_id=turn_id,
                        stop_reason=(
                            "error"
                            if result.timed_out or result.exit_code != 0 or log_error
                            else "end_turn"
                        ),
                    )
                )
        except Exception as exc:
            log.warning("Antigravity turn failed: %s", exc)
            if not message_started and self.callbacks.on_message_start:
                self.callbacks.on_message_start(MessageStart(message_id=turn_id, role="assistant"))
            if self.callbacks.on_text_chunk:
                self.callbacks.on_text_chunk(TextChunk(content_index=0, text=f"[Antigravity error] {exc}"))
            if self.callbacks.on_message_complete:
                self.callbacks.on_message_complete(MessageComplete(message_id=turn_id, stop_reason="error"))
        finally:
            with self._lock:
                if self._active_turn_id == turn_id:
                    self._active_turn_id = None
                self._ready_for_input = True

            self._flush_pending()

    def _extract_turn_text(self, turn_id: str, stdout: str) -> str:
        text = strip_terminal_control(stdout)
        marker = f"<<AGY_TURN:{turn_id}>>"
        marker_index = text.rfind(marker)
        if marker_index >= 0:
            text = text[marker_index + len(marker):]
            replay_index = text.find("<<AGY_TURN:")
            if replay_index >= 0 and re.search(r"(?m)^\s*>>>", text[replay_index:]):
                current_text = text[:replay_index].strip("\n ")
                if current_text:
                    log.warning(
                        "Antigravity transcript replay detected after current answer; "
                        "trimming %s chars",
                        len(text) - replay_index,
                    )
                    return current_text
        if "<<AGY_TURN:" in text and re.search(r"(?m)^\s*>>>", text):
            log.warning(
                "Antigravity transcript replay detected after current marker; "
                "suppressing %s chars",
                len(text),
            )
            return (
                "[Antigravity warning] suppressed transcript replay from "
                "agy --print; no MOO commands were sent."
            )
        return text.strip("\n ")

    def _log_file_for_turn(self, turn_id: str) -> Path:
        log_dir = Path.home() / ".gemini" / "antigravity-cli" / "log"
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir / f"bridge-{turn_id}.log"

    def _extract_log_error(self, log_file: Path) -> Optional[str]:
        try:
            text = log_file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

        for line in reversed(text.splitlines()):
            match = re.search(r"agent executor error:\s*(.+)$", line)
            if not match:
                continue
            message = match.group(1).strip()
            quota = re.search(
                r"(RESOURCE_EXHAUSTED \(code \d+\): .*?)(?:: RESOURCE_EXHAUSTED|\s*$)",
                message,
            )
            if quota:
                return quota.group(1).strip()
            return message
        return None

    def _refresh_session_id(self) -> None:
        workspace = self._workspace_key()
        if workspace is None:
            return

        cache_file = Path.home() / ".gemini" / "antigravity-cli" / "cache" / "last_conversations.json"
        try:
            data = json.loads(cache_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        conversation_id = data.get(workspace)
        if not conversation_id or conversation_id == self.session_id:
            return

        self.session_id = conversation_id
        if self.callbacks.on_session_init:
            self.callbacks.on_session_init(SessionInit(session_id=conversation_id))

    def _workspace_key(self) -> Optional[str]:
        if not self.working_dir:
            return None
        try:
            return str(Path(self.working_dir).resolve())
        except OSError:
            return self.working_dir

    def handle_slash_command(
        self,
        text: str,
        emit: Optional[Callable[[str], None]] = None,
    ) -> bool:
        """The bridge has no local Antigravity slash commands yet."""
        return False

    def interrupt_current_turn(self) -> bool:
        """Print-mode turns are short-lived; queued bridge messages can be dropped."""
        with self._lock:
            had_turn = self._active_turn_id is not None
            self._pending_messages.clear()
        return had_turn

    def _flush_pending(self) -> None:
        with self._lock:
            if not self._pending_messages or not self._ready_for_input or self._closed:
                return

            combined = "\n".join(self._pending_messages)
            num_pending = len(self._pending_messages)
            self._pending_messages.clear()
            log.info(
                "FLUSHING %s PENDING MESSAGES TO ANTIGRAVITY (%s chars)",
                num_pending,
                len(combined),
            )
            self._send_now_locked(combined)

    def close(self) -> None:
        self._closed = True
        with self._lock:
            self._active_turn_id = None
            self._pending_messages.clear()
            self._ready_for_input = True

    @property
    def is_running(self) -> bool:
        return not self._closed
