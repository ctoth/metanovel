# Narratological Knowledge for Natural Language Generation

**Authors:** Birte Lonneker (Narratology Research Group Hamburg, University of Hamburg)
**Year:** 2005
**Venue:** ENLG-05 (Tenth European Workshop on Natural Language Generation)
**URL:** https://aclanthology.org/W05-1610/

## One-Sentence Summary
Proposes an architecture that inserts a "Narratological Structurer" between a Story Generator and NLG pipeline to apply formal narratological parameters (order, focalization, distance, narrative levels) to discourse planning, with detailed formalization of the narrative levels parameter.

## Problem Addressed
Story Generation (SG) systems focus on story content (histoire) but skip discourse-level structuring -- they use templates rather than NLG document planning and microplanning. NLG systems handle descriptive text well but lack narratological knowledge. The gap between SG and NLG means generated narratives lack discourse variation (no flashbacks, no embedded narrations, no focalization shifts, no varying narrative distance).

## Key Contributions
- Architecture (Figure 3) that combines Story Generator + Narratological Structurer + NLG pipeline, with a bidirectional link between Story Generator and Structurer (the Structurer can request additional content from the SG)
- Taxonomy of narratological parameters applicable to NLG (Table 1): Time (Order, Speed, Frequency), Mood (Distance, Focalization, Point of View), Voice (Time of narration, Person)
- Formal domain model for the NARRATING frame (Table 3) with slots: NarrativeInstance, Narrated, Addressee, Motivation, Consequence/Aim, ParallelEvent, Time, Place, Manner
- Formal domain model for the NARRATED frame (Table 4/Figure 6) with slots: TextType, MessageSupport, LinguisticSurfaceForm, Topic, AbstractContent
- Formalization of narrative levels parameter using three classes (NARRATION, NARRATIVE_INSTANCE, DISCOURSE_SEQUENCE) and two relations (toldBy, toldIn)
- Type system for narrative level instantiations: Type 0 (zero-instantiation, single narrator), Type 1 (outer + one inner narration, with variants), and extensions for multiple narrations
- Mapping of narrative levels onto RST-style discourse graphs with two competing analyses for Type 1 narratives (Elaboration vs. Background/Interpretation schema)

## Methodology
1. Reviews the SG-NLG gap, noting that STORYBOOK (Callaway & Lester 2002) reduced the gap only to the microplanner level
2. Proposes architecture where the Narratological Structurer operates at the document planning level
3. Uses Genette's narratological framework (1980, 1988) as the theoretical foundation
4. Models NARRATING and NARRATED as frame-based knowledge representations, validated against German DWDS corpus concordances
5. Formalizes narrative levels using set-theoretic notation and maps onto discourse relation graphs

## Narratological Parameters (Table 1)

| Parameter | Domain | Description | Implementation Relevance |
|-----------|--------|-------------|------------------------|
| Time: Order | Discourse | Event sequence in discourse vs. story; anachronies (flashbacks/flashforwards) | Reordering events in outline |
| Time: Speed | Discourse | Relation between story time and discourse time (acceleration, ellipsis, deceleration, pause) | Pacing control |
| Time: Frequency | Discourse | Singulative (1:1), repetitive (told multiple times), iterative (told once for repeated events) | Summarization vs. expansion |
| Mood: Distance | Discourse | Amount of information + narrator intrusion; imitation (direct/dramatic) vs. mediated (narrative) mode | Speech reproduction mode |
| Mood: Focalization | Discourse | Knowledge accessibility; external (unrestricted) vs. internal (restricted to character perception) | POV control per scene |
| Mood: Point of View | Discourse | Spatial, temporal, ideological viewpoints; covers more than focalization | Character perspective |
| Voice: Time of narration | Discourse | Concurrent, retrospective, or prospective narrating | Tense/temporal framing |
| Voice: Person | Discourse | Homodiegetic (narrator is character, typically 1st person) vs. heterodiegetic (narrator absent from story) | Narrator voice selection |

## NARRATING Frame (Table 3)

