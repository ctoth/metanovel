# Survey on Narrative Structure: from Linguistic Theories to Automatic Extraction Approaches

**Authors:** Aman Berhe, Camille Guinaudeau, Claude Barras
**Year:** 2022
**Venue:** TAL (Traitement Automatique des Langues), Volume 63, n1/2022, pages 63-87
**DOI/URL:** Not provided in paper

**NOTE:** The directory is named `Damiano_2022_NarrativeStructureSurvey` but the actual authors are Berhe, Guinaudeau, and Barras. The naming discrepancy was inherited from the original filing.

## One-Sentence Summary
A comprehensive survey bridging linguistic narrative theories (Aristotle, Propp, Freytag, Todorov, Genette) with computational approaches for automatic extraction and analysis of narrative structure across textual and audiovisual modalities.

## Problem Addressed
No prior survey comprehensively covered the full pipeline from foundational narrative theories through computational features to automatic extraction algorithms across multiple modalities (text, audio, video). Existing surveys (e.g., Finlayson 2013) focused only on morphologies and folktales.

## Key Contributions
- Unified timeline of narrative structure theories showing how Aristotle's 3-part, Propp's 31 functions, Freytag's pyramid, Todorov's 5-stage, and modern III-act/V-act structures relate to each other
- Taxonomy of computational features used for narrative analysis across textual and audiovisual modalities
- Catalog of 10+ annotated narrative datasets (Table 1) with sizes, annotation types, modalities, and availability
- Catalog of 8 annotation/visualization tools (Table 2) for narrative structure
- Taxonomy of 7 automatic extraction task types (Table 3): representation, semantic analysis, content extraction, event chains, morphology, decomposition & linking, hyperlinking
- Identification that discourse-level deep learning (BERT, GPT, transformers) is vastly underutilized for narrative structure extraction

## Methodology
Literature survey covering theories, features, datasets, tools, and algorithms for narrative structure extraction across text, speech, and video modalities.

## Narrative Theory Synthesis

### Aristotle (347-342 BC)
Three-part structure: Beginning (characters/settings introduced), Middle (conflict/problem), End (resolution). Foundation for all subsequent models.

### Propp (1958)
31 character "functions" (acts of characters from their significance to the plot) organized into four spheres: introduction, body of the story, donor sequence, hero's return. Seven dramatis personae: Hero, Villain, Princess, Dispatcher, Donor, Helper, False Hero.

### Todorov & Weinstein (1969)
Five narrative stages: Equilibrium, Disruption, Realization, Restored Order, New Equilibrium.

### Freytag (1872)
Five-part dramatic pyramid: Exposition, Rising Action, Climax, Falling Action, Denouement. Maps onto both III-act and V-act structures.

### Levi-Strauss (1958)
Binary opposites (good vs evil, man vs woman) as the center of narratives; stories organized around conflict between opposites.

### Story vs. Plot Distinction
- **Story** (fabula): Raw material of dramatic action -- settings, characters, events. Answers who, what, where.
- **Plot** (discourse/syuzhet): How the story is told -- sequence of events, character interactions. Answers how and when.
- Bordwell (2013) and Chatman (1980) formalized this as *histoire* vs *discours*.
- Van Dijk (1981): Episodes as semantic units of discourse; sequences of propositions coherent according to textual coherence conditions.

### Hauge (2011) Six-Stage Plot Structure
Based on III-act but with six stages mapped to five acts (Figure 1, page 68):
- Act I: Prologue -- audience learns setting, characters and conflict introduced
- Act II: Leading audience to climax, protagonists encounter obstacles
- Act III: Climax -- turning point of story/play
- Act IV: Falling action, story coming to an end
- Act V: Final outcome, denouement

### Mapping Between Theories
| Aristotle | Propp | Todorov | Freytag |
|-----------|-------|---------|---------|
| Beginning | Introduction | Equilibrium | Exposition (Protasis) |
| Middle | Body + Donor sequence | Disruption + Realization | Rising Action + Climax (Epitasis) |
| End | Hero's return | Restored Order + New Equilibrium | Falling Action + Denouement (Catastrophe) |

## Features for Narrative Analysis

