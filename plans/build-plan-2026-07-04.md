# Metanovel Build Plan — 2026-07-04

**Status: governing implementation plan. Supersedes plans/multiagent-orchestrator-plan.md
and the STATE.md "derive src/ from Section 5" instruction (this plan says how to derive it,
in what order, and why).**

Inputs synthesized: `paper/metanovel.md` (Sections 1-6, H1-H7 — remains the governing
architecture spec), six fresh cluster syntheses in `reports/build-synthesis/01-06`
(185-paper corpus), the March/May post-mortems (`notes-implementation-audit-2026-03-21.md`,
`notes-novel-knowledge-adversarial-2026-05-09.md`,
`notes-propstore-quire-family-contracts-2026-05-10.md`), the prior planning corpus
(`reports/metanovel-master-synthesis.md`, `metanovel-experiment-matrix.md`,
`metanovel-first-slice-spec.md`, `prose-craft-principles.md`), and Q's requirements
(notes.md: quality dial, deal-breakers, autopilot from messy brief).

---

## 0. What happened before, and what this plan does differently

Three prior efforts, three lessons:

1. **2026-03-15**: a working CLI-subprocess orchestrator was built in-session, ran 21
   experiments, and was never committed. Lesson: artifacts and code must be committed as
   they are produced; the run-directory conventions it left behind were good and are kept.
2. **2026-03-21**: the orchestrator was rebuilt with TDD (7 commits on this branch). All
   effort went into subprocess plumbing — Windows process-tree kills, prompt-delivery
   corruption, 240-300s planner timeouts — and the session ended at "stop building
   plumbing." Lesson: **CLI-subprocess adapters are the wrong substrate**; they consumed
   two entire build efforts before any narrative logic existed.
3. **2026-05-09/10**: the propstore-as-world-state idea was adversarially reviewed and
   failed as-proposed (paper-shaped enums, monotonic promotion vs. retcons, worldline ≠
   story-time). The family-contract resolution is right long-term but is a multi-repo
   refactor. Lesson: **do not block the novel loop on the propstore/quire refactor**;
   design artifact schemas that can later *project* into propstore IR.

Disposition of existing code: **archive, don't build on.** `src/metanovel` (RunLogger,
adapters, C0-C2) is kept in git history and on this branch as reference for the run-artifact
conventions and the recovered prompt templates; the new implementation starts from the
artifact schemas, not from the adapters. Nothing in `src/` is load-bearing for what follows.

What is *kept and used*: the paper (governing spec), the research corpus, the C0-C6
ablation ladder and failure tags (`reports/metanovel-experiment-matrix.md`), the N0 slice
acceptance criteria (`reports/metanovel-first-slice-spec.md`), the 13 benchmark briefs
(`experiments/chapter-benchmark-items.md`), the machine-checkable craft catalog
(`reports/prose-craft-principles.md`), the run-directory layout, and the Thrawn trilogy
corpus (`Thrawn/`, `thrawn_markdown/`) as calibration ground truth.

---

## 1. Design axioms (each traceable to evidence; violating one requires a written reason)

**A1 — Uniform salience is one failure, attacked centrally.** Compressed turning points,
flat arousal, positivity bias, no subtext, plot echoing, premature payoff are six handles
on one behavior: every local decision regresses to the training distribution's conditional
mode — smooth, positive, maximally salient, resolution-seeking (01-failure-modes central
thesis; Tian 2024; Xu 2025; Chakrabarty 2023; Bissell 2025). The counter-design is §5:
explicit importance typing, pacing budgets, foregrounding variation, a tension target
curve, and a promise ledger — planned generation-side, verified critic-side.

**A2 — Externalize every whole-book capability.** Continuity detection collapses to random
at ~1.2K words; single-call output walls at ~2K (an SFT-data property, not a context
property); relationship tracking floors by 27K tokens (Ahuja 2025; Bai 2024; Zhao 2024).
Nothing that must hold across the book may live only in a context window. All cross-span
truth lives in typed artifacts; prompts receive *selections* from them.

