"""Unit tests for the drafting stage (no real LLM calls) + one live integration.

FakeAdapters make every LLM boundary deterministic: the drafter/reviser return scripted
prose, the judge returns scripted JSON parsed against the pass's schema exactly as the
real adapter would. That lets us pin the load-bearing behaviors — bundle trimming by
salience, deterministic rerank, accept-best critique selection (with a scripted round
that makes things WORSE), located-defect-only revision prompting, and gate-failure
propagation — without touching a backend. The live test at the bottom is marked
`integration`+`slow` and deselected by `-m "not integration"`.
"""

from __future__ import annotations

import json
import time

import pytest

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.artifacts.common import DiscourseSpan, EntityRef
from metanovel.artifacts.control import (
    ChapterPlan,
    PremiseDossier,
    QualityProfile,
)
from metanovel.artifacts.discourse import DurationMode, PlanForNarrating
from metanovel.artifacts.generation import ScenePacket
from metanovel.artifacts.promises import Promise, PromiseLedger, PromiseStatus
from metanovel.artifacts.state import AtomicFact, PreOrPost, WorldStateLedger
from metanovel.drafting import (
    DraftingConfig,
    build_context_bundle,
    draft_chapter,
    draft_scene,
    find_defects,
    render_revise_prompt,
    rerank,
    run_critique_loop,
    trim_to_budget,
)
from metanovel.drafting.context_bundle import BundleSection
from metanovel.evals.findings import Severity as LayerASeverity

# --------------------------------------------------------------------------- #
# Fakes
# --------------------------------------------------------------------------- #


class ScriptedAdapter(Adapter):
    """Pops scripted replies and parses them like the real adapter (from test_judges)."""

    backend = "scripted"

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)
        self.prompts: list[str] = []

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        text = reply if isinstance(reply, str) else reply.get("text", "")
        forced_error = None if isinstance(reply, str) else reply.get("error")
        parsed = None
        error = forced_error
        if forced_error is None and schema is not None:
            parsed, error = parse_and_validate(text, schema)
        now = time.time()
        return AdapterResult(
            backend=self.backend,
            session_id="scripted",
            text=text,
            parsed=parsed,
            started_at=now,
            finished_at=now,
            duration_s=0.0,
            error=error,
            malformed_retries=0,
        )


def _packet(**kw) -> ScenePacket:
    base = dict(scene_id="scn_1", objective="A tense negotiation over a mislabeled crate.")
    base.update(kw)
    return ScenePacket(**base)


def _plan(**kw) -> PlanForNarrating:
    base = dict(scene_id="scn_1", duration=DurationMode.scene, psychic_distance=3)
    base.update(kw)
    return PlanForNarrating(**base)


# Deliberately clean, in-budget prose (few/no craft findings).
CLEAN = (
    "The crate sat between them. Mara pressed her thumb against the cold seam of the lid "
    "and waited. The officer read the manifest twice, then set it down."
)
# Deliberately worse: LLM-signature diction, cliché, adverb-on-tag (high-severity findings).
WORSE = (
    "Let us delve into the rich tapestry of the crate, a testament to their bond. "
    '"Open it," she said softly. At the end of the day, it was what it was, and the '
    "myriad secrets would resonate through the ages, a symphony of fate."
)


# --------------------------------------------------------------------------- #
# Context bundle assembly + trimming
# --------------------------------------------------------------------------- #


def test_bundle_expands_cited_facts_and_flags_promises():
    ledger = WorldStateLedger(
        facts=[
            AtomicFact(
                fact_id="fact_1",
                statement="The crate holds contraband cortosis, not the ore on the manifest.",
                subject=EntityRef(id="obj_crate"),
                pre_or_post=PreOrPost.post,
            )
        ]
    )
    promises = PromiseLedger(
        promises=[
            Promise(
                promise_id="prm_1",
                setup_span=DiscourseSpan(),
                latent_proposition="Mara is an undercover agent.",
                trigger_condition="When the officer checks her credentials.",
                status=PromiseStatus.open,
            )
        ]
    )
    packet = _packet(state_citations=["fact_1"], active_promise_ids=["prm_1"])
    bundle = build_context_bundle(packet=packet, ledger=ledger, promises=promises)
    rendered = bundle.render()
    assert "contraband cortosis" in rendered
    assert "DO-NOT-PAY-EARLY" in rendered  # open promise must not be paid early


