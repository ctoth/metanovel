# Learning Personalized Alignment in Evaluating Open-ended Text Generation

**Authors:** Danqing Wang, Kevin Yang, Hanlin Zhu, Xiaomeng Yang, Andrew Cohen, Lei Li, Yuandong Tian
**Year:** 2023 (revised October 2024)
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2310.03304

## One-Sentence Summary
PerSE is an LLM-based evaluation framework that learns to infer individual reviewer preferences from a small in-context profile of historical reviews and produces personalized scores and interpretable explanations for open-ended text generation.

## Problem Addressed
Traditional evaluation metrics for open-ended text generation (BLEU, ROUGE, BERTScore) rely on lexical similarity to references and show poor correlation with human judgments. More critically, they use a "one-score-fits-all" approach that ignores the diversity of human preferences -- different reviewers can have legitimately different assessments of the same generated text. Even GPT-4 used as an evaluator fails to capture individual reviewer preferences, instead producing generic assessments aligned with "common human values" from RLHF training.

## Key Contributions
- **PerSE framework**: An LLM-based evaluation model that takes a reviewer's historical review profile (K past reviews with scores and comments) as in-context input and produces personalized scalar ratings or pairwise comparisons with detailed explanations
- **Personalized alignment datasets**: Two datasets (Per-MPST and Per-DOC) curated from existing evaluation data, reorganized to include reviewer identity and historical reviews, with anonymization and summarization to mitigate data contamination
- **Data contamination analysis**: Thorough investigation of memorization effects in LLM-based evaluation, showing that anonymization and summarization significantly reduce contamination bias
- **Cross-domain generalization**: Demonstrates that PerSE trained on movie reviews (Per-MPST) transfers to Amazon book reviews without fine-tuning, with 46.01% improvement in Kendall correlation over GPT-4
- **Fine-grained aspect evaluation**: For pairwise comparisons on Per-DOC, PerSE evaluates across five subjective aspects (Interestingness, Adaptability, Surprise, Character Development, Ending)

## Methodology

### Overview
PerSE uses an LLM fine-tuned via instruction tuning on personalized alignment data. The model receives:
1. An instruction template describing the evaluation task
2. A reviewer profile $p_u$ consisting of K historical (text, comment, score) tuples
3. A query text $x$ to evaluate

And produces:
- For scalar rating: alignment score $y_u$ (1-10) and explanation $e_u$
- For pairwise rating: per-aspect winner determinations across a set of aspects $\mathcal{A}$, with explanations forming $e_u$ and win rate across aspects forming $y_u$

### Formal Definitions
- Reviewer profile: $p_u = \{(x^{(i)}, e_u^{(i)}, y_u^{(i)})\}_{i=0}^{K}$ where K is the number of historical reviews
- Instruction-tuning dataset: $D_{\text{ift}} = \{(x, p_u, e_u, y_u) | (x, e_u, y_u) \in \mathcal{D}, u \in \mathcal{U}_{\text{ift}}\}$
- Reviewers split 9:1 into $\mathcal{U}_{\text{ift}}$ (training) and $\mathcal{U}_{\text{test}}$ (testing) with no overlap

### Data Contamination Mitigation
To address the problem that LLMs may memorize evaluation datasets during pre-training:
1. **Anonymization**: Extract identifiable entities (characters, locations) using an LLM (oasst-30b) and replace with new randomly generated names
2. **Summarization**: Summarize raw content to remove distinctive details while retaining main plot information
3. Both strategies applied using oasst-30b (Kopf et al., 2023), a 30B LLaMA-based model

### Five Subjective Evaluation Aspects (Per-DOC)
1. **Interestingness (I)**: Which story plot is more interesting to you?
2. **Adaptability (A)**: Which one could generate a more interesting book or movie?
3. **Surprise (S)**: Which plot created more suspense and surprise?
4. **Character Development (C)**: Which story's characters do you identify with or care for more?
5. **Ending (E)**: Which story has a better ending?

