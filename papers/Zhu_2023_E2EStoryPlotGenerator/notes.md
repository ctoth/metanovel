# End-to-end Story Plot Generator

**Authors:** Hanlin Zhu, Andrew Cohen, Danqing Wang, Kevin Yang, Xiaomeng Yang, Jiantao Jiao, Yuandong Tian
**Year:** 2023
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2310.08796

## One-Sentence Summary
This paper provides a complete pipeline for distilling a multi-call story plot generation system (DOC) into an efficient single-call end-to-end model via synthetic data generation, SFT, and RLHF, yielding plot quality comparable to DOC at >10x speed.

## Problem Addressed
Existing story plot generators like DOC (Yang et al., 2022a) require hundreds to thousands of LLM API calls (using expensive OpenAI APIs) to produce a single plot, taking several minutes and costing several dollars. The multi-step, hard-wired pipeline nature of DOC also makes it non-differentiable and thus not amenable to fine-tuning or personalization. The paper addresses: how to train an end-to-end model that generates complete story plots (premise, setting, characters, hierarchical outline) in a single forward pass.

## Key Contributions
- **OpenPlot**: A re-implementation of the DOC pipeline using LLaMA2-13B-chat instead of OpenAI APIs, making the pipeline reproducible, parallelizable, and suitable for large-scale synthetic data generation
- **E2EPlot**: An end-to-end story plot generator fine-tuned on ~13,000 synthetic plots from OpenPlot via SFT on LLaMA2-7B-chat, achieving comparable quality to OpenPlot at >10x speed (~30 seconds vs ~30 minutes)
- **RLPlot**: E2EPlot further improved via RLHF using five separate reward models trained on human preference data for different quality aspects (interestingness, potential, suspense/surprise, character identification, ending quality)
- A method for simulating completion model behavior with chat models using suffix-prefix prompting
- Five aspect-specific reward models trained on 7,000 human-annotated comparison pairs

## Methodology

### Three-Model Pipeline
1. **OpenPlot** (data generation): Re-implement DOC pipeline with LLaMA2-13B-chat. Generates plots component by component: Premise -> Setting -> Characters (one by one, 3-6) -> Hierarchical Outline (top-level points in breadth-first order, then sub-points). Uses careful prompt engineering to handle the switch from completion model (text-davinci-002) to chat model (LLaMA2).

2. **E2EPlot** (distillation via SFT): Fine-tune LLaMA2-7B-chat on ~13,000 high-quality plots from OpenPlot. Training input is the premise; output is the full remaining plot (setting, characters, outline).

3. **RLPlot** (RLHF refinement): Train five aspect-specific reward models on human preferences, then use RLHF to further tune E2EPlot along each aspect.

### Plot Structure
A complete story plot consists of:
- **Premise**: 1 paragraph, 2-3 sentences describing the core story idea
- **Setting**: Inferred from the premise (time, place, context)
- **Characters**: 3-6 major characters, each with a name and portrait (focusing on relationships, occupation, experience rather than appearance)
- **Outline**: Two-level hierarchy with 4 top-level bullet points (numbered 1-4), each containing 3-4 sub-points (lettered a, b, c, d). Generated breadth-first: all top-level points first, then sub-points expanded sequentially.

### Key Prompt Engineering Techniques

**Completion simulation with chat models (Remark 2.3):**
Chat models (LLaMA2) do not support suffix/prefix completion. To simulate it:
1. Put CONTENT_OF_SUFFIX first in the prompt
2. Add instructions: "Your output should not contain the content of the suffix. Only use the suffix as complementary information."
3. Then provide CONTENT_OF_PREFIX as the prompt
4. The model's generation continues the prefix without repeating the suffix

**Outline generation guardrails (Remark 2.2):**
- Limit top-level outline to no more than 4 points
- Generate one point at a time for stability
- Explicitly ask the LLM to ensure a clear ending: "IMPORTANT: Please make sure that the story has a clear end at or before Point 4."
- Adding "IMPORTANT: Please" significantly improves ending quality

**Character portrait guidance (Remark A.1):**
- Without instruction, LLaMA2 focuses on age/appearance (e.g., "22 years old, brown curly hair")
- Adding "focusing on relationship between characters, occupation and experience instead of appearance" yields more useful character descriptions

### SFT Training Details
- Base model: LLaMA2-7B-chat
- Training data: ~12,824 plots (filtered from 16,000 generated; removed bad-structured outlines)
- Training: 1,000 steps, mini-batch size 8, using 8x A100 80GB GPUs simultaneously
- Effective batch: 8x8 = 64 story plots per step
- One epoch ~ 200 steps
- Training input: premise as prompt; setting + characters + outline as response

