"""Tests for the planning pipeline (src/metanovel/pipeline).

Unit tests drive each stage with a scripted FakeAdapter (no real LLM): interpreter
quality-hint merge, landmark budget arithmetic + salience warnings, graph assembly and
the validate-and-repair keep-best logic, frontier index continuity, scene-packet
state-citation resolution + salience-budget checks, and the deterministic seed stage.
Malformed-output paths assert the fail-loud PipelineError contract (A9).

One live integration test (marked `integration`) runs interpreter + landmarks + seeds
on benchmark item B5's brief through ClaudeAdapter and prints the dossier + landmarks
for the human reviewer (deliberately NOT the graph — kept cheap).
"""

from __future__ import annotations

import pytest

from metanovel.adapters.base import AdapterResult
from metanovel.artifacts.common import (
    EntityKind,
    EntityRef,
    KernelSatellite,
)
from metanovel.artifacts.control import (
    ActLandmark,
    CastSketch,
    CausalEdge,
    CausalEdgeKind,
    CausalEvent,
    CausalEventGraph,
    ChapterFrontier,
    ChapterPlan,
    DomainRule,
    IntentionalityFrame,
    PremiseDossier,
    QualityProfile,
)
from metanovel.artifacts.discourse import DurationMode, PlanForNarrating
from metanovel.artifacts.promises import Promise, PromiseLedger, PromiseStatus
from metanovel.artifacts.state import (
    AtomicFact,
    EntityRecord,
    PreOrPost,
    WorldStateLedger,
)
from metanovel.pipeline import (
    PipelineError,
    build_graph,
    interpret_brief,
    plan_frontier,
    plan_graph,
    plan_landmarks,
    plan_scene_packets,
    salience_budget_warnings,
    salience_warnings,
    seed_state,
    shape_for_genre,
)
from metanovel.pipeline.graph_planner import (
    EventTyping,
    GraphAnnotation,
    GraphProposal,
    ProposedEvent,
)
from metanovel.pipeline.landmarks import _LandmarkResponse
from metanovel.pipeline.scene_packets import _SceneDraft, _SceneDraftResponse
from metanovel.artifacts.common import DiscourseSpan


# --------------------------------------------------------------------------- #
# Fakes and builders
# --------------------------------------------------------------------------- #


class FakeAdapter:
    """Scripted stand-in for `Adapter`: each `run` pops the next prepared AdapterResult."""

    backend = "fake"

    def __init__(self, results: list[AdapterResult]) -> None:
        self._results = list(results)
        self.prompts: list[str] = []

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):  # noqa: ANN001
        self.prompts.append(prompt)
        return self._results.pop(0)


def _ok(parsed) -> AdapterResult:  # noqa: ANN001
    return AdapterResult(
        backend="fake",
        session_id="fake-session",
        text=parsed.model_dump_json(),
        parsed=parsed,
        started_at=0.0,
        finished_at=0.0,
        duration_s=0.0,
        error=None,
        malformed_retries=0,
    )


def _err(message: str = "invalid JSON") -> AdapterResult:
    return AdapterResult(
        backend="fake",
        session_id="fake-session",
        text="not json",
        parsed=None,
        started_at=0.0,
        finished_at=0.0,
        duration_s=0.0,
        error=message,
        malformed_retries=1,
    )


def _ref(entity_id: str, kind: EntityKind = EntityKind.character) -> EntityRef:
    return EntityRef(id=entity_id, kind=kind)


# --------------------------------------------------------------------------- #
# Interpreter
# --------------------------------------------------------------------------- #


def test_interpret_brief_merges_quality_hint() -> None:
    parsed = PremiseDossier(
        premise="A logistics officer uncovers accounting fraud holding a war together.",
        genre="military SF",
        target_length_words=6000,
        quality_profile=QualityProfile(
            quality_target="high",
            forbidden_failure_modes=["exposition dump"],
        ),
    )
    hint = QualityProfile(
        quality_target="commercial-fast",
        forbidden_failure_modes=["fake military jargon"],
    )
    adapter = FakeAdapter([_ok(parsed)])

    dossier = interpret_brief(adapter, "messy brief", hint, timestamp="2026-07-05T00:00:00Z")

    assert dossier.provenance is not None
    assert dossier.provenance.step == "interpreter"
    assert dossier.provenance.model == "fake"
    assert dossier.provenance.timestamp == "2026-07-05T00:00:00Z"
    # Hint wins the quality target; forbidden modes are the union, hint first.
    assert dossier.quality_profile is not None
    assert dossier.quality_profile.quality_target == "commercial-fast"
    assert dossier.quality_profile.forbidden_failure_modes == [
        "fake military jargon",
        "exposition dump",
    ]


