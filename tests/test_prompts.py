import json
from pathlib import Path

from metanovel.prompts import load_benchmark_item, compose_prompt


BENCHMARKS_PATH = Path(__file__).parent.parent / "experiments" / "chapter-benchmark-items.md"


def test_load_benchmark_item_b5():
    item = load_benchmark_item("B5", BENCHMARKS_PATH)
    assert item["id"] == "B5"
    assert "LitRPG" in item["title"]
    assert "genre" in item
    assert "raw_brief" in item
    assert "required_elements" in item
    assert "failure_modes" in item
    assert len(item["required_elements"]) >= 1
    assert len(item["failure_modes"]) >= 1


def test_load_benchmark_item_b1():
    item = load_benchmark_item("B1", BENCHMARKS_PATH)
    assert item["id"] == "B1"
    assert "military" in item["genre"].lower()
    assert "raw_brief" in item
    assert len(item["raw_brief"]) > 50


def test_load_all_items():
    """Every Bxx item in the file should parse."""
    for bid in ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B11", "B12", "B13"]:
        item = load_benchmark_item(bid, BENCHMARKS_PATH)
        assert item["id"] == bid
        assert item["raw_brief"]
        assert item["genre"]


def test_load_nonexistent_item():
    import pytest
    with pytest.raises(KeyError):
        load_benchmark_item("B99", BENCHMARKS_PATH)


def test_compose_c0_prompt():
    item = load_benchmark_item("B5", BENCHMARKS_PATH)
    prompt = compose_prompt("oneshot_writer", item, upstream_outputs={})
    assert "LitRPG" in prompt
    assert "progression" in prompt.lower() or "progression" in item["raw_brief"].lower()
    assert "Return only the chapter prose" in prompt
    assert item["raw_brief"] in prompt


def test_compose_c1_writer_prompt_includes_planning_artifact():
    item = load_benchmark_item("B5", BENCHMARKS_PATH)
    plan = {"scenes": [{"scene_id": "S1", "purpose": "test"}]}
    prompt = compose_prompt("chapter_writer", item, upstream_outputs={"outline_planner": json.dumps(plan)})
    assert "Planning artifact:" in prompt
    assert "S1" in prompt
    assert item["raw_brief"] in prompt