| Slot | Relation | Filler Restriction |
|------|----------|-------------------|
| NarrativeInstance | isCausedBy | CognitiveAgent (> 0) |
| Narrated | produces | Narrated (1) |
| Addressee | isAddressedTo | CognitiveAgent (>= 0) |
| Motivation | isMotivatedBy | AbstractEntity (>= 0) |
| Consequence/Aim | causes | Event (> 0) |
| ParallelEvent | overlapsWith | Event (>= 0) |
| Time | happensAtTime | TimePosition (> 0) |
| Place | locatedAt | PhysicalEntity (> 0) |
| Manner | is | Attribute (>= 0) |

## NARRATED Frame (Figure 6)

| Slot | Relation | Filler Restriction |
|------|----------|-------------------|
| TextType | isOfTextType | TextType |
| MessageSupport | uses | Written / Spoken / Thought |
| LinguisticSurfaceForm | hasForm | DirectLSF / FreeIndirectLSF / IndirectLSF |
| Topic | isAbout | Topic |
| AbstractContent | represents | AbstractContent |

## Narrative Levels Formalism

### Three Classes:
1. **NARRATION** -- An instance of NARRATED whose LinguisticSurfaceForm is of subtype DirectLinguisticSurfaceForm (explicitly present in output text)
2. **NARRATIVE_INSTANCE** -- A cognitive agent occupying the NarrativeInstance slot of a NARRATING action; need not be explicitly named in text
3. **DISCOURSE_SEQUENCE** -- Ordered list of variables standing for different NARRATIONS as they sequentially occur in discourse; same variable may appear multiple times (e.g., outer narration framing inner)

### Two Relations:
- **toldBy(NARRATION, NARRATIVE_INSTANCE)** -- holds if there exists a NARRATING action x such that isCausedBy(x,i) and produces(x,a)
- **toldIn(NARRATION, NARRATION)** -- toldIn(b,a) holds if a is an event sequence containing NARRATING action x where produces(x,b)

