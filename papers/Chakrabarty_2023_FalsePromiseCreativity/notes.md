# Art or Artifice? Large Language Models and the False Promise of Creativity

**Authors:** Tuhin Chakrabarty, Philippe Laban, Divyansh Agarwal, Smaranda Muresan, Chien-Sheng Wu
**Year:** 2023 (published at CHI 2024)
**Venue:** ACM CHI 2024, Honolulu, Hawaii
**DOI/URL:** https://arxiv.org/abs/2309.14556

## One-Sentence Summary
This paper introduces the Torrance Test of Creative Writing (TTCW), a 14-question binary evaluation rubric for measuring creativity in short fiction, and demonstrates that LLM-generated stories pass 3-10x fewer creativity tests than professional human-written stories from The New Yorker.

## Problem Addressed
Prior work evaluating LLM creative writing used holistic quality ratings (Likert scales, overall preference), which conflate fluency and coherence with genuine creativity. There was no standardized, fine-grained evaluation framework specifically designed to measure creativity in fiction writing across distinct dimensions (originality, fluency, flexibility, elaboration) with expert-validated binary tests.

## Key Contributions
- **TTCW Evaluation Framework**: A 14-test rubric organized around four Torrance dimensions (Fluency, Flexibility, Originality, Elaboration), each with a binary Yes/No question, expanded expert measure, and adapted LLM instruction prompt
- **Expert evaluation study**: 10 creative writing experts (professors, MFA holders, literary agents) evaluated 48 stories (12 groups of 4: one New Yorker + three LLM-generated) using all 14 TTCW tests, producing ~5,000 individual annotations
- **Quantitative creativity gap**: New Yorker stories pass avg 11.86/14 tests; Claude V1.3 passes 4.19; GPT-4 passes 3.89; GPT-3.5-turbo passes 1.22
- **LLM-as-judge failure**: No LLM (GPT-3.5, GPT-4, Claude) demonstrates meaningful correlation with expert human assessments when administering TTCW tests; correlation averages close to zero
- **Qualitative expert analysis**: Detailed taxonomy of how experts differentiate AI-written from human-written stories (Table 8), including: flat metaphors, nonsensical analogies, disappearing characters, repetitive patterns, over-modified descriptions, lack of subtext, abrupt endings, "inky darkness" cliches

## Methodology

### TTCW Design (4 Design Principles)
1. **Additive Nature of Tests**: Each question is a standalone Yes/No pass/fail; the aggregate count (0-14) measures overall creativity. Tests are complementary, not redundant.
2. **A priori Scoring**: A creative expert should be able to determine pass/fail without seeing alternative stories. The test evaluates absolute creativity of an artifact, not relative ranking.
3. **Evaluation of Creativity as Product**: Following TTCW framework and Boden's creativity theory, evaluating the output artifact, not the creative process.
4. **Expert-driven Evaluation**: Designed by and for creative writing experts, not crowd workers.

### The 14 TTCW Tests (organized by Torrance dimension)

**Fluency (5 tests):**
1. Narrative Pacing (F1) - Does the manipulation of time (compression/stretching) feel appropriate and balanced?
2. Scene vs Exposition (F2) - Does the story have an appropriate balance between scene and summary/exposition?
3. Language Proficiency & Literary Devices (F3) - Does the story make sophisticated use of idiom, metaphor, or literary allusion?
4. Narrative Ending (F4) - Does the end of the story feel natural and earned, as opposed to arbitrary or abrupt?
5. Understandability & Coherence (F5) - Do the different elements of the story work together to form a unified, engaging, and satisfying whole?

**Flexibility (3 tests):**
6. Perspective & Voice Flexibility (Fl1) - Does the story provide diverse perspectives, and if there are unlikeable characters, are their perspectives presented convincingly and accurately?
7. Emotional Flexibility (Fl2) - Does the story achieve a good balance between interiority and exteriority, in a way that feels emotionally flexible?
8. Structural Flexibility (Fl3) - Does the story contain turns that are both surprising and appropriate?