**A3 — Prevention over post-hoc correction.** Re3's bolt-on Edit module: zero measurable
gain. R²'s source-grounded in-loop refinement: −38% diction / −10% consistency when
ablated. State is injected *into* generation prompts; revision is grounded in a located
defect plus retrieved context, never a free "improve this" pass.

**A4 — Symbolic checks are the primary detector; the LLM is a decomposer, not a judge.**
Naive LLM contradiction-checking recall ≈5%; FACTTRACK interval-overlap recall 62.8%;
GPT-4 gets 60.9% on MuSR state tracking (03-memory). LLMs extract atomic facts and
decompose events; interval overlap, item-state monotonicity, graph connectivity, and
knowledge-boundary checks do the detection.

**A5 — Diversity must be structural, not model-sourced.** Plot echoing is *cross-model*:
different LLMs repeat each other's plots nearly as much as their own (Xu 2025). Model
routing buys nothing for freshness. Diversity comes from structural injection: premise
combinatorics (MoPS), branching-choice representations (Bremond), constraint variation
(ASP-style), and anti-echo verification (Sui Generis / drop-ratio).

**A6 — Constraints are hard, structure is model-owned.** Externally imposed turning points
disrupt generation; model-generated structure under constraints matches or beats
oracle-imposed structure (Tian +Self-TP). The symbolic layer states *obligations*
(landmarks, trajectory constraints, promise deadlines); the planner proposes structure
satisfying them and re-metabolizes its own plan.

**A7 — Critique is bounded and gated.** Gains concentrate in rounds 1-2; coherence
*degrades* past round 2-3 while apparent creativity rises; self-correction hurts strong
models; 61% of self-refine failures are wrong-fix feedback (02-architectures; Self-Refine;
CritiCS). Max 2-3 rounds, critic ≥ writer capability, feedback must name a location and a
defect, and an evaluator selects the best round rather than accepting the last.

**A8 — Craft is critic-enforced, never generator-trusted.** Stronger models override
explicit style specifications with their own defaults (CAT-LLM). Style bibles condition
generation, but conformance is verified by deterministic detectors and comparative judges,
and enforced through located revision.

**A9 — Evaluation discipline.** LLM judges are trusted only at system level (corr ≈0.70)
and never at passage level (0.16-0.25); judges reward verbosity; contamination inflates
judge accuracy 91%→42.5% when removed (04-evaluation). Never gate a pipeline step on a
single scalar LLM score. Binary checklists, keyword-first rationales, anonymization,
randomized ordering, persona panels. A periodic human reading panel (Q, initially) is
non-optional and is the court of appeal.

**A10 — Serial, small, stateful generation.** Serial section writing beats parallel by 6%
coherence (LongWriter); sections ≤1-2K words, each conditioned on selected prior state
(the Gurung context bundle: global sketch + prior-chapter summaries + top-3 character
sheets + previous chapter text + next synopsis).

**A11 — Process is configuration.** Planning depth (plotter↔pantser), revision timing
(inline↔post-draft), genre-conditioned planning weight, simulation-vs-sheet character
treatment, and the quality dial (slop→sublime) are run parameters, not code paths carved
in stone (Paton 2008; Wilson 2023; Q's quality-continuum requirement).

**A12 — Q's deal-breakers are first-class failure tags.** Stupidity, bad physics, bad
plot, bad coupling to the story's own fictional reality. Domain constraints (physics,
fleet logistics) enter the world ledger as checkable rules, not prose decoration.

---

## 2. The artifact model (the spine of the system)

The theory synthesis (05) identifies fifteen representations narrative theory demands and
naive pipelines lack; the paper's Section 5 already commits to most. This is the canonical
artifact set. **Every artifact is a typed, versioned document on disk, in the run
directory, readable and diffable.** Schema-first: these get written and frozen (v0) before
any pipeline code.

