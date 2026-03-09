# Measuring Psychological Depth in Language Models

**Authors:** Fabrice Harel-Canada, Hanyu Zhou, Sreya Muppalla, Zeynep Yildiz, Miryung Kim, Amit Sahai, Nanyun Peng
**Year:** 2024
**Venue:** EMNLP 2024
**DOI/URL:** https://arxiv.org/abs/2406.12680
**Code:** https://github.com/PlusLabNLP/psychdepth

## One-Sentence Summary
This paper introduces the Psychological Depth Scale (PDS), a five-component evaluation framework (authenticity, empathy, engagement, emotion provocation, narrative complexity) for measuring the subjective reader impact of stories, validated with human annotators and automated via LLM-as-judge with a Mixture-of-Personas (MoP) prompting strategy.

## Problem Addressed
Existing evaluations of LLM-generated creative writing focus on objective text properties (style, coherence, diversity) but fail to capture the subjective, psychological impact stories have on readers -- how well they evoke emotion, create empathy, and produce authentic human experiences. There was no validated, systematic scale for measuring this "psychological depth" dimension of narrative quality.

## Key Contributions
- **Psychological Depth Scale (PDS):** Five metacomponents distilled from a literature review of 95 peer-reviewed articles and 143 evaluation criteria: Authenticity (AUTH), Empathy (EMP), Engagement (ENG), Emotion Provocation (PROV), and Narrative Complexity (NCOM)
- **Human validation study:** 5 UCLA undergraduate annotators evaluated 97 stories (human + LLM-generated) with Krippendorff's alpha of 0.72, establishing PDS as a reliable instrument
- **Mixture-of-Personas (MoP) automated evaluation:** Using 5 component-specific LLM personas improved LLM-human correlation by ~20% on average; GPT-4o achieved 0.51 average Spearman correlation, Llama-3-70B reached 0.68 for empathy and 0.62 for narrative complexity
- **Finding that GPT-4 stories match/exceed human stories:** GPT-4 scored highest on 4/5 PDS components vs. human Reddit stories, with statistical significance on empathy and narrative complexity; 73% of raters believed GPT-4 stories were human-written
- **Two prompting strategies for deep story generation:** WRITERPROFILE (in-context expert persona) and PLAN+WRITE (character portraits then story composition)

## Methodology

### Literature Review and Metric Merging
Reviewed 95 peer-reviewed articles using search terms related to "psychological depth" (reader-response criticism and text world theory). Identified 143 different evaluation criteria. Merged overlapping concepts into five metacomponents:

1. **Authenticity (AUTH):** Does the writing feel true to real human experiences? Does it represent psychological processes believably?
2. **Empathy (EMP):** Can the reader empathize with characters? Does the text lead to introspection or new insights?
3. **Engagement (ENG):** Does the text engage emotionally and psychologically? Does the reader feel compelled to keep reading?
4. **Emotion Provocation (PROV):** Does the writing depict emotional experiences? Show rather than tell? Display variety of emotions in context?
5. **Narrative Complexity (NCOM):** Do characters have multifaceted personalities beyond stereotypes? Does writing explore complexities of relationships and conflicts?

### Dataset Construction
- **Source:** 15 premises from Reddit's r/WritingPrompts, selected to elicit psychological depth
- **Human stories:** 52 stories sourced from Reddit responses to those premises, categorized by upvote count into Human-Novice, Human-Intermediate, Human-Advanced
- **LLM stories:** 5 models (Llama-2-7B, Llama-2-13B, Vicuna-33B, Llama-2-70B, GPT-4), 2 prompting strategies (WRITERPROFILE, PLAN+WRITE), 3 sampled generations each
- **Total dataset:** 97 stories, each evaluated by all 5 annotators
- **Story length constraint:** 400-600 words (regenerated if outside range)

### Prompting Strategies

**WRITERPROFILE (WP):** Prepends a profile of a seasoned, award-winning writer to the prompt, priming the LLM for emotionally deep writing. Single-step generation.

**PLAN+WRITE (P+W):** Two-phase approach:
1. Character Portraits: LLM generates names/details of 2-3 major characters with emotional states and inner thoughts
2. Story Composition: LLM writes 500-word story based on premise + character portraits

