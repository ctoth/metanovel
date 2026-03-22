from __future__ import annotations

import os
import signal
import shutil
import subprocess
import sys
import tempfile
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def _resolve_cli(name: str) -> str:
    """Resolve a CLI name to its full path, handling Windows .cmd wrappers."""
    path = shutil.which(name)
    if path is None:
        raise FileNotFoundError(f"CLI not found: {name}")
    return path


@dataclass
class AdapterResult:
    backend: str
    command: list[str]
    exit_code: int
    stdout: str
    stderr: str
    started_at: str
    finished_at: str
    duration_s: float


class BaseAdapter(ABC):
    backend: str

    @abstractmethod
    def run(self, prompt: str, *, timeout_s: int = 120) -> AdapterResult:
        ...

    def _exec(
        self, cmd: list[str], *, timeout_s: int, input_text: str | None = None
    ) -> AdapterResult:
        started = datetime.now(timezone.utc)
        # On Windows, .CMD wrappers spawn child processes that survive
        # subprocess.run's timeout kill. Use Popen with CREATE_NEW_PROCESS_GROUP
        # so we can kill the entire tree.
        kwargs: dict = dict(
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            stdin=subprocess.PIPE if input_text else None,
        )
        if sys.platform == "win32":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP

        proc = subprocess.Popen(cmd, **kwargs)
        try:
            stdout, stderr = proc.communicate(input=input_text, timeout=timeout_s)
            finished = datetime.now(timezone.utc)
            return AdapterResult(
                backend=self.backend,
                command=cmd,
                exit_code=proc.returncode,
                stdout=stdout,
                stderr=stderr,
                started_at=started.isoformat(),
                finished_at=finished.isoformat(),
                duration_s=(finished - started).total_seconds(),
            )
        except subprocess.TimeoutExpired:
            # Kill the entire process tree
            if sys.platform == "win32":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    capture_output=True,
                )
            else:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            proc.wait()
            finished = datetime.now(timezone.utc)
            return AdapterResult(
                backend=self.backend,
                command=cmd,
                exit_code=-1,
                stdout="",
                stderr=f"Timeout after {timeout_s}s",
                started_at=started.isoformat(),
                finished_at=finished.isoformat(),
                duration_s=(finished - started).total_seconds(),
            )


class ClaudeAdapter(BaseAdapter):
    backend = "claude"

    def __init__(self) -> None:
        self._cli = _resolve_cli("claude")

    def run(self, prompt: str, *, timeout_s: int = 120) -> AdapterResult:
        # Pipe prompt via stdin to avoid Windows CLI arg length/encoding issues
        cmd = [self._cli, "-p", "-"]
        return self._exec(cmd, timeout_s=timeout_s, input_text=prompt)


class GeminiAdapter(BaseAdapter):
    backend = "gemini"

    def __init__(self) -> None:
        self._cli = _resolve_cli("gemini")

    def run(self, prompt: str, *, timeout_s: int = 120) -> AdapterResult:
        # Pipe prompt via stdin to avoid Windows CLI arg length/encoding issues
        cmd = [self._cli, "-p", "-"]
        return self._exec(cmd, timeout_s=timeout_s, input_text=prompt)


class CodexAdapter(BaseAdapter):
    backend = "codex"

    def __init__(self) -> None:
        self._cli = _resolve_cli("codex")

    def run(self, prompt: str, *, timeout_s: int = 120) -> AdapterResult:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, prefix="codex_out_"
        ) as tmp:
            output_path = tmp.name

        cmd = [
            self._cli, "exec",
            "--sandbox", "read-only",
            prompt,
            "-o", output_path,
        ]
        result = self._exec(cmd, timeout_s=timeout_s)
        # Codex writes the actual response to -o file; stdout may be noise
        if result.exit_code == 0:
            try:
                result.stdout = Path(output_path).read_text()
            except FileNotFoundError:
                pass
        return result
