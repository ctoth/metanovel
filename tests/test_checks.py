"""Tests for the symbolic consistency checkers (src/metanovel/checks).

Every checker has at least one fixture that FIRES it and one that passes clean, and the
canonical failure cases from the build task are all present: revived object,
interval-overlap contradiction, focalization leak, dead-end kernel, dangling promise,
premature payoff, dramatically-inert chapter.

The committed mini-story fixtures (tests/fixtures/artifacts, the smuggler/customs premise)
are loaded read-only as clean baselines; dirty variants are constructed in-test and never
written back.
"""

from __future__ import annotations

from pathlib import Path

from metanovel.artifacts import (
    ActiveThreat,
    AtomicFact,
    CausalEdge,
    CausalEdgeKind,
    CausalEvent,
    CausalEventGraph,
    ChapterFrontier,
    ChapterPlan,
    CharacterKnowledge,
    DiscourseSpan,
    EntityKind,
    EntityRef,
    IntentionalityFrame,
    IntentionalityStatus,
    ItemState,
    KernelSatellite,
    PreOrPost,
    PrivateBelief,
    Promise,
    PromiseLedger,
    PromiseStatus,
    StoryTime,
    TruthStatus,
    WorldStateLedger,
)
from metanovel.checks import (
    CheckConfig,
    FactTriple,
    Severity,
    check_acting_on_unknown,
    check_all,
    check_fact_contradictions,
    check_focalization_leak,
    check_inert_chapters,
    check_item_monotonicity,
    check_promises,
    validate_graph,
)
from metanovel.checks.intervals import intervals_overlap

FIXTURES = Path(__file__).parent / "fixtures" / "artifacts"


def _ids(findings, check_id):
    return [f for f in findings if f.check_id == check_id]


def _char(cid: str) -> EntityRef:
    return EntityRef(id=cid, kind=EntityKind.character)


def _obj(oid: str) -> EntityRef:
    return EntityRef(id=oid, kind=EntityKind.object)


# --------------------------------------------------------------------------- #
# facts — FACTTRACK interval-overlap contradiction
# --------------------------------------------------------------------------- #


def _fact(fid: str, subject: EntityRef, frm: StoryTime, until: StoryTime) -> AtomicFact:
    return AtomicFact(
        fact_id=fid,
        statement=f"{subject.id} @ {fid}",
        subject=subject,
        pre_or_post=PreOrPost.post,
        valid_from=frm,
        valid_until=until,
    )


def test_facts_contradiction_fires_on_overlapping_incompatible_values():
    cache = _obj("obj_coincache")
    facts = [
        _fact("fact_a", cache, StoryTime(chapter_index=1), StoryTime(chapter_index=3)),
        _fact("fact_b", cache, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="location", value="hull compartment"),
        "fact_b": FactTriple(predicate="location", value="cargo hold"),
    }
    findings = check_fact_contradictions(facts, triples=triples)
    assert len(findings) == 1
    assert findings[0].check_id == "facts.interval_overlap_contradiction"
    # location is freely mutable (movement is normal): warning, not error
    assert findings[0].severity is Severity.warning
    assert set(findings[0].subjects) == {"fact_a", "fact_b"}


def test_facts_contradiction_sticky_predicate_is_error():
    pell = _obj("chr_pellaeon")
    facts = [
        _fact("fact_a", pell, StoryTime(chapter_index=1), StoryTime(chapter_index=3)),
        _fact("fact_b", pell, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="rank", value="Captain"),
        "fact_b": FactTriple(predicate="rank", value="Admiral"),
    }
    findings = check_fact_contradictions(facts, triples=triples)
    assert len(findings) == 1
    # rank is sticky (changes need an on-page event): error severity
    assert findings[0].severity is Severity.error


def test_facts_contradiction_lexical_variants_not_flagged():
    thrawn = _obj("chr_thrawn")
    facts = [
        _fact("fact_a", thrawn, StoryTime(chapter_index=1), StoryTime(chapter_index=3)),
        _fact("fact_b", thrawn, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="rank", value="Grand Admiral"),
        "fact_b": FactTriple(
            predicate="rank", value="the rank of Grand Admiral and its white uniform"
        ),
    }
    assert check_fact_contradictions(facts, triples=triples) == []