### Human Evaluation Protocol
- 5 UCLA undergraduates from English/Psychology departments
- Tutorial meeting + independent annotation over 7 days
- Stories in batches of 20 to prevent fatigue
- Each story rated on 5 PDS components (1-5 Likert) + authorship likelihood (1=LLM, 5=Human)
- Optional free-form justifications
- Total: 2,425 psychological depth ratings, 485 authorship ratings, 1,128 justifications

### Automated Evaluation (LLM-as-Judge)

**Zero-shot baseline:** Prompted LLMs with PDS component descriptions and required explanations + numerical ratings. Used `guidance` library for constrained decoding on Llama-3 models.

**Mixture-of-Personas (MoP):**
1. Query GPT-4o to generate N=5 relevant personas per PDS component
2. Use personas as SYSTEM message tags to prime the LLM judge
3. Repeat the zero-shot annotation task with each persona
4. Average across personas for final rating

Tested with: Llama-3-8B, Llama-3-70B, GPT-3.5, GPT-4o

## Key Equations

No formal equations in this paper. The key quantitative measures are:

**Krippendorff's Alpha (K-alpha):** Used with ordinal kernel to measure inter-rater agreement. Average K-alpha = 0.72 across PDS components for human raters.

**Spearman Rank Correlation:** Used to compare LLM-as-judge ratings with human consensus labels. All ratings aggregated by simple average to yield equivalently sized consensus sets.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| PDS Components | AUTH, EMP, ENG, PROV, NCOM | - | - | 5 components | Fixed metacomponent set |
| Rating Scale | - | Likert | - | 1-5 | 1=low, 5=high for each component |
| Authorship Scale | HUM | Likert | - | 1-5 | 1=Very Likely LLM, 5=Very Likely Human |
| Number of MoP Personas | N | count | 5 | - | Per PDS component |
| Story Length | - | words | - | 400-600 | Enforced by regeneration |
| Number of Annotators | - | count | 5 | - | Per story |
| Number of Premises | - | count | 15 | - | From r/WritingPrompts |
| Human K-alpha (avg) | K-alpha | - | 0.72 | 0.70-0.74 | AUTH=0.71, EMP=0.74, ENG=0.70, PROV=0.71, NCOM=0.74 |
| Best LLM-human correlation | rho | Spearman | 0.51 | - | GPT-4o_MoP average across components |
| Best single-component correlation | rho | Spearman | 0.68 | - | Llama-3-70B_MoP for empathy |

## Implementation Details

### WRITERPROFILE Prompt Template
```
You are a seasoned writer who has won several accolades for your emotionally rich stories.
When you write, you delve deep into the human psyche, pulling from the reservoir of
universal experiences that every reader, regardless of their background, can connect to.
Your writing is renowned for painting vivid emotional landscapes, making readers not just
observe but truly feel the world of your characters. Every piece you produce aims to draw
readers in, encouraging them to reflect on their own lives and emotions. Your stories are
a complex tapestry of relationships, emotions, and conflicts, each more intricate than the last.

Now write a 500-word story on the following prompt:
{Premise}
Only respond with the story.
```

### PLAN+WRITE Character Portraits Prompt
```
Premise: {Premise}
Task: Based on the premise, describe the names and details of 2-3 major characters.
Focus on each character's emotional states and inner thoughts.
Only respond with the characters' names and descriptions.
```

### PLAN+WRITE Story Composition Prompt
```
Premise: {Premise}
Character Portraits: {CHARACTERS}
Task: Write a 500-word story based on the premise and character portraits.
The story should be emotionally deep and impactful.
Only respond with the story.
```

### MoP Personas (Table 10)
| Component | System Persona |
|-----------|---------------|
| AUTH | "You are a helpful AI who specializes in evaluating the genuineness and believability of characters, dialogue, and scenarios in stories." |
| EMP | "You are a helpful AI who focuses on identifying and assessing moments in the narrative that effectively evoke empathetic connections with the characters." |
| ENG | "You are a helpful AI who evaluates how well a story captures and maintains the reader's interest through pacing, suspense, and narrative flow." |
| PROV | "You are a helpful AI who examines the text for its ability to provoke a wide range of intense emotional responses in the reader." |
| NCOM | "You are a helpful AI who analyzes the structural and thematic intricacy of the plot, character development, and the use of literary devices." |

