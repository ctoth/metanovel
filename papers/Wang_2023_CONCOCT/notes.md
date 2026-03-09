# Improving Pacing in Long-Form Story Planning

**Authors:** Yichen Wang, Kevin Yang, Xiaoming Liu, Dan Klein
**Year:** 2023
**Venue:** EMNLP 2023 (Findings)
**DOI/URL:** https://arxiv.org/abs/2311.04459

## One-Sentence Summary
CONCOCT provides a concreteness evaluator and vaguest-first expansion algorithm for controlling pacing uniformity in hierarchical story outlines, directly applicable to any outline-based story generation pipeline.

## Problem Addressed
LLM-generated story outlines suffer from inconsistent pacing: some parts are overly vague (glossing over important events) while others are overly detailed (dwelling on insignificant events). Standard breadth-first hierarchical expansion does not address this because expanding all nodes to the same depth does not guarantee uniform concreteness. Poor outline pacing translates directly to poor story pacing.

## Key Contributions
- A **concreteness evaluator** (M): a trained RoBERTa-Large classifier that judges which of two text passages is more concrete (lower-level-detailed), operating at the sentence/passage level rather than word level
- **GPT-BOOKSUM**: a large dataset of passage summaries at varying granularity levels (chapter-level and paragraph-level) drawn from Project Gutenberg via BookSum, summarized uniformly by ChatGPT
- A **vaguest-first expansion procedure** that uses M to select which outline leaf to expand next, prioritizing the vaguest nodes
- A **concreteness filter** that uses M to reject generated child nodes that are not sufficiently more concrete than their parent
- A **dynamic threshold scheduler** (T) that decreases over time to balance efficiency vs. quality of expansions

## Methodology

### Concreteness Evaluator (M)
- **Architecture**: RoBERTa-Large with a classification head
- **Input format**: `"t0 </s> t1"` where t0 and t1 are two text passages separated by a separator token
- **Output**: Probability that t1 is more concrete than t0
- **Training data**: GPT-BOOKSUM pairs. Chapter-level summaries paired with paragraph-level summaries of matching topic and similar length via Contriever embeddings
- **Label scheme**: 0 = first-is-more-concrete, 1 = second-is-more-concrete, 0.5 = same-level pairs (empirically beneficial)
- **Dynamic pairing**: 1000 new pairs sampled per epoch; no pair or individual passage repeated within an epoch

### Outline Expansion (Vaguest-First)
1. Model the hierarchical outline as a tree rooted at the story premise
2. At each expansion step, compute for each leaf $n_i$ its average concreteness relative to all other leaves:
   $$\mathbb{M}_{avg}(n_i; \mathcal{L} \setminus \{n_i\}) = \frac{1}{|\mathcal{L}|-1} \sum_{l \in \mathcal{L} \setminus \{n_i\}} \mathbb{M}(l, n_i)$$
3. Select the leaf $n_v$ with minimal $\mathbb{M}_{avg}$ (i.e., the vaguest leaf)
4. Generate 2+ candidate children $c_1 \ldots c_m$ under $n_v$ using ChatGPT, prompted with $n_v$'s ancestors and sibling children as context
5. Filter each candidate child $c_j$ using two criteria:
   - $c_j$ must not be overly similar to $n_v$: neither should contain the other, and cosine similarity (Contriever) should not exceed 0.9
   - $c_j$ must be more concrete than the parent: $\mathbb{M}_{avg}(c_j; \mathcal{L} \setminus \{n_v\}) - \mathbb{M}_{avg}(n_v; \mathcal{L} \setminus \{n_v\})$ must exceed threshold $T$
6. If a child fails, regenerate it; if too many failures, restart the expansion of $n_v$ with increased ChatGPT temperature; if still failing, skip to next-vaguest leaf

### Concreteness Threshold Schedule
$$T = \text{Min}(0.001 * E, \frac{\mathbb{M}_{avg}(n_v; 0.5 - \mathcal{L} \setminus \{n_v\})}{2})$$
Where $E$ is the remaining number of expansion steps. $T$ decreases over time (as $E$ decreases), being more lenient in later stages when the outline is already fairly concrete.

### Downstream Story Generation
- Uses the DOC system (Yang et al., 2022a) modified to use ChatGPT (gpt-3.5-turbo-16k)
- Simplification: generates fixed-length passages (~75 words) per outline item rather than variable-length
- Expands 5 outline items at a time via rolling window

## Key Equations

$$\mathbb{M}_{avg}(n_i; \mathcal{L} \setminus \{n_i\}) = \frac{1}{|\mathcal{L}|-1} \sum_{l \in \mathcal{L} \setminus \{n_i\}} \mathbb{M}(l, n_i)$$
Where: $\mathbb{M}(l, n_i)$ = probability that $n_i$ is more concrete than $l$ according to the concreteness evaluator; $\mathcal{L}$ = set of current leaf nodes.