Control layer (paper §5.2-5.3):
1. **Premise dossier** — normalized brief, genre DNA, themes, constraints, forbidden
   failure modes, domain rules, quality profile. (Interpreter output; Q's messy brief in.)
2. **Act landmarks & trajectory constraints** — acts as constraint zones: word budgets,
   required turning-point obligations, entering tensions, closure conditions; declarative
   `sometime / sometime-before / at-end` constraints (Porteous). Hard obligations per A6.
3. **Causal event graph** — events as nodes; counterfactual-necessity edges; **every event
   typed kernel/satellite** (Chatman/Barthes; the A1 importance weight); plot-unit labels
   (Lehnert) over subgraphs; **intentionality frames** per major action (character → goal
   → motivating event; IPOCL), including *failed/non-executed* attempts (CPOCL — conflict
   and failure must be representable). Validation: unbroken kernel chain setup→resolution,
   no unmotivated actions, no dead-end subplots.
4. **Chapter frontier** — DOME-style dynamic plan: only the next 1-3 chapters at
   implementation grade, regenerated after each accepted chapter against accumulated state.

State layer (paper §5.4; memory report's five layers):
5. **World-state ledger** — (a) canonical entity records with typed attributes and
   categorical item states (SCORE monotonic active/lost/destroyed — cheapest high-ROI
   check); (b) time-aware atomic facts with validity intervals (FACTTRACK pre/post facts;
   contradiction = interval overlap); (c) **epistemic layer**: per-character knowledge,
   perception, and private-world state (focalization enforcement, dramatic irony, leak
   detection); (d) emotional/motivational state per character (arc valence, active goals,
   fears); (e) **salience index** per event over Zwaan's five dimensions
   (time/space/protagonist/causality/intentionality — Indexter) used as retrieval prior
   and foreground/compress signal; (f) **active-threats table** — endangered plans,
   incompatible goals, unresolved oppositions (paper §5.4: a chapter can be factually
   consistent and dramatically dead).
6. **Promise ledger (Foreshadow-Trigger-Payoff pool)** — persistent open commitments with
   trigger conditions and scheduled payoffs; detects both premature payoff and dangling
   setups (Yun 2026: payoff rate >0.96 vs 0.5-0.6 prompting; mean setup→payoff distance
   20.9 sentences, max 230 — inherently beyond context tracking). Directly serves Q's
   "bad coupling" deal-breaker and A1's premature-payoff handle.
7. **Layered canon** — fictionally-actual facts + actual-world defaults + genre defaults +
   (for series work) source-canon precedence, with the accidental-vs-intentional
   contradiction distinction (Lewis/Ryan 2025) so the checker never "fixes" a deliberate
   unreliable-narrator move. v0 can be thin; the distinction flag is what matters.

Discourse layer (paper §5.6; theory §1, §4):
8. **Plan-for-Narrating** — per-scene discourse parameters: telling order (anachrony with
   reach/span), duration mode (pause/stretch/scene/summary/ellipsis), frequency,
   focalizer, narrator distance / psychic-distance band (Gardner 5-level), discourse-mode
   mix targets (Song five modes), reveal policy. The single biggest missing layer in all
   current systems (05 §1); cheap to represent, checkable post-hoc (Hicke: GPT-4o
   focalization annotation F1≈85%).
9. **Tension & pacing curve** — target arc (Reagan shapes as presets) decomposed to
   per-scene rise/fall valence targets (Wen); measured curve computed from the draft
   (Wilmot-style uncertainty proxy + sentiment dynamics) for closed-loop comparison.
   Advisory band, not a hard gate (weak R²; A9).
10. **Style bible** — quantitative feature card (CAT-LLM taxonomy: word-level before
    sentence-level) + Claim-Evidence sheet (Kumar), both built by **contrasting the target
    voice against average-LLM output**; per-POV voice cards; LUAR embedding anchor for
    drift detection.

Generation artifacts:
11. **Scene packets** — objective, participants, setting, causal obligations from the
    graph, state citations, packet-scoped constraints; the director instructs without
    dictating lines (IBSEN).
12. **Drafts, critiques, revisions** — every critique names location + defect + evidence;
    every revision pairs pre/post; candidate sets with rerank scores are preserved.
13. **Run manifest & event log** — March conventions kept: manifest.json, events.jsonl,
    artifacts/, raw/, normalized/, final/, metrics/.

Deferred artifact (phase 5): **reader-state model** — reader-knowledge vs.
character-knowledge gap, active participatory responses (open hopes/fears link to the
promise ledger), measured uncertainty (Gerrig; the deepest gap, and the least engineering-
ready — approximate first via promise ledger + epistemic layer + tension curve, which
jointly cover most of its checkable content).

**Propstore compatibility rule:** each schema gets a documented projection sketch
(artifact → proposition/assertion/relation) so the family-contract work can adopt these
later; no schema may *require* propstore to function.

---

## 3. Architecture (unchanged from paper §5; wired with the evidence-backed mechanisms)

Four layers — symbolic control, state, simulation, discourse — with the generation loop:

```
brief → premise dossier → act landmarks → causal graph (+plot units, intentionality)
  → [per chapter] frontier replan → scene packets
    → [per scene] serial draft ≤2K words, 4-8 candidates, rerank
       (prompt = Gurung bundle + state citations + style bible + discourse plan
        + active promises + craft directives)
    → extract: facts/events/knowledge-deltas/emotion (LLM decomposes — A4)
    → check: interval overlap, item monotonicity, knowledge boundaries, graph
       connectivity, promise triggers, focalization conformance, craft tiers 1-2
    → bounded critique (≤2-3 rounds, located defects, evaluator picks best — A7)
  → chapter gate (Layer B metrics, §4) → accept → update ledgers → replan frontier
→ book assembly → advisory book-level metrics + human read
```

Load-bearing trio per 02-architectures — hierarchical planning, candidate+rerank, state
memory — are all in the inner loop. Character treatment: **sheets always-on** (CHIRON-style;
32.6% of unsheeted character claims are false), **director-actor simulation only for
scenes where emergence or information asymmetry is the point**, then transcript→prose
rewrite (Yu/BOOKWORLD; full-novel autonomous simulation fails on cost and control). Fabula
simulation and syuzhet rewrite stay decoupled per H5.

Multi-role decomposition uses **structured artifact hand-offs, never free-form agent
chat** (MetaGPT publish-subscribe evidence); roles are prompts over the same substrate,
not processes.

---

## 4. Evaluation stack (built FIRST — see phasing)

Four layers (04-evaluation):

- **Layer A — inline, deterministic, cheap** (during drafting): repetition alarms
  (Repetition-n/Distinct-n), local-coherence perturbation spot-checks (DeltaScore-Jumble),
  VP-density and discourse-connective density, sentence-length variance, tier-1 craft
  regexes (adverb-on-tag, passive-without-agent, LLM-signature diction, cliché blocklist,
  named-emotion-without-sensory-detail, abstract-noun subjects, thought-attribution
  density, head-hopping).
- **Layer B — chapter gates (load-bearing)**: BooookScore-style sentence-by-sentence pass
  with the 8-error taxonomy; TIGERScore-style located structured errors (feeds revision —
  A3); CoKe keyword-first aspect ratings; the symbolic state checks (FACTTRACK intervals,
  SCORE monotonicity, promise triggers, knowledge boundaries); focalization/discourse-mode
  conformance vs. the Plan-for-Narrating.
- **Layer C — book-level, ADVISORY distance-from-human-corpus**: sentiment-arc dynamics
  (Hurst >0.5, adequate std-dev, moderate ApEn — flat arc = uniform-salience alarm),
  turning-point placement (≈10/25/50/75/94.5%), clause-type distribution and entropy
  spikes at turning points (CLAUSE-ATLAS), Zipf character-frequency and interaction
  network (STONYBOOK), plot echo / drop-ratio (Xu), foregrounding density *variation*,
  sensory-modality ratios, ending checks (post-dictability up, predictability and positive
  valence down — Bissell).
- **Layer D — system-level comparison (dev-time)**: the only place LLM judge scores are
  trusted; aggregate over benchmark premises × seeds; ranks configurations for the H1-H7
  ablation program; HANNA/PDS/TTCW-style rubrics with anti-gaming protocol (anonymize +
  summarize, binary checklists, randomized order, persona panel).

Human anchor: periodic blind reading (Q first, then a small panel per the experiment
matrix rounds), with the failure-tag vocabulary (contradiction, stupidity, exposition
dump, generic voice, emotional flatness, implausible action, bad dialogue, pacing
collapse, dead ending, broken payoff).

**Calibration corpus:** run every Layer A/C detector and every extractor over the Thrawn
trilogy (and 2-3 public-domain novels of different registers) to (a) establish human
reference bands, (b) validate extractors against text where ground truth is knowable,
(c) generate planted-error test sets (FlawedFictions-style) for detector recall
measurement at real novel length — this is the scale de-risk experiment (§6, R1).

---

## 5. The salience budget (the "everything is maximally important" counter-design)

Generation-side (planned):
- Kernel/satellite typing on every event; chapters carry explicit quotas: which scenes are
  load-bearing, which are texture; satellites get *permission to be quiet*.
- Duration budgets per chapter from the Plan-for-Narrating: scene/summary/ellipsis mix —
  the license to skip (Le Guin's "leaping") is written down, not hoped for.
- Tension target curve with mandated valleys; negative-arc obligations where genre calls
  for them (anti-positivity: act landmarks may require degradation phases — Bremond).
- Promise ledger schedules payoffs at distance; the codify gate blocks premature firing.
- Foregrounding budget: stylistic peaks against deliberately plain ground; interiority and
  figurative density vary by scene function.
- Craft directives in the drafting prompt (the 11-directive list, 06 report Part 6):
  specificity + restraint, show-through-sensory-detail, free indirect over tagged thought,
  cognitive verbs over emotion nouns, enter late / leave early.

Verification-side (measured):
- Flat sentiment arc (low Hurst/std-dev), constant clause-type entropy, low
  sentence-length variance, high emotion-word density, uniform foregrounding, echo/
  drop-ratio, early turning points, unearned-climax check (buildup:payoff ratio),
  ending positivity/predictability — all Layer A/C detectors with human-corpus bands.

---

## 6. Risks and de-risk experiments

- **R1 — Scale gap (top risk).** Every published contradiction-detection result is
  validated ≤~4K words; nothing demonstrates state tracking at 60-120K (03-memory).
  De-risk in Phase 2 with planted-error recall tests on full real novels before committing
  the representation. Fallback: salience-gated store (compressive keep-vs-drop) over
  uniform summarization.
- **R2 — Long-story evaluation is unsolved.** Hedge: chapter-level validated gates +
  advisory book-level distributions + human anchor (04). Never claim book-level metric
  gains as success by themselves (OpenMEVA warning).
- **R3 — Critique loops can make prose worse and judges reward padding.** Bounded rounds,
  located-defect-only critiques, evaluator-selects-best, verbosity-robust binary
  checklists (A7/A9).
- **R4 — Style override.** Strong models ignore style specs; enforcement is critic-side
  with located revisions (A8); voice drift monitored via embedding distance.
- **R5 — Plumbing swallows the project again.** Substrate rule (§7) plus the Phase 1 gate:
  no pipeline code before the eval harness scores real text end-to-end.
- **R6 — Cost.** Full-novel runs are hundreds of calls; artifact caching, resumable runs
  (run directory is the checkpoint), and chapter-scale iteration before novel-scale runs
  (experiment-matrix decision rule) keep spend proportional to evidence.

Open questions for Q (not blockers; defaults chosen):
- Reader panel beyond Q for Round 2 evaluation — source later.
- Fine-tuning budget for Phase 5 (critic rubrics → DPO per Weaver pattern) — deferred.
- Whether the first full-novel target is the Culture-adjacent brief from notes.md —
  default yes, it exercises physics/logistics state hardest.

---

## 7. Execution substrate (decision — REVISED 2026-07-04 per Q, validated live)

**Python 3.13 + uv, subscription-backed agent-CLI connections using the mongoose bridge
protocol (`~/code/mongoose/bridge`) as the default runtime; typed artifact documents on
disk (msgspec or pydantic); imperative orchestration; resumable runs keyed off the run
directory. Direct provider APIs remain the sanctioned fallback where native JSON-schema
constraint or batch-API economics matter.**

Q's directive: run generation on existing subscription tooling so tokens are not metered.
This is NOT a return to the March substrate. The March failures were hand-rolled
subprocess adapters (inline prompt args, no turn protocol, no tree-kill). The mongoose
bridge classes are the corrected pattern, production-tested in the MUD bridge:

- `ClaudeConnection`: persistent `claude --print --input-format/--output-format
  stream-json` process; JSONL multi-turn stdin; session resume; `--max-budget-usd`;
  compaction/resume hooks; message dedup.
- `CodexConnection`: `openai_codex` Python SDK over the Codex app-server (threads,
  turns, streaming events, steer-into-active-turn, interrupt, goals). Local SDK checkout
  at `~/src/codex/sdk/python/src`.
- `AntigravityConnection`: `agy --print` under a Windows PTY with turn markers,
  `--conversation` resume, quota-error extraction from logs, watchdog + taskkill tree
  termination.

All three normalize to one callback interface (SessionInit / TextChunk / ToolUse* /
MessageComplete) — this maps directly onto the plan's `AdapterResult` contract. Port,
don't rewrite.

**Live validation (2026-07-04, this machine):** smoke turn `SMOKE_OK_METANOVEL` passed
on all three — claude 3.8s, codex 37.9s, antigravity 7.3s — plus a prompt-enforced JSON
scene-packet round-trip through ClaudeConnection (10.6s, parsed clean). Scripts:
`mongoose/_scratch/bridge_smoke_metanovel.py`, `bridge_json_smoke.py`.

Consequences for the design:
- Structured outputs in subscription mode are prompt-enforced + validated + one repair
  retry (the validated pattern), not schema-constrained decoding. The artifact schemas
  (§2) already assume validate-and-repair; keep malformed-output rates as a logged
  metric per backend, and route any chronically noncompliant role to the API fallback.
- Multi-backend is now free-ish, but A5 still holds: routing buys throughput and cost
  headroom, NOT plot diversity. The C6 routing experiment and the small-drafter/
  large-editor split (Marco 2025) remain experiments.
- Concurrency: one persistent connection per role instance; serial within a manuscript
  (A10), parallel across benchmark runs. Watch subscription rate/quota ceilings —
  Antigravity's quota errors surface via the bridge's log extraction.
- Phase 0 gains a concrete task: port the three connection classes into
  `src/metanovel/adapters/` behind `run(prompt, system, schema, timeout) →
  AdapterResult`, with the smoke + JSON tests as the acceptance tests.

MCP, dashboards, agent-teams: still not now. Propstore: projection sketches only (§2).

---

## 8. Build phases and gates

Phase ordering inverts prior attempts: the eval harness and state spine — the things that
kill documented failure modes — come before any generation pipeline. Fluent text was never
the bottleneck.

**Phase 0 — Freeze and harvest (small).**
Archive `src/metanovel` (reference-only). Extract from runs/: prompt templates, the
world_state_keeper JSON shape, run conventions. Write the artifact schemas (§2) as typed
documents with fixtures — schema-first, no pipeline. Write CLAUDE.md-adjacent dev
conventions: commit as you go; every run preserves artifacts.
*Gate: schemas v0 reviewed against paper §5 and the 06/05 reports; fixtures round-trip.*

**Phase 1 — Evaluation harness + craft critics.**
Layer A detectors (tier-1/2 catalog from prose-craft-principles.md + 06), Layer C
book-level statistics, Layer B chapter-gate protocol, Layer D judge protocol with
anti-gaming. Calibrate everything on the Thrawn trilogy + public-domain novels; store
human reference bands. Score the March 2939-word LitRPG chapter and N1 outputs as
baselines.
*Gate: detectors reproduce documented human-vs-LLM gaps on known text (e.g., sentence-
variance and emotion-density separate Thrawn from the March LLM chapters); reference
bands recorded.*

**Phase 2 — State spine + scale de-risk.**
Artifact store; world-state ledger (entity/item states, fact intervals, epistemic layer,
salience index, threats table); promise ledger; causal graph with kernel/satellite typing
and intentionality frames. Build the **forward extraction pass** (LLM decomposes text →
atoms; symbolic checks detect) and validate it on Thrawn chapters where ground truth is
checkable. Run R1: planted-error recall at full-novel length.
*Gate: extraction precision/recall measured and acceptable at ≥60K-word span; planted
contradictions/dangling promises detected at rates far above LLM-judge baseline; N0
failure criterion "state is decorative" demonstrably false — checks fire on real errors.*

**Phase 3 — Generation loop v1 (chapter-scale under a novel scaffold).**
The N0 slice, upgraded: interpreter → dossier → landmarks → causal graph → frontier →
scene packets → serial drafting with candidates+rerank → extraction/checks → bounded
critique → chapter gate. Plan-for-Narrating and style bible condition drafting;
salience-budget directives active. Run C0-C4 ablations on the benchmark briefs at chapter
scale (Layer D).
*Gate (experiment-matrix decision rule): stable wins over C0/C1 baselines, measurable
reduction in fictional-reality failures, at least some blind human preference wins (Q
reads). No novella until this holds.*

**Phase 4 — Novel scale + the H1-H7 program.**
Novella (15-25K) stress run, then full 60K+ runs over shared premises × seeds. Execute the
paper's Section 6 program: H1 dynamic-vs-fixed planning, H2 causal-graph-vs-linear,
H3 ledger-vs-retrieval-only, H4 agents-vs-sheets (selective simulation), H5
fabula/discourse separation, H6 artifact-grounded refinement, H7 hybrid-vs-holistic eval.
Simplify wherever a hypothesis falsifies — the paper commits to this and it is the point.
*Gate: at least one complete novel manuscript with full artifact trail (Checkpoints 4-5);
ablation results recorded whichever way they land; Q reads a full manuscript.*

**Phase 5 — Frontier work (post-evidence).**
Reader-state model proper; unreliable-narrator dual channel (claimed-vs-true); genre-DNA
extraction; critic-rubrics→preference-data fine-tuning (Weaver-pattern DPO) and/or
pipeline distillation (Zhu E2E) for cost; propstore family-contract projection; the
quality-dial productization (slop→sublime configs).

---

## 9. Deliberately not building now

Fine-tuning of any model (Phase 5, evidence first). MCP-first topology, agent-teams,
dashboards. The propstore/quire refactor (projection sketches only). A trained reranker
(prompted rerank first; train only if it's the measured bottleneck). Genre-DNA engine
(premise dossier carries genre knowledge as text until Phase 5). Multi-CLI orchestration
of any kind.

---

## 10. Traceability

A1←01-report central thesis, Tian/Xu/Chakrabarty/Bissell. A2←Ahuja/Bai/Zhao cliffs.
A3←Re3-Edit vs R²-HAR ablations. A4←FACTTRACK/MuSR/ContraDoc numbers. A5←Xu cross-model
echo. A6←Tian +Self-TP. A7←CritiCS/Self-Refine/HoLLMwood. A8←CAT-LLM override finding.
A9←Chhun/PerSE/Ismayilzada/OpenMEVA. A10←LongWriter. A11←Paton/Wilson. A12←Q (notes.md).
Artifacts 1-13 ← paper §5.1-5.7 + 05-theory required-representations 1-15 + 03-memory
five layers + Yun CFPG. Eval layers ← 04-evaluation. Craft controls ← 06-prose-craft +
reports/prose-craft-principles.md. Phasing ← §0 post-mortems + metanovel-experiment-matrix
decision rule + AGENTS.md checkpoints.
