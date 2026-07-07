"""Unit tests for the adapter contract (no real LLM calls).

These exercise turn collection, timeout handling, schema parse + repair-retry
logic, and AdapterResult population by injecting fake connections that emit the
shared callback events. They must pass under `uv run pytest -m "not integration"`.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from metanovel.adapters.base import (
    Adapter,
    AdapterResult,
    parse_and_validate,
    schema_instruction,
)
from metanovel.adapters.claude_connection import ClaudeCallbacks
from metanovel.adapters.events import MessageComplete, SessionInit, TextChunk


# --------------------------------------------------------------------------- #
# Fakes
# --------------------------------------------------------------------------- #


class FakeConnection:
    """Callback-driven fake (codex/antigravity-style).

    Fires session_init/text_chunk/message_complete synchronously inside send().
    Set complete=False to model a turn that never finishes (timeout).
    """

    uses_stdio_reader = False

    def __init__(self, responses, *, session_id="fake-session", complete=True, stop_reason="end_turn"):
        self.callbacks = ClaudeCallbacks()
        self.responses = list(responses)
        self.session_id = session_id
        self.sent: list[str] = []
        self.start_calls = 0
        self.system_prompt = None
        self.closed = False
        self._complete = complete
        self._stop_reason = stop_reason
        self._init_emitted = False

    def start(self, system_prompt=None):
        self.start_calls += 1
        self.system_prompt = system_prompt

    def send(self, text):
        self.sent.append(text)
        if not self._init_emitted:
            if self.callbacks.on_session_init:
                self.callbacks.on_session_init(SessionInit(self.session_id))
            self._init_emitted = True
        reply = self.responses.pop(0) if self.responses else ""
        if self.callbacks.on_text_chunk:
            self.callbacks.on_text_chunk(TextChunk(0, reply))
        if self._complete and self.callbacks.on_message_complete:
            self.callbacks.on_message_complete(MessageComplete("fake-msg", self._stop_reason))

    def close(self):
        self.closed = True


class FakeStdioConnection:
    """Stdio-reader fake (claude-style): events are drained via read_events()."""

    uses_stdio_reader = True

    def __init__(self, responses, *, session_id="fake-session", complete=True, stop_reason="end_turn"):
        self.callbacks = ClaudeCallbacks()
        self.responses = list(responses)
        self.session_id = session_id
        self.sent: list[str] = []
        self.start_calls = 0
        self.system_prompt = None
        self.closed = False
        self._complete = complete
        self._stop_reason = stop_reason
        self._init_emitted = False
        self._queue: list[tuple[str, object]] = []

    def start(self, system_prompt=None):
        self.start_calls += 1
        self.system_prompt = system_prompt

    def send(self, text):
        self.sent.append(text)
        reply = self.responses.pop(0) if self.responses else ""
        if not self._init_emitted:
            self._queue.append(("init", None))
            self._init_emitted = True
        self._queue.append(("text", reply))
        if self._complete:
            self._queue.append(("complete", None))

    def read_events(self):
        if not self._queue:
            return True  # process alive; loop is bounded by completion or deadline
        kind, payload = self._queue.pop(0)
        if kind == "init" and self.callbacks.on_session_init:
            self.callbacks.on_session_init(SessionInit(self.session_id))
        elif kind == "text" and self.callbacks.on_text_chunk:
            self.callbacks.on_text_chunk(TextChunk(0, payload))
        elif kind == "complete" and self.callbacks.on_message_complete:
            self.callbacks.on_message_complete(MessageComplete("fake-msg", self._stop_reason))
        return True

    def close(self):
        self.closed = True


class FakeAdapter(Adapter):
    backend = "fake"

    def __init__(self, conn):
        super().__init__()
        self._fake = conn

    def _make_connection(self):
        return self._fake


class ScenePacket(BaseModel):
    scene_id: str
    objective: str
    participants: list[str]
    obligations: list[str]


VALID_PACKET = (
    '{"scene_id": "s1", "objective": "trade", '
    '"participants": ["smuggler", "officer"], "obligations": ["inspect crate"]}'
)


# --------------------------------------------------------------------------- #
# Turn collection
# --------------------------------------------------------------------------- #


def test_basic_turn_collection():
    conn = FakeConnection(["hello world"])
    result = FakeAdapter(conn).run("say hi")

    assert isinstance(result, AdapterResult)
    assert result.backend == "fake"
    assert result.text == "hello world"
    assert result.session_id == "fake-session"
    assert result.parsed is None
    assert result.error is None
    assert result.malformed_retries == 0
    assert result.duration_s >= 0
    assert result.finished_at >= result.started_at
    assert conn.sent == ["say hi"]


def test_stdio_reader_turn_collection():
    conn = FakeStdioConnection(["pumped reply"])
    result = FakeAdapter(conn).run("prompt")

    assert result.text == "pumped reply"
    assert result.session_id == "fake-session"
    assert result.error is None


def test_timeout_when_turn_never_completes():
    conn = FakeConnection(["partial output"], complete=False)
    result = FakeAdapter(conn).run("prompt", timeout_s=0.2)

    assert result.error is not None
    assert "timeout" in result.error
    assert result.text == "partial output"  # partial text is still returned


def test_stdio_reader_timeout():
    conn = FakeStdioConnection(["partial"], complete=False)
    result = FakeAdapter(conn).run("prompt", timeout_s=0.2)

    assert result.error is not None
    assert "timeout" in result.error


def test_backend_error_stop_reason():
    conn = FakeConnection(["[Codex error] boom"], stop_reason="error")
    result = FakeAdapter(conn).run("prompt")

    assert result.error is not None
    assert "backend error" in result.error


def test_send_failure_surfaces_as_error():
    class BoomConnection(FakeConnection):
        def send(self, text):
            raise RuntimeError("pipe broken")

    result = FakeAdapter(BoomConnection([])).run("prompt")
    assert result.error is not None
    assert "send failed" in result.error


# --------------------------------------------------------------------------- #
# Persistent connection reuse / config
# --------------------------------------------------------------------------- #


def test_connection_reused_across_runs():
    conn = FakeConnection(["one", "two"])
    adapter = FakeAdapter(conn)

    r1 = adapter.run("first")
    r2 = adapter.run("second")

    assert conn.start_calls == 1  # started once, reused
    assert conn.sent == ["first", "second"]
    assert r1.text == "one"
    assert r2.text == "two"


def test_system_prompt_applied_on_start():
    conn = FakeConnection(["ok"])
    FakeAdapter(conn).run("prompt", system_prompt="YOU ARE A CRITIC")
    assert conn.system_prompt == "YOU ARE A CRITIC"


def test_close_releases_connection():
    conn = FakeConnection(["ok"])
    adapter = FakeAdapter(conn)
    adapter.run("prompt")
    adapter.close()

    assert conn.closed is True
    assert adapter._conn is None


def test_start_failure_returns_error_result():
    class FailingAdapter(Adapter):
        backend = "boom"

        def _make_connection(self):
            raise RuntimeError("Claude CLI not found in PATH")

    result = FailingAdapter().run("prompt")
    assert result.error is not None
    assert "failed to start connection" in result.error
    assert result.parsed is None


# --------------------------------------------------------------------------- #
# Schema: instruction, parse, validate
# --------------------------------------------------------------------------- #


def test_schema_instruction_appended_to_prompt():
    conn = FakeConnection([VALID_PACKET])
    FakeAdapter(conn).run("plan the scene", schema=ScenePacket)
    assert "Return ONLY a JSON object" in conn.sent[0]
    assert "plan the scene" in conn.sent[0]


def test_schema_pydantic_success():
    conn = FakeConnection([VALID_PACKET])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.error is None
    assert result.malformed_retries == 0
    assert isinstance(result.parsed, ScenePacket)
    assert result.parsed.scene_id == "s1"


def test_schema_dict_required_keys_success():
    schema = {"required": ["a", "b"]}
    conn = FakeConnection(['{"a": 1, "b": 2, "c": 3}'])
    result = FakeAdapter(conn).run("prompt", schema=schema)

    assert result.error is None
    assert result.parsed == {"a": 1, "b": 2, "c": 3}


def test_schema_dict_shape_keys_success():
    # A plain shape dict: its top-level keys become the required set.
    schema = {"scene_id": "string", "objective": "string"}
    conn = FakeConnection(['{"scene_id": "s1", "objective": "trade"}'])
    result = FakeAdapter(conn).run("prompt", schema=schema)

    assert result.error is None
    assert result.parsed["scene_id"] == "s1"


def test_schema_code_fence_stripping():
    fenced = f"```json\n{VALID_PACKET}\n```"
    conn = FakeConnection([fenced])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.error is None
    assert isinstance(result.parsed, ScenePacket)


def test_schema_json_with_surrounding_prose():
    noisy = f"Sure, here is the object:\n{VALID_PACKET}\nHope that helps!"
    conn = FakeConnection([noisy])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.error is None
    assert isinstance(result.parsed, ScenePacket)


# --------------------------------------------------------------------------- #
# Schema: repair retry
# --------------------------------------------------------------------------- #


def test_schema_repair_retry_succeeds():
    conn = FakeConnection(["not json at all", VALID_PACKET])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.malformed_retries == 1
    assert result.error is None
    assert isinstance(result.parsed, ScenePacket)
    assert len(conn.sent) == 2
    assert "failed validation" in conn.sent[1]
    assert "corrected JSON only" in conn.sent[1]


def test_schema_repair_retry_still_invalid():
    # Both turns (original + fresh-connection retry) fail validation: fail loud.
    conn = FakeConnection(["garbage one", "garbage two", "garbage three", "garbage four"])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.malformed_retries == 2  # one repair per turn attempt, summed
    assert result.transport_retries == 1
    assert result.parsed is None
    assert result.error is not None
    assert "after repair retry" in result.error
    assert "after fresh-connection retry" in result.error
    assert result.text == "garbage four"  # text reflects the final reply
    assert conn.closed  # the transport retry reconnected


def test_schema_retry_is_bounded():
    # Endless malformed replies: exactly 4 sends (2 turns x original+repair), never a 5th.
    conn = FakeConnection(["bad1", "bad2", "bad3", "bad4", "bad5", "bad6"])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert len(conn.sent) == 4
    assert result.transport_retries == 1
    assert result.error is not None


def test_schema_transport_retry_recovers():
    # First turn fails through its repair; the fresh-connection turn succeeds.
    conn = FakeConnection(["bad1", "bad2", VALID_PACKET])
    result = FakeAdapter(conn).run("prompt", schema=ScenePacket)

    assert result.error is None
    assert result.parsed is not None
    assert result.transport_retries == 1
    assert len(conn.sent) == 3  # original + repair + fresh-turn original


def test_dict_schema_missing_key_triggers_repair():
    schema = {"required": ["a", "b"]}
    conn = FakeConnection(['{"a": 1}', '{"a": 1, "b": 2}'])
    result = FakeAdapter(conn).run("prompt", schema=schema)

    assert result.malformed_retries == 1
    assert result.error is None
    assert result.parsed == {"a": 1, "b": 2}


# --------------------------------------------------------------------------- #
# Helper functions
# --------------------------------------------------------------------------- #


def test_schema_instruction_renders_pydantic_json_schema():
    text = schema_instruction(ScenePacket)
    assert "Return ONLY a JSON object" in text
    assert "properties" in text  # pydantic json schema body


def test_parse_and_validate_reports_invalid_json():
    parsed, err = parse_and_validate("definitely not json", ScenePacket)
    assert parsed is None
    assert err is not None


def test_parse_and_validate_dict_missing_key():
    parsed, err = parse_and_validate('{"a": 1}', {"required": ["a", "b"]})
    assert parsed is None
    assert "missing required keys" in err
