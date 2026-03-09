# SWAG: Storytelling With Action Guidance

**Authors:** Jonathan Pei*, Karim El-Refai*, Zeeshan Patel*, Tianle Li (*Equal Contribution)
**Year:** 2024
**Venue:** EMNLP Findings 2024
**DOI/URL:** https://arxiv.org/abs/2402.03483
**Code:** https://github.com/jonnypei/swag-storytelling

## One-Sentence Summary
SWAG provides a two-model feedback loop architecture where a trained action discriminator LLM selects high-level narrative actions (e.g., "add suspense", "add plot twist") to steer a story generation LLM paragraph-by-paragraph, producing more engaging long-form stories than end-to-end generation.

## Problem Addressed
End-to-end long-form story generation with LLMs produces cohesive but not necessarily engaging content. Stories lack suspense, surprise, and interesting plot development when generated in a single pass. There is no mechanism for controlling the direction of story content at generation time.

## Key Contributions
- A two-model feedback loop framework (SWAG) where an Action Discriminator (AD) LLM guides a story generation LLM by selecting the best narrative action at each paragraph step
- A preference data collection pipeline using GPT-4 to generate chosen/rejected action pairs for training the AD LLM via SFT + DPO
- A set of 30 predefined story actions (later expanded from 50) that serve as a discrete action space for narrative control
- Demonstration that small open-source models (Llama-2-7B, Mistral-7B) with SWAG can surpass GPT-3.5-Turbo in story quality on both machine and human evaluations
- Evidence that the feedback loop architecture is modular: any combination of open-source or closed-source models can be used for AD and story generation

## Methodology

### Architecture Overview
SWAG consists of two LLMs in a feedback loop:
1. **Story Generation Model** ($\pi_{\text{story}}$): Generates story content paragraph-by-paragraph
2. **Action Discriminator Model** ($\pi_{\text{AD}}$): Selects the next best "action" (narrative direction) given the current story state

### Story State Representation
The story state at any point is defined as:

$$X = (\mathcal{P}, \mathcal{S}, \mathcal{A})$$

Where:
- $\mathcal{P}$ = story prompt
- $\mathcal{S}$ = current continuation/story so far
- $\mathcal{A}$ = next action to take

### Preference Data Collection
1. Extract a random subset of prompts from the WritingPrompts dataset (Fan et al., 2018)
2. For each prompt, use GPT-4 to write an initial paragraph $S$
3. Present GPT-4 with story state $(\mathcal{P}, \mathcal{S})$ and a list of possible actions
4. GPT-4 selects the best action (chosen $c$) and a random remaining action becomes the rejected action ($r$)
5. This creates the preference dataset $\mathcal{D} = \{(P_i, S_i, \emptyset)\}_{i=1}^{n}$ with chosen/rejected pairs

### Training Pipeline (AD LLM)
**Stage 1 - SFT:** Fine-tune a base LLM on long stories dataset (20,000 stories from Llama-2-7B, Mistral-7B, Mixtral-8x7B) to extend context handling, then fine-tune on 34,000 preference samples for action discrimination task.

**Stage 2 - DPO:** Further align the SFT model using Direct Preference Optimization on 25,000 rebalanced preference samples.

### Data Rebalancing
GPT-4 exhibits severe bias toward selecting "add suspense" as the action. The authors mitigated this by:
1. Regenerating preference data with "add suspense" removed from the action list
2. Taking a random sample of 3,000 original "add suspense" preferences
3. Merging with the new rebalanced data

### SWAG Feedback Loop (Algorithm 1)

```
procedure SWAG(P, pi_story, pi_AD, k)
  S^(0) <- pi_story(P)                    // Generate initial paragraph
  A^(0) <- pi_AD(P, S^(0))               // Select first action
  X^(0) <- (P, S^(0), A^(0))             // Initial state
  for i = 1...k do
    S^(i) <- S^(i-1) + pi_story(X^(i-1)) // Generate next paragraph conditioned on action
    A^(i) <- pi_AD(P, S^(i))             // Select next action
    X^(i) <- (P, S^(i), A^(i))           // Update state
  end for
  return S^(k)
end procedure
```

The loop runs for $k$ iterations, where $k$ is chosen freely to reach desired story length.

## Key Equations

### Story State
$$X = (\mathcal{P}, \mathcal{S}, \mathcal{A})$$
Where: $\mathcal{P}$ is the story prompt, $\mathcal{S}$ is the current story continuation, $\mathcal{A}$ is the next action.

### Iterative State Update
$$X^{(0)} = (\mathcal{P}, \mathcal{S}^{(0)}, \mathcal{A}^{(0)})$$
$$\mathcal{S}^{(i)} = \mathcal{S}^{(i-1)} + \pi_{\text{story}}(X^{(i-1)})$$
$$\mathcal{A}^{(i)} = \pi_{\text{AD}}(\mathcal{P}, \mathcal{S}^{(i)})$$

