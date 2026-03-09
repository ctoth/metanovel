# Learning to Reason for Long-Form Story Generation

**Authors:** Alexander Gurung, Mirella Lapata
**Year:** 2025
**Venue:** COLM 2025
**DOI/URL:** https://arxiv.org/abs/2503.22828

## One-Sentence Summary

This paper introduces a reinforcement learning framework that trains LLMs to produce reasoning traces (detailed chapter plans) that improve next-chapter generation quality, using a novel proxy reward based on perplexity improvement over gold-standard book chapters.

## Problem Addressed

Long-form story generation with LLMs relies heavily on hand-crafted prompting strategies that are task-specific and manual. RL methods that work in math/coding (where correctness is verifiable) cannot be directly applied because story quality is subjective, multifaceted, and lacks labeled datasets. There is no established way to use RL with verifiable rewards for creative long-form text generation.

## Key Contributions

- **Next-Chapter Prediction (NCP):** A new task formulation for long-form creative writing, where the model predicts the next chapter given condensed story information (global sketch, previous summary, character sheets, previous chapter text, next chapter synopsis).
- **VR-CLI (Verifiable Rewards via Completion Likelihood Improvement):** A proxy reward paradigm that does not require labeled data or human preferences. It measures how much a reasoning trace (plan) improves a frozen generator's per-token perplexity on the gold next chapter.
- **Empirical validation:** RL-trained reasoning models (Qwen 2.5 7B and 3B) are preferred by human annotators over non-reasoning baselines and SFT baselines across almost all evaluation dimensions, with the effect most pronounced in Sci-Fi and Fantasy genres.

## Methodology

### Architecture: Two-Model Pipeline

1. **Reasoning Model** ($\pi_\theta^R$): Trained via GRPO to produce a reasoning trace $t$ followed by a detailed plan $\hat{p}$ given story information $SI_i$.
2. **Generator Model** ($\pi^G$): Frozen (not trained). Takes story information $SI_i$ and the plan $\hat{p}$ to generate the next chapter $\hat{c}_{i+1}$.

The reasoning model and generator are separate roles. The reference model for GRPO is a copy of the policy model frozen at the start of training. The generator also doubles as the reference model for KL-divergence computation.

### Story Information ($SI_i$)

Constructed per chapter index $i$ using Llama 3.3 70B for summarization:
- **Global Story Sketch:** Summaries of all chapter summaries merged into a high-level plan.
- **Previous Story Summary:** Summary of chapters up to $i$.
- **Character Sheets:** CHIRON-style sheets for top 3 characters, covering 4 categories, filtered by entailment.
- **Previous Chapter:** Raw text of chapter $i$.
- **Next Chapter Synopsis:** Summary of chapter $i+1$ (~7.4% of chapter token length).

### VR-CLI Reward

The **Improvement** metric $I$ measures the percent reduction in perplexity of the gold next chapter $y$ when the generator is conditioned on both the input $x$ (story info) and the plan $a$ versus $x$ alone:

$$I_{\pi^G}(x, y, a) = \left[\frac{PPL_{\pi^G}(y|x) - PPL_{\pi^G}(y|x, a)}{PPL_{\pi^G}(y|x)}\right] \times 100 = \left[1 - \frac{PPL_{\pi^G}(y|x, a)}{PPL_{\pi^G}(y|x)}\right] \times 100$$

Positive values mean the plan improved the generator's ability to predict the gold chapter. The reward is then shaped with thresholds:

$$R(SI_i, c_{i+1}, \hat{p}) = \begin{cases} 0, & I < 0.05 \\ 0.5, & 0.05 \le I < 1 \\ 0.9, & 1 \le I < 2 \\ 1, & I \ge 2 \end{cases}$$

Key property: $PPL_{\pi^G}(y|x)$ does not depend on the policy model, so it can be precomputed.

### Training Algorithm: GRPO

Standard GRPO: generates G samples per prompt, computes group-normalized advantages, updates policy with clipped surrogate objective and KL penalty. Online method chosen because reasoning styles evolve during training.

## Key Equations

- **Chapter generation (base):** $\hat{c}_{i+1} \leftarrow \pi_\theta^G(SI_i)$ (Eq. 1)
- **Reasoning:** $\hat{p} \leftarrow \pi_\theta^R(SI_i)$ (Eq. 2)
- **Chapter generation (with reasoning):** $\hat{c}_{i+1} \leftarrow \pi_\theta^G(SI_i, \hat{p})$ (Eq. 3)
- **Improvement metric:** $I_{\pi^G}(x, y, a) = [1 - PPL_{\pi^G}(y|x, a) / PPL_{\pi^G}(y|x)] \times 100$ (Eq. 4)
- **Piecewise reward:** Eq. 5 (general) / Eq. 7 (specific thresholds used)
- **Unbounded reward variant:** $R(x, y, a) = \max[0, I(x, y, a)]$ (Eq. 6)

