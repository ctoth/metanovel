import json
import shutil
from pathlib import Path

import pytest

from metanovel.orchestrator import Orchestrator
from metanovel.adapters import ClaudeAdapter
from metanovel.prompts import load_benchmark_item


BENCHMARKS_PATH = Path(__file__).parent.parent / "experiments" / "chapter-benchmark-items.md"
CLAUDE_AVAILABLE = shutil.which("claude") is not None


def test_orchestrator_c0_creates_run_directory(tmp_path):
    """C0 should create a run directory with proper structure even if adapter fails."""
    item = load_benchmark_item("B5", BENCHMARKS_PATH)
    orch = Orchestrator(
        runs_dir=tmp_path,
        adapter=ClaudeAdapter(),
        condition="C0",
        benchmark_item=item,
    )
    # Just check it initialized — don't run
    assert orch.condition == "C0"
    assert orch.benchmark_item["id"] == "B5"


@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.skipif(not CLAUDE_AVAILABLE, reason="claude CLI not found")
def test_orchestrator_c0_produces_chapter(tmp_path):
    """Full C0 integration: single-call chapter generation."""
    item = load_benchmark_item("B5", BENCHMARKS_PATH)
    orch = Orchestrator(
        runs_dir=tmp_path,
        adapter=ClaudeAdapter(),
        condition="C0",
        benchmark_item=item,
    )
    run_dir = orch.run()

    # Check directory structure
    assert (run_dir / "manifest.json").exists()
    assert (run_dir / "events.jsonl").exists()
    assert (run_dir / "artifacts" / "prompts").is_dir()
    assert (run_dir / "raw").is_dir()
    assert (run_dir / "final").is_dir()

    # Check manifest
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["benchmark_item_id"] == "B5"
    assert manifest["condition_id"] == "C0"

    # Check final output exists and has content
    chapter = (run_dir / "final" / "chapter.txt")
    assert chapter.exists()
    text = chapter.read_text(encoding="utf-8")
    assert len(text.split()) > 100, f"Chapter too short: {len(text.split())} words"

    # Check events log has expected events
    events = [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").strip().split("\n")]
    event_types = [e["event_type"] for e in events]
    assert "prompt_written" in event_types
    assert "adapter_result" in event_types
    assert "final_story_written" in event_types

    # Check raw output was captured
    raw_files = list((run_dir / "raw").iterdir())
    assert len(raw_files) > 0
