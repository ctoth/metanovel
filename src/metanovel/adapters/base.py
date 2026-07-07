"""Adapter contract wrapping the vendored bridge connections.

Each backend connection (Claude / Codex / Antigravity) normalizes its stream onto
the shared :class:`~metanovel.adapters.claude_connection.ClaudeCallbacks` event
set. This module layers a synchronous, orchestrator-friendly ``run()`` contract
on top: one call sends one turn, collects text until ``MessageComplete`` (or a
timeout), and optionally enforces a JSON schema with a single repair retry.

The connection is persistent: :meth:`Adapter.run` starts the backing connection
on first use and reuses it across calls. ``system_prompt`` is a session-level
setting applied only when the connection is first started; passing a different
``system_prompt`` on a later ``run()`` against an already-started adapter has no
effect (call :meth:`Adapter.close` first to rebind it).
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass
from typing import Any, Optional, Union

from pydantic import BaseModel, ValidationError

from .claude_connection import ClaudeCallbacks
from .events import MessageComplete, SessionInit, TextChunk

SchemaType = Union[dict, type[BaseModel]]


@dataclass
class AdapterResult:
    """Outcome of a single :meth:`Adapter.run` turn.

    ``parsed`` holds the validated object when a ``schema`` was requested and
    validation succeeded (a pydantic model instance for model schemas, a plain
    ``dict`` for dict schemas); otherwise ``None``. ``error`` is ``None`` on
    success and a human-readable string on any failure (timeout, backend error,
    or schema validation failure that survived the repair retry).
    ``malformed_retries`` counts schema repair retries actually issued (0 or 1).
    """

    backend: str
    session_id: Optional[str]
    text: str
    parsed: Optional[Any]
    started_at: float
    finished_at: float
    duration_s: float
    error: Optional[str]
    malformed_retries: int
    # Fresh-connection whole-turn retries issued after a failed repair (0 or 1).
    transport_retries: int = 0


class _TurnCollector:
    """Collects one turn's callback events into buffered text."""

    def __init__(self) -> None:
        self._chunks: list[str] = []
        self.session_id: Optional[str] = None
        self.stop_reason: Optional[str] = None
        self.done = threading.Event()

    def wire(self, conn: Any) -> None:
        conn.callbacks.on_session_init = self._on_session_init
        conn.callbacks.on_text_chunk = self._on_text_chunk
        conn.callbacks.on_message_complete = self._on_message_complete

    def _on_session_init(self, ev: SessionInit) -> None:
        self.session_id = ev.session_id

    def _on_text_chunk(self, ev: TextChunk) -> None:
        self._chunks.append(ev.text)

    def _on_message_complete(self, ev: MessageComplete) -> None:
        self.stop_reason = ev.stop_reason
        self.done.set()

    @property
    def text(self) -> str:
        return "".join(self._chunks).strip()


def _schema_to_json(schema: SchemaType) -> dict:
    """Render a schema (pydantic model or dict) as a JSON-schema dict."""
    if isinstance(schema, type) and issubclass(schema, BaseModel):
        return schema.model_json_schema()
    return schema


def schema_instruction(schema: SchemaType) -> str:
    """Strict instruction block appended to a prompt when a schema is requested."""
    rendered = json.dumps(_schema_to_json(schema), ensure_ascii=False)
    return (
        "Return ONLY a JSON object matching this schema: "
        f"{rendered}, no code fences, no commentary."
    )


def _strip_code_fences(text: str) -> str:
    """Defensively strip a leading/trailing markdown code fence."""
    stripped = text.strip()
    if not stripped.startswith("```"):
        return stripped
    lines = stripped.split("\n")
    lines = lines[1:]  # drop opening fence (``` or ```json)
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]  # drop closing fence
    return "\n".join(lines).strip()


def _parse_json(text: str) -> tuple[Optional[Any], Optional[str]]:
    """Parse JSON from a model reply, tolerating fences and surrounding prose."""
    candidate = _strip_code_fences(text)
    try:
        return json.loads(candidate), None
    except json.JSONDecodeError:
        pass
    # Fallback: grab the outermost {...} span.
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(candidate[start : end + 1]), None
        except json.JSONDecodeError as exc:
            return None, f"invalid JSON: {exc}"
    return None, "no JSON object found in reply"


def _required_keys(schema: dict) -> list[str]:
    """Best-effort required-key set for a dict schema (jsonschema-lite)."""
    required = schema.get("required")
    if isinstance(required, list):
        return list(required)
    properties = schema.get("properties")
    if isinstance(properties, dict):
        return list(properties.keys())
    return list(schema.keys())


def parse_and_validate(text: str, schema: SchemaType) -> tuple[Optional[Any], Optional[str]]:
    """Parse ``text`` as JSON and validate against ``schema``.

    Returns ``(parsed, None)`` on success or ``(None, error)`` on failure.
    """
    obj, err = _parse_json(text)
    if err is not None:
        return None, err

    if isinstance(schema, type) and issubclass(schema, BaseModel):
        try:
            return schema.model_validate(obj), None
        except ValidationError as exc:
            return None, f"schema validation error: {exc}"

    if isinstance(schema, dict):
        if not isinstance(obj, dict):
            return None, f"expected a JSON object, got {type(obj).__name__}"
        missing = [k for k in _required_keys(schema) if k not in obj]
        if missing:
            return None, f"missing required keys: {missing}"
        return obj, None

    return obj, None


