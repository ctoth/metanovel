# What Makes a Good Story and How Can We Measure It? A Comprehensive Survey of Story Evaluation

**Authors:** Dingyi Yang, Qin Jin
**Year:** 2024
**Venue:** arXiv preprint (submitted to ACM Computing Surveys based on formatting)
**DOI/URL:** https://arxiv.org/abs/2408.14622

## One-Sentence Summary
A comprehensive survey that catalogs storytelling tasks, defines human evaluation criteria for stories, proposes a taxonomy of automatic evaluation metrics (traditional and LLM-based), and benchmarks their correlation with human judgments on story evaluation datasets.

## Problem Addressed
Story evaluation is harder than other NLG evaluation tasks because it demands assessment of complex narrative qualities (coherence, character development, interestingness, empathy, surprise) beyond just fluency and accuracy. Existing evaluation criteria are vague and inconsistent across studies, and traditional lexical metrics like BLEU/ROUGE show poor correlation with human story quality judgments. There was no unified survey organizing the full landscape of story evaluation methods.

## Key Contributions
- Summarizes existing storytelling tasks across three modalities: text-to-text, visual-to-text, and text-to-visual
- Identifies and defines 16+ human evaluation criteria for stories in a hierarchical structure (Table 3), addressing the problem of vague/inconsistent criteria across papers
- Proposes a comprehensive taxonomy of evaluation metrics (Figure 2) organized by: method type (lexical, embedding, probability, generative, trained), reference dependency (reference-based vs. reference-free), and model scale (traditional vs. LLM-based)
- Catalogs 9 story evaluation benchmark datasets with their formats, criteria coverage, and sizes (Table 4)
- Maps which metrics evaluate which story aspects (Table 5) -- a practical cross-reference
- Benchmarks metric performance on OpenMEVA (Figure 4) and multi-aspect evaluation datasets (Figure 5), showing correlation with human judgments
- Discusses human-AI collaborative evaluation and collaborative story generation evaluation
- Identifies 8 future research directions

## Methodology
This is a survey paper, not a methods paper. The organizational approach is:

1. **Task taxonomy:** Story generation tasks categorized by modality (text-to-text, visual-to-text, text-to-visual) with datasets listed in Table 2
2. **Evaluation criteria synthesis:** Analyzed criteria from existing research and story generation papers, producing a unified table of aspects and definitions (Table 3)
3. **Metric taxonomy:** Organized metrics along two axes:
   - Implementation method: lexical-based, embedding-based, probability-based, generative-based, trained
   - Model scale: traditional (Section 5) vs. LLM-based (Section 6)
4. **Empirical benchmarking:** Computed Pearson correlations on OpenMEVA and Kendall correlations on multi-aspect benchmarks between automatic metrics and human ratings

## Key Equations
The paper presents training loss functions for trained evaluation metrics:

**Story Generation Loss (for probability/generative-based training):**
$$\mathcal{L}_{gen} = -\frac{1}{k}\sum_{t=1}^{k} \log p(y_t | y < t; \theta)$$
where $\theta$ are the generative model parameters.

**Discriminative/Contrastive Loss:**
$$\mathcal{L}_{dis} = \max(0, \delta - f(y^+) + f(y^-))$$
where $\delta$ is a margin threshold, $y^+$ is the positive sample, $y^-$ is the negative sample.

**Classification Loss:**
$$\mathcal{L}_{cls} = -\mathcal{S}_c \cdot \log f(y)$$
where $\mathcal{S}_c$ is a one-hot encoded ground truth vector.

**Regression Loss:**
$$\mathcal{L}_{regress} = ||\mathcal{S} - f(y)||^2$$

**Cross-Entropy Loss (for generative evaluation):**
$$\mathcal{L}_{CE} = -\frac{1}{l}\sum_{t=1}^{l} \log p(\mathcal{ST}_t | \mathcal{ST} < t, y; \theta)$$

