# LOT: A Story-Centric Benchmark for Evaluating Chinese Long Text Understanding and Generation

**Authors:** Jian Guan, Zhuoer Feng, Yamei Chen, Ruilin He, Xiaoxi Mao, Changjie Fan, Minlie Huang
**Year:** 2022
**Venue:** Transactions of the Association for Computational Linguistics (TACL), Volume 10
**DOI/URL:** https://arxiv.org/abs/2108.12960 | https://github.com/thu-coai/LOT-LongLM

## One-Sentence Summary

LOT provides a four-task Chinese benchmark (two understanding, two generation) built on human-written stories for evaluating fundamental long-text modeling abilities, accompanied by LongLM, an encoder-decoder pretraining model trained on 120GB of Chinese novels.

## Problem Addressed

Existing NLP benchmarks focus on understanding or generating short texts, leaving no standardized way to evaluate the distinct abilities required for long text modeling -- commonsense reasoning, inter-sentence discourse relations, coherence, and controllability -- especially for Chinese language models.

## Key Contributions

- A story-centric benchmark (LOT) with four tasks targeting fundamental long-text abilities: Cloze Test (ClozeT), Sentence Position Prediction (SenPos), Plot Completion (PlotCom), and Outline-conditioned Generation (OutGen)
- New Chinese datasets for each task, constructed from 2,427 human-written stories via automatic and manual annotation by a professional screenwriter-led team
- LongLM, an encoder-decoder Transformer pretrained on 120GB Chinese novels in three sizes (60M, 223M, 1B parameters), using text infilling and conditional continuation objectives
- A weighted overall scoring formula that emphasizes tasks where larger gaps exist between machines and humans
- Comprehensive bias investigation (8 baseline analyses) and memorization investigation (8-gram overlap analysis) for the ClozeT and SenPos datasets

## Methodology

### Benchmark Design Principles
1. **Task Diversity:** Tasks vary in format, input/output types, and target abilities
2. **Task Difficulty:** Tasks use hundreds of words as input/output, requiring commonsense and discourse modeling but not domain-specific knowledge
3. **Task Formulation:** All tasks are well-formulated from prior work, with new Chinese datasets
4. **Automatic Evaluation:** Tasks have reliable automatic metrics (accuracy for understanding, BLEU/Distinct for generation)

### Four Tasks

**ClozeT (Cloze Test):**
- Ability tested: Commonsense reasoning
- Input: Story with a sentence removed (position specified) + two candidate sentences
- Output: Choose the correct sentence
- Metric: Accuracy
- Dataset: 644 train / 294 val / 294 test (vocabulary ~9k)
- Construction: Annotators select a sentence that can be reasoned via commonsense, then write a wrong candidate that is topically related but violates common sense

**SenPos (Sentence Position Prediction):**
- Ability tested: Inter-sentence relationship modeling
- Input: Story with a sentence removed (position unspecified) + the removed sentence
- Output: Choose the correct position from multiple candidates
- Metric: Accuracy
- Dataset: 20,000 train / 800 val / 863 test (vocabulary ~147k/10k/22k)
- Construction: Paragraphs <500 words extracted, sentence randomly removed, positions between adjacent sentences as candidates; annotators refine so only one position is reasonable

**PlotCom (Plot Completion):**
- Ability tested: Commonsense reasoning + inter-sentence relationships
- Input: Story with a sentence removed (position specified)
- Output: Generate the missing sentence
- Metric: BLEU-n, Distinct-n
- Dataset: 13,099 train / 465 val / 464 test (vocabulary ~22k/8k/8k)
- Construction: Adapted from ClozeT dataset; annotators mark qualified sentences

**OutGen (Outline-conditioned Generation):**
- Ability tested: Discourse structure + coherence + controllability
- Input: Title + outline (set of out-of-order phrases about characters and events)
- Output: Generate a coherent story adhering to the title and outline
- Metric: BLEU-n, Distinct-n, Coverage (ROUGE-L recall vs input phrases), Order (inversion ratio of phrase positions)
- Dataset: 1,456 train / 242 val / 729 test (vocabulary ~19k/6k/12k)
- Construction: Outlines extracted via RAKE algorithm (up to 8 phrases per story, each <= 8 words)

