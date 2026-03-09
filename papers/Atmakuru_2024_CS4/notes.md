# CS4: Measuring the Creativity of Large Language Models Automatically by Controlling the Number of Story-Writing Constraints

**Authors:** Anirudh Atmakuru, Jatin Nainani, Rohith Siddhartha Reddy Bheemreddy, Anirudh Lakkaraju, Zonghai Yao, Hamed Zamani, Haw-Shiuan Chang
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2410.04197)
**DOI/URL:** https://arxiv.org/abs/2410.04197

## One-Sentence Summary

This paper introduces CS4, a benchmark dataset that measures LLM creativity in story writing by progressively increasing the number of constraints in prompts, thereby preventing LLMs from simply recalling high-quality training stories and enabling indirect creativity measurement without human annotations.

## Problem Addressed

Existing benchmarks for evaluating LLM story-writing creativity have low discriminative power because LLMs can achieve high scores by simply retelling or closely paraphrasing high-quality narratives from their training corpora. With generic or loosely constrained prompts, an LLM that memorizes well may score higher than one that genuinely creates. CS4 addresses this by increasing prompt specificity through constraint count, making it progressively harder for LLMs to rely on memorized stories.

## Key Contributions

- **CS4 Benchmark**: A dataset of 500 unique prompts (50 user instructions x 2 constraint generation strategies x 5 constraint set sizes) with constraint counts of 7, 15, 23, 31, and 39, enabling systematic evaluation of LLM creativity under varying specificity
- **Two constraint generation strategies**: instruction-based (GPT-4 generates constraints from user instructions alone) and story-based (GPT-4 extracts constraints from human-written reference stories from the Writing Prompts dataset)
- **Two novel creativity metrics**: QUC_n (Quality Under n Constraints) and RCS_{m,n} (Relative Creativity Score), which capture how story quality decays as constraint count increases
- **Base story modification paradigm**: A GPT-4-generated "base story" is provided to testing LLMs to modify according to constraints, reducing evaluation variance and preventing "cheating" by outputting memorized content
- **Analysis of LHF effects on OLMo**: Demonstrates that Learning from Human Feedback helps LLMs select better training stories but has limited impact on genuine creative generation under high constraint counts

## Methodology

### Pipeline Overview (Figure 2)

1. **Constraint Generation** (two approaches):
   - **Instruction-based**: Collect 50 realistic fiction ideas from Kindlepreneur; GPT-4 generates 39 constraints per instruction using few-shot prompting (Figure 5). Constraints must be atomic (indivisible), non-contradictory, realistic, and free of proper nouns.
   - **Story-based**: Collect 50 user instructions + corresponding human-written reference stories from the Writing Prompts dataset (Fan et al., 2018); GPT-4 extracts 39 plot-related, atomic, non-linear constraints from each story (Figure 6).

2. **Constraint Segmentation**: For each instruction, segment the 39 constraints into cumulative subsets of 7, 15, 23, 31, and 39 constraints, producing 500 unique prompts (50 instructions x 2 strategies x 5 sizes).

3. **Base Story Generation**: GPT-4 writes a "base story" (<500 words) from the user instruction alone, without seeing constraints. This base story serves as a starting point for all testing LLMs.

4. **Story Generation by Testing LLMs**: Each 7B-class LLM (LLaMA-2-7B Chat, Gemma-7B Instruct, Mistral-7B Instruct, OLMo-7B Base/SFT/Instruct) receives the instruction, base story, and constraints, and must modify the base story to satisfy constraints in ~500 words (Figure 10).

5. **Evaluation**: Four metrics are computed for each generated story:
   - Constraint satisfaction ratio
   - Story coherence (via LLM-as-judge pairwise comparison)
   - Output diversity (self-perplexity and dist-n)
   - Creativity (QUC_n and RCS_{m,n})

### Constraint Design Principles
- **Atomic**: Each constraint is a single indivisible condition
- **Non-sequential**: Constraints span multiple sentences and do not follow story order
- **Realistic**: Constraints respect common sense and logical rules (genre restricted to Realistic Fiction for instruction-based)
- **No proper nouns**: To prevent overly specific constraints tied to training data
- **Non-contradictory**: Constraints do not conflict with each other

## Key Equations

### Dist-n Diversity (Equation 1)

$$
\text{Dist-n Diversity} = \prod_{n=2}^{4} \frac{|\text{unique n-grams}|}{|\text{total n-grams}|}
$$

Product of dist-2, dist-3, and dist-4 ratios. Measures lexical diversity of generated stories.

### QUC_n (Quality Under n Constraints)

$$
\text{QUC}_n = \text{NormalizedCoherence}_n \times \text{AverageConstraintSatisfaction}_n
$$

For a story generated using $n$ constraints, QUC_n is the product of the normalized coherence score and the average percentage of constraints satisfied. When the prompt contains many constraints (large $n$), a good output story should still be both coherent and adhere to many constraints.

