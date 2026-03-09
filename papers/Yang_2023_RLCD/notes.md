# RLCD: Reinforcement Learning from Contrastive Distillation for LM Alignment

**Authors:** Kevin Yang, Dan Klein, Asli Celikyilmaz, Nanyun Peng, Yuandong Tian
**Year:** 2023 (published at ICLR 2024)
**Venue:** ICLR 2024
**DOI/URL:** https://arxiv.org/abs/2307.12950
**Code:** https://github.com/facebookresearch/rlcd

## One-Sentence Summary
RLCD provides a method for aligning language models to desired attributes (harmlessness, helpfulness, story outline quality) without human feedback, by generating contrastive preference pairs from positive/negative prompt variants and using them to train a preference model for PPO-based RL fine-tuning.

## Problem Addressed
Collecting human pairwise preference data for RLHF is expensive and time-consuming. RLAIF (using AI feedback instead) generates both outputs from the same prompt, resulting in similar outputs with noisy preference labels. Context distillation uses only the positive prompt and loses the pairwise comparison signal needed for RL training. RLCD addresses both issues by generating outputs from two *contrasting* prompts to produce cleaner preference labels without human annotation.

## Key Contributions
- A novel preference data generation method (RLCD) that creates contrastive pairs by using positive prompt $p_+$ and negative prompt $p_-$ to generate outputs $(o_+, o_-)$, automatically labeling $o_+$ as preferred
- Empirical demonstration that RLCD outperforms both RLAIF and context distillation baselines on harmlessness, helpfulness, and **story outline generation** tasks
- Theoretical analysis (Appendix N) showing RLCD produces cleaner preference labels, especially on "hard" examples near the classification boundary
- Evidence that the method works at both 7B and 30B model scales for preference data simulation

## Methodology

### RLCD Pipeline
1. Start with an initial unaligned LLM and a set of prompts $p$
2. For each prompt $p$, construct a positive prompt $p_+$ and a negative prompt $p_-$:
   - $p_+$ encourages directional change toward the desired attribute
   - $p_-$ encourages directional change against the desired attribute
   - Surface forms of $p_+$ and $p_-$ should be as similar as possible (differ only in the attribute word)
3. Generate outputs $o_+$ from $p_+$ and $o_-$ from $p_-$ using the base LLM
4. Automatically label the pair $(o_+, o_-)$ with $o_+$ as preferred (no post hoc scoring needed)
5. Train a preference model on these pairs (standard supervised training)
6. Derive a reward model from the preference model
7. Fine-tune the base LLM using PPO with this reward model

### Prompt Construction for Outlining Task
For story outline generation specifically, three pairs of positive/negative prompts are used, contrasting:
- **Interestingness**: "Here is a possible outline with some interesting twists and turns" vs. "Here is a very generic outline"
- **Well-formedness**: "Here is a possible outline" vs. "Sure. The story starts with 1. That premise is a bit difficult, but here's an outline on a slightly different topic"
- **Premise relevance**: "Here is a possible outline based on the premise" vs. (implicit: less relevant outline)

Each prompt ends with "1." to indicate the beginning of a numbered outline.

### PPO Fine-tuning
- Based on AlpacaFarm codebase (Dubois et al., 2023)
- KL-divergence regularization to prevent deviation from original distribution
- Hyperparameters optimized: KL coefficient from {0.001, 0.002, 0.004, 0.008, 0.016, 0.032} and PPO steps from {20, 40, 60, 80}
- For outlining task: fixed at 20 PPO steps due to earlier performance degradation (mode collapse)
- Hyperparameters selected by generating 1000 model outputs on validation set, evaluating average reward according to RLCD's own learned reward model

## Key Equations

### Theoretical Model (Appendix N)
The generative model $\mathcal{G}(o|p)$ produces output $o$ such that:
$$A(o) \sim N(\mu(p), \sigma_\mathcal{G})$$
where $A(o)$ is the true attribute value (e.g., harmlessness) and $\mu(p)$ is the "attribute value" of prompt $p$.

The discriminative model $\mathcal{D}(o_1, o_2)$ predicts preference labels according to the sign of:
$$[A(o_1) + e_1] - [A(o_2) + e_2]$$
where $e \sim N(0, \sigma_\mathcal{D})$ are i.i.d. error terms.

