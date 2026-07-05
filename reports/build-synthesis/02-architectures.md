# 02 — Architectures: Component-Level Evidence Synthesis

Date: 2026-07-04 (research agent synthesis; saved by lead session — subagent write was blocked)
Scope: 38 paper notes read: Yao'19, Fan'18/'19, Re3, DOC, DOME, Ex3, RecurrentGPT, CogWriter, Agents'Room, HoLLMwood, HAMLET, CritiCS, IBSEN, Dramatron, Gurung'25, CONCOCT, EIPE, WritingPath, SWAG, Goldfarb-Tarrant, Zhu-E2E, R², MoPS, GROVE, Xie-Suspense, Self-Refine, ChatDev, MetaGPT, AutoAgents, ASP, PlotMachines, Peng'18, MEGATRON-CNTRL, Tambwekar'19, Temp-LoRA.

## COMPONENT EVIDENCE TABLE (what earns its place vs. what doesn't)

| Component | Verdict | Ablation evidence |
|---|---|---|
| **Upfront plan/outline** | KEEP (strongest, universal) | Re3: remove Plan → coherence 60→46.7, relevance 63.7→50.7. DOC: remove detailed outliner → relevance 64.7→41.2 (and it drives interestingness). EIPE: 0-shot planner beats no-planner 76.7% vs 20.9%. Yao: planning beats no-planning on all human dims. |
| **Candidate generation + reranking** | KEEP (most critical single component in Re3) | Re3: remove Rewrite/reranking → coherence 60→42.3, relevance →42.7 (bigger drop than removing Plan). DOC controller: remove → leaf faithfulness 58.5→37.8. Goldfarb-Tarrant: 5-rescorer ensemble beats any single rescorer (rank acc 0.43 vs ≤0.37). |
| **External memory (short-term/state)** | KEEP (very high impact for long-form) | DOME: remove temporal-KG memory → conflict rate 0.56→4.52 (8× worse). RecurrentGPT: remove short-term memory → coherence 65→31 (collapse). |
| **Long-term retrieval memory (VectorDB)** | KEEP but marginal | RecurrentGPT: removing long-term memory slightly *raised* coherence but lowered interestingness. Contributes less than short-term. |
| **Entity/character tracking DB** | KEEP (modest, genre-dependent) | Ex3: remove entity extraction → modest degradation, larger in some genres. |
| **Role decomposition (specialist agents)** | KEEP (well-evidenced) | MetaGPT: each added role raises executability 1.0→2.0→2.5→4.0, revisions 10→2.5. ChatDev: removing roles is the single largest quality drop. Agents' Room: plan+write > write-only > plan-only; fine-tuned agents > zero-shot. HAMLET: removing Advancer control agent → completion 100%→68%. |
| **Critique-and-revise loop** | KEEP with guardrails | CritiCS beats DOC (creative 84 vs 57). HoLLMwood: R0→R1 huge gain. Self-Refine: ~+20% but diminishing after 1–2 iters. BUT: creativity peaks round 3–5 while coherence *degrades* after round 2–3 (CritiCS) → needs an evaluator to pick best round + a stop signal. |
| **Persona-assigned critics** | KEEP | CritiCS: persona critics win 59/49/56% vs non-persona 37/42/38%. |
| **Post-hoc consistency "Edit" (bolt-on fact dictionary)** | DROP | Re3: removing the Edit module made *no measurable difference* to story quality despite working in isolation. Prevention during generation > post-hoc correction. |
| **Source-grounded iterative refinement (HAR)** | KEEP (this is the Edit done right) | R²: remove HAR → Dict&Gram −38%, Consistency −10%. Difference from Re3-Edit: HAR locates hallucination, *retrieves source context*, refines in-loop — not a standalone attribute dictionary. |
| **FUDGE token-level control** | LEGACY (modern LLMs make it optional) | DOC: adding it raised leaf faithfulness 37.8→58.5, but 2–3× slower and high control strength kills creativity. Needed for OPT-175B/GPT-3 that couldn't follow outline instructions; a modern instruction-following LLM + structured prompt + reranking substitutes. |
| **Trained action/steering discriminator** | KEEP (cheap steering) | SWAG: trained AD beats random AD and beats end-to-end 54–77% win. |
| **Fine-tuning the planner** | KEEP if via RL; naive SFT is risky | Gurung: RL-trained plan > SFT > base; SFT alone produced repetitive text annotators disliked. Ex3: removing fine-tuning → big degradation. Zhu E2E: SFT *distillation* of a multi-call pipeline preserves quality (46.8 vs 45.8) at >10× speed. |
| **Pacing control (concreteness)** | KEEP (targeted) | CONCOCT vaguest-first expansion: pacing preference 38.5→61.5, also nudged coherence up. |
| **Parameter memory (Temp-LoRA)** | OPTIONAL (orthogonal) | 5–13% PPL reduction at 100K–600K tokens; layerable under any planner. Overkill if using long-context API models. |

