# Memory & World-State Synthesis for Metanovel

**Scope:** consistency, world-state tracking, character memory, contradiction detection, and cognitive salience for generating 60k–120k-word novels.
**Sources:** 28 papers (FACTTRACK, SCORE, CHIRON, Park Generative Agents, BOOKWORLD, Yu multi-agent, CoSER, BookWorm, Elson, Chambers, Martin, both Ammanabrolu, STORY2GAME, NarrativeGenie, StoryVerse, Li plot graphs, FActScore, Brahman, MLD-EA, Qin counterfactual, ATOMIC, GLUCOSE, Social-Chem-101, MuSR, Zwaan, Indexter, Compressive Transformers).

---

## TL;DR — Recommended memory architecture

Novel-length consistency is not one problem; it is at least five, and the papers converge on the fact that **no single representation covers them**. Build a layered store, each layer earning its place by preventing a distinct, empirically-documented failure:

1. **Canonical entity ledger** (typed: character / object / location / faction) — static attributes + a small typed-fact table with validity intervals. Prevents attribute drift and revived-dead-object errors. Grounded in SCORE (item state), FACTTRACK (validity intervals), Ammanabrolu (typed KG), CHIRON (character sheets).
2. **Time-aware fact layer** — pre-fact/post-fact atomic claims on a normalized timeline, checked for interval-overlap contradictions. This is FACTTRACK, and it is the only paper here that actually detects contradictions with meaningful recall.
3. **Character-knowledge / epistemic layer** — who knows what, tracked per character (private "thought" channel). Prevents information leakage in non-linear narratives. From CoSER (speech/action/thought), Yu (fabula-then-syuzhet), Park (per-agent environment subgraph).
4. **Emotional / motivational layer** — protagonist (and key-character) emotion arc + motivation state. Prevents flat affect and unmotivated action. From Brahman (emotion arcs), MLD-EA (action–emotion coherence), ATOMIC/GLUCOSE (intent/reaction).
5. **Salience index** — Zwaan's five situational dimensions (time, space, protagonist, causality, intentionality) computed per event, used to decide *what to retrieve* and *what to foreground*. From Zwaan + Indexter.