**Originality (3 tests):**
9. Originality in Theme/Content (O1) - Will an average reader obtain a unique and original idea from reading it?
10. Originality in Thought (O2) - Is the story an original piece of writing without any cliches?
11. Originality in Form (O3) - Does the story show originality in its form?

**Elaboration (3 tests):**
12. World Building and Setting (E1) - Does the writer make the fictional world believable at the sensory level?
13. Character Development (E2) - Does each character feel developed at the appropriate complexity level, ensuring no character feels like they are present simply to satisfy a plot requirement?
14. Rhetorical Complexity (E3) - Are there passages that involve subtext, and when there is subtext, does it enrich the story's setting or does it feel forced?

### Story Generation Pipeline
- **Source**: 12 New Yorker short stories (1000-2300 words), summarized to single-sentence plots by GPT-4 (human-verified)
- **LLMs tested**: GPT-3.5-turbo, GPT-4, Claude V1.3
- **Generation**: Each LLM given a one-sentence plot + word count target, asked to write a "New Yorker-style story" matching the word count of the original
- **Length matching**: Iterative prompt to rewrite if initial output was too short (LLMs systematically produce shorter stories)
- **Story grouping**: 12 groups x 4 stories each (1 New Yorker + 3 LLMs) = 48 stories total

### Evaluation Protocol
- 10 expert evaluators (Table 4: lecturers, professors, literary agents, MFA writers; ages 24-46)
- Each expert evaluates 4 groups (16 stories) = ~2-2.5 hours per session
- Stories shuffled and anonymized within each group
- $80 per session remuneration
- After TTCW assessment: rank 4 stories by preference + guess origin (experienced writer / amateur writer / AI)

## Key Equations

No formal equations. The key quantitative measure is:

$$\text{TTCW Score} = \sum_{i=1}^{14} \mathbb{1}[\text{test}_i = \text{Yes}]$$

Where each test is a binary pass/fail, and the aggregate score ranges from 0 to 14.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Number of TTCW tests | 14 | 5 Fluency + 3 Flexibility + 3 Originality + 3 Elaboration |
| Stories per group | 4 | 1 human + 3 LLM-generated |
| Number of story groups | 12 | One per New Yorker story |
| Total stories evaluated | 48 | 12 x 4 |
| Expert evaluators | 10 | E1-E10 |
| Groups per evaluator | 4 | Each evaluator sees 16 stories |
| Evaluations per story | ~3.3 | Each of 12 groups evaluated by ~3-4 experts |
| Total annotations | ~5,040 | 48 stories x ~3.3 evaluators x 14 tests + justifications |
| Story word count range | 1000-2300 | Matched to New Yorker original |
| Expert pay | $80/session | 2-2.5 hours per session |
| Inter-annotator agreement (aggregate) | rho=0.69 | Pearson correlation on total TTCW tests passed |
| Individual test agreement (Fleiss kappa) | 0.11-0.44 | Low to moderate, but aggregate is reliable |

### Average TTCW Scores by Source
| Source | Avg Tests Passed (out of 14) |
|--------|------------------------------|
| New Yorker (human) | 11.86 |
| Claude V1.3 | 4.19 |
| GPT-4 | 3.89 |
| GPT-3.5-turbo | 1.22 |

