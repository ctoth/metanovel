# FACTTRACK: Time-Aware World State Tracking in Story Outlines

**Authors:** Zhiheng Lyu, Kevin Yang, Lingpeng Kong, Daniel Klein
**Year:** 2024
**Venue:** arXiv preprint (cs.CL), arXiv:2407.16347v2
**DOI/URL:** https://arxiv.org/abs/2407.16347
**Code:** https://github.com/cogito233/fact-track

## One-Sentence Summary

FACTTRACK provides a four-step pipeline for decomposing narrative events into directional atomic facts with time-aware validity intervals, maintaining a world state data structure that detects factual contradictions and plot redundancy in hierarchical story outlines.

## Problem Addressed

LLM-generated long-form text, especially hierarchical story outlines, suffers from two key problems: **factual inconsistency** (contradictory facts between events, e.g., a character using a laptop at work after forgetting it at home) and **plot redundancy** (semantically equivalent events repeated as if distinct). Existing approaches lack a mechanism to track how facts change over time in a narrative timeline, leading to false contradiction flags when facts legitimately evolve (e.g., a character's location changes between scenes).

## Key Contributions

- A method for decomposing narrative events into **directional atomic facts** (pre-facts and post-facts) that capture state transitions
- **Time-aware validity intervals** for each fact on a narrative timeline, distinguishing legitimate state changes from actual contradictions
- A four-step pipeline (Decompose Events, Determine Validity Interval, Detect Contradictions, Update World State) that maintains a growing world state data structure
- A finetuned NLI model for narrative contradiction detection that gives continuous contradiction scores
- Demonstration that FACTTRACK with LLaMA2-7B-Chat substantially outperforms baselines and achieves performance comparable to GPT-4, while FACTTRACK on GPT-4 significantly surpasses all baselines
- Extension to document-level contradiction detection on ContraDoc dataset (F1=57.32% vs baseline 10.48%)
- Outline enhancement strategies using detected contradictions to rewrite events

## Methodology

### Core Concepts

**Directional Atomic Facts**: Events are decomposed into pre-facts (conditions that hold before the event but change as a result of it) and post-facts (conditions that emerge after the event). Static facts are treated as a pre-fact + post-fact amalgamation and simplified to just the two categories.

**World State**: The maximum set of non-contradicting facts at any given moment in narrative time. Maintained as two lists: all pre-facts and all post-facts. Each atomic fact stores: content $s_i$, start time $t_{i,begin}$, and end time $t_{i,end}$.

**Event Time Interval**: Each event occupies a continuous segment $[l, r]$ on a $[0, 1]$ normalized timeline.

### Four-Step Pipeline (Figure 5)

1. **Decompose Events**: Break a new event into pre-facts, post-facts, and static facts using zero-shot LLM prompting (Table 4). Parse output for structure.

2. **Determine Validity Interval**: For each atomic fact, scan the world state to find where its validity starts/ends. Pre-facts default to $(-\inf, l]$; post-facts default to $[r, \inf)$. The interval is tightened by finding the first contradicting fact in the world state (scanning from event boundary outward).

3. **Detect Contradictions**: Retrieve all facts overlapping with the current fact's validity interval and check for contradictions. Only flag when overlap occurs on **both checkpoints** (forward and backward boundaries) to maximize confidence.

4. **Update World State**: If no contradiction, add the fact and update validity intervals of existing facts. If contradiction detected, output contradiction details and rewrite the event.

### Contradiction Recognition

Uses a finetuned NLI model (DeBERTa-v3-large-mnli-fever-anli-ling-wanli from HuggingFace) adapted to the narrative domain using GPT-4-annotated data. Produces a continuous contradiction score from 0 to 1. Different thresholds for update condition (less harmful to miss) vs contradiction condition (more harmful to miss).

### Retrieval Filtering

Uses Contriever embeddings to filter irrelevant fact pairs before NLI scoring, reducing computational cost.

## Key Equations

### Event Time Interval Subdivision (Eq. 1-2)

For an event with interval $[l, r]$ split into $k$ subevents:

$$l_i = l + (i-1) \cdot \frac{r - l}{k} \tag{1}$$

$$r_i = l + i \cdot \frac{r - l}{k} \tag{2}$$

Where: $l_i$, $r_i$ are the left and right boundaries of subvent $i$, $k$ is the number of subevents, $[l, r]$ is the parent event interval.

### Epsilon-Padded Time Intervals (Appendix B.2)

To distinguish boundaries between different events, a tiny epsilon padding is added:

$$\epsilon = 10^{-6}$$

$$l_i = l + (i-1) \cdot \frac{r - l - (k+1) \cdot \epsilon}{k} + \epsilon \cdot i$$

$$r_i = l + i \cdot \frac{r - l}{k} + \epsilon \cdot i$$

### Contradiction Condition (Eq. 3)

Two facts are flagged as contradictory only when their validity intervals overlap on both checkpoints:

$$l_1 \leq l_2 \leq r_1 \leq r_2 \tag{3}$$

Where: $(l_1, r_1)$ is the pre-fact interval from the earlier event, $(l_2, r_2)$ is the post-fact interval from the later event.

### Validity Interval Update Logic

For a post-fact with interval $[l, r)$, retrieve all existing facts $[L, R)$ satisfying $L \leq l \leq R \leq r$. If the two facts contradict, update $[L, R)$ to $[L, l)$. Then add the new fact $[l, r)$ to the world state.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Outline depth | - | levels | 3 | - | Hierarchical outline tree depth |
| Branching factor | - | sub-events/event | 3 | - | Number of sub-events per parent event |
| Total events per outline | - | count | 39 | - | 3+9+27 = 39 events at depth 3 |
| Number of outlines | - | count | 90 | - | For evaluation; 90 premises from WritingPrompts |
| Outline length | - | tokens | ~4800 | - | Average tokens per outline |
| Words per outline | - | words | 2490.5 +/- 594.6 | - | Average word count |
| Sentences per outline | - | sentences | 85.68 +/- 21.49 | - | Average sentence count |
| Epsilon padding | $\epsilon$ | - | $10^{-6}$ | - | Gap between event boundaries on timeline |
| NLI threshold (update) | - | score | 0.8 | - | $NLI\_Score > 0.8$ for Same(p, P) condition |
| NLI threshold (contradiction) | - | score | 0.2359 | - | $NLI\_Score > 0.2359$ for Contradict(p, P) |
| Contriever filter (Same) | - | sim score | 0.95 | - | $sim_{contriever}(p, P) > 0.95$ for dropping identical facts |
| Contriever filter (Filter) | - | sim score | 0.5 | - | $sim_{contriever}(p, P) > 0.5$ for retrieval filtering |
| NLI positive rate | - | % | 2.98% | - | Estimated positive rate across all fact pairs |
| Top-N for downsampling | - | count | 300 or 500 | - | Number of top detections selected for evaluation |
| Rewrite sampling (strategy 1) | - | count | 5 | - | Rewrite event until rewrite time exhausted |
| Rewrite max sampling (strategy 2) | - | count | 10 | - | Resample event up to 10 times then rewrite whole outline |
| NLI finetuning data size | - | pairs | 18,702 | - | GPT-4 annotated fact pairs for finetuning NLI |
| NLI training set | - | pairs | 856,748 | - | Total fact pairs from 60 outlines |

## Implementation Details

### Data Structure

- **World state** is a list of all fact entries: $W = [\forall i, (p_i, l_i, r_i)]$ where $p_i$ is fact content, $l_i$ is start time, $r_i$ is end time
- Facts stored with their Contriever embeddings for retrieval
- Two separate lists for pre-facts and post-facts

### Core Functions

- **Same(p, P)**: Checks if two facts are identical (Contriever similarity > 0.95)
- **Filter(p, P)**: Retrieval filter for relevant fact pairs (Contriever similarity > 0.5)
- **Contradict(p, P)**: NLI model predicts contradiction score
- **isOverlap(l, r, L, R)**: Checks temporal overlap condition $l \leq L \leq r \leq R$

### NLI Model Finetuning

- Base model: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`
- Generated 60 outlines from WritingPrompts, extracted 856,748 fact pairs
- Selected 5k most confident contradictions from unfinetuned NLI + 2k from finetuned NLI + 3k random
- GPT-4 annotated the 18,702 pairs (after dedup)
- Finetuned NLI achieves percentile threshold of 3% for flagging contradictions ($NLI\_Score \geq 0.2359$), precision=60%, recall=60%

### Algorithms (Appendix B.3)

**Algorithm 1** - Determine validity interval for a pre-fact:
- Input: world state $W$, pre-fact $P$, init time $T$
- Sort world state by $r_i$ descending
- Scan pre-facts in world state from right to left (most recent first)
- If Same(p, P): set left boundary $L = r$, break
- If Filter(p, P) AND Contradict(p, P): set left boundary $L = r$, break
- Output: validity interval $(L, R)$

**Algorithm 2** - Verify whether current fact contradicts world state:
- Input: world state $W$, pre-fact $P$, validity interval $(L, R)$
- For each post-fact in world state: if isOverlap AND Filter AND Contradict, flag = True
- Output: boolean contradiction flag

**Algorithm 3** - Update world state for a pre-fact:
- Input: world state $W$, pre-fact $P$, validity interval $(L, R)$
- Sort world state by $l_i$ ascending
- For pre-facts earlier than current: if Same, set $L = r$; if Filter AND Contradict, set $l = R$ (update other fact's boundary)
- Add current fact to world state

### Outline Generation

- Uses DOC-style detailed outliner (Yang et al., 2022a) with modifications:
  - Added "begin event" and "end event" sections for richer context
  - Set "partial outline" (prompt context) to always be the content's direct parent (constant text window)
  - depth=3, branching_factor=3
- Generated using LLaMA2-7B-Chat (Touvron et al., 2023)
- 100 premises from WritingPrompts dataset (Fan et al., 2018), 90 used for evaluation

## Figures of Interest

- **Fig 1 (page 0):** Two problem types: factual inconsistency (laptop example) and plot redundancy (monster-slaying example)
- **Fig 2 (page 3):** Decomposition of an event into pre-facts and post-facts, showing world state update
- **Fig 3 (page 3):** Timeline of narration showing how events are recursively split into sub-events with non-overlapping intervals
- **Fig 4 (page 4):** Five possible overlap situations for pre-fact/post-fact validity intervals; only "overlap on both checkpoints" triggers contradiction flag
- **Fig 5 (page 5):** Complete FACTTRACK pipeline diagram showing all four steps and data flow
- **Fig 6 (page 14):** Outline shown in human annotation interface (Potato framework)
- **Fig 7 (page 14):** Question bank format for human annotation

## Results Summary

### Main Results (Table 1)

| Method | Pairwise Score | Context Score |
|--------|---------------|---------------|
| Full Outline Detection (GPT-4) | 2.355 +/- 0.163 | 2.859 +/- 0.149 |
| FACTTRACK (LLaMA2-7B-Chat, top 300) | 2.393 +/- 0.164 | 2.777 +/- 0.146 |
| **FACTTRACK (GPT-4, top 300)** | **2.599 +/- 0.148** | **3.133 +/- 0.123** |
| Pairwise Detection (LLaMA2-7B-Chat) | 1.452 +/- 0.080 | 1.64 +/- 0.088 |
| Full Outline Detection (GPT-3.5-Turbo) | 1.556 +/- 0.068 | 1.902 +/- 0.078 |
| FACTTRACK (LLaMA2-7B-Chat, random 500) | 1.836 +/- 0.092 | 2.046 +/- 0.092 |

Scores 1-5, higher = better contradiction detection. GPT-4 annotates contradiction quality.

### Ablation Results (Table 2)

| Method | Pairwise Score | Context Score |
|--------|---------------|---------------|
| CoT (without decompose events) | 2.355 | 2.859 |
| FACTTRACK | **2.599** | **3.133** |
| FACTTRACK (without track facts) | 2.380 | 2.364 |
| FACTTRACK (with NLI Model, default) | 1.836 | 2.046 |
| FACTTRACK (few-shot GPT4) | 2.212 | 2.216 |

Both Decompose Events and Track Facts are critical. Detect Contradictions can be improved by few-shot LLM variants.

### ContraDoc Results (Table 3)

| Method | Precision | Recall | F1 |
|--------|-----------|--------|-----|
| GPT4o-mini baseline | 89.29% | 5.57% | 10.48% |
| FACTTRACK | 52.71% | 62.81% | **57.32%** |

FACTTRACK dramatically improves recall on document-level contradiction detection.

### Contradiction Statistics (Table 13)

- FACTTRACK LLaMA2-7B: 4559 total contradictions detected, 7% positive rate, ~50.66 avg contradictions per outline
- FACTTRACK GPT-4: 8883 total contradictions detected, 14% positive rate, ~98.7 avg contradictions per outline
- Cross-layer contradictions (Layer 1<->3) most common (both systems)

## Limitations

- **Event decomposition is a bottleneck**: language ambiguity leads to misunderstandings before decomposition; insufficiently atomic decompositions occur
- **Binary contradiction detection only**: does not address more complex partial contradictions
- **Context window limits**: evaluation restricted to outlines of ~2000-3000 words (4800 tokens); not tested on substantially longer outlines
- **No gold standard labels**: used GPT-4 as proxy annotator (human annotation proved infeasible - too noisy, expensive, and annotators struggled with the task)
- **English only**: designed for English, though translatable in principle
- **Near-linear cost growth**: computational cost scales near-linearly with outline size, but not tested on very long outlines
- **Hyperparameter tuning**: thresholds for contriever filtering, NLI scores set manually rather than through rigorous validation
- **Failure modes** (Appendix G): (1) Decomposition not atomic enough, (2) Contradiction detection mistakes, (3) Facts not updated properly on timeline

## Testable Properties

- **Validity intervals must not overlap for same-direction facts within the same event**: For any two pre-facts from the same event, their validity intervals should be non-overlapping (likewise for post-facts)
- **Contradiction is only flagged when overlap on both checkpoints**: $l_1 \leq l_2 \leq r_1 \leq r_2$ must hold
- **Event time intervals partition [0,1]**: The top-level events and all recursive subdivisions must tile [0,1] with non-overlapping, adjacent intervals
- **World state consistency**: At any point on the timeline, no two facts in the world state should contradict each other (after update operations)
- **Monotonic growth of world state**: Each new event can only add facts (and possibly tighten existing intervals), never remove facts entirely
- **Epsilon separation**: Adjacent event boundaries must differ by at least $\epsilon = 10^{-6}$
- **Update preserves earlier fact content**: The Update World State step only modifies interval boundaries, never the textual content of existing facts
- **NLI score range**: Contradiction scores are in [0, 1]
- **Filter threshold ordering**: Update threshold (0.8) > Contradiction threshold (0.2359), reflecting asymmetric cost of false negatives

## Relevance to Project

FACTTRACK is **highly relevant** to the metanovel project's narrative planning and consistency maintenance goals:

1. **Outline-level consistency checking**: FACTTRACK operates directly on hierarchical story outlines, which is the exact structure used in multi-agent story generation systems. It can serve as a post-generation consistency checker or as an inline validator during outline expansion.

2. **World state tracking architecture**: The pre-fact/post-fact decomposition with validity intervals provides a concrete data structure for maintaining narrative world state across chapters and scenes, directly applicable to long-form generation.

3. **Contradiction detection as a service**: The pipeline can be integrated as a verification step in any plan-then-write architecture, catching inconsistencies before they propagate to downstream text generation.

4. **Complementary to existing papers**: Directly complements SCORE (Yi_2025_SCORE) which also tracks item states for consistency, and DOME (Wang_2024_DOME) which uses temporal knowledge graphs for similar purposes.

## Open Questions

- [ ] How well does FACTTRACK scale to novel-length outlines (100+ events)?
- [ ] Can the NLI model be replaced with a more capable model (e.g., fine-tuned on larger datasets)?
- [ ] How to handle partial contradictions and nuanced consistency issues beyond binary detection?
- [ ] Can FACTTRACK operate during generation (online mode) rather than only post-hoc?
- [ ] What is the interaction between FACTTRACK and character-specific state tracking?
- [ ] How does the approach handle unreliable narrators or intentional contradictions in fiction?

## Related Work Worth Reading

- Yang et al., 2022a. "Doc: Improving long story coherence with detailed outline control." - The outliner architecture that FACTTRACK builds upon
- Yang et al., 2022b. "Re3: Generating longer stories with recursive reprompting and revision." - Baseline comparison
- Min et al., 2023. (Fact decomposition for fine-grained fact-checking) - Foundation for atomic fact approach
- Zhang and Choi, 2023. "Mitigating temporal misalignment by discarding outdated facts." - Related time-aware approach
- Li et al., 2023. ContraDoc dataset for document-level contradictions
- Allen, 1983. "Maintaining knowledge about temporal intervals." - Foundational interval algebra work
- Zhou et al., 2023. RecurrentGPT - Cited baseline for long-form generation
- Wang et al., 2023. CONCOCT - Related outline quality work

## Collection Cross-References

### Already in Collection
- **Wang_2023_CONCOCT** - cited as related outline improvement work (concreteness-based pacing)
- **Zhou_2023_RecurrentGPT** - cited as baseline for long-form generation
- **Yi_2025_SCORE** - complementary approach using item state tracking for episode consistency
- **Wang_2024_DOME** - complementary approach using temporal knowledge graphs for contextual conflict reduction
- **Ahuja_2025_FlawedFictions** - related work on detecting plot holes/continuity errors in stories
- **Wang_2023_EIPEText** - related hierarchical planning with QA-based evaluation
- **Yang_2023_RLCD** - cited; RLCD used for story outline alignment training
- **Zhu_2023_E2EStoryPlotGenerator** - uses DOC-style outlining that FACTTRACK builds upon

### New Leads (Not Yet in Collection)
- Min et al. (2023) - "FActScore: Fine-grained atomic evaluation of factual precision" - Foundation for atomic fact decomposition
- Fan et al. (2018) - WritingPrompts dataset used for evaluation
- Izacard et al. (2021) - Contriever retrieval model used for fact filtering
- Li et al. (2023) - ContraDoc dataset for document-level contradiction detection
- Dhingra et al. (2022) - Time-aware language models

### Supersedes or Recontextualizes
- None directly. FACTTRACK is complementary to existing collection papers rather than superseding them.