def test_trim_keeps_cited_facts_drops_previous_scene_first():
    # Cited-facts section is non-trimmable; previous-scene section is lowest priority.
    facts = BundleSection("Established facts (do not contradict)", "FACT ONE\nFACT TWO", 90, trimmable=False)
    prev = BundleSection("Previous scene", " ".join(f"w{i}" for i in range(200)), 20)
    trimmed = trim_to_budget([facts, prev], word_budget=10)
    by_name = {s.name: s for s in trimmed}
    # The non-trimmable facts survive intact...
    assert by_name["Established facts (do not contradict)"].body == "FACT ONE\nFACT TWO"
    # ...and the previous scene was truncated with a visible marker.
    assert "trimmed for budget" in by_name["Previous scene"].body
    assert by_name["Previous scene"].word_count() < 200


def test_trim_noop_when_under_budget():
    facts = BundleSection("f", "a b c", 90)
    assert trim_to_budget([facts], word_budget=100) == [facts]


# --------------------------------------------------------------------------- #
# Rerank determinism
# --------------------------------------------------------------------------- #


def test_rerank_is_deterministic_and_prefers_cleaner_candidate():
    packet = _packet(constraints=[])
    candidates = [("cand_1", WORSE), ("cand_2", CLEAN)]
    first = rerank(candidates, packet=packet, word_budget=60, duration=DurationMode.scene)
    second = rerank(candidates, packet=packet, word_budget=60, duration=DurationMode.scene)
    # Identical scores and order across runs (fully deterministic).
    assert [(c.candidate_id, c.score) for c in first] == [(c.candidate_id, c.score) for c in second]
    # The clean candidate (fewer, lighter craft findings) ranks first.
    assert first[0].candidate_id == "cand_2"
    assert first[0].score > first[1].score


def test_rerank_tie_breaks_by_candidate_id():
    packet = _packet(constraints=[])
    # Same text -> same score -> tie resolved by id ascending.
    ranked = rerank([("cand_2", CLEAN), ("cand_1", CLEAN)], packet=packet, word_budget=60, duration=DurationMode.scene)
    assert [c.candidate_id for c in ranked] == ["cand_1", "cand_2"]


def test_draft_scene_generates_reranks_and_records_candidate_set():
    adapter = ScriptedAdapter([WORSE, CLEAN])  # two candidates
    bundle = build_context_bundle(packet=_packet(constraints=[]))
    result = draft_scene(
        adapter, packet=_packet(constraints=[]), plan=_plan(), bundle=bundle,
        word_budget=60, n_candidates=2,
    )
    assert result.chosen_text == CLEAN
    assert result.candidate_set.chosen_id == result.chosen_id
    assert len(result.candidate_set.candidates) == 2
    assert all(c.rerank_score is not None for c in result.candidate_set.candidates)


# --------------------------------------------------------------------------- #
# Critique loop: accept-best (a WORSE round must not win)
# --------------------------------------------------------------------------- #


def test_critique_loop_accepts_best_round_not_last():
    # Round 0 is CLEAN-with-one-defect (triggers a revision); the reviser returns WORSE.
    initial = "The officer said the crate was fine. She utilized the crowbar."  # "utilized" = T1.3 low
    reviser = ScriptedAdapter([WORSE])  # the single revision makes things worse
    result = run_critique_loop(
        reviser,
        initial_text=initial,
        packet=_packet(constraints=[]),
        plan=_plan(),
        word_budget=60,
        judge_adapter=None,  # composite-only scoring, fully deterministic
        max_rounds=1,
        register_floor=LayerASeverity.low,  # let the mild "utilized" defect trigger round 1
    )
    assert len(result.rounds) == 2, "a revision round should have run"
    assert result.rounds[1].text == WORSE
    assert result.best_round_index == 0, "the worse revision must not be selected"
    assert result.best_text == initial
    assert result.revision_pairs and result.revision_pairs[0].critique_ids


