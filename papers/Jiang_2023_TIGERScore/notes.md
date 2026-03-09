# TIGERScore: Towards Building Explainable Metric for All Text Generation Tasks

**Authors:** Dongfu Jiang, Yishan Li, Ge Zhang, Wenhao Huang, Bill Yuchen Lin, Wenhu Chen
**Year:** 2023 (revised May 2024)
**Venue:** Transactions on Machine Learning Research (TMLR), 05/2024
**DOI/URL:** https://arxiv.org/abs/2310.00752 | https://openreview.net/forum?id=EE1CBKC0SZ

## One-Sentence Summary

TIGERScore is a trained, reference-free, explainable evaluation metric built on LLaMA-2 that provides structured error analysis (location, aspect, explanation, severity, penalty score) for any text generation task, achieving SoTA correlation with human ratings across 7 task types including story generation.

## Problem Addressed

Existing automatic evaluation metrics suffer from three issues: (1) dependency on gold references (BLEU, ROUGE, COMET), (2) limitation to specific domains/tasks, and (3) lack of explainability -- they produce opaque scores without indicating where, why, or how severely errors occur. TIGERScore addresses all three simultaneously by producing structured, human-readable error analyses with per-error penalty scores that sum to a final quality score.

## Key Contributions

- **MetricInstruct dataset**: 42,484 curated training examples spanning 6 text generation tasks and 23 datasets, collected via a two-channel approach (real-world system outputs + GPT-4 synthetic erroneous outputs) with heuristic filtering
- **Structured error analysis format**: Each error is described by a tuple $(l_i, a_i, e_i, s_i)$ -- location, aspect, explanation, penalty score -- enabling actionable feedback rather than just a number
- **Reference-free evaluation**: TIGERScore requires only the instruction, input context, and system output -- no gold reference needed
- **Multi-task generalization**: A single model handles summarization, translation, data2text, long-form QA, mathQA, instruction-following, and story generation
- **Open-source SoTA**: TIGERScore-13B achieves the highest average Kendall correlation (33.73) among all reference-free metrics, surpassing GPTScore by 15% and approaching GPT-4 zero-shot performance

## Methodology

### Overview

