# DeltaScore: Fine-Grained Story Evaluation with Perturbations

**Authors:** Zhuohan Xie, Miao Li, Trevor Cohn, Jey Han Lau
**Year:** 2023
**Venue:** EMNLP 2023 (Findings)
**DOI/URL:** https://arxiv.org/abs/2303.08991

## One-Sentence Summary
DeltaScore is a reference-free story evaluation metric that measures quality across five fine-grained aspects (fluency, coherence, relatedness, logicality, interestingness) by computing the likelihood difference between an original story and its aspect-specific perturbation under a pre-trained language model.

## Problem Addressed
Existing automatic evaluation metrics for stories either (1) measure overall quality as a single score without distinguishing fine-grained aspects like fluency vs. coherence, or (2) require reference texts (human-written gold standards) that are expensive to obtain. There is no reliable reference-free metric that can assess multiple specific quality dimensions of generated stories.

## Key Contributions
- A novel perturbation-based evaluation methodology: quality on a specific aspect correlates with the magnitude of likelihood drop when that aspect is specifically degraded
- A suite of 10 perturbation methods targeting five story aspects (fluency, coherence, relatedness, logicality, interestingness), including novel perturbations using ChatGPT
- Comprehensive benchmarking against 12 existing evaluation metrics across two storytelling datasets (ROCStories and WritingPrompts)
- Demonstration that DeltaScore with the Jumble perturbation is the single most effective perturbation method across most aspects, outperforming all comparison metrics
- Source code released at https://github.com/ZhuohanX/DeltaScore

## Methodology

### Core Idea
Given a story condition $c$ (e.g., a story title) and a story $s = e_1, ..., e_n$ containing $n$ tokens, and a model-generated perturbation $s' = e'_1, ..., e'_m$ containing $m$ tokens, DeltaScore calculates the likelihood difference:

$$\text{DeltaScore}(s) = \log p(s|c) - \log p(s'|c)$$

where $p(\cdot)$ represents the likelihood of a conditioned text under a language model. The intuition is: a high-quality story on a specific aspect will show a larger likelihood drop when that aspect is perturbed than a low-quality story.

### Two Different Likelihood Calculations

**Encoder-decoder PLMs** (e.g., BART, FLAN-T5):
The story condition $c$ is captured by the encoder, and the likelihood of the story $s$ is produced by the decoder:

$$\log p(s|c) = \sum_{t=1}^{n} \log p(e_t | e_{<t}, c)$$

**Decoder-only PLMs** (e.g., GPT-3.5):
Concatenate the story condition $c$ and story $s$ to form a sequence $x = (c_1, ..., c_{|c|}, e_1, ..., e_n)$ to compute:

$$\log p(s|c) = \sum_{t=|c|+1}^{|c|+n} \log p(x_t | x_{<t})$$

Note: only the conditional probabilities for the story tokens (not the condition tokens) are computed.

### Perturbation Methods by Aspect

**Fluency** (assessing readability of sentences):
1. *Typo*: Randomly swap characters in a word with an adjacent one at the text or phrase level
2. *SubjVerbDis*: Randomly transpose a character with an adjacent one in text, and replace subject-verb with discord (modify verbs so they no longer agree with subjects)

**Coherence** (connectivity between sentences):
1. *Jumble*: Randomly shuffle words within a certain text span (span length controlled by perturbation degree)
2. *SentReorder*: Randomly shuffle the sentences within the story

**Relatedness** (relevance to the given condition/title):
1. *RmRelWords* (novel): Use ChatGPT to identify words related to the given title and story, then remove them
2. *StoryReplace* (novel): Substitute the original story with another story from a different story condition, choosing the story with most similar likelihood (a "comparable" story)

**Logicality** (commonsense consistency):
1. *Antonym*: Randomly replace a word with its antonym (proposed from Guan et al., 2021b)
2. *Commonsense* (novel): Use ChatGPT to modify story elements to violate commonsense

**Interestingness** (progression of events):
1. *BlanderNarrative* (novel): Use ChatGPT to modify a story to make it less interesting/blander

### Perturbation Degree
For Typo, Jumble, and Antonym, the degree of perturbation is tunable. For Typo, the degree is the percentage of characters swapped. For Jumble, tokens are shuffled within a span whose length is controlled by degree. For Antonym, degree controls the fraction of words replaced. Optimal perturbation degrees found: 0.4 for Typo, 0.9 for Jumble, 0.8 for Antonym (on ROC), and similar on WP.

## Key Equations

$$\text{DeltaScore}(s) = \log p(s|c) - \log p(s'|c) \quad (1)$$

For encoder-decoder PLMs:
$$\log p(s|c) = \sum_{t=1}^{n} \log p(e_t | e_{<t}, c) \quad (2)$$

For decoder-only PLMs (concatenate condition and story):
$$\log p(s|c) = \sum_{t=|c|+1}^{|c|+n} \log p(x_t | x_{<t}) \quad (3)$$

Where:
- $s$ = original story, $s'$ = perturbed story
- $c$ = story condition (e.g., title)
- $e_t$ = token at position $t$
- $p(\cdot)$ = probability under a pre-trained language model

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Perturbation degree (Typo) | - | proportion | 0.4 | 0.0-1.0 | Percentage of characters swapped |
| Perturbation degree (Jumble) | - | proportion | 0.9 | 0.0-1.0 | Controls span length for shuffling |
| Perturbation degree (Antonym) | - | proportion | 0.8 | 0.0-1.0 | Fraction of words replaced with antonyms |
| Human rating scale | - | ordinal | - | 1-5 | Used for both in-house and crowdworker evaluation |

## Implementation Details

### PLMs Used (Table 3)
| Architecture | Model | Size | #Data | Objective |
|---|---|---|---|---|
| Enc-Dec | BART | 406M | 160GB | Denoising |
| Enc-Dec | FLAN-T5 | 11B | - | Denoising |
| Dec | BLOOM | 1.0B | 1.6TB | LM |
| Dec | LLaMA | 65B | 1.0T | LM |
| Dec | OPT | 66B | 180BT | LM |
| Dec | GPT-3.5 | 175B | 300BT | LM |

- For encoder-decoder PLMs, used BART and FLAN-T5 (Chung et al., 2022)
- For decoder PLMs, used BLOOM (Scao et al., 2022), LLaMA (Touvron et al., 2023), OPT (Zhang et al., 2022a), and GPT-3.5
- Use the largest available variant wherever possible since larger models tend to perform better
- text-davinci-003 used for GPT-3.5 experiments
- BARTScore used as the reference-free version with text-davinci-003 as the backbone for GPTScore
- ChatGPT (GPT-3.5-turbo) used for generating perturbations (Commonsense, BlanderNarrative, RmRelWords)

### Datasets
- **ROCStories (ROC)**: 5-sentence simple stories; condition is the first sentence; 140 stories for in-house, 100 for crowdworker evaluation
- **WritingPrompts (WP)**: Longer fictional narratives from Reddit; condition is the "prompt" (topic); 100 stories for evaluation
- Stories generated by 6 story generation models covering large models with prompt-based generation (GPT-3.5) and smaller fine-tuned models (BART)

### Evaluation Protocol
- Human evaluation on five aspects using ordinal scale 1 (lowest) to 5 (best)
- Two groups of annotators: in-house (PhD students, for preliminary exploration) and crowdworkers (for final comparison)
- Metric: Story-level Kendall correlation (|tau|) between metric scores and human judgments

### ChatGPT Perturbation Prompts
- *RelevantWords*: Find all words in the given story relevant to the title; separate by ";"
- *Commonsense*: Revise the story so certain elements do not make sense (minimal changes)
- *BlanderNarrative*: Revise the story to make it less interesting (no plot twists, expected ending)

## Figures of Interest
- **Fig 1 (page 1):** Three scenarios showing how higher quality stories are affected more by aspect-specific perturbations (fluency by Typo, coherence by Jumble). Blue/green circle = original, orange = DeltaScore value
- **Fig 2 (page 6):** Impact of perturbation degree on ROC and WP correlation. Jumble stable across degrees; Typo shows increase then plateau; Antonym appears relatively stable
- **Fig 3 (page 7):** Bar chart comparison of DeltaScore variants vs. all other metrics on ROC and WP. DeltaScore (Jumble) achieves best or near-best performance across most aspects on both datasets

## Results Summary

### Key Findings (Table 5, page 6-7)
- DeltaScore with Jumble perturbation consistently outperforms vanilla likelihood ("w/o perturbation") across all aspects and both datasets
- Jumble is the most effective single perturbation method across most aspects
- Typo is strong on fluency; Antonym works well for relatedness and logicality in some settings

### Comparison with Other Metrics (Table 8, page 15)
On ROC dataset, DeltaScore (Jumble) achieves:
- Fluency: 43.2 (best among all metrics; next best: UNIEVAL 32.2)
- Coherence: 42.4 (best; next best: GPT3.5Eval 33.3)
- Relatedness: 25.6 (best for perturbation methods; CTC 27.3 higher but requires training)
- Logicality: 23.9 (competitive; GPTScore 23.9 tied)
- Interestingness: Antonym at 9.3 best for DeltaScore; all metrics struggle here

On WP dataset, DeltaScore (Jumble) achieves:
- Fluency: 56.1 (best; next: CTC 45.9)
- Coherence: 55.5 (best; next: CTC 51.6)
- Relatedness: 45.9 (best; next: CTC 40.3)
- Logicality: 60.9 (best; next: Antonym 56.0)
- Interestingness: 48.5 (best; next: Antonym 45.9)

### Perturbation Degree Results
- Jumble: relatively stable across degrees (robust)
- Typo and Antonym: show improvement with moderate perturbation, then plateau or slight decline
- Optimal degrees: Typo 0.4, Jumble 0.9, Antonym 0.8 for ROC; similar for WP

### PLM Size Effect
- Larger models exhibit stronger correlations overall
- GPT-3.5 and OPT perform best among PLMs
- Beyond a certain scale, benefits of further scaling become less significant
- BART has lowest correlation scores

### Jumble as Normalization
The paper hypothesizes that Jumble may be functioning as a normalization factor to modulate the effects of word frequency and sentence length on likelihood estimation, similar to findings in sentence acceptability measurement (Lau et al., 2020). This is why a single "generic" perturbation (Jumble) works well across many aspects.

## Limitations
- Only investigates a limited range of perturbation types; other forms could work better
- The field of evaluation metrics is rapidly evolving with many new methods
- Evaluated only on short-form story datasets (ROCStories = 5 sentences, WritingPrompts = Reddit posts); applicability to long-form narratives is unverified
- BlanderNarrative does not significantly alter the original story due to simplicity of test stories (ROC), limiting the extent of interestingness perturbation evaluation
- Interestingness consistently has the lowest correlation values across all methods, indicating its inherent difficulty

## Testable Properties
- DeltaScore(s) should be positive for a well-formed story: log p(s|c) > log p(s'|c) when s' is a degraded version of s
- Higher quality stories should have larger DeltaScore values than lower quality stories for the same perturbation type
- Jumble perturbation correlation should be relatively stable across perturbation degree (0.1 to 1.0)
- Increasing perturbation degree for Typo should increase DeltaScore up to ~0.4, then plateau
- DeltaScore with perturbation should outperform vanilla likelihood (without perturbation) on correlation with human judgments
- Larger PLMs should produce higher correlations than smaller PLMs for the same perturbation method
- For encoder-decoder models, only decoder-side token probabilities should be used (condition goes to encoder)

## Relevance to Project
DeltaScore provides a practical, reference-free automatic evaluation method for story generation that can assess five fine-grained quality dimensions independently. For the metanovel project, this is directly applicable as:
1. **Post-generation quality assessment**: Evaluate generated chapters/scenes on fluency, coherence, relatedness to the plan, logical consistency, and interestingness without needing gold-standard references
2. **Iterative refinement signal**: Use DeltaScore as a reward signal in critic-revise loops -- generate a perturbation, compare likelihoods, and use the score to decide whether to accept or revise
3. **Aspect-specific debugging**: When generated text scores poorly, the perturbation type that produces the smallest DeltaScore identifies the weakest quality dimension, pointing to what needs improvement
4. **Low computational cost**: Only requires two forward passes through a PLM (original + perturbed story), making it feasible for inline evaluation during generation

## Open Questions
- [ ] How does DeltaScore perform on novel-length text? The paper only tests on 5-sentence stories (ROC) and Reddit-length fiction (WP)
- [ ] Can the perturbation approach be extended to evaluate character consistency, plot structure, or emotional arc -- aspects not covered in the five tested dimensions?
- [ ] Would DeltaScore work as a reward signal in RLHF/DPO training for story generation models?
- [ ] How does DeltaScore interact with different generation temperatures/sampling strategies?
- [ ] Could Jumble's normalization effect be achieved more directly (e.g., explicit length/frequency normalization)?

## Related Work Worth Reading
- Guan and Huang (2020) - UNION: discriminative metric for story evaluation (predecessor to this line of work)
- Chhun et al. (2022) - Human criteria for story evaluation; argues story quality is multi-aspect (motivation for this paper)
- Xie et al. (2023) - Xie (2023b) follow-up on five fundamental aspects of story quality (the aspect taxonomy used here)
- Fu et al. (2023) - GPTScore: generative evaluation using GPT-4
- Zhong et al. (2022) - UNIEVAL: unified multi-dimensional evaluator for text generation

## Collection Cross-References

### Already in Collection
- **Chhun_2024_LLMStoryEvaluation** - By the same Chhun et al. group; their 2024 paper on LLM-based story evaluation builds on the multi-aspect evaluation framework established in their 2022 paper that DeltaScore cites. DeltaScore's five aspects (fluency, coherence, relatedness, logicality, interestingness) directly derive from the criteria benchmarked by Chhun et al. (2022).
- **Yang_2024_StoryEvaluationSurvey** - Comprehensive survey of story evaluation that covers DeltaScore as one of many evaluation approaches. Places DeltaScore in the broader taxonomy of evaluation metrics.
- **Joshi_2025_CoKe** - Another fine-grained story evaluation method (Chain-of-Keyword) that targets similar aspect-level evaluation goals. CoKe uses keyword-guided rationales rather than perturbations. Complementary approach.
- **Ismayilzada_2024_CreativeShortStoryEvaluation** - Evaluates creativity in short stories with automated metrics. DeltaScore's interestingness dimension partially overlaps with creativity evaluation.
- **HarelCanada_2024_PsychologicalDepthScale** - The PDS framework evaluates deeper narrative qualities (authenticity, empathy, engagement) that go beyond DeltaScore's five surface-level aspects. Complementary evaluation dimensions.
- **GomezRodriguez_2023_ConfederacyLLMCreativeWriting** - Uses a 10-item rubric for creative writing evaluation. DeltaScore's automated approach could complement or replace some rubric dimensions.

### New Leads (Not Yet in Collection)
- Guan and Huang (2020) - "UNION: An Unreferenced Metric for Evaluating Open-ended Story Generation" - Primary baseline; discriminative reference-free metric
- Zhong et al. (2022) - "UNIEVAL: Towards a unified multi-dimensional evaluator" - Strongest trained baseline for multi-aspect evaluation
- Fu et al. (2023) - "GPTScore: Evaluate as you desire" - Generative evaluation using GPT-4
- Lau et al. (2020) - "How fluently can carefully collocate green ideas sleep?" - Normalization insight for why Jumble works
- Chhun et al. (2022) - "Of human criteria and automatic metrics" - Benchmark establishing multi-aspect story evaluation criteria (predecessor to the 2024 paper already in collection)

### Supersedes or Recontextualizes
- None. DeltaScore is a novel evaluation method that complements rather than supersedes existing papers in the collection.