def test_interpret_brief_no_hint_keeps_parsed_profile() -> None:
    parsed = PremiseDossier(premise="x", quality_profile=QualityProfile(quality_target="high"))
    dossier = interpret_brief(FakeAdapter([_ok(parsed)]), "brief")
    assert dossier.quality_profile is not None
    assert dossier.quality_profile.quality_target == "high"


def test_interpret_brief_fails_loud_on_adapter_error() -> None:
    with pytest.raises(PipelineError, match="interpreter failed"):
        interpret_brief(FakeAdapter([_err()]), "brief")


# --------------------------------------------------------------------------- #
# Landmarks — budget arithmetic + salience warnings
# --------------------------------------------------------------------------- #


def _act(
    index: int,
    *,
    budget: int | None = None,
    tensions: list[str] | None = None,
    fn: str | None = None,
    turning: list[str] | None = None,
) -> ActLandmark:
    return ActLandmark(
        act_id=f"act_{index}",
        index=index,
        dramatic_function=fn,
        word_budget=budget,
        entering_tensions=tensions or [],
        turning_point_obligations=turning or [],
    )


def test_plan_landmarks_normalizes_budgets_to_target_exactly() -> None:
    # Proposed budgets (1000/2000/1000) do not sum to the 9000-word target.
    response = _LandmarkResponse(
        acts=[
            _act(1, budget=1000, tensions=["t1"]),
            _act(2, budget=2000, tensions=["t2"]),
            _act(3, budget=1000, tensions=["t3"]),
        ]
    )
    dossier = PremiseDossier(premise="p", target_length_words=9000)
    acts = plan_landmarks(FakeAdapter([_ok(response)]), dossier, act_count=3)

    assert [a.word_budget for a in acts] == [2250, 4500, 2250]
    assert sum(a.word_budget for a in acts) == 9000  # exact


def test_plan_landmarks_equal_split_when_budgets_missing() -> None:
    response = _LandmarkResponse(acts=[_act(1), _act(2), _act(3)])
    dossier = PremiseDossier(premise="p", target_length_words=10000)
    acts = plan_landmarks(FakeAdapter([_ok(response)]), dossier)
    assert sum(a.word_budget for a in acts) == 10000
    # Even split with the rounding remainder absorbed by the last act (3333/3333/3334).
    assert acts[0].word_budget == 3333
    assert acts[-1].word_budget == 3334


def test_plan_landmarks_no_target_leaves_budgets_untouched() -> None:
    response = _LandmarkResponse(acts=[_act(1, budget=500), _act(2, budget=None)])
    dossier = PremiseDossier(premise="p")  # no target length
    acts = plan_landmarks(FakeAdapter([_ok(response)]), dossier, act_count=2)
    assert [a.word_budget for a in acts] == [500, None]


def test_salience_warnings_flags_missing_tensions_and_no_degradation() -> None:
    acts = [
        _act(1, tensions=[], fn="triumphant rise"),
        _act(2, tensions=["pressure"], fn="bigger triumph"),
    ]
    dossier = PremiseDossier(premise="p", genre="cosmic horror")
    warnings = salience_warnings(acts, dossier)
    assert any("entering_tensions" in w for w in warnings)  # act 1 has none
    assert any("degradation" in w for w in warnings)  # horror with no fall


def test_salience_warnings_clean_when_degradation_present() -> None:
    acts = [
        _act(1, tensions=["dread"], fn="descent begins"),
        _act(2, tensions=["loss"], fn="the collapse"),
    ]
    dossier = PremiseDossier(premise="p", genre="tragedy")
    assert salience_warnings(acts, dossier) == []


def test_plan_landmarks_fails_loud() -> None:
    with pytest.raises(PipelineError):
        plan_landmarks(FakeAdapter([_err()]), PremiseDossier(premise="p"))


# --------------------------------------------------------------------------- #
# Graph planner — assembly + validate/repair keep-best
# --------------------------------------------------------------------------- #


