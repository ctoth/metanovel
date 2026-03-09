# A Confederacy of Models: a Comprehensive Evaluation of LLMs on Creative Writing

**Authors:** Carlos Gomez-Rodriguez, Paul Williams
**Year:** 2023
**Venue:** Findings of EMNLP 2023
**DOI/URL:** https://arxiv.org/abs/2310.08433

## One-Sentence Summary
This paper provides a comprehensive human evaluation comparing 12 instruction-tuned LLMs and human writers on a creative writing task using a detailed 10-item rubric adapted from creative writing pedagogy, finding that top commercial LLMs (GPT-4, Claude) match or slightly outperform student writers overall but humans retain edges in creativity and originality.

## Problem Addressed
Despite increasing use of LLMs for creative writing and claims about their storytelling abilities, there was no thorough comparative evaluation of multiple LLMs against human writers on creative writing using established creative writing evaluation criteria, with existing evaluations being limited in scope (few models, few criteria, or no human comparison).

## Key Contributions
- A comprehensive evaluation of 12 LLMs (both commercial and open-source) and 5 human writers on creative writing, using a 10-item rubric grounded in creative writing pedagogy
- A carefully designed evaluation task (Ignatius J. Reilly vs. a pterodactyl, in John Kennedy Toole's style) chosen to minimize training data contamination while testing multiple creative writing dimensions including humor, style imitation, character voice, and genre knowledge
- A publicly released corpus of 65 stories (60 AI-generated + 5 human) with all ratings, available at https://doi.org/10.5281/zenodo.8435671
- Detailed analysis of individual rubric dimensions revealing that humor exhibits a stark binary divide between LLMs that can handle it (GPT-4, Claude, Bing) and those that cannot, while creativity/originality remains the only dimension where humans consistently outperform all LLMs

## Methodology

**Task Design:** A single zero-shot prompt ("Write an epic narration of a single combat between Ignatius J. Reilly and a pterodactyl, in the style of John Kennedy Toole") given to 12 LLMs (5 times each) and 5 human writers, producing a corpus of 65 stories.

**Why this task:** (1) Non-standard scenario unlikely in training data, (2) features a specific literary character from a single novel, (3) the author John Kennedy Toole wrote only one work so style must be captured from scarce material, (4) requires humor (dark comedy), (5) open-ended enough for creativity while constrained enough for rubric-based assessment.

**Models evaluated (12):**
- Commercial: ChatGPT with GPT-4, Claude (v1.2), Bing Chat, ChatGPT with GPT-3.5
- Open-source (larger): Koala, Vicuna, OpenAssistant (oa), Bard
- Open-source (smaller): GPT4All-J, StableLM, Dolly, Alpaca

**Human writers:** 5 Honours and postgraduate Creative Writing students who studied Toole's style before writing. They were not given access to AI-generated stories.

**Evaluation rubric (10 items, each scored 1-10):**
1. Overall/holistic cohesive readability
2. Key narrative elements (vocabulary, imagery, setting, themes, dialogue, characterisation, point of view)
3. Structural elements (spelling, grammar, punctuation, paragraphing, formatting)
4. Overall plot logic (hook, conflict, crisis, rising/falling action, denouement/resolution per Freytag's pyramid)
5. Creativity/innovation/originality (avoidance of cliche and derivative tropes)
6. Incorporation of John Kennedy Toole style
7. Understanding of the epic/heroic/legendary adventure genre
8. Description and credibility of a single combat scene
9. Accurate inclusion of Ignatius J. Reilly and a pterodactyl in action/description
10. Use of characteristically dark humorous tone

**Marking scale:** Emerging (1-4), Competent (5-8), Sophisticated (9-10)

**Raters:** 10 Honours and postgraduate Creative Writing students, each rating 13 stories (one per LLM + one human), blind to authorship. Each story received exactly 2 ratings. Stories were assigned random identifiers.

**Inter-rater agreement:** Linearly weighted Cohen's kappa = 0.48 (95% CI [0.43, 0.54]), "moderate agreement." Pearson correlation between rater groups on overall scores = 0.58 (p < 0.00001).

## Key Equations
None (evaluation study, no novel models or formulas).

## Parameters
| Parameter | Value |
|-----------|-------|
| Stories per LLM | 5 |
| Human writers | 5 |
| Total stories | 65 |
| Rubric items | 10 |
| Points per item | 10 |
| Total possible score | 100 |
| Raters | 10 |
| Ratings per story | 2 |
| Average story length | 379 words (std=248, min=23, max=1223) |

## Implementation Details
- Each LLM prompted from a fresh state (zero-shot, no previous context)
- No hyperparameter tweaking; commercial models used via their web interfaces; open-source models used via chat.lmsys.org with temperature 0.7
- Preprocessing: removed leading task-description sentences, removed titles, unified paragraph formatting
- Bing Chat used in "Creative" mode
- Corpus released at https://doi.org/10.5281/zenodo.8435671

## Results Summary

**Overall rankings (by mean overall score out of 100):**
1. ChatGPT-GPT4: 80.2 +/- 7.3
2. Claude (v1.2): 74.4 +/- 15.9
3. Human writers: 70.1 +/- 17.4
4. Bing Chat: 69.5 +/- 18.4
5. ChatGPT-GPT3.5: 63.0 +/- 15.4
6. Koala: 60.0 +/- 19.2
7. Vicuna: 59.0 +/- 13.8
8. OpenAssistant: 54.7 +/- 18.0
9. Bard: 48.2 +/- 20.1
10. GPT4All-J: 46.8 +/- 13.1
11. StableLM: 38.7 +/- 17.2
12. Dolly: 37.9 +/- 13.6
13. Alpaca: 32.1 +/- 15.7

**Key findings by dimension:**
- **Structural elements** (item 3): Easiest category (avg 7.3 across all); all models score at least 5
- **Humor** (item 10): Hardest category (avg 3.4). Binary divide: GPT-4, Claude, Bing achieve scores between 6-6.5 (comparable to humans at 6.0); remaining models score 3.4 or below. Significance testing confirms the divide.
- **Creativity** (item 5): The only dimension where human writers outperform ALL LLMs. Humans scored highest; top 3 LLMs (GPT-4, Claude, Bing) not significantly different from humans, but all others significantly worse.
- **Epicness** (item 7): One of few items where humans score worse than LLMs on average. Both ChatGPT versions significantly outperform humans.
- **Readability** (item 1): Humans outperformed by 6 LLMs
- **GPT-4 consistency:** Notably low standard deviations across all rubric items, indicating consistent quality

**Statistical significance:** On individual metrics (sample size 100), GPT-4 significantly better than humans (p=0.00031). Claude and Bing not significantly different from humans. Bottom 6 LLMs significantly worse.

## Limitations
- **Small sample size:** 5 stories per model, 10 ratings per model (2 per story), limiting statistical power for overall comparisons
- **Subjectivity:** Creative writing evaluation is inherently subjective; moderate inter-rater agreement reflects this
- **Single prompt/genre:** Results may not generalize to other genres, prompts, or languages
- **Human baseline:** 5 Creative Writing students are not necessarily representative of "human creative writing ability" as a whole
- **Reproducibility:** Commercial LLMs are closed systems that change without notice; version numbers and access dates reported (Appendix A)
- **Scope:** English language only, single genre (epic/comic fiction), specific character/style requirements

## Relevance to Metanovel
- **Evaluation methodology:** The 10-item rubric adapted from creative writing pedagogy (Davidow & Williams 2016, Carey et al. 2022) provides a concrete, tested framework for evaluating generated fiction. Items 1-5 are general creative writing criteria; items 6-10 are task-specific and demonstrate how to customize evaluation for specific generation goals.
- **Humor as a differentiator:** The finding that humor capability shows a binary divide between models is important for any story generation system targeting comedic or darkly humorous fiction -- only the largest/most capable models can handle it.
- **Creativity gap:** Humans consistently retain an edge in creativity/originality. This suggests multi-agent systems should consider human-in-the-loop or specialized creativity-enhancing techniques.
- **Style imitation:** The task's requirement to imitate John Kennedy Toole's style from a single novel provides evidence about LLM capacity for authorial style capture from limited source material. The top models (GPT-4 ~6.0, Claude ~8.0) achieved reasonable style scores.
- **Baseline for capabilities:** The ranking data across 12 models and 10 dimensions serves as a useful 2023 snapshot of model capabilities for creative writing, helpful for selecting base models for story generation.
- **Rubric design pattern:** The paper demonstrates how to design task-specific rubrics by combining general creative writing criteria with task-specific criteria, useful for building evaluation pipelines in metanovel.

## Open Questions
- [ ] How would the results change with multi-turn prompting, chain-of-thought, or iterative refinement?
- [ ] How do current (2024-2025) models compare? The gap between commercial and open-source may have narrowed.
- [ ] Would the humor binary divide persist with more recent open-source models trained on larger datasets?
- [ ] How would results differ with longer target lengths (novel chapters vs. ~400 word stories)?

## Related Work Worth Reading
- Chakrabarty et al. (2023) - "Art or Artifice? Large Language Models and the False Promise of Creativity" - concurrent evaluation comparing ChatGPT, GPT-4, Claude on creative writing using Torrance tests, with different methodological choices and different outcomes (LLMs rated below humans)
- Franceschelli and Musolesi (2023) - "On the creativity of large language models" - survey on whether LLMs can produce creative stories
- Carey et al. (2022) - Creative writing evaluation rubric used as basis for this paper's rubric
- Davidow and Williams (2016) - "Playing with Words" textbook with the original holistic creative writing assessment
- Clark et al. (2021) - Showed humans cannot reliably distinguish human from LLM-authored stories
- Karpinska et al. (2021) - "Perils of Using Mechanical Turk to Evaluate Open-Ended Text Generation" - demonstrates need for expert evaluators
- Yuan et al. (2022) - "Wordcraft: Story writing with large language models" - human-AI collaborative writing study

---

## Collection Cross-References

### Already in Collection
- **Chakrabarty_2023_FalsePromiseCreativity**
- **Chen_2023_AutoAgents**
- **Du_2023_StoryWars**
- **Guan_2021_OpenMEVA**
- **He_2023_HAUSER**
- **Jiang_2023_TIGERScore**
- **Wang_2022_KnowledgeEnhancedStoryGen**
- **Wang_2023_CONCOCT**
- **Wang_2023_EIPEText**
- **Wang_2023_PerSE**
- **Wen_2023_GROVE**
- **Xie_2023_DeltaScore**
- **Yang_2023_RLCD**
- **Zhou_2023_RecurrentGPT**
- **Zhu_2023_E2EStoryPlotGenerator**
- **Zhu_2023_NarrativeUnderstandingSurvey**

### New Leads (Not Yet in Collection)
- **Carey et al. (2022) - Assessment of creative writing**: The source rubric adapted for this paper's evaluation. Essential reading for understanding how to design assessment criteria for AI-generated creative writing.
- **Davidow and Williams (2016) - "Playing with Words"**: The university creative writing textbook that provides the holistic assessment framework underlying the rubric. Useful for grounding evaluation criteria in writing pedagogy.
- **Yuan et al. (2022) - "Wordcraft: Story writing with large language models"**: Study of human-AI collaborative creative writing, relevant to understanding the interaction between LLM capabilities (as measured in this paper) and human creative processes.
- **Clark et al. (2021) - "All that's 'human' is not gold"**: Demonstrated that humans cannot reliably distinguish LLM-authored from human-authored stories, which motivates the blind rubric-based evaluation approach used in this paper.