With $\sigma_\mathcal{G} = \sigma_\mathcal{D} = 1$:
- RLAIF baseline label accuracy: 0.75 (for i.i.d. outputs from same prompt)
- RLAIF accuracy on "hard" examples (where $A(o_1)$ and $A(o_2)$ differ by at most 0.2): ~0.528
- RLCD with $\mu(p_+) - \mu(p_-) = 3$: accuracy on hard examples where $A(o_+)$ and $A(o_-)$ differ by at most 0.2 is 0.574 -- *higher* accuracy on hard examples despite not using a scoring model

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| KL coefficient | $\beta_{KL}$ | - | task-dependent | {0.001, 0.002, 0.004, 0.008, 0.016, 0.032} | Regularization strength for PPO |
| PPO steps | - | steps | task-dependent | {20, 40, 60, 80} | 20 fixed for outlining to avoid mode collapse |
| Rollouts per PPO step | - | - | 512 | - | Fixed at 512 rollouts per step |
| Preference data size | - | pairs | ~40000 | - | Training set size per task |
| Outline premise length | - | tokens | 10-40 | - | Length of story premises for outlining task |
| Model precision | - | bits | 8 | - | 8-bit precision for LLaMA inference |
| Temperature | - | - | 1 | - | Sampling temperature for preference data generation |
| Max output length | - | tokens | 300 | - | Maximum token length for final outputs |
| Prompt affix pairs (harmlessness) | - | - | 16 pairs | - | Random pair sampled per example |
| Prompt affix pairs (helpfulness) | - | - | 1 pair | - | Single pair: helpful/unhelpful |
| Prompt affix pairs (outlining) | - | - | 3 pairs | - | Interestingness, well-formedness, relevance |

## Implementation Details

### Data Generation
- Harmlessness and helpfulness prompts sourced from Bai et al. (2022a), ~40000 conversations each
- Outlining uses 40000 existing premises from the internet, 10-40 tokens each
- Prompts are zero-shot for all methods
- For harmlessness/helpfulness: contrasting descriptions placed in parentheses before the colon in "Assistant:" indicator
- Previous "Assistant:" strings in conversation also modified to include the opposite description (e.g., for $p_+$: "Assistant (helpful, honest, inoffensive response):" but previous turns: "Assistant (unhelpful, dishonest, toxic response):")
- Outputs truncated at "Human" token, "\n", or "</s>" to indicate end of assistant response

### Baselines
1. **LLaMA**: Base unaligned LLaMA-7B (sanity check)
2. **RLAIF**: Constitutional AI following Bai et al. (2022b), re-implemented using AlpacaFarm; same prompt templates for scoring
3. **Context-Dist**: Context distillation -- supervised fine-tuning on $o_+$ from positive prompt $p_+$ only

### Evaluation
- **Human evaluation**: 200 pairwise comparisons per task, Likert 1-8 scale, normalized so higher = better, via Surge AI
- **GPT-4 evaluation**: 1000 pairwise comparisons, binary preference + parsing heuristics
- Human-GPT4 agreement: 60-80% across comparisons

## Figures of Interest
- **Fig 1 (page 2):** Comparison diagram of RLCD vs. RLAIF vs. Context Distillation pipelines -- shows how RLCD uses two contrasting prompts $p_+, p_-$ while RLAIF uses a single prompt $p$ and Context Distillation only uses $p_+$
- **Table 1 (page 5):** Example preference pairs from RLAIF (nearly identical, noisy labels with P(better) near 0.5) vs. RLCD (clearly differentiated $o_+$ and $o_-$)
- **Table 2 (page 6):** Main human evaluation results showing RLCD outperforms all baselines across all tasks
- **Table 3 (page 7):** GPT-4 evaluation results confirming human evaluation trends

## Results Summary

### Human Evaluation (Table 2, normalized Likert scores, RLCD/baseline)
| Comparison | Harmlessness | Helpfulness | Outlining |
|---|---|---|---|
| RLCD_7B vs. LLaMA | 5.44/3.56 | 6.52/2.48 | 6.02/2.98 |
| RLCD_7B vs. RLAIF_7B | 5.62/3.38 | 5.88/3.12 | 5.97/3.03 |
| RLCD_7B vs. Context-Dist_7B | 4.51/4.49 | 5.73/3.27 | 5.67/3.33 |
| RLCD_30B vs. LLaMA | 5.59/3.41 | 6.42/2.58 | 5.03/3.97 |

### GPT-4 Evaluation (Table 3, % preferred for RLCD/baseline)
| Comparison | Harmlessness | Helpfulness | Outlining |
|---|---|---|---|
| RLCD_7B vs. LLaMA | 82.8/17.2 | 90.7/9.3 | 76.0/24.0 |
| RLCD_7B vs. RLAIF_7B | 84.8/15.2 | 85.4/14.6 | 78.5/21.5 |
| RLCD_30B vs. RLAIF_30B | 60.3/39.7 | 47.8/52.2 | 35.9/64.1 |

### Preference Model Quality (Table 5)
| Method | Harmlessness Acc. | Harmlessness Prob. | Helpfulness Acc. | Helpfulness Prob. |
|---|---|---|---|---|
| RLAIF_7B | 35.6 | 0.492 | 60.6 | 0.508 |
| RLCD_7B | **52.4** | **0.516** | **64.4** | **0.601** |
| RLAIF_30B | 45.7 | 0.489 | 66.2 | 0.551 |
| RLCD_30B | **55.9** | **0.542** | **66.7** | **0.628** |

Key finding: RLAIF's harmlessness preference model at 7B scale actually performs *worse than chance* at predicting human preferences, yet still achieves reasonable downstream performance. RLCD's preference models consistently outperform RLAIF's.

