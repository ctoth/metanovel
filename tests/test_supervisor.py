"""Supervisor loop tests — the whole ablation loop driven by a schema-routing fake.

No live LLM. `RoutingFake` answers each `run()` by the *schema* it is asked for: prose
(schema=None) for the drafter/reviser, and canned JSON for every pipeline/extraction/judge
schema, validated through the real `parse_and_validate` so a wrong shape fails here the way
it would in production. That one fake serves every role, letting a FULL run walk the entire
build-plan §3 loop deterministically.

Covered (task spec): C0 produces a manuscript; the FULL condition walks a 2-chapter
mini-run with the full artifact trail on disk; resume continues after a mid-run interrupt
(chapter 1 kept, planning not redone); the gate-failure path runs exactly one replan then
accept-best (never an unbounded retry).
"""

from __future__ import annotations

import json
import time

import pytest

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.supervisor import (
    Condition,
    RunConfig,
    load_resume_state,
    run_novel,
)

# Plain, real-sentence prose with no high-severity craft findings (mirrors the drafting
# suite's CLEAN fixture) so booookscore segmentation and the reranker behave.
CLEAN = (
    "The crate sat between them. Mara pressed her thumb against the cold seam of the lid "
    "and waited. The officer read the manifest twice, then set it down."
)


# --------------------------------------------------------------------------- #
# Canned JSON per schema (validated against the real schemas via parse_and_validate)
# --------------------------------------------------------------------------- #


def _dossier_json() -> str:
    return json.dumps(
        {
            "premise": "A logistics officer uncovers accounting fraud holding a war together.",
            "genre": "military SF",
            "target_length_words": 1200,
            "themes": ["institutional rot"],
            "cast_sketches": [
                {"entity": {"id": "chr_1", "kind": "character", "name": "Mara"},
                 "sketch": "fleet logistics officer", "role": "protagonist"}
            ],
            "domain_rules": [],
            "quality_profile": {"quality_target": "high", "forbidden_failure_modes": ["exposition dump"]},
        }
    )


def _landmarks_json() -> str:
    return json.dumps(
        {
            "acts": [
                {"act_id": "act_1", "index": 1, "dramatic_function": "setup",
                 "word_budget": 600, "entering_tensions": ["a lie surfaces"],
                 "turning_point_obligations": ["the audit begins"]},
                {"act_id": "act_2", "index": 2, "dramatic_function": "the collapse",
                 "word_budget": 600, "entering_tensions": ["exposure looms"],
                 "turning_point_obligations": ["the fraud is named"]},
            ]
        }
    )


def _graph_proposal_json() -> str:
    return json.dumps(
        {
            "events": [
                {"id": "evt_1", "summary": "the inciting audit", "agents": [{"id": "chr_1", "kind": "character"}]},
                {"id": "evt_2", "summary": "the fraud is exposed", "agents": [{"id": "chr_1", "kind": "character"}]},
            ],
            "edges": [{"source": "evt_1", "target": "evt_2", "kind": "enables", "counterfactual_necessity": True}],
            "setup_event_id": "evt_1",
            "resolution_event_id": "evt_2",
        }
    )


def _graph_annotation_json() -> str:
    return json.dumps(
        {
            "typings": [
                {"event_id": "evt_1", "kernel_satellite": "kernel"},
                {"event_id": "evt_2", "kernel_satellite": "kernel"},
            ],
            "plot_units": [],
            "intentionality_frames": [
                {"frame_id": "int_1", "character": {"id": "chr_1", "kind": "character"},
                 "goal": "expose the fraud", "motivating_event_id": "evt_1",
                 "actions": ["evt_1", "evt_2"], "status": "planned"}
            ],
        }
    )


def _frontier_json() -> str:
    # Two chapters so a fixed-frontier (H1) run can consume the whole plan; dynamic-mode
    # tests only ever use chapters[0] (the loop renumbers from start_index each call).
    return json.dumps(
        {
            "chapters": [
                {"chapter_id": "ch_x", "index": 1, "objective": "open the audit and feel the pressure",
                 "obligations": ["evt_1"], "entering_tensions": ["a lie surfaces"], "word_budget": 400},
                {"chapter_id": "ch_y", "index": 2, "objective": "name the fraud and pay the cost",
                 "obligations": ["evt_2"], "entering_tensions": ["exposure looms"], "word_budget": 400},
            ]
        }
    )


def _scene_response_json(scene_id: str) -> str:
    return json.dumps(
        {
            "scenes": [
                {"scene_id": scene_id, "objective": "the audit begins over a mislabeled crate",
                 "participant_ids": ["chr_1"], "duration": "scene", "psychic_distance": 3}
            ]
        }
    )