### Reward Model Training
- 7,000 comparison pairs generated using oasst-sft-6-llama-30b
- Each pair: same premise, two different story plots
- Five evaluation aspects (no Q2 because it asks for explanation):
  - Q1: More interesting overall?
  - Q3: Could generate a more interesting book/movie?
  - Q4: More suspense and surprise?
  - Q5: Characters you identify with or care for more?
  - Q6: Better ending?
- Trained five separate reward models (one per aspect) from LLaMA2-7B-chat using cross-entropy loss

### RLHF Training
- Models for Q1-Q5 trained for 20 steps
- Model for Q6 trained for 40 steps
- Each step corresponds to 64 story plots

## Key Equations

No formal equations presented. The reward models use standard cross-entropy classification loss for preference learning, and RLHF uses standard PPO.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of characters | - | count | 3-6 | 3-6 | Too few = boring, too many = reduced interaction |
| Top-level outline points | - | count | 4 | max 4 | Explicitly constrained in prompt |
| Sub-level points per top point | - | count | 3-4 | 3-4 | Generated sequentially |
| SFT training steps | - | steps | 1000 | - | On 8x A100 80GB GPUs |
| SFT mini-batch size | - | plots | 8 | - | Per GPU |
| SFT effective batch | - | plots | 64 | - | 8 GPUs x 8 per GPU |
| Training data size | - | plots | 12,824 | - | Filtered from 16,000 |
| RLHF steps (Q1-Q5) | - | steps | 20 | - | Each step = 64 plots |
| RLHF steps (Q6) | - | steps | 40 | - | Ending quality needs more |
| Comparison pairs for RM | - | pairs | 7,000 | - | Human-annotated |
| Generation speed (E2EPlot) | - | seconds | ~30 | - | For ~1k tokens |
| Generation speed (OpenPlot) | - | minutes | ~30 | - | For one plot |
| Reward model validation accuracy | - | fraction | 0.59-0.67 | - | Q6 highest at 0.6723 |

## Implementation Details

### Data Pipeline
1. Run OpenPlot (LLaMA2-13B-chat reimplementation of DOC) to generate 16,000 story plots
2. Filter to 12,824 by removing plots with missing outline bullet points or structural issues (e.g., outline starts with second-level point 1a instead of top-level point 1)
3. Format: premise as input, rest as output for SFT

### Suffix-Prefix Simulation for Chat Models
To generate sub-level outline points using a chat model that doesn't support suffixes:
- Place the suffix content (subsequent top-level points) BEFORE the prefix (current context)
- Instruct the model: "Your output should not contain the content of the suffix"
- Also add detailed instructions in the prefix on "how to generate the current sub-level points"
- This "reinforces" the no-repetition constraint

### Evaluation via GPT-4
- Adapted from MT-bench/chatbot arena evaluation (Zheng et al., 2023)
- Pairwise comparison: show two plots with same premise, ask GPT-4 which is better
- Position bias mitigation: randomly shuffle A/B positions
- Five aspect-specific evaluation prompts (Q1, Q3-Q6)

## Figures of Interest
- **Fig/Table 1 (page 5):** Speed comparison - DOC (~5 mins with rate limits), OpenPlot (~30 mins), E2EPlot (~30 seconds), all single-plot generation. E2EPlot is 1 LLM call vs >100 for others.
- **Table 3 (page 6):** Human preference distribution on 7,000 pairs - preferences are roughly evenly split between Plot A and Plot B across all aspects (29-42% each side), with 9-15% "Both" and 14-24% "Neither"
- **Table 4 (page 6):** Reward model validation accuracy - ranges from 0.5903 (Q3) to 0.6723 (Q6)
- **Table 5 (page 7):** E2EPlot vs OpenPlot quality comparison via GPT-4: 46.8% E2EPlot wins vs 45.8% OpenPlot wins (comparable quality)
- **Table 6 (page 7):** E2EPlot vs RLPlot per-aspect comparison - RLPlot wins on Q1 (54.0%), Q4 (60.0%), Q5 (50.0%), Q6 (53.7%); E2EPlot wins on Q3 (50.3%)
- **Table 7 (page 8):** Side-by-side example of E2EPlot and OpenPlot outputs for the same premise, showing comparable structural quality

## Results Summary

### E2EPlot vs OpenPlot (GPT-4 evaluation, 500 pairs)
- E2EPlot wins: 46.8%, OpenPlot wins: 45.8%, Ties: 7.4%
- Conclusion: Comparable quality, but E2EPlot is >10x faster and uses a single forward pass

### RLPlot vs E2EPlot (GPT-4 evaluation, 300 pairs per aspect)
- Q1 (interesting): RLPlot 54.0% vs E2EPlot 44.0%
- Q3 (potential): E2EPlot 50.3% vs RLPlot 46.0%
- Q4 (suspense): RLPlot 60.0% vs E2EPlot 39.3%
- Q5 (identify): RLPlot 50.0% vs E2EPlot 48.0%
- Q6 (ending): RLPlot 53.7% vs E2EPlot 42.3%
- RLHF improves suspense/surprise most (60% win rate), but slightly hurts "potential" (Q3), correlating with Q3 having the lowest reward model accuracy