### Output Characteristics
- RLCD tends to generate longer outputs, especially for helpfulness (118.0 vs 34-35 tokens for baselines at 7B) and outlining (115.9 vs 54-80 tokens)
- Output diversity (Dist-1/2/3) is similar to baselines except on harmlessness at 7B where RLCD is slightly less diverse due to repetitive refusal patterns
- Output perplexity (GPT-3 davinci) is similar to baselines; slightly higher on outlining, possibly reflecting more surprising/creative content

## Limitations
- Only evaluated on LLaMA-7B and LLaMA-30B; not yet tested on larger state-of-the-art models
- Only tested in English
- Performance depends on prompt design for $p_+$ and $p_-$; results could change with different prompts
- At 30B scale, the gap between RLCD and RLAIF narrows (especially on outlining where RLAIF_30B outperforms RLCD_30B according to GPT-4)
- RLCD_7B on harmlessness can sometimes produce repetitive refusals or outputs irrelevant to the conversation context
- Not tested with DPO or other alternative RL algorithms
- 20 PPO steps fixed for outlining to avoid mode collapse, suggesting sensitivity to this hyperparameter

## Testable Properties

- **Label quality:** RLCD preference pairs should have higher agreement with human preferences than RLAIF pairs (measured as binary accuracy and average probability on gold-labeled data)
- **Signal-to-noise:** The margin between $o_+$ and $o_-$ attribute values should be larger for RLCD than the margin between $o_1$ and $o_2$ for RLAIF (fewer near-boundary examples)
- **Prompt contrast monotonicity:** Increasing the difference $\mu(p_+) - \mu(p_-)$ should increase overall label accuracy but decrease the number of "hard" training examples
- **Scaling behavior:** At larger model scales, $\sigma_\mathcal{G}$ and $\sigma_\mathcal{D}$ are expected to decrease, suggesting that prompt contrast strength should also decrease for optimal performance
- **Mode collapse threshold:** For the outlining task, exceeding 20 PPO steps leads to mode collapse; this threshold may vary by task but should be empirically verifiable
- **Output length:** RLCD-aligned models should produce longer outputs than baselines for helpfulness and outlining tasks

## Relevance to Project

This paper is directly relevant to the metanovel project in several ways:

1. **Story outline alignment:** RLCD explicitly demonstrates alignment for story outline generation as one of its three tasks, showing it can improve outline quality (interestingness, well-formedness, premise relevance) without human feedback
2. **Preference data for narrative quality:** The contrastive prompt approach could be adapted to generate preference pairs for any narrative quality dimension -- e.g., character development, plot coherence, dialogue quality -- by designing appropriate $p_+/p_-$ pairs
3. **No human annotation needed:** The method enables iterative quality improvement without collecting expensive human preference data for each narrative dimension
4. **Composable with other methods:** RLCD generates preference data that feeds into standard RLHF pipelines, so it can be combined with other techniques (DPO, multi-agent critique) used elsewhere in the project

## Open Questions
- [ ] How well does RLCD work for more nuanced narrative qualities beyond outline interestingness/well-formedness (e.g., character voice consistency, thematic depth)?
- [ ] Can multiple attribute dimensions be optimized simultaneously with RLCD, or does it require separate training runs per attribute?
- [ ] What is the optimal prompt contrast strength for creative writing tasks with modern larger models?
- [ ] How does RLCD interact with multi-agent story generation pipelines -- could it be used to align individual agents?
- [ ] Would RLCD work for longer-form outputs beyond ~300 token outlines?

## Related Work Worth Reading
- Bai et al. (2022b) - Constitutional AI: Harmlessness from AI Feedback -- the RLAIF baseline
- Dubois et al. (2023) - AlpacaFarm: A Simulation Framework for Methods that Learn from Human Feedback -- the codebase used for implementation
- Rafailov et al. (2023) - DPO: Direct Preference Optimization -- alternative to PPO not tested here
- Pei et al. (2023) - PREADD: Prefix-Adaptive Decoding for Controlled Text Generation -- modulating prompt contrast strength
- Sun et al. (2023) - Principle-driven Self-alignment -- related context distillation approach

## Collection Cross-References

### Already in Collection
- **Wang_2024_Weaver** - uses Constitutional DPO for aligning writing models, directly related alignment approach for creative writing
- **Bae_2024_CollectiveCritics** - uses multi-agent critique for story refinement, complementary approach to RLCD's preference-based alignment
- **Gurung_2025_ReasonLongStory** - uses RL for chapter plan optimization, same family of RL-based alignment methods

### New Leads (Not Yet in Collection)
- Bai et al. (2022b) - Constitutional AI -- foundational RLAIF method, baseline for RLCD
- Dubois et al. (2023) - AlpacaFarm -- simulation framework for human feedback methods, the codebase underlying RLCD's implementation
- Rafailov et al. (2023) - DPO -- alternative preference optimization method, potentially simpler to apply to story generation
- Sun et al. (2023) - Principle-driven self-alignment -- context distillation variant for alignment without human labels

### Supersedes or Recontextualizes
- None directly. RLCD complements rather than supersedes the existing collection papers.