def test_facts_supersession_movement_churn_not_flagged():
    """R1 full-run lesson: sequential travel must not accumulate overlap pairs."""
    luke = _obj("chr_luke")
    facts = [
        _fact("fact_a", luke, StoryTime(chapter_index=1), None),
        _fact("fact_b", luke, StoryTime(chapter_index=5), None),
        _fact("fact_c", luke, StoryTime(chapter_index=9), None),
    ]
    triples = {
        "fact_a": FactTriple(predicate="location", value="Coruscant"),
        "fact_b": FactTriple(predicate="location", value="Dagobah"),
        "fact_c": FactTriple(predicate="location", value="Nkllon"),
    }
    assert check_fact_contradictions(facts, triples=triples) == []


def test_facts_supersession_same_chapter_simultaneity_still_flagged():
    """Two different locations asserted for the same story time = real conflict."""
    luke = _obj("chr_luke")
    facts = [
        _fact("fact_a", luke, StoryTime(chapter_index=5), None),
        _fact("fact_b", luke, StoryTime(chapter_index=5), None),
    ]
    triples = {
        "fact_a": FactTriple(predicate="location", value="Dagobah"),
        "fact_b": FactTriple(predicate="location", value="Coruscant"),
    }
    findings = check_fact_contradictions(facts, triples=triples)
    assert len(findings) == 1
    assert findings[0].severity is Severity.warning


def test_facts_supersession_does_not_touch_sticky_predicates():
    """Rank changes across chapters must still collide (no supersession)."""
    pell = _obj("chr_pellaeon")
    facts = [
        _fact("fact_a", pell, StoryTime(chapter_index=1), None),
        _fact("fact_b", pell, StoryTime(chapter_index=13), None),
    ]
    triples = {
        "fact_a": FactTriple(predicate="rank", value="Captain"),
        "fact_b": FactTriple(predicate="rank", value="Admiral"),
    }
    findings = check_fact_contradictions(facts, triples=triples)
    assert len(findings) == 1
    assert findings[0].severity is Severity.error


def test_facts_contradiction_non_exclusive_predicate_skipped():
    thrawn = _obj("chr_thrawn")
    facts = [
        _fact("fact_a", thrawn, StoryTime(chapter_index=1), StoryTime(chapter_index=3)),
        _fact("fact_b", thrawn, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="role", value="fleet commander"),
        "fact_b": FactTriple(predicate="role", value="Warlord"),
    }
    # 'role' is multi-valued: complementary facts, not a contradiction
    assert check_fact_contradictions(facts, triples=triples) == []


def test_facts_contradiction_clean_when_intervals_disjoint():
    cache = _obj("obj_coincache")
    facts = [
        _fact("fact_a", cache, StoryTime(chapter_index=1), StoryTime(chapter_index=2)),
        _fact("fact_b", cache, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="location", value="hull compartment"),
        "fact_b": FactTriple(predicate="location", value="cargo hold"),
    }
    # Half-open intervals abut at chapter 2 -> no overlap -> a legal state transition.
    assert check_fact_contradictions(facts, triples=triples) == []


def test_facts_negation_pair_contradiction():
    mara = _char("chr_mara")
    facts = [
        _fact("fact_a", mara, StoryTime(chapter_index=1), StoryTime(chapter_index=5)),
        _fact("fact_b", mara, StoryTime(chapter_index=2), StoryTime(chapter_index=3)),
    ]
    triples = {
        "fact_a": FactTriple(predicate="alive", value="true"),
        "fact_b": FactTriple(predicate="alive", value="true", negated=True),
    }
    findings = check_fact_contradictions(facts, triples=triples)
    assert len(findings) == 1


def test_facts_without_triples_cannot_detect_from_free_text():
    # v0 honesty: no triples supplied -> no free-text contradiction inference.
    cache = _obj("obj_coincache")
    facts = [
        _fact("fact_a", cache, StoryTime(chapter_index=1), StoryTime(chapter_index=3)),
        _fact("fact_b", cache, StoryTime(chapter_index=2), StoryTime(chapter_index=4)),
    ]
    assert check_fact_contradictions(facts) == []