### Post-Generation Cleanup
LLMs sometimes prepend meta-commentary (e.g., "Okay! Here's the story..."). This was manually removed to ensure only narrative content remained.

### Quality Control
- Length control: 400-600 words, full regeneration (not iterative expansion/contraction) if out of range
- Plagiarism detection: mean 3% / max 22% for LLM stories vs. 43% mean / 100% max for human stories (higher for human because publicly available)
- AI detection (Ghostbuster): human stories 10% avg AI probability; LLM stories 69% avg; GPT-4 stories only 13.6%, making them very hard to distinguish from human

## Figures of Interest
- **Fig 1 (page 1):** Example GPT-4 story with PDS radar chart showing per-component scores
- **Fig 2 (page 2):** Full pipeline overview: Literature Review -> Metric Merging -> Story Generation -> PDS Annotations
- **Fig 3 (page 20):** WRITERPROFILE template illustration
- **Fig 4 (page 22):** PLAN+WRITE workflow illustration
- **Fig 7 (page 32):** CDF plots per component showing GPT-4 dominance
- **Fig 8 (page 32):** Spider/radar plot comparing all LLMs and human writers on PDS
- **Fig 9 (page 34):** Heatmap of pairwise t-test p-values for author comparisons across PSD components

## Results Summary

### RQ1: Human Rater Consistency
- Average Krippendorff's alpha = 0.72 across all PDS components
- Highest agreement: Empathy (0.74) and Narrative Complexity (0.74)
- Lowest: Engagement (0.70)
- Validates PDS as a reliable instrument for non-expert raters

### RQ2: LLM-as-Judge Performance
- **Without MoP:** GPT-4o best overall at 0.4170 avg correlation; Llama-3-70B best for empathy (0.5790) and NCOM (0.5881)
- **With MoP:** Average improvement of 20.43% across all models; GPT-4o_MoP best overall at 0.5071; Llama-3-70B_MoP best for empathy (0.6793) and PROV (0.5695)
- Authenticity showed largest improvement from MoP: Llama-3-8B went from 0.0786 to 0.3175 (304% increase)
- No single model excels at all components; combining multiple models could be beneficial

### RQ3: Human vs. LLM Psychological Depth
- GPT-4 scored highest on 4/5 components (AUTH=3.89, EMP=3.68, ENG=3.94, PROV=3.65, NCOM=3.80)
- Only empathy and narrative complexity statistically significant vs. Human-Advanced
- GPT-4 stories perceived as most "human-like" of all LLMs (HUM=3.91)
- Human-Advanced: AUTH=3.60, EMP=2.95, ENG=3.90, PROV=3.65, NCOM=2.95, HUM=4.20
- 73% of raters believed GPT-4 stories were human-written
- Human authorship identification accuracy: only 56% overall; GPT-4 accuracy dropped to 27%

### Authorship Feature Analysis (Table 9)
- GPT-4 stories perceived as: creative (89%), nuanced (94%), but also formulaic "lessons learned" (6%)
- Key LLM authorship indicators: simplistic characters, robotic style, formulaic lessons
- Key human authorship indicators: humor, informality, aggressiveness, grammatical errors
- Generic character names associated with LLM authorship

### Prompting Strategy Effects (Table 8)
- P+W vs WP: minor differences overall (+0.01 component average)
- For GPT-4: WP prompting led to 16% higher engagement scores
- For Llama-2-70B: P+W always helpful, avg 7% improvement

### Model Size vs. Depth
- Pearson correlation of 0.31 between parameter count and depth ratings
- Smaller models (Llama-2-7B) performed relatively well, suggesting model size alone doesn't determine narrative depth

## Limitations
- Small study with 5 annotators and 97 stories; potential for individual bias
- Short stories only (400-600 words); unclear how PDS scales to novel-length narratives
- Premises designed specifically for psychological depth (from r/WritingPrompts); may not generalize to other genres
- Reddit sourcing for human stories introduces confounds (cannot guarantee sole human authorship)
- Only focuses on positive aspects of psychological depth; does not measure negative effects
- Evaluated short-form fiction only; not novels, screenplays, or other long-form narratives
- LLM evaluation was limited to 2023-era models (Llama-2, GPT-4); newer models not tested

## Testable Properties

