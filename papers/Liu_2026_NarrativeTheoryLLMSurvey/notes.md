# Narrative Theory-Driven LLM Methods for Automatic Story Generation and Understanding: A Survey

**Authors:** David Y. Liu, Aditya Joshi, Paul Dawson
**Year:** 2026
**Venue:** arXiv preprint (cs.CL, cs.AI)
**DOI/URL:** https://arxiv.org/abs/2602.15851

## One-Sentence Summary
A comprehensive survey mapping how narratology (the science of narrative) connects to LLM-based NLP research in story generation and understanding, proposing a taxonomy based on Genette's tripartite model (fabula/discourse/narration) and cataloguing which narrative theories, datasets, tasks, and LLM techniques are used across ~30 surveyed papers.

## Problem Addressed
No prior survey systematically examines how narrative theories from the humanities (narratology, cognitive narratology, contextual narratology) have influenced LLM-based NLP research in story generation and understanding. Existing NLP surveys either ignore narrative theory entirely or use taxonomies insufficient for LLM-era systems that blend generation, understanding, and planning.

## Key Contributions
- **Tripartite taxonomy based on Genette (1980):** Categorizes LLM narrative systems by which narrative level they operate on: fabula (chronological events), discourse (presentation/structure), and narration (act of telling). Most systems operate at the discourse level.
- **Landscape of narrative studies terminology:** Distinguishes narrative studies (broad, discipline-agnostic), narrative theory (systematic study of how narratives function), and narratology (formalist study of narrative structure), plus four branches of postclassical narratology: contextualist, cognitive, transmedial/transgeneric.
- **Survey of ~30 LLM narrative papers:** Maps each paper to task (understanding/generation), narrative level (fabula/discourse/narration), contribution type (system/method, dataset, benchmark, synthesis, taxonomy, validation), and LLM technique (prompt engineering/fine-tuning).
- **Identification of key gaps:** No unified benchmarks for narrative tasks, discourse level is most popular but fabula and narration are understudied, fine-tuning LLMs for story generation is almost non-existent, LLM evaluation has only low-to-moderate correlation with human judgments.
- **Future directions:** Develop theory-based metrics for individual narrative attributes rather than pursuing a single generalized "narrative quality" benchmark; validate narrative theories through NLP experiments; investigate what pre-training does to narrative capabilities.

## Methodology
Systematic literature survey focused on NLP papers published in CS venues that use LLMs for narrative tasks and benefit from (or could benefit from) narrative theory. Examines trends in the Workshop on Narrative Understanding (WNU) proceedings from 2021-2025. Categorizes papers along multiple axes including narrative level, theoretical focus, dataset type, and LLM technique.

## Key Taxonomy

### Narrative Levels (from Genette 1980)
| Level | Definition | Examples in NLP |
|-------|-----------|-----------------|
| **Fabula** | Chronological sequence of events (the "what happened") | Event extraction, causal identification, character interaction classification |
| **Discourse** | How the story is presented (structure, style, voice, focalisation, temporal arrangement) | Story generation, feature annotation, narrative embedding, turning point identification |
| **Narration** | The act of telling (narrator identity, reliability, narratee, time of narration) | Unreliable narrator detection, narrator voice simulation, authorial voice analysis |

### Narrative Theories Used in NLP (Table 3)
| Theory Branch | Tasks in NLP | Key Theories Referenced |
|--------------|-------------|----------------------|
| Classical Narratology | Segmentation, embedding, generation, character labeling, moral identification | Propp's Morphology, Vonnegut's Shape of Stories, Campbell's Hero's Journey, Van Dijk's Macrostructures, Freytag's Pyramid |
| Cognitive Narratology | Interaction labeling, taxonomy/metric creation, classification, benchmark development, moral identification | Keen's narrative empathy, Van Krieken's linguistic cues framework, reader-response criticism |
| Contextual Narratology | Classification, moral identification, narrative extraction from news | Cultural framing analysis, cross-cultural moral extraction |

