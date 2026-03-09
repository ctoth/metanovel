# CoKe: Customizable Fine-Grained Story Evaluation via Chain-of-Keyword Rationalization

**Authors:** Brihi Joshi, Sriram Venkatapathy, Mohit Bansal, Nanyun Peng, Haw-Shiuan Chang
**Year:** 2025
**Venue:** arXiv preprint (arXiv:2503.17136)
**DOI/URL:** https://arxiv.org/abs/2503.17136

## One-Sentence Summary
CoKe is a fine-grained story evaluation method that generates keyword sequences before free-text rationales to guide aspect-level rating predictions, achieving human-level performance on StoryER with drastically fewer parameters than GPT-4.

## Problem Addressed
Evaluating creative writing by LLMs is challenging because: (1) it is inherently subjective with multiple annotators having diverse preferences, (2) Chain-of-Thought (CoT) reasoning causes an objective mismatch between generating fluent explanations and predicting accurate ratings (the model optimizes for coherent rationales rather than accurate scores), and (3) existing approaches either require expensive large LLMs or fail to capture the diversity of human annotator opinions. The paper specifically targets the problem that standard CoT approaches generate "fluent-looking" explanations that lead to biased (often positive) rating predictions rather than accurate ones.

## Key Contributions
- **Chain-of-Keyword (CoKe) approach**: Generates a sequence of keywords before generating free-text rationales, reducing objective mismatch between explanation generation and score prediction
- **Multiple keyword sequence sampling**: Instead of one rationale, samples N candidate keyword sequences and averages scores across them to simulate annotator diversity and better estimate the population average
- **Human-level performance**: Fine-tuned models on StoryER reach human-level Pearson's rho (0.290 for CoKe vs 0.290 for Human) while significantly outperforming GPT-4 (which achieves ~0.0912 Pearson's rho with CoT)
- **Parameter efficiency**: Best CoKe configuration uses T5-3B rationalizer + DeBERTa-V3-Small scorer (~58x fewer parameters than GPT-3.5)
- **Human evaluation**: Validates that CoKe with keyword-guided generation provides 20-25% relative improvement over No Rationalization baseline on Mechanical Turk

## Methodology

### Task Setup
Given a story s, an aspect a (e.g., "character shaping", "ending", "scene description"), the task is to predict a Likert rating (1-5) that approximates the average rating from multiple human annotators for that story-aspect pair. The aspect can focus on semantic or literary features of the story.

### Architecture
CoKe consists of two components:
1. **Rationalizer** (theta_R): A seq2seq language model fine-tuned to generate rationales. Given an aspect-story-explanation-rating tuple, it first generates extracted keyword sequence K(e_i), then generates the free-text explanation e_i conditioned on the keywords.
2. **Scorer** (theta_S): A regression model fine-tuned to predict a floating-point score. Given aspect-story-keyword-rationale triplets as input, it predicts the rating.

### Training
- **Rationalizer training**: Given training tuple {s, a, e_i, r_i}, extract keywords from the annotator-written explanation e_i, then train the rationalizer to first generate the keyword sequence K(e_i) before generating the explanation e_i. Input template: `<aspect> story: <story>, <key1, key2, ..., keyp> rationale: <natural language explanation>`
- **Scorer training**: Given the story s, aspect a, and extracted keyword sequence K(e_i), the scorer predicts the rating. Loss function is mean squared error.
- **Keyword extraction**: Uses TextRank (or YAKE, KeyBERT as alternatives) to extract keywords from annotator explanations. N-gram range: 1-3. Top 10 keywords extracted.

### Inference
At inference time, CoKe:
1. Generates multiple candidate keyword sequences using the rationalizer (g_theta_R)
2. For each keyword sequence, generates a free-text explanation (for interpretability)
3. Feeds each keyword sequence to the scorer to get individual predictions
4. Averages scores across N candidate generations to produce the final score

### Score Aggregation Formula

$$
\hat{R}_{s,a} = \text{Avg}_{(s_j, a_j)} \left[ \frac{1}{N} \sum_{i=1}^{N} \mathcal{F}_{\theta_S}(s_j, a_j, K_i) \right]
$$

Where $(s_j, a_j)$ is a testing example from $D_{Te}$.

Since finding all possible $K_i$ is not feasible, Monte Carlo simulation over a set number of samples N is used to estimate the expectation.

## Key Equations

