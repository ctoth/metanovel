# Narrative Theory for Computational Narrative Understanding

**Authors:** Andrew Piper, Richard Jean So, David Bamman
**Year:** 2021
**Venue:** EMNLP 2021 (Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing)
**DOI/URL:** https://aclanthology.org/2021.emnlp-main.26/

## One-Sentence Summary
A position paper that introduces dominant narratological frameworks (classical and post-classical) to the NLP community, proposes a minimal model of narrativity with eight essential features, and maps existing NLP research onto narrative theory components to identify under-explored research directions.

## Problem Addressed
NLP research on narrative has developed computational methods (summarization, commonsense inference, event detection) largely divorced from the extensive body of theoretical work on narrative in the humanities, social sciences, and cognitive sciences, leading to fragmented research with inconsistent terminology and missed opportunities.

## Key Contributions
- A working definition of narrativity via a "minimal model" with 8 features (A-J)
- A two-level framework for narrative analysis: classical (feature-level interactions) and post-classical (audience-level interactions)
- Systematic mapping of existing NLP work onto six fundamental narrative components (Agents, Events, Temporality, Causality, Settings, Perspective)
- Identification of three higher-level "scaling up" problems (Narrative Responses, Narrative Types, Narrative Beliefs)
- An argument that linking NLP to narrative theory opens new empirical questions and practical applications

## Methodology
Position paper / survey-style argument. No experiments. Draws on narratology (Genette, Herman, Propp, Bruner), cognitive science, folkloristics, and media studies to construct a theoretical framework, then maps existing NLP work within it.

## Key Equations
None (position paper).

## Parameters
None (position paper).

## The Minimal Model of Narrativity

The paper proposes that narrativity requires the following features to be present (implicitly or explicitly) in a symbolic sequence:

| Feature | Label | Description |
|---------|-------|-------------|
| A | Teller | Someone tells |
| B | Mode | (in some mode of telling) |
| C | Recipient | to someone |
| D | Situation | somewhere that |
| E | Agent | someone |
| F | Actions | did something(s) |
| G | Object | [to someone] |
| H | Location | somewhere |
| I | Time | at some time |
| J | Rationale | for some reason |

The eight features define narrativity: A=teller, B=mode of telling, C=recipient, D=situation (context of telling), E=agent, F=sequential actions, G=potential object, H=spatial location, I=temporal specification, J=rationale/causality.

## The Two-Level Framework

**Figure 1 - Genette's Narrative Triangle:**
- **Story** (fabula/syuzhet) = events recounted
- **Discourse** = order and economy of telling
- **Narrating** = narrator's role in shaping information
- Relational terms: *tense* (between story and discourse), *mood* (between story and discourse), *voice* (between narrating and discourse)

**Figure 2 - Levels of Narrative Analysis:**
- **Classical level:** Interactions between narrative features (story, discourse, narrating and their relations)
- **Post-classical level:** Interactions between audience and narrative features (situatedness, degrees of narrativity)

Key post-classical concepts:
- **Situatedness**: Narrative representation must be interpreted in light of a specific discourse context (Herman 2009)
- **Degrees of narrativity**: Narrativity is a scalar construct, not binary (Pianzola 2018)
- **Narrativity as cognitive process**: Not just textual property but active cognitive engagement (Liveley 2019)

## Six Fundamental Narrative Components (Sections 2.2-2.7)

### 2.2 Agents (Features E, G)
- **Agent detection**: Character identification in text, expanding beyond named entities to animacy detection ("the coachman", "the frog")
- **Character attribute inference**: Gender, ethnicity, religion, emotion, function, power -- an open research area
- **Character relationships**: Dynamic fictional relationships (Iyyer et al. 2016; Massey et al. 2015), family networks (Makazhanov et al. 2014)
- **Theoretical connections**: Propp's narrative functions, Forster's round/flat characters, representations of gender/religion/psychology/power
- **Open NLP need**: Character attribute inference (how to theorize attributes like emotion, function, power in agents)

