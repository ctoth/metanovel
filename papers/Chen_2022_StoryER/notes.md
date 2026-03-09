# StoryER: Automatic Story Evaluation via Ranking, Rating and Reasoning

**Authors:** Hong Chen, Duc Minh Vo, Hiroya Takamura, Yusuke Miyao, Hideki Nakayama
**Year:** 2022
**Venue:** EMNLP 2022
**DOI/URL:** https://arxiv.org/abs/2210.08459

## One-Sentence Summary
StoryER provides a preference-aware story evaluation framework with a Longformer-Encoder-Decoder model that jointly predicts preference scores (Ranking), aspect-specific ratings with confidence (Rating), and natural language evaluative comments (Reasoning), trained on 100k ranked story pairs and 46k aspect-annotated ratings.

## Problem Addressed
Existing automatic story evaluation methods focus on lexical coherence (BLEU, ROUGE) or unreferenced coherence scores (UNION, MANPLTS), but deviate from human preference. Upvote-based story ranking on platforms like Reddit reflects what readers actually prefer, but no prior method uses this signal systematically. Additionally, no prior framework provides multi-aspect ratings AND natural language explanations alongside a preference score.

## Key Contributions
- Novel task formulation: StoryER decomposes story evaluation into three subtasks -- Ranking (preference score), Rating (aspect confidence + rating), and Reasoning (comment generation)
- A large-scale dataset comprising (i) 100k pairwise ranked story pairs from WritingPrompts and (ii) 46k aspect rating and reasoning annotations via AMT crowd-sourcing
- 10 predefined aspect categories discovered via LDA topic modeling on reader comments, organized into three groups: Structure (opening/beginning, middle/twist/flow, ending), Writing Style (character shaping, scene description), Type (heartwarming/romance, sad/tragedy, horror/scary, funny/comedy, novelty/fiction)
- A joint multitask Longformer-Encoder-Decoder architecture where the encoder handles Ranking + Rating and the decoder handles Reasoning, with joint training improving all tasks
- Empirical demonstration that preference-aware evaluation and coherence-based evaluation capture different quality dimensions, with a hybrid model (Ours(N)) showing potential to unify both

## Methodology

### Architecture
- Base model: Longformer-Encoder-Decoder (LED) pre-trained from Huggingface
- **Encoder**: Processes story text, uses [CLS] token feature with sigmoid + linear layer to predict preference score $p_s$; two additional linear layers predict aspect confidence $\mathbf{a}^c$ and aspect ratings $\mathbf{a}^r$
- **Decoder**: Generates natural language comments conditioned on aspect name + story text (concatenated with `<sep>` token)
- Shared encoder parameters between the preference score branch and the aspect rating/comment branches

### Task 1: Preference Score Prediction (Ranking)
Trained using margin ranking loss on pairs of highly-upvoted ($s_{high}$, upvotes >= 50) and lowly-upvoted ($s_{low}$, upvotes <= 0) stories from the same prompt:

$$\mathcal{L}_{p_s} = \max(0, \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{low}}) - \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{high}}) + m)$$
where $\mathbf{W}_{p_s}$ is a linear layer, $\mathbf{v}_s$ is the story feature, $\sigma(\cdot)$ is sigmoid, and $m$ is the margin.

Extended version with negative samples (machine-generated stories from UNION/MANPLTS):
$$\mathcal{L}_{\text{pref}} = \max(0, \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{low}}) - \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{high}}) + m)$$
$$\mathcal{L}_{\text{coh}} = \max(0, \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{neg}}) - \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{low}}) + m)$$
$$\mathcal{L}_{p_s} = \mathcal{L}_{\text{pref}} + \mathcal{L}_{\text{coh}}$$

### Task 2: Aspect Confidence and Rating Prediction (Rating)
- Confidence scores: $\mathbf{a}^c = \text{softmax}(\mathbf{W}_{a^c}\mathbf{v}_s)$ -- which aspects are relevant to this story
- Aspect ratings: $\mathbf{a}^r = \sigma(\mathbf{W}_{a^r}\mathbf{v}_s)$ -- normalized score for each relevant aspect

Confidence loss (multi-class cross-entropy):
$$\mathcal{L}_{a^c} = -\sum_{k=1}^{K} \mathbf{y}_{a^c}[k] \log \mathbf{a}^c[k]$$