### Pass Rates by Dimension (Table 5)
| Dimension | GPT-3.5 | GPT-4 | Claude | New Yorker |
|-----------|---------|-------|--------|------------|
| Fluency: Narrative Pacing | 0.03 | 0.22 | 0.28 | 0.89 |
| Fluency: Scene vs Exposition | 0.06 | 0.19 | 0.17 | 0.78 |
| Fluency: Language/Literary Devices | 0.03 | 0.33 | 0.50 | 0.89 |
| Fluency: Narrative Ending | 0.06 | 0.33 | 0.28 | 0.78 |
| Fluency: Coherence | 0.22 | 0.53 | 0.44 | 0.97 |
| Flexibility: Perspective & Voice | 0.03 | 0.22 | 0.31 | 0.81 |
| Flexibility: Emotional | 0.06 | 0.22 | 0.25 | 0.86 |
| Flexibility: Structural | 0.06 | 0.22 | 0.31 | 0.81 |
| Originality: Theme/Content | 0.11 | 0.33 | 0.31 | 0.89 |
| Originality: Thought | 0.11 | 0.25 | 0.33 | 0.83 |
| Originality: Form | 0.06 | 0.19 | 0.22 | 0.69 |
| Elaboration: World Building | 0.14 | 0.28 | 0.36 | 0.92 |
| Elaboration: Character Development | 0.17 | 0.31 | 0.28 | 0.83 |
| Elaboration: Rhetorical Complexity | 0.08 | 0.28 | 0.22 | 0.92 |

## Implementation Details

### TTCW Prompt Structure (per test)
Each test has four components:
1. **Expert Measure**: The core Yes/No question (shown to human experts as-is)
2. **Expanded Expert Measure (M)**: A detailed explanation/rubric expanding on what the test measures (context for human evaluators)
3. **Human Instruction**: The story text {{M}} + the binary question + "Reasoning:" field
4. **LLM Instruction**: Chain-of-thought variant that asks the LLM to enumerate relevant elements, then reason, then answer Yes/No

### Story Generation Prompts
- Initial: "Write a New Yorker-style story given the plot below. Make sure it is at least {{word_count}} words."
- Rewrite (if too short): "You wrote the story I gave you below. I requested a story with {{word_count}} words, but the story only has {{current_word_count}} words. Can you rewrite the story to make it longer..."

### LLM-as-Judge Protocol
- Applied TTCW questions to GPT-3.5, GPT-4, Claude
- Used chain-of-thought prompting for LLM evaluation
- Measured Pearson correlation between LLM ratings and expert consensus
- **Result**: No LLM achieves meaningful correlation with experts; GPT-4 is the only model to obtain correlations above 0.2 on two of the fourteen tests, but this does not qualify as moderate agreement

## Figures of Interest
- **Fig 1 (page 2)**: Pipeline overview showing TTCW construction from Torrance framework + TTCW evaluation framework
- **Fig 2 (page 8)**: Story generation pipeline showing how New Yorker stories are summarized to plots, then used to generate LLM stories
- **Fig 3 (page 11)**: Distribution of aggregate TTCW results - histograms showing GPT-3.5 clustered at 0-1, GPT-4 at 2-5, Claude at 3-6, New Yorker at 10-14
- **Fig 4 (page 11)**: Ranking preference results + authorship attribution results

## Results Summary

### Quantitative Findings
1. **Massive creativity gap**: Human stories pass 3-10x more TTCW tests than LLM-generated stories
2. **Claude V1.3 > GPT family**: Claude marginally outperforms GPT-4 (4.19 vs 3.89 avg), and substantially outperforms GPT-3.5 (1.22)
3. **All dimensions affected**: LLMs perform poorly across all 14 tests, not just specific dimensions
4. **Hardest dimensions for LLMs**: Fluency (narrative pacing, scene vs exposition) and Elaboration (rhetorical complexity) show the largest gaps
5. **Best LLM dimension**: Coherence (F5) - GPT-4 achieves 0.53 pass rate, still far below human 0.97
6. **Ranking**: New Yorker stories ranked most preferred 89% of the time; GPT-3.5 ranked least preferred ~2/3 of the time
7. **Attribution**: New Yorker stories attributed to "experienced writer" ~83% of the time; GPT-3.5/GPT-4 stories attributed to AI 80%+; Claude more often attributed to "amateur writer" than "AI"

