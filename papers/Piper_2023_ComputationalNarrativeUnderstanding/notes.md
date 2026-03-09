# Computational Narrative Understanding: A Big Picture Analysis

**Authors:** Andrew Piper
**Year:** 2023
**Venue:** Big Picture Workshop (ACL 2023), Singapore
**DOI/URL:** https://aclanthology.org/2023.bigpicture-1.3/

## One-Sentence Summary
A vision paper that defines the scope and research agenda for computational narrative understanding across five levels (elements, modes, shapes, schemas, social behavior), providing a conceptual framework for what narrative systems need to "understand" about stories.

## Problem Addressed
The field of computational narrative understanding has grown rapidly but lacks a unified vision of its major research goals and challenges. This paper provides a big-picture framework organizing the field's objectives, building on the author's earlier 2021 EMNLP survey (Piper et al., 2021).

## Key Contributions
- A hierarchical framework for narrative understanding with five levels: Elements, Modes, Shapes, Schemas, and Social Behavior (Figure 1, page 2)
- A minimal definition of narrative with 10 necessary components (A-J)
- A taxonomy of four discourse components (narration, description, dialogue, evaluation)
- Identification of eight challenge areas ranked by increasing complexity (Table 1, page 8)
- Call for cross-disciplinary collaboration between NLP, narratology, and social sciences

## Methodology
Position/vision paper. No experiments. Synthesizes narratological theory (Genette, Sternberg, Ricoeur, Labov, Propp, Thompson) with computational narrative understanding research to identify research directions and open problems.

## Key Equations
None (theoretical paper).

## Parameters
None (theoretical paper).

## Implementation Details

### Minimal Definition of Narrative (page 3)
A story occurs when ALL of:
- A: Someone (teller)
- B: tells
- C: someone (recipient)
- D: somewhere (location/medium)
- that
- E: someone (agent)
- F: did something(s) (action/event)
- G: [to someone] (optional object)
- H: somewhere (setting)
- I: at some time (time-frame)
- J: for some reason (motivation/cause)

Distinction: Diegetic elements (E-J, storyworld) vs. Heterodiegetic elements (A-D, frame of telling) plus Mode and Social Situation.

### Four Discourse Components (page 4)
| Discourse | Contents |
|-----------|----------|
| 1. Narration | Agents and events |
| 2. Description | Setting, modification, context |
| 3. Dialogue | Reported speech |
| 4. Evaluation | Meta-level discourse |

"Evaluation" (per Labov and Waletzky 1967): narrator provides higher-level assessment of the story's meaning or purpose. Can appear at end or interspersed throughout.

### Five-Level Research Framework (Figure 1, page 2)
1. **Elements**: Diegetic (agents, actions, objects, setting, time) + Heterodiegetic (mode, social situation)
2. **Modes**: Text, Image, Sound (and combinations)
3. **Shapes**: Pathways, Arcs, Periods, Lattices, Circles — temporal patterning of narrative
4. **Collective Schemas**: Decline, Progress, Redemption, Contamination, Conversion...
5. **Social Behavior**: How narratives function in social contexts