class Adapter:
    """Base adapter: persistent connection behind a synchronous ``run()``.

    Subclasses set :attr:`backend` and implement :meth:`_make_connection` to
    return a fresh, unstarted backend connection exposing the bridge contract
    (``callbacks``, ``start``, ``send``, ``close``, ``session_id``, and
    ``uses_stdio_reader``).
    """

    backend: str = "adapter"

    def __init__(self) -> None:
        self._conn: Optional[Any] = None
        self._system_prompt: Optional[str] = None

    def _make_connection(self) -> Any:  # pragma: no cover - overridden
        raise NotImplementedError

    def _ensure_started(self, system_prompt: Optional[str]) -> None:
        if self._conn is None:
            self._conn = self._make_connection()
            self._system_prompt = system_prompt
            self._conn.start(system_prompt)

    def _pump(self, collector: _TurnCollector, deadline: float) -> None:
        """Block until the turn completes or ``deadline`` passes.

        Claude drives events through a blocking ``read_events()`` reader pumped on
        the calling thread; Codex/Antigravity run their turn on a daemon thread and
        fire callbacks, so we wait on the completion event.
        """
        if getattr(self._conn, "uses_stdio_reader", False):
            while time.time() < deadline and not collector.done.is_set():
                if not self._conn.read_events():
                    break
        else:
            remaining = deadline - time.time()
            if remaining > 0:
                collector.done.wait(timeout=remaining)

    def _send_turn(
        self, prompt: str, timeout_s: float
    ) -> tuple[str, Optional[str], Optional[str]]:
        """Send one turn and collect its reply. Returns (text, session_id, error)."""
        collector = _TurnCollector()
        collector.wire(self._conn)
        try:
            self._conn.send(prompt)
        except Exception as exc:
            return "", self._conn.session_id, f"send failed: {exc}"

        self._pump(collector, time.time() + timeout_s)
        session_id = collector.session_id or getattr(self._conn, "session_id", None)

        if not collector.done.is_set():
            return collector.text, session_id, f"timeout after {timeout_s}s"
        if collector.stop_reason == "error":
            return collector.text, session_id, f"backend error: {collector.text[:200]}"
        return collector.text, session_id, None

    def run(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[SchemaType] = None,
        timeout_s: float = 300,
    ) -> AdapterResult:
        """Send one turn; optionally enforce a JSON schema with one repair retry.

        Transport resilience (H-program lesson, 2026-07-07): a schema turn whose
        repair retry ALSO fails gets exactly one fresh-connection retry of the
        whole turn — two multi-hour ablation arms died to single flaky JSON
        replies. Bounded (max 2 turns x 2 attempts), still fail-loud after.
        """
        result = self._run_once(prompt, system_prompt, schema, timeout_s)
        if schema is not None and result.error is not None and result.parsed is None:
            try:
                self.close()
            except Exception:
                pass
            retry = self._run_once(prompt, system_prompt, schema, timeout_s)
            retry.transport_retries = 1
            retry.malformed_retries += result.malformed_retries
            if retry.error is not None:
                retry.error = f"{retry.error} (after fresh-connection retry; first attempt: {result.error})"
            return retry
        return result

    def _run_once(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[SchemaType] = None,
        timeout_s: float = 300,
    ) -> AdapterResult:
        started_at = time.time()

        try:
            self._ensure_started(system_prompt)
        except Exception as exc:
            finished_at = time.time()
            return AdapterResult(
                backend=self.backend,
                session_id=None,
                text="",
                parsed=None,
                started_at=started_at,
                finished_at=finished_at,
                duration_s=finished_at - started_at,
                error=f"failed to start connection: {exc}",
                malformed_retries=0,
            )

        effective_prompt = prompt
        if schema is not None:
            effective_prompt = f"{prompt}\n\n{schema_instruction(schema)}"

        text, session_id, error = self._send_turn(effective_prompt, timeout_s)
        parsed: Optional[Any] = None
        malformed_retries = 0

        if error is None and schema is not None:
            parsed, verr = parse_and_validate(text, schema)
            if verr is not None:
                # Exactly one repair retry: feed the validation error back.
                malformed_retries = 1
                repair_prompt = (
                    f"Your previous reply failed validation: {verr}\n"
                    "Return corrected JSON only, matching the schema. "
                    "No code fences, no commentary."
                )
                text2, session_id2, error2 = self._send_turn(repair_prompt, timeout_s)
                if session_id2:
                    session_id = session_id2
                if error2 is not None:
                    error = error2
                else:
                    text = text2
                    parsed2, verr2 = parse_and_validate(text2, schema)
                    if verr2 is not None:
                        parsed = None
                        error = f"schema validation failed after repair retry: {verr2}"
                    else:
                        parsed = parsed2

        finished_at = time.time()
        return AdapterResult(
            backend=self.backend,
            session_id=session_id,
            text=text,
            parsed=parsed,
            started_at=started_at,
            finished_at=finished_at,
            duration_s=finished_at - started_at,
            error=error,
            malformed_retries=malformed_retries,
        )

    def close(self) -> None:
        """Close and release the backing connection (next run() restarts it)."""
        if self._conn is not None:
            try:
                self._conn.close()
            finally:
                self._conn = None
                self._system_prompt = None

    def __enter__(self) -> "Adapter":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