### Datasets Used (Table 4)
| Source | Datasets | Tasks |
|--------|----------|-------|
| Reddit | Ouyang & McKeown 2015; Fan et al. 2018; Shen et al. 2023/2024a; Antoniak et al. 2024 | Feature annotation, generation, narrative detection |
| Wikipedia | Chaturvedi et al. 2018; Bartalesi et al. 2024; Tian et al. 2024 | Embedding, event segmentation |
| Short Stories | Wang et al. 2023b; Huot et al. 2024; Piper & Bagga 2022; various folk/fairy tale collections | Causal identification, generation, feature annotation, QA, evaluation, domain adaptation |
| News | Zhou et al. 2024a; Xie et al. 2023; Hobson et al. 2024; Nikolaidis et al. 2025 | Moral extraction, generation, entity framing, narrative classification |
| Novels | Bizzoni & Feldkamp 2023 | Sentiment classification |

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Papers surveyed | ~30 | Core set from WNU and related venues |
| Narrative levels used | 3 | Fabula, discourse, narration (from Genette) |
| Narratology branches | 4 | Classical, cognitive, contextual, transmedial |
| Most common narrative level | Discourse | Followed by narration, then fabula |
| Most common task type | Understanding | More popular than generation |
| Most common LLM technique | Prompt engineering | Fine-tuning for generation is near non-existent |
| LLM-human evaluation correlation | Low to moderate | No method achieves high correlation consistently |

## Implementation Details

This is a survey paper with no system to implement. Key conceptual frameworks:

### Tripartite Classification for System Design
When building a story generation system, classify each component by which narrative level it operates on:
- **Fabula-level components:** Event planners, causal graph builders, character action generators
- **Discourse-level components:** Outline generators, style controllers, temporal arrangement managers, focalisation selectors
- **Narration-level components:** Narrator voice selectors, reliability controllers, narratee awareness

### NLP Pipeline Stages Where Theory Applies
1. **Labeling:** Human annotation of narrative features (temporality, eventfulness, agent-hood, narrativity) -- theory guides what to annotate
2. **Modeling:** LLM-based understanding and generation -- theory guides task design and intermediate representations
3. **Evaluation:** Assessment of quality -- theory should guide metric design (e.g., evaluate discourse features separately from fabula coherence)

### Key Finding: Multi-Agent Generation
Section 7.4 describes Yu et al. (2025)'s character-simulation-based story writing system: role-play and rewrite steps, Director Agent selects characters and provides commands, character agents generate responses based on memory/physical state/goals. Ran et al. (2025) BOOKWORLD similarly transforms novels into interactive agent societies. These are classified as multi-agent fabula+discourse systems.

## Figures of Interest
- **Fig 1 (page 2):** Bi-directional relationship between narrative theories and NLP -- theories inform NLP pipelines, NLP findings can validate/refine theories
- **Fig 2 (page 6):** Narrative Studies Landscape showing narratology's position within broader narrative studies (history, psychology, sociology, law, journalism, etc.)
- **Fig 3 (page 10):** Model trends in WNU papers 2021-2025: decoder-only models (GPT, Llama) rising sharply, encoder-only (BERT) and other approaches declining
- **Table 2 (page 11):** Master table mapping all surveyed papers to task type, narrative level, contribution type, and LLM technique
- **Table 3 (page 12):** Narrative theories explored by NLP using LLMs, organized by theory branch
- **Table 4 (pages 16-17):** Narrative datasets and tasks catalog

## Results Summary

### Key Findings
1. **Discourse is dominant:** Most NLP narrative systems operate at the discourse level. Fabula-level work exists but is less common. Narration-level work is emerging.
2. **Classical narratology dominates:** Propp, Freytag, Campbell, Vonnegut are the most commonly operationalized theories. Cognitive and contextual narratology are growing but underrepresented.
3. **Prompting >> fine-tuning for generation:** Story generation uses prompt engineering almost exclusively. Fine-tuning is reserved for understanding tasks. Only one paper (Seredina 2024) attempted fine-tuning for fiction generation, with poor results.
4. **Zero-shot works surprisingly well:** Multiple papers find zero-shot prompting achieves near-optimal performance for narrative labeling tasks, often comparable to few-shot approaches.
5. **LLM evaluation is unreliable for individuals:** LLMs can rank systems but not reliably evaluate individual stories. All LLM evaluation methods show only low-to-moderate correlation with human judgments.
6. **Narrativity as scalar, not binary:** Important shift from classifying texts as narrative/non-narrative to measuring the degree of narrativity along a continuum.
7. **LLM confabulations may be narratively valuable:** Sui et al. (2024) propose that LLM hallucinations with high narrativity could be useful for story construction.

### Research Outcomes Categorized
- (i) Methodological/performance gains from theory-informed approaches
- (ii) New narrative datasets and annotations (especially low-resource languages)
- (iii) Insights into LLM capabilities, biases (cultural stereotypes in character naming/roles)
- (iv) Domain-specific narrative analysis (cross-cultural moral extraction, media framing)
- (v) Theoretical/conceptual developments (HEART taxonomy, narrativity-confabulation link)