Retrieval sits on top (Park's recency/importance/relevance scoring; SCORE's FAISS episode retrieval; BookWorm's finding that **retrieval beats hierarchical chunking** for character facts). Prefer prevention over post-hoc correction (Re3's Edit-module null result, echoed by FACTTRACK's online-mode open question).

**Biggest open question:** every contradiction-detection result in this collection is validated on ≤5-sentence stories or ~2.5k-word outlines. Nothing here demonstrates world-state tracking that holds at 100k words. That gap is the central risk for metanovel and the thing a build plan must de-risk first.

---

## 1. World-state / memory representations and their evidence

| Representation | Paper | What it stores | Evidence it works |
|---|---|---|---|
| **Fact intervals** (pre-fact/post-fact + validity interval on [0,1] timeline) | FACTTRACK | Atomic directional facts; a fact holds over a time interval, tightened when contradicted | On ContraDoc, F1 57.32 vs 10.48 baseline; recall 62.81% vs 5.57%. On hierarchical outlines, LLaMA2-7B+FACTTRACK ≈ GPT-4; GPT-4+FACTTRACK beats all baselines. Ablation: both event-decomposition and fact-tracking are load-bearing. |
| **Item-state tracking** (active/lost/destroyed) + episode summaries + RAG | SCORE | Per-item categorical state; monotonic constraint (destroyed↛active without narrative cause) | +1.9–7.8 consistency, +0.8–7.7 coherence across 7 LLMs. Ablation: **dynamic tracking is the single most valuable component** (−17.6 consistency, −37.1 item-accuracy when removed). |
| **Temporal knowledge graph** (quadruples ⟨subject, action, object, index⟩) | DOME (referenced, not in this batch) | Entity-centric quadruples, conflict analyzer | SOTA conflict-rate + n-gram entropy (per collection notes). |
| **Situation-model dimensions** (time/space/protagonist/causality/intentionality) | Zwaan; Indexter | Five independent indices per event | Zwaan: all five are independent significant predictors of reader event-connection, R²=.55–.69. Indexter turns them into a 0–1 salience score. |
| **Memory stream** + recency/importance/relevance retrieval | Park (Generative Agents) | Free-text observations/reflections/plans w/ timestamps | Full architecture d=8.16 over ablated baseline (N=100); 1.3% hallucination; each component (memory, reflection, planning) independently ablation-verified. |
| **Character sheet** (Dialogue / Physical-Personality / Knowledge / Goals) validated by entailment | CHIRON | Structured, verified per-character claims | 11.6% over summary baselines on masked-character prediction; density r=0.753 with human importance; **32.6% of raw LLM character claims are false/unverifiable** → validation is necessary, not optional. |
| **Worldview tuples** (Term, Nature, Detail, Source-chapter) + STM/LTM | BOOKWORLD | Extracted fictional-world settings; source chapter enables timeline control | Ablation: removing settings drops Character Fidelity most (88.4→47.8). 75.36% win rate vs Direct/HoLLMwood. |
| **Typed entity-relation KG** (locations/characters/objects; next-to / has edges) | Ammanabrolu (Bringing Stories Alive) | Spatial adjacency + containment | Neural graphs judged more coherent than rules/random, esp. where genre commonsense diverges (fairy-tale coherence p=0.013). |
| **Precondition/effect action state** (location, inventory, attributes) | STORY2GAME; Yu (neural story planning); StoryVerse (abstract acts + placeholders) | World as graph of nodes with binary/int attributes; actions gated by preconditions | STORY2GAME: 93–97% per-action compile for init, ~60% semantic success for runtime actions. StoryVerse: qualitative only. |
| **Beat objects** (state_change + per-character beliefs_intentions + next/prev ids) | NarrativeGenie | Partially-ordered DAG of beats with dependency edges | Human coherence 6.53/7 for adaptive variant; intra-prompt consistency p<0.001. |
| **Compressed memory tier** (lossy activation compression) | Compressive Transformers | Sub-symbolic three-tier memory (current/recent/compressed) | SOTA on PG-19/Enwik8/WT103; **rare-word modelling improves ~10×** — i.e., the payoff of long context is precisely the rare, long-range references (a character/object last seen 40k words ago). |

**Reading:** the strongest *detection* evidence is FACTTRACK (interval logic) and SCORE (categorical item state). The strongest *behavioral believability* evidence is Park. The strongest *character-fidelity* evidence is CHIRON + BOOKWORLD. Compressive Transformers is the only paper offering a principled answer to "what do you keep vs. drop at scale," and its answer (keep what attention actually uses; the win is rare long-range tokens) directly motivates a salience-gated store rather than uniform summarization.

---

## 2. Right granularity for tracking — and which failure each prevents

Track at multiple granularities; each catches a different documented error class:

- **Atomic facts** (FACTTRACK, FActScore): the finest useful unit. FActScore shows a single ChatGPT sentence carries ~4.4 atomic facts, 40% unsupported, and precision **degrades later in generation** — the exact profile of novel-length drift. Prevents: silent contradiction of established world facts. Cost: decomposition is FACTTRACK's acknowledged bottleneck (ambiguity, insufficiently-atomic splits).
- **Entities / items with typed state** (SCORE): coarser, cheaper, high-yield. Prevents: revived dead/lost objects, teleporting props. SCORE's ablation says this is the highest-ROI single mechanism.
- **Relationships** (Elson social networks; Zhao Conan taxonomy referenced): prevents implausible interaction structure. Elson's load-bearing finding for us: **narrative perspective (1st vs 3rd person), not setting, determines social-network topology** — a first-person novel should produce star-shaped networks; a consistency checker must be perspective-aware or it will flag correct structure as wrong.
- **Character knowledge boundaries — who knows what** (CoSER thought channel; Yu per-character memory "only what the character has seen"; Park non-omniscient environment subgraph): prevents information leakage / premature reveal. Yu shows this concretely: Agents' Room leaks future events because the full outline is visible; simulating chronologically (fabula) before rewriting in presentation order (syuzhet) fixes it. This is the granularity most systems skip and the one most relevant to mystery/suspense genres.
- **Emotional state** (Brahman 5-emotion arc; MLD-EA Plutchik-8; SCORE per-episode sentiment): prevents abrupt tonal shifts and flat affect. MLD-EA's ablation: **emotion features contribute more than action features** to detecting narrative logic gaps (−11 F1 vs −3 F1).
- **Object/character locations** (SCORE, Ammanabrolu next-to/has, BOOKWORLD discrete map, STORY2GAME grid): prevents spatial impossibilities and characters interacting across locations. BOOKWORLD enforces this hard (same-location precondition for interaction; travel consumes scenes).
- **Motivation / intent** (ATOMIC xIntent/xNeed; GLUCOSE dims 2; StoryVerse per-action motivation critic): prevents unmotivated action. StoryVerse's three-part critic explicitly re-prompts each character "is your motivation for this action established?"

**Rule of thumb from the evidence:** categorical entity-state (SCORE) is the cheapest big win; atomic time-aware facts (FACTTRACK) are the highest-recall contradiction catcher; epistemic + emotional layers are what distinguish literary quality and are under-served by current systems.

---

## 3. Character simulation as agents — value, cost, and when it beats character sheets

**What agent-simulation buys:**
- Emergent, believable behavior and relationship formation over time (Park: information diffusion 4%→52%, network density 0.167→0.74; d=8.16 believability over ablation).
- Source-faithful extension of existing fictional worlds (BOOKWORLD 75% win rate; worldview grounding is the biggest fidelity lever).
- Information asymmetry "for free": each agent's private thought/memory channel prevents leakage (CoSER, Yu). This is the strongest argument for simulation over sheets.
- Non-linear narrative without hallucination: Yu's fabula-first simulation then syuzhet-order rewrite beats both Dramatron and Agents' Room on all criteria precisely because chronological simulation grounds the rewrite.

**What it costs:**
- Money/latency: Park cost thousands of dollars for 25 agents × 2 days. StoryVerse flags per-act LLM-call latency. CoSER evaluation is "computationally expensive" (multi-agent sim + judging per instance).
- Control: fully-autonomous agents "struggle with herding cats when the narrative must contain certain content" (StoryVerse's own words). Requires a director/act layer (StoryVerse abstract acts, IBSEN/HAMLET director-actor, Yu director agent) to hit plot beats.
- Scale unknown: BOOKWORLD experiments average only ~4,230 words (2–4 scenes); Park ran 2 game-days. Neither demonstrates novel length.
- Personality drift: Park notes agents become overly cooperative/polite over time.

**When worth it vs. sheets:** Use **character sheets (CHIRON) as the always-on baseline** — cheap, validated, 32.6% hallucination-filtered, directly usable as generation constraints. Escalate to **agent simulation only for scenes where emergence or strict information-asymmetry is the point** (multi-character confrontations, mystery reveals, ensemble dynamics), then rewrite the simulation transcript into prose (BOOKWORLD/Yu pattern). Sheets are state; simulation is a scene-scoped process that reads and writes that state. Do not run 100k words of pure autonomous simulation — no evidence supports it and cost/control both fail.

---

## 4. Contradiction detection — numbers, what actually catches errors, prevention vs. post-hoc

**Pipelines and their numbers:**
- **FACTTRACK 4-step** (Decompose → Determine validity interval → Detect contradiction via interval overlap on both checkpoints → Update). Finetuned NLI (DeBERTa-v3-large) at threshold 0.2359: **precision 60%, recall 60%**. On ContraDoc document-level: **F1 57.32 vs 10.48** baseline; recall jumps **5.57%→62.81%**. The recall lift is the story — naive LLM contradiction-checking has near-zero recall.
- **SCORE** item-state: catches the specific "revived object" class deterministically via the monotonic state constraint; ablation shows dynamic tracking removal costs −37.1 item accuracy. Narrow but reliable.
- **MLD-EA** narrative-logic checker: F1 76.04 avg for gap-location; at k=−1 (complete story) P=93.44/R=100/F1=96.61. Adding action+emotion features adds ~14 F1. Emotion > action in contribution.
- **FActScore** atomic verification (retrieve→LM + nonparametric ensemble): **<2% error vs human**, best variant 0.4% ER. This is the template for "decompose into atomic claims, verify each against a knowledge source" — for us the knowledge source is the accumulated world-state, not Wikipedia.
- **Reasoning ceiling caveat (MuSR):** even GPT-4 hits only 80.4% on murder-mystery multi-step soft reasoning vs 94.1% human, and Object-Placement (spatial/temporal state tracking) only 60.9%. LLM-as-checker has real limits on exactly the state-tracking reasoning we need — so lean on structured symbolic checks (interval overlap, categorical monotonicity), not free-form LLM judgment.

**What actually catches errors:** structured, typed comparison (interval overlap, item-state monotonicity) catches far more than asking an LLM "is this consistent?" (which has ~5% recall per FACTTRACK/ContraDoc). Emotion features materially help gap detection (MLD-EA). Retrieval + atomic verification is the most accurate but most expensive (FActScore).

**Prevention vs. post-hoc correction:** the evidence favors **prevention**. Re3 (referenced) found its post-hoc Edit module for factual consistency gave *no measurable improvement*, concluding it's better to prevent inconsistencies during generation (via planning + reranking) than to fix them after. FACTTRACK is currently post-hoc/inline on outlines and lists "operate during generation (online)" as an open question. SCORE prevents by feeding retrieved state into generation. Practical stance: **inject relevant world-state into the generation prompt (prevention) AND run a cheap structured post-hoc scan (item-state + interval overlap) as a safety net**; reserve expensive atomic verification for high-stakes passages.

---

## 5. Cognitive grounding — what a generation-time salience model should index

**Zwaan's five situation-model dimensions** (empirically independent, R²=.55–.69 for how readers connect events): **time, space, protagonist, causality, intentionality.** Key implication: readers notice a discontinuity on *any* dimension, so a coherence model must track all five independently — most systems track only 1–2 (time+causality). Conversely, **deliberate discontinuity on some dimensions while holding others** is how you signal flashbacks (same protagonist, new time), reveals (same space, new protagonist), etc.

**Indexter** operationalizes this as a salience score for event e_v relative to current event e_c:

```
salience(e_v, e_c) = w_t·o_t + w_s·o_s + w_p·o_p + w_ca·o_ca + w_in·o_in   (weights sum to 1; default 0.2 each)
```

where o_x ∈ {0,1} is overlap on that dimension. Events sharing more dimensions with the current event are more salient; protagonist-involving events are more salient. Indexter maintains a memory hash-map keyed on the index-set, listing events that share it — a concrete, cheap retrieval structure.

**What a generation-time salience model should index (recommendation):**
- Per generated event/beat, compute and store the five Zwaan indices (time-frame id, location id, protagonist-involved bool, causal links to prior events, intention/goal-frame id).
- Use overlap-count as a **retrieval prior**: when generating scene N, surface prior events with highest salience overlap (cheaper and more cognitively grounded than pure embedding similarity, and complements Park's recency/importance/relevance).
- Use salience to decide **what to foreground vs. compress** — mirrors Compressive Transformers' finding that you should preserve what attention actually uses (here: high-salience, causally/intentionally-linked events) and compress the rest.
- **Enrich causality/intentionality with commonsense schemas:** GLUCOSE's 10 causal dimensions (event/emotion/location/possession/attribute × before/after) and ATOMIC's 9 relations (xIntent, xNeed, xEffect, xReact, oReact, etc.) give the vocabulary for *why* events connect, not just *that* they connect. GLUCOSE's before/after split maps cleanly onto FACTTRACK's pre-fact/post-fact — they're the same idea at different resolutions.

---

## 6. Concrete schemas worth stealing

**FACTTRACK atomic fact + world state**
```
Fact = { content: str, direction: pre|post, t_begin: float, t_end: float, embedding: vec }
WorldState = { pre_facts: [Fact], post_facts: [Fact] }
# contradiction iff intervals overlap on both checkpoints: l1 ≤ l2 ≤ r1 ≤ r2
# thresholds: NLI-update 0.8, NLI-contradiction 0.2359, contriever-filter 0.5, dedup 0.95
```

**SCORE item state (cheapest high-yield layer)**
```
ItemState = { item_id: str, state: active|lost|destroyed, episode: int }
# invariant: destroyed/lost ↛ active without explicit narrative cause
EpisodeSummary = { characters, actions A_c(t), item_interactions I_i(t), relationships, sentiment σ∈[0,1] }
```

**CHIRON character sheet (generate → validate)**
```
CharacterSheet = { Dialogue: [claim], PhysicalPersonality: [claim], Knowledge: [claim], Goals: [claim] }
# each claim carries an entailment label 1–5 vs source; keep only =5. ~1/3 of raw claims are false.
```

**BOOKWORLD worldview tuple + role agent** (best for genre/canon grounding)
```
Setting = { Term, Nature, Detail, Source_chapter }        # source enables timeline gating
RoleAgent = { static: {gender,age,appearance,personality}, dynamic: {goals,states,memories: STM+LTM} }
```

**Park memory object + retrieval** (best for runnable characters)
```
Memory = { text, created_at, last_accessed }   # types: observation|reflection|plan
score = recency(decay 0.995) + importance(1–10) + relevance(cosine)   # each min-max normed
# reflect when Σ recent importance > 150 (~2–3×/day)
```

**Zwaan/Indexter salience index** (retrieval prior + foregrounding)
```
EventIndex = { time_id, location_id, protagonist: bool, causal_links: [event_id], intention_frame: id }
salience(e_v, e_c) = Σ w_x · overlap_x   # 5 dims, weights sum to 1
```

**CoSER / Yu epistemic message** (prevents leakage)
```
Message = { speech: str, action: str, thought: str }   # thought is private → information asymmetry
CharacterMemory = only-events-the-character-witnessed   # not the global outline
```

**GLUCOSE causal dimensions** (causal vocabulary; maps to pre/post facts)
```
10 dims: [1 event-cause, 2 motivation/emotion, 3 location-enable, 4 possession-enable, 5 attr-enable]  # before X
         [6 event-effect, 7 emotion-caused, 8 location-change, 9 possession-change, 10 attr-change]     # after X
```

**STORY2GAME / StoryVerse precondition-effect action** (executable/verifiable state)
```
Action = { preconditions: {location, inventory, attribute checks}, effects: {move|set-attr|create|delete}, preceding_events: [id] }
AbstractAct = { narrative_goal, prerequisites (AND/OR), placeholders: {code_name: description} }  # placeholders carry state across acts
```

---

## Cross-cutting cautions for the build plan

- **Scale is unproven everywhere.** FACTTRACK ~2.5k-word outlines; SCORE 10–15 episodes; MLD-EA/Brahman/Qin/GLUCOSE/ATOMIC = 5-sentence ROCStories; BOOKWORLD ~4k words; Park 2 game-days. Treat every consistency result as validated at short length only. **De-risk 100k-word behavior first.**
- **LLM-as-consistency-judge has low recall** (FACTTRACK/ContraDoc ~5% naive) and hits a reasoning ceiling (MuSR: GPT-4 60.9% on spatial/temporal state tracking). Prefer structured symbolic checks; use LLM judgment for decomposition and nuance, not as the primary detector.
- **Automatic overlap metrics mislead on causal/counterfactual quality** (Qin: BLEU/ROUGE *anti-correlate* with counterfactual-reasoning quality). Don't use them to gate revision.
- **Perspective shapes everything** (Elson): first vs third person changes valid social structure — bake narrative perspective into the world-state/consistency layer as a first-class parameter.
- **Prevention > post-hoc** (Re3 null Edit result): inject state into prompts; keep post-hoc scans cheap and structured.

---

*Report file: `C:\Users\Q\code\metanovel\reports\build-synthesis\03-memory-worldstate.md`*