def _extraction_json() -> str:
    return json.dumps(
        {
            "chapter_summary": "Mara reviews the manifest and the numbers do not add up.",
            "promise_candidates": [
                {
                    "promise_id": "prm_0001",
                    "setup_span": {"chapter": 1},
                    "latent_proposition": "The crate's true contents will be revealed.",
                    "trigger_condition": "The officer forces an inspection.",
                    "status": "open",
                    "classification": "planted",
                }
            ],
        }
    )


def _triage_json() -> str:
    # Scripted verdict: promote the extracted crate promise (prm_0001, the pool's first and
    # only id) to 'triggered' so a full run exercises the codify gate end to end.
    return json.dumps(
        {
            "verdicts": [
                {
                    "promise_id": "prm_0001",
                    "new_status": "triggered",
                    "evidence": "The officer moves to force the inspection.",
                    "payoff_chapter": None,
                }
            ]
        }
    )


def _booook_json(fail: bool) -> str:
    if not fail:
        return json.dumps({"annotations": []})  # no flagged sentences -> efp = 1.0
    ann = [{"index": i, "errors": [{"error_type": "inconsistency", "explanation": "x"}]} for i in range(200)]
    return json.dumps({"annotations": ann})  # every sentence flagged -> efp = 0.0


def _tiger_json() -> str:
    return json.dumps({"errors": []})


# --------------------------------------------------------------------------- #
# The routing fake
# --------------------------------------------------------------------------- #


class RoutingFake(Adapter):
    """One adapter that answers by the schema it is handed; serves every role.

    `booook_fail` forces the BooookScore gate to fail. `raise_on_extraction_call` raises
    during the Nth extraction call to simulate a mid-run interrupt.
    """

    backend = "routingfake"

    def __init__(self, *, booook_fail: bool = False, raise_on_extraction_call: int | None = None) -> None:
        super().__init__()
        self.booook_fail = booook_fail
        self.raise_on_extraction_call = raise_on_extraction_call
        self.prompts: list[str] = []
        self.schema_calls: dict[str, int] = {}
        self._scene_seq = 0
        self._extraction_calls = 0

    def _bump(self, name: str) -> None:
        self.schema_calls[name] = self.schema_calls.get(name, 0) + 1

    def _text_for_schema(self, name: str) -> str:
        if name == "PremiseDossier":
            return _dossier_json()
        if name == "_LandmarkResponse":
            return _landmarks_json()
        if name == "GraphProposal":
            return _graph_proposal_json()
        if name == "GraphAnnotation":
            return _graph_annotation_json()
        if name == "ChapterFrontier":
            return _frontier_json()
        if name == "_SceneDraftResponse":
            self._scene_seq += 1
            return _scene_response_json(f"scn_{self._scene_seq}")
        if name == "ExtractionResult":
            self._extraction_calls += 1
            if self.raise_on_extraction_call and self._extraction_calls == self.raise_on_extraction_call:
                raise RuntimeError("simulated interrupt during extraction")
            return _extraction_json()
        if name == "PromiseTriageResponse":
            return _triage_json()
        if name == "_WindowResponse":
            return _booook_json(self.booook_fail)
        if name == "_TigerResponse":
            return _tiger_json()
        raise AssertionError(f"RoutingFake has no canned response for schema {name!r}")

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):  # noqa: ANN001
        self.prompts.append(prompt)
        now = time.time()
        if schema is None:
            return AdapterResult(self.backend, "s", CLEAN, None, now, now, 0.0, None, 0)
        name = schema.__name__
        self._bump(name)
        text = self._text_for_schema(name)
        parsed, error = parse_and_validate(text, schema)
        return AdapterResult(self.backend, "s", text, parsed, now, now, 0.0, error, 0)


def _factory(fake: Adapter):
    return lambda role: fake


def _base_config(condition: Condition, **kw) -> RunConfig:
    defaults = dict(
        condition=condition,
        n_candidates=1,
        critique_rounds=1,
        act_count=2,
        max_chapters_per_frontier=1,
        target_words=1_000_000,  # never the stop reason; chapter_budget stops the run
        chapter_budget=1,
    )
    defaults.update(kw)
    return RunConfig(**defaults)