## Limitations
- Survey scope limited to CS-published papers; excludes broader digital humanities work
- Focused on textual narratives; excludes audio and visual modes
- Limited coverage of pre-2021 work
- Does not deeply evaluate individual systems' performance
- Survey's own classification of papers into narrative levels involves subjective judgment

## Testable Properties
- A system that explicitly separates fabula and discourse generation should produce more structurally diverse stories than one that conflates them
- Zero-shot prompting should achieve comparable annotation accuracy to few-shot for most narrative feature extraction tasks
- Theory-grounded evaluation metrics (measuring individual narrative attributes) should correlate better with expert human judgments than generic "quality" metrics
- Multi-agent systems that assign agents to different narrative levels should produce more coherent long-form narratives than single-agent approaches

## Relevance to Project
This survey is directly relevant as a theoretical foundation for the metanovel project's framework design:
1. **The fabula/discourse/narration taxonomy** provides a principled way to decompose story generation into components that map to different agent roles
2. **The catalog of which theories work for which tasks** helps select appropriate narrative theories to operationalize in each pipeline stage
3. **The finding that discourse is most studied** suggests fabula-level planning and narration-level control are underexplored areas where the metanovel project could innovate
4. **The multi-agent generation examples** (Yu et al. 2025, Ran et al. 2025) provide the latest references for character-simulation approaches
5. **The evaluation insights** confirm that theory-based per-attribute metrics are more promising than holistic benchmarks -- aligning with the collection's existing evaluation paper findings

## Open Questions
- [ ] How to operationalize the narration level in a multi-agent system (narrator agent design)?
- [ ] Which cognitive narratology concepts (empathy, perspective-taking) can be measured automatically?
- [ ] Can the fabula-discourse distinction improve outline planning if explicitly modeled as separate stages?
- [ ] What does LLM pre-training on narrative-heavy corpora (novels, Wikipedia plots) actually encode about narrative structure?

## Collection Cross-References

### Already in Collection
- **Bae_2024_CollectiveCritics** — cited as example of multi-agent story generation with collective critique
- **Chakrabarty_2023_FalsePromiseCreativity** — cited re LLM creative writing evaluation and the false promise of creativity
- **Chhun_2022_HANNA** — cited as benchmark for story evaluation with human criteria
- **Chhun_2024_LLMStoryEvaluation** — cited re LLM-as-evaluator for story quality
- **HarelCanada_2024_PsychologicalDepthScale** — cited re measuring psychological depth in LLM narratives
- **Huot_2025_AgentsRoomNarrativeGeneration** — cited as example of multi-agent narrative generation framework
- **Tian_2024_LLMHumanLevelNarratives** — cited for three-level discourse analysis of LLM vs human stories
- **Troiano_2024_CLAUSEATLAS** — cited for clause-level narrative information annotation
- **Chen_2024_ReflectionsResonanceStoryAnnotation** — cited for LLM-based story annotation with iterative refinement
- **Reagan_2016_EmotionalArcsStories** — cited via Vonnegut's Shape of Stories framework which Reagan operationalizes
- **Piper_2021_NarrativeTheoryComputational** — cited as the foundational NLP paper introducing narrative theory to computational approaches
- **Bizzoni_2023_SentimentalMatters** — cited in Table 4 for sentiment classification on novels
- **Ouyang_2014_NarrativeStructureDetection** — cited for turning point detection as narrative structure analysis
- **Barthes_1966_StructuralAnalysisNarratives** — cited as foundational structuralist narrative theory (Barthes 1975 translation)
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — cited implicitly via Genette's framework; Akimoto is the earliest computational implementation
- **Brei_2025_UnreliableNarrators** — cited as ACL 2025 work on classifying unreliable narrators with LLMs (narration-level task)
- **Szilas_2013_ComputationalDramaticTension** — cited (Szilas 2015) for computational narrative representations in cognitive systems

### New Leads (Not Yet in Collection)
- Piper A, Bagga S (2024) — "Using large language models for understanding narrative discourse" — operationalizes Genette's discourse features for LLM annotation
- Yu T et al (2025) — "Multi-agent based character simulation for story writing" — Director Agent + character agents with memory/goals, most recent multi-agent story gen
- Ran Y et al (2025) — "BOOKWORLD: From novels to interactive agent societies" — transforms novels into interactive multi-agent environments
- Li J et al (2025) — "STORYTELLER: Enhanced plot-planning framework" — ACL 2025, extends plan-then-write paradigm
- Shen J et al (2024b) — "HEART-felt narratives" — empathy taxonomy for personal stories, operationalizes cognitive narratology
- Bissell A et al (2025) — "Theoretical framework for evaluating narrative surprise in LLMs" — WNU 2025

