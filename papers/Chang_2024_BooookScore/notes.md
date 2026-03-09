# BooookScore: A Systematic Exploration of Book-Length Summarization in the Era of LLMs

**Authors:** Yapei Chang, Kyle Lo, Tanya Goyal, Mohit Iyyer
**Year:** 2024
**Venue:** ICLR 2024
**DOI/URL:** https://arxiv.org/abs/2310.00785
**Code:** https://github.com/lilakk/BooookScore

## One-Sentence Summary
This paper provides the first systematic evaluation of book-length (>100K token) summarization coherence using LLMs, introducing an eight-category coherence error taxonomy and the BooookScore automatic metric that measures the proportion of error-free sentences in a summary.

## Problem Addressed
Despite LLMs being widely used for long-document summarization, there was no principled evaluation framework for book-length summarization: existing benchmarks like BookSum suffer from data contamination (books are in LLM training data), prior error taxonomies were designed for short-document summarization and miss errors specific to chunk-and-combine approaches, and no reliable automatic metric existed for assessing coherence of book-length summaries.

## Key Contributions
- A reference-free human evaluation protocol for book-length summarization coherence using 100 newly-published books (190K avg tokens), collecting 1,193 fine-grained span-level annotations on GPT-4 summaries
- An eight-category coherence error taxonomy tailored to book-length summarization, identifying two new error types not in prior work: causal omissions and salience errors
- BooookScore, an LLM-based automatic metric that measures the proportion of error-free sentences, validated to match human annotation precision (78.2% vs 79.7%)
- A systematic evaluation of five LLMs (GPT-4, GPT-3.5-Turbo, Claude 2, Mixtral-8x7B, LLaMA-2-7B-Instruct) across two prompting strategies (hierarchical merging, incremental updating) and multiple chunk sizes

## Methodology

### Two Summarization Strategies

Both strategies handle documents longer than the LLM context window $W$ by splitting document $D$ (length $L \gg W$) into non-overlapping chunks $c_1, c_2, \ldots c_{\lceil L/C \rceil}$ where $C < W$ is the chunk length.

**Hierarchical Merging:**
1. Summarize each chunk independently at level $l = 0$
2. At level $l = 1$, merge as many consecutive level-0 summaries as fit within $W - G_l$ tokens (where $G_l$ is a hyperparameter controlling summary length that varies by level)
3. Repeat recursively until one summary remains
- Three unique prompts: (1) summarize chunk, (2) merge chunk-level summaries, (3) merge summaries with added context from previous levels

**Incremental Updating:**
1. Summarize first chunk $c_1$ to initialize global summary $g_1$
2. For each subsequent chunk $c_i$, update global summary $g_{1,2,...,i-1}$ with information from $c_i$ to produce $g_{1,2,...,i}$
3. If $g_i$ exceeds maximum summary length $G_n$, call compression prompt to condense it
- Three unique prompts: (1) summarize chunk, (2) update global summary with next chunk, (3) compress summary when too long

### Human Evaluation Framework
- Source- and reference-free annotation protocol
- Fine-grained evaluation units (sentence-level spans)
- QA pairs to represent points of confusion
- Focus on summary coherence (logical structure and readability), not faithfulness
- Four annotators with extensive English proofreading experience (Upwork), each annotating 25 disjoint summaries
- ~30 minutes per summary, $15 USD per summary, $3K total

### Eight Coherence Error Types (Table 1)

| Error Type | Definition | % errors per sentence (inc/hier) |
|-----------|-----------|--------------------------------|
| Entity omission | Entity mentioned but key context/details missing or unclear | 7.3 / 3.71 |
| Event omission | Event mentioned but key details missing or unclear | 4.25 / 2.27 |
| Causal omission | Reason or motivation is missing or under-explained | 2.75 / 1.21 |
| Discontinuity | Interruption in narrative flow: sudden jumps, poor transitions | 2.23 / 1.56 |
| Salience | Inclusion of trivial details that do not contribute to main plot | 1.42 / 1.03 |
| Language | Spelling/grammar issues; ambiguous wording | 0.82 / 0.71 |
| Inconsistency | Discrepancy or contradiction within the summary | 0.97 / 1.03 |
| Duplication | Redundant repetition of similar information | 2.12 / 1.18 |

Key observation: Omission errors are the most common across both strategies. Hierarchical merging makes fewer errors of every type except inconsistencies.

### BooookScore Metric

## Key Equations

$$
\text{BooookScore}(S) = \frac{1}{n} \sum_{s_i \in S} [\text{LLM}(E, S, s_i) == \text{No confusion}]
$$

Where:
- $S$ = summary consisting of sentences $s_1, s_2, \ldots, s_n$
- $E$ = few-shot error-identification prompt incorporating the eight error types with definitions and examples
- $\text{LLM}(E, S, s_i)$ = LLM output when given the full summary $S$, the target sentence $s_i$, and the prompt $E$
- The output is binary per sentence: either "No confusion" or an identified error with type and question