### RCS_{m,n} (Relative Creativity Score)

$$
\text{RCS}_{m,n} = \text{QUC}_m - \text{QUC}_n
$$

The difference between the quality at the smallest constraint count $m$ and the largest constraint count $n$. A **smaller** RCS indicates slower decay and thus higher creativity. In the paper, $m=7$ and $n=39$.

### Normalized Coherence Score

GPT-3.5-Turbo (or GPT-4) scores a pair of stories on grammar, coherence, and likeability out of 5. The coherence score is averaged across all user instructions for a given constraint count, then divided by 5 (max score) to normalize to [0, 1].

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| User instructions | 50 | From Kindlepreneur (instruction-based) and Writing Prompts dataset (story-based) |
| Constraints per instruction | 39 | Generated by GPT-4 |
| Constraint subset sizes | 7, 15, 23, 31, 39 | Cumulative subsets |
| Total unique prompts | 500 | 50 x 2 strategies x 5 sizes |
| Total stories generated | 3000 | 500 prompts x 6 LLMs |
| Base story length | ~500 words | Generated by GPT-4 |
| Revised story target length | ~500 words | Constraint for testing LLMs |
| Generation temperature | 0.8 | For all testing LLMs |
| Top-p | 0.95 | For all testing LLMs |
| Few-shot examples | 2 | For instruction-based constraint generation |
| Coherence evaluator | GPT-3.5-Turbo | gpt-3.5-turbo-0125; also GPT-4 tested |
| Constraint satisfaction evaluator | GPT-3.5-Turbo | Reasoning-based per-constraint yes/no |
| Baseline story for comparison | 23 constraints | Middle constraint count used as comparison anchor |

## Implementation Details

- **Models tested**: LLaMA-2-7B Chat, Gemma-7B Instruct, Mistral-7B Instruct, OLMo-7B Base, OLMo-7B SFT, OLMo-7B Instruct
- **Evaluation cost reduction**: Instead of exhaustive pairwise comparison (N^2), they compare each story against the 23-constraint story as baseline, randomly swapping order to avoid positional bias. This reduces evaluator calls from N^2 to N-1 per instruction.
- **Self-perplexity**: Computed using the same model that generated the story, indicating token prediction confidence and indirectly measuring diversity (higher self-perplexity = more diverse output)
- **Base story prevents cheating**: LLMs cannot output memorized stories because (a) the base story constrains starting point, and (b) the reference story from Writing Prompts is not shown
- **Constraint satisfaction prompt** (Figure 11): Reasoning-based approach where GPT-3.5-Turbo must reason about each constraint individually (yes/no with justification), then count total satisfied
- **Coherence evaluation prompt** (Figure 12): Pairwise comparison on grammar, coherence, likeability with scores out of 5 and an overall winner

## Figures of Interest

- **Fig 1 (page 0)**: Core concept diagram comparing CS4 to existing benchmarks
- **Fig 2 (page 3)**: Full pipeline overview of CS4 benchmark creation and evaluation
- **Fig 3 (page 5)**: Trade-off curves between coherence and constraint satisfaction for all models and both constraint types
- **Fig 4 (page 7)**: Generation diversity plots (self-perplexity, dist-n) vs constraint count
- **Fig 7 (page 14)**: Example instruction-based constraints
- **Fig 8 (page 14)**: Example story-based constraints before/after atomicity refinement
- **Fig 14 (page 17)**: Constraint satisfaction percentage vs number of constraints

## Results Summary

### Main Findings (Table 1 - Story-based constraints)

| Model | QUC_39 | RCS_{7,39} | Median Length | Self Perplexity |
|-------|--------|------------|--------------|-----------------|
| Gemma-7B Instruct | **0.4768** | **0.1531** | **488** | 3.6620 |
| Mistral-7B Chat | 0.4720 | 0.2301 | 657 | 1.5834 |
| LLaMA-2-7B Instruct | 0.3736 | 0.2928 | 513 | 2.2870 |
| OLMo-7B Base | 0.1988 | 0.1807 | 531 | **3.6740** |
| OLMo-7B SFT | 0.3263 | 0.2195 | 572 | 3.6172 |
| OLMo-7B Instruct | 0.3700 | 0.3395 | 843 | 3.6007 |

- **Gemma-7B** achieves highest QUC_39 and lowest RCS_{7,39}, indicating it maintains quality best as constraints increase (most creative by this metric)
- **Gemma-7B** produces more concise and diverse stories compared to Mistral-7B
- Different LLMs achieve different balances between instruction-following ability and narrative coherence
- **LLaMA-2** focuses on maintaining coherence at the expense of constraint satisfaction
- **OLMo Instruct** tends to output much longer stories to satisfy complex constraints

### LHF Effects (OLMo series)
- OLMo Instruct > OLMo SFT at low constraint counts (7), confirming LHF helps select good stories
- OLMo Instruct converges with OLMo SFT at high constraint counts (31, 39), showing LHF has limited impact on genuine creative generation
- OLMo Base fails at inference-based and narrative-complex constraints (plot twists, character roles, futuristic concepts)