def test_intervals_overlap_open_ended():
    # None bound = open. [1, None) overlaps [3, 4).
    assert intervals_overlap(
        StoryTime(chapter_index=1), None, StoryTime(chapter_index=3),
        StoryTime(chapter_index=4),
    )
    # [None, 2) does not overlap [2, None) (half-open, abutting).
    assert not intervals_overlap(
        None, StoryTime(chapter_index=2), StoryTime(chapter_index=2), None
    )


# --------------------------------------------------------------------------- #
# items — SCORE monotonicity
# --------------------------------------------------------------------------- #


def test_items_revived_object_fires():
    histories = {
        "obj_sword": [
            (StoryTime(chapter_index=1), ItemState.active),
            (StoryTime(chapter_index=2), ItemState.destroyed),
            (StoryTime(chapter_index=5), ItemState.active),
        ]
    }
    findings = check_item_monotonicity(histories)
    revived = _ids(findings, "items.revived_object")
    assert len(revived) == 1
    assert revived[0].severity is Severity.error
    assert revived[0].subjects == ["obj_sword"]
    assert revived[0].story_time == StoryTime(chapter_index=5)


def test_items_recovered_lost_is_warning():
    histories = {
        "obj_locket": [
            (StoryTime(chapter_index=1), ItemState.active),
            (StoryTime(chapter_index=2), ItemState.lost),
            (StoryTime(chapter_index=4), ItemState.active),
        ]
    }
    findings = check_item_monotonicity(histories)
    recovered = _ids(findings, "items.recovered_lost")
    assert len(recovered) == 1
    assert recovered[0].severity is Severity.warning


def test_items_clean_decay_passes():
    histories = {
        "obj_ship": [
            (StoryTime(chapter_index=1), ItemState.active),
            (StoryTime(chapter_index=3), ItemState.destroyed),
        ]
    }
    assert check_item_monotonicity(histories) == []


def test_items_history_is_sorted_before_checking():
    # Out-of-order input must not manufacture a false transition.
    histories = {
        "obj_ship": [
            (StoryTime(chapter_index=3), ItemState.destroyed),
            (StoryTime(chapter_index=1), ItemState.active),
        ]
    }
    assert check_item_monotonicity(histories) == []


# --------------------------------------------------------------------------- #
# knowledge — focalization leak + acting on unknown
# --------------------------------------------------------------------------- #


def test_focalization_leak_fires():
    knowledge = [
        CharacterKnowledge(
            character=_char("chr_okonkwo"),
            known_fact_ids=[],
            private_beliefs=[
                PrivateBelief(
                    proposition="Mara hides something.", truth_status=TruthStatus.true
                )
            ],
        )
    ]
    findings = check_focalization_leak(
        "chr_okonkwo", ["fact_coins_hidden"], knowledge
    )
    leaks = _ids(findings, "knowledge.focalization_leak")
    assert len(leaks) == 1
    assert leaks[0].severity is Severity.error
    assert set(leaks[0].subjects) == {"chr_okonkwo", "fact_coins_hidden"}


def test_focalization_leak_clean_when_fact_known():
    knowledge = [
        CharacterKnowledge(
            character=_char("chr_mara"), known_fact_ids=["fact_coins_hidden"]
        )
    ]
    assert check_focalization_leak("chr_mara", ["fact_coins_hidden"], knowledge) == []


def test_focalizer_without_record_yields_info():
    findings = check_focalization_leak("chr_ghost", ["fact_x"], [])
    assert len(findings) == 1
    assert findings[0].check_id == "knowledge.focalizer_unknown"
    assert findings[0].severity is Severity.info


def test_false_private_belief_is_not_flagged():
    # A false belief held with conviction is drama, never an error.
    knowledge = [
        CharacterKnowledge(
            character=_char("chr_mara"),
            known_fact_ids=["fact_coins_hidden"],
            private_beliefs=[
                PrivateBelief(
                    proposition="The customs officer is asleep.",
                    truth_status=TruthStatus.false,
                )
            ],
        )
    ]
    assert check_focalization_leak("chr_mara", ["fact_coins_hidden"], knowledge) == []


