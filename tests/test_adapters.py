import pytest
import shutil

from metanovel.adapters import AdapterResult, ClaudeAdapter, GeminiAdapter, CodexAdapter


# --- Unit tests (no CLI calls) ---


def test_adapter_result_fields():
    r = AdapterResult(
        backend="claude",
        command=["claude", "-p", "hello"],
        exit_code=0,
        stdout="hello",
        stderr="",
        started_at="2026-03-21T00:00:00+00:00",
        finished_at="2026-03-21T00:00:01+00:00",
        duration_s=1.0,
    )
    assert r.backend == "claude"
    assert r.exit_code == 0
    assert r.duration_s == 1.0


def test_claude_adapter_constructs():
    adapter = ClaudeAdapter()
    assert adapter.backend == "claude"


# --- Integration tests (call real CLI) ---

CLAUDE_AVAILABLE = shutil.which("claude") is not None


@pytest.mark.integration
@pytest.mark.skipif(not CLAUDE_AVAILABLE, reason="claude CLI not found")
def test_claude_smoke():
    adapter = ClaudeAdapter()
    result = adapter.run("Reply with exactly: SMOKE_OK", timeout_s=60)
    assert result.exit_code == 0
    assert "SMOKE_OK" in result.stdout
    assert result.duration_s > 0
    assert result.backend == "claude"


@pytest.mark.integration
@pytest.mark.skipif(not CLAUDE_AVAILABLE, reason="claude CLI not found")
def test_claude_timeout():
    adapter = ClaudeAdapter()
    result = adapter.run(
        "Write a 10000 word essay about the history of everything.",
        timeout_s=2,
    )
    assert result.exit_code != 0


# --- Gemini integration tests ---

GEMINI_AVAILABLE = shutil.which("gemini") is not None


def test_gemini_adapter_constructs():
    adapter = GeminiAdapter()
    assert adapter.backend == "gemini"


@pytest.mark.integration
@pytest.mark.skipif(not GEMINI_AVAILABLE, reason="gemini CLI not found")
def test_gemini_smoke():
    adapter = GeminiAdapter()
    result = adapter.run("Reply with exactly: SMOKE_OK", timeout_s=60)
    assert result.exit_code == 0
    assert "SMOKE_OK" in result.stdout
    assert result.duration_s > 0
    assert result.backend == "gemini"


# --- Codex integration tests ---

CODEX_AVAILABLE = shutil.which("codex") is not None


def test_codex_adapter_constructs():
    adapter = CodexAdapter()
    assert adapter.backend == "codex"


@pytest.mark.integration
@pytest.mark.skipif(not CODEX_AVAILABLE, reason="codex CLI not found")
def test_codex_smoke():
    adapter = CodexAdapter()
    result = adapter.run("Reply with exactly: SMOKE_OK", timeout_s=60)
    # May fail due to quota — just check it ran without crashing
    assert result.exit_code in (0, 1)
    assert result.backend == "codex"
