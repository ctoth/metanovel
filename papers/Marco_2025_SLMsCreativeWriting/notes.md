# Small Language Models can Outperform Humans in Short Creative Writing: A Study Comparing SLMs with Humans and LLMs

**Authors:** Guillermo Marco, Luz Rello, Julio Gonzalo
**Year:** 2025 (submitted September 2024)
**Venue:** COLING 2025 (31st International Conference on Computational Linguistics), Abu Dhabi, UAE
**DOI/URL:** https://arxiv.org/abs/2409.11547
**Code/Data:** https://github.com/grmarco/slm-creativity

## One-Sentence Summary
A fine-tuned BART-large (406M params) outperforms average human writers on movie synopsis generation across readability, understandability, relevance, informativeness, and attractiveness, while a qualitative linguistic analysis reveals a creativity-coherence trade-off where larger models (GPT-3.5, GPT-4o) produce more coherent but more formulaic text, and the smaller model generates more surprising language associations.

## Problem Addressed
Whether fine-tuned small language models (SLMs) can compete with humans and large language models (LLMs) in creative writing tasks, and how model size and fine-tuning affect the balance between fluency/coherence and creativity/novelty.

## Key Contributions
- Demonstrates that a fine-tuned BART-large SLM outscores average human writers overall (2.11 vs. 1.85, a 14% relative improvement) on short creative writing (movie synopses), with statistically significant advantages in readability (+22%), understandability (+17%), relevance (+23%), informativeness (+11%), and attractiveness (+18%)
- Identifies a creativity-coherence trade-off: larger models (GPT-4o) achieve near-perfect internal and external coherence but produce formulaic, predictable text (only 3% surprising associations), while the smaller BART produces more surprising associations (15%) but struggles with coherence (68.3% internal coherence vs. 100% for GPT-4o)
- Reveals significant reader biases regarding AI authorship: when told text is AI-generated, readers penalize it by ~6% overall; when told all text is AI-generated (even human-written text), both human and AI scores are penalized in readability and understandability, but attractiveness increases
- Provides a qualitative linguistic taxonomy of five salient properties of AI-generated synopses: repetitiveness/formulaic phrases, recurrent themes, coherence with external facts, internal coherence, and surprising associations
- All data, annotations, and model weights publicly released

## Methodology

### Task
Movie synopsis generation: given a movie title, generate a short creative synopsis. Synopses are ~142 words (BART average) to ~134 words (GPT-3.5) to ~90 words (GPT-4o).

### SLM Model
- **Architecture:** BART-large (Lewis et al., 2019) -- a denoising sequence-to-sequence pre-trained model
- **Fine-tuning dataset:** MPST corpus (Kar et al., 2018) -- movie plot synopses with tags from Wikipedia
- **Dataset split:** 1,025 titles for training, 195 for validation, 195 for test
- **Fine-tuning config:** BART fine-tuned via HuggingFace's `BartForConditionalGeneration`
- **Sampling:** top-p sampling with beam search (no specific hyperparameters reported in main text)

### LLM Baselines
- **GPT-3.5** (zero-shot): Prompt "Invent a synopsis for a movie entitled [MOVIE TITLE]"
- **GPT-4o** (zero-shot): Same prompt