The metric iterates over each sentence individually, feeding the full summary context each time. Two full summaries with 42 sentence-level annotations are included as few-shot demonstrations in the prompt.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Context window size | $W$ | tokens | 4096 (GPT-4) | model-dependent | LLaMA 2 uses 4096, others leverage full context |
| Chunk size | $C$ | tokens | 2048 | 256-4096 | Tokens, split at sentence boundaries |
| Max summary length | $G_n$ | tokens | 900 | - | Controlled via prompting |
| Summary length hyperparameter | $G_l$ | tokens | varies by level $l$ | - | Controls merge level summary length |
| Decoding temperature | - | - | 0.5 | - | Claude 2 uses default of 1 |
| Top-p | $p$ | - | 1 | - | Ancestral sampling |
| Compression temperature | - | - | 1 | - | For compression step in incremental updating |

## Implementation Details

### BooookScore Prompt Design
- Includes definitions of all eight error types with examples
- Includes two full summary demonstrations with 42 sentence-level annotations
- Operates at sentence level (not summary level) for reliability
- Each sentence evaluated independently with full summary as context
- Binary output: "No confusion" or error type + clarifying question
- Sentence tokenization is a required preprocessing step

### Experimental Setup
- Chunk size: 2048 (default), sentence-boundary-aligned
- Maximum summary length $G_n$: 900 tokens
- Temperature: 0.5 (except Claude 2 at 1.0, compression at 1.0)
- Top-p: 1 (ancestral sampling)
- Models evaluated: GPT-4 (2023-03-15), GPT-3.5-Turbo (0301), Claude 2, Mixtral-8x7B-Instruct-v0.1, LLaMA-2-7B-32K-Instruct
- Books: 100 newly-published books across fiction, non-fiction, sci-fi, fantasy, historical, contemporary, memoir
- Average book length: 190K tokens
- Total API cost for all experiments: ~$10K USD

### Post-processing
- Artifact removal prompt removes phrases like "in the ... segment," "in the ... excerpt" that indicate progressive construction
- Also removes non-narrative content (table of contents, author bio, acknowledgments)
- LLaMA 2 summaries post-processed with string matching to remove copied prompt sentences instead (artifact removal prompt would alter structure too much)

## Figures of Interest
- **Fig 1 (page 3):** Diagram of hierarchical merging vs. incremental updating strategies
- **Fig 2 (page 6):** BooookScore evaluation illustration - proportion of error-free sentences detected by GPT-4
- **Fig 3 (page 16):** BooookScore vs. summary length scatter plot - no discernible correlation
- **Fig 4 (page 18):** Error type distribution comparison between human and GPT-4 annotations for both strategies

## Results Summary

### BooookScore Validation
- Human annotation precision: 79.7%
- BooookScore (GPT-4) annotation precision: 78.2%
- BooookScore using human annotations yields system-level scores of 82.1 and 89.4 for incremental and hierarchical respectively, closely matching LLM-annotation-based scores of 82.4 and 90.8

### Model Comparison (Table 2, chunk size 2048)

**Hierarchical merging:**
| Model | BooookScore | Avg Length | % novel 3-grams | % rep. 3-grams |
|-------|------------|------------|-----------------|----------------|
| GPT-4 | 89.1 | 778.6 | 82.4 | 4.2 |
| GPT-3.5-Turbo | 84.2 | 667.3 | 82.8 | 9.0 |
| Claude 2 | 91.1 | 522.6 | 88.4 | 1.3 |
| Mixtral-8x7B | 81.5 | 679.1 | 85.9 | 4.1 |
| LLaMA2-7B-Inst | 72.4 | 684.9 | 76.4 | 36.1 |

**Incremental updating:**
| Model | BooookScore | Avg Length | % novel 3-grams | % rep. 3-grams |
|-------|------------|------------|-----------------|----------------|
| GPT-4 | 82.5 | 805.4 | 84.1 | 3.4 |
| GPT-3.5-Turbo | 67.0 | 484.5 | 68.2 | 3.5 |
| Claude 2 | 78.6 | 657.1 | 89.4 | 1.9 |
| Mixtral-8x7B | 64.5 | 558.7 | 82.3 | 3.5 |

### Key Findings
1. **Hierarchical merging generally produces more coherent summaries** (higher BooookScore) but with less detail than incremental updating
2. **Claude 2 and GPT-4 produce the most coherent summaries**, while LLaMA 2 is substantially worse and fails to follow instructions
3. **Increasing chunk size does NOT improve hierarchical merging** but does substantially benefit Claude 2 with incremental updating (90.9 BooookScore at 88K chunk size vs. 78.6 at 2048)
4. **Summary-level preference judgments do not correlate with BooookScore** - annotators sometimes prefer higher detail (incremental) over higher coherence (hierarchical): incremental preferred 83% for detail, hierarchical preferred 59% for structure, 53% for logic, 54% overall
5. **Mixtral-8x7B achieves performance competitive with GPT-3.5-Turbo**, signaling narrowing gap between open-source and closed-source models
6. **LLaMA-2-7B-Instruct** fails catastrophically at incremental updating (copies chunks verbatim) and has 36.1% repeated trigrams in hierarchical summaries
7. **No correlation between summary length and BooookScore** (Figure 3)
8. **Existing reference-free metrics (BLANC, SUPERT) are inadequate** - differ by negligible margins across models and contradict qualitative findings (Table 7)