## Q1 — What measurably improves long-form quality

Planning, candidate-reranking, and state memory are the three consistently load-bearing components (each shows large ablation drops). Role decomposition and critique loops help but with sharply diminishing returns. **What does NOT help: bolt-on post-hoc consistency correction (Re3's Edit).** The nuance: consistency work *does* pay off when it is source-grounded and in-loop (R²'s HAR), not a detached fact dictionary. Reranking during generation (preventing bad continuations) beats fixing them afterward.

## Q2 — Fixed-upfront vs dynamic/interleaved outline

Length-dependent. On short stories, fixed/static planning wins (Yao: static 50% vs dynamic 30%). On long-form, dynamic/interleaved wins: DOME's dynamic hierarchical outline beats DOC's fixed outline (conflict rate 0.56 vs 0.65 + all human metrics); RecurrentGPT's step-wise dynamic planning beats both Re3 and DOC; MEGATRON found dynamic keyword+knowledge planning beats static (pre-planned knowledge was as useless as no knowledge). **Recommendation: fix the high-level skeleton (acts/Campbell stages), expand detailed outline one stage at a time conditioned on what's already written.** This is the DOME pattern.

## Q3 — Multi-agent decomposition & coordination that actually worked

Evidenced decompositions: MetaGPT's SOP roles (per-role executability ablation), Agents' Room's planning-agents (conflict/character/setting/plot) + writing-agents (Freytag stages), HoLLMwood's Writer/Editor/Actor (role-play ablation improves all dims, esp. interestingness), director-actor (IBSEN objective-completion F1 0.77; HAMLET). Coordination mechanisms proven to work:
- **Shared scratchpad + deterministic orchestrator** (Agents' Room) — simplest, worked.
- **Structured artifacts + publish-subscribe, not free chat** (MetaGPT) — explicitly reduces cascading hallucination; each agent emits a structured document, only the writer emits prose.
- **Dual-agent-per-subtask chat chain** (ChatDev) — deliberately 2 agents/subtask + `<CONCLUSION>` stop token; avoids group-consensus problems.
- **Director-actor with instruction-not-script** (IBSEN) — director gives synopsis+keywords but withholds the actual line to preserve actor autonomy; removing director instructions or first-person monologue both degrade long-term coherence.
- **Critic panel + leader + evaluator** (CritiCS) — leader is essential (prevents contradictory edits); evaluator essential (picks best round before coherence decays).

"Vibes" warning: role decomposition only helps when roles produce distinct structured outputs; AutoAgents notes generated agents differ mainly by prompt, and gains were small (+1–3% per component). Open-weight models fail structured-format-following at long context (HoLLMwood: Llama-2 38–85% failure).

## Q4 — Critique-revise: when it helps vs degrades

Helps most on the FIRST 1–2 iterations (Self-Refine: biggest gain y0→y1, diminishing after; HoLLMwood: R0→R1 huge, R1→R2 marginal). Degrades via regression-to-mean/incoherence when run too long (CritiCS: coherence declines after round 2–3 even as creativity rises). Self-Refine's failure analysis: 61% of failures = feedback suggests the wrong fix, 33% = mislocates the error — **feedback quality is the bottleneck, and the critic must be ≥ as capable as the writer** (weak models can't self-refine). Stop conditions used: fixed max iterations (Self-Refine=4, HoLLMwood=2, R²-HAR=4 optimal, then declines), explicit stop token ("None" in HoLLMwood, `<CONCLUSION>` in ChatDev), and best-of-rounds selection by an evaluator (CritiCS). **Recommendation: cap at 2–3 rounds, require actionable+specific+multi-aspect feedback, keep an evaluator to select the best revision rather than the last.**

## Q5 — Control mechanisms & modern equivalents