def test_critique_loop_no_defects_no_revision():
    reviser = ScriptedAdapter([])  # must never be called
    result = run_critique_loop(
        reviser,
        initial_text=CLEAN,
        packet=_packet(constraints=[]),
        plan=_plan(),
        word_budget=60,
        judge_adapter=None,
        max_rounds=2,
        register_floor=LayerASeverity.high,  # nothing in CLEAN reaches the high floor
    )
    assert len(result.rounds) == 1
    assert result.best_round_index == 0
    assert reviser.replies == []  # untouched


# --------------------------------------------------------------------------- #
# Located-defect-only prompting
# --------------------------------------------------------------------------- #


def test_revision_prompt_is_located_defect_only():
    text = "She began to delve into the crate's rich tapestry of secrets."
    critiques = find_defects(
        text, scene_id="scn_1", round_index=0, packet=_packet(constraints=[]),
        register_floor=LayerASeverity.low, judge_adapter=None,
    )
    assert critiques, "the LLM-signature diction should be detected"
    prompt = render_revise_prompt(
        current_draft=text, critiques=critiques, packet=_packet(constraints=[]),
        plan=_plan(), word_budget=60,
    )
    # The prompt names each defect's location (span/detector) and evidence...
    assert "delve" in prompt  # the located excerpt/evidence
    assert "DEFECT:" in prompt and "EVIDENCE:" in prompt
    assert "chars " in prompt  # the char-offset location note
    # ...and NEVER issues a vague "improve it" instruction (A3).
    low = prompt.lower()
    assert "make it better" not in low
    assert "improve the prose" not in low
    assert "fixing a specific" in low  # the located-defect-only guardrail phrasing


# --------------------------------------------------------------------------- #
# Chapter gate failure propagation
# --------------------------------------------------------------------------- #


def _booook_reply(error_indices):
    ann = [{"index": i, "errors": [{"error_type": "inconsistency", "explanation": "x"}]} for i in error_indices]
    return json.dumps({"annotations": ann})


def test_chapter_gate_failure_propagates():
    scene_text = "He ran. She fell. They wept."  # 3 sentences
    draft_adapter = ScriptedAdapter([scene_text])  # n_candidates=1 -> one draft call
    # Judge call order in a max_rounds=0 loop then gate:
    #   1) booookscore for the round-0 scene score, 2) tigerscore for round-0 defects,
    #   3) booookscore for the chapter gate (all sentences flagged -> efp=0 < threshold).
    judge = ScriptedAdapter([
        _booook_reply([]),                     # scene score: clean
        json.dumps({"errors": []}),            # tigerscore: no located defects
        _booook_reply(list(range(10))),        # gate: every sentence flagged -> efp = 0
    ])
    dossier = PremiseDossier(
        premise="p", quality_profile=QualityProfile(quality_target="competent")
    )
    result = draft_chapter(
        draft_adapter,
        chapter_plan=ChapterPlan(chapter_id="ch_1", index=1, objective="o", word_budget=60),
        packets=[_packet(constraints=[])],
        narrating=[_plan()],
        judge_adapter=judge,
        dossier=dossier,
        config=DraftingConfig(n_candidates=1, max_critique_rounds=0, gate_error_free_threshold=0.8),
    )
    assert result.accepted is False
    assert result.error_free_proportion == 0.0
    assert any("BooookScore" in e for e in result.gate_evidence)
    assert result.text == scene_text  # single scene assembled verbatim


def test_chapter_gate_passes_without_judge_notes_unevaluated():
    scene_text = "The crate sat between them. She waited."
    draft_adapter = ScriptedAdapter([scene_text])
    result = draft_chapter(
        draft_adapter,
        chapter_plan=ChapterPlan(chapter_id="ch_1", index=1, objective="o", word_budget=60),
        packets=[_packet(constraints=[])],
        narrating=[_plan()],
        judge_adapter=None,
        config=DraftingConfig(n_candidates=1, max_critique_rounds=0),
    )
    # No judge and no story_time: nothing blocks, but both are recorded as not evaluated.
    assert result.accepted is True
    assert any("not evaluated" in e for e in result.gate_evidence)