def _clean_proposal() -> GraphProposal:
    """setup evt_1 -> resolution evt_2; both kernels, both motivated."""
    return GraphProposal(
        events=[
            ProposedEvent(id="evt_1", summary="the inciting situation", agents=[_ref("chr_1")]),
            ProposedEvent(id="evt_2", summary="the resolution", agents=[_ref("chr_1")]),
        ],
        edges=[CausalEdge(source="evt_1", target="evt_2", kind=CausalEdgeKind.enables)],
        setup_event_id="evt_1",
        resolution_event_id="evt_2",
    )


def _clean_annotation() -> GraphAnnotation:
    return GraphAnnotation(
        typings=[
            EventTyping(event_id="evt_1", kernel_satellite=KernelSatellite.kernel),
            EventTyping(event_id="evt_2", kernel_satellite=KernelSatellite.kernel),
        ],
        intentionality_frames=[
            IntentionalityFrame(
                frame_id="int_1",
                character=_ref("chr_1"),
                goal="resolve the situation",
                motivating_event_id="evt_1",
                actions=["evt_1", "evt_2"],
            )
        ],
    )


def test_build_graph_defaults_untyped_events_to_satellite() -> None:
    proposal = _clean_proposal()
    annotation = GraphAnnotation(
        typings=[EventTyping(event_id="evt_1", kernel_satellite=KernelSatellite.kernel)]
    )  # evt_2 has no typing
    graph = build_graph(proposal, annotation)
    by_id = {e.id: e for e in graph.events}
    assert by_id["evt_1"].kernel_satellite is KernelSatellite.kernel
    assert by_id["evt_2"].kernel_satellite is KernelSatellite.satellite
    assert graph.provenance is not None and "evt_2" in (graph.provenance.note or "")


def test_plan_graph_clean_skips_repair() -> None:
    # Only two results provided; a repair call would raise IndexError.
    adapter = FakeAdapter([_ok(_clean_proposal()), _ok(_clean_annotation())])
    graph = plan_graph(adapter, PremiseDossier(premise="p"), [])
    assert len(graph.events) == 2
    assert graph.provenance is not None and graph.provenance.note != "post-repair"
    assert len(adapter.prompts) == 2  # propose + annotate, no repair


def test_plan_graph_repairs_when_repair_reduces_errors() -> None:
    # Proposal has a dead-end / disconnected kernel evt_3.
    proposal = GraphProposal(
        events=[
            ProposedEvent(id="evt_1", summary="setup", agents=[_ref("chr_1")]),
            ProposedEvent(id="evt_2", summary="resolution", agents=[_ref("chr_1")]),
            ProposedEvent(id="evt_3", summary="orphan kernel", agents=[_ref("chr_1")]),
        ],
        edges=[CausalEdge(source="evt_1", target="evt_2", kind=CausalEdgeKind.enables)],
        setup_event_id="evt_1",
        resolution_event_id="evt_2",
    )
    annotation = GraphAnnotation(
        typings=[
            EventTyping(event_id="evt_1", kernel_satellite=KernelSatellite.kernel),
            EventTyping(event_id="evt_2", kernel_satellite=KernelSatellite.kernel),
            EventTyping(event_id="evt_3", kernel_satellite=KernelSatellite.kernel),
        ],
        intentionality_frames=[
            IntentionalityFrame(
                frame_id="int_1",
                character=_ref("chr_1"),
                goal="g",
                actions=["evt_1", "evt_2", "evt_3"],
            )
        ],
    )
    repaired = CausalEventGraph(
        events=[
            CausalEvent(id="evt_1", summary="setup", kernel_satellite=KernelSatellite.kernel, agents=[_ref("chr_1")]),
            CausalEvent(id="evt_2", summary="resolution", kernel_satellite=KernelSatellite.kernel, agents=[_ref("chr_1")]),
        ],
        edges=[CausalEdge(source="evt_1", target="evt_2", kind=CausalEdgeKind.enables)],
        intentionality_frames=annotation.intentionality_frames,
    )
    adapter = FakeAdapter([_ok(proposal), _ok(annotation), _ok(repaired)])
    graph = plan_graph(adapter, PremiseDossier(premise="p"), [])

    assert len(adapter.prompts) == 3  # propose + annotate + one repair round
    assert graph.provenance is not None and graph.provenance.note == "post-repair"
    assert {e.id for e in graph.events} == {"evt_1", "evt_2"}  # repaired version kept


