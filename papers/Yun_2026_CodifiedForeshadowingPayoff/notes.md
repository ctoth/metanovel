# Codified Foreshadowing-Payoff Text Generation

**Authors:** Longfei Yun, Kun Zhou, Yupeng Hou, Letian Peng, Jingbo Shang
**Year:** 2026
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2601.07033
**Code:** https://github.com/LongfeiYun17/CFPG

## One-Sentence Summary
CFPG formalizes foreshadowing as executable Foreshadow-Trigger-Payoff (F-T-P) triples, maintains them as a codified finite-state pool during generation, and demonstrates that this explicit causal commitment tracking substantially improves payoff realization accuracy and narrative alignment over standard prompting.

## Problem Addressed
LLMs frequently fail to realize long-range narrative commitments -- they introduce foreshadowing setups but never pay them off, or trigger payoffs prematurely before causal prerequisites are met. Existing story generation frameworks focus on surface-level coherence (character consistency, stylistic alignment) rather than tracking whether narrative "causal debts" are actually resolved. No prior work provides an explicit, verifiable mechanism for encoding and enforcing foreshadowing-payoff relations during generation.

## Key Contributions
1. A novel framework (CFPG) that models narrative coherence as explicit causal commitment fulfillment using structured Foreshadow-Trigger-Payoff predicates
2. A dataset of 629 validated F-T-P pairs extracted from 148 BookSum books via a three-stage pipeline (candidate identification, payoff alignment verification, rubric-based filtering)
3. Experimental demonstration that CFPG achieves near-perfect Should-Payoff Rates (>0.96) and substantially improved narrative alignment across six backbone LLMs
4. A six-category error taxonomy for grounded payoff tracking failures
5. Mechanistic evidence via attention analysis showing CFPG creates focused "attention spikes" on foreshadowing anchors vs. diffuse baseline attention

## Methodology

### 3.1 Structured Representation: F-T-P Triples

Each narrative commitment is represented as a triple:
- **Foreshadow (F)**: Initial setup or narrative anomaly establishing a "causal debt" -- implies future explanation/resolution is required
- **Trigger (T)**: Specific narrative condition or prerequisite event that must occur for the latent foreshadow to become actionable
- **Payoff (P)**: Concluding event that logically fulfills and resolves the commitment introduced by F and activated by T

Key distinction: by explicitly modeling the **Trigger**, the framework distinguishes between:
- *Premature payoff* (spoiling suspense) -- payoff fires before trigger conditions met
- *Missing payoff* (logical inconsistency) -- foreshadow introduced but never resolved

### 3.2 Codified Foreshadow-Payoff Generation (CFPG)

#### Causal State and Foreshadow Pool
CFPG maintains a dynamic **Foreshadow Pool**:
$$\mathcal{C} = \{(F_i, T_i, P_i)\}_{i=1}^{n}$$

This pool is a global state representing all unfulfilled narrative commitments.

#### The Codified Loop: Select-Generate-Update

At each generation step $t$:

1. **Eligibility Selection via Codification**: For each pending commitment $f \in \mathcal{C}_t$, invoke `codify(X_t, f)` -- a logical gate evaluating whether current narrative context $X_t$ satisfies trigger $T$. Only foreshadows whose triggers are satisfied are promoted to active subset:
$$S_t = \{f \in \mathcal{C}_t \mid \text{codify}(X_t, f) = \text{True}\}$$

2. **Guided Continuation**: Generate next scene conditioned on both narrative prefix AND active payoff constraints:
$$y \sim p_\theta(y \mid X_t, S_t)$$

3. **State Transition and Grounding**: After generation:
   - Verification module identifies which commitments from $S_t$ were realized in text $y$
   - Resolved commitments removed from $\mathcal{C}_t$
   - New narrative setups in $y$ extracted and encoded as new F-T-P triples for $\mathcal{C}_{t+1}$

### 4. Dataset Construction (from BookSum)

Three-stage pipeline using BookSum abstractive summaries:

**Stage 1: Sentence-Level Candidate Identification** -- GPT-4.1 scans summaries to extract candidate F-P pairs, anchored to specific sentences $(s_{t_f}, s_{t_p})$

**Stage 2: Payoff Alignment Verification** -- Symbolic verification gate filters thematic echoes and non-causal associations. Verifier model checks whether the proposed resolution point constitutes genuine causal/narrative resolution vs. metaphorical/anticipatory/unsupported linkage