### Error Analysis on OLMo (39 constraints)
- When constraints were easily satisfied, they were usually style/tone-related; LLMs could simply copy them into the text
- OLMo Base could not satisfy inference-based constraints (e.g., events reflecting societal norms, obscure knowledge)
- All models failed when given complex narrative patterns (plot twists, specific character roles, futuristic/imaginative concepts)
- OLMo Instruct may succeed where Base/SFT fail because it outputs much longer stories (more room for complex constraints)

## Limitations

- No human evaluation conducted (only LLM-as-judge)
- Prompts may not be representative of professional writers' needs
- LLM-as-judge (GPT-3.5-Turbo) is "too generous" - tends to assign highest scores; mitigated by pairwise comparison
- Only one definition of creativity adopted (outputting original content); doesn't capture other creativity aspects
- Creativity measurements are tangled with other abilities (e.g., instruction following)
- Only 7B-class models tested; no evaluation on larger or frontier models
- Dataset construction still requires several iterations of prompt refinement
- Haven't investigated agent-like or sophisticated prompting strategies

## Testable Properties

- **Monotonic decrease**: As number of constraints increases from 7 to 39, constraint satisfaction ratio should monotonically decrease for any fixed LLM
- **QUC_n bounds**: QUC_n is in [0, 1] since both components (normalized coherence and satisfaction) are in [0, 1]
- **RCS non-negativity**: RCS_{m,n} >= 0 when m < n (quality at fewer constraints >= quality at more constraints), assuming difficulty increases with constraints
- **Coherence-satisfaction trade-off**: For any LLM, increasing constraint satisfaction should correlate with decreased coherence at high constraint counts
- **Base story prevents memorization**: Stories generated with base story modification should be more similar to each other across models than stories generated without base story (reduced variance)
- **Grammar/likeability stability**: Grammar and likeability scores should remain relatively stable across constraint counts (they are more model-dependent than prompt-dependent per the results)

## Relevance to Project

This paper's relevance to the metanovel project is **moderate** and primarily methodological:

1. **Evaluation framework**: The constraint satisfaction metric and the coherence-satisfaction trade-off analysis provide a reusable evaluation pattern for any story generation system that operates under constraints (e.g., outline adherence, character consistency requirements, plot constraints). The QUC metric could be adapted to measure how well a story generation system maintains quality while satisfying increasing numbers of narrative requirements.

2. **Constraint design principles**: The paper's systematic approach to generating atomic, non-contradictory, non-sequential constraints offers design guidance for how to specify story requirements in a multi-agent generation pipeline (e.g., how to formulate character constraints, plot constraints, etc.).

3. **LHF insight for model selection**: The finding that RLHF/LHF helps with selection but not genuine creativity under heavy constraints informs model selection decisions - for highly constrained generation tasks (common in structured narrative planning), post-training alignment may not provide the expected benefits.

4. **Creativity as quality decay rate**: The RCS metric (measuring how fast quality decays with increasing constraints) is an interesting framing that could be applied to evaluate story generation models in the metanovel pipeline.

## Open Questions

- [ ] How would frontier models (GPT-4, Claude, etc.) perform on CS4? The paper only tests 7B-class models.
- [ ] Would the constraint satisfaction rate improve with chain-of-thought or plan-then-write approaches?
- [ ] Can the constraint generation methodology be adapted to generate narrative-specific constraints (character arcs, plot structure requirements) for evaluating long-form story generation?
- [ ] Does the 500-word story length limit significantly affect the conclusions? Longer stories may handle more constraints.

## Related Work Worth Reading

- Fan et al. (2018) - Writing Prompts dataset (source of story-based approach reference stories)
- Chakrabarty et al. (2024) - Evaluating LLM creativity (cited as related evaluation work)
- Boussioux et al. (2023) - Generative AI and creative problem solving (creativity definition)
- Zhang et al. (2024) - CFBench: comprehensive constraints-following benchmark for LLMs
- Wen et al. (2024) - ComplexBench: benchmarking complex instruction-following with multiple constraints
- Pham et al. (2024) - Suri: measuring LLM creativity using prompt specificities (concurrent work)
- Groeneveld et al. (2024) - OLMo: an open language model (base for LHF analysis)

## Collection Cross-References

### Already in Collection
- None of the cited papers are currently in the metanovel collection.

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical neural story generation" - source of Writing Prompts dataset, widely cited in story generation
- Chakrabarty et al. (2024) - LLM creativity evaluation, relevant for building evaluation pipelines
- Zhang et al. (2024) - CFBench: constraints-following benchmark, relevant for testing multi-constraint story generation
- Pham et al. (2024) - Suri: concurrent work on measuring creativity via prompt specificity

### Supersedes or Recontextualizes
- None identified.
