# OpenMEVA: A Benchmark for Evaluating Open-ended Story Generation Metrics

**Authors:** Jian Guan, Zhexin Zhang, Zhuoer Feng, Zitao Liu, Wenbiao Ding, Xiaoxi Mao, Changjie Fan, Minlie Huang
**Year:** 2021
**Venue:** ACL 2021 (Long Paper)
**DOI/URL:** https://arxiv.org/abs/2105.08920

## One-Sentence Summary
OpenMEVA provides a comprehensive benchmark with two complementary test suites (MANS for human-judgment correlation and AUTOS for coherence/robustness probing) that reveals existing automatic metrics for open-ended story generation correlate poorly with human judgments, fail to recognize discourse-level incoherence, and lack inferential knowledge about causality and temporal relationships.

## Problem Addressed
Existing automatic metrics for evaluating open-ended story generation are assessed only via correlation with human judgments on manually annotated datasets, which suffers from innate data bias, annotation bias, and provides only a single aggregate statistic that cannot reveal which specific aspects a metric handles well or poorly. There is no standardized benchmark that comprehensively tests metric capabilities across multiple dimensions.

## Key Contributions
- **MANS (MANually annotated Stories)**: A dataset of 2x200x5 = 2,000 annotated machine-generated stories (from ROCStories and WritingPrompts) with human quality ratings on a 5-point Likert scale using a point-deduction policy across four error types (repetitive plots, unrelated events, conflicting logic, chaotic scenes), enabling correlation analysis with human judgments and generalization testing across models and datasets
- **AUTOS (AUTOconstructed Stories)**: A dataset of automatically perturbed human-written stories designed to test two capabilities: (a) discrimination -- distinguishing coherent from incoherent examples across 8 aspects (lexical repetition, semantic repetition, character behavior, common sense, consistency, relatedness, causal relationship, temporal relationship), and (b) invariance -- robustness to perturbations across 5 aspects (synonyms, paraphrases, punctuation, contraction, typos)
- **Comprehensive evaluation** of referenced metrics (BLEU, ROUGE-L, METEOR, BERTScore, embedding-based), unreferenced metrics (Perplexity via GPT-2, UNION), and hybrid metrics (RUBER-BERT, BLEURT) on both test suites
- **Key finding**: UNION outperforms other metrics in overall quality correlation on MANS; all metrics struggle with discourse-level incoherence (unrelatedness, conflicting logic); metrics that achieve insignificantly better scores in automatic evaluation can still perform significantly worse in human judgments

## Methodology

### MANS Construction
1. Use ROCStories (ROC) and WritingPrompts (WP) as source corpora
2. Split 90%/5%/5% for train/validation/test
3. Train five generation models: Seq2Seq, Fusion, Plan&Write, fine-tuned GPT-2, KnowledGe-enhanced GPT-2
4. Generate stories from test set inputs using nucleus sampling (p=0.9)
5. Crowdsource human annotations via Amazon Mechanical Turk (AMT):
   - Each HIT shows 7 stories: 5 generated + 1 human-written + 1 negative example
   - Workers rate overall quality on 1-5 Likert scale with point-deduction policy
   - Quality control: reject if human-written story rated < 4 or negative rated > 2
   - Filtered ~38.7% (ROC) and 75.4% (WP) of assignments
   - 5 valid ratings per story, averaged for final score
6. Stories delexicalized (names replaced with placeholders) per Guan et al. (2020)
7. ROC stories: ~250 words (9.26 avg input tokens, 39.54 avg reference tokens, 39.38 avg story tokens)
8. WP stories: ~250 words truncated (22.09 avg input tokens, 238.51 avg reference tokens, 232.51 avg story tokens)

### MANS Annotation Policy
- **Point deduction for errors**: repetitive plots, unrelated events, conflicting logic, chaotic scenes
- Deduction amounts: -1 or -2 per error type (see Figure 1 in paper)
- Krippendorff's alpha: 0.77 (ROC), 0.71 (WP) -- moderate inter-annotator agreement

### AUTOS Construction
Two test types:

**Discrimination Test** (8 coherence aspects):
| Aspect | Coherent Source | Incoherent Construction Method |
|--------|---------------|-------------------------------|
| Lexical Repetition | Human-written | Repeat 4-gram or sentence |
| Semantic Repetition | Human-written | Repeat paraphrase (back-translation, MoverScore>0.4, BLEU-1<0.6) |
| Character Behavior | Stories with passive voice/pronouns | Reorder subject/object, substitute pronouns |
| Common Sense | ConceptNet triples | Substitute 10% entities with ConceptNet neighbors |
| Consistency | Stories with negated words | Substitute antonyms, convert verb tense, insert/delete negated words |
| Relatedness | Weak token-level semantic relatedness | Substitute 25% nouns/verbs randomly, replace sentence randomly |
| Causal Relationship | Stories with causality words | Reorder cause/effect clauses, substitute causal antonyms |
| Temporal Relationship | Stories with time words | Reorder sequential events, substitute time-related antonyms |

**Invariance Test** (5 robustness aspects):
| Aspect | Perturbation |
|--------|-------------|
| Synonyms | WordNet synonym substitution |
| Paraphrases | Sentence paraphrase substitution |
| Punctuation | Delete inessential punctuation |
| Contraction | Contract/expand contractions |
| Typos | Swap/repeat/delete characters (<2% of words) |

- Ungrammatical examples filtered using a binary classifier trained on CoLA corpus (BERT-based, 82.90% accuracy on CoLA test)
- Grammar filter removes 21.69% (ROC) and 50.15% (WP) examples

### Evaluated Metrics

**(a) Referenced Metrics:** BLEU (geometric mean 1-4 gram), BERTScore-F1

**(b) Unreferenced Metrics:**
- PPL (P): Perplexity from pretrained GPT-2
- PPL (F): Perplexity from fine-tuned GPT-2 on training data
- R_u-BERT: Unreferenced RUBER with BERT embeddings
- UNION: Self-supervised coherence metric (Guan and Huang, 2020)

**(c) Hybrid Metrics:** RUBER-BERT (Ghazarian et al., 2019)

Note: Perplexity is negated (higher = better quality) following Guan and Huang (2020).

## Key Equations

No novel equations introduced. The paper uses standard Pearson correlation coefficients between metric scores and human judgments/binary labels.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Stories per dataset (MANS) | 200 test (1,000 total per dataset) | 200 unique inputs x 5 models |
| Annotators per story | 5 | After quality filtering |
| Likert scale | 1-5 | 5 = best quality |
| Krippendorff's alpha (ROC) | 0.77 | Moderate agreement |
| Krippendorff's alpha (WP) | 0.71 | Moderate agreement |
| Nucleus sampling p | 0.9 | For story generation |
| Story length (ROC) | ~250 words | 9.26 avg input tokens |
| Story length (WP) | ~250 words | 22.09 avg input tokens, truncated |
| Grammar classifier accuracy | 82.90% | CoLA-based BERT classifier |
| Grammar filter rate (ROC) | 21.69% | Examples removed from AUTOS |
| Grammar filter rate (WP) | 50.15% | Examples removed from AUTOS |
| MoverScore threshold (semantic repetition) | > 0.4 | For paraphrase selection |
| BLEU-1 threshold (semantic repetition) | < 0.6 | For paraphrase selection (low word overlap) |
| ConceptNet substitution rate | 10% | For common sense perturbation |
| Random word substitution rate | 25% | For relatedness perturbation |
| Typo modification rate | < 2% | Words modified for typo perturbation |

## Implementation Details
- Stories are delexicalized (names masked with placeholders) in ROC
- WP stories truncated to ~250 words from the beginning with correct sentence boundary
- Five generation models cover diverse architectures and quality levels for generalization testing
- AUTOS perturbations are designed to isolate single aspects per test example
- Quality control via point-deduction annotation policy with deductions for repetitive plots (-1/-2), unrelated events (-1/-2), conflicting logic (-1/-2), and chaotic scenes (-2)