**Stage 3: Rubric-Based Filtering** -- Two independent verifier models evaluate on four dimensions:
1. **Setup Validity**: F introduces concrete narrative element (object, action, rule, decision) not fully explained at introduction
2. **Payoff Validity**: P provides new information that fulfills, resolves, or retroactively reinterprets F
3. **Temporal Separation**: F and P occur in distinct sentences separated by non-trivial narrative interval
4. **Foreshadow Justification**: F can reasonably be interpreted as deliberate narrative foreshadowing only in hindsight after observing P

Both verifiers must accept on all four criteria for inclusion.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Books in dataset | 148 | From BookSum corpus |
| Validated F-T-P pairs | 629 | After three-stage filtering |
| Avg. payoff distance | 20.9 sentences | Mean distance between setup and payoff |
| Median payoff distance | 13.0 sentences | |
| 75th percentile distance | 29.0 sentences | |
| 90th percentile distance | 45.0 sentences | |
| Max payoff distance | 230 sentences | |
| Object foreshadows | 48.2% | Most common type |
| Event foreshadows | 35.3% | Second most common |
| Speech-act foreshadows | 9.7% | |
| Rule foreshadows | 5.1% | |
| Symbol foreshadows | 1.7% | Rare; filtered by conservative pipeline |
| Avg. extraction confidence | 0.98 | |
| Annotation pair validity agreement | 0.87 | Between two annotators |
| Setup accuracy agreement | 0.95 | |
| Payoff accuracy agreement | 1.00 | Perfect agreement |
| Connection validity agreement | 0.88 | |
| Tolerance window for detection | +/-3 sentences | For Correct Detection Rate metric |

## Key Equations

Generation conditioned on active payoffs:
$$y \sim p_\theta(y \mid X_t, S_t)$$

Eligibility selection:
$$S_t = \{f \in \mathcal{C}_t \mid \text{codify}(X_t, f) = \text{True}\}$$

Where:
- $X_t$ = narrative prefix up to step $t$
- $S_t$ = eligible foreshadow subset at step $t$
- $\mathcal{C}_t$ = foreshadow pool (all pending commitments)
- $p_\theta$ = language model

## Implementation Details

### Evaluation Metrics for Grounded Payoff Tracking
- **Correct Detection Rate (Det. %)**: Proportion of narratives where model correctly identifies payoff occurrence within +/-3 sentence tolerance window
- **Early Triggers**: Count of payoff predictions BEFORE ground-truth payoff is observable (premature triggering)
- **Late Triggers**: Count of payoff predictions AFTER ground-truth payoff (delayed recognition)
- **Localization Error (Loc. Error)**: Absolute distance in sentences between predicted and actual payoff trigger point
- **Continuation Score (Cont. Score)**: Quality of payoff realization generation, using trajectory-based evaluator assessing narrative consistency, causal progression, and outcome alignment

### Baselines
1. **Foreshadow-Aware Prompting (FAP)**: Augments standard prompting with unresolved narrative commitments in natural language, but without executable trigger conditions or persistent state
2. **Foreshadow-Similarity Context Refresh (FSCR)**: Dynamically augments context window with earlier sentences selected by lexical similarity to the foreshadow, without explicit state tracking

### Backbone Models Tested
- GPT-4.1-mini
- Claude-Haiku-4.5
- Qwen2.5-3B, 7B, 14B (Instruct)
- Llama-3.1-8B (Instruct)

## Figures of Interest
- **Fig 1 (page 1):** Illustration of F-T-P decomposition using *The Hound of the Baskervilles* boot example -- boot disappearance (F), investigation reveals scent tracking need (T), boot used to train hound (P)
- **Fig 2 (page 2):** Architecture overview showing the codified loop with foreshadow pool, eligibility selection, conditional generation, and state update
- **Fig 3 (page 5):** Representative F-T-P triple from BookSum with foreshadow metadata (Status, Type, Gap, Logic)
- **Fig 4 (page 6):** Attention weight heatmaps comparing baseline (diffuse) vs CFPG (focused spike on setup tokens) during payoff generation
- **Fig 5 (page 7):** Decision dynamics showing CFPG's sharp activation transition at gold payoff boundary vs. baseline's gradual drift
- **Fig 6 (page 8):** Error distribution -- CFPG reduces Premature triggering by 31% compared to baseline prompting
- **Fig 7 (page 12):** Dataset statistics -- payoff distance distribution (heavy-tailed, median 13, mean 20.9) and foreshadow type distribution

## Results Summary