Legacy (needed for weak base models): FUDGE token-level discriminator (DOC), reward-shaping with verb clustering (Tambwekar: clustering critical, 93% vs 20% goal-hit), keyword+ConceptNet control (MEGATRON: controllability scales with model size 77.5%→91.5%). Modern LLM-era equivalents that do the same job more cheaply: (1) structured drafting prompt with selected context (Re3/DOC prompt template: premise + character sheets + far/near summaries + next-outline-item as future context); (2) candidate generation + trained coherence/relevance reranker (Re3) or a trained action discriminator (SWAG); (3) source-grounded self-refinement (R² HAR) for faithfulness; (4) dynamic knowledge/state retrieval per step (MEGATRON's dynamic > static finding, DOME's KG retrieval). The through-line: with instruction-following LLMs you move control from token-logits to prompt-structure + reranking + retrieval.

## Q6 — Concrete design values worth stealing

- **Outline depth**: 3 levels for ~3500w (DOC, branching 2–3, almost never >3); 2 levels (4 top-level × 3–4 sub) for plots (Zhu E2E, HoLLMwood).
- **Candidate counts**: generate 10 event candidates → filter → rerank (DOC); 4–8 continuations reranked per passage (Re3); 3 candidate plans/step (RecurrentGPT).
- **Characters**: 3–6 total (HoLLMwood, Zhu); ≤5 per outline item, ~10 initial (DOC).
- **Short-term memory**: 10–20 sentences, <500 words, LLM-rewritten each step (RecurrentGPT).
- **Memory format**: temporal-KG quadruple ⟨subject, action, object, chapter_index⟩ + entity-retrieval then LLM relevance filter 1–5 (DOME); cos-sim filter 0.75, M=3 detailed outlines per rough stage, temp 0.5.
- **Chapter-plan context bundle** (Gurung, tested): global sketch + previous-chapters summary + top-3 character sheets + previous chapter raw text + next-chapter synopsis (~7% of chapter length).
- **Critic config**: 3 plan critics / 2 text critics / 3 rounds (CritiCS); n=1 preceding chapter as context, max 2 feedback rounds (HoLLMwood).
- **Refinement**: Self-Refine max 4 (gains gone by 2); R²-HAR 4 rounds, BFT graph traversal beats DFS/chapter-order.
- **Suspense planning**: P=3 action→failure→reason pairs + 1 success chapter, foreperiod clue-planting (Xie: 84.9% suspense pref).
- **Pacing**: 12 expansions (short) / 25 (long), reject child if cos-sim to parent >0.9 (CONCOCT).
- **RL plan training**: GRPO, 16 samples/prompt, low KL 1e-6, VR-CLI perplexity-improvement reward (Gurung).
- **Distillation**: multi-call pipeline → ~13k synthetic plots → SFT → per-aspect reward models → RLHF gives >10× speed at parity (Zhu).
- **Temp-LoRA** (if used): chunk Δ=1024, rank 64 (robust 16–256), 2 epochs, lr 5e-5.

## TOP 5 ARCHITECTURE CONCLUSIONS

1. **Three components are load-bearing; build these first: (a) hierarchical planning, (b) candidate-generation + reranking during writing, (c) state memory.** Every ablation that removed one of these caused large quality drops. Reranking was Re3's single most critical module.
2. **Prevent, don't post-correct.** Re3's standalone consistency-Edit module was measurably useless; the same effort pays off only when refinement is source-grounded and in-loop (R²'s HAR). Put consistency effort into memory + reranking at generation time.
3. **For 60k–120k words, use dynamic hierarchical outlining, not a frozen upfront outline.** Fix the skeleton (Campbell/Freytag stages), expand each stage's detailed outline conditioned on prose already written, backed by an external memory store (temporal-KG or entity DB). This is the DOME/RecurrentGPT pattern; it beats DOC's fixed outline on long-form.
4. **Multi-agent decomposition helps only with structured artifact hand-offs and bounded critique.** Use MetaGPT-style structured documents + publish-subscribe (not free-form agent chat), dual-agent-per-subtask, a director-that-instructs-without-dictating, and cap critique at 2–3 rounds with an evaluator selecting the best revision (critique degrades coherence past ~round 3).
5. **Control has moved from token-logits to prompt-structure + reranking + retrieval.** Skip FUDGE/reward-shaping (artifacts of weak base models); rely on a strong instruction-following LLM with a rich structured drafting prompt, a lightweight reranker or action discriminator for steering, and dynamic per-step retrieval of world/character state. RL (GRPO/VR-CLI) is the proven way to improve the *planner* specifically; naive SFT of prose tends to produce repetition.