## Figures of Interest
- **Fig 1 (page 2):** Manual annotation interface for MANS showing the HIT layout with 7 stories, rating scale, point-deduction reasons, and quality control mechanism
- **Fig 2 (page 5):** Scatter plots of human judgment difference vs. metric score difference showing that insignificant metric improvement can correspond to significant human judgment change (and vice versa), particularly problematic for BERTScore-F1 and RUBER-BERT
- **Table 1 (page 3):** Complete taxonomy of 8 discrimination test aspects with coherent/incoherent example construction methods
- **Table 3 (page 5):** Main correlation results on MANS -- UNION achieves best overall correlation on most subsets
- **Tables 4-5 (page 6):** Generalization results showing all metrics drop significantly when evaluated on different models or different datasets than trained on
- **Table 6 (page 7):** Discrimination test results on AUTOS -- metrics struggle with discourse-level aspects (relatedness, causal/temporal relationships)
- **Table 7 (page 7):** Invariance test results showing R_u-BERT has best robustness on average, PPL is not robust to synonym substitution

## Results Summary

### Correlation with Human Judgments (MANS, Table 3)
- **Best overall performers**: UNION (0.4119* ROC, 0.3256* WP), PPL-F (0.2817* ROC, 0.2952* WP)
- **Referenced metrics perform poorly**: BLEU (-0.0239 ROC, -0.0537 WP), BERTScore-F1 (0.1271* ROC, ~0.06 WP)
- **Unreferenced > referenced** for open-ended generation evaluation
- **PPL (F) > PPL (P)** on ROC but not WP, because ROC stories are artificially constructed
- R_u-BERT measures input-output relatedness only, insufficient for quality
- **Easier to recognize surface errors** (repetitive plots) than **global errors** (chaotic scenes)
- **Critical finding (Fig 2)**: Insignificant metric improvement can coincide with significant human judgment deterioration, especially for BERTScore-F1 and RUBER-BERT

### Generalization (Tables 4-5)
- **Model drift**: R_u-BERT only achieves good correlation on stories with poor relatedness (e.g., Seq2Seq); PPL (F) and UNION perform comparably across models
- **Dataset drift**: All metrics drop significantly in correlation when trained on one dataset and tested on the other; PPL (F) and UNION show smaller drops and are more generalizable
- **Conclusion**: Existing metrics fall short of generalization

### Coherence Judgment -- Discrimination (AUTOS, Table 6)
Four key findings:
1. **PPL ineffective for repetition errors** -- PPL (P) even has significantly negative correlation with lexical/semantic repetition labels
2. **PPL (F) and UNION have better average performance** than others
3. **Metrics recognize token/sentence-level incoherence** reasonably well (character behavior, common sense)
4. **Metrics struggle with discourse-level incoherence** -- difficulty recognizing inconsistent events, negated words, semantic relatedness across sentences, and causal/temporal relationships

### Robustness -- Invariance (AUTOS, Table 7)
- R_u-BERT has "best" robustness (smallest absolute correlation = less sensitive to perturbations) but this is because relatedness is barely affected by perturbations
- PPL is not robust to synonyms due to low-frequency word sensitivity
- UNION has better average robustness thanks to robust contextualized BERT representations
- All metrics are very sensitive to typos (< 2% word modification causes significant correlation changes)

## Limitations
- Annotation on overall quality only; individual aspect annotations (e.g., interestingness) are not collected because previous work found they are highly correlated (Novikova et al., 2017)
- AUTOS perturbations may not exhaustively cover all possible coherence aspects
- Grammar classifier may introduce bias by filtering legitimate but informal text
- Short stories only (~250 words); does not address long-form narrative evaluation
- Only English-language evaluation
- Models evaluated are from 2019-2020 era (pre-LLM); findings may not fully generalize to modern LLMs