### Cited By (in Collection)
- **Barthes_1966_StructuralAnalysisNarratives** — cites Liu 2026 as the survey that organizes LLM narrative research using Genette's tripartite model descending from Barthes's three levels
- **Piper_2021_NarrativeTheoryComputational** — cites Liu 2026 as directly operationalizing the Genette framework Piper et al. introduced to the NLP community
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — cites Liu 2026 for surveying the landscape of LLM discourse-level systems that Akimoto's formalization prefigures
- **Bizzoni_2023_SentimentalMatters** — cites Liu 2026 in its Cited By section
- **Ouyang_2014_NarrativeStructureDetection** — cites Liu 2026 for broader context of narrative theory frameworks

### Conceptual Links (not citation-based)
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — (Strong) The earliest computational implementation of story-to-discourse transformation using Genette's categories, formalizing 13 tense/mood techniques as tree transformations. Provides concrete evidence that the discourse-level operations Liu's survey identifies as dominant in LLM narrative systems can be systematically formalized from literary theory.
- **Barthes_1966_StructuralAnalysisNarratives** — (Strong) The theoretical origin of the three-level narrative model (Functions/Actions/Narration) that Genette later refined into the fabula/discourse/narration taxonomy organizing this survey. Barthes's nucleus/catalyser distinction provides the structural theory underlying the plan-then-write decomposition that most surveyed systems implement.
- **Hicke_2024_FocalizationAnnotation** — (Strong) Implements Genette's focalization (mood category) as an LLM annotation task. Directly addresses one of the narration-level gaps Liu identifies as understudied, providing a concrete example of operationalizing Genette's categories that Liu's survey calls for.
- **Yang_2024_StoryEvaluationSurvey** — (Strong) Complementary survey focused specifically on story evaluation metrics. Liu recommends per-attribute theory-based metrics; Yang provides the concrete metric taxonomy and benchmarking that instantiates this recommendation.
- **Huot_2025_AgentsRoomNarrativeGeneration** — (Strong) The most theory-grounded multi-agent framework in the collection, decomposing into planning and writing subtasks mapped to narrative theory. Directly exemplifies the multi-agent discourse-level systems that Liu's survey identifies as the emerging paradigm.
- **Damiano_2022_NarrativeStructureSurvey** — (Moderate) Another survey of computational narrative structure from a pre-LLM perspective. Provides complementary coverage of rule-based and planning-based approaches that Liu's LLM-focused survey largely excludes.
- **Gervas_2013_ProppMorphologyGrammar** — (Moderate) Computational implementation of Propp's morphology, one of the classical narratology theories Liu catalogs as most commonly operationalized in NLP.
- **Gervas_2025_ProppianMorphologyNarrativeStructures** — (Moderate) Extended Proppian computational system with multi-plot interleaving. Addresses fabula-level operations that Liu identifies as understudied in LLM narrative work.
- **Livytska_2021_NarrativeDiscourseEmergent** — (Moderate) Biosemiotic theory of narrative as emergent phenomenon. Provides the post-classical theoretical perspective that Liu's survey identifies as underrepresented in NLP.
- **Park_2023_GenerativeAgents** — (Moderate) Character simulation architecture (memory stream, reflection, planning) directly relevant to the multi-agent character simulation paradigm Liu highlights via Yu et al. 2025 and Ran et al. 2025.

## Related Work Worth Reading
- Piper and Bagga (2022, 2024, 2025a/b) -- Data-driven narrativity theory, feature annotation with LLMs, NarraDetect dataset
- Shen et al. (2024b) -- HEART-felt narratives: empathy taxonomy for personal stories with LLMs
- Yu et al. (2025) -- Multi-agent character simulation for story writing
- Ran et al. (2025) -- BOOKWORLD: From novels to interactive agent societies
- Halperin and Lukin (2024) -- Surreal visual storytelling integrating Propp's functions
- Tian et al. (2024) -- Three-level discourse analysis (arcs, turning points, arousal/valence) [already in collection]
- Bissell et al. (2025) -- Theoretical framework for evaluating narrative surprise in LLMs
- Li et al. (2025) -- STORYTELLER: Enhanced plot-planning framework [ACL 2025]
- Brei et al. (2025) -- Classifying unreliable narrators with LLMs [ACL 2025]
- Genette G (1980) -- Narrative Discourse [foundational reference for the tripartite model]
- Huhn et al. (2013) -- The Living Handbook of Narratology [recommended reference]
