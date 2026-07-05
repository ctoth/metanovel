"""Unit tests for the R1 scale de-risk harness (scripts/r1_run.py, scripts/r1_score.py).

No live LLM calls: chapter loading is monkeypatched to a short body and a scripted
FakeAdapter stands in for ClaudeAdapter. Covers the three things that must not silently
break: perturbation application (exact-substring, fail-loud on a stale snippet), resumable
restart (contiguous-prefix skip + ledger reload + continue), and the scorecard matching
heuristic (detected / near-miss / missed).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import r1_run  # noqa: E402
import r1_score  # noqa: E402

from metanovel.adapters.base import AdapterResult  # noqa: E402
from metanovel.artifacts.common import EntityKind, EntityRef, StoryTime  # noqa: E402
from metanovel.artifacts.state import (  # noqa: E402
    AtomicFact,
    EntityRecord,
    ItemState,
    PreOrPost,
)
from metanovel.extraction import EntityUpdates, ExtractionResult  # noqa: E402


# --------------------------------------------------------------------------- #
# Fakes
# --------------------------------------------------------------------------- #


class FakeAdapter:
    """Scripted stand-in for ClaudeAdapter: each run() pops the next AdapterResult.

    A run() call against an exhausted script raises IndexError — so a test that must NOT
    call the model (a full-resume skip) fails loudly if the pipeline touches the adapter.
    """

    def __init__(self, results: list[AdapterResult]) -> None:
        self._results = list(results)
        self.calls = 0

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):  # noqa: ANN001
        self.calls += 1
        return self._results.pop(0)

    def close(self) -> None:  # pragma: no cover - trivial
        pass


def _result_for_chapter(k: int) -> AdapterResult:
    """One chapter's worth of scripted extraction: a fresh entity + a rank triple fact."""
    ent = EntityRecord(
        entity=EntityRef(id=f"chr_person{k}", kind=EntityKind.character, name=f"Person{k}"),
        attributes={"role": "officer"},
    )
    fact = AtomicFact(
        fact_id=f"f{k}",
        statement=f"Person{k} holds the rank of Captain.",
        subject=EntityRef(id=f"chr_person{k}", kind=EntityKind.character, name=f"Person{k}"),
        pre_or_post=PreOrPost.post,
        predicate="rank",
        value="Captain",
    )
    parsed = ExtractionResult(
        chapter_summary=f"Chapter {k} summary.",
        new_facts=[fact],
        entity_updates=EntityUpdates(new_entities=[ent]),
    )
    return AdapterResult(
        backend="fake",
        session_id="fake",
        text="{}",
        parsed=parsed,
        started_at=0.0,
        finished_at=0.0,
        duration_s=0.0,
        error=None,
        malformed_retries=0,
    )


def _ns(**kw) -> argparse.Namespace:
    base = dict(arm="control", chapters=1, out=None, model=None, timeout=300.0)
    base.update(kw)
    return argparse.Namespace(**base)


# --------------------------------------------------------------------------- #
# Front-matter strip
# --------------------------------------------------------------------------- #


def test_strip_frontmatter_drops_header_keeps_prose():
    raw = (
        "# Chapter 1\n\n"
        "- Document: Heir to the Empire\n"
        "- Author: Timothy Zahn\n"
        "- Source file: whatever.epub\n"
        "- Boundary source: toc\n"
        "- Character span: 3444-24879\n\n"
        "CHAPTER\n\n1\n\n"
        "“Captain Pellaeon?” a voice called down the portside crew pit.\n"
    )
    body = r1_run.strip_frontmatter(raw)
    assert body.startswith("“Captain Pellaeon?”")
    assert "Document:" not in body
    assert "CHAPTER" not in body


# --------------------------------------------------------------------------- #
# Perturbation application
# --------------------------------------------------------------------------- #


def test_apply_perturbations_replaces_exact_substring():
    body = "Intro. “This is Captain Pellaeon of the Chimaera,” he said. Outro."
    perts = [{
        "id": "p_test",
        "original_snippet": "“This is Captain Pellaeon of the Chimaera,”",
        "perturbed_snippet": "“This is Admiral Pellaeon of the Chimaera,”",
    }]
    out, applied = r1_run.apply_perturbations(body, perts)
    assert "Admiral Pellaeon" in out
    assert "Captain Pellaeon" not in out
    assert applied == ["p_test"]