### Textual Features
- **Event timelines**: Semantic-level descriptions abstracted to higher-level structures (Villainy, Struggle, Victory, Reward) -- Finlayson (2012)
- **PftML**: Semantic markup language for parsing folk narratives into Propp's functions -- Malec (2010)
- **Feature vectors from entities**: Parse tree sub-trees with POS tags, dependency lists, external knowledge (WordNet, ConceptNet) -- Valls-Vargas et al. (2014)
- **Character networks**: Conversational networks from word distance, punctuation, character mention -- Elson (2012)
- **Linguistic markers**: III-act structure classification using semantic and syntactic coherence -- Lo et al. (2020)

### Audiovisual Features
- Shot length, color distributions, motion attributes for detecting narrative act boundaries
- Face tracks, script-to-video alignment
- Three narrative structure parts in educational videos: narration, conversation/discussion, linkage

## Key Narrative Elements
- **Entities**: Mentions of places, names, organizations
- **Events**: Connect narratives; different granularity (episode in books/films, scene in TV, phrase in folktales)
- **Narrative units**: Smallest portions of narrative content (scenes in TV series)

## Datasets Catalog (Table 1)

| Dataset | Annotation | Size | Words/Scenes | Modality | Language | Access |
|---------|-----------|------|-------------|----------|----------|--------|
| GV-LEx (Doukhan 2015) | Lexical & structural | 101 | 66,935 | text/speech | Fr | online |
| Propp's folktales (Bod 2018) | Lexical & structural | 450 | - | text | En | NA |
| Lo et al. 2020 | West African & Western European tales | 742 | 406,403 | text | En | online |
| French tales (Garcia-Fernandez 2014) | Narrative classification | 107 | 85,600 | text | Fr | online |
| Russian folktales | Linguistic | 15 | 18,862 | text | En | online |
| Movies (Guha 2015) | ACT boundary | 9 | 27* | video | En | NA |
| ScriptBase (Gorinski & Lapata 2015) | Summaries, loglines & taglines | 1,276 | - | text | En | NA |
| NarrativeQA (Kocisky 2018) | Question answering | 1,572 | 15,406 | text | En | online |
| FSD (Liu et al.) | Stories for each scene | 60 | 1,569* | video | En | online |
| TRI-POD (Papalampidi 2019) | Turning points of screenplay | 99 | 54,600 | text | En | online |
| CSI (Frermann 2018) | Entities | 39 | >500,000 | text/video | En | online |
| Casablanca (Murtagh 2009) | Structural | 1 | 77* | text | En | NA |

## Annotation and Visualization Tools (Table 2)

| Tool | Purpose | Source |
|------|---------|--------|
| StoryFlow | Visualization of event sequences | Liu et al., 2013 |
| StoryGraph | Visualization of event sequences | Tapaswi et al., 2014 |
| Yarn | Visualization of event sequences | Padia et al., n.d. |
| MovieGraph | Visualization & annotation of social situations | Vicol et al., 2018 |
| Story Explorer | Interactive story curve with narrative elements | Kim et al., 2017 |
| StoryCake | Hierarchical plot visualization with entity relationships | Qiang et al., 2017 |
| Story Workbench | Annotation of folktales and narrative texts | Finlayson, 2008 |
| Scheherazade | Annotation of folktales and narrative texts | Elson, 2012 |
| ELAN | Multi-category annotation on same multimedia document | Sloetjes & Wittenburg, 2008 |

## Automatic Extraction Methods (Table 3)

| Task | Algorithm | Narrative Type | Modality |
|------|-----------|---------------|----------|
| Representation (2) | Co-occurrence, bootstrapping | Fables | Text |
| Semantic analysis (3) | Correspondence analysis | - | Text |
| Content extraction (7) | PMI, CRF, decision-tree, NER, graph analysis | Movies, speech, folktales | Text, Speech, Video |
| Event chains (4) | PMI, NER | Folktales | Text |
| Morphology/Propp's (2) | ASM (Analogical Story Merging) | Folktales | Text |
| Decomposition & linking (10) | Community clustering, recursive algorithms | Movies & TV shows | Video |
| Hyperlinking (10) | NER, classification | Social media, folktales, movies | Text, Video |

### Key Algorithms Described