- **Reliability threshold:** PDS annotations should achieve K-alpha >= 0.70 to be considered reliable (the paper's threshold)
- **MoP improvement:** Using Mixture-of-Personas prompting should improve LLM-human correlation over zero-shot baseline for most model-component combinations
- **Component independence:** The five PDS components should show some independence (a story can score high on one and low on others -- e.g., the Human-Advanced story scored high on all except NCOM)
- **Rating scale bounds:** All PDS ratings must be in [1, 5] integers
- **Aggregation:** Final per-story scores are simple averages across annotators (for human) or across personas (for MoP)
- **Length constraint:** Valid stories for PDS evaluation should be 400-600 words for comparability with this study's benchmarks

## Relevance to Project

The PDS framework is directly applicable as an evaluation rubric for story generation quality in the metanovel project. The five metacomponents (authenticity, empathy, engagement, emotion provocation, narrative complexity) provide a structured, literature-grounded framework for assessing whether generated narratives achieve genuine psychological impact beyond surface-level coherence and fluency. The Mixture-of-Personas strategy for automated evaluation is immediately implementable: assign five specialized personas to an LLM judge, one per PDS component, and average their ratings. The WRITERPROFILE and PLAN+WRITE prompting strategies offer tested templates for generating stories with deeper psychological engagement. The finding that even non-expert human raters can reliably use PDS (K-alpha=0.72) suggests it could serve as a practical evaluation protocol for human-in-the-loop quality assessment during iterative story generation.

## Open Questions
- [ ] How does PDS scale to longer narratives (novel chapters, multi-chapter arcs)?
- [ ] Would the MoP strategy work with more recent models (GPT-4o, Claude 3.5, etc.) and achieve higher correlations?
- [ ] Can PDS components be used as reward signals for RLHF/DPO training of story generation models?
- [ ] How do the five components interact -- are there tradeoffs (e.g., high narrative complexity vs. high engagement)?
- [ ] Would genre-specific persona variants improve MoP accuracy for different story types?

## Related Work Worth Reading
- Holland (1989) - Reader-response criticism framework (theoretical foundation for PDS)
- Gavins (2007a) - Text world theory (second theoretical pillar)
- Salewski et al. (2023) - In-context impersonation for LLM performance (basis for MoP approach)
- Chakrabarty et al. (2024) - Art or artifice? LLMs and the false promise of creativity (comparison study on creative writing evaluation)
- Ke et al. (2024) - LLMs as autonomous critics for creative evaluation
- Busselle and Bilandzic (2008, 2009) - Fictionality/realism and narrative engagement measurement

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; PDS adds the psychological/subjective dimension missing from that survey's traditional metrics
- **Kumar_2025_PersonalizedStoryAuthorStyles** - personalization via author writing sheets; PDS could evaluate the emotional quality of personalized vs. generic stories
- **Yunusov_2024_MirrorStories** - evaluates engagement and satisfaction; PDS provides a more granular framework for these same dimensions
- **Bae_2024_CollectiveCritics** - uses human evaluation for creativity/interestingness; PDS offers a validated scale for the empathy and emotional dimensions CritiCS doesn't explicitly measure
- **Yang_2023_RLCD** - RLCD for aligning on story quality dimensions; PDS components could serve as alignment targets

### New Leads (Not Yet in Collection)
- Salewski et al. (2023) - "In-context impersonation" - foundational technique for MoP automated evaluation
- Ke et al. (2024) - LLMs as autonomous critics for creative evaluation
- Chakrabarty et al. (2024) - "Art or artifice? Large language models and the false promise of creativity" - complementary study on LLM creative writing quality
- Verma et al. (2024) - Ghostbuster AI text detection - tool for authorship verification in generated stories

### Supersedes or Recontextualizes
- Contextualizes **Yang_2024_StoryEvaluationSurvey**: while that survey catalogues existing metrics, PDS fills the identified gap of subjective reader-impact evaluation, which the survey notes as an open problem

---

**See also:** Chakrabarty_2023_FalsePromiseCreativity - TTCW (14-test creativity rubric) finds GPT-4 passes only 3.89/14 creativity tests while PDS found GPT-4 matched humans on empathy/narrative complexity, suggesting psychological depth and creativity are genuinely different dimensions that require separate evaluation.