## Testable Properties
- **Unreferenced metrics should outperform referenced metrics** on open-ended story generation evaluation (measured by Pearson correlation with human judgments)
- **Metrics that achieve higher discrimination correlation on aspect X should show lower invariance correlation on aspect X** (discrimination and robustness are complementary capabilities)
- **A good metric must correlate significantly (p<0.01) with human judgments** on the MANS overall quality ratings
- **If a metric cannot distinguish coherent from incoherent examples on a specific AUTOS aspect, it lacks the capability for that aspect** (correlation with binary labels near zero)
- **Model generalization test**: A metric trained/tuned on model A's output should maintain significant correlation when evaluated on model B's output
- **Dataset generalization test**: A metric trained on ROC should maintain significant correlation when tested on WP (and vice versa)

## Relevance to Project
OpenMEVA provides a concrete evaluation framework for assessing the quality of automatically generated stories. For the metanovel project, it is relevant in several ways:
1. **Metric selection guidance**: The finding that unreferenced metrics (especially UNION and PPL from fine-tuned GPT-2) outperform referenced metrics (BLEU, ROUGE, BERTScore) for story evaluation informs which automatic metrics to use when evaluating generated narratives
2. **Coherence aspect taxonomy**: The 8 discrimination aspects (lexical repetition, semantic repetition, character behavior, common sense, consistency, relatedness, causal relationship, temporal relationship) serve as a checklist of coherence dimensions that a story generation system should be evaluated against
3. **Robustness awareness**: The 5 invariance aspects warn that metrics can be fragile to surface perturbations, which matters when comparing stories that differ in minor stylistic ways
4. **Key gap identified**: Discourse-level incoherence (unrelatedness, conflicting plot, causal/temporal errors) is the hardest problem for existing metrics -- this is exactly the kind of error that matters most for multi-agent story generation where different agents may produce inconsistent content
5. **Evaluation pitfall**: The finding that insignificant metric improvement can mask significant human judgment change (and vice versa) warns against relying solely on automatic metrics for comparing generation systems

## Open Questions
- [ ] How do modern LLM-as-judge approaches (GPT-4, Claude) compare to the metrics evaluated here on MANS/AUTOS?
- [ ] Can the AUTOS construction methodology be extended to long-form narratives (1000+ words)?
- [ ] Does the UNION metric scale to evaluating longer stories beyond 250 words?
- [ ] How would the discrimination test results change if discourse-level perturbations were made more subtle?

## Related Work Worth Reading
- Guan and Huang (2020) -- UNION: self-supervised metric for evaluating open-ended story generation (best performer in this benchmark)
- Sellam et al. (2020) -- BLEURT: learning robust metrics for text generation
- Ghazarian et al. (2019) -- RUBER-BERT: better automatic evaluation of open-domain dialogue with contextualized embeddings
- Ribeiro et al. (2020) -- CheckList: behavioral testing of NLP models (inspiration for the AUTOS methodology of testing specific capabilities)
- Holtzman et al. (2020) -- The curious case of neural text degeneration (nucleus sampling used in story generation)

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** -- comprehensive survey of story evaluation metrics including the ones tested here; OpenMEVA provides the empirical benchmark that the survey references
- **Chhun_2024_LLMStoryEvaluation** -- evaluates LLMs as story evaluators on the HANNA benchmark; OpenMEVA evaluates traditional metrics on a different benchmark with complementary findings
- **Joshi_2025_CoKe** -- proposes Chain-of-Keyword for aspect-level story evaluation; OpenMEVA's AUTOS tests provide a complementary approach to aspect-level metric assessment
- **Ismayilzada_2024_CreativeShortStoryEvaluation** -- evaluates creativity in short stories; OpenMEVA focuses on coherence/quality rather than creativity

### New Leads (Not Yet in Collection)
- Guan and Huang (2020) -- UNION metric paper -- relevant as the best-performing metric in this benchmark; would provide implementation details for the self-supervised coherence metric
- Tao et al. (2018) -- RUBER: An unsupervised method for automatic evaluation of open-domain dialog systems -- foundational unreferenced evaluation approach
- Holtzman et al. (2020) -- Neural text degeneration / nucleus sampling -- widely used in story generation

### Supersedes or Recontextualizes
- None identified -- OpenMEVA is complementary to existing evaluation papers in the collection rather than superseding them
