# Harvest — March 2026 experiment runs

Harvest of reusable assets from `runs/` (21 run directories, 2026-03-15, read-only). Extracts
the prompt templates, the normalized JSON shapes, the manifest/event conventions, and the quality
baselines; then assesses each against the target artifact model in
`plans/build-plan-2026-07-04.md` §2.

Harvested prompt templates live in `prompts/harvested-2026-03/` (one file per distinct role).

---

## 1. Run inventory (what the 21 runs are)

| Family | Runs | Pipeline | Roles (in order) |
|---|---|---|---|
| SMOKE | 6 | connectivity check | trivial 1-line echo per backend; **not a real template** |
| B5/B10 **C0** | 5 | one-shot baseline | `oneshot_writer` |
| B5/B10 **C1** | 2 | plan→write | `outline_planner` → `chapter_writer` |
| B5/B10 **C2** | 3 | 4-stage plan→write | `intent_parser` → `structure_planner` → `scene_planner` → `chapter_writer` |
| **N1** NOVEL | 4 | book supervisor | `novel_planner` → `novel_chapter_writer` → `novel_world_state_keeper` → `novel_critic_consistency` → (`novel_revision_writer`) |

Backends per role are pinned in `manifest.json` (e.g. N1: writer=claude, keeper+critic=gemini).
C0/C1/C2 exist as codex/claude/gemini variants of the same templates.

Prompt files on disk are **fully rendered** (variables already substituted with benchmark fields
and upstream-artifact JSON). Template variables below were recovered by diffing the same role
across B5 vs B10 (benchmark differs → that span is a variable) and by tracing which upstream
`normalized/*.json` gets pasted into each downstream prompt.

---

## 2. Template inventory (role → source run, deduped)

| Role | Canonical source run | Also in | Upstream injected |
|---|---|---|---|
| `oneshot_writer` | B10-C0 `...83ce5c54` | all C0 | none (benchmark only) |
| `outline_planner` | B10-C1 `...f3835474` | B5-C1 | none |
| `chapter_writer` | B10-C2 `...889f9e2b` | all C1+C2 (**shared template**) | planning artifact (outline **or** scene plan) + world_model (C2) / `{}` (C1) |
| `intent_parser` | B10-C2 `...889f9e2b` | B5-C2 | none |
| `structure_planner` | B10-C2 `...889f9e2b` | B5-C2 | intent JSON |
| `scene_planner` | B10-C2 `...889f9e2b` | B5-C2 | intent JSON + structure JSON |
| `novel_planner` | N1 `...035f5ba8` | 091805Z, 092116Z (byte-identical) | seed world model + research trace |
| `novel_chapter_writer` | N1 `...5d7ac7fc` | 092352Z (same skeleton, richer fill) | story-so-far + current world model + chapter brief |
| `novel_world_state_keeper` | N1 `...5d7ac7fc` | — (only render) | pre-chapter world model + brief + **full draft prose** |
| `novel_critic_consistency` | N1 `...5d7ac7fc` | — (only render) | pre + updated world model + brief + draft + research trace |
| `novel_revision_writer` | **NOT CAPTURED** | — | prompt never written in any run; role named in run dirs only |

Dedupe outcome: **10 distinct templates**. `chapter_writer` is one template shared by C1 and C2
(two injection slots differ). SMOKE prompts are 1-line echoes — recorded here, not harvested.
`novel_revision_writer` cannot be harvested: no run reached it (see §5).

---

## 3. Normalized JSON shapes (with real examples)

### 3.1 `world_model_seed` (a.k.a. `novel_world_model_seed`, `world_model_after_plan`, C2 chapter_writer "World model")
The spine object threaded through every stage. Built mechanically from the benchmark record.

```json
{
  "premise": "Edge Of Charted Space: Give me Trek. Serious, exploratory, political, and competent. ...",
  "facts": [
    {"fact_id": "F1", "statement": "The story operates in the genre space: science fiction + exploratory drama + diplomatic tension.", "category": "genre", "source": "benchmark", "mutable": false},
    {"fact_id": "F2", "statement": "Only facts established in text or explicit planning may be treated as true.", "category": "epistemic_rule", "source": "world_model_policy", "mutable": false}
  ],
  "characters": [],
  "causal_commitments": [
    {"commitment_id": "C1", "setup": "One genuine scientific inference that changes policy.", "expected_payoff": "Chapter must meaningfully realize or prepare: One genuine scientific inference that changes policy.", "source": "required_element", "status": "open"}
  ],
  "open_questions": [
    "Which facts must remain stable across the chapter?",
    "Which character beliefs matter for causality?",
    "Avoid failure mode: empty technobabble"
  ]
}
```