$$
\hat{R}_{s,a} = \text{Avg}_{(s_j, a_j)} \left[ \frac{1}{N} \mathcal{F}_{\theta_S}(s_j, a_j, K_i) \right] \quad (1)
$$

Where:
- $\hat{R}_{s,a}$ = predicted rating for story s on aspect a
- $N$ = number of candidate keyword sequences sampled
- $\mathcal{F}_{\theta_S}$ = scorer model
- $K_i$ = i-th sampled keyword sequence

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| N (candidate generations) | N | count | 100 | 10-100 | Number of keyword sequences sampled at inference |
| Keyword n-gram range | - | n-grams | 1-3 | - | Both keywords and keyphrases extracted |
| Top keywords extracted | - | count | 10 | - | Per annotator explanation |
| Likert rating scale | - | score | - | 1-5 | 1=Very Poor, 5=Very Good |
| Train batch size | - | count | 4 | - | For fine-tuning |
| Eval batch size | - | count | 4 | - | - |
| Max epochs | - | count | 25 | - | Best checkpoint by validation loss |
| Learning rate | - | float | 3e-5 | - | Fixed scheduler |
| Max token length | - | tokens | 1024 | - | For LLM generations |
| Temperature | - | float | 1 | - | For all LLM generations (GPT-3.5, LLaMA, Mistral) |
| GPU | - | - | Quadro RTX 6000 | - | Single GPU |
| Training time | - | hours | 4 | - | For rationalizer and scorer |

## Implementation Details

### Model Configurations (Best: CoKe)
- **Rationalizer**: T5-3B (best), also tested T5-Small, DeBERTa-V3-Small
- **Scorer**: DeBERTa-V3-Small (best), also tested T5-Small
- **Keyword extractor**: TextRank (best), also tested YAKE and KeyBERT
- **Score normalization**: Min-max normalization to range [0, 1], where max=5 and min=1

### Pipeline Steps
1. **Keyword extraction** from annotator explanations using TextRank (ngrams 1-3, top 10)
2. **Rationalizer fine-tuning** on aspect-story-keyword-explanation tuples (seq2seq)
3. **Scorer fine-tuning** on aspect-story-keyword tuples to predict rating (regression, MSE loss)
4. **Inference**: Sample N keyword sequences from rationalizer, score each, average

### Input Format for Rationalizer
Template: `<aspect> story: <story>,` followed by output `<key1, key2, ..., keyp> rationale: <natural language explanation>`

### Input Format for Scorer
Template: `<aspect>: <aspect> story: <story> keywords: <key1, key2, ...> and the loss function is MSE`

### Keyword Extraction Methods Tested
- **TextRank** (Mihalcea and Tarau, 2004): Best performing, uses graph-based ranking
- **YAKE** (Campos et al., 2020): Yet Another Keyword Extractor
- **KeyBERT** (Grootendorst, 2020): BERT-based keyword extraction
- Keyword extractor choice affects performance: TextRank > YAKE/KeyBERT

### Dataset: StoryER
- Extends WritingPrompts (Fan et al., 2018) with aspect-level annotations
- 10 fixed aspects rated per story (but not all aspects annotated for all stories)
- Multiple annotators per story-aspect pair
- Likert scale: 1-5
- Split: Train 17982, Dev 4496, Test 5631
- Aspects include: Ending (19.91%), Character Shaping (18.20%), Scene Description (14.81%), Middle/Twist/Flow (14.11%), Opening/Beginning (12.90%), Novellas (9.90%), Funny/Hilarious/Laugh (4.08%), Horror/Scary (2.94%), Sad/Crying/Tear (1.62%), Heartwarming/Touch (1.48%)

### Evaluation Metrics
- **Pearson's rho** (primary): Correlation coefficient between predicted and actual ratings
- **MSE**: Mean Squared Error
- **F1-Score**: Binarized score values thresholded at 0.5
- Report metrics per aspect, average over 40 aspects (as in Wang et al., 2022)
- ICC (Intraclass Correlation Coefficient) used for annotator agreement analysis