### LongLM Architecture
- Encoder-decoder Transformer (following original Transformer design)
- Sentencepiece vocabulary: 32,000 wordpieces
- Max sequence length: 512 for both encoder and decoder

### LongLM Pretraining
- Data: 120GB Chinese novels (romance, military, etc.), split into segments
- Two pretraining tasks:
  1. **Text Infilling:** Sample spans (Poisson distribution, lambda=3), replace with special tokens <X>, model predicts masked spans. Masked tokens = 15% of original text.
  2. **Conditional Continuation:** Randomly split text into front/back halves; encoder gets front, decoder generates back.

## Key Equations

$$
S = \sum_{i=1}^{M} \frac{w_i}{\sum_{j=1}^{M} w_j} S_i
$$
(Eq. 1: Overall weighted score)

$$
w_i = \frac{H_i}{B_i}
$$
(Eq. 2: Metric weight)

Where:
- $S$ = overall benchmark score
- $M$ = total number of metrics across all tasks
- $S_i$ = model's score on the $i$-th metric
- $H_i$ = human score on the $i$-th metric
- $B_i$ = pre-selected baseline model score on the $i$-th metric
- $w_i$ = weight for the $i$-th metric (higher when larger gap between humans and baseline)

Intuition: Metrics where the baseline model has a larger gap with humans receive larger weights in the overall score, encouraging models to progress on the hardest dimensions.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Hidden states (small) | $d_m$ | - | 512 | - | LongLM_small |
| Hidden states (base) | $d_m$ | - | 768 | - | LongLM_base |
| Hidden states (large) | $d_m$ | - | 1,536 | - | LongLM_large |
| Feed-forward dim (small) | $d_{ff}$ | - | 2,048 | - | LongLM_small |
| Feed-forward dim (base) | $d_{ff}$ | - | 3,072 | - | LongLM_base |
| Feed-forward dim (large) | $d_{ff}$ | - | 3,072 | - | LongLM_large |
| Key/value dim | $d_{kv}$ | - | 64 | - | All versions |
| Attention heads (small) | $n_h$ | - | 8 | - | LongLM_small |
| Attention heads (base) | $n_h$ | - | 12 | - | LongLM_base |
| Attention heads (large) | $n_h$ | - | 12 | - | LongLM_large |
| Encoder/decoder layers (small) | $n_e/n_d$ | - | 6/6 | - | LongLM_small |
| Encoder/decoder layers (base) | $n_e/n_d$ | - | 12/12 | - | LongLM_base |
| Encoder/decoder layers (large) | $n_e/n_d$ | - | 24/32 | - | LongLM_large |
| Parameters (small) | - | - | 60M | - | - |
| Parameters (base) | - | - | 223M | - | - |
| Parameters (large) | - | - | 1B | - | - |
| Vocabulary size | - | - | 32,000 | - | Sentencepiece |
| Max sequence length | - | tokens | 512 | - | Both encoder and decoder |
| Pretraining learning rate | - | - | 1e-4 | - | Adam optimizer |
| Pretraining batch size | - | - | 1,000 | - | - |
| Pretraining steps | - | - | 2.5M | - | ~2 months on 8x V100 |
| Mask span length | $\lambda$ | - | 3 | - | Poisson distribution |
| Mask ratio | - | % | 15 | - | Of original tokens |
| Fine-tuning batch size | - | - | 12 | - | All tasks |
| Fine-tuning learning rate | - | - | 3e-5 | - | All tasks |
| Generation top-k | $k$ | - | 40 | - | For generation tasks |
| Generation temperature | - | - | 0.7 | - | Softmax temperature |

## Implementation Details

- Tokenizer: jieba for word tokenization, sentencepiece for subword
- Pretraining data: 120GB Chinese novels, split into segments fitting 512 tokens
- Baseline models evaluated: Vanilla Transformer (38M), BERT_base (102M), RoBERTa_base (102M), GPT2_base (102M), GPT2-dagger_base (102M, pretrained on LongLM data), mT5_base (582M)
- Task-specific pretraining baselines: PlotMachines (PM), Plan&Write (PW)
- Non-pretrained baselines: ConvS2S (58M), Fusion (109M)
- Understanding tasks: Encode input, predict over candidates via dot-product scoring
- Generation tasks: PlotCom uses story with gap as input; OutGen concatenates outline phrases with special tokens