Conventions: **F1** is always the genre fact; **F2** is always the epistemic rule. `causal_commitments`
C1..Cn are the benchmark's `required_elements` restated with a boilerplate `expected_payoff`.
`open_questions` always carries two fixed prompts plus one `"Avoid failure mode: X"` per failure mode.
`world_model_after_plan` = seed with the current chapter's `must_include` appended to `open_questions`
(verified by diff — that is the only delta). `characters` is seeded empty and only ever populated by
the world_state_keeper downstream, never by the planner in the captured runs.

### 3.2 `novel_plan` (novel_planner output)
Book-level plan: acts + chapters. **Real captured example is DEGENERATE** because the planner was
bypassed (see §4 `planner_bypassed`):

```json
{
  "working_title": "Edge Of Charted Space",
  "logline": "Give me Trek. ...",
  "global_style_notes": ["Keep the prose concrete and cumulative.", "Prefer causally legible developments over decorative surprise."],
  "world_seed": {"stable_facts": [], "characters": [], "causal_commitments": [], "open_questions": ["One genuine scientific inference that changes policy.", "..."]},
  "acts": [
    {"act_number": 1, "purpose": "Establish the central pressure and visible stakes.", "chapters": [1, 2]},
    {"act_number": 2, "purpose": "Drive the conflict toward irreversible decisions and ending.", "chapters": []}
  ],
  "chapters": [
    {"chapter_number": 1, "title": "Chapter 1", "summary": "Establish the operating problem, key cast, and the first concrete anomaly.", "target_length_words": 3500, "point_of_view": "close third person", "must_include": ["One genuine scientific inference that changes policy.", "..."], "continuity_seeds": ["wonder", "professionalism"], "world_updates_expected": ["At least one belief, relationship, or world constraint should change."], "ending_hook": "The situation should be harder or stranger at the end than at the start."}
  ]
}
```

Note the tells of the skeletal bypass: empty `world_seed.*`, generic `"Chapter 1"` titles, act 2 with
`chapters: []`. The *intended* richer shape (populated `world_seed`, `fact_id` F10+, `character_id` P1+,
`commitment_id` C10+) is the Return-JSON contract in `prompts/harvested-2026-03/novel_planner.md`.

### 3.3 `chapter_01_world_state_pass_0` (world_state_keeper output) — the high-value shape
Extracted from the finished draft. Empirically **rich and specific** despite the degenerate plan:

```json
{
  "chapter_summary": "Science Officer Okonkwo detects a 0.0000031 arcsecond positional drift in navigational beacon NX-7741. ... convinces Captain Renaud to authorize a probe-based survey while holding the Sarasvati at Yellow Alert.",
  "stable_facts": [
    {"fact_id": "F3", "statement": "Navigational beacon NX-7741 is drifting at a linear rate of 4 meters per hour along the galactic-east axis.", "why_it_matters": "This movement provides the physical trajectory for the plot and the 'trail' the ship must follow."},
    {"fact_id": "F4", "statement": "The anomaly generates a gravitational gradient that falls off at 1/r rather than the standard 1/r^2.", "why_it_matters": "This is the 'genuine scientific inference' that proves the phenomenon is extraordinary, justifying a change in mission policy."}
  ],
  "characters": [
    {"character_id": "P1", "name": "Émile Renaud", "role": "Captain", "goals": ["Investigate the anomaly", "Protect the crew"], "beliefs": ["Charts are not promises", "Command requires mediating between specialized views"], "constraints": ["Responsibility for 214 lives", "Distance from Starfleet support"]}
  ],
  "causal_commitments": [
    {"commitment_id": "C4", "setup": "Discovery of the 1/r gradient.", "payoff_requirement": "The source of the field must be found and its nature (natural vs. artificial) confirmed."}
  ],
  "open_questions": ["Is the 1/r gradient a natural phenomenon or a piece of engineering?", "..."],
  "state_conflicts": ["Scientific discovery (Okonkwo) vs. Operational caution (Tseng).", "Empirical observation (1/r) vs. Fundamental gravitational theory (1/r^2)."]
}
```

Note the fact-id namespace jumps from the seed's F1/F2 to the keeper's F3-F6, and commitments from
C1-C3 to C4-C6 — an implicit "continue numbering" convention with **no enforced continuity guarantee**.

### 3.4 `intent_parser` output (C2 stage 1)
```json
{"story_goal": "string", "genre": "string", "quality_profile": "string",
 "target_length_words": {"min": 4500, "max": 6500},
 "constraints": ["string"], "target_effects": ["string"], "forbidden_failures": ["string"]}
```