### Type System:
- **Type 0** (zero-instantiation): Single narration a, single instance i, toldBy(a,i), sequence=[a]
- **Type 1** (outer + inner): Two narrations a,b; two instances i,j; toldBy(a,i), toldBy(b,j); toldIn(b,a); sequence=[a1,b,a2]
  - Variant: Opening outer only (sequence=[a,b], e.g. Manon Lescaut)
  - Variant: Closing outer only (sequence=[a,b], e.g. Portnoy's Complaint)
  - Variant: Same narrative instance for both (toldBy(a,i), toldBy(b,i), e.g. Sarrasine)
- **Multiple levels**: Outward extensions (editors/translators, e.g. Der goldne Spiegel with 4 levels: sequence=[a,b,c,d]) and inward extensions (stories within stories, e.g. 1001 Nights with parallel inner narrations and third level: sequence=[a1,b,a2,c,a3,d1,e,d2,a4])

## Discourse Graph Mappings (Section 6.3)

Two competing RST-style graph analyses for Type 1 framing narration:

**Analysis 1 (local/lexical):** Inner narration b is a satellite elaborating the NARRATING event in a (Elaboration relation). Better when b is short -- the direct speech is an aesthetic choice, not plot-logical necessity.

**Analysis 2 (global):** Outer narration a provides Background (a1) and Interpretation/Evaluation (a2) for inner narration b, which is the nucleus. Better when b is the primary narrative content and a frames it.

## Processing Examples (Section 6.4)

### Adding an Outer Narration:
1. Story Generator creates Story A
2. Narratological Structurer requests additional Story B with constraints: shorter than A, contains a NARRATING event
3. SG generates B (e.g., MEETING + NARRATING + REACTION)
4. Structurer fills A into Narrated slot of NARRATING event in B, tags as direct speech
5. Arranges into discourse tree (Figure 11 -- Background/Interpretation schema)
6. A becomes inner narration (nucleus), B becomes outer narration

### Adding an Inner Narration:
1. Story Generator creates Story A containing a NARRATING event
2. Narratological Structurer requests additional Story B: shorter than A, illustrates part of A (e.g., similar event type)
3. SG generates B (e.g., if A has KIDNAPPING, B has ROBBERY)
4. Structurer fills B into Narrated slot of NARRATING event in A, tags as direct speech
5. Arranges into discourse tree (Figure 10 -- Elaboration schema)
6. A becomes outer narration, B becomes inner narration (satellite)

## Architecture (Figure 3)

```
Goal: Write coherent narrative of given genre
                    |
    +---------------+----------------+
    |                                |
Story Generator          Narratological Structurer
  - Determine content      - Vary (order, person,
    (story) and               point of view, ...)    --> Document plan
    part of structure        - Create discourse            |
    (esp. causality)          representation          Microplanner
    |                                |                     |
    +--- Abstract content ---+                    (Abstract) text spec
         representation                                    |
                                                   Surface realizer
                                                          |
                                                    Surface text
```

Key architectural insight: **bidirectional** link between Story Generator and Narratological Structurer. The Structurer can request additional content (e.g., "give me a short story containing a NARRATING event") to enable narrative level creation.

## Figures of Interest
- **Fig 1 (page 1):** Side-by-side comparison of Traditional SG architecture vs. General NLG architecture
- **Fig 2 (page 2):** STORYBOOK's position bridging SG and NLG at microplanner level
- **Fig 3 (page 2):** Proposed narratologically enhanced SG-NLG architecture with bidirectional content/structuring link
- **Fig 4 (page 3):** Genette's narrative levels diagram (nested narrating instances)
- **Fig 5 (page 4):** Frame hierarchy: Event > Action > CommunicationAction > LinguisticCommunication > Narrating
- **Fig 6 (page 5):** NARRATED_LINGUISTIC_MESSAGE frame with TextType, Support, LinguisticSurfaceForm subtypes
- **Fig 7 (page 5):** Narrative levels and discourse sequence for Type 1 (Heart of Darkness)
- **Fig 10 (page 7):** Discourse Graph 1 -- Elaboration analysis for Type 1
- **Fig 11 (page 7):** Discourse Graph 2 -- Background/Interpretation analysis for Type 1

## Limitations
- Paper is primarily architectural/theoretical; no implemented system or evaluation
- Only one narratological parameter (narrative levels) is formalized in detail; others are listed but not modeled
- Frame-based domain models (NARRATING, NARRATED) are proposed but not tested in an actual NLG pipeline
- The cooperation between Story Generator and Narratological Structurer is sketched with examples but not algorithmically specified
- No discussion of how parameters interact or constrain each other (acknowledged as future work)
- Literary examples are from classical Western literature; genre coverage is limited

## Testable Properties
- A NARRATION requires its LinguisticSurfaceForm to be of subtype DirectLinguisticSurfaceForm (constraint on when new narrative levels are created)
- toldIn(b,a) requires a != b (no self-embedding)
- toldIn(b,a) requires a to contain a NARRATING action x where produces(x,b)
- In Type 1 with framing outer narration, discourse_sequence must have form [a1, b, a2] where a1 and a2 are parts of the same narration a
- The Structurer's request for additional content must include constraints (length relative to existing story, required event types)
- Discourse graph analysis choice (Elaboration vs. Background/Interpretation) should correlate with relative length of inner vs. outer narration

## Relevance to Project
This paper provides the most explicit bridge between narratological theory (Genette's framework) and computational architecture for story generation in the collection. The taxonomy of narratological parameters in Table 1 is directly usable as a configuration space for a story generation system -- each parameter becomes a knob the system can adjust. The bidirectional architecture between Story Generator and Narratological Structurer maps naturally onto multi-agent systems where a planning agent and a discourse structuring agent negotiate. The narrative levels formalism (Types 0, 1, and extensions) provides a concrete, implementable specification for generating stories with embedded narrations. The NARRATING/NARRATED frames offer a structured representation for tracking who is telling what to whom -- essential for maintaining consistency in multi-narrator stories.

Key connection to other papers in collection: This paper's architecture is the theoretical counterpart to what STORYBOOK (Callaway & Lester 2002, also in collection) implements at the microplanning level. Together they cover the full SG-to-surface pipeline. The narratological parameters map onto dimensions that papers like Tian_2024 (story arcs), Xie_2024 (suspense), and Stone_2023 (authorial control) address empirically.

## Open Questions
- [ ] How do narratological parameters interact? (e.g., does changing focalization constrain available narrative levels?)
- [ ] Can the Type system for narrative levels be extended to handle unreliable narration (cf. Brei_2025_UnreliableNarrators)?
- [ ] How would an LLM-based system implement the bidirectional SG-Structurer communication?
- [ ] What is the computational cost of maintaining the NARRATING/NARRATED frame structures across a long narrative?

## Collection Cross-References

### Already in Collection
- [[Barthes_1966_StructuralAnalysisNarratives]] -- cited as foundational work on the "structure of narrative"; this paper builds on Barthes' structural analysis tradition
- [[Callaway_2002_NarrativeProseGeneration]] -- cited as STORYBOOK, the system that bridged SG-NLG gap at microplanner level; this paper extends that bridge upward to document planning (note: Callaway dir exists but lacks notes.md)

### New Leads (Not Yet in Collection)
- Genette (1980, 1988) -- *Narrative Discourse* and *Narrative Discourse Revisited* -- the foundational theory this entire paper operationalizes; essential for understanding the full parameter taxonomy
- Chatman (1978) -- *Story and Discourse* -- provides the story/discourse distinction and kernel/satellite event classification that maps onto RST
- Asher and Lascarides (2003) -- *Logics of Conversation* -- discourse relations formalism used in mapping narrative levels to discourse graphs

### Cited By (in Collection)
- [[Akimoto_2012_NarratologicalNarrativeDiscourse]] -- cites this for introducing Genette's "voice" category into NLG system design
- [[Gervas_2025_ProppianMorphologyNarrativeStructures]] -- cites Lonneker et al. (2005) conference abstract on story generators
- [[Livytska_2021_NarrativeDiscourseEmergent]] -- cites Gervas, Lonneker-Rodman et al. (2006) on narrative models meeting AI

### Conceptual Links (not citation-based)

**Computational Genette implementations:**
- [[Akimoto_2012_NarratologicalNarrativeDiscourse]] -- The most direct successor: formalizes the same Genette parameters this paper taxonomizes (Table 1) into 13 implementable tree-transformation techniques with 10 controllable discourse parameters. Where Lonneker proposes the architecture and details narrative levels, Akimoto implements the full discourse transformation pipeline.
- [[Hicke_2024_FocalizationAnnotation]] -- Operationalizes the focalization parameter from Table 1 for computational annotation; provides the evaluation tool (zero-shot GPT-4o at F1=84.79%) that could verify whether a narratological structurer correctly maintains intended focalization mode.

**Unreliable narration and narrative voice:**
- [[Brei_2025_UnreliableNarrators]] -- Extends the narrative voice/person parameters from Table 1 into the dimension of narrator reliability; the three-level unreliability taxonomy (intra-narrational, inter-narrational, inter-textual) could augment Lonneker's NARRATING frame with reliability attributes.
- [[Stone_2023_EvilTwins]] -- Addresses authorial control and unreliable narration from literary theory perspective; the "Architect-to-Trickster spectrum" maps onto different configurations of Lonneker's narratological parameters (distance, focalization, point of view).

**Narrative theory surveys:**
- [[Damiano_2022_NarrativeStructureSurvey]] -- Surveys the same Genette-to-computation bridge from a different angle (extraction rather than generation), providing a complementary taxonomy of computational features and methods.

## Related Work Worth Reading
- Callaway and Lester, 2002 -- STORYBOOK: Architecture for narrative prose generation (already in collection)
- Genette, 1980 -- Narrative Discourse (foundational narratological theory; already in collection as Barthes reference)
- Chatman, 1978 -- Story and Discourse: Narrative structure in fiction and film
- Asher and Lascarides, 2003 -- Logics of Conversation (discourse relations formalism)
- Mann and Thompson, 1988 -- RST (discourse graph foundations)