## Parameters
Not applicable (survey paper).

## Implementation Details

### Story Evaluation Criteria (Table 3 - key aspects)
| Aspect | Definition |
|--------|-----------|
| Relevance | Whether story is relevant to and reasonably reflects the source input |
| Fluency | Grammatically correct, non-repetitive, proper language usage |
| Coherence | Well-structured, logically connected (sub-aspects: cohesion, consistency, implicit relevance) |
| Completeness | Covers all underlying concepts; has a clear/rational ending |
| Clarity | Clear and easy to understand, no confusing/ambiguous elements |
| Commonsense | Adheres to commonsense knowledge (physical entities, social interactions) |
| Informativeness/Complexity | Rich and detailed information supporting world-building |
| Character Development | Well-developed, engaging, believable, relatable characters |
| Interestingness/Engagement | Highly enjoyable, rich details engaging senses and imagination |
| Empathy | Arouses emotional experience, passion |
| Surprise | Creates suspense and surprise |

Additional criteria not in the table: Style, Controllable Accuracy, Toxicity, Naturalness/Human-likeness, Non-Hallucination, Visual Quality.

### Metric Taxonomy (Figure 2)
**Traditional metrics (Section 5):**
- Lexical-based: BLEU, ROUGE, METEOR, CIDEr, SPICE (reference-based); Distinct-n, Self-BLEU, Repetition metrics, Unique Verbs (reference-free)
- Embedding-based: BERTScore, MoverScore, SMS, S+WMS, BaryScore, DepthScore, InfoLM; TAACO 2.0 (reference-free)
- Probability-based: Perplexity, BARTScore, CTRLEval
- Trained: RUBER, RUBER-BERT, BLEURT, COMET/COMET22, UNION, MANPLTS, NOV_COHERENCE, NSP, Ending ACC

**LLM-based metrics (Section 6):**
- Embedding-based: CosineSimilarity-ada-002-embedding
- Probability-based: GPTScore, DELTASCORE, Implicit/Explicit Score, Likelihood-Bias-Mitigation
- Generative-based: PORTIA, G-EVAL, FairEval, ICE, BSM, WideDeep, COAScore, CheckEval, ChatEval, MATEval, SCALEEVAL; UniEval, InstructScore (reference-based)
- Trained: PandaLM, Prometheus, Shepherd, Auto-J, CritiqueLLM, JudgeLM, TIGERScore, COHESENTIA, PERSE

### Key Benchmark Datasets (Table 4)
| Dataset | Story Type | #Stories | Aspects |
|---------|-----------|----------|---------|
| OpenMEVA | Model-Generated | 2,000 | REL, FLU, COH, COMM |
| HANNA | Model-Generated | 1,056 | REL, COH, EMP, SUR, INT, INF |
| StoryER-Scale | Human-Written | 12,669 | COH, END, STY, CHA, EMP |
| Per-MPST | Human-Written Movie Plot | 981 | INT, ADAP, SUR, CHA, END |
| Per-DOC | Human-Written Novel Plot | 596 | INT, ADAP, SUR, CHA, END |
| COHESENTIA | Model-Generated | 500 | COH |

## Results Summary

### Overall Quality Evaluation (Figure 4 - Pearson correlation on OpenMEVA)
- **Reference-based:** BLEU and ROUGE show very low correlation with human ratings. COMET22 and UniEval (trained on human evaluation benchmarks) show the best correlations (~45-55 Pearson). BLEURT and BERTScore_ref also perform reasonably.
- **Reference-free:** GPTScore_ref (GPT-based) and Implicit/Explicit Score (GPT) achieve highest correlations. Among open-source, Union and COMETKiwi perform comparably. TigerScore and Auto-J show competitive results.

