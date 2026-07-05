"""Integration smoke tests that call the real subscription-backed CLIs.

Marked `integration` so they are deselected by `-m "not integration"`. Each turns
a live backend once. The Claude tests are cheap enough to run routinely; the
Codex/Antigravity smokes are coded here but should be run sparingly to conserve
quota. Reference working invocations live in
mongoose/_scratch/bridge_smoke_metanovel.py and bridge_json_smoke.py.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from metanovel.adapters import AntigravityAdapter, ClaudeAdapter, CodexAdapter

pytestmark = pytest.mark.integration

WORKING_DIR = r"C:\Users\Q\code\metanovel"
SMOKE_PROMPT = (
    "Reply with exactly SMOKE_OK_METANOVEL and nothing else. Do not use any tools."
)


class ScenePacket(BaseModel):
    scene_id: str
    objective: str
    participants: list[str]
    obligations: list[str]


def test_claude_smoke():
    adapter = ClaudeAdapter(working_dir=WORKING_DIR, allowed_tools=[])
    try:
        result = adapter.run(SMOKE_PROMPT, timeout_s=180)
    finally:
        adapter.close()

    assert result.error is None, result.error
    assert "SMOKE_OK_METANOVEL" in result.text
    assert result.session_id


def test_claude_json_roundtrip():
    adapter = ClaudeAdapter(working_dir=WORKING_DIR, allowed_tools=[])
    prompt = (
        "Fill the scene packet for: a smuggler and a customs officer negotiate over "
        "a crate that is not what the manifest says it is. Keep each field short."
    )
    try:
        result = adapter.run(prompt, schema=ScenePacket, timeout_s=180)
    finally:
        adapter.close()

    assert result.error is None, result.error
    assert isinstance(result.parsed, ScenePacket)
    assert result.parsed.scene_id
    assert result.parsed.participants


def test_codex_smoke():
    adapter = CodexAdapter(working_dir=WORKING_DIR, sandbox="read-only", approval_policy="never")
    try:
        result = adapter.run(SMOKE_PROMPT, timeout_s=180)
    finally:
        adapter.close()

    assert result.error is None, result.error
    assert "SMOKE_OK_METANOVEL" in result.text
    assert result.session_id


def test_antigravity_smoke():
    adapter = AntigravityAdapter(working_dir=WORKING_DIR, print_timeout="2m0s")
    try:
        result = adapter.run(SMOKE_PROMPT, timeout_s=180)
    finally:
        adapter.close()

    assert result.error is None, result.error
    assert "SMOKE_OK_METANOVEL" in result.text