## Parameters

| GRPO Hyperparameter | Value |
|---|---|
| Learning Rate | 5e-7 |
| KL Coefficient | 1e-6 |
| Max-Generation-Length | 2048 |
| # Samples per prompt | 16 |
| Rollout batch size | 64 |
| Train batch size | 64 |
| Epochs | 20 |

| SFT Hyperparameter | Value |
|---|---|
| Learning Rate | 2.0e-5 |
| Gradient Accumulation Steps | 64 |
| Epochs | 10 |

## Implementation Details

- **Base models:** Qwen-2.5 7B-Instruct-1M and Qwen-2.5 3B for reasoning/generation. Llama 3.3 70B for story information extraction (sketches, summaries, character sheets).
- **Dataset:** 30 books published in/after 2024 (to avoid data contamination). Split 22/4/4 by book. 1,004 training / 162 validation / 181 test datapoints after filtering (200-5000 words per chapter, excluding first/last 2 chapters).
- **Story information token sizes** (mean, Qwen-2.5 3B tokenizer): Next Chapter ~2499, Previous Chapter ~2466, Character Sheets ~2073, Global Sketch ~787, Prior Summaries ~676, Synopsis ~154.
- **Chapter generation bounds:** Generated chapters bounded to [0.5, 1.5] times the gold chapter token length.
- **Automatic truncation:** Text after "### End of Chapter" is cut. Applied to all variants.
- **Code:** Released at github.com/Alex-Gurung/ReasoningNCP.
- **Chapter summaries:** Sourced from SuperSummary.

### Hyperparameter Tuning Insights
- **Low KL coefficient** (1e-6 vs default 0.05): Encourages more exploration; reward is robust enough.
- **Longer max-generation** (2048 tokens): Prevents early convergence to low reward from truncated plans.
- **More samples** (16): Important because initial average improvement is very low; more samples increase likelihood of non-zero reward early in training.

## Results Summary

### Human Evaluation (Bradley-Terry pairwise preferences, 7B models)

| Dimension | RL vs Base | RL vs Base-Reasoning | RL vs SFT |
|---|---|---|---|
| Plot | 62.5% | 52.9% | 89.5% |
| Character | 61.5% | 46.7% | 89.5% |
| Creativity | 70.6% | 81.2% | 84.2% |
| Development | 66.7% | 52.9% | 89.5% |
| Language | 58.8% | 80.0% | 88.9% |
| Overall | 64.7% | 76.5% | 90.0% |

- RL-Trained has the highest Bradley-Terry relative strength across all dimensions for 7B.
- **SFT performs poorly**: Generates repetitive text even after automatic truncation of repetitions. Annotators strongly prefer all other variants over SFT.
- **Genre effects:** Sci-Fi shows the strongest improvement from reasoning (mean improvement 1.68 for RL vs 0.68 for Base-Reasoning). Fantasy and Romance also benefit. Historical fiction shows smaller gains.
- **3B models:** RL-trained still outperforms baselines across most dimensions, but the effect is smaller. Baseline-Reasoning is sometimes preferred in Creativity and Language.
- **Perplexity improvement correlates with human judgment:** Spearman's rho = 0.33, p = 0.01, N = 60.

### Automated Metrics (7B)

| Model | # Words | Unique Words % | Unseen Trigrams % | ROUGE-L F1 | ROUGE-L Prec |
|---|---|---|---|---|---|
| Base | 1486.5 | 32.7% | 77.8% | 0.10 | 0.286 |
| SFT | 1278.1 | 23.7% | 53.8% | 0.09 | 0.308 |
| Base-Reasoning | 1568.0 | 31.8% | 77.5% | 0.11 | 0.282 |
| RL-Trained | 1479.5 | 33.2% | 77.2% | 0.11 | 0.306 |

Surface-level differences between Base, Base-Reasoning, and RL-Trained are minimal, indicating quality improvements come from story content rather than length or diversity.

## Limitations

- Dataset is small (30 books, ~1000 training examples) due to cost of purchasing post-2024 books.
- Cannot publicly release dataset or models due to copyright.
- Perplexity improvement cannot be computed at true test time (requires gold chapter), limiting its use as a standalone evaluation metric.
- SFT baseline may improve with more data.
- Low KL coefficient occasionally produces repetition in reasoning traces.
- Larger model training (beyond 7B) not explored due to computational cost of long-context RL.
- Ethics: Story generation systems may perpetuate biases; IP concerns with copyrighted training data.