### 2.3 Events (Features F)
- **Event detection**: Extracting events from narrative text (Sims et al. 2019)
- **Event schemas**: Scripts/frames (Schank & Abelson 1977), plot structure detection (Papalampidi et al. 2019)
- **Narrative structure**: Five-act structure, three-act structure, Freytag's pyramid, turning points
- **Story arcs**: Boyd et al. 2020 on narrative arcs via text analysis; Reagan et al. 2016 on emotional arcs
- **Open NLP need**: Understanding hierarchical event structure and distinguishing events at different levels of granularity

### 2.4 Temporality (Feature I)
- **Narrative time vs. story time**: Key distinction from narratology
- **Temporal ordering**: fabula vs. syuzhet distinction (Russian formalism)
- **NLP work**: TempEval challenges (temporal relation identification), Kim et al. 2020 (temporal analysis of novels), Yauney et al. 2019 (predicting elapsed narrative time)
- **Open NLP need**: Bridging temporal ordering with narrative structure; understanding how time disruptions create meaning

### 2.5 Causality (Feature J)
- **Narrative causality**: Goes beyond simple temporal sequence ("post hoc") to causal connection ("propter hoc")
- **Commonsense reasoning**: Required for understanding why events happen in narratives
- **NLP work**: CaTeRS (Mostafazadeh et al. 2016) for causal/temporal annotation; Brahman and Chaturvedi 2020 on protagonist emotions
- **Open NLP need**: Modeling implicit causal reasoning that readers perform; understanding motivation chains

### 2.6 Settings (Feature H)
- **Spatial dimension**: Where events take place; both physical and metaphorical/psychological
- **Theoretical work**: Piatti et al. 2009, 2013 on literary geography; Wilkens 2013 on geographic imagination
- **NLP work**: Named entity recognition for locations; spatial relationship extraction
- **Open NLP need**: Understanding setting as more than location -- mood, atmosphere, worldbuilding

### 2.7 Perspective (Features A, B, C, D)
- **Point of view**: First person, third person limited, omniscient
- **Focalization**: Internal vs. external; who sees vs. who tells
- **NLP work**: Speaker identification (He et al. 2013), dialogism analysis (Muzny et al. 2017a), quote attribution (Muzny et al. 2017b), character voice classification (Vishnubhotla et al. 2019)
- **Narrative levels**: Different layers of narration (frame stories, embedded narratives)
- **Open NLP need**: Modeling focalization computationally; understanding how perspective shapes meaning

## Three Higher-Level Problems (Section 3)

### 3.1 Narrative Types
- Classifying narratives into types (genres, story patterns, motifs)
- Thompson's Motif-Index, Aarne-Thompson-Uther Tale Index
- Adler et al. 2016: taxonomy of life narratives correlating with well-being
- **Challenge**: Large-scale computational classification of story types across cultures

### 3.2 Narrative Responses
- How audiences respond to different narrative features
- Framing effects in media (Boydstun 2013; Card et al. 2015, 2016)
- Understanding which textual features drive reader engagement
- **Challenge**: Moving beyond laboratory settings to study narrative responses "in the wild"

### 3.3 Narrative Beliefs
- "Ontological narratives" (Somers 1994) or "deep stories" (Hochschild 2018)
- Higher-order organizing principles that structure worldviews
- Not located within single narratives but across multiple events/stories
- **Challenge**: Computationally identifying and tracking deep narrative beliefs across populations

## Implementation Details
Not applicable (position paper). However, the paper provides a theoretical roadmap that maps directly to system component design:

- **Agent module** -> Character detection, attribute inference, relationship tracking
- **Event module** -> Event extraction, schema detection, plot structure
- **Temporality module** -> Temporal ordering, time representation, flashback/foreshadowing detection
- **Causality module** -> Causal chain extraction, motivation modeling, commonsense reasoning
- **Setting module** -> Location extraction, atmosphere modeling, worldbuilding
- **Perspective module** -> POV detection, focalization, voice analysis, narrator identification