## Figures of Interest

- **Fig 1 (page 7):** Schematic of the two pretraining tasks (text infilling and conditional continuation), showing input/target formatting
- **Fig 2 (page 8):** Accuracy of BERT for SenPos as training data size increases (roughly linear improvement up to 60k examples)
- **Table 2 (page 2):** Overview of the four LOT tasks with abilities, inputs, outputs, and metrics
- **Table 3 (page 3):** Detailed data statistics for all four tasks
- **Table 6 (page 5):** ClozeT examples showing commonsense reasoning requirements
- **Table 7 (page 5):** SenPos examples showing inter-sentence causal/temporal relations
- **Table 10 (page 8):** Understanding task results (accuracy)
- **Table 11 (page 9):** Generation task results (BLEU, Distinct, Coverage, Order)
- **Table 12 (page 10):** Manual evaluation results (grammaticality, coherence, relatedness)

## Results Summary

### Understanding Tasks (Table 10)
- LongLM_large achieves best machine performance: ClozeT 80.61% (val) / 76.87% (test), SenPos 70.00% (val) / 69.41% (test)
- Humans achieve: ClozeT 99-100%, SenPos 97-98%
- LongLM_large overall score (weighted): 73.64 (val) / 73.39 (test) vs. humans at 97.73 / 98.78
- LongLM outperforms all baselines with half or fewer parameters (LongLM_base/small beat GPT2-dagger and GPT2)

### Generation Tasks (Table 11)
- LongLM_large achieves best overall scores: 26.12 (val) / 25.29 (test) vs. human truth at 92.23 / 91.64
- On OutGen specifically: LongLM_large leads in BLEU, Coverage, and Order metrics
- All models struggle with coherent plot completion (PlotCom relatedness score < 0.1 for all)

### Manual Evaluation (Table 12)
- LongLM outperforms GPT2 and mT5 significantly (p < 0.05) on grammaticality, coherence, and relatedness for both PlotCom and OutGen
- Huge gap between LongLM and humans remains, especially for relatedness/coherence

### Key Observations
1. Pretrained models significantly outperform non-pretrained ones
2. LongLM_large outperforms all baselines on both understanding and generation
3. LongLM_base/small achieves better scores with fewer parameters than mT5/GPT2
4. Pretraining on story data (GPT2-dagger vs GPT2) effectively improves long text abilities
5. All models find it extremely challenging to capture commonsense and inter-sentence discourse relations in long texts
6. Dynamically tracking plot states (PlotMachines) does not bring significant improvement over GPT2 on generation tasks
7. Plan&Write's superiority over GPT2 on OutGen indicates benefit of modeling discourse-level features

### Bias Investigation (Section 5.5)
- 8 baselines tested on ClozeT and SenPos (Random, Majority, Length, BLEU, Sentiment, Discourse Markers, BERT w/o Context, BERT w/o Long)
- None trivially solve the tasks (BERT is highest at 69.39/43.68 for ClozeT/SenPos)
- Datasets are not free of biases but biases alone cannot solve the tasks

### Memorization Investigation (Section 5.6)
- 8-gram overlap between test and training sets: <1% for ClozeT and PlotCom; 0.62% for SenPos; 0% for OutGen
- 8-gram overlap with pretraining data: ClozeT 0.67%, SenPos 4.68%, PlotCom 0.38%, OutGen 1.22%
- Excluding high-overlap examples changes scores only marginally (+/-0.2%)

## Limitations

- LOT does not include extra-long texts (e.g., PG-19 scale) because: (1) discourse phenomena in such texts are too complex for current models, (2) LOT aims to test fundamental abilities, not full-length connections
- The benchmark is Chinese-only, limiting cross-lingual comparability
- Automatic metrics for generation tasks may not fully capture quality (motivation for manual evaluation)
- The weighted overall score depends on choice of baseline model (BERT for understanding, GPT2_base for generation)
- Models still far behind human performance, indicating the benchmark may be too difficult for current approaches or fundamental abilities are genuinely lacking

## Testable Properties