def test_acting_on_unknown_event_error_with_witness_map():
    frames = [
        IntentionalityFrame(
            frame_id="int_x",
            character=_char("chr_mara"),
            goal="Flee the ambush",
            motivating_event_id="evt_ambush",
            status=IntentionalityStatus.active,
        )
    ]
    # Mara is not among the ambush's knowers.
    findings = check_acting_on_unknown(
        frames, event_known_to={"evt_ambush": {"chr_okonkwo"}}
    )
    acts = _ids(findings, "knowledge.acts_on_unknown_event")
    assert len(acts) == 1
    assert acts[0].severity is Severity.error


def test_acting_on_unknown_clean_when_character_knows():
    frames = [
        IntentionalityFrame(
            frame_id="int_x",
            character=_char("chr_mara"),
            goal="Flee the ambush",
            motivating_event_id="evt_ambush",
            status=IntentionalityStatus.active,
        )
    ]
    assert (
        check_acting_on_unknown(frames, event_known_to={"evt_ambush": {"chr_mara"}})
        == []
    )


def test_acting_on_unknown_warns_when_no_motivating_event():
    frames = [
        IntentionalityFrame(
            frame_id="int_y",
            character=_char("chr_mara"),
            goal="Do a thing",
            motivating_event_id=None,
            status=IntentionalityStatus.active,
        )
    ]
    findings = check_acting_on_unknown(frames)
    acts = _ids(findings, "knowledge.acts_on_unknown_event")
    assert len(acts) == 1
    assert acts[0].severity is Severity.warning


# --------------------------------------------------------------------------- #
# graph — causal graph validation
# --------------------------------------------------------------------------- #


def _clean_graph() -> CausalEventGraph:
    return CausalEventGraph.from_json_file(FIXTURES / "causal_event_graph.json")


def test_clean_graph_passes():
    findings = validate_graph(
        _clean_graph(), setup_event_id="evt_debt", resolution_event_id="evt_payoff"
    )
    assert findings == []


def test_graph_dead_end_kernel_fires():
    graph = CausalEventGraph(
        events=[
            CausalEvent(
                id="evt_a", summary="setup", kernel_satellite=KernelSatellite.kernel
            ),
            CausalEvent(
                id="evt_b",
                summary="resolution",
                kernel_satellite=KernelSatellite.kernel,
            ),
            CausalEvent(
                id="evt_dead",
                summary="kernel with no outgoing edge",
                kernel_satellite=KernelSatellite.kernel,
                agents=[_char("chr_mara")],
            ),
        ],
        edges=[
            CausalEdge(source="evt_a", target="evt_b", kind=CausalEdgeKind.enables),
            CausalEdge(source="evt_a", target="evt_dead", kind=CausalEdgeKind.enables),
        ],
        intentionality_frames=[
            IntentionalityFrame(
                frame_id="int_m",
                character=_char("chr_mara"),
                goal="g",
                actions=["evt_a", "evt_b", "evt_dead"],
            )
        ],
    )
    findings = validate_graph(
        graph, setup_event_id="evt_a", resolution_event_id="evt_b"
    )
    dead = _ids(findings, "graph.dead_end_kernel")
    assert [f.subjects for f in dead] == [["evt_dead"]]
    assert dead[0].severity is Severity.error


def test_graph_kernel_disconnected_fires():
    graph = CausalEventGraph(
        events=[
            CausalEvent(id="evt_a", summary="setup",
                        kernel_satellite=KernelSatellite.kernel),
            CausalEvent(id="evt_b", summary="resolution",
                        kernel_satellite=KernelSatellite.kernel),
            CausalEvent(id="evt_float", summary="floating kernel",
                        kernel_satellite=KernelSatellite.kernel,
                        agents=[_char("chr_mara")]),
        ],
        edges=[CausalEdge(source="evt_a", target="evt_b",
                          kind=CausalEdgeKind.enables)],
        intentionality_frames=[
            IntentionalityFrame(frame_id="int_m", character=_char("chr_mara"),
                                goal="g", actions=["evt_a", "evt_b", "evt_float"])
        ],
    )
    findings = validate_graph(
        graph, setup_event_id="evt_a", resolution_event_id="evt_b"
    )
    assert _ids(findings, "graph.kernel_disconnected")
    assert _ids(findings, "graph.orphan_subplot")  # evt_float is its own component