$$T = \text{Min}(0.001 * E, \frac{\mathbb{M}_{avg}(n_v; 0.5 - \mathcal{L} \setminus \{n_v\})}{2})$$
Where: $T$ = concreteness threshold for accepting new children; $E$ = remaining expansion steps; $n_v$ = current vaguest node being expanded.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Evaluator model | M | - | RoBERTa-Large | - | With classification head |
| Max sequence length | - | tokens | 512 | - | For concreteness evaluator |
| Training batch size | - | - | 8 | - | For concreteness evaluator |
| Eval batch size | - | - | 16 | - | For concreteness evaluator |
| Learning rate | - | - | 6e-6 | - | Adam optimizer |
| Weight decay | - | - | 0.0 | - | |
| Adam epsilon | - | - | 1e-8 | - | |
| Max grad norm | - | - | 1.0 | - | |
| Training epochs | - | - | 28 | - | |
| Pairs per epoch | - | - | 1000 | - | Dynamic pairing |
| Similarity threshold | - | cosine | 0.9 | - | Contriever-based, for filtering too-similar children |
| Same-level label | - | - | 0.5 | - | Label for chapter-chapter or paragraph-paragraph pairs |
| Short Outline expansions | - | count | 12 | - | Total node expansions |
| Long Outline expansions | - | count | 25 | - | Total node expansions |
| Story passage length | - | words | ~75 | - | Per outline item in DOC generation |
| Outline items per window | - | count | 5 | - | Rolling window for story generation |
| Threshold coefficient | - | - | 0.001 | - | Multiplied by remaining expansions E |

## Implementation Details
- **Concreteness evaluator** initialized from RoBERTa-Large (Liu et al., 2019)
- **Summarization** for GPT-BOOKSUM uses gpt-3.5-turbo-0301 with prompt: "Write a summary for the paragraph.\n\n" / "Paragraph: {Input Raw Text}"
- **Pairing** uses Contriever (Izacard et al., 2021) for top-mean embedding similarity between chapter and paragraph summaries
- **50% probability** of truncating the longer summary to match the shorter one's length (randomly chosen on log scale from 25 to 180 tokens), to prevent length from being a proxy for concreteness
- **Child generation** prompts ChatGPT with the full ancestor chain and existing children, asking it to expand a specific point into sub-points with character names
- **Rewriting** failed children: mask out failed children, keep passing children, ask model to fill in [INSERT] placeholders
- **Outline structure** is presented as numbered hierarchical points (e.g., "Point 5.2.1 \n Main plot: ...")
- Code, data, and models open-sourced at https://github.com/YichenZW/Pacing

## Figures of Interest
- **Fig 1 (page 1):** Concreteness evaluator training pipeline showing how raw texts are chunked into chapters/passages, summarized by ChatGPT, paired by topic/length matching, then used to train the evaluator
- **Fig 2 (page 2):** Stylized outline expansion step showing vaguest-first leaf selection, child generation, and concreteness filtering
- **Fig 3 (page 17):** Surge AI human annotation interface for labeling pacing errors in outlines

## Results Summary

### Outline Pacing (Human Evaluation)
| Setting | BASE Pacing | CONCOCT Pacing | BASE Vague% | CONCOCT Vague% | BASE Detailed% | CONCOCT Detailed% |
|---------|-------------|----------------|-------------|----------------|----------------|-------------------|
| Short Outline | 38.5 | **61.5** | 5.8 | **4.9** | 3.0 | **2.8** |
| Long Outline | 35.0 | **65.0** | 5.7 | **3.4** | 5.1 | **3.2** |

### Non-Pacing Qualities (Human Evaluation, Long Outline)
| Metric | BASE | CONCOCT |
|--------|------|---------|
| Coherent | 45.76 | **54.24** |
| Relevant | 47.46 | **52.54** |
| Interesting | **54.24** | 45.76 |

### Downstream Stories (Human Evaluation)
| Metric | BASE | CONCOCT |
|--------|------|---------|
| Pacing | 42.82 | **57.18** |
| Coherent | 49.26 | **50.74** |
| Relevant | **50.50** | 49.50 |
| Interesting | 46.29 | **53.71** |

### Concreteness Evaluator Performance
- Accuracy on GPT-BOOKSUM test set: **0.900** (vs. GPT-3.5: 0.401, GPT-4: 0.415)
- Outperforms GPT-3.5 and GPT-4 on all classification metrics including human-labeled vague/detailed detection
- Topic matching during training improves all metrics (Table 9)