# --------------------------------------------------------------------------- #
# Persistence: the full artifact trail lands on disk
# --------------------------------------------------------------------------- #


def test_persistence_writes_full_trail(tmp_path):
    from metanovel.drafting import DraftingPersistence
    from metanovel.logger import RunLogger

    scene_text = "The crate sat between them. She waited."
    draft_adapter = ScriptedAdapter([scene_text])
    result = draft_chapter(
        draft_adapter,
        chapter_plan=ChapterPlan(chapter_id="ch_1", index=1, objective="o", word_budget=60),
        packets=[_packet(constraints=[])],
        narrating=[_plan()],
        judge_adapter=None,
        config=DraftingConfig(n_candidates=1, max_critique_rounds=0),
    )
    logger = RunLogger(runs_dir=tmp_path, benchmark_id="B", condition_id="C", backend_label="scripted")
    persistence = DraftingPersistence(logger)
    paths = persistence.persist_chapter(result)

    # Chapter text, verdict, checks, and every scene's candidate set are on disk.
    assert (logger.run_dir / paths["text"]).read_text(encoding="utf-8") == scene_text
    verdict = json.loads((logger.run_dir / paths["verdict"]).read_text(encoding="utf-8"))
    assert verdict["accepted"] is True
    assert (logger.run_dir / "artifacts" / "scn_1.candidates.json").exists()
    assert (logger.run_dir / "raw" / "scn_1" / "cand_1.txt").read_text(encoding="utf-8") == scene_text
    # The persisted CandidateSet's ref was rewritten from the logical id to the saved path.
    from metanovel.artifacts.generation import CandidateSet

    cs = CandidateSet.from_json_file(logger.run_dir / "artifacts" / "scn_1.candidates.json")
    assert cs.candidates[0].ref == "raw/scn_1/cand_1.txt"


# --------------------------------------------------------------------------- #
# Live integration (deselected by -m "not integration")
# --------------------------------------------------------------------------- #


@pytest.mark.integration
@pytest.mark.slow
def test_draft_one_scene_live_claude():
    from metanovel.adapters import ClaudeAdapter

    packet = _packet(
        scene_id="scn_live",
        objective="A smuggler and a customs officer face off over a crate whose manifest lies.",
        constraints=["The officer must not open the crate in this scene."],
    )
    plan = PlanForNarrating(scene_id="scn_live", duration=DurationMode.scene, psychic_distance=4,
                            focalizer=EntityRef(id="chr_mara", name="Mara"))
    bundle = build_context_bundle(
        packet=packet,
        prior_chapter_summaries=["The port has been under quiet surveillance for a week."],
    )
    drafter = ClaudeAdapter(working_dir=r"C:\Users\Q\code\metanovel", allowed_tools=[])
    judge = ClaudeAdapter(working_dir=r"C:\Users\Q\code\metanovel", allowed_tools=[])
    try:
        draft = draft_scene(drafter, packet=packet, plan=plan, bundle=bundle,
                            word_budget=500, n_candidates=2, timeout_s=300)
        loop = run_critique_loop(
            drafter, initial_text=draft.chosen_text, packet=packet, plan=plan,
            word_budget=500, judge_adapter=judge, max_rounds=1, timeout_s=300,
        )
    finally:
        drafter.close()
        judge.close()

    chosen = loop.best_text
    print("\n=== LIVE SCENE (first 200 words) ===")
    print(" ".join(chosen.split()[:200]))
    print("\n=== CANDIDATE SCORES ===")
    for c in draft.scored:
        print(f"  {c.candidate_id}: score={c.score:.3f} words={c.word_count} "
              f"findings={c.findings_count} coverage={c.obligation_coverage:.2f} "
              f"length_penalty={c.length_penalty:.2f}")
    print("\n=== CRITIQUE ROUNDS ===")
    for rnd in loop.rounds:
        print(f"  round {rnd.round_index}: score={rnd.score:.3f} composite={rnd.composite:.3f} "
              f"efp={rnd.error_free_proportion} defects={len(rnd.critiques)}")
    print(f"  best round: {loop.best_round_index}")

    assert chosen.strip()
    assert len(draft.scored) == 2