Rating loss (binary cross-entropy per selected aspect):
$$\mathcal{L}_{a^r} = -\sum_{k \in M_s} \mathbf{y}_{a^r}[k] \log \mathbf{a}^r[k] + (1 - \mathbf{y}_{a^r}[k]) \ast \log(1 - \mathbf{a}^r[k])$$

where $M_s$ is the set of aspects selected for story $\mathbf{s}$, $K = 10$ aspects.

Constraint: $\sum_{k=1}^{K} a_k^c = 1$ (confidence sums to 1), $a_k^r \in [0, 1]$ (ratings normalized).

### Task 3: Comment Generation (Reasoning)
Input: aspect category name + `<sep>` + story text, fed to same encoder with shared parameters.
Decoder generates comment via MLE:

$$\mathcal{L}_c(p_\theta) = -\sum_{t=1}^{|\mathbf{c}|} \log p_\theta(\mathbf{c}_t \mid \mathbf{a}, \mathbf{s}, \mathbf{c}_{<t})$$

### Joint Training
Total loss:
$$\mathcal{L} = \mathcal{L}_{p_s} + \mathcal{L}_{a^c} + \mathcal{L}_{a^r} + \mathcal{L}_c$$

## Key Equations

Eq. 1 -- Preference score margin ranking loss:
$$\mathcal{L}_{p_s} = \max(0, \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{low}}) - \sigma(\mathbf{W}_{p_s}\mathbf{v}_{s_{high}}) + m)$$

Eq. 2 -- Extended loss with negative samples:
$$\mathcal{L}_{p_s} = \mathcal{L}_{\text{pref}} + \mathcal{L}_{\text{coh}}$$

Eq. 3 -- Aspect confidence loss:
$$\mathcal{L}_{a^c} = -\sum_{k=1}^{K} \mathbf{y}_{a^c}[k] \log \mathbf{a}^c[k]$$

Eq. 4 -- Aspect rating loss:
$$\mathcal{L}_{a^r} = -\sum_{k \in M_s} \mathbf{y}_{a^r}[k] \log \mathbf{a}^r[k] + (1 - \mathbf{y}_{a^r}[k]) \log(1 - \mathbf{a}^r[k])$$

Eq. 5 -- Comment generation loss (MLE):
$$\mathcal{L}_c = -\sum_{t=1}^{|\mathbf{c}|} \log p_\theta(\mathbf{c}_t \mid \mathbf{a}, \mathbf{s}, \mathbf{c}_{<t})$$

Eq. 6 -- Joint loss:
$$\mathcal{L} = \mathcal{L}_{p_s} + \mathcal{L}_{a^c} + \mathcal{L}_{a^r} + \mathcal{L}_c$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of aspects | $K$ | - | 10 | - | Determined via LDA cluster validation |
| Batch size | - | - | 16 | - | Training hyperparameter |
| Margin | $m$ | - | 0.3 | 0.2-1.0 (searched in steps of 0.1) | Margin ranking loss |
| Learning rate | - | - | 4e-6 | 4e-4 to 4e-7 | With linear warmup + decay |
| Training iterations | - | - | 20k | - | ~10 hours on 8x NVIDIA A100 |
| Epochs on ranking data | - | - | 5 | - | On 100k story ranking data |
| Story word count range | - | words | - | 200-800 | Stories filtered to this range |
| Upvote threshold (high) | - | - | >= 50 | - | For positive stories in ranking pairs |
| Upvote threshold (low) | - | - | <= 0 | - | For negative stories in ranking pairs |
| Comment softmax threshold | - | - | 0.9 | - | Filter comments with no aspect category score exceeding this |
| Comment word count range | - | words | - | 15-50 | Retained comments after filtering |
| Aspect rating scale | - | - | 1-5 | 1-5 | AMT annotation scale (poor to good), normalized to 0-1 |
| Confidence sum constraint | $\sum a_k^c$ | - | 1 | - | Softmax ensures this |