## Figures of Interest
- **Fig 1 (page 2):** Genette's narrative triangle (story-discourse-narrating with tense/mood/voice relations)
- **Fig 2 (page 3):** Two levels of narrative analysis (classical features vs. post-classical audience interactions)

## Results Summary
Not applicable (position paper). The paper's contribution is the theoretical framework itself.

## Limitations
- Purely theoretical -- no computational experiments or validation
- Focuses on English-language narratology traditions
- Does not address how to operationalize the proposed framework computationally
- The minimal model features are presented without formal specification of how to detect them

## Testable Properties
- Each of the 8 minimal model features (A-J) should be identifiable in any narrative text
- The degree of narrativity should increase as more features are explicitly present
- Narrative analysis should decompose into the six components (Agents, Events, Temporality, Causality, Settings, Perspective)
- Classical analysis (feature interactions) should be separable from post-classical analysis (audience effects)

## Relevance to Project
This paper is foundational for the metanovel project because it provides the theoretical backbone for understanding WHAT narrative components a story generation system must handle. The six-component decomposition (Agents, Events, Temporality, Causality, Settings, Perspective) maps directly to the kinds of specialized agents needed in a multi-agent generation architecture:

1. **Agent taxonomy grounding**: The paper's component breakdown (agents, events, temporality, causality, settings, perspective) provides theoretical justification for the agent specialization seen in systems like Agents' Room, HoLLMwood, and HAMLET
2. **Evaluation framework**: The minimal model of narrativity provides criteria for evaluating whether generated narratives achieve "narrativity" -- a generated text that lacks explicit or implicit agents, causality, or temporal structure would fail the minimal model
3. **Genette's story/discourse/narrating distinction** is directly applicable to separating plot planning (story-level) from prose generation (discourse-level) from narrator voice selection (narrating-level)
4. **Post-classical concept of "degrees of narrativity"** supports the idea that story quality is not binary but scalar, aligning with the multi-dimensional evaluation approaches used throughout the collection (HANNA, PDS, StoryER, etc.)
5. **The perspective framework** (voice, focalization, point of view) provides vocabulary for controlling narrator behavior in generation systems

## Open Questions
- [ ] How to formally operationalize the 8-feature minimal model as a computational checklist
- [ ] Whether the six-component decomposition maps cleanly to multi-agent roles in practice
- [ ] How to computationally measure "degrees of narrativity"
- [ ] Whether the classical/post-classical distinction has implications for when to evaluate (during generation vs. post-generation)

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — (Strong) Direct computational implementation of Genette's tense and partial mood categories as 13 tree-transformation discourse techniques with 10 controllable parameters. Demonstrates that the narratological concepts Piper maps (tense, mood, voice relations in Genette's triangle) can be formalized as computable transformations, though voice and full mood remain unimplemented.

## Related Work Worth Reading
- Herman, D. 2009. *Basic elements of narrative.* -- The key post-classical narratology reference for computational work
- Genette, G. 1983. *Narrative discourse: An essay in method.* -- Foundational classical narratology (story/discourse/narrating)
- Propp, V. 2010. *Morphology of the Folktale.* -- Narrative functions that inspired character role frameworks
- Bruner, J. 1991. "The narrative construction of reality." -- Narrative as cognitive organizing principle
- Reagan et al. 2016. "The emotional arcs of stories are dominated by six basic shapes." -- Already in collection
- Boyd et al. 2020. "The narrative arc: Revealing core narrative structures through text analysis." -- Computational operationalization of story arcs
- Liveley, G. 2019. *Narratology.* -- Post-classical synthesis useful for understanding narrativity as process

## Collection Cross-References