- **ClozeT accuracy floor:** Random baseline should achieve ~50% (binary choice); any model below 50% is worse than random
- **SenPos accuracy floor:** Random baseline achieves ~16% (avg ~6.91 candidate positions); Majority baseline achieves ~16.24%
- **Overall score monotonicity:** If a model improves on all individual metrics, its weighted overall score must increase
- **Weight non-negativity:** All metric weights $w_i$ must be positive since both $H_i$ and $B_i$ are positive scores
- **Coverage metric bound:** Coverage (ROUGE-L recall) is in [0, 1]; higher means more input outline phrases are reflected in output
- **Order metric bound:** Order score (1 - inversion ratio) is in [0, 1]; higher means phrases appear in more correct order
- **Pretraining data benefit:** GPT2-dagger (pretrained on LongLM's 120G novels) should outperform GPT2 (pretrained on general data) on LOT tasks, holding architecture constant

## Relevance to Project

LOT is relevant to the metanovel project primarily as an evaluation resource and benchmark design reference:
1. **Evaluation methodology:** The four-task design tests distinct narrative abilities (commonsense reasoning, discourse relations, plot coherence, controllable generation) that are directly relevant to evaluating multi-agent story generation systems
2. **Weighted scoring formula:** The approach of weighting metrics by the human-baseline gap provides a principled way to create overall quality scores for story generation that emphasize dimensions where models struggle most
3. **OutGen task design:** The outline-conditioned generation task with Coverage and Order metrics provides a concrete evaluation template for hierarchical plan-based story generation
4. **Bias and memorization investigation methods:** The systematic bias investigation (8 baselines) and memorization analysis (8-gram overlap) are reusable methodologies for validating story generation evaluation datasets
5. **Chinese long-text pretraining:** LongLM's text infilling + conditional continuation pretraining on novels demonstrates effective domain-specific pretraining for narrative tasks

## Open Questions

- [ ] How do the LOT tasks transfer to non-Chinese narrative domains? The task formulations are language-agnostic but datasets are Chinese-only
- [ ] Would the OutGen outline extraction (RAKE-based) work for English story outlines, or do different outline representations better serve English narrative structure?
- [ ] Could the weighted overall scoring formula be adapted to weight evaluation dimensions in a multi-agent story generation pipeline?
- [ ] Has the benchmark been updated since 2022 with additional tasks or stronger baselines?

## Related Work Worth Reading

- Rashkin et al. (2020) - PlotMachines: Outline-conditioned generation with dynamic plot state tracking (directly relevant to story generation planning)
- Yao et al. (2019) - Plan-and-Write: Towards better automatic storytelling (foundational plan-based generation)
- Fan et al. (2018) - Hierarchical neural story generation (foundational hierarchical approach)
- Mostafazadeh et al. (2016) - ROCStories corpus and cloze evaluation for commonsense stories
- Wang and Wan (2019) - T-CVAE: Transformer-based conditioned VAE for story completion

## Collection Cross-References

### Already in Collection
- **Wang_2022_KnowledgeEnhancedStoryGen** - survey covering knowledge-enhanced story generation; LOT evaluates some of the same abilities (commonsense, discourse)
- **Zhu_2023_NarrativeUnderstandingSurvey** - survey of narrative understanding tasks; LOT's ClozeT and SenPos are instances of the reading comprehension tasks catalogued there
- **Zhou_2023_RecurrentGPT** - RecurrentGPT was compared against hierarchical (RE3) and outline-based (DOC) baselines; LOT's OutGen task provides a standardized evaluation for similar outline-conditioned generation

### Now in Collection (previously listed as leads)
- [[Rashkin_2020_PlotMachines]] — outline-conditioned generation with dynamic plot state tracking; PlotMachines' memory matrix approach is a concrete implementation of the plan-conditioned generation LOT's OutGen task evaluates
- [[Yao_2019_PlanAndWrite]] — foundational plan-based storytelling; establishes the plan-then-write paradigm that LOT's OutGen task benchmarks
- [[Mostafazadeh_2016_StoryClozeROCStories]] — foundational commonsense story corpus and cloze task; ROCStories is the English-language equivalent of what LOT provides for Chinese

### New Leads (Not Yet in Collection)
- Ribeiro et al. (2020) - CheckList: behavioral testing of NLP models -- methodology for systematic benchmark design

### Supersedes or Recontextualizes
- None directly. LOT is a benchmark paper that evaluates rather than extends the generation approaches in the collection.