def test_plan_graph_keeps_original_when_repair_does_not_help() -> None:
    proposal = GraphProposal(
        events=[
            ProposedEvent(id="evt_1", summary="setup", agents=[_ref("chr_1")]),
            ProposedEvent(id="evt_2", summary="resolution", agents=[_ref("chr_1")]),
            ProposedEvent(id="evt_3", summary="orphan kernel", agents=[_ref("chr_1")]),
        ],
        edges=[CausalEdge(source="evt_1", target="evt_2", kind=CausalEdgeKind.enables)],
        setup_event_id="evt_1",
        resolution_event_id="evt_2",
    )
    annotation = GraphAnnotation(
        typings=[
            EventTyping(event_id="evt_1", kernel_satellite=KernelSatellite.kernel),
            EventTyping(event_id="evt_2", kernel_satellite=KernelSatellite.kernel),
            EventTyping(event_id="evt_3", kernel_satellite=KernelSatellite.kernel),
        ],
        intentionality_frames=[
            IntentionalityFrame(frame_id="int_1", character=_ref("chr_1"), goal="g", actions=["evt_1", "evt_2", "evt_3"])
        ],
    )
    # Repair returns an equally-broken graph (evt_3 still a dead-end kernel).
    bad_repair = build_graph(proposal, annotation)
    adapter = FakeAdapter([_ok(proposal), _ok(annotation), _ok(bad_repair)])
    graph = plan_graph(adapter, PremiseDossier(premise="p"), [])

    assert len(adapter.prompts) == 3  # repair was attempted
    # Original (pre-repair) kept on tie: provenance note is the assembly note, not post-repair.
    assert graph.provenance is not None and graph.provenance.note != "post-repair"
    assert {e.id for e in graph.events} == {"evt_1", "evt_2", "evt_3"}


def test_plan_graph_empty_proposal_fails_loud() -> None:
    empty = GraphProposal(events=[], edges=[], setup_event_id="evt_1", resolution_event_id="evt_2")
    with pytest.raises(PipelineError, match="no events"):
        plan_graph(FakeAdapter([_ok(empty)]), PremiseDossier(premise="p"), [])


# --------------------------------------------------------------------------- #
# Frontier
# --------------------------------------------------------------------------- #


def test_plan_frontier_reindexes_and_truncates_to_window() -> None:
    frontier = ChapterFrontier(
        chapters=[
            ChapterPlan(chapter_id="ch_99", index=99, objective="a"),
            ChapterPlan(chapter_id="ch_100", index=100, objective="b"),
            ChapterPlan(chapter_id="ch_101", index=101, objective="c"),
            ChapterPlan(chapter_id="ch_102", index=102, objective="d"),
        ]
    )
    graph = CausalEventGraph()
    result = plan_frontier(
        FakeAdapter([_ok(frontier)]), graph=graph, landmarks=[], start_index=4, max_chapters=3
    )
    assert [c.index for c in result.chapters] == [4, 5, 6]  # reindexed, truncated to 3
    assert [c.chapter_id for c in result.chapters] == ["ch_4", "ch_5", "ch_6"]
    assert result.provenance is not None and result.provenance.step == "frontier"


def test_plan_frontier_empty_fails_loud() -> None:
    with pytest.raises(PipelineError, match="no chapters"):
        plan_frontier(
            FakeAdapter([_ok(ChapterFrontier(chapters=[]))]),
            graph=CausalEventGraph(),
            landmarks=[],
        )


# --------------------------------------------------------------------------- #
# Scene packets — state-citation resolution + salience budget
# --------------------------------------------------------------------------- #


def _ledger_with_facts() -> WorldStateLedger:
    return WorldStateLedger(
        entities=[
            EntityRecord(entity=_ref("chr_1"), attributes={"role": "officer"}),
            EntityRecord(entity=_ref("chr_2"), attributes={"role": "admiral"}),
        ],
        facts=[
            AtomicFact(fact_id="fact_1", statement="chr_1 is exhausted", subject=_ref("chr_1"), pre_or_post=PreOrPost.post),
            AtomicFact(fact_id="fact_2", statement="chr_1 distrusts command", subject=_ref("chr_1"), pre_or_post=PreOrPost.post),
            AtomicFact(fact_id="fact_3", statement="chr_2 is hiding losses", subject=_ref("chr_2"), pre_or_post=PreOrPost.post),
        ],
    )