**Analogical Story Merging (ASM)** -- Finlayson (2012):
- Bayesian model merging technique for learning regular grammars
- Learns Propp's morphology from semantic-level event descriptions
- Two key modifications to standard model merging: filtering + analogical mapping
- Successfully learns major part of Propp's folktale structure theory

**Event Chain Extraction** -- Chambers & Jurafsky (2008, 2009):
- Three-step process: learn narrative chain basics (protagonists, constituent sub-events), compute PMI for shared grammatical arguments, build global narrative score
- Learns coherent sequences/schemas (e.g., arrested -> convicted) unsupervised via co-referencing argument chains

**Plot Unit Representations** -- Goyal et al. (2010):
- AESOP tool produces plot unit representations
- Uses affect projection rules to connect situations with characters
- Identifies affect states using co-occurrence with Evil/Kind Agent patterns and bootstrapping over verb conjunctions

**Character Network Construction** -- Valls-Vargas et al. (2017):
- Extracts entities, roles, and builds story graphs from narrative text
- Uses commonsense knowledge databases and Continuous Jaccard similarity
- Graph-based representation enables summarization and situation retrieval

## Figures of Interest
- **Fig 1 (page 68):** Narrative structure summary adapted from Freytag's pyramid, showing mapping between V-act and III-act structures with Protasis/Epitasis/Catastrophe labels