### Already in Collection
- **Reagan_2016_EmotionalArcsStories** — cited as computational operationalization of story arcs (Boyd et al. 2020 builds on Reagan's six arc shapes)

### New Leads (Not Yet in Collection)
- Herman, D. (2009) — *Basic elements of narrative* — the primary post-classical narratology reference defining "situatedness" and the minimal model concept that Piper et al. build upon
- Genette, G. (1983) — *Narrative discourse: An essay in method* — foundational classical narratology defining story/discourse/narrating triangle
- Propp, V. (2010) — *Morphology of the Folktale* — narrative functions framework (note: Gervas_2013 and Gervas_2025 in collection already implement Propp computationally)
- Boyd et al. (2020) — "The narrative arc: Revealing core narrative structures through text analysis" — computational story arc analysis extending Reagan's work
- Papalampidi et al. (2019) — "Movie plot analysis via turning point identification" — computational turning point detection operationalizing narrative structure theory

### Supersedes or Recontextualizes
- This paper is superseded/extended by **Piper_2023_ComputationalNarrativeUnderstanding**, which broadens the 2021 framework into a five-level hierarchy (Elements, Modes, Shapes, Schemas, Social Behavior). The 2021 paper provides more formal task definitions and the minimal model; the 2023 paper provides the overarching vision. They are complementary.

### Cited By (in Collection)
- **Piper_2023_ComputationalNarrativeUnderstanding** — direct sequel paper by same first author
- **Ahuja_2025_FlawedFictions** — cites for narrative theory context
- **Brei_2024_RENarGen** — cites for narratological grounding of closure methods
- **Huang_2024_GPTWritingPromptsDataset** — cites for narrative theory framework
- **Subbiah_2024_ReadingSubtext** — cites for narrative theory grounding of evaluation
- **Troiano_2024_CLAUSEATLAS** — cites for narrative information type classification
- **Zhu_2023_NarrativeUnderstandingSurvey** — cites as part of narrative understanding landscape

### Conceptual Links (not citation-based)

**Narrative theory foundations:**
- **Barthes_1966_StructuralAnalysisNarratives** — Barthes's three-level model (Functions, Actions, Narration) and nucleus/catalyser distinction are the structuralist predecessors to Genette's framework that Piper et al. synthesize; Barthes provides the granular unit-level formalism while Piper provides the NLP mapping
- **Livytska_2021_NarrativeDiscourseEmergent** — Livytska's biosemiotic/emergent view of narrative discourse directly engages with the same post-classical concepts (situatedness, narrativity as process) that Piper et al. introduce, but from a radically different theoretical tradition (Sebeok's global semiotics vs. Herman's cognitive narratology)
- **Liu_2026_NarrativeTheoryLLMSurvey** — Liu's 2026 survey uses Genette's same tripartite model (fabula/discourse/narration) to categorize LLM-based narrative research, directly operationalizing the framework Piper et al. introduced to the NLP community in 2021

**Computational operationalization of framework components:**
- **Hicke_2024_FocalizationAnnotation** — directly operationalizes the Perspective component (Section 2.7) by building a computational focalization annotator based on Genette's taxonomy, the exact theoretical framework Piper et al. advocate for
- **Gervas_2013_ProppMorphologyGrammar** / **Gervas_2025_ProppianMorphologyNarrativeStructures** — computationally implement Propp's narrative functions, which Piper et al. cite as foundational for the Agents component (Section 2.2)
- **Tian_2024_LLMHumanLevelNarratives** — three-level discourse analysis framework (arcs/turning points/dynamics) directly operationalizes the Events and Temporality components Piper et al. describe
- **Troiano_2024_CLAUSEATLAS** — clause-level narrative information annotation (event/subjective experience/contextual) operationalizes the discourse-level analysis Piper et al. call for

**Multi-agent systems as implicit narrative theory:**
- **Huot_2025_AgentsRoomNarrativeGeneration** — Agents' Room's decomposition into planning subtasks (conflict, character, setting, plot) and writing subtasks (exposition, rising action, climax, falling action, resolution) implicitly implements the six-component framework Piper et al. propose, with each agent handling a different narrative component