### Baselines Compared
- **LLM prompting**: GPT-3.5, GPT-4-CoT, GPT-3.5-CoT-SC (Self-Consistency)
- **Supervised fine-tuning**: T5-Small, DeBERTa-V3-Small with/without various rationale settings
- **Human performance**: "Human Predicting Human" variant (randomly select one annotator's rating to predict others)

## Figures of Interest
- **Fig 1 (page 2):** Overview comparing CoKe to other approaches on cost, audience-orientation, keyword-guided, and opinion diversity axes
- **Fig 2 (page 3):** ICC annotator agreement scores across aspects in training set, showing high subjectivity ("heartwarming" has highest agreement ~0.4, most aspects at 0.1-0.3)
- **Fig 3 (page 4):** Full CoKe architecture diagram showing training (keyword extraction from explanations + rationalizer/scorer training) and inference (generate keywords, generate explanations, predict scores) pipelines
- **Fig 4 (page 7):** Pearson's rho vs N (number of candidate generations) showing improvement with more diversity up to N=100; also shows adding keywords and explanation both help
- **Fig 5 (page 8):** Keyword visualization - scatter plot showing keyword frequency in generated sequences vs. average rating for "heartwarming/touch" aspect, demonstrating that annotator-provided keywords correlate better with ratings than baselines
- **Fig 6 (page 14):** Distribution of annotator ratings in training set (roughly uniform 1-5 with slight peaks at 3-4)
- **Fig 7 (page 14):** Distribution of annotator ratings across different aspects
- **Fig 8 (page 17):** Diagram of three human performance calculation methods (Optimal Prediction, Majority Voting, Human Predicting Human)
- **Table 1 (page 5):** Main results - CoKe achieves Pearson's rho 0.290, MSE 0.0912, F1 0.6309 vs Human 0.290, 0.0912, 0.6434
- **Table 2 (page 6):** Ablation study showing importance of keywords, multiple generations, rationalizer size

## Results Summary

### Main Results (Table 1)
| Method | Pearson's rho | MSE | F1 |
|--------|--------------|-----|-----|
| GPT-3.5 | 0.0420 | 0.5172 | 0.2277 |
| GPT-3.5 CoT | 0.1140 | 0.2705 | 0.4351 |
| GPT-4 CoT | 0.1003 | 0.8039 | 0.4563 |
| GPT-3.5 CoT SC Mean | 0.1383 | 0.1970 | 0.5267 |
| Mistral-7B-Instruct CoT 5-shot | 0.0096 | 0.5059 | 0.3760 |
| T5-Small (SFT, no rationale) | 0.0872 | 0.1620 | 0.5647 |
| DeBERTa-V3-Small (SFT) | 0.0779 | 0.1118 | 0.5773 |
| T5-Small CoT | 0.0876 | 0.1608 | 0.5625 |
| **CoKe (Ours)** | **0.2842** | **0.0912** | **0.6309** |
| Human | 0.290 | 0.0912 | 0.6434 |

### Key Findings
- CoKe achieves 2x boost in Pearson's rho correlation over GPT-4 CoT
- CoKe reaches human-level performance (0.290 vs 0.290 Pearson's rho)
- CoKe uses ~58x fewer parameters than GPT-3.5
- Increasing N (number of candidate keyword generations) improves Pearson's rho up to ~100
- Keywords matter more than free-text explanations for score prediction: removing keywords from scorer input degrades to 0.0192 Pearson's rho, while removing explanation text has minimal effect
- TextRank keyword extraction outperforms YAKE and KeyBERT
- Self-Consistency (SC) methods help but CoKe outperforms SC by a significant margin

### Ablation Findings (Table 2)
- **No Rationalizer**: Using only scorer with aspect-story pairs (no keywords) is significantly worse
- **Varying rationale types**: Keywords + Explanation (CoKe) > Keywords only > Explanation only > No rationale
- **SFT-to-CoT transition**: Fine-tuning an explanation model then adding a scorer (T5-Small CoT) does not improve over SFT alone, but generating keywords first then scoring does
- **T5-Small ProbAvg**: Averaging based on token probabilities of each score works but is slightly worse than CoKe's sampling approach
- **Rationalizer size matters**: T5-3B > T5-Small for rationalizer, with DeBERTa-V3-Small as scorer being the best combination

### Human Evaluation (Section 5.1)
- 100 story-aspect pairs evaluated on Amazon Mechanical Turk
- 2 annotators per pair
- CoKe with keyword-guided generation achieves 20-25% relative improvement in Pearson's Correlation Score over No Rationalization baseline

## Limitations
- Focused only on the fine-grain story evaluation task; unclear if CoKe improves CoT for other subjective evaluation tasks (e.g., humor judging)
- Evaluation dataset (StoryER) is limited in size; hard to know if similar improvements hold for other story types
- Scaling rationalizer size helps but returns plateau; did not evaluate performance with rationalizers larger than 3B
- Experiments conducted before 2024; did not evaluate against large reasoning models like o1 or o3
- CoKe still relies on the quality of the rationales generated; if the model hallucinates rationales, the downstream scoring could be affected
- The keyword extraction step is extractive (from existing annotations); at inference time, keywords are generated, which could introduce distribution shift

## Testable Properties
- **Increasing N improves correlation**: Pearson's rho should monotonically increase (or at least not decrease) as N (number of sampled keyword sequences) increases from 1 to ~100
- **Keywords > Explanations for scoring**: Scorer with keywords only should outperform scorer with explanations only (keywords capture salient concepts; explanations can be biased)
- **CoKe SD > baseline SD**: The standard deviation of predicted ratings from CoKe (with keyword extraction enabled) should be larger than from models without keyword extraction, indicating greater rating diversity
- **Aspect-specific ICC bounds**: ICC scores for story evaluation aspects should be in [0.0, 0.5] range, reflecting the inherent subjectivity of the task
- **Averaging over multiple generations converges**: Score predictions should stabilize as N increases, with diminishing marginal improvements beyond N~50-100

## Relevance to Project
CoKe is directly relevant to the metanovel project's evaluation needs. It provides:
1. **A fine-grained, aspect-level evaluation framework** for stories that goes beyond holistic quality scores - aspects like character shaping, scene description, ending quality, middle/twist/flow map directly to narrative quality dimensions needed for evaluating generated stories
2. **A practical approach to handling evaluator subjectivity** by sampling multiple keyword-guided rationales and averaging, which is critical for creative writing where there is no single "correct" rating
3. **A cost-effective alternative to GPT-4 judging** - CoKe achieves human-level performance with small models (T5-3B + DeBERTa-V3-Small), making it feasible to evaluate stories at scale during development iteration
4. **The keyword-as-intermediate-representation pattern** could be adapted for self-evaluation in story generation pipelines, where generated stories are scored on specific aspects before proceeding to the next chapter or revision

## Open Questions
- [ ] How does CoKe perform on longer stories (novel chapters vs. short WritingPrompts stories)?
- [ ] Can the keyword extraction approach be extended to evaluate multi-chapter coherence or character consistency across scenes?
- [ ] Would training on a dataset with more diverse aspects (beyond StoryER's 10) improve generalization?
- [ ] How sensitive is performance to the keyword extractor choice at training time vs. inference time?
- [ ] Can CoKe's keyword-first approach be combined with LLM-as-judge frameworks (G-EVAL, Auto-J) for a hybrid approach?

## Related Work Worth Reading
- Chen et al., 2022 - **StoryER**: The benchmark dataset used; fine-grained story evaluation with aspect-level ratings from multiple annotators
- Wang et al., 2022 - **Self-Consistency (SC)**: The baseline approach for sampling multiple CoT rationales and aggregating
- Wei et al., 2023 - **Chain-of-Thought prompting**: The foundation that CoKe improves upon
- Zhong et al., 2022 - **UniEval**: Unified multi-dimensional evaluator for text generation
- Xie et al., 2023 - **DeltaScore**: Evaluating story generation with differentiating perturbations
- Kirk et al., 2024; Florian et al., 2024 - Aspect-based story evaluation methods cited as related

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; CoKe addresses the fine-grained evaluation gap identified in that survey
- **Ahuja_2025_FlawedFictions** - evaluates LLM narrative reasoning failures; CoKe could complement by providing aspect-level scores for consistency dimensions

### New Leads (Not Yet in Collection)
- Chen et al., 2022 - **StoryER benchmark** - the primary evaluation dataset; critical for anyone building story evaluation systems
- Wang et al., 2022 - **Self-Consistency** - foundational technique for diverse reasoning sampling
- Zhong et al., 2022 - **UniEval** - unified multi-dimensional text evaluation (referenced in Yang_2024_StoryEvaluationSurvey as well)
- Xie et al., 2023 - **DeltaScore** - perturbation-based story evaluation

### Supersedes or Recontextualizes
- None. CoKe is a novel approach that complements rather than supersedes existing evaluation methods in the collection.