## Results Summary
The survey identifies that:
1. Most computational narrative structure work focuses on folktales (Propp's morphology) and short texts
2. III-act and V-act structures subsume most narrative theories
3. Textual features (entities, events, character interactions) are the most commonly used
4. Deep learning approaches (BERT, GPT, transformers) are vastly underused for narrative structure tasks
5. There is no standard dataset for narrative structure beyond Propp's folktales
6. Annotation is time-consuming; standardized guidelines are needed

## Limitations
- Survey scope ends before the LLM era (published 2022 but literature mostly pre-2020)
- Limited coverage of deep learning approaches for narrative tasks
- No quantitative meta-analysis or systematic comparison of methods
- Predominantly covers European narrative traditions (Aristotle, Propp, Freytag)

## Testable Properties
- All narrative theories share at minimum a beginning-middle-end structure (Aristotle's three parts as universal minimum)
- Propp's 31 functions should be recoverable from properly annotated folktales via ASM
- Event chains extracted via PMI should produce coherent narrative sequences
- Character networks should capture the story/plot distinction (who appears vs. how they interact)
- III-act structure should be detectable in Hollywood films via act boundary detection

## Relevance to Project
This survey provides the theoretical backbone for understanding which narrative structure models are available for computational implementation. Key takeaways for the metanovel project:

1. **Structural scaffolding options**: The paper maps relationships between Aristotle's 3-part, Freytag's 5-part, Todorov's 5-stage, and Hauge's 6-stage models, all of which are usable as planning scaffolds (complementing the collection's existing Wilson_2023 thesis on Three-Act structure and Lima_2024 on genre patterns)
2. **Story vs. Plot distinction**: The fabula/syuzhet distinction is critical for separating "what happens" (planning) from "how it's told" (generation) in a multi-agent system
3. **Feature taxonomy**: The textual features catalog (entities, events, character networks, event timelines) maps directly to the kinds of state tracking already explored in the collection (FACTTRACK for facts, SCORE for items, DOME for temporal KGs)
4. **Plot units**: The mention of Goyal et al.'s AESOP tool for plot unit extraction connects to the collection's Lehnert_1981_PlotUnits paper
5. **Gap identification**: The survey's finding that deep learning is underutilized for narrative structure extraction validates the collection's focus on LLM-based approaches

## Open Questions
- [ ] How well do modern LLMs implicitly capture the narrative structures cataloged here?
- [ ] Can the story/plot distinction be operationalized as separate planning stages in a multi-agent system?
- [ ] Which narrative theory (III-act, V-act, Propp, Todorov) is most useful as a planning scaffold for novel-length fiction?

## Related Work Worth Reading
- Finlayson (2012) -- Learning Narrative Structure from Annotated Folktales (ASM algorithm, PhD thesis)
- Chambers & Jurafsky (2008, 2009) -- Unsupervised learning of narrative event chains and schemas
- Papalampidi et al. (2019) -- Movie plot analysis via turning point identification (TRI-POD dataset)
- McKee (1997) -- Story: Substance, Structure, Style (foundational screenwriting theory)
- Goyal et al. (2010) -- Automatically producing plot unit representations (AESOP)
- Labatut & Bost (2019) -- Survey on extraction and analysis of fictional character networks

## Collection Cross-References

### Already in Collection
- **Reagan_2016_EmotionalArcsStories** -- directly cited; Reagan et al. use plot sequences/event sequences to construct emotional arcs of English fiction books, one of the few computational narrative structure methods the survey covers
- **Gervas_2013_ProppMorphologyGrammar** -- computational implementation of Propp's morphology using grammar-based generation and unification; directly implements the Proppian theory this survey catalogs as the most computationally studied narrative framework
- **Gervas_2025_ProppianMorphologyNarrativeStructures** -- extended Proppian system with multi-plot interleaving and role combos; advances the morphological approach the survey identifies as central to computational narratology

### New Leads (Not Yet in Collection)
- Finlayson (2012) -- "Learning Narrative Structure from Annotated Folktales" (PhD thesis, MIT). ASM algorithm for computationally learning Propp's morphology via Bayesian model merging.
- Chambers & Jurafsky (2008, 2009) -- Unsupervised learning of narrative event chains and schemas via PMI-based co-referencing. Foundational work on extracting narrative structure from raw text.
- Papalampidi et al. (2019) -- "Movie Plot Analysis via Turning Point Identification" (TRI-POD dataset of 99 annotated screenplays). Turning point detection directly applicable to evaluating structural pacing.
- Goyal, Riloff & Daume (2010) -- AESOP tool for automatically producing plot unit representations from narrative text.
- Labatut & Bost (2019) -- Survey on extraction and analysis of fictional character networks.

### Cited By (in Collection)
- **Liu_2026_NarrativeTheoryLLMSurvey** -- cited as a complementary pre-LLM survey of computational narrative structure, providing coverage of rule-based and planning-based approaches
- **Piper_2023_ComputationalNarrativeUnderstanding** -- cited as reference [9] in the bibliography

### Conceptual Links (not citation-based)

**Narrative structure as planning scaffold:**
- **Wilson_2023_FictionWriterPlotOutlining** -- (Strong) Wilson's thesis examines how professional fiction writers use Three-Act structure with "Magnificent 7" plot points, which maps directly onto the Freytag/III-act/V-act structural models this survey catalogs. The survey provides the theoretical genealogy (Aristotle -> Freytag -> Hauge) while Wilson provides practitioner validation that these structures are universally present in published fiction.
- **Lima_2024_MultigenreStoryComposition** -- (Strong) Lima constructs genre-specific narrative patterns (comedy, tragedy, romance, satire, mystery) as planning scaffolds, which operationalize the structural models this survey catalogs. The romance pattern converging on Campbell's Monomyth (cited by this survey) is a concrete validation of the theory-to-practice bridge.

**Narrative element tracking:**
- **Lehnert_1981_PlotUnits** -- (Strong) The survey mentions Goyal et al.'s AESOP tool for automatically producing plot unit representations, which directly implements Lehnert's plot unit theory. The affect-state vocabulary (success, failure, problem, resolution) provides the character-centric planning layer that complements the event-centric approaches the survey catalogs.
- **CardonaRivera_2012_Indexter** -- (Moderate) Indexter implements Zwaan's Event-Indexing Situation Model tracking five situational dimensions (time, space, protagonist, causality, intentionality), providing a cognitive salience model that complements the structural approaches this survey catalogs.
- **Troiano_2024_CLAUSEATLAS** -- (Moderate) CLAUSE-ATLAS annotates narrative clauses with three information types (event, subjective experience, contextual information), providing clause-level annotation that maps to the textual features taxonomy this survey presents in Section 3.1.

**Story/plot distinction in practice:**
- **Wang_2024_DOME** -- (Moderate) DOME's Dynamic Hierarchical Outline mechanism operationalizes the fabula/syuzhet distinction this survey formalizes, separating "what happens" (outline planning) from "how it's told" (content writing with temporal knowledge graph memory).