def test_plan_scene_packets_resolves_state_citations_and_promises() -> None:
    ledger = _ledger_with_facts()
    promises = PromiseLedger(
        promises=[
            Promise(promise_id="prm_1", setup_span=DiscourseSpan(chapter=1), latent_proposition="the fraud will surface", trigger_condition="audit runs", status=PromiseStatus.open),
            Promise(promise_id="prm_2", setup_span=DiscourseSpan(chapter=1), latent_proposition="paid off", trigger_condition="x", status=PromiseStatus.paid),
        ]
    )
    response = _SceneDraftResponse(
        scenes=[
            _SceneDraft(scene_id="scn_1", objective="the audit", participant_ids=["chr_1"], duration=DurationMode.scene, psychic_distance=4),
            _SceneDraft(scene_id="scn_2", objective="aftermath", participant_ids=["chr_1", "chr_2"], duration=DurationMode.summary, psychic_distance=2),
        ]
    )
    chapter = ChapterPlan(chapter_id="ch_1", index=1, objective="expose the fraud")
    plan = plan_scene_packets(FakeAdapter([_ok(response)]), chapter=chapter, ledger=ledger, promises=promises)

    # Scene 1 (chr_1) cites only chr_1 facts; scene 2 (chr_1+chr_2) cites all three.
    assert plan.packets[0].state_citations == ["fact_1", "fact_2"]
    assert plan.packets[1].state_citations == ["fact_1", "fact_2", "fact_3"]
    # Only the open promise is active; the paid one is excluded.
    assert plan.packets[0].active_promise_ids == ["prm_1"]
    # Participants resolved to ledger refs (kind preserved).
    assert plan.packets[1].participants[1].id == "chr_2"
    assert len(plan.narrating) == 2
    assert plan.warnings == []  # duration + psychic distance both vary


def test_scene_packets_salience_budget_warns_on_uniformity() -> None:
    narrating = [
        PlanForNarrating(scene_id="scn_1", duration=DurationMode.scene, psychic_distance=3),
        PlanForNarrating(scene_id="scn_2", duration=DurationMode.scene, psychic_distance=3),
    ]
    warnings = salience_budget_warnings(narrating)
    assert any("duration" in w for w in warnings)
    assert any("psychic distance" in w for w in warnings)


def test_scene_packets_single_scene_is_exempt_from_salience_check() -> None:
    assert salience_budget_warnings([PlanForNarrating(scene_id="scn_1")]) == []


def test_plan_scene_packets_fails_loud_and_on_empty() -> None:
    with pytest.raises(PipelineError):
        plan_scene_packets(FakeAdapter([_err()]), chapter=ChapterPlan(chapter_id="ch_1", index=1, objective="o"))
    with pytest.raises(PipelineError, match="no scenes"):
        plan_scene_packets(
            FakeAdapter([_ok(_SceneDraftResponse(scenes=[]))]),
            chapter=ChapterPlan(chapter_id="ch_1", index=1, objective="o"),
        )


# --------------------------------------------------------------------------- #
# Seeds — deterministic projection
# --------------------------------------------------------------------------- #


def test_seed_state_projects_cast_rules_and_tension() -> None:
    dossier = PremiseDossier(
        premise="p",
        genre="LitRPG progression fantasy",
        target_length_words=4000,
        cast_sketches=[
            CastSketch(entity=_ref("chr_1"), sketch="the grinder", role="protagonist"),
        ],
        domain_rules=[
            DomainRule(rule_id="r1", statement="mana regenerates at 1/sec", domain="magic"),
        ],
    )
    landmarks = [_act(1, budget=1000), _act(2, budget=3000)]
    bundle = seed_state(dossier, landmarks, timestamp="2026-07-05T00:00:00Z")

    # Cast -> entity records.
    assert len(bundle.ledger.entities) == 1
    assert bundle.ledger.entities[0].attributes["role"] == "protagonist"
    # Domain rule -> checkable standing fact with predicate = domain.
    assert len(bundle.ledger.facts) == 1
    fact = bundle.ledger.facts[0]
    assert fact.predicate == "magic"
    assert fact.pre_or_post is PreOrPost.pre
    assert fact.subject.id == "ent_world"
    # Promise ledger empty but typed with provenance.
    assert bundle.promises.promises == []
    assert bundle.promises.provenance is not None
    # Tension: LitRPG -> rags_to_riches; points sampled at open + act boundaries.
    assert bundle.tension.shape_preset == "rags_to_riches"
    positions = [p.position for p in bundle.tension.target_points]
    assert positions[0] == 0.0
    assert positions == sorted(positions)  # monotonic non-decreasing
    assert all(0.0 <= p.tension <= 1.0 for p in bundle.tension.target_points)


