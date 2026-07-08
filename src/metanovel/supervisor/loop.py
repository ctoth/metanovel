"""The top-level novel supervisor loop (build-plan §3 full loop; §8 Phase 3).

``run_novel`` drives the whole ablation ladder off one :class:`~metanovel.supervisor.config.RunConfig`:

    C0    one-shot writer -> manuscript (no planning, no state, no gates)
    C1    interpret + landmarks, then a chapter-from-outline writer per act
    C2+   the structured DOME loop:
          interpret -> landmarks -> (graph) -> seeds -> per chapter until the stop
          condition: frontier replan -> scene packets -> chapter draft/critique/gate
          -> on accept: advance the world-state ledger -> persist -> replan the frontier

Failure handling is fail-loud and bounded (build-plan A7/A9): when a chapter fails its gate
the loop runs **exactly one** frontier replan with the gate evidence attached, then keeps the
better of the two attempts (accept-best) and logs the failure — never an unbounded retry.

Every artifact is persisted into ``run_dir`` as it is produced (the March lesson), and the
run directory doubles as the resume checkpoint (build-plan R6): re-invoking against a
directory with completed chapters continues after the last accepted one (see
:mod:`metanovel.supervisor.resume`). Import direction is one-way — this package depends on
pipeline/drafting/extraction/checks/evals/adapters; nothing there imports the supervisor.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.control import (
    ActLandmark,
    CausalEventGraph,
    ChapterPlan,
    PremiseDossier,
    QualityProfile,
)
from metanovel.artifacts.promises import PromiseLedger
from metanovel.artifacts.state import WorldStateLedger
from metanovel.drafting import DraftingConfig, DraftingPersistence, draft_chapter
from metanovel.drafting.chapter_loop import ChapterResult
from metanovel.evals.echo import EchoIndex, domain_terms_from_run
from metanovel.evals.findings import Severity as LayerASeverity
from metanovel.extraction import apply, endgame_release, extract_chapter, triage_promises
from metanovel.pipeline import (
    interpret_brief,
    plan_frontier,
    plan_graph,
    plan_landmarks,
    plan_scene_packets,
    seed_state,
)

from .config import ROLE_DRAFTER, ROLE_EXTRACTOR, ROLE_JUDGE, ROLE_PLANNER, Condition, RunConfig
from .resume import (
    DOSSIER_PATH,
    ECHO_INDEX_PATH,
    GRAPH_PATH,
    LANDMARKS_PATH,
    MANUSCRIPT_PATH,
    PROGRESS_PATH,
    TENSION_PATH,
    AcceptedChapter,
    LandmarkList,
    ProgressRecord,
    chapter_text_path,
    ledger_path,
    load_resume_state,
    promises_path,
)
from .roles import AdapterFactory, RoleAdapters
from .run_store import RunStore

# --------------------------------------------------------------------------- #
# Supervisor prompt loading ({{token}} substitution; self-contained templates)
# --------------------------------------------------------------------------- #

_REPO_ROOT = Path(__file__).resolve().parents[3]
_PROMPTS_DIR = _REPO_ROOT / "prompts" / "supervisor"


def render_supervisor_prompt(name: str, /, **variables: str) -> str:
    """Load ``prompts/supervisor/<name>.md`` and substitute ``{{token}}`` variables."""
    filename = name if name.endswith(".md") else f"{name}.md"
    template = (_PROMPTS_DIR / filename).read_text(encoding="utf-8")
    for key, value in variables.items():
        template = template.replace("{{" + key + "}}", value)
    return template


# --------------------------------------------------------------------------- #
# Result
# --------------------------------------------------------------------------- #


@dataclass
class RunResult:
    """The outcome of one supervisor run."""

    run_dir: Path
    condition: Condition
    chapters: list[AcceptedChapter]
    manuscript_path: Path
    total_words: int
    resumed: bool = False
    gate_failures: int = 0

    @property
    def accepted_count(self) -> int:
        return sum(1 for c in self.chapters if c.accepted)


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #


def _severity(name: str) -> LayerASeverity:
    try:
        return LayerASeverity(name)
    except ValueError:
        return LayerASeverity.medium


def _summarize(text: str, max_words: int = 50) -> str:
    words = text.split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]) + " ..."


def _forbidden_text(dossier: PremiseDossier | None, config: RunConfig) -> str:
    modes = list(config.forbidden_failure_modes)
    if dossier and dossier.quality_profile:
        for m in dossier.quality_profile.forbidden_failure_modes:
            if m not in modes:
                modes.append(m)
    return "\n".join(f"- {m}" for m in modes) or "(none stated)"


def _outline_text(landmarks: list[ActLandmark]) -> str:
    lines: list[str] = []
    for act in landmarks:
        budget = f" (~{act.word_budget}w)" if act.word_budget else ""
        lines.append(f"Act {act.index}{budget}: {act.dramatic_function or 'act'}")
        for tp in act.turning_point_obligations:
            lines.append(f"  - turning point: {tp}")
    return "\n".join(lines) or "(no outline)"


def _landmark_for(
    landmarks: list[ActLandmark], chapter_index: int, chapter_budget: int
) -> ActLandmark | None:
    """Map a 1-based chapter index to the act it belongs to (by even distribution)."""
    if not landmarks:
        return None
    per_act = max(1, -(-max(1, chapter_budget) // len(landmarks)))  # ceil div
    act_i = min(len(landmarks) - 1, (chapter_index - 1) // per_act)
    return landmarks[act_i]


def _accept_best(first: ChapterResult, second: ChapterResult) -> tuple[ChapterResult, bool]:
    """Pick the better of an original and its one-replan retry (accept-best; A7).

    Returns (chosen, gate_failed). A passing retry wins; otherwise the higher error-free
    proportion wins, then fewer error-severity check findings, ties keeping the retry
    (it was replanned against the gate evidence). ``gate_failed`` is True when neither
    attempt passed — surfaced loudly, never silently swallowed (A9).
    """
    if second.accepted:
        return second, False
    if first.accepted:  # pragma: no cover - we only replan when first failed
        return first, False

    def efp(r: ChapterResult) -> float:
        return r.error_free_proportion if r.error_free_proportion is not None else -1.0

    def errs(r: ChapterResult) -> int:
        from metanovel.checks.findings import Severity as CS

        return sum(1 for f in r.check_findings if f.severity is CS.error)

    if efp(second) != efp(first):
        return (second, True) if efp(second) > efp(first) else (first, True)
    if errs(second) != errs(first):
        return (second, True) if errs(second) < errs(first) else (first, True)
    return second, True


# Alert thresholds for the incremental quality tripwire. Sources: Layer A human
# band p90s (reports/calibration/), the echo gate default, and the novella
# distinct-2 collapse (0.622 vs human floor 0.786 — reports/novella-stress-run.md).
_QUALITY_THRESHOLDS = {
    "findings_per_kw": 6.0,  # combined tier-1/2 human corpus p90 neighborhood
    "stock_vehicles_per_kw": 1.0,  # figurative decoration (Q, 2026-07-08)
    "echo_score": 0.12,  # just above the clean novella's ch5 trajectory (0.102)
    "distinct_2_floor": 0.75,  # below = repetition collapse en route
}


def _emit_quality_line(store: RunStore, result: ChapterResult, index: int, echo_index) -> None:
    """Per-chapter quality stats: metrics/quality.jsonl + stdout, [ALERT] on breach."""
    from metanovel.evals.judges.figurative_pass import prefilter_stock_vehicles
    from metanovel.evals.runner import analyze

    report = analyze(result.text)
    md = report.metrics.model_dump()
    words = max(md.get("word_count", 1), 1)
    per_kw = 1000.0 / words
    from metanovel.evals.echo import echo_score as _echo_score

    line = {
        "chapter": index,
        "words": words,
        "findings_per_kw": round(len(report.findings) * per_kw, 2),
        "stock_vehicles_per_kw": round(len(prefilter_stock_vehicles(result.text)) * per_kw, 2),
        "echo_score": round(_echo_score(result.text, echo_index), 4),
        "distinct_2": round(md.get("distinct_2", 1.0), 3),
        "dialogue_ratio": round(md.get("dialogue_ratio", 0.0), 2),
    }
    store.append_jsonl("metrics/quality.jsonl", line)
    print(
        f"[quality] ch={index} findings/kw={line['findings_per_kw']} "
        f"stock/kw={line['stock_vehicles_per_kw']} echo={line['echo_score']} "
        f"distinct2={line['distinct_2']} dialogue={line['dialogue_ratio']}",
        flush=True,
    )
    t = _QUALITY_THRESHOLDS
    alerts = []
    if line["findings_per_kw"] > t["findings_per_kw"]:
        alerts.append(f"craft findings {line['findings_per_kw']}/kw > {t['findings_per_kw']}")
    if line["stock_vehicles_per_kw"] > t["stock_vehicles_per_kw"]:
        alerts.append(f"stock figures {line['stock_vehicles_per_kw']}/kw > {t['stock_vehicles_per_kw']}")
    if line["echo_score"] > t["echo_score"]:
        alerts.append(f"echo {line['echo_score']} > {t['echo_score']}")
    if line["distinct_2"] < t["distinct_2_floor"]:
        alerts.append(f"distinct-2 {line['distinct_2']} < floor {t['distinct_2_floor']}")
    for a in alerts:
        print(f"[ALERT] ch={index} {a}", flush=True)


# --------------------------------------------------------------------------- #
# Planning phase (persisted once; reused on resume)
# --------------------------------------------------------------------------- #


def _plan_once(
    config: RunConfig,
    brief: str,
    roles: RoleAdapters,
    store: RunStore,
    resume,
):
    """Produce (or reload) the once-only planning artifacts for a structured/outline run.

    Returns (dossier, landmarks, graph). Reuses whatever the resume state already holds and
    persists anything freshly planned so a later resume can skip it.
    """
    features = config.features()
    planner = roles.get(ROLE_PLANNER)

    dossier = resume.dossier
    if dossier is None:
        hint = QualityProfile(
            quality_target=config.quality_target,
            forbidden_failure_modes=config.forbidden_failure_modes,
        )
        dossier = interpret_brief(planner, brief, hint, timeout_s=config.timeout_s)
        if dossier.target_length_words is None:
            dossier = dossier.model_copy(update={"target_length_words": config.target_words})
        store.write_json(DOSSIER_PATH, dossier)
        store.log_event("dossier_planned", genre=dossier.genre, premise=dossier.premise[:120])

    landmarks = resume.landmarks
    if not landmarks and features.use_outline:
        landmarks = plan_landmarks(
            planner, dossier, act_count=config.act_count, timeout_s=config.timeout_s
        )
        store.write_json(LANDMARKS_PATH, LandmarkList(acts=landmarks))
        store.log_event("landmarks_planned", n_acts=len(landmarks))

    graph = resume.graph
    if graph is None and features.use_graph:
        graph = plan_graph(planner, dossier, landmarks, timeout_s=config.timeout_s)
        store.write_json(GRAPH_PATH, graph)
        store.log_event("graph_planned", n_events=len(graph.events))
    if graph is None:
        graph = CausalEventGraph()  # empty scaffold; frontier tolerates it

    return dossier, landmarks, graph


# --------------------------------------------------------------------------- #
# C0 — one-shot baseline
# --------------------------------------------------------------------------- #


def _run_oneshot(config: RunConfig, brief: str, roles: RoleAdapters, store: RunStore) -> RunResult:
    writer = roles.get(ROLE_DRAFTER)
    prompt = render_supervisor_prompt(
        "oneshot",
        brief=brief,
        genre="(infer from the brief)",
        target_length=str(config.target_words),
        quality_profile=config.quality_target,
        forbidden_failure_modes="\n".join(f"- {m}" for m in config.forbidden_failure_modes)
        or "(none stated)",
    )
    outcome = writer.run(prompt, timeout_s=config.timeout_s)
    if outcome.error is not None or not outcome.text.strip():
        store.log_event("oneshot_failed", error=outcome.error)
        raise RuntimeError(f"C0 one-shot writer failed: {outcome.error or 'empty output'}")
    text = outcome.text.strip()

    chapter = AcceptedChapter(
        chapter_id="ch_1", index=1, summary=_summarize(text), words=len(text.split())
    )
    store.write_text("final/ch_1.txt", text)
    manuscript = store.write_text(MANUSCRIPT_PATH, text + "\n")
    progress = ProgressRecord(
        chapters=[chapter], total_words=chapter.words, accepted_summary=chapter.summary
    )
    store.write_json(PROGRESS_PATH, progress)
    store.log_event("chapter_accepted", chapter_id="ch_1", words=chapter.words, condition="C0")
    store.update_manifest(completed=True, chapters=1)
    return RunResult(
        run_dir=store.run_dir,
        condition=config.condition,
        chapters=[chapter],
        manuscript_path=manuscript,
        total_words=chapter.words,
    )


# --------------------------------------------------------------------------- #
# C1 — simple outline baseline
# --------------------------------------------------------------------------- #


def _run_outline_baseline(
    config: RunConfig, brief: str, roles: RoleAdapters, store: RunStore, resume
) -> RunResult:
    dossier, landmarks, _ = _plan_once(config, brief, roles, store, resume)
    writer = roles.get(ROLE_DRAFTER)

    chapters = list(resume.progress.chapters)
    total_words = resume.progress.total_words
    prior_texts = [
        (store.run_dir / f"final/{c.chapter_id}.txt").read_text(encoding="utf-8")
        for c in chapters
    ]
    outline = _outline_text(landmarks)
    forbidden = _forbidden_text(dossier, config)

    # One chapter per act, capped by the chapter budget and the word target.
    n_chapters = min(len(landmarks) or 1, config.chapter_budget)
    for index in range(resume.next_index, n_chapters + 1):
        if total_words >= config.target_words:
            break
        act = _landmark_for(landmarks, index, config.chapter_budget)
        objective = "; ".join(
            [act.dramatic_function or f"act {index}", *(act.turning_point_obligations if act else [])]
        )
        prompt = render_supervisor_prompt(
            "chapter_from_outline",
            brief=brief,
            genre=dossier.genre or "(infer)",
            outline=outline,
            chapter_objective=objective,
            word_budget=str((act.word_budget if act else None) or config.target_words),
            story_so_far="\n\n".join(_summarize(t, 80) for t in prior_texts) or "(nothing yet)",
            forbidden_failure_modes=forbidden,
        )
        outcome = writer.run(prompt, timeout_s=config.timeout_s)
        if outcome.error is not None or not outcome.text.strip():
            store.log_event("chapter_failed", index=index, error=outcome.error)
            raise RuntimeError(f"C1 chapter {index} failed: {outcome.error or 'empty output'}")
        text = outcome.text.strip()
        chapter_id = f"ch_{index}"
        store.write_text(f"final/{chapter_id}.txt", text)
        chapter = AcceptedChapter(
            chapter_id=chapter_id, index=index, summary=_summarize(text), words=len(text.split())
        )
        chapters.append(chapter)
        prior_texts.append(text)
        total_words += chapter.words
        _persist_progress(store, chapters, total_words)
        store.log_event("chapter_accepted", chapter_id=chapter_id, words=chapter.words, condition="C1")

    manuscript = _write_manuscript(store, chapters)
    store.update_manifest(completed=True, chapters=len(chapters))
    return RunResult(
        run_dir=store.run_dir,
        condition=config.condition,
        chapters=chapters,
        manuscript_path=manuscript,
        total_words=total_words,
        resumed=resume.resumed,
    )


# --------------------------------------------------------------------------- #
# C2 / C3 / C4 / FULL — the structured DOME loop
# --------------------------------------------------------------------------- #


def _draft_one_chapter(
    config: RunConfig,
    chapter: ChapterPlan,
    *,
    roles: RoleAdapters,
    dossier: PremiseDossier,
    landmark: ActLandmark | None,
    ledger: WorldStateLedger | None,
    promises: PromiseLedger | None,
    prior_summaries: list[str],
    echo_index: EchoIndex | None = None,
) -> tuple[ChapterResult, list]:
    """Draft a single chapter with the feature-appropriate adapters/state; return
    (result, scene_packets)."""
    features = config.features()
    drafter = roles.get(ROLE_DRAFTER)
    judge = roles.get(ROLE_JUDGE) if features.use_craft_gate else None
    extractor = roles.get(ROLE_EXTRACTOR) if features.use_state else None

    packet_plan = plan_scene_packets(
        roles.get(ROLE_PLANNER),
        chapter=chapter,
        ledger=ledger if features.use_state else None,
        promises=promises if features.use_promises else None,
        timeout_s=config.timeout_s,
    )
    story_time = StoryTime(chapter_index=chapter.index) if features.use_state else None
    draft_cfg = DraftingConfig(
        n_candidates=config.n_candidates,
        max_critique_rounds=config.critique_rounds if features.use_critique else 0,
        cheap_mode=True,
        register_floor=_severity(config.register_floor),
        gate_error_free_threshold=config.gate_error_free_threshold,
        context_word_budget=config.context_word_budget,
    )
    result = draft_chapter(
        drafter,
        chapter_plan=chapter,
        packets=packet_plan.packets,
        narrating=packet_plan.narrating,
        judge_adapter=judge,
        dossier=dossier,
        landmark=landmark,
        ledger=ledger if features.use_state else None,
        promises=promises if features.use_promises else None,
        prior_chapter_summaries=prior_summaries,
        extract_adapter=extractor,
        story_time=story_time,
        config=draft_cfg,
        echo_index=echo_index,
        timeout_s=config.timeout_s,
    )
    return result, packet_plan.packets


def _build_echo_index(
    store: RunStore,
    chapters: list[AcceptedChapter],
    dossier: PremiseDossier | None,
    ledger: WorldStateLedger | None,
) -> EchoIndex:
    """Build the cross-chapter EchoIndex from the accepted chapters' final prose (A5).

    Rebuilt from ``final/<id>.txt`` rather than reloaded from the persisted artifact so it
    is always authoritative (and correct on resume); the domain-term allowlist is refreshed
    from the current dossier + ledger so terminology is exempted. A missing chapter file is
    skipped (the index stays a best-effort accumulation, never a hard failure).
    """
    index = EchoIndex(domain_terms=domain_terms_from_run(dossier=dossier, ledger=ledger))
    for c in chapters:
        path = store.run_dir / chapter_text_path(c.chapter_id)
        if path.exists():
            index.add_text(path.read_text(encoding="utf-8"))
    return index


def _run_structured(
    config: RunConfig, brief: str, roles: RoleAdapters, store: RunStore, resume
) -> RunResult:
    features = config.features()
    dossier, landmarks, graph = _plan_once(config, brief, roles, store, resume)

    ledger = resume.ledger
    promises = resume.promises
    if features.use_state and ledger is None:
        seed = seed_state(dossier, landmarks)
        ledger = seed.ledger
        promises = seed.promises
        store.write_json(TENSION_PATH, seed.tension)
    if features.use_promises and promises is None:
        promises = PromiseLedger()

    persistence = DraftingPersistence(store)  # RunStore duck-types RunLogger
    chapters = list(resume.progress.chapters)
    total_words = resume.progress.total_words
    accepted_summary = resume.progress.accepted_summary
    prior_summaries = resume.prior_summaries
    gate_failures = 0
    gates_active = features.use_craft_gate or features.use_state

    # H1 fixed-outline arm: plan the whole chapter sequence ONCE up front (DOC-style)
    # and consume it without replanning. Default (dynamic_frontier=True) is the DOME
    # per-chapter replan below. Gate-failure single-chapter replans are retained in
    # both modes (DOC/Re3 also reranked/retried locally).
    fixed_frontier = None
    if not config.dynamic_frontier:
        fixed_frontier = plan_frontier(
            roles.get(ROLE_PLANNER),
            graph=graph,
            landmarks=landmarks,
            prior_ledger=ledger if features.use_state else None,
            accepted_summary=accepted_summary,
            start_index=(max((c.index for c in chapters), default=0)) + 1,
            max_chapters=config.chapter_budget,
            timeout_s=config.timeout_s,
        )
        store.write_json("artifacts/fixed-frontier.json", fixed_frontier)

    while len(chapters) < config.chapter_budget and total_words < config.target_words:
        start_index = (max((c.index for c in chapters), default=0)) + 1
        # Accumulate cross-chapter n-grams from every accepted chapter so far (A5). Built
        # fresh each iteration so it is correct on resume and its domain allowlist tracks
        # the growing ledger; empty on chapter 1, so single-chapter runs are unaffected.
        echo_index = _build_echo_index(store, chapters, dossier, ledger)
        if fixed_frontier is not None:
            remaining = [c for c in fixed_frontier.chapters if c.index >= start_index]
            if not remaining:
                break  # fixed plan exhausted before the word target — fail loud in result
            frontier = fixed_frontier.model_copy(update={"chapters": remaining})
        else:
            frontier = plan_frontier(
                roles.get(ROLE_PLANNER),
                graph=graph,
                landmarks=landmarks,
                prior_ledger=ledger if features.use_state else None,
                accepted_summary=accepted_summary,
                start_index=start_index,
                max_chapters=config.max_chapters_per_frontier,
                timeout_s=config.timeout_s,
            )
        chapter = frontier.chapters[0]
        landmark = _landmark_for(landmarks, chapter.index, config.chapter_budget)

        result, _ = _draft_one_chapter(
            config, chapter, roles=roles, dossier=dossier, landmark=landmark,
            ledger=ledger, promises=promises, prior_summaries=prior_summaries,
            echo_index=echo_index,
        )
        gate_failed = False

        if not result.accepted and gates_active:
            # Exactly one replan against the gate evidence (A7); then accept-best.
            store.log_event(
                "gate_failed_replanning",
                chapter_id=chapter.chapter_id,
                evidence=result.gate_evidence,
            )
            evidence = "; ".join(result.gate_evidence)
            replan_summary = (
                f"{accepted_summary}\n\nPREVIOUS ATTEMPT AT CHAPTER {chapter.index} FAILED "
                f"ITS GATE: {evidence}. Replan this chapter to avoid those defects."
            )
            frontier2 = plan_frontier(
                roles.get(ROLE_PLANNER),
                graph=graph,
                landmarks=landmarks,
                prior_ledger=ledger if features.use_state else None,
                accepted_summary=replan_summary,
                start_index=start_index,
                max_chapters=config.max_chapters_per_frontier,
                timeout_s=config.timeout_s,
            )
            chapter2 = frontier2.chapters[0]
            result2, _ = _draft_one_chapter(
                config, chapter2, roles=roles, dossier=dossier, landmark=landmark,
                ledger=ledger, promises=promises, prior_summaries=prior_summaries,
                echo_index=echo_index,
            )
            result, gate_failed = _accept_best(result, result2)
            if gate_failed:
                gate_failures += 1
                store.log_event(
                    "chapter_gate_unresolved",
                    chapter_id=result.chapter_id,
                    error_free_proportion=result.error_free_proportion,
                    evidence=result.gate_evidence,
                )

        # Advance the running world-state ledger from the accepted text (build-plan §3).
        chapter_summary = _summarize(result.text)
        if features.use_state and ledger is not None:
            extraction = extract_chapter(
                roles.get(ROLE_EXTRACTOR),
                result.text,
                StoryTime(chapter_index=chapter.index),
                prior_state=ledger,
                timeout_s=config.timeout_s,
            )
            ledger = apply(ledger, extraction)
            if extraction.chapter_summary.strip():
                chapter_summary = extraction.chapter_summary.strip()
            if features.use_promises and promises is not None:
                # Merge extracted promise candidates into the pool. Found by the
                # Phase 4 novella stress run: the ledger stayed seeded-empty for
                # five chapters because candidates were dropped here — the
                # "state is decorative" failure (N0 spec) on the promise channel.
                # Ids are reassigned to continue the pool's own sequence
                # (extraction numbers candidates against the world ledger, not
                # the promise pool, so raw ids can collide across chapters).
                existing = {
                    p.latent_proposition.strip().casefold()
                    for p in promises.promises
                }
                fresh = [
                    c
                    for c in extraction.promise_candidates
                    if c.latent_proposition.strip().casefold() not in existing
                ]
                if fresh:
                    next_n = len(promises.promises) + 1
                    renumbered = [
                        c.model_copy(update={"promise_id": f"prm_{next_n + i:04d}"})
                        for i, c in enumerate(fresh)
                    ]
                    promises = promises.model_copy(
                        update={"promises": [*promises.promises, *renumbered]}
                    )

        # Triage the promise pool now the chapter is on the page: the codify gate promotes
        # triggered / retires paid, then the deterministic endgame backstop force-triggers
        # any still-open promise once the run enters its final quarter (Yun 2026 CFPG — 05
        # §5). Without this pass every promise stays 'open' forever and none can ever pay off.
        if features.use_promises and promises is not None:
            remaining = config.chapter_budget - (len(chapters) + 1)
            promises = triage_promises(
                roles.get(ROLE_EXTRACTOR),
                promises,
                chapter_summary=chapter_summary,
                chapter_text_tail=" ".join(result.text.split()[-500:]),
                story_time=StoryTime(chapter_index=chapter.index),
                remaining_chapters=remaining,
                timeout_s=config.timeout_s,
            )
            promises = endgame_release(
                promises, remaining_chapters=remaining, total_chapters=config.chapter_budget
            )

        # Persist the full trail for this chapter.
        persistence.persist_chapter(result, ledger=ledger if features.use_state else None)
        if features.use_promises and promises is not None:
            store.write_json(promises_path(result.chapter_id), promises)
        # Incremental quality tripwire (Q, 2026-07-08: bad generation must never
        # ship silently for hours). MUST run BEFORE the chapter is folded into the
        # echo index — scoring a chapter against an index containing itself reads
        # echo=1.0 (the tripwire's own first alert, 2026-07-08, was this bug).
        # Detection only — the gates decide acceptance; this makes drift VISIBLE
        # at chapter 1, not 30.
        _emit_quality_line(store, result, chapter.index, echo_index)

        # Fold the accepted chapter into the echo index and persist the diffable snapshot
        # (A5). Rebuilt from text next iteration, so this artifact is for inspection.
        echo_index.add_text(result.text)
        store.write_json(ECHO_INDEX_PATH, echo_index.to_json_dict())

        words = len(result.text.split())
        total_words += words
        accepted_summary = f"{accepted_summary}\nCh {chapter.index}: {chapter_summary}".strip()
        prior_summaries = [*prior_summaries, chapter_summary]
        chapters.append(
            AcceptedChapter(
                chapter_id=result.chapter_id,
                index=chapter.index,
                summary=chapter_summary,
                words=words,
                accepted=result.accepted,
                gate_failed=gate_failed,
            )
        )
        _persist_progress(store, chapters, total_words, accepted_summary)
        _write_manuscript(store, chapters)
        store.log_event(
            "chapter_accepted",
            chapter_id=result.chapter_id,
            words=words,
            accepted=result.accepted,
            gate_failed=gate_failed,
        )

    manuscript = _write_manuscript(store, chapters)
    store.update_manifest(completed=True, chapters=len(chapters), gate_failures=gate_failures)
    return RunResult(
        run_dir=store.run_dir,
        condition=config.condition,
        chapters=chapters,
        manuscript_path=manuscript,
        total_words=total_words,
        resumed=resume.resumed,
        gate_failures=gate_failures,
    )


# --------------------------------------------------------------------------- #
# Persistence helpers shared across conditions
# --------------------------------------------------------------------------- #


def _persist_progress(
    store: RunStore,
    chapters: list[AcceptedChapter],
    total_words: int,
    accepted_summary: str = "",
) -> None:
    store.write_json(
        PROGRESS_PATH,
        ProgressRecord(chapters=chapters, total_words=total_words, accepted_summary=accepted_summary),
    )
    # Ledger snapshots are written per-chapter by DraftingPersistence / the caller; the
    # resume loader reads the last chapter's snapshot by id.


def _write_manuscript(store: RunStore, chapters: list[AcceptedChapter]) -> Path:
    parts: list[str] = []
    for c in chapters:
        path = store.run_dir / f"final/{c.chapter_id}.txt"
        if path.exists():
            parts.append(path.read_text(encoding="utf-8").strip())
    return store.write_text(MANUSCRIPT_PATH, "\n\n".join(parts) + "\n")


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #


def run_novel(
    config: RunConfig,
    brief: str,
    adapter_factory: AdapterFactory,
    run_dir: str | Path,
    *,
    benchmark_id: str = "adhoc",
) -> RunResult:
    """Run one novel to completion (or resume one), returning a :class:`RunResult`.

    ``adapter_factory`` maps a role name to an :class:`~metanovel.adapters.base.Adapter`
    (see :mod:`metanovel.supervisor.roles`); the loop caches one per role and closes them
    all on exit. ``run_dir`` is the persistent checkpoint: if it already holds completed
    chapters the run continues after the last one (build-plan R6).
    """
    store = RunStore(
        run_dir,
        benchmark_id=benchmark_id,
        condition_id=config.condition.value,
        backend_label=config.backend_for(ROLE_DRAFTER),
    )
    store.write_json("config.json", config)
    resume = load_resume_state(store.run_dir)
    store.log_event(
        "run_started", condition=config.condition.value, resumed=resume.resumed,
        already_done=len(resume.progress.chapters),
    )

    with RoleAdapters(adapter_factory) as roles:
        if config.condition is Condition.C0:
            return _run_oneshot(config, brief, roles, store)
        if config.condition is Condition.C1:
            return _run_outline_baseline(config, brief, roles, store, resume)
        return _run_structured(config, brief, roles, store, resume)