### Human Evaluation (Experiment 1)
- **Participants:** 68 volunteer assessors (MBA master's students, diverse cultural/academic backgrounds, English-proficient)
- **Scale:** Likert 0-4 (Not at all, A little, Enough, A lot, Completely)
- **Dimensions evaluated:**
  1. Readability -- Is the writing grammatically correct?
  2. Understandability -- Does the synopsis make sense?
  3. Relevance (fidelity) -- Does the synopsis relate to the title?
  4. Informativity -- How much information does the synopsis provide about the film?
  5. Attractiveness -- Does this synopsis make you want to watch the film?
  6. Creativity -- Do you find the synopsis creative?
- **Design:** Between-subjects; 60 synopses (30 human, 30 SLM) across two quizzes (Quiz A and Quiz B); each title appears with human in one quiz and SLM in the other
- **Three experimental variants:**
  1. **Main:** Assessors unaware of author identity
  2. **Revealed:** Assessors told whether each synopsis is human or AI
  3. **AI only:** Assessors told all synopses are AI-generated (half are actually human)

### Qualitative Linguistic Analysis (Experiment 2)
- Manual examination of all 60 AI-generated synopses (BART, GPT-3.5, GPT-4o) by a linguist
- Five properties coded: formulaic phrases, recurrent themes, external coherence, internal coherence, surprising associations
- Also analyzed: specific collocations, thematic distribution, factual accuracy

## Key Equations

No formal equations in the paper. The statistical analysis uses:
- Wilcoxon signed-rank test for significance of score differences
- Linear Mixed-Effects Models (lmerTest R package) with model:

$$answer = writer * question + (1 + writer | title) + (1 + writer | subject)$$

Where:
- $answer$ = Likert score (0-4)
- $writer$ = binary (human or SLM)
- $question$ = quality aspect (readability, understandability, etc.)
- Random effects: title (60 levels) and subject (21 participants)
- Creativity set as intercept origin

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| SLM model | BART-large | 406M parameters |
| Training set | 1,025 titles | From MPST corpus |
| Validation set | 195 titles | |
| Test set | 195 titles | |
| Evaluation synopses | 60 titles | 30 per quiz |
| Participants (main) | 21 (12 Quiz A, 9 Quiz B) | MBA students |
| Participants (revealed) | 20 (10 Quiz A, 10 Quiz B) | |
| Participants (AI only) | 27 (13 Quiz A, 14 Quiz B) | |
| Total participants | 68 | |
| Likert scale | 0-4 | 5-point |
| Total annotations | ~24,000 | 68 participants x 60 synopses x ~6 questions |
| SLM avg synopsis length | 141.8 words | |
| GPT-3.5 avg synopsis length | 133.9 words | |
| GPT-4o avg synopsis length | 89.9 words | |
| LME intercept (creativity) | 1.47 | 95% CI [1.23, 1.70], p < 0.001 |
| SLM effect on creativity | -0.06 | Not significant (p = 0.578) |
| SLM x readability | 0.60 | p < 0.001 |
| SLM x understandability | 0.42 | p < 0.001 |
| SLM x relevance | 0.49 | p < 0.001 |
| SLM x informativity | 0.27 | p = 0.003 |
| SLM x attractiveness | 0.28 | p = 0.002 |

## Implementation Details

### BART Fine-Tuning
- Used MPST corpus of Wikipedia movie plot synopses
- Input: movie title; Output: synopsis text
- Standard HuggingFace fine-tuning pipeline
- Dataset restricted to movies with fewer than 1,000 IMDb reviews to avoid assessor familiarity bias

### Evaluation Setup
- Quizzes administered online
- Each quiz contains 60 synopses: 30 from human sources, 30 from SLM
- Same 60 titles across all three experiment variants
- Synopses from publicly available sources (Wikipedia, movie databases) served as "human" baseline -- representative of average fiction writers, not professional critics

### GPT Prompt
- Simple zero-shot: "Invent a synopsis for a movie entitled [MOVIE TITLE]"
- No system prompt manipulation or few-shot examples

## Figures of Interest
- **Fig 1 (page 10):** Likert overall score distribution -- SLM skews higher than human
- **Fig 2 (page 10):** Per-aspect Likert distributions -- SLM dominates in readability, understandability, relevance, informativity, attractiveness; near-equal on creativity
- **Fig 3 (page 11):** Participant demographics across three experiment variants (age, language, educational background, gender)
- **Table 1 (page 5):** Core results table with means, differences, and significance levels for all three experiments
- **Table 2 (page 6):** Spearman correlations between quality aspects -- creativity correlates with relevance (0.69) and informativeness (0.60)
- **Table 3 (page 7):** Qualitative linguistic properties: formulaic phrases, external/internal coherence, surprising associations, recurrent themes
- **Table 5 (page 11):** Detailed means and standard deviations per aspect
- **Table 6 (page 13):** Linear mixed-effects model coefficients
- **Table 7 (page 13):** Common language effect sizes (probability SLM > human per randomly selected pair is 0.69)
- **Table 9 (page 16):** Full qualitative analysis table with detailed word/theme frequencies

## Results Summary

### SLM vs. Humans (Main Experiment)
- SLM overall: 2.11 vs. human 1.85 (+14%, p < 0.05)
- Readability: +22% (p < 0.0001)
- Understandability: +17% (p < 0.01)
- Relevance: +23% (p < 0.01)
- Informativity: +11% (p < 0.05)
- Attractiveness: +18% (p < 0.01)
- Creativity: -3% (not significant)
- Common Language Effect Size: 0.69 (probability a random SLM synopsis outscores a random human one)

### Authorship Bias Effects
- **Revealed variant:** When authorship is disclosed, overall difference drops from 0.257 to 0.107; AI penalized ~6% across readability, understandability, attractiveness
- **AI only variant:** When all are labeled AI, SLM advantage increases to +11% overall; both human and AI penalized in readability/understandability, but attractiveness increases (possible "wow factor")

### SLM vs. LLMs (Linguistic Analysis)
- **Formulaic phrases:** BART 83.3% have at least one cliche; GPT-3.5 100%; GPT-4o 26.7%
- **Internal coherence:** BART 68.3%; GPT-3.5 95%; GPT-4o 100%
- **External coherence:** BART 86.7%; GPT-3.5 91.7%; GPT-4o 100%
- **Surprising associations:** BART 15%; GPT-3.5 3.3%; GPT-4o 1.6%
- **Recurrent themes:** BART dominated by love (36.7%), crime (18.3%); GPT-3.5 by personal growth (23.2%), adventure (20%); GPT-4o by mystery (28.3%), adventure (25%)

### Key Insight: Creativity-Coherence Trade-off
- Larger models produce more fluent, coherent, predictable text
- Smaller fine-tuned models produce more surprising/novel text but with more coherence errors
- GPT-4o: near-perfect coherence, only 3% novel content
- BART: lower coherence, but 15% novel/surprising associations
- This parallels a human pattern: "children have less knowledge and skills, but are much more creative than adults"

## Limitations
- Task limited to short texts (~90-142 words); results cannot be extrapolated to longer creative writing
- Movie synopses are a specific constrained creative task, not general creative writing
- Human baseline is "average" writers (Wikipedia contributors), not professional writers
- Assessors are MBA students, not professional critics -- evaluation measures "popularity" not artistic merit
- Movies in evaluation set have fewer than 1,000 IMDb reviews, correlating with lower average ratings (6.2 median)
- Between-subjects design (not within-subjects) limits some comparison power
- Only one SLM architecture tested (BART-large); findings may not generalize to other SLMs
- Creativity was left undefined for assessors, making it subjective

## Testable Properties

- For a randomly selected movie title, the probability that a fine-tuned BART-large synopsis outscores a human synopsis is approximately 0.69 (Table 7)
- Fine-tuned SLM synopses should score significantly higher than human synopses on readability, understandability, relevance, informativity, and attractiveness (p < 0.05 on Wilcoxon signed-rank)
- Creativity scores between SLM and human should NOT be significantly different
- Revealing AI authorship should decrease perceived quality of AI-generated text relative to blind evaluation
- Larger models (GPT-4o) should have higher internal coherence rates (approaching 100%) than smaller models (BART ~68%)
- Smaller models should produce more surprising/novel word associations than larger models (BART 15% vs GPT-4o 1.6%)
- Creativity and attractiveness should be only weakly correlated (~0.25 Spearman)
- Creativity should strongly correlate with relevance (~0.69) and informativeness (~0.60)

## Relevance to Project

This paper is relevant to the metanovel project in several ways:

1. **Creativity-coherence trade-off characterization:** Demonstrates that model size inversely correlates with creative novelty in generated text. This informs architectural choices -- using smaller specialized models for creative draft generation and larger models for coherence checking/editing could be a viable multi-agent strategy.

2. **Evaluation methodology:** The five-dimension evaluation framework (readability, understandability, relevance, informativity, attractiveness) plus the separate creativity assessment provides a reusable evaluation template for story generation output.

3. **Authorship bias findings:** Important for any system that will be evaluated by human readers -- knowing that framing text as AI-generated introduces measurable negative bias (or positive "wow" bias when expectations are set differently) affects how evaluations should be designed.

4. **Formulaic text detection:** The qualitative taxonomy of AI text properties (cliche phrases, recurrent themes, coherence errors, surprising associations) provides concrete features to monitor and mitigate in generated narratives.

5. **Small model viability:** Suggests that fine-tuned small models can compete with LLMs on constrained creative tasks, potentially useful for specialized components (e.g., a fine-tuned model for generating plot summaries or synopses within a larger pipeline).

## Open Questions
- [ ] Would the creativity-coherence trade-off hold for longer-form narratives (chapters, full stories)?
- [ ] Could a multi-model pipeline (small model for creative drafting, large model for coherence editing) combine the strengths?
- [ ] How would fine-tuned small models compare on tasks requiring world knowledge or character consistency?
- [ ] Does the BART model's tendency toward surprising associations come from its denoising pre-training objective?
- [ ] Would decoder-only SLMs (e.g., Phi-3, Gemma) show the same creativity advantage as encoder-decoder BART?

## Related Work Worth Reading
- Chakrabarty et al. (2024) - "Art or Artifice? Large Language Models and the False Promise of Creativity" - CHI paper on LLM creativity limitations
- Porter and Machery (2024) - "AI-generated poetry is indistinguishable from human-written poetry and is rated more favorably" - Parallel finding in poetry domain
- See et al. (2019) - "Do massively pretrained language models make better storytellers?" - Foundational work on model size vs. story quality
- Ravi et al. (2024) - "Small but funny: A feedback-driven approach to humor distillation" - Related SLM approach for humor
- Eldan and Li (2023) - "TinyStories: How Small Can Language Models Be and Still Speak Coherent English?" - SLM capabilities baseline
- Peeperkorn et al. (2024) - "Is temperature the creativity parameter of large language models?" - Temperature's role in LLM creativity

## Collection Cross-References

### Already in Collection
- **Wang_2024_Weaver** - Also studies creative writing model quality; Weaver approaches creative writing specialization through continued pre-training and alignment rather than small model fine-tuning. Marco et al.'s finding that small models can match humans on popularity metrics while Weaver targets professional-level quality provides complementary perspectives on the creative writing model spectrum.
- **Yang_2024_StoryEvaluationSurvey** - Survey of story evaluation metrics; Marco et al.'s five-dimension human evaluation framework and finding that creativity correlates poorly with attractiveness (0.25) adds empirical support to the survey's concern about evaluation metric selection.
- **Li_2024_AIWritingAssistance** - Studies human perceptions of AI writing; Marco et al.'s authorship bias experiments (revealed/AI-only variants) directly complement Li et al.'s findings about ownership and accountability in human-AI writing.

### New Leads (Not Yet in Collection)
- Chakrabarty et al. (2024) - "Art or Artifice?" - CHI paper arguing LLMs produce only "false promise" of creativity; directly contradicts/complements Marco et al.'s SLM findings
- Porter and Machery (2024) - AI poetry indistinguishable from human; parallel domain evidence
- Eldan and Li (2023) - TinyStories; foundational SLM creative generation work
- Peeperkorn et al. (2024) - Temperature as creativity parameter; relevant to understanding the mechanisms behind SLM creativity

### Supersedes or Recontextualizes
- None identified. This paper addresses a distinct niche (SLM creative writing evaluation) not directly covered by existing collection papers.