def test_fixed_frontier_plans_once_and_consumes(tmp_path):
    """H1 arm: dynamic_frontier=False plans one frontier for the whole run and never
    replans between chapters (gate-failure replans aside)."""
    fake = RoutingFake()
    config = _base_config(Condition.FULL, chapter_budget=2, dynamic_frontier=False)
    result = run_novel(config, "the fraud brief", _factory(fake), tmp_path / "h1")
    assert result.accepted_count == 2
    # Exactly ONE frontier call despite two chapters (dynamic mode makes one per chapter).
    assert fake.schema_calls.get("ChapterFrontier", 0) == 1
    assert (result.run_dir / "artifacts" / "fixed-frontier.json").exists()


# --------------------------------------------------------------------------- #
# Config derivation
# --------------------------------------------------------------------------- #


def test_chapter_budget_derives_from_target_words():
    from metanovel.supervisor.config import RunConfig

    # Novella target: ceil(15000/2500)=6, +1 slack = 7 (the Phase 4 stall fix).
    assert RunConfig(target_words=15000).chapter_budget == 7
    # Small targets still get a usable budget, never 0.
    assert RunConfig(target_words=1000).chapter_budget == 2
    # Explicit pin (benchmark path) is respected.
    assert RunConfig(target_words=15000, chapter_budget=1).chapter_budget == 1


# --------------------------------------------------------------------------- #
# C0 — one-shot produces a manuscript
# --------------------------------------------------------------------------- #


def test_c0_produces_manuscript(tmp_path):
    fake = RoutingFake()
    config = _base_config(Condition.C0)
    result = run_novel(config, "write me a chapter about a crate", _factory(fake), tmp_path / "c0")

    assert result.condition is Condition.C0
    assert result.accepted_count == 1
    assert result.manuscript_path.read_text(encoding="utf-8").strip() == CLEAN
    assert (result.run_dir / "final" / "ch_1.txt").read_text(encoding="utf-8") == CLEAN
    assert (result.run_dir / "manifest.json").exists()
    # C0 never plans: no dossier/landmark/graph schema calls.
    assert fake.schema_calls == {}


# --------------------------------------------------------------------------- #
# The ablation ladder is additive — each level enables exactly one more layer
# --------------------------------------------------------------------------- #


def test_condition_ladder_enables_stages_additively(tmp_path):
    """C1 = outline only; C2 adds structured planning; C3 adds state extraction."""
    runs = {}
    for cond in [Condition.C1, Condition.C2, Condition.C3]:
        fake = RoutingFake()
        config = _base_config(cond, chapter_budget=1)
        result = run_novel(config, "a messy crate brief", _factory(fake), tmp_path / cond.value)
        assert result.accepted_count == 1
        runs[cond] = fake.schema_calls

    # C1: interpret + landmarks, no frontier/scene-plan, no graph, no extraction.
    assert set(runs[Condition.C1]) == {"PremiseDossier", "_LandmarkResponse"}
    # C2: adds the frontier + scene packets (structured planning), still no state/graph.
    assert "ChapterFrontier" in runs[Condition.C2] and "_SceneDraftResponse" in runs[Condition.C2]
    assert "ExtractionResult" not in runs[Condition.C2]
    assert "GraphProposal" not in runs[Condition.C2]  # graph is FULL-only
    # C3: adds state extraction (gate + ledger advance = 2 calls); still no graph.
    assert runs[Condition.C3].get("ExtractionResult") == 2
    assert "GraphProposal" not in runs[Condition.C3]


# --------------------------------------------------------------------------- #
# FULL — the whole loop, 2-chapter mini-run, full artifact trail
# --------------------------------------------------------------------------- #