### Table 1: Oracle Timing (Should-Payoff Rate + Avg Score)
CFPG achieves near-ceiling Should-Payoff Rates (>0.96 across all models) and consistently higher Avg. Scores:
- GPT-4.1-mini: CFPG 0.911 vs Prompt 0.569
- Claude-Haiku-4.5: CFPG 0.940 vs Prompt 0.657
- Qwen2.5-3B: CFPG 0.781 vs Prompt 0.481
- Qwen2.5-7B: CFPG 0.797 vs Prompt 0.517
- Qwen2.5-14B: CFPG 0.898 vs Prompt 0.583
- Llama-3.1-8B: CFPG 0.802 vs Prompt 0.530

### Table 2: Grounded Payoff Tracking
CFPG consistently improves across all metrics on all backbones:
- GPT-4.1-mini: Det. 69.8% (+11.8 over best baseline), Loc. Error 5.76 (-3.09), Cont. Score 0.647 (+0.221)
- Llama-3.1-8B: Det. 27.3% (+1.5), Loc. Error 19.91 (-0.13), Cont. Score 0.226 (+0.044)
- Larger models benefit more from CFPG guidance

### Attention Analysis (Mechanistic Evidence)
- CFPG produces dense "attention spike" focused on foreshadowing anchors
- Baseline shows diffuse, sparse attention to distant setup
- Mean attention weight to setup region shows "pronounced surge" under CFPG
- Causal Saliency Gain relative to baseline is consistently higher throughout generation

### Sensing-Acting Gap
- Baseline models exhibit a gap: even when correctly identifying payoff window, Continuation Score remains low (0.453 for GPT-4.1-mini)
- CFPG bridges this gap with 43% improvement in trajectory alignment
- Confirms explicit state representation enables not just detection but realization

### Error Taxonomy (6 categories)
**Active Errors (False Triggers):**
1. **Premature Payoff Triggering**: Payoff decisions based on surface cues before concrete realization (most common: 194 prompt, 134 CFPG -- 31% reduction)
2. **Thematic or Event-Level Confusion**: Related motifs mistaken for true payoff (34 prompt, 26 CFPG)

**Passive Errors (State Breakdowns):**
3. **Deferred Not-Yet-Observable**: Model loses track of pending status during long gap (9 prompt, 10 CFPG)
4. **Narrative State Tracking Failure**: Causal commitments not consistently maintained over time (6 prompt, 4 CFPG)

**Reactive Errors (Detection Gaps):**
5. **Overly Conservative Triggering**: Delayed detection due to excessive evidence threshold (16 prompt, 13 CFPG)
6. **Indirect or Retrospective Payoff Linking Failure**: Implicit/retrospective payoffs not linked to original setup (7 prompt, 3 CFPG)

## Limitations
- Targets only explicit, textually grounded foreshadow-payoff relations; does not model highly abstract or purely symbolic narrative devices
- Experiments conducted on summary-level narratives (from BookSum), not full-length texts -- may not capture all stylistic or discourse-level phenomena
- Relies on automatically extracted F-T-P structures; extraction errors and omissions may limit coverage
- Foreshadow type distribution skewed toward objects (48.2%) and events (35.3%); symbolic foreshadowing underrepresented (1.7%)

## Testable Properties
- CFPG Should-Payoff Rate must be >= 0.96 when payoff timing is externally specified (oracle timing)
- CFPG must reduce Early Triggers count relative to standard prompting (demonstrates premature payoff suppression)
- Attention weight to setup region during payoff generation must be higher under CFPG than under baseline (measurable via attention extraction)
- F-T-P pool size must monotonically decrease as resolved commitments are removed (unless new foreshadows are introduced)
- Resolved commitments must not reappear in the foreshadow pool after removal
- Payoff generation must be conditioned on trigger satisfaction: if codify(X_t, f) = False, f must not influence generation

## Relevance to Project

This is a **highest-priority** paper for the metanovel project. It provides:

1. **The first formal representation of setup/payoff as executable predicates** -- directly implementable as a narrative constraint system in a multi-agent story generation framework
2. **A concrete data structure (foreshadow pool)** for tracking narrative commitments during generation, complementing SCORE's item-state tracking and FACTTRACK's pre-fact/post-fact intervals
3. **A generation loop pattern (Select-Generate-Update)** that can be integrated into any hierarchical planning or paragraph-by-paragraph generation system
4. **An error taxonomy** for diagnosing when and how narrative commitment tracking fails, useful for building editor/critic agents
5. **Mechanistic evidence** that explicit state tracking changes model attention patterns, providing theoretical grounding for why external narrative state helps
6. **A validated dataset** of F-T-P triples from BookSum that could be used for training or evaluating foreshadowing capabilities