### Reward Model Accuracy
- Q1: 0.6050, Q3: 0.5903, Q4: 0.6365, Q5: 0.5945, Q6: 0.6723
- Q6 (ending quality) is easiest to learn; Q3 (potential for interesting story) is hardest

## Limitations
- Generation speed (~30 seconds) is still somewhat slow from a UX perspective
- DOC pipeline has more flexibility for controlling granularity level; the end-to-end model loses this
- Reward model accuracy is moderate (59-67%), leaving room for improvement
- RLHF on some aspects (Q3) can slightly degrade performance, suggesting reward model quality is the bottleneck
- Only evaluated on LLaMA2 models; modern models might change the dynamics
- No human evaluation of final story quality (only plot quality); the gap between plot and story is not addressed
- The hierarchical outline is fixed to a 2-level structure with 4 top-level points

## Testable Properties

- **Plot structure invariant**: Every generated plot must contain exactly: Premise, Setting, Characters (3-6), Outline (4 top-level points with 3-4 sub-points each)
- **Outline hierarchy**: Top-level points numbered 1-4; sub-points lettered a, b, c, d under each
- **Character count bounds**: 3 <= num_characters <= 6
- **Top-level outline bound**: num_top_level_points <= 4
- **Speed improvement**: E2EPlot generation time should be <60s per plot on similar hardware; OpenPlot should be 10-100x slower
- **Quality parity**: E2EPlot should win ~46-47% against OpenPlot in pairwise GPT-4 evaluation (statistically comparable)
- **Ending completeness**: Outline must end with a clear resolution/conclusion at or before Point 4
- **RLHF improvement on suspense**: RLPlot should have >50% win rate against E2EPlot on Q4 (suspense/surprise)

## Relevance to Project
This paper is directly relevant to the metanovel project's narrative planning pipeline. The key takeaways are:
1. **Plot structure template**: The Premise -> Setting -> Characters -> Hierarchical Outline structure is a practical, validated format for story plots that can be generated end-to-end
2. **Distillation pipeline**: The OpenPlot -> E2EPlot pathway demonstrates how to distill a complex multi-agent pipeline into a fast single-model generator via synthetic data + SFT
3. **Aspect-specific reward models**: Training separate reward models for different story quality dimensions (interestingness, suspense, character identification, ending quality) enables targeted RLHF improvement
4. **Prompt engineering for chat models**: The suffix-prefix simulation technique for generating hierarchical outlines with chat models is directly applicable
5. **Quality evaluation**: The five-question evaluation framework (Q1, Q3-Q6) provides a validated protocol for comparing story plot quality

## Open Questions
- [ ] How does plot quality scale with model size beyond 7B/13B?
- [ ] Would modern models (LLaMA3, Mistral) change the quality/speed tradeoffs?
- [ ] Can the reward models transfer across story domains or genres?
- [ ] How does the fixed 4-point outline structure affect genre-specific stories (some genres may need more/fewer acts)?
- [ ] What is the actual story quality when these plots are expanded into full narratives?
- [ ] Could the E2EPlot approach work for longer, more detailed outlines (e.g., chapter-level)?

## Related Work Worth Reading
- Yang et al. (2022a) - DOC: Improving long story coherence with detailed outline control - the baseline system that this paper distills
- Yang et al. (2022b) - Re3: Generating longer stories with recursive reprompting and revision
- Zhou et al. (2023) - RecurrentGPT: Interactive generation of (arbitrarily) long text
- Rashkin et al. (2020) - Plotmachines: Outline-conditioned generation with dynamic plot state tracking
- Fan et al. (2018, 2019) - Hierarchical neural story generation / Strategies for structuring story generation

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** - cited for plan quality evaluation; complementary approach (extracts plans from existing narratives vs generating them)
- **Wang_2024_DOME** - related work on dynamic hierarchical outlining; DOME addresses the same problem of maintaining coherence in long-form generation but uses dynamic rather than fixed outlines

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — the foundational system this paper distills; Zhu's E2EPlot compresses DOC's multi-call hierarchical pipeline into a single-call model via SFT, achieving comparable quality at >10x speed
- [[Zhou_2023_RecurrentGPT]] — alternative approach to long-form generation using recurrent natural language memory; different architectural choice than the outline-based approach Zhu distills
- [[Rashkin_2020_PlotMachines]] — outline-conditioned generation with dynamic plot state tracking; PlotMachines established the dynamic state tracking during plan execution that DOC (and by extension Zhu's distillation) builds upon

### Supersedes or Recontextualizes
- None - this paper is complementary to existing collection entries rather than superseding them