def test_full_two_chapter_run_persists_everything(tmp_path):
    fake = RoutingFake()
    config = _base_config(Condition.FULL, chapter_budget=2)
    result = run_novel(config, "the fraud-holds-the-war brief", _factory(fake), tmp_path / "full")

    assert result.condition is Condition.FULL
    assert len(result.chapters) == 2
    assert result.accepted_count == 2
    assert result.gate_failures == 0

    rd = result.run_dir
    # Planning artifacts (persisted once).
    for rel in ["config.json", "artifacts/dossier.json", "artifacts/landmarks.json",
                "artifacts/graph.json", "artifacts/tension.json", "artifacts/progress.json"]:
        assert (rd / rel).exists(), rel
    # Per-chapter trail.
    for cid in ["ch_1", "ch_2"]:
        assert (rd / "final" / f"{cid}.txt").read_text(encoding="utf-8") == CLEAN
        assert (rd / "artifacts" / f"{cid}.ledger.json").exists()
        assert (rd / "artifacts" / f"{cid}.promises.json").exists()
        assert (rd / "metrics" / f"{cid}.verdict.json").exists()
    # Cross-chapter echo index (A5) is persisted as a diffable artifact.
    assert (rd / "artifacts" / "echo-index.json").exists()
    # Incremental quality tripwire writes one line per accepted chapter.
    qlines = (rd / "metrics" / "quality.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(qlines) == 2
    assert json.loads(qlines[0])["chapter"] == 1

    # Promise candidates from extraction MUST reach the pool (novella stress-run
    # regression: the pool stayed seeded-empty while facts flowed).
    pool = json.loads((rd / "artifacts" / "ch_2.promises.json").read_text(encoding="utf-8"))
    assert pool["promises"], "extracted promise candidates were dropped by the loop"
    assert pool["promises"][0]["latent_proposition"].startswith("The crate's true contents")
    # Dedupe: the same candidate extracted in both chapters lands exactly once.
    assert len(pool["promises"]) == 1
    # Triage flow-through: the scripted 'triggered' verdict advanced the promise off 'open'
    # (previously statuses never transitioned — the DO-NOT-PAY-EARLY-forever bug).
    assert pool["promises"][0]["status"] == "triggered"
    # Manuscript assembles both chapters.
    manuscript = result.manuscript_path.read_text(encoding="utf-8")
    assert manuscript.count(CLEAN) == 2
    # The full planning spine ran (graph is FULL-only).
    assert fake.schema_calls["PremiseDossier"] == 1
    assert fake.schema_calls["GraphProposal"] == 1
    assert fake.schema_calls["ChapterFrontier"] == 2  # one replan-free frontier per chapter


# --------------------------------------------------------------------------- #
# Resume — interrupt after chapter 1, rerun, chapter 1 is not redone
# --------------------------------------------------------------------------- #


def test_resume_after_interrupt_skips_completed_chapter(tmp_path):
    run_dir = tmp_path / "resume"
    config = _base_config(Condition.FULL, chapter_budget=2)

    # First run dies during chapter 2's gate extraction (call #3): ch1 fully persisted.
    dying = RoutingFake(raise_on_extraction_call=3)
    with pytest.raises(RuntimeError, match="simulated interrupt"):
        run_novel(config, "brief", _factory(dying), run_dir)

    # Checkpoint holds exactly chapter 1.
    mid = load_resume_state(run_dir)
    assert mid.resumed is True
    assert [c.index for c in mid.progress.chapters] == [1]
    assert mid.next_index == 2
    ch1_before = (run_dir / "final" / "ch_1.txt").read_text(encoding="utf-8")

    # Second run resumes with a healthy fake and completes chapter 2.
    healthy = RoutingFake()
    result = run_novel(config, "brief", _factory(healthy), run_dir)

    assert len(result.chapters) == 2
    assert [c.index for c in result.chapters] == [1, 2]
    assert result.resumed is True
    # Chapter 1 was reloaded, not rewritten.
    assert (run_dir / "final" / "ch_1.txt").read_text(encoding="utf-8") == ch1_before
    # Planning was reused from disk — the resume run never re-interpreted or re-planned.
    assert "PremiseDossier" not in healthy.schema_calls
    assert "_LandmarkResponse" not in healthy.schema_calls
    assert "GraphProposal" not in healthy.schema_calls
    # Only chapter 2 was drafted this run (one frontier + one scene plan).
    assert healthy.schema_calls["ChapterFrontier"] == 1


# --------------------------------------------------------------------------- #
# Gate failure — exactly one replan, then accept-best (no unbounded retry)
# --------------------------------------------------------------------------- #


def test_gate_failure_runs_one_replan_then_accepts_best(tmp_path):
    fake = RoutingFake(booook_fail=True)  # BooookScore gate fails on every attempt
    config = _base_config(Condition.FULL, chapter_budget=1)
    result = run_novel(config, "brief", _factory(fake), tmp_path / "gate")

    # The chapter was kept (accept-best) but flagged as an unresolved gate failure.
    assert len(result.chapters) == 1
    assert result.gate_failures == 1
    assert result.chapters[0].accepted is False
    assert result.chapters[0].gate_failed is True
    # Exactly TWO attempts for the one chapter: the original + a single replan. No third.
    assert fake.schema_calls["ChapterFrontier"] == 2
    assert fake.schema_calls["_SceneDraftResponse"] == 2

    # The failure was logged loudly (A9), not swallowed.
    events = [json.loads(line) for line in (result.run_dir / "events.jsonl").read_text().splitlines()]
    types = [e["event_type"] for e in events]
    assert types.count("gate_failed_replanning") == 1
    assert types.count("chapter_gate_unresolved") == 1