### Sub-Aspect Evaluation (Figure 5 - Kendall correlation)
- UniEval and Auto-J perform comparably or better than ChatGPT on specific aspects
- GPT-3.5 with detailed instructions improves substantially over default GPT-3.5
- DeltaScore shows strong performance on certain aspects
- LLM-based methods are currently the best proxy for human evaluation, but still struggle with interestingness

### Key Findings
1. Reference-based metrics still have significant value, especially for longer stories where they can match at plot-level
2. Traditional lexical metrics (BLEU, ROUGE) are poor for story evaluation
3. Trained metrics on human evaluation benchmarks (COMET22, UniEval) outperform some LLM-based reference metrics
4. LLM-based generative methods provide interpretable reasoning but suffer from format bias, position bias, knowledge bias, and likelihood bias
5. Decomposing evaluation into sub-tasks improves performance
6. Multi-agent debate among LLMs enhances evaluation reliability

## Limitations
- Authors acknowledge that evaluation of subjective aspects (interestingness, empathy, surprise) remains difficult even for LLMs
- Long story evaluation (>10K tokens) is largely unsolved
- LLM-based metrics suffer from four biases: format bias, position bias, knowledge bias, likelihood bias
- Personalized evaluation (accounting for individual reader preferences) is under-explored
- Most benchmarks are limited to short stories from ROCStories/WritingPrompts
- Human evaluation is expensive, subjective, and inconsistent between annotators
- The survey focuses primarily on English-language evaluation

## Relevance to Metanovel

This paper is directly foundational for Metanovel's evaluation pipeline:

1. **Evaluation criteria taxonomy (Table 3):** Provides a ready-made checklist of what to evaluate in generated stories -- coherence, character development, interestingness, empathy, surprise, etc. This can inform both automated quality gates during generation and final evaluation.

2. **Metric selection guidance:** The benchmarking results (Figures 4-5) indicate which metrics to adopt:
   - For automated quality checks during generation: CTRLEval (reference-free, measures coherence/consistency/relevance), GPTScore, or DELTASCORE
   - For final evaluation: G-EVAL or COAScore (chain-of-aspect scoring) with LLM judges
   - For coherence specifically: COHESENTIA or NOV_COHERENCE

3. **Multi-agent evaluation:** The survey describes multi-agent debate frameworks (ChatEval, SCALEEVAL, MATEval) where different LLM agents evaluate and debate story quality. This aligns with Metanovel's multi-agent architecture -- evaluation agents could be part of the generation pipeline.

4. **Hierarchical evaluation maps to hierarchical generation:** The paper discusses outline generation as a two-step process. Evaluation at each level (outline quality, scene quality, prose quality) uses different metrics -- this maps to Metanovel's planning/generation stages.

5. **Collaborative evaluation:** The COEVAL approach (LLM evaluates first, human reviews ~20% of results) could be a practical quality assurance model for Metanovel output.

6. **Long story evaluation gap:** The paper identifies evaluating stories >10K words as an open problem. This is exactly Metanovel's domain (novel-length fiction), indicating that novel evaluation strategies will need to be developed.

7. **Character development metrics:** The survey identifies character development as a key differentiator of story evaluation from generic NLG evaluation. Metanovel's multi-agent character system needs character-specific evaluation.

## Open Questions
- [ ] How well do the recommended metrics (UniEval, Auto-J, G-EVAL) perform on novel-length (40K+ word) fiction?
- [ ] Can the hierarchical evaluation criteria be adapted into a scoring rubric for automated quality gates at each stage of Metanovel's generation pipeline?
- [ ] PERSE focuses on personalized evaluation -- could reader persona profiles be used to guide Metanovel's generation toward specific audience preferences?
- [ ] What is the practical cost/latency of running LLM-based evaluation (e.g., G-EVAL, COAScore) as a quality gate during multi-agent generation?
- [ ] How should evaluation metrics differ for outline-level vs. scene-level vs. prose-level quality in a hierarchical generation system?

