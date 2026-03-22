import json
from pathlib import Path

from metanovel.logger import RunLogger


def test_creates_run_directory(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    assert logger.run_dir.exists()
    assert logger.run_dir.is_dir()


def test_creates_subdirectories(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    for subdir in ["artifacts", "artifacts/prompts", "raw", "normalized", "final", "metrics"]:
        assert (logger.run_dir / subdir).is_dir(), f"missing {subdir}"


def test_writes_manifest(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    manifest = json.loads((logger.run_dir / "manifest.json").read_text())
    assert manifest["benchmark_item_id"] == "B5"
    assert manifest["condition_id"] == "C0"
    assert "run_id" in manifest
    assert "started_at" in manifest


def test_creates_events_file(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    assert (logger.run_dir / "events.jsonl").exists()


def test_log_event_appends_jsonl(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    logger.log_event("prompt_written", role_name="oneshot_writer", path="/some/path.md")
    logger.log_event("adapter_result", role_name="oneshot_writer", exit_code=0, duration_s=7.5)

    lines = (logger.run_dir / "events.jsonl").read_text().strip().split("\n")
    assert len(lines) == 2

    evt1 = json.loads(lines[0])
    assert evt1["event_type"] == "prompt_written"
    assert evt1["role_name"] == "oneshot_writer"
    assert "timestamp" in evt1

    evt2 = json.loads(lines[1])
    assert evt2["event_type"] == "adapter_result"
    assert evt2["exit_code"] == 0
    assert evt2["duration_s"] == 7.5


def test_run_id_format(tmp_path):
    logger = RunLogger(
        runs_dir=tmp_path,
        benchmark_id="B5",
        condition_id="C0",
        backend_label="oneshot_writer-claude",
    )
    # Run ID should contain timestamp, benchmark, condition, backend label
    assert "B5" in logger.run_id
    assert "C0" in logger.run_id
    assert "oneshot_writer-claude" in logger.run_id
    # Run directory name should match run_id
    assert logger.run_dir.name == logger.run_id