## Relevance to Metanovel

This paper is directly relevant to Metanovel's narrative planning approach:

1. **Reasoning-then-writing pipeline:** The two-stage architecture (reasoning model produces a detailed plan, then generator writes from the plan) aligns closely with hierarchical story generation approaches. The key insight is that the *plan quality* is what matters, and it can be optimized via RL even when story quality itself is hard to reward.

2. **Story Information representation:** Their $SI_i$ formalization (global sketch + previous summary + character sheets + previous chapter + synopsis) provides a concrete, tested template for what contextual information a chapter-level generator needs. This is directly applicable to multi-chapter generation systems.

3. **VR-CLI as a reward signal for creative tasks:** The idea of using perplexity improvement on gold data as a proxy reward could be adapted for evaluating or training planning modules in Metanovel, particularly if gold-standard chapters or outlines are available.

4. **Genre-specific effects:** The finding that Sci-Fi and Fantasy benefit most from reasoning suggests that genres with more complex world-building and plot structures benefit more from explicit planning -- relevant for targeting Metanovel's capabilities.

5. **GRPO for creative reasoning:** Demonstrates that GRPO (a relatively simple RL algorithm) can be applied to creative tasks with shaped rewards, opening the door for RL-based optimization of narrative planning agents.

6. **Practical scale:** Working with 7B models and 30 books shows this approach is feasible at moderate compute budgets, making it accessible for practical story-generation systems.

## Open Questions

- [ ] How does the reasoning trace / detailed plan actually look? (Example traces are in Appendix G of the paper -- worth examining for plan structure)
- [ ] Could VR-CLI be applied to outline generation rather than chapter-level planning?
- [ ] How would this approach scale to full-book generation with iterative chapter prediction?
- [ ] Would the approach work with larger generators (e.g., 70B) while keeping 7B reasoning models?
- [ ] How sensitive is the approach to the quality of the story information extraction (using Llama 3.3 70B)?
- [ ] Could the perplexity improvement metric be adapted to work without gold chapters, e.g., using self-generated continuations?

## Related Work Worth Reading

- **Huot et al. (2025):** Train LLMs to model human story preferences across creativity and language use metrics (story evaluators).
- **Fan et al. (2018):** Hierarchical Neural Story Generation -- foundational hierarchical approach.
- **Zhou et al. (2023); Wang et al. (2023):** Story generation with condensed story information / plot outlines.
- **Xie & Riedl (2024):** Story generation with reader models.
- **Lambert et al. (2024):** RLVR paradigm (Reinforcement Learning from Verifiable Rewards) -- the RL framework this paper builds upon.
- **Shao et al. (2024b):** DeepSeekMath and GRPO algorithm.
- **Gurung & Lapata (2024):** CHIRON character sheets for longer stories.
- **Tang et al. (2025) / Zhou et al. (2025) / Zhao et al. (2025):** Concurrent work on using completion likelihood for RL (JEPO, VeriFree, INTUITOR).
- **Hu et al. (2024a):** GFlowNets for sentence continuation -- closest prior work on RL for creative text.

## Collection Cross-References

### Already in Collection
- **Huot_2025_AgentsRoomNarrativeGeneration** - cited as Huot et al. (2025), "Agents' Room: Narrative generation through multi-step collaboration." Multi-agent story generation approach compared in related work.
- **Wang_2024_DOME** - cited as Wang et al. (2025b), "Generating long-form story using dynamic hierarchical outlining with memory-enhancement." Dynamic hierarchical outlining approach for long-form stories.

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — detailed outline control for long story coherence; the key baseline in story planning that Gurung's RL-trained reasoning model aims to improve upon
- [[Yang_2022_Re3]] — recursive reprompting and revision for long-form generation; iterative planning approach that Gurung's single-pass reasoning model replaces with RL-optimized planning
- [[Xie_2024_SuspensefulStoriesPlanning]] — reader model-guided story generation; complementary to Gurung's approach in using theory-grounded planning to improve specific narrative qualities

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical Neural Story Generation" - Foundational hierarchical plan-then-write approach for story generation.
- Gurung & Lapata (2024) - "CHIRON: Rich Character Representations in Long-Form Narratives" - Character sheet generation methodology used directly in this paper's pipeline.
- Shao et al. (2024b) - "DeepSeekMath: Pushing the Limits of Mathematical Reasoning" - Introduces GRPO, the RL algorithm adapted for creative reasoning in this paper.

### Supersedes or Recontextualizes
- None identified. This paper complements rather than supersedes existing collection entries.