The F-T-P triple structure maps naturally onto the metanovel framework:
- Planning agents can generate foreshadowing commitments as part of outline creation
- A dedicated "commitment tracker" agent can maintain the foreshadow pool
- The codify() function can be implemented as an LLM-based verification step
- Writer agents receive active payoff constraints as part of their generation context
- Editor agents can use the error taxonomy to diagnose narrative commitment failures

## Open Questions
- [ ] How does CFPG scale to novel-length texts where F-P distances could be thousands of sentences?
- [ ] Can the codify() function be made more efficient than full LLM evaluation at each step?
- [ ] How to handle symbolic/thematic foreshadowing (only 1.7% of dataset)?
- [ ] Integration with outline-level planning: should F-T-P triples be generated at outline stage or extracted from generated text?
- [ ] Relationship between F-T-P tracking and FACTTRACK's pre-fact/post-fact system -- can they be unified?

## Collection Cross-References

### Already in Collection
- **Bae_2024_CollectiveCritics** — cited as example of multi-agent collaboration that governs narrative progression via qualitative feedback rather than explicit causal conditions
- **Mostafazadeh_2016_StoryClozeROCStories** — cited as example of existing benchmarks that emphasize short-range coherence rather than long-range foreshadowing fulfillment
- **Rashkin_2020_PlotMachines** — cited as prior work on dynamic plot state tracking; CFPG extends PlotMachines' memory matrix concept to explicit causal commitment tracking via F-T-P triples
- **Pei_2024_SWAG** — cited as example of recent multi-agent/feedback-based story development
- **Venkatraman_2024_CollabStory** — cited as example of multi-agent collaboration approaches
- **Yang_2023_DOC** — cited as prior work on outline-based story generation that improves global coherence but does not explicitly track narrative commitment fulfillment
- **Wang_2024_DOME** — cited (as Wang et al. 2025) for dynamic hierarchical outlining with memory enhancement; CFPG's foreshadow pool complements DOME's temporal knowledge graph

### New Leads (Not Yet in Collection)
- Peng and Shang (2024) — "Quantifying and optimizing global faithfulness in persona-driven role-playing" (NeurIPS 37:27556-27583) — narrative entailment scheme used for evaluation in this paper
- Peng and Shang (2025) — "Codifying character logic in role-playing" (arXiv:2505.07705) — related codification approach for character behavior; potential unified framework with CFPG
- Kryscinski et al. (2021) — BookSum corpus — source data for F-T-P extraction

### Conceptual Links (not citation-based)
**Narrative state tracking:**
- **Lyu_2024_FACTTRACK** — Strong connection. Both decompose narrative events into structured state representations with temporal validity. FACTTRACK uses pre-facts/post-facts with validity intervals for contradiction detection; CFPG uses F-T-P triples with pending/resolved status for commitment tracking. These are complementary: FACTTRACK catches inconsistencies (contradictions), CFPG catches incompleteness (unfulfilled commitments). Could be unified into a single narrative state management system.
- **Yi_2025_SCORE** — Strong connection. Both maintain dynamic state tracking during sequential generation. SCORE tracks item states (physical objects, character attributes); CFPG tracks causal commitments (narrative debts). A combined system could track both "what is true" (SCORE) and "what must eventually happen" (CFPG).

**Suspense and information management:**
- **Xie_2024_SuspensefulStoriesPlanning** — Strong connection. Xie operationalizes suspense via clue planting and information revelation timing; CFPG formalizes exactly this mechanism as trigger-gated payoff activation. CFPG's codify() function is the formal version of Xie's "when to reveal" decision. The two approaches could be combined: Xie's adversarial failure generation for outline planning + CFPG's F-T-P tracking during generation.

**Narrative consistency evaluation:**
- **Ahuja_2025_FlawedFictions** — Moderate connection. FlawedFictions evaluates LLM ability to detect plot holes (continuity errors); CFPG provides a generation-side mechanism to prevent a specific class of plot holes (unfulfilled foreshadowing). FlawedFictions' finding that LLMs approach random-level detection on longer stories motivates CFPG's explicit tracking approach.

### Cited By (in Collection)
- (none found -- paper is from January 2026)

## Related Work Worth Reading
- Peng and Shang, 2024 -- "Quantifying and optimizing global faithfulness in persona-driven role-playing" (NeurIPS) -- narrative entailment evaluation scheme used in this paper
- Peng and Shang, 2025 -- "Codifying character logic in role-playing" (arXiv:2505.07705) -- related codification approach
- Kryscinski et al., 2021 -- BookSum corpus (source data for F-T-P extraction)
- Riedl and Young, 2010 -- Narrative planning: balancing plot and character (JAIR) -- foundational narrative planning