### DPO Objective (referenced, from Rafailov et al., 2023)
The DPO loss trains the policy $\pi_{\text{SFT}}$ to rank chosen responses $c^{(k)}$ over rejected responses $r^{(k)}$ in a preference model framework, replacing PPO's online reward model with a single cross-entropy loss.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of story actions | - | count | 30 | 30-50 | Distilled from GPT-4; 50 used initially, 30 for final experiments |
| SFT training steps (stage 1, long stories) | - | steps | 5300 | - | Mini-batch size 1, 64 gradient accumulation steps |
| SFT training steps (stage 2, preference) | - | steps | 2650 | - | On preference dataset |
| DPO training steps | - | steps | 1000 | - | Converges at ~800 steps |
| Learning rate (SFT) | - | - | 3e-5 | - | Constant scheduler, 30 warm-up steps |
| Learning rate (DPO) | - | - | 5e-4 | - | AdamW optimizer, cosine annealing |
| AdamW beta_1 | $\beta_1$ | - | 0.9 | - | Both SFT and DPO |
| AdamW beta_2 (SFT) | $\beta_2$ | - | 0.95 | - | SFT phase |
| AdamW beta_2 (DPO) | $\beta_2$ | - | 0.999 | - | DPO phase |
| LoRA alpha | $\alpha$ | - | 16 | - | DPO training |
| LoRA rank | $r$ | - | 8 | - | DPO training |
| LoRA dropout | - | - | 0.05 | - | DPO training |
| Context length | - | tokens | 32,768 | - | Extended via LongLoRA |
| SFT long stories dataset size | - | samples | 20,000 | - | From Llama-2-7B, Mistral-7B, Mixtral-8x7B |
| SFT preference dataset size | - | samples | 34,000 | - | For action discrimination |
| DPO preference dataset size | - | samples | 25,000 | - | Rebalanced to reduce "add suspense" bias |
| Number of GPUs | - | count | 8 | - | A100 80GB |
| SFT training time | - | hours | ~36 | - | Per model |
| DPO training time | - | hours | ~12 | - | Per model |
| DPO checkpoint interval | - | steps | 100 | - | Checkpointed every 100 training steps |

## Implementation Details

### Action Space (30 actions used in experiments)
"add suspense", "add action", "add comedy", "add tragedy", "add romance", "add mystery", "add conflict", "add character development", "add plot twist", "add dialogue", "add fantasy elements", "add historical context", "add science fiction elements", "add horror", "add magical realism", "add philosophical themes", "add satire", "add foreshadowing", "add a flashback", "add a dream sequence", "add symbolism", "add irony", "add allegory", "add a cliffhanger", "add a moral dilemma", "add a subplot", "add an antagonist", "add setting details", "add cultural references", "add humor"

### Prompts
- **AD LLM Prompt:** "Here is a story prompt: {story_prompt}. Here is the story so far: {story}. Here is a set of actions: {actions}. Based on the current story, choose the best action for the next paragraph. Only output the action you chose without any quotation marks."
- **Story Model Prompt:** "Here is a story prompt: {story_prompt}. Here is the story so far: {story}. Here is an action for the next paragraph of the story: {action}. Write the next paragraph of the story such that it uses the given action. New paragraph:"

### Key Design Decisions
- LongLoRA (Chen et al., 2023) used to extend Llama-2-7B and Mistral-7B context length to 32,768 tokens
- Flash Attention 2.0 (Dao, 2023) for efficient fine-tuning
- Hugging Face TRL library for DPO training
- Data rebalancing critical for DPO dataset to mitigate GPT-4's "add suspense" bias
- Two-stage SFT: first on long stories (for context length), then on preference data (for task)

### Modularity
- AD and story models can be mix-and-matched independently
- Works with open-source (Llama-2-7B, Mistral-7B) and closed-source (GPT-3.5-Turbo, GPT-4-Turbo) models
- Can also use untrained/closed-source models as AD (e.g., GPT-3.5-Turbo, GPT-4-Turbo as both AD and story model)

## Figures of Interest
- **Fig 1 (page 2):** AD LLM Training Pipeline - shows preference data curation -> SFT -> DPO alignment
- **Fig 2 (page 4):** Original Distribution of Actions showing severe "add suspense" bias from GPT-4
- **Fig 3 (page 4):** Rebalanced Distribution of Actions showing more uniform distribution after mitigation
- **Fig 4 (page 5):** SWAG Inference Loop diagram - story model -> action discriminator -> new state -> repeat
- **Figs 5-8 (page 6):** Human evaluation bar charts showing SWAG vs E2E, vs GPT-3.5, vs random AD across interest/surprise/coherence
- **Table 2 (page 7):** Machine evaluation results - SWAG win-rates vs baselines (GPT-4-Turbo as judge)

## Results Summary