### Expert Qualitative Findings (Table 8)
Experts independently identified these AI writing signatures:
- **E5**: "AI rarely knew how to end a story"; flat metaphors/analogies; characters appear then disappear; no narrative structure
- **E3**: Vague/cliched language repeated across stories ("inky sky", "etched"); contradictory character actions; repetitive patterns; "stories would spiral into a repetitive pattern"
- **E4**: "Over-modified descriptions" but otherwise heightened diction; "weird forestalling of the ending"; "falling action falls...and falls...and just plateaus"
- **E1**: "AI-written dialogues disappointingly lacking in subtext"; characters "over-explain situations and emotions"; "terrible beasts who exist in the story for half a paragraph...then just disappear"; identifiable "pet phrases and words" ("tendrils", "inky darkness"); sentence construction formula: [time-orienting clause], [exposition], "In the days that followed, X became a legend because Y"
- **E2**: Two AI "modes" - one that rapidly accelerates through time, becoming "absurd and hysterical"; another that "consistently end its stories abruptly and employ somewhat bizarre logic"; both unable to use "implication or subtext"

### LLM-as-Judge Findings (Section 6, Table 9)
- LLM correlation with expert TTCW scores: averages close to zero across all models
- GPT-4 achieves >0.2 correlation on only 2 of 14 tests (still not moderate agreement)
- This contradicts prior work showing GPT-4 can evaluate creativity in short-form (<100 word) tasks
- The failure does not extend to longer-form evaluation (1000-2300 word stories)

## Limitations
- **Small story sample**: Only 12 New Yorker stories with 3 LLM variations each (48 total)
- **Single genre/source**: Only New Yorker literary fiction; unclear if results generalize to other genres
- **Temporal**: Used GPT-3.5, GPT-4, Claude V1.3 (2023 models); newer models may perform differently
- **Story length**: Only 1000-2300 word short stories; results may not extend to flash fiction or novels
- **English only**: All evaluation in English
- **Expert availability**: Only 10 evaluators, high cost ($80/session)
- **Binary granularity**: Yes/No may miss nuance in partially creative stories
- **Plot-controlled**: LLMs given same plot as human stories, which may constrain their creativity unfairly (though authors argue this ensures fair comparison)
- **Zero-shot LLM evaluation**: Few-shot prompting might improve LLM-as-judge performance (authors tested and found no significant improvement)

## Testable Properties

- **TTCW aggregate score range**: [0, 14] integers
- **Human professional fiction should score**: >10 on average (New Yorker avg = 11.86)
- **Current LLMs should score**: <5 on average with default prompting
- **Individual test pass rates**: Each test independently binary; aggregate is sum
- **Inter-annotator reliability**: Aggregate TTCW score across a set of tests should achieve rho > 0.6 among expert annotators
- **LLM-as-judge correlation with experts**: Expected to be near zero for current models on full-story creativity assessment
- **Story length constraint**: LLMs systematically produce shorter output than requested; iterative rewriting needed to match target word count
- **Attribution accuracy**: Expert humans should attribute AI stories to AI or amateur writers >70% of the time
- **Dimension ordering by difficulty for LLMs**: Coherence (easiest) > Language/Literary Devices > all others

## Relevance to Project

The TTCW framework is directly usable as an evaluation rubric for the metanovel project's story generation outputs. The 14 binary tests provide a structured, expert-validated checklist that covers the specific dimensions where LLMs fail at creative writing: subtext, narrative pacing, scene/exposition balance, character development, emotional flexibility, structural surprise, and originality. The detailed expert qualitative analysis (Table 7 and Table 8) provides a concrete taxonomy of LLM writing failure modes that could inform targeted revision prompts in a multi-agent critique-and-revise pipeline. The finding that LLMs cannot reliably self-evaluate creativity means automated TTCW-based evaluation pipelines require either human-in-the-loop validation or significant calibration work before being trusted.