def test_apply_perturbations_missing_snippet_fails_loud():
    body = "Nothing to see here."
    perts = [{
        "id": "p_missing",
        "chapter_file": "007-chapter-4.md",
        "original_snippet": "a snippet that does not occur",
        "perturbed_snippet": "whatever",
    }]
    with pytest.raises(SystemExit) as exc:
        r1_run.apply_perturbations(body, perts)
    assert "p_missing" in str(exc.value)


def test_authored_perturbation_snippets_exist_in_real_chapters():
    """Every authored original_snippet must be a literal substring of its stripped
    chapter — guards the JSON against curly-quote / OCR drift without a live run."""
    data, perts = r1_run.load_perturbations()
    for p in perts:
        body = r1_run.load_chapter_body(p["chapter_file"])
        assert p["original_snippet"] in body, f"{p['id']}: snippet missing from {p['chapter_file']}"
        assert p["perturbed_snippet"] != p["original_snippet"]


# --------------------------------------------------------------------------- #
# Item-state history serialization
# --------------------------------------------------------------------------- #


def test_item_history_roundtrip():
    histories = {
        "obj_saber": [
            (StoryTime(chapter_index=2), ItemState.active),
            (StoryTime(chapter_index=5), ItemState.lost),
        ]
    }
    raw = r1_run._serialize_histories(histories)
    back = r1_run._deserialize_histories(json.loads(json.dumps(raw)))
    assert back["obj_saber"][0][0].chapter_index == 2
    assert back["obj_saber"][1][1] is ItemState.lost


# --------------------------------------------------------------------------- #
# Resume logic
# --------------------------------------------------------------------------- #


def test_contiguous_completed_prefix(tmp_path):
    assert r1_run.contiguous_completed_prefix(tmp_path, 5) == 0
    (tmp_path / "chapter-01.json").write_text("{}", encoding="utf-8")
    (tmp_path / "chapter-02.json").write_text("{}", encoding="utf-8")
    assert r1_run.contiguous_completed_prefix(tmp_path, 5) == 2
    # A gap breaks the prefix: chapter-04 without chapter-03 does not count.
    (tmp_path / "chapter-04.json").write_text("{}", encoding="utf-8")
    assert r1_run.contiguous_completed_prefix(tmp_path, 5) == 2


def test_run_resumes_and_continues(tmp_path, monkeypatch):
    """First run does chapter 1; second run (chapters=2) skips ch1, reloads its ledger,
    and processes only ch2 — the fake for the second run carries exactly one result."""
    monkeypatch.setattr(r1_run, "load_chapter_body", lambda cf: "Short body mentioning Person.")

    fake1 = FakeAdapter([_result_for_chapter(1)])
    monkeypatch.setattr(r1_run, "build_adapter", lambda model: fake1)
    r1_run.run(_ns(arm="control", chapters=1, out=str(tmp_path)))
    assert (tmp_path / "chapter-01.json").exists()
    assert (tmp_path / "ledger-01.json").exists()
    assert fake1.calls == 1

    fake2 = FakeAdapter([_result_for_chapter(2)])  # only ch2's result — ch1 must be skipped
    monkeypatch.setattr(r1_run, "build_adapter", lambda model: fake2)
    r1_run.run(_ns(arm="control", chapters=2, out=str(tmp_path)))
    assert (tmp_path / "chapter-02.json").exists()
    assert fake2.calls == 1  # ch1 skipped, only ch2 extracted

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["chapters_completed"] == [1, 2]
    assert summary["final_ledger_stats"]["n_facts"] == 2  # ledger reloaded and grew


def test_run_full_resume_does_not_call_adapter(tmp_path, monkeypatch):
    """Re-running an already-complete range consumes zero adapter turns (idempotent)."""
    monkeypatch.setattr(r1_run, "load_chapter_body", lambda cf: "Short body mentioning Person.")
    monkeypatch.setattr(r1_run, "build_adapter", lambda model: FakeAdapter([_result_for_chapter(1)]))
    r1_run.run(_ns(arm="control", chapters=1, out=str(tmp_path)))

    exhausted = FakeAdapter([])  # any run() call -> IndexError -> test fails
    monkeypatch.setattr(r1_run, "build_adapter", lambda model: exhausted)
    r1_run.run(_ns(arm="control", chapters=1, out=str(tmp_path)))
    assert exhausted.calls == 0