### Narrative Shape Types (Section 4, pages 4-5)
- **Pathways**: Linear sequences through narrative space (branching tree model per Calvino 1988)
- **Arcs**: Rise/fall emotional trajectories (cf. Reagan et al. 2016's six basic shapes)
- **Periods**: Recurring temporal patterns (periodicity in narrative)
- **Lattices**: Multiple parallel threads that interweave
- **Circles**: Cyclical/recursive narrative structures

Key insight: "Narrative time modeling" should capture not just arcs but also periodicity, lattice structures, and circularity — most current work focuses narrowly on arcs.

### Narrative Schemas (Section 5, pages 5-6)
- Schemas as information compression: narratives reduce vast experience to archetypal patterns (per Berns 2022)
- Scripts (Chambers and Jurafsky 2008a): local schematic encoding of events
- Typologies from folklore (Thompson 1989; Propp 1910): whole-story schemas
- Collective narratives: "ontological narratives" (Somers 1994), "deep stories" (Hochschild 2018), "collective narratives" (Bliuc and Chidley 2022)
- Two key challenges for schema research:
  1. **Word-level tracking**: Following how individual narratives map onto schema categories
  2. **Narrative-level tracking**: Classifying which schema a narrative instantiates

### Challenge Areas (Table 1, page 8)
Ranked by increasing generality and complexity:
1. Data Set Creation
2. Narrative Element Detection
3. Multilingual Modeling
4. Multimodal Modeling
5. Narrative Discourse Detection
6. Narrative Time Modeling
7. Narrative Schemas and Taxonomies
8. Collective Stories and Social Behavior

### Key Datasets Mentioned
- Project Gutenberg (~49K novels via STONYBOOK)
- HathiTrust (1.5M+ sampled pages of non-fiction prose since 1800; Bagga and Piper 2022)
- Hamilton and Piper 2023: multilingual fiction across 521 languages
- Erlin et al. 2022: translations of fiction from 120 languages
- Piper 2022b: conlit dataset of contemporary literary fiction
- Goodreads-linked collection: 2,700 professionally published English prose, 12 genres (Piper 2022b)
- ROCStories (Mostafazadeh et al. 2016): 50K short commonsense stories
- Ouyang and McKeown 2014: ~5,000 AskReddit stories

## Figures of Interest
- **Fig 1 (page 2):** Overview diagram of the five-level framework (Elements -> Modes -> Shapes -> Schemas -> Social Behavior), showing the hierarchical relationship between research areas
- **Table 1 (page 8):** Challenge areas ranked by generality/complexity

## Results Summary
No experimental results (vision paper). Key arguments:
- NLP has focused too narrowly on written text narratives; multimodal narrative understanding is underexplored
- Narrative time modeling needs to go beyond simple arcs to include periods, lattices, and circles
- Schema detection is largely unsolved, especially at the collective/social level
- Existing automatic metrics and datasets are insufficient for narrative understanding at scale
- Inter-disciplinary collaboration between NLP, narratology, and social science is essential

## Limitations
- Purely theoretical — no new methods, metrics, or datasets
- English/Western-centric in its theoretical grounding despite calling for cross-cultural work
- Does not address narrative generation, only understanding
- Does not engage with LLM-based approaches (paper likely written before ChatGPT era impact)

## Testable Properties
- A valid narrative must contain all 10 elements (A-J) from the minimal definition, though some may be implicit
- Narrative discourse can be decomposed into exactly four types (narration, description, dialogue, evaluation)
- The five shape types (pathways, arcs, periods, lattices, circles) should be sufficient to describe temporal structure of any narrative

## Relevance to Project
This paper provides the theoretical backbone for what a story generation system needs to produce and what an evaluation system needs to measure. The five-level framework (elements -> modes -> shapes -> schemas) maps directly onto generation concerns: element-level consistency checking, temporal structure planning (shapes), and thematic coherence (schemas). The minimal narrative definition (A-J) provides a checklist for what every generated narrative must contain. The discourse component taxonomy (narration/description/dialogue/evaluation) maps to the kind of text a generation system produces at each point. The challenge area ranking (Table 1) helps prioritize which evaluation capabilities to build first. However, this is a pure understanding paper — it does not address generation, and the framework is more useful as conceptual scaffolding than as implementable specifications.

## Open Questions
- [ ] How do the five shape types map to the planning structures used in generation systems (e.g., DOC outlines, DOME knowledge graphs)?
- [ ] Can the minimal narrative definition (A-J) be operationalized as a post-generation validation checklist?
- [ ] How does the discourse component taxonomy relate to the narration/event/subjective-experience taxonomy in CLAUSE-ATLAS (Troiano et al. 2024)?

## Collection Cross-References

### Already in Collection
- **Reagan_2016_EmotionalArcsStories** — cited as foundational work on narrative arcs (six basic emotional arc shapes); this paper extends Reagan's arc concept by arguing for additional shape types (pathways, periods, lattices, circles) beyond simple rise/fall arcs
- **Mostafazadeh_2016_StoryClozeROCStories** — cited as a key dataset for commonsense story understanding; situated within this paper's "Elements" level of narrative understanding
- **Piper_2021_NarrativeTheoryComputational** — the direct predecessor paper (EMNLP 2021) providing more detailed task definitions; this 2023 paper extends and broadens that framework into a five-level hierarchy
- **Damiano_2022_NarrativeStructureSurvey** — cited as [ref 9]; pre-LLM survey bridging linguistic narrative theories with computational extraction approaches, providing complementary coverage of the structural theories (Propp, Freytag, Todorov) that Piper's framework builds upon

### Supersedes or Recontextualizes
- **Piper_2021_NarrativeTheoryComputational** — This 2023 paper is a broader "big picture" extension of the 2021 EMNLP paper. The 2021 paper provides more detailed task definitions and formal structure; this 2023 paper provides the overarching vision and five-level framework. They are complementary rather than strictly superseding.

### Cited By (in Collection)
- **Ouyang_2014_NarrativeStructureDetection** — conceptual link already documented in that paper's notes; Piper's framework provides theoretical context for Ouyang's clause-level structural analysis

### Conceptual Links (not citation-based)

**Narrative structure and discourse:**
- **Troiano_2024_CLAUSEATLAS** — Strong: CLAUSE-ATLAS's three-category clause-level annotation schema (event, subjective experience, contextual information) maps directly onto Piper's discourse components (narration=events, description=contextual information, evaluation=subjective experience). Piper's framework provides the theoretical scaffolding; CLAUSE-ATLAS provides the computational operationalization.
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — Strong: Both papers ground computational narrative work in narratological theory (Genette in particular). Akimoto operationalizes narratological concepts for generation; Piper frames them as understanding goals.
- **Livytska_2021_NarrativeDiscourseEmergent** — Moderate: Livytska's semiotic/biosemiotic framing of narrative as emergent phenomenon complements Piper's more structured five-level framework. Both address the theoretical foundations of computational narrative.

**Narrative shape and temporal structure:**
- **Bizzoni_2023_SentimentalMatters** — Strong: Bizzoni's computational analysis of sentiment arcs in fiction directly implements the "Shapes" level of Piper's framework, providing empirical methodology for one of the shape types (arcs) that Piper identifies.
- **Tian_2024_LLMHumanLevelNarratives** — Strong: Tian's three-level framework (story arcs, turning points, arousal/valence dynamics) operationalizes Piper's "Shapes" level for evaluating LLM-generated narratives, providing computational metrics for narrative temporal structure.
- **Wen_2025_EmotionalArcGameLevelGeneration** — Moderate: Uses Reagan's six arcs (which Piper cites) as structural constraints for game narrative generation, demonstrating practical application of the "Shapes" level.
- **Wilmot_2020_SuspenseUncertaintyReduction** — Moderate: Wilmot's suspense modeling operationalizes one aspect of narrative temporal experience that falls under Piper's "Shapes" framework.

**Narrative understanding and generation:**
- **Riedl_2016_ComputationalNarrativeIntelligence** — Strong: Riedl's computational narrative intelligence agenda from the generation side complements Piper's understanding-focused agenda. Together they frame the full scope of computational narrative research.
- **Lehnert_1981_PlotUnits** — Moderate: Lehnert's plot units provide a formal representation of narrative structure at the "Elements" level of Piper's framework, specifically for affect-state tracking of characters.
- **Zhu_2023_NarrativeUnderstandingSurvey** — Strong: Zhu's survey of narrative understanding tasks (reading comprehension, summarization, QA) provides the task-level complement to Piper's theoretical framework, mapping concrete NLP benchmarks onto the understanding goals Piper articulates.

## Related Work Worth Reading
- Piper et al. 2021 — "Narrative theory for computational narrative understanding" (EMNLP 2021) — the predecessor paper with more detailed task definitions
- Reagan et al. 2016 — Six emotional arc shapes (already in collection)
- Elkins 2022 — *The Shapes of Stories: Sentiment Analysis for Narrative* (Cambridge UP) — book-length treatment of narrative shape
- Toubia et al. 2021 — "How quantifying the shape of stories predicts their success" (PNAS) — shape-success correlation
- Fudslig et al. 2023 — Decomposition of book structure through ousiometric fluctuations
- Berns 2022 — *The Self Delusion* — narratives as information compression
