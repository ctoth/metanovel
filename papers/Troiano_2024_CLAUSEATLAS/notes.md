# CLAUSE-ATLAS: A Corpus of Narrative Information to Scale up Computational Literary Analysis

**Authors:** Enrica Troiano, Piek T.J.M. Vossen
**Year:** 2024
**Venue:** LREC-COLING 2024 (The 2024 Joint International Conference on Computational Linguistics, Language Resources and Evaluation), Torino, Italy
**DOI/URL:** https://aclanthology.org/2024.lrec-main.292/

## One-Sentence Summary

This paper provides a 41,715-clause annotated corpus of six 19th/20th-century English novels labeled with three narrative information types (event, subjective experience, contextual information) using GPT-3.5-turbo, demonstrating that LLM-based clause annotation can capture structural and qualitative patterns in literature at scale.

## Problem Addressed

Existing computational literary analysis tools annotate only sparse text portions (characters, events in isolation) of relatively short samples of books. There are no resources that annotate entire literary works at the clause level with narrative information types, and doing so manually would be prohibitively expensive. The paper asks whether LLMs (specifically ChatGPT) can serve as reliable annotators for this task at scale.

## Key Contributions

- **CLAUSE-ATLAS corpus**: 41,715 annotated clauses from 6 novels (3 children's fiction: Alice's Adventures in Wonderland, Peter Pan, The Adventures of Pinocchio; 3 cult novels: Frankenstein, Pride and Prejudice, The Great Gatsby) with 6 layers of labels (3 from humans, 3 from ChatGPT prompts P1/P2/P3)
- **Three-category annotation schema** based on Berman (1997): Event (objective happenings), Subjective Experience (characters' mental states, thoughts, emotions, beliefs), Contextual Information (background, setting, world-building, relationships between events)
- **Validation that GPT-3.5-turbo is a reliable literature annotator**: Fleiss' kappa of 0.57 across three prompt variants; human-automatic agreement comparable to human-human agreement (pairwise agreement ~49% for both, not significantly different per Mann-Whitney U test)
- **Structural analysis methodology**: Demonstrates that clause-level narrative labels reveal structural patterns within and across books -- label frequency distributions, label entropy at chapter boundaries, and transition probabilities between clause types

## Methodology

### Annotation Schema (Berman, 1997)

Three categories of narrative information, applied at the clause level:

| Label | Definition | Examples |
|-------|-----------|----------|
| **Event** | Objective happenings outside characters. Plot progression: activities, achievements, actions | "She fell down the rabbit hole" |
| **Subjective Experience (Subj.Ex.)** | What happens in characters' minds: thoughts, perceptions, emotions, memories, beliefs, motives | "Felix thought:" / "She felt afraid" |
| **Contextual Information (Cont.Inf.)** | Background information for the reader: narrative world, historical context, cultural background, relationships between events | "The house was old and dark" |

### Pipeline

1. **Data preprocessing**: Download novels from Project Gutenberg; clean noise (notes, image placeholders, chapter subtitles) with regex; divide into paragraphs and sentences using spaCy
2. **Clause identification (Task 1)**: Use gpt-3.5-turbo (16k context, temperature=0) with function calling to segment each sentence into grammatical clauses, outputting JSON
3. **Clause annotation (Task 2)**: Label each clause as Event, Subj.Ex., or Cont.Inf. using three prompts at increasing detail levels:
   - P1: Zero-shot with definitions only
   - P2: Definitions + examples (few-shot)
   - P3: Definitions + examples + illustration of expected output (few-shot)
4. **Experiencer recognition (Task 3)**: For Subj.Ex. clauses only, identify which character is the experiencer from a provided list (extracted from Wikipedia) plus "Other"

### Human Annotation

- Three Master's students (proficient English, backgrounds in NLP/literary studies/linguistics)
- Annotated first chapter of three books (Alice, Pinocchio, Great Gatsby) = 992 clauses
- Training on Alice's Adventures in Wonderland Chapter 1 only
- Workload: ~24 hours per annotator over 2 weeks

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| LLM | gpt-3.5-turbo | 16k context window |
| Temperature | 0 | Deterministic output |
| API calls per book | = number of sentences | One call per sentence for clause segmentation |
| Books annotated | 6 | 3 children's + 3 adult novels |
| Total clauses | 41,715 | Across all 6 books |
| Human-annotated clauses | 992 | First chapter of 3 books |
| Experiencers per book | avg 146 | 7x more than characters in provided list |
| Prompt variants | 3 (P1, P2, P3) | Increasing detail/examples |

### Corpus Statistics (Table 2)

| Metric | Alice | Peter | Pinocchio | Frankenstein | Pride | Gatsby |
|--------|-------|-------|-----------|-------------|-------|--------|
| Chapters | 12 | 17 | 36 | 28* | 61 | 9 |
| Paragraphs | 787 | 1,653 | 1,716 | 764 | 2,060 | 1,610 |
| Sentences | 1,508 | 3,168 | 3,263 | 3,347 | 5,957 | 3,441 |
| Clauses | 3,372 | 6,287 | 5,584 | 7,928 | 12,419 | 6,125 |
| Tokens (tiktoken) | 34,091 | 59,868 | 50,364 | 90,965 | 150,943 | 61,502 |

*Frankenstein: 24 chapters + 4 letters

## Key Equations

No formal equations. The paper uses standard inter-annotator agreement metrics:

- **Fleiss' kappa**: $\kappa = 0.57$ overall for ChatGPT's 3 prompts across all 41,715 clauses
  - Highest: Pinocchio ($\kappa = 0.60$)
  - Lowest: Pride and Prejudice ($\kappa = 0.51$)
- **CrowdTruth framework** (Dumitrache, 2019): Workers-quality-score and unit-quality-score used to weight agreement, separating annotator reliability from item ambiguity

## Implementation Details

### Clause Identification Pipeline
- Uses spaCy for sentence tokenization
- Uses OpenAI function calling with JSON structured output to split sentences into clauses
- Each API call processes one sentence at a time for Task 1
- For Task 2, the prompt includes all clauses of a paragraph plus previously-labeled clauses

### Prompt Design
- P1 (zero-shot): Just label definitions
- P2 (few-shot): Definitions + examples
- P3 (few-shot): Definitions + examples + illustration of expected output format
- The most detailed prompt (P3) produces output most similar to human annotations
- P3 is used as the automatic annotation matched with human annotation for comparison

### Clause Quality Assessment (Appendix A)
- Clause extraction via LLM is not linguistically perfect
- Some chunks span multiple clauses; others are long text chunks
- Manual inspection of 120 random clauses by 3 PhD students: 95.8% agreement that chunking was correct, 74% unanimous agreement on no mistakes
- Definition of "good clause": semantically and grammatically self-contained substructure of a sentence

## Figures of Interest

- **Fig 1 (page 1):** Illustration of the annotation task showing a sentence from Peter Pan segmented into clauses and labeled
- **Fig 2 (page 3):** Annotation setup diagram showing clause identification by ChatGPT feeding into annotation by both humans and ChatGPT
- **Fig 3 (page 5):** Pie charts comparing label distributions between 3 human annotators and 3 ChatGPT prompts -- humans prefer "contextual information" more; ChatGPT skews toward "subjective experience"
- **Fig 4 (page 5):** Bar chart of relative frequency of labels per book from P1 -- shows genre differences (children's books have more Events, adult novels more Subj.Ex.)
- **Fig 5 (page 7):** Left: Label distribution curves in Alice showing descending Subj.Ex. trend. Right: Label entropy in Pinocchio showing spikes at key narrative events (arrested, thrown into sea, etc.)

## Results Summary

### RQ1: Is ChatGPT a good narrative annotator?

**Output Stability (Section 6.1):**
- Fleiss' kappa across 3 prompts: 0.57 (moderate agreement)
- More than half of clauses have complete agreement across P1, P2, P3
- 11,350 clauses receive "subjective experience" from all 3 prompts (most agreed-upon)
- 7,155 clauses get "contextual information" from all 3
- 6,144 clauses get "event" from all 3
- Only 1,136 clauses have 3 different labels

**Comparison to Humans (Section 6.2):**
- 992 clauses annotated by both humans and ChatGPT
- Pairwise agreement: humans agree on 49% of data; human-automatic pairs agree on 49% as well (not significantly different, p-value > 0.05, Mann-Whitney U test)
- CrowdTruth workers-quality-scores: humans 0.41-0.50, ChatGPT 0.55-0.59 (ChatGPT slightly higher because more consistent)
- When conditioning on items where humans have perfect agreement (393 clauses): human-automatic pairs agree 62% of the time (13 points above raw)
- Pairs of ChatGPT annotators on those 393 clauses: 73% agreement, and 76% of the time all 3 humans agree too

### RQ2: Structural Analysis (Section 7)

**Book Level:**
- Children's books: more events, less subjective experience
- Adult novels: higher proportion of subjective experience and contextual information
- Pinocchio has balance between categories; Frankenstein heavy on contextual information
- Within adult fiction: Peter Pan is action-dense; Pride and Prejudice is introspection-dense

**Chunk Level:**
- Books split into 100 equal chunks
- Alice in Wonderland: Subj.Ex. initially dominates, gradually decreases as reader learns Alice's point of view; trade-off between information types occurs as story progresses
- Pinocchio: Label entropy spikes at key narrative points (arrested, thrown into sea, turns into donkey, reunites with father, turns into boy)

**Clause Level:**
- Second-order Markovian transition analysis
- Common pattern: narrative transitions from events to subjective experiences more often than reverse (narrator lingers on character effects)
- Labels tend to cluster: p(event | event, event) > p(event | cont.inf., subj.exp.)
- Children's books have less stable narrative structures (more switches between types)

## Limitations

- Only 6 books analyzed (authors acknowledge schema can be applied to more)
- Clause extraction quality dependent on preprocessing pipeline
- Literary analyses are strongly dependent on preprocessing quality
- The annotation schema may not capture all narrative dimensions
- Human evaluation limited to first chapter of 3 books (992 clauses out of 41,715)
- Agreement metrics (kappa ~0.57 for ChatGPT; ~0.32 for humans alone) indicate task ambiguity -- many clauses genuinely carry multiple types of information
- Future work needed: more comprehensive evaluation of LLM text segmentation capabilities, different theoretical conditions, other narrative schemas, different linguistic resolutions (e.g., syntactic constituents)

## Testable Properties

- **Label distribution invariant**: Every clause must be assigned exactly one of {Event, Subj.Ex., Cont.Inf.}
- **Prompt consistency**: For the same clause, P1/P2/P3 should agree more than half the time (observed: >50% perfect agreement across all 41,715 clauses)
- **Genre signature**: Children's books should have higher Event proportions than adult literary fiction
- **Transition asymmetry**: p(Subj.Ex. | Event) > p(Event | Subj.Ex.) -- narratives transition from events to subjective reflections more readily than vice versa
- **Entropy spikes at plot points**: Label entropy should increase at major narrative turning points (changes in information type distribution)
- **Agreement floor**: Human-ChatGPT pairwise agreement should not be significantly different from human-human pairwise agreement on the same items

## Relevance to Project

This paper is relevant to narrative analysis and evaluation rather than generation. The three-category narrative schema (Event / Subj.Ex. / Cont.Inf.) provides a principled way to analyze the composition of generated stories: what proportion is action, what proportion is introspection, what proportion is world-building. The finding that label distributions and transitions vary systematically by genre (children's vs. adult fiction) and correlate with narrative structure (entropy spikes at plot points) suggests this schema could be used as:

1. **A post-generation analysis tool**: Annotate generated stories with the Event/Subj.Ex./Cont.Inf. schema to check whether narrative balance matches target genre
2. **A pacing diagnostic**: Track label entropy over chunks to verify that generated stories have appropriate information-type variety at key structural points
3. **A planning constraint**: Specify target distributions of clause types for different story segments (more events in action sequences, more Subj.Ex. in character development sections)
4. **A comparison metric**: Compare clause-type distributions of generated stories against human-written stories in the same genre

The corpus itself (available at https://huggingface.co/datasets/troianea/CLAUSE-ATLAS) could serve as reference data for calibrating narrative balance in generated fiction.

## Open Questions

- [ ] How well does this schema transfer to LLM-generated stories (vs. classic literature)?
- [ ] Would newer models (GPT-4, Claude) improve annotation agreement beyond kappa 0.57?
- [ ] Can the clause-level transition probabilities be used prescriptively to guide generation, or only descriptively to evaluate it?
- [ ] How sensitive is the structural analysis to clause boundary errors?
- [ ] Would the schema benefit from finer-grained subcategories (e.g., distinguishing internal monologue from emotion from perception within Subj.Ex.)?

## Related Work Worth Reading

- Berman, R. (1997). "Narrative theory, LLM-based annotation, literary resources" -- the foundational narrative information taxonomy used in this paper
- Labov, W. (1972). "Language in the inner city" -- the tensed-clause narrative construction theory that this work elaborates on
- Zehe et al. (2021). "Detecting scenes in fiction: A new segmentation task" -- related clause/scene-level annotation of fiction
- Vauth et al. (2021). "Automated event annotation in literary texts" -- automated event detection in literature
- Bamman et al. (2014). "A Bayesian mixed effects model of literary character" -- character-level analysis of literature

## Collection Cross-References

### Already in Collection
- **Zhu_2023_NarrativeUnderstandingSurvey** -- surveys narrative understanding tasks including the kind of structural annotation this paper performs; CLAUSE-ATLAS provides a concrete annotated resource for the "structural analysis" category in Zhu's taxonomy

### New Leads (Not Yet in Collection)
- Berman (1997) -- "Narrative theory and narrative development" -- foundational three-category narrative information taxonomy; relevant for any narrative analysis framework
- Labov (1972) -- "Language in the inner city" -- tensed-clause narrative construction; theoretical grounding for clause-level analysis
- Zehe et al. (2021) -- "Detecting scenes in fiction" -- scene segmentation in fiction; relevant for multi-granularity narrative structure
- Wiebe (1994) -- "Tracking point of view in narrative" -- computational subjectivity tracking; relevant for character perspective analysis
- Bamman et al. (2014) -- "A Bayesian mixed effects model of literary character" -- computational character analysis

### Supersedes or Recontextualizes
- None identified

### Conceptual Links (not citation-based)
- **Song_2017_DiscourseModeIdentification** -- Strong: Both papers annotate narrative text at sentence/clause level with categories capturing rhetorical/informational function. Song's five discourse modes (narration, description, exposition, argument, emotion expressing) provide a more fine-grained taxonomy than this paper's three types, with Song's narration mapping to events, emotion expressing to subjective experience, and exposition to contextual information. Song's additional description and argument modes have no CLAUSE-ATLAS counterpart, suggesting a combined taxonomy would be more comprehensive. Both find genre-specific distributions and predictable transition patterns between types.
- **Ouyang_2014_NarrativeStructureDetection** -- Strong: both papers perform clause-level narrative annotation. Ouyang uses Labov's six-part model (Abstract, Orientation, Complicating Action, Evaluation, Resolution, Coda) on oral narratives while this paper uses Berman's three categories (event, subjective experience, contextual information) on novels. The categories map closely: "event" ~ Complicating Action, "contextual information" ~ Orientation, "subjective experience" ~ Evaluation. Ouyang's finding that position-in-narrative is the strongest feature for structure detection converges with this paper's finding that label entropy spikes at narrative turning points -- both show that narrative structure is positionally predictable.

---

**See also:** Piper_2023_ComputationalNarrativeUnderstanding - Piper's discourse taxonomy (narration, description, dialogue, evaluation) provides theoretical scaffolding for CLAUSE-ATLAS's three-category schema, with narration mapping to events, description to contextual information, and evaluation to subjective experience.