def test_shape_for_genre_mapping() -> None:
    assert shape_for_genre("epic tragedy") == "icarus"
    assert shape_for_genre("progression fantasy") == "rags_to_riches"
    assert shape_for_genre("detective mystery") == "man_in_a_hole"
    assert shape_for_genre(None) == "man_in_a_hole"  # default


def test_seed_state_no_landmarks_falls_back_to_endpoints() -> None:
    bundle = seed_state(PremiseDossier(premise="p", genre="thriller"))
    positions = [p.position for p in bundle.tension.target_points]
    assert positions == [0.0, 1.0]


# --------------------------------------------------------------------------- #
# Live integration — B5 brief through interpreter + landmarks + seeds
# --------------------------------------------------------------------------- #

_B5_BRIEF = (
    "Now deliberately do the opposite end of the dial. Write a compulsively readable "
    "LitRPG chapter with a clear power progression hook, one fight, one skill unlock, "
    "and a chapter-end teaser. It should still be coherent, just intentionally "
    "commercial and fast rather than literary."
)


@pytest.mark.integration
@pytest.mark.slow
def test_pipeline_live_b5() -> None:
    from metanovel.adapters import ClaudeAdapter

    hint = QualityProfile(
        quality_target="commercial-fast",
        forbidden_failure_modes=[
            "muddy action geography",
            "overcomplicated system text",
            "prestige-prose slowing the pacing",
            "generic quest filler",
        ],
    )
    adapter = ClaudeAdapter(allowed_tools=[])
    try:
        dossier = interpret_brief(adapter, _B5_BRIEF, hint, timeout_s=600)
        landmarks = plan_landmarks(adapter, dossier, act_count=3, timeout_s=600)
    finally:
        adapter.close()

    bundle = seed_state(dossier, landmarks)
    warnings = salience_warnings(landmarks, dossier)

    print("\n=== LIVE PIPELINE: B5 LitRPG Slop Control ===")
    print(f"premise: {dossier.premise}")
    print(f"genre: {dossier.genre}  target_words: {dossier.target_length_words}")
    print(f"themes: {dossier.themes}")
    print(f"domain_rules: {[(r.rule_id, r.domain, r.statement) for r in dossier.domain_rules]}")
    print(f"cast: {[(c.entity.id, c.entity.name, c.role) for c in dossier.cast_sketches]}")
    qp = dossier.quality_profile
    print(f"quality_target: {qp.quality_target if qp else None}")
    print(f"forbidden_failure_modes: {qp.forbidden_failure_modes if qp else None}")
    print(f"\nlandmarks ({len(landmarks)} acts), budgets sum = {sum((a.word_budget or 0) for a in landmarks)}:")
    for a in landmarks:
        print(f"  act {a.index} [{a.word_budget}w] {a.dramatic_function}")
        print(f"    turning points: {a.turning_point_obligations}")
        print(f"    entering tensions: {a.entering_tensions}")
    print(f"\nsalience warnings: {warnings}")
    print(f"tension shape: {bundle.tension.shape_preset}, points: {[(p.position, p.tension) for p in bundle.tension.target_points]}")
    print(f"seed ledger entities: {[e.entity.id for e in bundle.ledger.entities]}")

    assert dossier.premise
    assert dossier.quality_profile is not None
    # Hint deal-breakers survived the merge.
    assert "generic quest filler" in dossier.quality_profile.forbidden_failure_modes
    assert len(landmarks) == 3
    if dossier.target_length_words:
        assert sum((a.word_budget or 0) for a in landmarks) == dossier.target_length_words