### Machine Evaluation (GPT-4-Turbo as judge)
| Comparison | Win-Rate for SWAG |
|---|---|
| SWAG Mistral-7B vs E2E Mistral-7B | 68.0% |
| SWAG Llama-2-7B vs E2E Llama-2-7B | 54.5% |
| SWAG GPT-3.5-Turbo vs E2E GPT-3.5-Turbo | 77.5% |
| SWAG GPT-4-Turbo vs E2E GPT-4-Turbo | 61.5% |
| SWAG Llama-2-7B vs Random AD Llama-2-7B | 53.0% |
| SWAG Mistral-7B vs Random AD Mistral-7B | 67.5% |

### Human Evaluation
- SWAG with open-source models (Llama-2-7B, Mistral-7B) significantly outperforms GPT-3.5-Turbo E2E on interest and surprise
- SWAG with matching AD and generator models outperforms mix-and-match configurations
- Trained AD consistently outperforms random action selection
- Human evaluators show stronger preference for SWAG than GPT-4-Turbo judge does (gap in preferences is greater in human eval)

### Humor Extension
- SWAG Llama-2-7B (as both AD and generator) outperforms GPT-3.5 E2E and matches GPT-4 E2E for humor generation (59% win-rate vs GPT-3.5, 32% vs GPT-4)

## Limitations
- Only able to use DPO (not PPO) for alignment due to compute constraints; PPO with online sampling might improve results
- Limited to 100 machine evaluation prompts and 50 human evaluation prompts due to resources
- Evaluations conducted before Llama-3 and GPT-4o release; newer models could improve results
- Fixed action bank of 30 actions; fine-grained or dynamically generated actions could improve quality
- GPT-4-Turbo as judge shows inherent bias toward GPT-3.5-Turbo (preferring proprietary model outputs)

## Testable Properties
- **Action selection > random:** Trained AD model must outperform random action selection across all evaluation dimensions (interest, surprise, coherence)
- **SWAG > E2E:** For any given story model, SWAG with a trained AD should produce stories with higher win-rates than the same model used end-to-end, across interest and surprise metrics
- **DPO > SFT-only:** DPO-aligned AD should produce better action selections than SFT-only AD (implied but not directly ablated in paper)
- **Rebalancing improves diversity:** After data rebalancing, the distribution of selected actions should be more uniform than the original GPT-4 biased distribution
- **Modularity invariant:** The SWAG loop should work with any pair of LLMs as (AD, story model) without retraining; quality depends on both model choices

## Relevance to Project
SWAG's core contribution -- a feedback loop where one model steers another's narrative direction through discrete action selection -- is directly applicable to iterative story generation systems. The action space concept (30 high-level narrative actions like "add suspense", "add plot twist", "add character development") provides a concrete vocabulary for controlling story progression. The architecture is highly modular: the action discriminator and story generator are independent, allowing mix-and-match of different models. For the metanovel project, this suggests: (1) a paragraph-level steering mechanism for long-form generation, (2) a trainable action discriminator that learns narrative preferences without human annotation, and (3) the action space itself as a useful taxonomy for story progression control.

## Open Questions
- [ ] How does SWAG scale to novel-length stories (thousands of paragraphs)? The paper tests only multi-paragraph stories (~5000 words)
- [ ] Can the action space be dynamically generated rather than fixed, adapting to genre/context?
- [ ] How does SWAG interact with hierarchical planning approaches (outline-first methods)?
- [ ] Would a continuous action space (embedding-based) outperform discrete actions?
- [ ] Does the approach generalize to non-English story generation?
- [ ] What is the optimal number of actions? 30 vs 50 vs more fine-grained?

## Related Work Worth Reading
- Fan et al. (2018) - WritingPrompts dataset, hierarchical story generation
- Rafailov et al. (2023) - DPO: Direct Preference Optimization
- Tambwekar et al. (2019) - Controllable neural story plot generation via reward shaping
- Peng et al. (2022) - Guiding neural story generation with reader models
- Rashkin et al. (2020) - Plotmachines: outline-conditioned generation with dynamic plot state tracking
- Zhu et al. (2023) - End-to-end story plot generator (evaluation methodology)
- Chen et al. (2023) - LongLoRA for extending context length

## Collection Cross-References

### Already in Collection
- None of the directly cited papers are currently in the collection.

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical Neural Story Generation" - the WritingPrompts dataset used for training; relevant for story generation data
- Rashkin et al. (2020) - "PlotMachines: Outline-conditioned generation with dynamic plot state tracking" - relevant for plan-conditioned generation
- Tambwekar et al. (2019) - "Controllable neural story plot generation via reward shaping" - RL for story control
- Peng et al. (2022) - "Guiding neural story generation with reader models" - auxiliary model guidance similar to SWAG's AD concept
- Zhu et al. (2023) - "End-to-end story plot generator" - evaluation methodology for story quality

### Supersedes or Recontextualizes
- None directly applicable to existing collection papers.