## Key Equations

The reviewer's preference is defined by their profile:
$$p_u = \{(x^{(i)}, e_u^{(i)}, y_u^{(i)})\}_{i=0}^{K}$$
Where:
- $x^{(i)}$ is the i-th historical text/plot
- $e_u^{(i)}$ is reviewer u's comment/explanation for that text
- $y_u^{(i)}$ is reviewer u's score for that text
- K is the number of historical reviews in the profile

The instruction fine-tuning dataset:
$$D_{\text{ift}} = \{(x, p_u, e_u, y_u) | (x, e_u, y_u) \in \mathcal{D}, u \in \mathcal{U}_{\text{ift}}\}$$

For pairwise rating, the alignment score is the win rate across all aspects:
$$y_u = \text{win rate across aspects } \mathcal{A}$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Historical reviews per profile | K | count | 3 (Per-MPST), 1 (Per-DOC) | 1-5 | Performance improves up to K=4, then plateaus/declines |
| Temperature | - | - | 0.8 | - | Inference temperature |
| Max generation length | - | tokens | 600 | - | Maximum output tokens |
| Learning rate | - | - | 1e-5 | - | For instruction fine-tuning |
| Batch size (7b) | - | - | 4 | - | Per-GPU batch size |
| Batch size (13b) | - | - | 2 | - | Per-GPU batch size |
| Training GPUs | - | - | 8x A100 80G | - | Hardware configuration |
| Convergence steps (Per-MPST) | - | steps | 2k (7b), 6k (13b) | - | After these steps |
| Convergence steps (Per-DOC) | - | steps | 1k (7b), 2k (13b) | - | After these steps |
| Score range (Per-MPST) | - | - | 1-10 | 1-10 | Scalar rating scale |
| Score range (Amazon Book) | - | - | 1-5 | 1-5 | Calibrated from PerSE's 1-10 to dataset's 1-5 |
| Min reviews per reviewer | - | count | 6 (Per-MPST) | - | At least 5 historical + 1 query |
| Max query length | - | tokens | ~4k (~2500 words) | - | Queries exceeding this removed |
| Train/test reviewer split | - | ratio | 9:1 | - | No reviewer overlap between splits |

## Implementation Details
- **Base models**: LLaMA-2-7b-chat and LLaMA-2-13b-chat (main experiments), Mistral-7B (transferability study)
- **Training framework**: Standard instruction fine-tuning (not LoRA -- full fine-tuning implied by training details)
- **Training time**: ~10 hours for both 7b and 13b Per-MPST models; ~5x5 hours for Per-DOC aspect models
- **Unified vs separate aspect models**: Unified model (trained on all aspects jointly) outperforms separate per-aspect models on Per-DOC, suggesting cross-aspect learning benefits
- **Evaluation metrics**: Pearson, Spearman, and Kendall correlation (scalar); accuracy per aspect (pairwise)
- **Prompt templates**: Scalar rating and pairwise rating templates shown in Figure 9 (page 15); the model receives plot summaries with reviewer historical comments and scores
- **Data contamination pipeline**: Anonymization (entity replacement) -> Summarization (plot condensation) using oasst-30b, applied to evaluation data before use

## Figures of Interest
- **Fig 1 (page 1):** Motivating example -- Alice and Bob have different preferences for the same two stories generated from one premise
- **Fig 2 (page 3):** System overview showing scalar rating (reviewer profile + input -> score + explanation) and pairwise rating (profile + two inputs -> per-aspect winners)
- **Fig 3 (page 6):** Kendall correlation vs number of historical reviews K -- PerSE-13b improves consistently up to K=4, vanilla LLaMA models don't benefit from more reviews
- **Fig 4 (page 6):** Robustness to review order -- PerSE shows smaller variance when review order is shuffled
- **Fig 5 (page 6):** Unified vs individual aspect training -- unified model outperforms on most aspects
- **Fig 6 (page 8):** Qualitative comparison -- PerSE generates review that matches the specific reviewer's preferences while GPT-4 gives a generic positive review
- **Fig 7 (page 13):** Memorization effect on personalized prediction -- all LLMs including PerSE are affected by contamination
- **Fig 8 (page 14):** Data decontamination pipeline: anonymize entities then summarize plots