### 3.5 `structure_planner` output (C2 stage 2)
```json
{"structure_model": "string",
 "chapter_arc": ["setup", "complication", "turn", "aftermath"],
 "pacing_notes": ["string"], "turning_point": "string", "closure_mode": "string"}
```

### 3.6 `scene_planner` output (C2 stage 3) — the C2 "planning artifact"
```json
{"scene_count": 3,
 "scenes": [{"scene_id": "S1", "purpose": "string", "target_effect": "string",
             "beats": ["string"], "callbacks": ["string"], "risk_notes": ["string"]}]}
```

### 3.7 `outline_planner` output (C1) — the C1 "planning artifact"
```json
{"outline_title": "string", "premise": "string", "scene_count": 3,
 "scenes": [{"scene_id": "S1", "purpose": "string", "beats": ["string"], "required_elements": ["string"]}],
 "style_notes": ["string"]}
```

### 3.8 `novel_critic_consistency` output (contract only — never produced; see §5)
```json
{"passes": true, "chapter_summary": "string",
 "issues": [{"issue_id": "I1", "severity": "low|medium|high",
             "dimension": "time|space|protagonist|causality|intentionality|craft",
             "problem": "string", "evidence": "string", "required_fix": "string"}],
 "strengths": ["string"]}
```

---

## 4. `manifest.json` / `events.jsonl` conventions

### manifest.json (one per run, at run root)
Field inventory:
- `novel_id` (or benchmark id) — run subject
- `default_backend` — e.g. `"claude"`
- `role_backends` — map of role → backend override (e.g. `{"novel_world_state_keeper": "gemini", "novel_critic_consistency": "gemini"}`)
- `started_at` — ISO-8601 UTC
- `repo_root`, `run_dir` — absolute Windows paths
- `git_head` — commit SHA the run executed against (provenance)
- `research_trace` — array of `{citation_id, concept, rationale, paths[]}` (same list injected into `novel_planner` / `novel_critic_consistency` prompts)
- `run_id` — the long descriptive directory name (`<ts>-<benchmark>-<pipeline>-<role-backend chain>-<hash>`)

### events.jsonl (one per run; append-only, one JSON object per line)
Every event: `{timestamp, event_type, ...}`. Observed `event_type` vocabulary (full, across all 21 runs):

| event_type | count | payload fields |
|---|---|---|
| `prompt_written` | 38 | `role_name`, `path` |
| `adapter_result` | 30 | `role_name`, `backend`, `exit_code`, `duration_s`, `stdout_path`, `stderr_path`, `output_path` |
| `normalized_output` | 26 | `role_name`, `path` (to `normalized/*.json`) |
| `final_story_written` | 10 | `path` (to `final/chapter.txt`) |
| `role_failed` | 2 | `role_name`, `backend`, `message` (e.g. timeout after 300s / 240s) |
| `chapter_limit_applied` | 2 | `chapter_limit` (N1 capped to 1 chapter) |
| `planner_bypassed` | 1 | `planner_mode` (`"skeletal"`) |