## Limitations
- Concreteness evaluator is trained on English story data only; performance may suffer for other languages
- The optimal *objective* for pacing is unclear -- uniform pacing is demonstrated but intentionally varied pacing (fast-forwarding, lingering) may be desirable for literary effect
- Human evaluation is noisy, especially for longer outputs; GPT-4 evaluation used as supplement
- The system relies on ChatGPT for child generation, inheriting its biases
- Adapting prompts to non-story domains (Wikipedia, movie scripts) would require rewriting

## Testable Properties
- **Concreteness evaluator accuracy**: On GPT-BOOKSUM test set, M should achieve ~90% accuracy distinguishing chapter-level from paragraph-level summaries
- **Monotonic concreteness increase**: After each expansion step, the average concreteness of the outline (measured by M across all leaf pairs) should increase or stay the same
- **Threshold positivity**: T should always be > 0 (since $\mathbb{M}_{avg} < 0.5$ always, and $E > 0$)
- **Child concreteness**: Every accepted child $c_j$ must have $\mathbb{M}_{avg}(c_j) - \mathbb{M}_{avg}(n_v) > T$ (the threshold at time of expansion)
- **Similarity bound**: Cosine similarity (Contriever) between any accepted child and its parent must be < 0.9
- **No containment**: Neither the child text nor the parent text should be a substring of the other
- **Pacing preference**: In pairwise comparison, CONCOCT outlines should be judged as better-paced at least 57% of the time vs. breadth-first baseline

## Relevance to Project
This paper is directly relevant to metanovel's narrative planning pipeline. Any hierarchical outline generation system can benefit from:
1. **The concreteness evaluator concept** -- training a classifier to judge detail granularity of narrative events, applicable to controlling how much detail goes into different parts of a story plan
2. **Vaguest-first expansion** -- a principled alternative to breadth-first or depth-first outline expansion that ensures uniform detail across the story
3. **Concreteness-based filtering** -- rejecting generated sub-events that don't add enough detail, preventing the outline from having redundant or insufficiently specific nodes
4. **The GPT-BOOKSUM dataset approach** -- constructing training pairs from existing narrative corpora at different summary granularities, which is transferable to any domain with hierarchical text

## Open Questions
- [ ] How does the concreteness evaluator generalize to genres not well-represented in BookSum (sci-fi, fantasy)?
- [ ] Can the evaluator be used for intentionally *varied* pacing (e.g., more detail for climactic scenes)?
- [ ] What is the right concreteness target -- should all leaves be equally concrete, or should some narrative positions warrant more detail?
- [ ] How does this interact with character-aware planning (e.g., Agents' Room)?
- [ ] The threshold schedule uses a linear decrease -- would adaptive scheduling based on outline quality work better?

## Related Work Worth Reading
- Yang et al. (2022a) -- DOC: Improving long story coherence with detailed outline control (the baseline system)
- Yang et al. (2022b) -- Re3: Generating longer stories with recursive reprompting and revision
- Rashkin et al. (2020) -- Plotmachines: Outline-conditioned generation with dynamic plot state tracking
- Fan et al. (2018) -- Hierarchical neural story generation (WritingPrompts dataset)
- Zhou et al. (2023) -- RecurrentGPT: Interactive generation of arbitrarily long text

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** -- cited indirectly via shared concern for hierarchical plan quality in long-form generation; EIPE-text's QA-based plan evaluation is complementary to CONCOCT's concreteness evaluation
- **Wang_2024_DOME** -- shares the concern for dynamic outline management; DOME's DHO mechanism dynamically interleaves planning and writing, while CONCOCT focuses on pacing within the planning phase itself
- **Huot_2025_AgentsRoomNarrativeGeneration** -- Agents' Room decomposes narrative into planning subtasks; CONCOCT's concreteness evaluator could be integrated as a quality filter within such a multi-agent framework
- **Yang_2024_StoryEvaluationSurvey** -- the evaluation survey catalogs metrics; CONCOCT's concreteness evaluator is a novel trained metric for a specific quality dimension (pacing) not well-covered by existing automatic metrics
- **Bae_2024_CollectiveCritics** -- CritiCS uses multiple critics for iterative refinement; CONCOCT's evaluator could serve as one such critic specialized in pacing

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — the baseline generation system used throughout CONCOCT; CONCOCT's concreteness evaluator and vaguest-first expansion improve DOC's hierarchical outline pacing
- [[Rashkin_2020_PlotMachines]] — outline-conditioned generation with dynamic plot state tracking; PlotMachines' memory matrix approach to tracking outline coverage is complementary to CONCOCT's concreteness-based expansion
- [[Zhou_2023_RecurrentGPT]] — interactive long text generation; alternative approach to long-form generation without outline pacing control

### New Leads (Not Yet in Collection)
- Fan et al. (2018) -- Hierarchical neural story generation -- source of the WritingPrompts dataset used for evaluation
- Kryscinski et al. (2021) -- BookSum -- the underlying dataset of book summaries