## Results Summary

### Per-MPST (Scalar Rating, k=3)
| Model | Pearson | Spearman | Kendall |
|-------|---------|----------|---------|
| Reviewer Avg. | 0.301 | 0.302 | 0.230 |
| Matrix Factorization | 0.308 | 0.313 | 0.269 |
| LLaMA-2-7b | 0.146 | 0.117 | 0.094 |
| LLaMA-2-13b | 0.172 | 0.182 | 0.147 |
| LLaMA-2-70b | 0.214 | 0.232 | 0.181 |
| GPT-4 | 0.315 | 0.312 | 0.253 |
| **PerSE-7b** | **0.307** | **0.329** | **0.263** |
| **PerSE-13b** | **0.345** | **0.368** | **0.293** |

### Per-DOC (Pairwise Rating, k=1)
| Model | I | A | S | C | E | Avg |
|-------|---|---|---|---|---|-----|
| Reviewer Avg. | 0.466 | 0.478 | 0.460 | 0.469 | 0.515 | 0.477 |
| GPT-4 | 0.502 | 0.496 | 0.596 | 0.506 | 0.543 | 0.529 |
| **PerSE-7b** | 0.572 | 0.565 | **0.619** | 0.565 | 0.560 | 0.576 |
| **PerSE-13b** | **0.621** | **0.570** | 0.616 | **0.607** | **0.597** | **0.602** |

### Cross-Domain (Amazon Book Reviews, zero-shot)
| Model | Pearson | Spearman | Kendall |
|-------|---------|----------|---------|
| GPT-4 | 0.152 | 0.165 | 0.162 |
| PerSE-13b | **0.217** | **0.247** | **0.237** |

### Explanation Quality (Table 3, BLEU/ROUGE/BERTScore)
PerSE-13b achieves highest BLEU (4.108) and ROUGE (0.294) among all models, indicating generated explanations most closely match human-written reviews.

## Limitations
- Assumes reviewer preferences remain consistent across the historical review period (no temporal drift modeling)
- Limited by the number of historical reviews available per reviewer (K typically small)
- Performance improvement plateaus or slightly declines beyond K=4 reviews due to context complexity
- Contamination is a real risk: when both plots are memorized, GPT-4 shows 91% accuracy but only 42.5% after both anonymization and summarization, indicating much of its "evaluation ability" is memorization
- PerSE also affected by memorization, though less so than GPT-4
- Only evaluated on English movie/book review domains
- Instruction fine-tuning on LLaMA-2 with limited data; larger exploration with larger models could yield better results

## Testable Properties
- **Personalization divergence**: For the same query x, PerSE must produce different scores $y_{u_i} \neq y_{u_j}$ for reviewers $u_i \neq u_j$ with distinct historical preference profiles. A "one-score-fits-all" model fails this property.
- **K-monotonicity (up to plateau)**: Increasing the number of historical reviews K from 1 to 4 should monotonically improve Kendall correlation, as demonstrated in Figure 3.
- **Order robustness**: Shuffling the order of historical reviews in the profile should produce scores within a small variance (demonstrated to be smaller than baselines in Figure 4).
- **Decontamination effect**: Anonymized/summarized evaluation data should yield lower correlation scores than raw data for any model, reflecting removal of memorization signal.
- **Cross-domain transfer**: A model trained on Per-MPST should achieve positive (>0) correlation on Amazon book reviews without additional fine-tuning.

## Relevance to Project
PerSE is directly relevant to the metanovel project's evaluation pipeline design:

1. **Personalized evaluation for story generation**: Rather than using a single "objective" quality score, PerSE demonstrates that different readers legitimately prefer different stories, and an evaluator can learn to predict individual preferences from a small profile of past judgments. This is valuable for evaluating generated stories targeted at specific reader personas.