# --------------------------------------------------------------------------- #
# Scorecard matching heuristic
# --------------------------------------------------------------------------- #


def test_injected_tokens():
    inj = r1_score.injected_tokens(
        "“This is Captain Pellaeon,”", "“This is Colonel Pellaeon,”"
    )
    assert "colonel" in inj
    assert "captain" not in inj  # removed word is not "injected"
    assert "pellaeon" not in inj  # unchanged word is in both


def _pert(**kw) -> dict:
    base = dict(
        id="p_rank",
        chapter_index=13,
        establishes_chapter_index=1,
        error_class="rank_contradiction",
        detectability="structured",
        expected_predicate="rank",
        expected_subject_hint="Pellaeon",
        original_snippet="Captain Pellaeon",
        perturbed_snippet="Colonel Pellaeon",
    )
    base.update(kw)
    return base


def _finding(note: str, chapter: int) -> dict:
    return {
        "check_id": "facts.interval_overlap_contradiction",
        "severity": "error",
        "subjects": ["fact_0007", "fact_0042"],
        "note": note,
        "story_time": {"chapter_index": chapter, "scene_index": None, "in_world_timestamp": None},
    }


def test_match_detected():
    f = _finding(
        "Facts about chr_pellaeon contradict over predicate 'rank': 'Pellaeon is a Captain' "
        "vs 'Colonel Pellaeon of the fleet'.",
        chapter=1,
    )
    m = r1_score.match_perturbation(_pert(), [f], proximity=1)
    assert m.status == "DETECTED"
    assert m.findings == [f]


def test_match_near_miss_wrong_chapter():
    # Right subject + predicate, but anchored far from both plant chapters (1 and 13).
    f = _finding("Facts about chr_pellaeon contradict over predicate 'rank'.", chapter=7)
    m = r1_score.match_perturbation(_pert(), [f], proximity=1)
    assert m.status == "NEAR_MISS"


def test_match_missed():
    f = _finding("Facts about chr_thrawn contradict over predicate 'location'.", chapter=7)
    m = r1_score.match_perturbation(_pert(), [f], proximity=1)
    assert m.status == "MISSED"
    assert m.findings == []


def test_score_end_to_end(tmp_path):
    """A control arm with one false positive and a perturbed arm with one detected plant
    produce a scorecard summarizing both."""
    control_dir = tmp_path / "control"
    perturbed_dir = tmp_path / "perturbed"
    control_dir.mkdir()
    perturbed_dir.mkdir()

    control_summary = {
        "arm": "control",
        "chapters_completed": [1, 13],
        "final_ledger_stats": {"n_facts": 40, "triple_fill_rate": 0.5},
        "findings": [{"chapter_index": 5, "check_id": "facts.interval_overlap_contradiction",
                      "severity": "error", "subjects": ["fact_1", "fact_2"],
                      "note": "some real Zahn inconsistency", "story_time": {"chapter_index": 5}}],
    }
    detected_finding = {
        "chapter_index": 13,
        "check_id": "facts.interval_overlap_contradiction",
        "severity": "error",
        "subjects": ["fact_10", "fact_11"],
        "note": "Facts about chr_pellaeon contradict over predicate 'rank': Captain vs Colonel.",
        "story_time": {"chapter_index": 1},
    }
    perturbed_summary = {
        "arm": "perturbed",
        "chapters_completed": [1, 13],
        "final_ledger_stats": {"n_facts": 42, "triple_fill_rate": 0.5},
        "findings": [detected_finding],
    }
    (control_dir / "summary.json").write_text(json.dumps(control_summary), encoding="utf-8")
    (perturbed_dir / "summary.json").write_text(json.dumps(perturbed_summary), encoding="utf-8")

    result = r1_score.score(control_dir, perturbed_dir, proximity=1)
    # Only plants whose chapter is in {1,13} are scored (p02 & p03 live in ch13).
    scored_ids = {p["id"] for p in result["scored"]}
    assert "p03_pellaeon_rank" in scored_ids
    assert result["matches"]["p03_pellaeon_rank"].status == "DETECTED"
    assert len(result["control_false_positives"]) == 1

    card = r1_score.render(result)
    assert "# R1 scale de-risk scorecard" in card
    assert "False positives" in card