### Human Preference Results (Table 4)
| Dimension | Incremental preferred | Hierarchical preferred | Tie |
|-----------|----------------------|----------------------|-----|
| Overall | 44 | 54 | 2 |
| Detail | 83 | 11 | 6 |
| Structure | 35 | 59 | 6 |
| Logic | 38 | 53 | 9 |

## Limitations
- Error taxonomy derived only from GPT-4 summaries - may miss error types from other models
- BooookScore uses GPT-4 as the base LLM evaluator, which may introduce systematic biases (e.g., strong propensity for labeling omission errors)
- BooookScore does not weight error types differently - all errors treated equally
- Does not evaluate faithfulness (factual accuracy relative to source), only coherence
- BooookScore is expensive to run since it evaluates each sentence individually
- No validation of recall (only precision validated)
- Error type severity is subjective and not accounted for
- Summary-level preference judgments are highly subjective and do not correlate with BooookScore

## Testable Properties
- BooookScore values must be in [0, 1] (proportion of error-free sentences)
- Hierarchical merging should produce shorter summaries than incremental updating for the same model and chunk size
- BooookScore should be independent of summary length (no correlation observed)
- The metric should have high bootstrapping stability (observed std dev of 0.015 across 1000 bootstrap samples)
- Claude 2 with larger chunk sizes should produce higher BooookScore for incremental updating
- LLaMA-2-7B-Instruct should show dramatically higher repeated trigram percentage than all other models
- Increasing chunk size for hierarchical merging should NOT consistently improve BooookScore

## Relevance to Project
This paper is directly relevant to the metanovel project in several ways:
1. **Evaluation of generated summaries**: The BooookScore metric and eight-category error taxonomy can be used to evaluate coherence of any LLM-generated narrative text, not just summaries
2. **Error taxonomy for narrative coherence**: The eight error types (entity omission, event omission, causal omission, discontinuity, salience, language, inconsistency, duplication) map directly to coherence problems in generated stories
3. **Chunk-and-combine strategies**: The hierarchical merging and incremental updating approaches are directly analogous to chapter-by-chapter story generation with context management
4. **Prompts**: The paper provides complete prompts for summarization, updating, compression, artifact removal, and BooookScore evaluation (Appendix M)
5. **Model selection guidance**: The finding that Claude 2 benefits from larger chunk sizes while GPT-4 produces the most detailed summaries informs model selection for long-form generation tasks

## Open Questions
- [ ] How well does BooookScore transfer to evaluating generated stories (not summaries)?
- [ ] Would the error taxonomy need extension for evaluating fiction generation (e.g., character consistency, plot coherence)?
- [ ] Does the detail-vs-coherence tradeoff between incremental and hierarchical approaches apply to story generation?
- [ ] Can the BooookScore prompt be adapted to evaluate chapter-level coherence within a generated novel?

## Related Work Worth Reading
- Wu et al. (2021) - Recursively summarizing books with human feedback (original book summarization via RL, hierarchical merging origin)
- Kryscinski et al. (2022) - BOOKSUM dataset for long-form narrative summarization
- Goyal et al. (2022a) - SNaC: Coherence error detection for narrative summarization (predecessor error taxonomy)
- Krishna et al. (2023) - LongEval: Guidelines for human evaluation of faithfulness in long-form summarization
- Liu et al. (2023a) - Lost in the middle: How language models use long contexts

## Collection Cross-References

### Already in Collection
- **Subbiah_2024_ReadingSubtext** - also evaluates LLM summarization of fiction with expert annotators and error taxonomies; BooookScore focuses on coherence while Subbiah focuses on faithfulness/subtext
- **Subbiah_2024_STORYSUMM** - related benchmark for story summary faithfulness evaluation with sentence-level annotations
- **Chhun_2024_LLMStoryEvaluation** - evaluates LLMs as story evaluators; BooookScore provides a complementary coherence-focused automatic metric
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; BooookScore adds a book-length-specific coherence metric to this landscape

### New Leads (Not Yet in Collection)
- Wu et al. (2021) - "Recursively summarizing books with human feedback" - the foundational paper for hierarchical book summarization via RL
- Goyal et al. (2022a) - "SNaC: Coherence error detection for narrative summarization" - predecessor error taxonomy this work extends
- Krishna et al. (2023) - "LongEval: Guidelines for human evaluation of faithfulness in long-form summarization" - evaluation methodology this work builds on
- Adams et al. (2023) - "From sparse to dense: GPT-4 summarization with chain of density prompting" - related summarization approach
- Liu et al. (2023a) - "Lost in the middle" - context utilization findings relevant to long-form generation

### Supersedes or Recontextualizes
- None directly, though the finding that existing reference-free metrics (BLANC, SUPERT) are inadequate for book-length evaluation adds important context to any papers in the collection that rely on these metrics.