Per-run directory layout (kept by new pipeline per build-plan §2 #13):
`artifacts/prompts/*.md` (rendered prompts) · `raw/<role>.{command.json,output.txt,stdout.txt,stderr.txt}`
· `normalized/*.json` · `final/chapter.txt` (C0-C2) · `manifest.json` · `events.jsonl`.
(N1 runs produced no `final/` — the loop stopped before assembly; see §5.)

---

## 5. Quality baselines (best captured outputs)

| Label | Words | Path (absolute) |
|---|---|---|
| **B5-C0 claude — "LitRPG Slop Control"** | 2939 | `C:\Users\Q\code\metanovel\runs\20260315T083038Z-B5-C0-oneshot_writer-claude-4f4f47db\raw\oneshot_writer.output.txt` (also `\final\chapter.txt`) |
| **N1 run 4 — "The Margin of Error" ch.1** | 3292 | `C:\Users\Q\code\metanovel\runs\20260315T092929Z-N1-NOVEL-novel_planner-claude__novel_chapter_writer-claude__novel_world_state_keeper-gemini__novel_critic_consistency-gemini__novel_revision_writer-claude-5d7ac7fc\raw\chapter-01-novel_chapter_writer.output.txt` |

The "Margin of Error" prose is also embedded verbatim inside the keeper and critic prompts of the
same run (useful as a paired draft↔extracted-state example for calibration).

**Run-health caveats that shape the baselines:**
- Other B5-C0 renders are failures, not baselines: claude `...57abba11` = 12 words, codex `...c7010f6b`
  = 61 words. Only `...4f4f47db` is a real chapter. Treat these as an adapter/refusal failure signal.
- The N1 `novel_planner` **timed out repeatedly** (`role_failed`: codex at 300s, claude at 240s). Run 4
  ran with `planner_bypassed: skeletal`, so the 3292-word chapter was written against a near-empty
  plan — yet the world_state_keeper still extracted rich, correct state from the finished draft. The
  N1 loop stopped after the critic prompt was *written* (no `adapter_result` for the critic), so the
  critic never scored and `novel_revision_writer` never ran.

Reading: in March, **extraction-from-draft beat upfront planning**, and the planner was the fragile
link. Both facts argue for the new pipeline's state-first / draft-then-extract emphasis.

---

## 6. Assessment — reuse vs. supersede

Measured against `plans/build-plan-2026-07-04.md` §2 (13 typed, versioned artifacts) and §3
(inner loop: draft → extract → mechanical checks → bounded critique → gate).

### Worth reusing (carry forward, mostly as-is)
- **`novel_world_state_keeper` template + output shape.** The single best asset. It IS the "extract
  facts/events/knowledge-deltas/emotion" step (§3). Its `{fact, why_it_matters}`, character
  goals/beliefs/constraints, `setup→payoff` commitments, and `state_conflicts` map directly onto the
  new World-State Ledger (#5), Promise Ledger (#6), and active-threats table (#5f). Reuse the prompt;
  extend the output schema with the fields it lacks (validity intervals, item states, salience).
- **`novel_critic_consistency` dimension enum + issue record.** `{time|space|protagonist|causality|
  intentionality|craft}` = Zwaan's five axes + craft; and `issues[]` already carries
  location/defect/evidence/required_fix, satisfying the §2 #12 critique contract. Reuse the enum and
  record verbatim. Keep the pass-aware Rules (strict pass-0, low-severity-only later) as the bounded
  Self-Refine loop (A7).
- **`novel_chapter_writer` writer↔extractor contract.** The Requirements block ("make causal links and
  intentions legible… make world changes explicit enough for the state keeper to recover") co-designs
  writer and extractor. Preserve this coupling.
- **`world_model_seed` construction conventions.** F1=genre / F2=epistemic-rule seeding, commitments =
  required_elements, failure-modes → open_questions. Cheap, deterministic, and a reasonable thin v0 of
  the Premise Dossier (#1) + Layered Canon (#7, the epistemic-rule fact is the germ of the
  accidental-vs-intentional distinction).
- **manifest/events/dir conventions.** Explicitly retained by build-plan §2 #13. Keep the event
  vocabulary; add the events the new loop needs (candidate/rerank, mechanical-check results, gate
  decisions). `git_head` + `research_trace` in the manifest are the provenance hooks for §10.
- **`research_trace` object** `{citation_id, concept, rationale, paths[]}` — reusable as the traceability
  record tying each mechanism to its evidence.

### Superseded by the new artifact model (do not carry the structure forward)
- **C2 four-stage planner chain** (`intent_parser`→`structure_planner`→`scene_planner`). Superseded by
  the richer typed control layer: Premise Dossier (#1), declarative Act Landmarks with sometime/at-end
  obligations + word budgets (#2), and the Causal Event Graph with kernel/satellite typing +
  intentionality frames (#3). The March `scene_planner` packet (purpose/target_effect/beats/callbacks/
  risk_notes) is a flat precursor to Scene Packets (#11) but lacks graph obligations, state citations,
  and discourse parameters — reuse the *idea*, replace the schema.
- **`structure_planner` chapter_arc.** A single hard-coded 4-beat string list; superseded by Act
  Landmarks as constraint zones and the Tension/Pacing curve (#9). Drop.
- **`novel_planner` static full-book plan.** Superseded by the DOME-style dynamic Chapter Frontier (#4):
  only the next 1-3 chapters at implementation grade, replanned after each accepted chapter. Also the
  most failure-prone role in March (timeouts) — a reason not to depend on one monolithic upfront call.
- **C0 `oneshot_writer` / C1 `outline_planner`.** Experiment control arms, not architecture. Keep C0 as
  a baseline generator for the eval harness; retire C1.
- **Missing entirely in March, must be built new (no asset to reuse):** discourse layer
  (Plan-for-Narrating #8) — the biggest gap; Style Bible (#10); time-aware fact intervals / item
  monotonicity / salience index within the ledger (#5a-e); the mechanical checkers that run *before*
  the LLM critic. The March critic folded everything into one LLM call against a flat model; the new
  design front-loads deterministic checks.

### One-line verdict
Harvest the **state layer** (world_state_keeper extraction, critic dimensions/issue record, seed
conventions, manifest/events) and the **writer↔extractor contract**; discard the **planning layer**
(C2 chain, static novel_planner, chapter_arc) in favor of the new typed control + discourse artifacts.