## Related Work Worth Reading
- **HANNA** (Chhun et al., 2022) - Benchmark with multi-aspect human annotations for story evaluation
- **OpenMEVA** (Guan et al.) - Most-cited story evaluation benchmark dataset
- **COHESENTIA** (Chhun et al.) - Coherence-specific evaluation benchmark with sentence-level scoring
- **PERSE** (Wang et al.) - Personalized story evaluation considering reader preferences
- **G-EVAL** (Liu et al.) - LLM-based evaluation with chain-of-thought
- **COAScore** (Chen et al.) - Chain-of-aspects scoring for stories
- **UniEval** - Unified evaluation across multiple aspects, strong benchmark performance
- **DELTASCORE** (Xie et al.) - Perturbation-based evaluation measuring quality through degradation sensitivity
- **TIGERScore** (Jiang et al.) - Error analysis based evaluation with detailed error annotations
- **COEVAL** (Li et al.) - Human-AI collaborative evaluation framework
- **Auto-J** (Li et al.) - Evaluation expert model with referable criteria per task
- **SCALEEVAL** (Chern et al.) - Multi-agent debate meta-evaluation framework
- **CTRLEval** (Ke et al.) - Reference-free metric using text infilling for coherence/consistency/relevance
- **MANPLTS** (Ghazarian et al.) - Plot-level coherence classifier using negative sampling

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** - cited as [199] (Wang You et al., 2023) for evaluation-guided iterative plan extraction for long-form narrative text generation

### Now in Collection (previously listed as leads)
- **Chhun_2022_HANNA** — HANNA benchmark: 1,056 stories annotated on 6 criteria (Relevance, Coherence, Empathy, Surprise, Engagement, Complexity) with meta-evaluation of 72 automatic metrics. Confirms Yang's finding that automatic metrics correlate poorly at story-level.
- **Guan_2021_OpenMEVA** — OpenMEVA benchmark: probes 8 coherence discrimination aspects and 5 robustness invariance aspects. Confirms discourse-level coherence as the critical gap Yang identifies.
- **Wang_2023_PerSE** — PerSE: personalized story evaluation accounting for reader preferences. Directly addresses the personalized evaluation open problem Yang identifies.
- **Xie_2023_DeltaScore** — DeltaScore: perturbation-based reference-free metric for 5 aspects. Outperforms metrics Yang surveys on story-level Kendall correlation.

### New Leads (Not Yet in Collection)
- Ke et al. (2022) [77] - CTRLEval reference-free metric for coherence/consistency/relevance
- Liu et al. (2023) [107] - G-EVAL: LLM-based evaluation with chain-of-thought
- Zhong et al. (2022) [208] - UniEval: unified multi-dimensional evaluator for text generation

### Supersedes or Recontextualizes
- None identified. This is a survey paper that provides evaluation context for all other papers in the collection, but does not supersede or correct any specific prior work.

---

**See also:** Yunusov_2024_MirrorStories - provides empirical evidence for the "personalized evaluation" open problem identified in this survey: human-LLM evaluator correlation on personalness is very low (Spearman's rho=0.08), confirming that LLMs are poor proxies for subjective personalization judgments

**See also:** Subbiah_2024_ReadingSubtext - provides empirical evidence that trained metrics (UniEval, AlignScore) and LLM-based evaluators show weak or no correlation with expert writer judgments on fiction summarization, challenging this survey's finding that these metrics best correlate with human judgment; the discrepancy appears when evaluating literary fiction with domain experts rather than general annotators

### Conceptual Links (not citation-based)
- **Liu_2026_NarrativeTheoryLLMSurvey** — (Strong) Complementary survey: Yang catalogs evaluation metrics and their correlations with human judgments, while Liu surveys the narrative theories underlying what should be evaluated. Liu's recommendation to develop per-attribute theory-based metrics rather than holistic benchmarks directly validates Yang's multi-dimensional evaluation taxonomy approach.