2. **Aspect-based pairwise evaluation**: The five subjective aspects (Interestingness, Adaptability, Surprise, Character Development, Ending) overlap substantially with story quality dimensions used in other papers in this collection (HANNA criteria, PDS framework). The pairwise comparison format with per-aspect winners provides a more interpretable evaluation signal than a single score.

3. **Data contamination warning**: The thorough contamination analysis is a cautionary finding for any project using LLM-as-judge evaluation -- GPT-4's evaluation accuracy drops dramatically (from 91% to 42.5%) when memorized plots are anonymized and summarized. This suggests that LLM evaluation of well-known stories/plots is unreliable and that evaluation benchmarks must include novel content.

4. **Reviewer profile as evaluation context**: The approach of conditioning evaluation on a reviewer profile could be adapted to create "reader persona" evaluators for story generation -- e.g., evaluating whether generated stories satisfy a target audience's preferences based on a small set of example preferences.

## Open Questions
- [ ] How does PerSE perform with more than 5 historical reviews, particularly with very long review histories?
- [ ] Can the approach be extended to evaluate longer-form content (full chapters/novels) rather than plot summaries?
- [ ] Would training on human-authored fiction evaluation data (rather than movie reviews) improve relevance for story generation evaluation?
- [ ] How stable are the learned preferences over time -- does temporal drift in reviewer taste degrade performance?
- [ ] Could the contamination mitigation strategies (anonymization + summarization) be applied as a standard preprocessing step for all LLM-based story evaluation?

## Related Work Worth Reading
- Yang et al. (2023) - DOC: Domain-specific Open-ended Creative writing benchmark (source of Per-DOC data)
- Kar et al. (2018, 2020) - MPST: Movie Plot Synopses with Tags (source of Per-MPST data)
- Chhun et al. (2022) - Story evaluation focusing on surprise and interestingness (related evaluation criteria)
- Kirk et al. (2023) - RLHF fine-tuning may not represent all human preferences (supports PerSE's motivation)
- Kang et al. (2023) - Personalization in LLM evaluation (concurrent/related work)

## Collection Cross-References

### Already in Collection
- **Chhun_2024_LLMStoryEvaluation** - Cited in PerSE for story evaluation criteria (surprise, interestingness). PerSE extends this by adding personalization.
- **Yang_2023_RLCD** - Related to DOC dataset used for Per-DOC; RLCD uses preference pairs for alignment which is conceptually similar to PerSE's pairwise evaluation.
- **Yang_2024_StoryEvaluationSurvey** - Survey covering story evaluation metrics; PerSE adds the personalization dimension missing from the survey's taxonomy.
- **Ismayilzada_2024_CreativeShortStoryEvaluation** - Studies creativity evaluation across LLMs and humans; PerSE's finding that different evaluators legitimately disagree supports this paper's expert vs non-expert divergence findings.
- **HarelCanada_2024_PsychologicalDepthScale** - PDS uses Mixture-of-Personas for LLM evaluation; PerSE provides a data-driven alternative to persona-based prompting for personalized evaluation.
- **Joshi_2025_CoKe** - CoKe provides aspect-level evaluation with keyword-guided rationales; PerSE provides complementary aspect-level evaluation conditioned on reviewer preferences.

### New Leads (Not Yet in Collection)
- Kang et al. (2023) - LLM personalization evaluation -- directly related concurrent work on personalized LLM assessment
- Kar et al. (2018, 2020) - MPST dataset -- source of movie plot synopses with reviewer tags, useful as evaluation corpus
- Kirk et al. (2023) - Analysis of RLHF's failure to represent diverse human preferences -- supports the case for personalized evaluation
- Kopf et al. (2023) - OpenAssistant / oasst-30b -- used for data anonymization and summarization pipeline

### Supersedes or Recontextualizes
- None -- this paper introduces a new evaluation dimension (personalization) rather than superseding existing work.