def test_graph_unmotivated_kernel_fires():
    graph = CausalEventGraph(
        events=[
            CausalEvent(id="evt_a", summary="setup",
                        kernel_satellite=KernelSatellite.kernel,
                        agents=[_char("chr_mara")]),
            CausalEvent(id="evt_b", summary="a kernel act by an agent with no frame",
                        kernel_satellite=KernelSatellite.kernel,
                        agents=[_char("chr_stranger")]),
        ],
        edges=[CausalEdge(source="evt_a", target="evt_b",
                          kind=CausalEdgeKind.enables)],
        intentionality_frames=[
            IntentionalityFrame(frame_id="int_m", character=_char("chr_mara"),
                                goal="g", actions=["evt_a"])
        ],
    )
    findings = validate_graph(graph)
    unmotivated = _ids(findings, "graph.unmotivated_kernel")
    assert unmotivated[0].subjects == ["evt_b"]
    assert unmotivated[0].severity is Severity.error


def test_graph_unmotivated_satellite_is_info():
    graph = CausalEventGraph(
        events=[
            CausalEvent(id="evt_a", summary="kernel",
                        kernel_satellite=KernelSatellite.kernel,
                        agents=[_char("chr_mara")]),
            CausalEvent(id="evt_tex", summary="texture, no agent frame",
                        kernel_satellite=KernelSatellite.satellite,
                        agents=[_char("chr_stranger")]),
        ],
        edges=[CausalEdge(source="evt_a", target="evt_tex",
                          kind=CausalEdgeKind.enables)],
        intentionality_frames=[
            IntentionalityFrame(frame_id="int_m", character=_char("chr_mara"),
                                goal="g", actions=["evt_a"])
        ],
    )
    findings = validate_graph(graph)
    sats = _ids(findings, "graph.unmotivated_satellite")
    assert sats[0].severity is Severity.info


# --------------------------------------------------------------------------- #
# promises — Foreshadow-Trigger-Payoff
# --------------------------------------------------------------------------- #


def _open_promise(pid: str, setup_chapter: int, **kw) -> Promise:
    return Promise(
        promise_id=pid,
        setup_span=DiscourseSpan(chapter=setup_chapter, scene=1),
        latent_proposition="something will surface",
        trigger_condition="the moment comes",
        **kw,
    )


def test_clean_promise_ledger_passes():
    ledger = PromiseLedger.from_json_file(FIXTURES / "promise_ledger.json")
    # The fixture promise is paid with a payoff span+event; nothing should fire.
    assert check_promises(ledger, current_chapter=3) == []


def test_promise_dangling_warning():
    ledger = PromiseLedger(promises=[_open_promise("prm_x", setup_chapter=1)])
    findings = check_promises(ledger, current_chapter=6, dangling_after_chapters=3)
    dangling = _ids(findings, "promises.dangling_setup")
    assert len(dangling) == 1
    assert dangling[0].severity is Severity.warning


def test_promise_dangling_error_at_end():
    ledger = PromiseLedger(promises=[_open_promise("prm_x", setup_chapter=1)])
    findings = check_promises(ledger, at_end=True)
    dangling = _ids(findings, "promises.dangling_setup")
    assert len(dangling) == 1
    assert dangling[0].severity is Severity.error


def test_promise_premature_payoff_fires():
    ledger = PromiseLedger(
        promises=[
            _open_promise(
                "prm_x",
                setup_chapter=1,
                payoff=DiscourseSpan(chapter=2, scene=1),
                status=PromiseStatus.open,
            )
        ]
    )
    findings = check_promises(ledger, current_chapter=2)
    premature = _ids(findings, "promises.premature_payoff")
    assert len(premature) == 1
    assert premature[0].severity is Severity.error


