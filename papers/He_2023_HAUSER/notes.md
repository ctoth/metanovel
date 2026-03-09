# HAUSER: Towards Holistic and Automatic Evaluation of Simile Generation

**Authors:** Qianyu He, Yikai Zhang, Jiaqing Liang, Yuncheng Huang, Yanghua Xiao, Yunwen Chen
**Year:** 2023
**Venue:** arXiv (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2306.07554
**Code:** https://github.com/Abbey4799/HAUSER

## One-Sentence Summary
This paper provides a holistic evaluation framework (HAUSER) with five criteria across three perspectives and automatic metrics for each, specifically designed to evaluate the quality of generated similes -- transferable as a methodology for evaluating figurative language quality in story generation.

## Problem Addressed
Existing automatic metrics (BLEU, ROUGE, BERTScore, Perplexity) are inadequate for evaluating simile generation (SG) because they: (1) do not specifically attend to simile components (topic, vehicle, property, event), (2) cannot handle the open-ended nature of SG where multiple valid outputs exist for one input, and (3) sentence-level semantic metrics lose to n-gram metrics when applied to SG, suggesting that simile-specific evaluation requires component-level analysis.

## Key Contributions
- A holistic evaluation system with five criteria from three perspectives: **Quality** (relevance, logical consistency, sentiment consistency), **Creativity**, and **Informativeness**
- Automatic metrics for each criterion that significantly outperform prior metrics in correlation with human ratings
- Extensive experiments validating metric effectiveness including ablation studies, hyperparameter analysis, and reference dataset size effects
- A case study showing the metrics can guide a retrieval-based generation method to improve simile quality

## Methodology

### Simile Components
A simile has four components (Hanks, 2013):
- **Topic** (t): the subject being compared (a.k.a. tenor)
- **Vehicle** (v): what it's compared to
- **Property** (p): the shared attribute
- **Event**: the context/action ("is" in "Love is like a red rose")

### Three Perspectives, Five Criteria

**Perspective 1: Quality** -- overall quality of the generated simile, combining three sub-criteria:

1. **Relevance** (r): Whether topic and vehicle share properties. Foundation is that a simile compares two things via shared properties (Paul, 1970).

2. **Logical Consistency** (c_l): Whether the generated simile is logically consistent with the literal sentence it was generated from. The SG task polishes literal text without altering semantics (Tversky, 1977).

3. **Sentiment Consistency** (c_s): Whether the generated simile preserves the sentiment polarity of the original sentence. Similes generally transmit sentiment polarity (Qadir et al., 2015).

**Perspective 2: Creativity** -- Whether the vehicle is novel/uncommon for the given topic.

**Perspective 3: Informativeness** -- Whether the vehicle has rich content (more descriptive words).

### Metric Design

The metrics rely on:
- **MAPS-KB** (He et al., 2022): A million-scale probabilistic simile knowledge base with 4.3 million simile triplets from 70GB corpora, providing frequency and plausibility metrics for each (topic, property, vehicle) triplet
- **MNLI model** (roberta-base_mnli_bc): For logical consistency via entailment/contradiction detection
- **SST-2 model** (distilbert-base-uncased-finetuned-sst-2-english): For sentiment polarity classification

## Key Equations

### Relevance Score (Eq. 1-3)

Full form using property knowledge:
$$r = \frac{1}{m_p} \sum_{(t,v) \in s} \sum_{(t,p,v) \in \mathcal{G}_{(t,v)}} P_e(t,v)$$
Where $P_e(t,v)$ is the probability that simile components $(t,v)$ share properties in the context of simile sentence $e$.

Approximation using frequency information from MAPS-KB:
$$r = \frac{1}{m_p} \sum_{(t,v) \in s} \sum_{(t,p,v) \in \mathcal{G}_{(t,v)}} n(t,p,v) \cdot \mathcal{P}(t,p,v)$$
Where $\mathcal{G}_{(t,v)}$ is the set of triplets containing $(t,v)$ pair, $n$ is frequency, $\mathcal{P}$ is plausibility from MAPS-KB.

Simplified approximation (without property knowledge):
$$r \approx \frac{1}{m_p} \sum_{(t,v) \in s} n(t,v)$$
Where $n(t,v)$ is the co-occurrence count of the (topic, vehicle) pair in large-scale simile sentences.

### Logical Consistency Score (Eq. 4)
$$c_l = 1 - P(h_{<l,s>} = c)$$
Where $P(h_{<l,s>} = c)$ is the probability that the MNLI model predicts the relation between the literal sentence $l$ and simile $s$ to be *contradiction*.

### Sentiment Consistency Score (Eq. 5)
$$c_s = P(h_s = a) - P(h_l = a)$$
Where $a$ is the sentiment polarity of the literal sentence predicted by the SST-2 model. $P(h_s = a)$ and $P(h_l = a)$ are the probabilities for simile $s$ and literal sentence $l$ respectively.

**Important:** Only text up to the first vehicle is input for the simile, and text up to the first event for the literal sentence, to avoid confounding from multiple topic-vehicle pairs.

### Normalized Relevance (Eq. 6)
$$r'_i = \frac{r_i - min(\mathcal{R})}{max(\mathcal{R}) - min(\mathcal{R})}$$
Normalizes across simile candidates for the same literal text ($\mathcal{R} = \{r_1, r_2, ..., r_m\}$).

### Quality Score (Eq. 7)
$$\mathcal{Q}_i = \alpha \cdot r'_i + \beta \cdot c'_{li} + \gamma \cdot c'_{si}$$
Where $\alpha$, $\beta$, $\gamma$ are hyperparameters. Best combination: $(\alpha, \beta, \gamma) = (3/6, 2/6, 1/6)$.

### Creativity Score (Eq. 8)
$$\mathcal{C}_i = -log(\frac{1}{m_v} \sum_{v \in s} N_v + 1)$$
Where $N_v$ is the frequency of vehicles appearing in the corpora (from MAPS-KB), $m_v$ is the number of vehicles extracted from simile $s$. Log transformation reduces influence of extreme values.

Vehicle frequency (Eq. 9):
$$N_v = \sum_{(t,p,v) \in \mathcal{G}_v} n(t,p,v)$$

### Informativeness Score
$$\mathcal{I}_i = \frac{1}{m_v} \sum_{v \in s} \text{len}(v)$$
Average word length of extracted vehicles from simile $s$.

### NDCG Formulation (Eq. 10-11, Appendix B)
$$\text{NDCG}(k) = \frac{\text{DCG}(\mathcal{O}_{\text{hypo}}, k)}{\text{DCG}(\mathcal{O}_{\text{ref}}, k)}$$
$$\text{DCG}(\mathcal{O}, k) = \sum_{i=1}^{k} \frac{\mathcal{O}[\mathcal{I}(i)]}{log_2(1+i)}$$

### Plausibility (MAPS-KB, Appendix D)
$$\mathcal{P}(t,p,v) = 1 - \prod_{i=1}^{\eta} (1 - S(s_i, t, p, v))$$
Where $S(s_i, t, p, v) = P(p | s_i, t, p, v)$ is the confidence score of each simile instance during generation and $\eta$ is the number of simile instances supporting the triplet $(t, p, v)$.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Relevance weight | $\alpha$ | - | 3/6 | [1/12, 5/6] | Best quality combination [7] |
| Logical consistency weight | $\beta$ | - | 2/6 | [1/12, 5/6] | Second most important |
| Sentiment consistency weight | $\gamma$ | - | 1/6 | [1/12, 5/6] | Least important sub-metric |
| BART learning rate | - | - | 4e-5 | - | For SG model fine-tuning |
| BART batch size | - | - | 16 | - | |
| BART max seq length | - | - | 128 | - | |
| BART epochs | - | - | 10 | - | |
| Referenced dataset size threshold | - | - | ~10k | 10-100k | Where creativity metric converges |
| Quality NDCG@k | k | - | 1,3 | - | Recommendation task |
| Creativity NDCG@k | k | - | 1,3 | - | |
| Number of raters per perspective | - | - | 3 | - | |
| Rating scale | - | - | 1-5 | - | 1=worst, 5=best |

## Implementation Details

### Data
- **Training set**: 139k simile sentence pairs
- **Validation set**: 2.5k pairs
- **Test set**: 2.5k pairs
- Source: Large-scale English simile dataset from He et al. (2022), containing 524k simile sentences labeled with topic and vehicle
- Simile components extracted and cleaned using rules from He et al. (2022)

### SG Model
- Fine-tuned **BART** (Lewis et al., 2020) for literal sentence polishing
- Encoder input: simile sentence $s$ rewritten to drop comparator "like" and vehicle
- Decoder target: the simile sentence
- Linking verbs (be, seem, turn) removed from simile sentences as they become meaningless without the vehicle
- RTX 3090 GPU, HuggingFace Transformers

### Evaluation Pipeline
1. Extract simile components (topic, vehicle) from generated similes using rules
2. For **relevance**: Look up (topic, vehicle) frequency and plausibility in MAPS-KB
3. For **logical consistency**: Input <literal text up to first event, simile up to first vehicle> into MNLI model, get contradiction probability
4. For **sentiment consistency**: Input text up to first vehicle (simile) / first event (literal) into SST-2 model, compare predicted polarities
5. For **creativity**: Count vehicle frequency in MAPS-KB, apply negative log transform
6. For **informativeness**: Measure average word length of vehicles
7. Normalize relevance, logical consistency, sentiment consistency across candidates for same literal text
8. Combine into Quality score with weights (3/6, 2/6, 1/6)

### External Resources
- **MAPS-KB**: Million-scale simile KB with 4.3M triplets from 70GB corpora
- **roberta-base_mnli_bc**: SOTA on GLUE MNLI at time of submission
- **distilbert-base-uncased-finetuned-sst-2-english**: Most downloaded SST-2 model on HuggingFace at time of submission
- **NLTK**: For BLEU, METEOR implementation
- **rouge**: For Rouge metrics
- **bert_score**: For BERTScore

### Human Evaluation Protocol
1. Raters provided background on similes, components, task definition, criteria motivation
2. 20-sample calibration set for inter-rater agreement before formal labeling
3. Three raters per perspective (quality, creativity, informativeness), rating 1-5
4. Difficult pairs (lacking context) specifically labeled by raters
5. Inter-rater filtering: Hold out one rater's ratings, compute correlations, take average or maximum
6. Final dataset: 150 simile candidates from 44 literal sentences (after filtering difficult pairs)

## Figures of Interest
- **Fig 1 (page 0):** Example showing BLEU picks wrong best simile vs. HAUSER matching human judgment
- **Fig 2 (page 2):** Full framework architecture showing metric computation pipeline for all five criteria
- **Fig 3 (page 5):** Scatter plots of correlation between automatic metrics and human ratings for quality -- HAUSER shows tighter clustering around regression line
- **Fig 4 (page 7):** Quality metric correlation with different hyperparameter combinations and referenced dataset sizes
- **Fig 5 (page 8):** Creativity metric correlations -- HAUSER w/ log shows tighter distribution than prior diversity metrics
- **Fig 6 (page 8):** Creativity correlation vs. reference corpus size; informativeness vs. human ratings
- **Fig 7 (page 8):** Pair-wise independence of quality, creativity, informativeness metrics

## Results Summary

### Quality Evaluation (Table 3)
- HAUSER Quality: Pearson 0.320 (+6.5%), Spearman 0.292 (+5.9%) -- best among all metrics
- Prior best: METEOR at Pearson 0.234, Spearman 0.233
- Sentence-level metrics (BERTScore, Perplexity) perform *worse* than n-gram metrics
- Ablation: Removing relevance causes largest drop; all three sub-metrics contribute

### Quality Ranking (Table 4)
- HAUSER Quality: HR@1=0.457, HR@3=0.848, nDCG@1=0.915, nDCG@3=0.937, MRR=0.688
- Substantial improvement over all prior metrics on ranking task

### Hyperparameter Sensitivity (Table 5, Fig 4)
- Best $(\alpha, \beta, \gamma)$ combination is [7] = (3/6, 2/6, 1/6)
- Relevance is the most important sub-metric, but too much weight is detrimental
- Correlation grows with referenced dataset size, converging around 10k-100k similes

### Creativity Evaluation (Table 6)
- HAUSER Creativity: Pearson 0.592 (+27.3%), Spearman 0.645 (+26.6%) -- massive improvement
- Prior best: Dist3 at Pearson 0.299, Spearman 0.379
- Log transformation is essential (without it: Pearson drops from 0.592 to 0.394)
- Referenced corpus of ~10k similes achieves comparable performance to full MAPS-KB

### Creativity Ranking (Table 7)
- HAUSER Creativity: HR@1=0.629, nDCG@1=0.944, nDCG@3=0.976, MRR=0.784
- Outperforms all prior diversity metrics by large margins

### Informativeness
- Pearson 0.798, Spearman 0.882 with human ratings -- very strong correlation
- Simple metric (average vehicle word length) yet highly effective

### Inter-Metric Independence (Table 8)
- Quality & Creativity: Pearson -0.116, not significant
- Quality & Informativeness: Pearson -0.040, not significant
- Creativity & Informativeness: Pearson 0.652, significant
- Confirms the three perspectives are largely independent, validating the holistic approach

### Case Study (Section 5, Table 11)
- Applied HAUSER to rerank candidates from a BM25 retrieval-based generation method
- HAUSER ranking more closely matches human ranking than original method ranking
- Demonstrates generalizability across generation methods

## Limitations
- Applying a million-scale simile KB or large-scale simile sentences as reference makes the metric significantly more correlated with human ratings, but this is a strong resource requirement
- Authors acknowledge their metrics are slightly lower than metrics based on only a few references for some settings, though they note this is a dataset limitation that can be addressed
- The metrics currently focus on English simile generation specifically
- Sentiment consistency is least important of the three quality sub-metrics, raising questions about whether it's worth the computational cost
- The paper does not address metaphor or other figurative language beyond similes

## Testable Properties
- **Relevance normalization range**: $r'_i \in [0, 1]$ after min-max normalization across candidates
- **Quality score is a convex combination**: $\alpha + \beta + \gamma = 1$ and all weights $\geq 0$
- **Creativity is non-positive**: $\mathcal{C}_i = -\log(\frac{1}{m_v}\sum N_v + 1) \leq 0$ since the argument to log is $\geq 1$
- **Informativeness is non-negative**: $\mathcal{I}_i \geq 0$ since it's average word length
- **Logical consistency is bounded**: $c_l \in [0, 1]$ since it's $1 - P(\text{contradiction})$
- **Increasing relevance weight improves quality correlation up to (3/6, 2/6, 1/6)**: Beyond this, performance declines
- **Log transformation improves creativity metric**: Pearson increases from 0.394 to 0.592
- **Metric independence**: Quality and Creativity should have weak/no correlation; Creativity and Informativeness should correlate moderately

## Relevance to Project
HAUSER provides a transferable methodology for evaluating figurative language in generated stories. For the metanovel project:

1. **Simile evaluation in generated text**: The five-criterion framework could be adapted to evaluate the quality of similes and metaphors in LLM-generated narratives, checking whether figurative language is relevant, logically consistent, sentiment-appropriate, creative, and informative.

2. **Component-level evaluation pattern**: The insight that evaluation should attend to the *components* of a figurative expression (not just surface text similarity) generalizes beyond similes -- any structured language construct (dialogue, description, conflict setup) benefits from decomposed evaluation.

3. **Knowledge-base-grounded creativity metric**: The idea of measuring creativity as inverse frequency in a large reference corpus is applicable to evaluating novelty of narrative elements (plot devices, character archetypes, setting choices) against a corpus of existing fiction.

4. **Multi-perspective independence**: The demonstration that quality, creativity, and informativeness are largely independent dimensions validates the need for multi-criteria evaluation in story generation (not just coherence or "overall quality").

5. **Weighted combination of sub-metrics**: The $\alpha r' + \beta c'_l + \gamma c'_s$ pattern with tuned weights provides a template for combining multiple quality signals into a single score.

## Open Questions
- [ ] Could the MAPS-KB or a similar knowledge base be applied to evaluate figurative language in longer narrative passages, not just individual simile sentences?
- [ ] How well do the logical consistency and sentiment consistency metrics generalize to metaphors, personification, and other figurative devices?
- [ ] Is the creativity metric (inverse vehicle frequency) susceptible to gaming by using rare but nonsensical vehicles?
- [ ] What is the inter-annotator agreement for the three perspectives independently? (Paper reports agreement improved after filtering, but baseline numbers are moderate)

## Related Work Worth Reading
- He et al., 2022. "MAPS-KB" -- the million-scale simile knowledge base underlying the relevance and creativity metrics
- Chakrabarty et al., 2020; 2022. Simile generation task definition and datasets
- Zhang et al., 2021; Lai and Nissim, 2022. Prior SG evaluation and datasets
- Pang et al., 2020. Logical consistency metric for dialogue generation, adapted here
- Celikyilmaz et al., 2020. Survey of evaluation for NLG tasks -- context for this work
- Tevet and Berant, 2021. Distinct n-grams diversity metrics used as creativity baselines

## Collection Cross-References

### Already in Collection
- **Chhun_2024_LLMStoryEvaluation** -- also addresses automatic evaluation of creative text using LLM judges; HAUSER's decomposed multi-criteria approach complements the LLM-as-evaluator findings
- **Yang_2024_StoryEvaluationSurvey** -- comprehensive evaluation survey; HAUSER's simile-specific metrics fill a gap in figurative language evaluation not covered by the survey's general metrics
- **Ismayilzada_2024_CreativeShortStoryEvaluation** -- uses diversity metrics (Self-BLEU, Distinct n-grams) that HAUSER's creativity metric substantially outperforms for simile evaluation; suggests HAUSER-style component-aware metrics could improve story creativity evaluation
- **HarelCanada_2024_PsychologicalDepthScale** -- multi-component evaluation framework (5 components) parallels HAUSER's multi-criteria approach; both validate that single-score evaluation misses important dimensions
- **Joshi_2025_CoKe** -- aspect-level story evaluation using keyword-guided rationales; HAUSER's component-level evaluation is a related decomposition strategy

### New Leads (Not Yet in Collection)
- Celikyilmaz et al. (2020) -- "Evaluation of text generation: A survey" -- comprehensive NLG evaluation survey
- Hanks (2013) -- Linguistic theory of simile components (topic, vehicle, property, event)
- Qadir et al. (2015) -- Sentiment in figurative language, relevant for understanding emotional impact of literary devices in stories
- Tevet and Berant (2021) -- Evaluating creativity of open-ended text generation, applicable to story creativity metrics

### Supersedes or Recontextualizes
- None -- HAUSER addresses a specific niche (simile evaluation) not directly covered by any existing paper in the collection