## Implementation Details
- Pre-trained LED from Huggingface (https://huggingface.co/transformers/model_doc/led.html)
- Training: 8 NVIDIA A100 GPUs, ~10 hours
- Each iteration uses two pairs: one from 100k ranking data, one from 46k aspect data
- AdamW optimizer (Loshchilov and Hutter, 2018)
- Learning rate: warmup in first epoch, linear decay afterward
- Results averaged from best of 3 models with same structure, different seeds
- Margin hyperparameter searched: $m \in \{0.2, 0.3, ..., 1.0\}$ with step 0.1
- Learning rate searched: $\{4\text{e-}4, 4\text{e-}5, 4\text{e-}6, 4\text{e-}7\}$
- Aspect category classification model: RoBERTa-large (Liu et al., 2019) with linear projection on [CLS] token, 20 epochs, learning rate 4e-5
- Comment sentiment analysis: same RoBERTa-large structure, scale 1-5 (definitely negative to definitely positive)

### Dataset Construction
- **100k Story Ranking Data**: 63,929 unique stories from WritingPrompts (prior to 03/2020), filtered to 200-800 words, paired by prompt (high upvotes >= 50, low upvotes <= 0). Split: 5892 prompts train, 2280 val, 2280 test.
- **46k Aspect Rating & Reasoning Data**: 5,964 unique stories annotated on AMT. Workers select 3-5 aspects, rate 1-5, write comments explaining ratings. 9,112 submissions total (~1.53 annotations/story). After augmentation with filtered WP meta comments: 45,948 comments for 12,669 stories. Split 8:1:1.

### 10 Aspect Categories
Discovered via LDA (optimal at 10 topics) on uncategorized WP comments:
1. **Structure**: opening/beginning, middle/twist/flow, ending
2. **Writing Style**: character shaping, scene description
3. **Type**: heartwarming/touching (Romance), sad/crying/tragedy (Tragedy), horror/scary (Horror), funny/hilarious/laugh (Comedy), novelty/good idea/brilliant (Fiction)

## Figures of Interest
- **Fig 1 (page 0):** Overview comparing existing coherence-based evaluation (UNION) vs. StoryER's preference-based evaluation with aspect ratings and comments
- **Fig 2 (page 1):** WritingPrompt dataset with metadata (left) and StoR3 data collection template (right) showing aspect selection, rating, and comment annotation
- **Fig 3 (page 3):** Model architecture -- encoder predicts preference score/confidence/rating; decoder generates comments
- **Fig 4 (page 11):** Website demo showing overall score and top-5 aspects ranked by importance with generated comments
- **Fig 5 (page 12):** Correlation between upvote count and aspect ratings (human vs. model) -- all aspects statistically significant
- **Fig 6 (page 13):** Aspect category classification accuracy bar chart (~80% for most categories except ending and heartwarming)

## Results Summary

### Preference Score Prediction (Table 3)
- **Pairwise Ranking Accuracy**: StoryER 73.93% vs PPL 61.80%, UNION 48.74%, MANPLTS 53.08%
- **Human-written story correlation** (WP_200): Spearman rho = 0.583*, Kendall tau = 0.422*
- **Scary stories correlation** (SCARY_200): Spearman rho = 0.578*, Kendall tau = 0.420*
- **Machine-generated preference** (PREF_200): Spearman rho = 0.343*, Kendall tau = 0.234*
- **Coherence evaluation** (COH_200): Spearman rho = 0.747*, Kendall tau = 0.536* (with negative sample training)
- * denotes p <= 0.01

### Key insight: preference-based and coherence-based evaluation are distinct dimensions
- UNION/MANPLTS perform well on COH_200 but poorly on preference tasks (WP_200, SCARY_200)
- StoryER performs well on preference tasks but initially poorly on coherence
- Hybrid model (Ours(N)) incorporating negative samples bridges the gap

### Ablation (Table 4)
- Joint training with all components ($p_s + a + c + N$) achieves best ranking accuracy (73.93) and WP_200 correlation (0.583)
- Aspects (a) improve SCARY_200 correlation; comments (c) improve WP_200 Dis
- Data augmentation significantly boosts performance vs. using only original collected data

### Aspect Evaluation (Table 5)
- Joint training improves both confidence recall (R@1: 19.94, R@3: 52.68, R@5: 79.64) and rating correlation (Spearman 0.248*, Kendall 0.185*)

### Comment Evaluation (Table 6, Table 10)
- Joint training improves both automatic metrics (PPL: 7.06, BLEU: 8.60, METEOR: 16.76, ROUGE: 18.88, CIDER: 7.99) and human evaluation (Overall: 49.40, Rel(story): 72.93, Rel(aspect): 82.83, Rel(rating): 58.33)
- Kappa coefficient 0.4-0.6 (moderate annotator agreement)

### Domain Transfer (Table 7)
- Model shows significant domain shift: low scores on stories from other domains (fairy tales, childbook, bookcorpus)
- Writing style differences across domains mislead the model

## Limitations
1. Significant domain shift: model trained on WritingPrompts stories from one platform; generalizing to other story types/domains requires massive annotations across platforms
2. Upvote counts influenced by prompt topic; model trained on story pairs within same prompt, so cannot compare stories from different topics
3. Joint training improves individual tasks implicitly but how to explicitly use aspect ratings and comments in preference scoring remains an open challenge

## Testable Properties
- Preference score $p_s$ output by sigmoid: $p_s \in [0, 1]$
- Confidence scores sum to 1: $\sum_{k=1}^{K} a_k^c = 1$ (softmax constraint)
- Aspect ratings are bounded: $a_k^r \in [0, 1]$ (sigmoid output)
- Pairwise ranking: for two stories from the same prompt, if story A has more upvotes than B, StoryER should predict $p_s(A) > p_s(B)$ (73.93% accuracy on test set)
- Ranking loss requires margin $m > 0$ between high and low story scores
- All 10 aspect ratings should show statistically significant correlation with upvote counts (confirmed in Fig 5, p <= 0.01)
- Comment generation: generated comments should be relevant to both the story and the specified aspect (82.83% agreement on Rel(aspect))

## Relevance to Project
StoryER provides two directly applicable contributions for the metanovel project:

1. **Evaluation framework**: The 10 predefined aspect categories (opening, middle/twist/flow, ending, character shaping, scene description, and 5 genre-type aspects) provide a ready-made multi-dimensional evaluation rubric for generated stories. The preference-based scoring approach aligns better with reader experience than coherence-only metrics.

2. **Benchmark dataset**: The StoryER dataset (100k ranked pairs + 46k aspect annotations) serves as a training/evaluation resource for building story evaluation components. The Joshi_2025_CoKe paper in this collection already uses StoryER as its primary benchmark.

3. **Architecture pattern**: The joint encoder-decoder architecture that simultaneously predicts quality scores and generates explanatory comments could be adapted for evaluator agents in a multi-agent story generation pipeline, providing both numerical quality signals and natural language feedback for iterative revision.

## Open Questions
- [ ] How well does the model transfer to long-form stories (novels, multi-chapter narratives) vs. the 200-800 word stories it was trained on?
- [ ] Can the 10 aspects be extended or adapted for different narrative forms (screenplays, interactive fiction)?
- [ ] The paper notes domain shift as a major limitation -- has this been addressed in follow-up work?
- [ ] How does StoryER compare to more recent LLM-as-judge approaches (GPT-4, Claude) on the same evaluation tasks?

## Related Work Worth Reading
- Guan and Huang (2020) - UNION: unreferenced metric for open-ended story evaluation
- Ghazarian et al. (2021) - MANPLTS: plot-guided adversarial evaluation of stories
- Fan et al. (2018, 2019) - WritingPrompts dataset and hierarchical story generation
- Beltagy et al. (2020) - Longformer: the base architecture used in StoryER

## Collection Cross-References

### Already in Collection
- **Joshi_2025_CoKe** - uses StoryER as its primary benchmark; achieves human-level Pearson rho (0.290) on StoryER with 58x fewer parameters than GPT-3.5
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey covering StoryER among other evaluation methods
- **Chhun_2024_LLMStoryEvaluation** - tests LLMs as story evaluators on the HANNA benchmark; complementary to StoryER's approach
- **HarelCanada_2024_PsychologicalDepthScale** - PDS provides alternative evaluation dimensions (authenticity, empathy, engagement) that complement StoryER's 10 aspects
- **Guan_2020_UNION** - UNION unreferenced metric; the primary coherence-based baseline that StoryER compares against (Table 3)
- **Guan_2021_OpenMEVA** - OpenMEVA benchmark for evaluating story generation metrics; source of negative story data used in StoryER training

### New Leads (Not Yet in Collection)
- Ghazarian et al. (2021) - MANPLTS for plot-guided adversarial story evaluation; both baseline and source of negative training samples
- Fan et al. (2018) - Hierarchical neural story generation; source of the WritingPrompts dataset
- Beltagy et al. (2020) - Longformer architecture; base model for StoryER

### Supersedes or Recontextualizes
- Contextualizes **Joshi_2025_CoKe**: StoryER is the benchmark that CoKe improves upon, so understanding StoryER's aspect categories and evaluation methodology is necessary to fully appreciate CoKe's contribution.