def test_promise_paid_without_payoff_fires():
    ledger = PromiseLedger(
        promises=[_open_promise("prm_x", setup_chapter=1, status=PromiseStatus.paid)]
    )
    findings = check_promises(ledger, current_chapter=5)
    assert len(_ids(findings, "promises.paid_without_payoff")) == 1


def test_promise_stale_trigger_warning():
    ledger = PromiseLedger(
        promises=[
            _open_promise("prm_x", setup_chapter=1, status=PromiseStatus.triggered)
        ]
    )
    findings = check_promises(
        ledger, current_chapter=6, stale_trigger_after_chapters=2
    )
    assert len(_ids(findings, "promises.stale_trigger")) == 1


# --------------------------------------------------------------------------- #
# threats — dramatically inert chapter
# --------------------------------------------------------------------------- #


def _fixture_threats() -> list[ActiveThreat]:
    return WorldStateLedger.from_json_file(
        FIXTURES / "world_state_ledger.json"
    ).threats


def test_clean_frontier_has_no_inert_chapter():
    frontier = ChapterFrontier.from_json_file(FIXTURES / "chapter_frontier.json")
    findings = check_inert_chapters(frontier, _fixture_threats())
    assert findings == []


def test_inert_chapter_fires_via_keyword_fallback():
    frontier = ChapterFrontier(
        chapters=[
            ChapterPlan(
                chapter_id="ch_quiet",
                index=3,
                objective="A gentle afternoon tending roses and drinking tea.",
                obligations=["Describe the garden"],
                entering_tensions=[],
            )
        ]
    )
    findings = check_inert_chapters(frontier, _fixture_threats())
    inert = _ids(findings, "threats.inert_chapter")
    assert len(inert) == 1
    assert inert[0].severity is Severity.warning
    assert inert[0].subjects == ["ch_quiet"]


def test_inert_chapter_link_mode_ignores_resolved_threats():
    frontier = ChapterFrontier(
        chapters=[ChapterPlan(chapter_id="ch_1", index=1, objective="obj")]
    )
    threats = [
        ActiveThreat(threat_id="thr_done", endangered_goal="g", status="resolved")
    ]
    findings = check_inert_chapters(
        frontier, threats, chapter_threat_links={"ch_1": {"thr_done"}}
    )
    # The only linked threat is resolved -> chapter engages no *active* threat.
    assert len(_ids(findings, "threats.inert_chapter")) == 1


def test_inert_chapter_link_mode_clean_when_active_threat_engaged():
    frontier = ChapterFrontier(
        chapters=[ChapterPlan(chapter_id="ch_1", index=1, objective="obj")]
    )
    threats = [ActiveThreat(threat_id="thr_live", endangered_goal="g", status="open")]
    findings = check_inert_chapters(
        frontier, threats, chapter_threat_links={"ch_1": {"thr_live"}}
    )
    assert findings == []


# --------------------------------------------------------------------------- #
# runner — check_all aggregation + config gating
# --------------------------------------------------------------------------- #


def test_check_all_runs_available_checks():
    ledger = WorldStateLedger.from_json_file(FIXTURES / "world_state_ledger.json")
    graph = _clean_graph()
    promises = PromiseLedger(promises=[_open_promise("prm_x", setup_chapter=1)])
    findings = check_all(
        ledger=ledger,
        graph=graph,
        promises=promises,
        setup_event_id="evt_debt",
        resolution_event_id="evt_payoff",
        at_end=True,
    )
    # The clean graph/ledger fire nothing; the open promise dangles at end of book.
    assert _ids(findings, "promises.dangling_setup")


def test_check_all_respects_disable_flags():
    promises = PromiseLedger(promises=[_open_promise("prm_x", setup_chapter=1)])
    findings = check_all(
        promises=promises,
        at_end=True,
        config=CheckConfig(promises=False),
    )
    assert findings == []


def test_check_all_skips_checks_with_missing_inputs():
    # No inputs at all -> no findings, no errors.
    assert check_all() == []