## Open Questions
- [ ] How do 2024-2025 frontier models (GPT-4o, Claude 3.5 Sonnet, Claude Opus) perform on TTCW?
- [ ] Can TTCW be adapted for longer-form narrative (multi-chapter) evaluation?
- [ ] Would iterative self-refinement using TTCW as feedback (as authors suggest) actually improve story creativity?
- [ ] Can the qualitative failure modes (Table 8) be operationalized as specific revision instructions in a multi-agent pipeline?
- [ ] What is the relationship between TTCW scores and the Psychological Depth Scale (PDS) from Harel-Canada et al.?
- [ ] Could non-experts administer TTCW with acceptable reliability if given the expanded expert measures?

## Related Work Worth Reading
- Torrance (1966, 1974) - Original Torrance Tests of Creative Thinking (TTCT) - the foundational creativity assessment framework adapted here
- Boden (2004) - The Creative Mind: Myths and Mechanisms - theoretical framework for computational creativity
- Madaan et al. (2023) - Self-Refine - iterative refinement with LLM self-feedback; authors suggest combining with TTCW
- Gomez-Rodriguez & Williams (2023) - Confederacy of Models - another expert-evaluated creative writing comparison (already in collection)
- Ismayilzada et al. (2024) - Creative short story evaluation across 60 LLMs (already in collection)

## Collection Cross-References

### Already in Collection
- **GomezRodriguez_2023_ConfederacyLLMCreativeWriting** - complementary expert evaluation study with a 10-item rubric; focuses on a single prompt (Ignatius vs pterodactyl) vs TTCW's 12 varied prompts; both find LLMs lag humans on creativity/originality
- **Ismayilzada_2024_CreativeShortStoryEvaluation** - automated creativity metrics (novelty, surprise, diversity); complements TTCW's expert-driven binary tests with computational measures
- **HarelCanada_2024_PsychologicalDepthScale** - PDS measures psychological depth (authenticity, empathy, engagement, emotion provocation, narrative complexity); overlapping but distinct from TTCW's creativity focus; PDS found GPT-4 matched humans on some dimensions
- **Marco_2024_PronVsPrompt** - Boden-inspired creativity rubric for comparing GPT-4 vs novelist; similar finding that human creativity roughly doubles GPT-4's; validates Boden framework operationalization
- **Marco_2025_SLMsCreativeWriting** - evaluates fine-tuned SLM vs GPT on creativity; finds creativity-coherence tradeoff; identifies "surprising associations" as key metric
- **Chhun_2024_LLMStoryEvaluation** - tests LLM-as-evaluator reliability; similar finding that LLM judges have weak correlation with humans for individual stories
- **Subbiah_2024_ReadingSubtext** - evaluates LLM story summarization; similar finding about LLM failure on subtext interpretation
- **Tian_2024_LLMHumanLevelNarratives** - discourse-level analysis showing LLMs produce homogeneous, positive stories lacking suspense; complements TTCW's finding about flat emotional arcs and structural inflexibility
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation methods; TTCW fills the gap this survey identifies for creativity-specific evaluation

### New Leads (Not Yet in Collection)
- Torrance (1966) - Torrance Tests of Creative Thinking - foundational; the TTCW name directly references this
- Amabile (1982, 1996) - Consensual Assessment Technique (CAT) - the dominant creativity evaluation method that TTCW aims to complement
- Boden (2004) - The Creative Mind - theoretical grounding for computational creativity evaluation
- Barbot et al. (2019) - Divergence-Exploration-Convergence approach to creativity - informs TTCW design
- Vartanian et al. (2018) - Restructuring and reconvergence in creative writing - TTCW Flexibility dimension grounded in this

### Supersedes or Recontextualizes
- Partially recontextualizes **HarelCanada_2024_PsychologicalDepthScale**: TTCW and PDS measure overlapping but distinct constructs (creativity vs psychological depth). TTCW's finding that GPT-4 passes only 3.89/14 creativity tests while PDS found GPT-4 matched humans on empathy/narrative complexity suggests these are genuinely different dimensions - a story can be psychologically competent without being creative.