TIGERScore is a reference-free metric defined as a function $f$ that takes the triple $(I, x, y')$ as input -- instruction $I$, input context $x$, and system output $y'$ -- and produces a list of structured errors $\{E_1, ..., E_m\}$ as the error analysis content.

### Error Structure (Equation 1)

$$
\{..., E_i, ...\} = \{..., (l_i, a_i, e_i, s_i), ...\} = f(I, x, y')
$$

Where:
- $l_i$: error location (the specific substring in the output containing the error)
- $a_i \in A_T$: error aspect, from a predefined set of aspects for task type $T$
- $e_i$: explanation of why it is an error, plus correction suggestions
- $s_i$: penalty score for this error, in the range $[-5, -0.5]$

### Final Score Computation

$$
s_{y'} = \sum_i s_i
$$

The final score lies in $(-\infty, 0]$, where 0 means perfect generation and lower scores indicate worse quality. In practice, fewer than 10 errors are detected per instance.

### Multi-Aspect Evaluation

For each task $T$, 3-4 evaluation aspects $A_T$ are defined that are mutually exclusive and collectively exhaustive. These were created with GPT-4 assistance in a 3-step process:
1. GPT-4 outputs 20 candidate aspects per task
2. GPT-4 summarizes into 3-5 general aspects
3. GPT-4 generates detailed definitions and 5 specific error types per aspect

### Data Collection: MetricInstruct

Two channels for collecting system outputs:

1. **Real-World Channel**: Collect outputs from 50+ actual text generation systems (BART, BRIO, Vicuna, WizardMath, etc.) for each dataset. Use BARTScore to rank outputs and select those with more errors as evaluation targets. Then prompt GPT-4 with the instruction, input, reference output, system output, and aspect definitions to generate structured error analysis.

2. **Synthetic Channel**: Prompt GPT-4 to deliberately generate erroneous outputs from references, controlling which aspects contain errors to ensure balanced error distribution. Also generate free-form aspect errors for instruction-following using Alpaca-52k data to improve generalization.

### Heuristic Filtering

- Remove anomalous JSON, hallucinated locations, illogical severity labels, excessively long outputs (~35% eliminated)
- Remove reference-dependent explanations (since TIGERScore is reference-free)
- GPT-4 reasonableness check on error analyses (~15% further eliminated)
- Final dataset: 42,484 instances

### Training Setup

- Base models: LLaMA-2-7B and LLaMA-2-13B
- Batch size: 128
- Max context length: 1024 tokens
- Learning rate: 2e-5 (7B, 3 epochs, 4x A100 80GB) and 1e-5 (13B, 2 epochs, 8x A100 80GB)
- Cosine learning rate scheduler with warmup ratio 0.1
- Inference: single A100 GPU with VLLM toolkit, ~0.2 seconds per instance

## Key Equations

$$
\{..., E_i, ...\} = \{..., (l_i, a_i, e_i, s_i), ...\} = f(I, x, y') \tag{1}
$$

Where:
- $f$: the TIGERScore model (fine-tuned LLaMA-2)
- $(I, x, y')$: instruction, input context, system output
- $(l_i, a_i, e_i, s_i)$: location, aspect, explanation, penalty score per error
- $s_i \in [-5, -0.5]$: penalty score range
- $s_{y'} = \sum_i s_i$: final score, range $(-\infty, 0]$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Penalty score per error | $s_i$ | points | - | [-5, -0.5] | Severity of individual error |
| Final score | $s_{y'}$ | points | 0 (perfect) | $(-\infty, 0]$ | Sum of all penalty scores |
| Max context length | - | tokens | 1024 | - | Training context window |
| Batch size | - | - | 128 | - | Training batch size |
| Learning rate (7B) | - | - | 2e-5 | - | Cosine schedule with warmup |
| Learning rate (13B) | - | - | 1e-5 | - | Cosine schedule with warmup |
| Training epochs (7B) | - | - | 3 | - | On 4x A100 80GB |
| Training epochs (13B) | - | - | 2 | - | On 8x A100 80GB |
| Warmup ratio | - | - | 0.1 | - | For cosine scheduler |
| Inference speed | - | sec/instance | ~0.2 | - | Single A800 GPU with VLLM |

## Implementation Details

### Prompt Template (Table 9 -- used for both fine-tuning and inference)

```
You are evaluating errors in a model-generated output for a given instruction.
Instruction:
${generation_instruction}
${input_context}

Model-generated Output:
${hypothesis_output}

For each error you give in the response, please also elaborate the following information:
- error location (the words that are wrong in the output)
- error aspect it belongs to.
- explanation why it's an error, and the correction suggestions.
- severity of the error ("Major" or "Minor").
- reduction of score (between 0.5 and 5 given the severity of the error)

Your evaluation output:
```

### Error Output JSON Format (Table 17)

```json
{"errors": {
  "error_1": {
    "error_location": "...",
    "error_aspect": "...",
    "explanation": "...",
    "severity": "...",
    "score_reduction": ...
  },
  ...
}}
```

### Task-Specific Evaluation Aspects (Table 10)

**Summarization:** Relevance, Fact Consistency, Coherence, Fluency
**Translation:** Accuracy, Fluency, Terminology, Style Matching
**Data2Text:** Accuracy, Logical Coherence, Fluency
**Long-Form QA:** Accuracy, Completeness, Informativeness, Clarity
**MathQA:** Problem Understanding, Problem Formulation, Computing Accuracy, Solution Interpretation
**Instruction-Following:** Comprehension, Accuracy, Informativeness, Coherence

### Two-Step GPT-4 Prompting Strategy

For data collection, GPT-4 is first allowed to generate responses freely, then in a second turn asked to reformat into the structured error analysis format. This two-step approach yields higher quality than enforcing format from the start.

### Severity Classification

Errors are classified as "Major" (affects task meaning severely) or "Minor" (subjective imperfections). The penalty scale uses 0.5-5 (floats), which was found to correlate better across tasks than the initial 1-5 integer scale.

## Figures of Interest

- **Fig 1 (page 2):** Input/output format of TIGERScore showing instruction, input, output going in and structured error analysis coming out; bar chart showing Kendall correlation across 7 tasks vs. baselines
- **Fig 2 (page 4):** Pipeline for constructing MetricInstruct via real-world and synthetic channels
- **Fig 3 (page 10):** Ablation showing Real-World + Synthetic mix outperforms either alone on Spearman correlation
- **Fig 4 (page 18):** Distribution analysis of MetricInstruct -- context length distribution, error count distribution, Major vs Minor error counts by task

## Results Summary

### Kendall Correlation (Table 4 -- main results)

| Metric | Summ | Trans | D2T | LF-QA | MathQA | Instruct | Story-Gen | Average |
|--------|------|-------|-----|-------|--------|----------|-----------|---------|
| GPT-4 (zero-shot) | 29.32 | **35.38** | **32.26** | **35.85** | 46.63 | **49.50** | **25.69** | **36.38** |
| COMET-22 (ref-based) | 25.01 | **42.79** | 23.43 | 24.66 | -4.52 | **36.17** | 27.52 | **25.01** |
| UniEval (ref-based) | **35.89** | 16.08 | 28.56 | **29.32** | 16.15 | 11.93 | **31.22** | 24.17 |
| TIGERScore-7B | 28.79 | 33.65 | 32.44 | 33.93 | 19.98 | 38.13 | 29.72 | 30.95 |
| TIGERScore-13B | **31.29** | **36.50** | **36.43** | **33.17** | **21.58** | **41.84** | **35.33** | **33.73** |

Key findings:
- TIGERScore-13B achieves highest average Kendall correlation among reference-free metrics
- Surpasses best reference-free baselines by +15 (vs GPTScore)
- Approaches GPT-4 zero-shot (33.73 vs 36.38 average)
- On Story-Gen specifically: TIGERScore-13B (35.33) exceeds GPT-4 (25.69) by +9.64
- Comparable to GPT-4 on summarization, translation, D2T, even higher on Story-Gen

### Human Evaluation (Table 5)

- **Reasonableness**: 64.3% of error analyses contain no interpretation errors
- **Comprehensiveness**: 70.6% rated 3 or 4 (no significant missing errors)
- **Effectiveness**: Mode is rating 5 for revision suggestions
- **Overall**: 70.8% received positive ratings (3-5)

### Hallucination Analysis

- On gold references (score = 0 expected): TIGERScore-13B gives 0 score 48% of time, >-2 score 77% of time
- Error analysis hallucination rate: ~89.28% of error analyses are free from hallucinations/factual errors (assessed by GPT-4)
- Challenges in summarization, translation, data2text (subjective tasks with minor "errors" in references)

### Ablation: Data Mix (Figure 3)

- Mixed Real-World + Synthetic outperforms either alone on 5/7 tasks
- ~20% higher average than Real-World only
- ~31% higher average than Synthetic only

### Ablation: Multi-Task vs Single-Task (Table 8)

- Multi-task training benefits almost all tasks (average 40.71 vs 37.75)
- Exception: MathQA benefits from single-task training (-12.83% delta)

## Limitations

- **Hallucinated errors**: Still generates false error analyses, particularly on challenging tasks (mathQA, story generation)
- **Evaluation efficiency**: ~0.2 sec/instance on A800 GPU is slower than traditional metrics like BLEU/BERTScore
- **Local vs global discrepancy**: Summing local error penalties may not align with holistic quality perception -- longer outputs may accumulate more errors while shorter ones may be judged as entirely erroneous for a single error
- **Context length**: 1024 token limit constrains evaluation of longer texts
- **Base model limitations**: Built on LLaMA-2, which has known limitations in reasoning

## Testable Properties

- **Penalty score range**: Each individual error penalty $s_i$ must be in $[-5, -0.5]$
- **Final score non-positive**: $s_{y'} \leq 0$ always, since all $s_i < 0$
- **Perfect generation**: If no errors detected, $s_{y'} = 0$
- **Monotonic relationship**: More detected errors should generally produce lower (more negative) final scores
- **Error aspect constraint**: Each $a_i$ must belong to the predefined aspect set $A_T$ for the given task type $T$
- **Severity classification**: Each error must be classified as either "Major" or "Minor"
- **Correlation ordering**: TIGERScore-13B > TIGERScore-7B on average across tasks
- **Gold reference test**: When evaluating gold references, TIGERScore should produce scores near 0 (no errors)

## Relevance to Project

TIGERScore is directly relevant to the metanovel project in several ways:

1. **Story generation evaluation**: TIGERScore is one of the few trained metrics that explicitly includes story generation as a task type, with evaluation aspects relevant to narrative quality. It achieves higher correlation with human ratings on Story-Gen (35.33 Kendall) than GPT-4 zero-shot (25.69).

2. **Actionable feedback for iterative refinement**: Unlike scores-only metrics, TIGERScore's structured error analysis (location + aspect + explanation + severity) provides the kind of feedback that could drive automatic revision in multi-agent story generation pipelines. An Editor agent could consume TIGERScore outputs directly.

3. **Reference-free design**: Critical for story generation where no gold reference exists. The metric evaluates against the instruction and input context only.

4. **Error aspect taxonomy**: The methodology for creating task-specific evaluation aspects (GPT-4 assisted, mutually exclusive, collectively exhaustive) could be adapted to define story-specific evaluation dimensions beyond the general instruction-following aspects used in the paper.

5. **MetricInstruct data curation approach**: The two-channel data collection strategy (real system outputs + synthetic errors) and heuristic filtering pipeline provides a template for building training data for custom evaluation metrics specialized to narrative quality.

## Open Questions

- [ ] What are the specific evaluation aspects used for Story-Gen? The paper uses OpenMEVA (ROCStories) as the Story-Gen dataset but does not list story-specific aspects in Table 10 -- it likely falls under instruction-following aspects
- [ ] How does TIGERScore handle long-form text beyond 1024 tokens, which is typical for stories?
- [ ] Has the model been updated beyond LLaMA-2 to newer base models?
- [ ] How does error penalty scoring interact with narrative-specific quality dimensions like suspense, character consistency, or plot coherence?
- [ ] Could the MetricInstruct approach be extended to create a story-specific training dataset with narrative error aspects?

## Related Work Worth Reading

- **InstructScore** (Xu et al., 2023c) - Trains Llama-2 for explainable text generation evaluation via synthesized realistic mistakes; closest predecessor to TIGERScore
- **UniEval** (Zhong et al., 2022a) - Multi-dimensional evaluator; outperforms TIGERScore on some specific tasks
- **GPTScore** (Fu et al., 2023) - Uses pre-trained LM log likelihood for evaluation; TIGERScore surpasses by 15%
- **PandaLM** (Wang et al., 2023a) - Pairwise comparison evaluator trained on Llama
- **BARTScore** (Yuan et al., 2021) - Evaluates generated text as text generation; used within TIGERScore pipeline
- **COMET-22** (Rei et al., 2022a) - SoTA reference-based translation metric; TIGERScore approaches without references

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - Comprehensive survey that would reference TIGERScore as a trained evaluation metric; TIGERScore provides a concrete implementation of the explainable metric approach discussed in the survey
- **Chhun_2024_LLMStoryEvaluation** - Studies LLM-as-evaluator for stories; TIGERScore provides a trained alternative to zero-shot LLM evaluation
- **Joshi_2025_CoKe** - Chain-of-Keyword story evaluation; TIGERScore's error analysis approach is a different paradigm (error-based vs. rating-based) for aspect-level evaluation
- **HarelCanada_2024_PsychologicalDepthScale** - PDS evaluates psychological depth; TIGERScore addresses different quality dimensions (factual, coherence, fluency)

### New Leads (Not Yet in Collection)
- **InstructScore** (Xu et al., 2023c) - Closest competitor; explainable evaluation via synthesized mistakes on Llama-2
- **UniEval** (Zhong et al., 2022a) - Multi-dimensional evaluator; outperforms on some dimensions
- **GPTScore** (Fu et al., 2023) - Log-likelihood-based evaluation metric
- **OpenMEVA** (Guan et al., 2021) - Benchmark for evaluating open-ended story generation metrics; used as Story-Gen test set

### Supersedes or Recontextualizes
- None -- TIGERScore occupies a unique niche as a trained, explainable, reference-free metric. It complements rather than supersedes the evaluation approaches already in the collection.
