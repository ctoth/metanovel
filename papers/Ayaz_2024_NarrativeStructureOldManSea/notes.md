# Investigating the narrative structure of Old Man and the Sea: A comparative analysis of Bremond's model The Logic of Narrative Possibilities and the Actantial Model of Greimas

**Authors:** Dr. Ayaz Muhammad Shah, Dr. Abdul Shakoor
**Year:** 2024
**Venue:** Pakistan Social Sciences Review (PSSR), Vol. 8, No. 3, Jul-Sep 2024, pp. 800-812
**DOI/URL:** https://doi.org/10.35484/pssr.2024(8-III)64

## One-Sentence Summary
Demonstrates how two structuralist narrative models (Bremond's three-phase sequence logic and Greimas's six-actant schema) can decompose a novel's plot into formal, predictable structural units, providing concrete formalisms for computational narrative planning.

## Problem Addressed
The paper fills a gap in comparative structural analysis by applying both Bremond's and Greimas's models simultaneously to the same novel (*The Old Man and the Sea*), showing that both independently decompose the same narrative into equivalent formal structures despite using different terminology.

## Key Contributions
- Detailed worked example of Bremond's three-phase elementary sequence (Potentiality/Objective Defined -> Process of Actualization/Non-actualization -> Objective Reached/Missed) applied to a full novel
- Detailed worked example of Greimas's six-actant model (Subject, Object, Helper, Opponent, Sender, Receiver) applied to the same novel
- Demonstrates formal equivalence: Bremond's "potentiality" = Greimas's "subject desires object"; Bremond's "process of actualization" = Greimas's "subject struggles against opponents"; Bremond's "objective reached" = Greimas's "conjunction of subject and object"
- Shows that a single novel decomposes into two macro sequences (amelioration followed by degradation) with nested micro sequences

## Methodology
Mixed-method Explanatory Sequential Design: quantitative analysis via Bremond's micro/macro sequence identification and Greimas's six-actant classification, followed by qualitative comparative discussion. Close reading with structured inquiry.

## Key Formalisms

### Bremond's Elementary Sequence (Three Phases)
Every narrative sequence consists of exactly three functions:
1. **Potentiality / Objective Defined** - A character lacks something or identifies a goal
2. **Process** - Character takes steps toward the goal
   - *Process of Actualization* - Active pursuit, overcoming obstacles
   - *Non-actualization* - Failure to take steps
3. **Outcome**
   - *Objective Reached* (success/amelioration)
   - *Objective Missed* (failure/degradation)

### Bremond's Macro Sequences
Elementary sequences combine into macro sequences of two types:
- **Process of Amelioration**: Bad state -> improvement -> good state (restoration/equilibrium)
- **Process of Degradation**: Good state -> deterioration -> bad state (disequilibrium)

Narration alternates phases of amelioration and degradation in a continuous cycle (Bremond & Cancalon, 1980, p. 390).

### Greimas's Actantial Model (Six Actants, Three Axes)
Six roles organized into three opposed pairs:

| Axis | Actant 1 | Actant 2 | Relationship |
|------|----------|----------|-------------|
| Axis of Desire | Subject | Object | Subject wants/pursues Object |
| Axis of Power | Helper | Opponent | Helper aids junction; Opponent hinders it |
| Axis of Knowledge | Sender | Receiver | Sender initiates action; Receiver benefits |

The relationship between Subject and Object is called a *junction*:
- **Conjunction** - Subject achieves Object (e.g., Prince gets Princess)
- **Disjunction** - Subject fails to achieve Object

Key property: The same entity can occupy multiple actant roles simultaneously (e.g., Santiago is Subject, Sender, and Receiver).

### Formal Equivalences Between Models

| Bremond Phase | Greimas Equivalent |
|---|---|
| Potentiality / Objective Defined | Subject desires Object |
| Process of Actualization (eliminating danger) | Subject struggles against Opponents |
| Obstacle / Danger | Opponent on Axis of Power |
| Means to eliminate danger | Helpers on Axis of Power |
| Objective Reached (amelioration) | Conjunction of Subject and Object |
| Objective Missed (degradation) | Disjunction - Opponent hinders junction |
| Ally intervention | Helper actant |

## Parameters

| Name | Symbol | Type | Values in Old Man and Sea | Notes |
|------|--------|------|--------------------------|-------|
| Macro Sequence Count | - | Integer | 2 | Amelioration + Degradation |
| Danger/Obstacle Count (Amelioration) | - | Integer | 2 | Fish control, weather/cold |
| Danger/Obstacle Count (Degradation) | - | Integer | 4 | Shark attacks 1-4 |
| Actant Count | - | Integer | 6 (fixed by model) | Subject, Object, Helper, Opponent, Sender, Receiver |
| Actant Assignments | - | Table | See below | Multiple entities per role |

### Actant Assignments for Old Man and the Sea

| # | Actant | Entities |
|---|--------|----------|
| 01 | Subject | Santiago (The Old Man) |
| 02 | Object | Fish (Hooking and selling Fish) |
| 03 | Helpers | Manolin (passive helper), smooth water/clear sky, flying fish/tuna/sea birds, Santiago's courage/confidence/resolution/skill, harpoon/knife/club, skiff/tiller/sack, two porpoises, sea (neuter helper time1) |
| 04 | Opponents | Sharks, going too far/luck, Manolin's parents (unintentional), strength of fish (time1), cold (time1), wounded left hand/sleep/tiredness, flowing blood of fish in sea, loneliness, environment of sea (time2/night) |
| 05 | Sender | Santiago |
| 06 | Receiver | Santiago (primary) and Boy (secondary) |
| 07 | Actual Receiver | Terrace Owner (gifted the head of fish) |

## Implementation Details

### Bremond Sequence Decomposition Algorithm
For any narrative text:
1. Identify the protagonist's initial state (good or bad)
2. Identify the protagonist's objective (what they lack/desire)
3. Mark the transition to "Process of Actualization" (when protagonist begins taking action)
4. Enumerate all obstacles/dangers encountered during actualization
5. For each obstacle: determine if eliminated (actualization continues) or not (non-actualization)
6. Mark the outcome: Objective Reached or Missed
7. If narrative continues, the outcome state becomes the initial state of the next sequence
8. Classify each sequence as amelioration (bad->good) or degradation (good->bad)
9. Assemble sequences into macro sequences

### Greimas Actant Assignment Algorithm
For any narrative text:
1. Identify the chief actor/protagonist -> Subject
2. Identify what Subject desires/pursues -> Object
3. Identify who/what initiates or motivates the action -> Sender
4. Identify who/what benefits from success -> Receiver
5. Identify all entities that aid junction of Subject and Object -> Helpers
6. Identify all entities that hinder junction -> Opponents
7. Note: entities may occupy multiple roles; roles may shift across narrative phases
8. Construct the actantial square diagram

### Key Structural Insight
Both models reveal that *Old Man and the Sea* has a symmetric two-part structure:
- **Part 1 (Amelioration / Conjunction)**: Bad state -> objective defined (hook fish) -> actualization (fishing expedition) -> obstacles overcome -> objective reached (fish killed)
- **Part 2 (Degradation / Disjunction)**: Good state -> new objective (bring fish home) -> actualization (sailing home) -> obstacles NOT overcome (4 shark attacks) -> objective missed (fish destroyed)

The same character simultaneously experiences amelioration and degradation within single sequences (killing sharks = amelioration, losing fish meat = degradation), producing what Bremond calls "mixture" sequences.

## Figures of Interest
- **Actantial Model Square (page 3/802):** Diagram showing Sender -> Object -> Receiver on top axis, Helper -> Subject <- Opponent on bottom axis, with arrows showing relationships

## Results Summary
- Both models produce equivalent structural decompositions despite different terminology
- Bremond is more inclined to functional role of characters; Greimas to specific disposition and function of characters
- Greimas's model is broader: six actants describe not just this novel but "the whole universe of every narrative"
- Bremond's obstacle/danger maps directly to Greimas's Opponent on Axis of Power
- Both models identify the same turning point (fish killed) as the boundary between macro sequences
- The novel's ending is ambiguous in both models: not total degradation (skeleton + lions dream = partial amelioration)

## Limitations
- Applied to only one novel; no cross-text validation
- No quantitative metrics for sequence boundaries or actant strength
- The classification of states into "good" and "bad" is acknowledged as ambiguous and debatable
- Bremond's model acknowledged as more reductionist than Greimas's
- No computational implementation; purely manual literary analysis
- No discussion of how models handle subplot or parallel storylines

## Testable Properties
- Every narrative sequence must have exactly 3 phases (Potentiality, Process, Outcome)
- Every macro sequence must be classifiable as either amelioration or degradation
- The actantial model must assign all narrative entities to exactly 6 actant categories
- An entity may occupy multiple actant roles simultaneously
- The outcome of one sequence's third phase becomes the initial state of the next sequence
- Obstacles during Process of Actualization map 1:1 to Opponents in the Actantial Model
- Helpers in Greimas map to "means of eliminating danger" in Bremond

## Relevance to Project
These two structuralist formalisms provide complementary schemas for computational narrative planning:
- **Bremond's model** offers a state-machine formalism for plot progression: each narrative beat is a three-phase sequence with binary branching (actualization/non-actualization, reached/missed), making it directly implementable as a finite state automaton for plot generation
- **Greimas's model** offers a constraint schema for character role assignment: the six actant roles with three axes provide a template for ensuring every generated scene has properly configured dramatic tension (subject vs opponent, helper support, sender motivation)
- The formal equivalences between models suggest that a story planner could use Bremond's sequences for temporal/causal structure and Greimas's actants for character configuration, with cross-validation between them
- The "mixture" insight (amelioration and degradation occurring simultaneously) is important for generating narratively complex scenes

## Open Questions
- [ ] How do these models handle multi-protagonist narratives where actant assignments differ per character?
- [ ] Can Bremond's binary branching (actualization/non-actualization) be extended to probabilistic branching for generation?
- [ ] How do the models handle parallel subplots? The paper only addresses a single-thread narrative.
- [ ] What is the formal relationship between Bremond's obstacle count and narrative tension/pacing?
- [ ] How does Greimas's model handle actant role shifts across time (e.g., helper becomes opponent)?

## Related Work Worth Reading
- Bremond, C. (1973). *Logique du recit*. Paris: Seuil. -- Original formalization of narrative sequence logic
- Bremond, C. and Cancalon, E.D. (1980). The Logic of Narrative Possibilities. *New Literary History on Narrative and Narrative*, 11(3), 383-411. -- Key source for the three-phase model
- Greimas, A.J. (1966). *Semantique Structurale Recherche de Methode*. Paris: Larousse. -- Original actantial model
- Hebert, L. (2006). *Tools for Text and Image Analysis: An Introduction to Applied Semiotics*. Rimouski: UQARUP. -- Accessible guide to applying Greimas's model
- Prince, G. (1982). *Narratology: The Form and Functioning of Narrative*. Berlin: Mouton Publishers. -- Broader narratological framework
- Mosher, H.F. (1997). Greimas, Bremond and the Miller's tale. *Style*, 31(3), 480-499. -- Prior comparative study of both models on Chaucer

## Collection Cross-References

### Already in Collection
- (none -- the cited works are all pre-computational narratology texts not in this collection)

### New Leads (Not Yet in Collection)
- Bremond & Cancalon (1980) — "The Logic of Narrative Possibilities" — Primary source for three-phase sequence formalism; essential for implementing Bremond's model computationally
- Greimas (1966) — *Semantique Structurale Recherche de Methode* — Foundational source for the six-actant model; needed for operationalizing character role constraints
- Hebert (2006) — *Tools for Text and Image Analysis* — Practical guide to applying Greimas's model with concrete examples

### Supersedes or Recontextualizes
- (none)

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)

**Narrative arc and macro structure:**
- **Reagan_2016_EmotionalArcsStories** — Strong. Reagan's six emotional arc shapes (rise, fall, fall-rise, rise-fall, rise-fall-rise, fall-rise-fall) are the empirical/computational counterpart to Bremond's theoretical macro sequences. Bremond's "amelioration" = Reagan's "rise" arc; Bremond's "degradation" = Reagan's "fall" arc; Bremond's two-part amelioration-then-degradation structure of Old Man and the Sea = Reagan's "Icarus" (rise-fall) arc. Reagan provides the data-driven validation that Bremond's theorized arc types actually appear in large corpora.
- **Tian_2024_LLMHumanLevelNarratives** — Moderate. Tian's three-level discourse analysis framework (story arcs, turning points, arousal/valence dynamics) provides computational metrics for measuring the same structural properties Bremond identifies theoretically. The documented RLHF positivity bias (LLMs generating homogeneously positive arcs) is a specific failure of Bremond's amelioration-degradation cycle.
- **Wen_2025_EmotionalArcGameLevelGeneration** — Moderate. Uses Reagan's six arcs as structural backbones for generated narratives, operationalizing the same rise/fall patterns Bremond formalizes theoretically.

**Symbolic narrative planning:**
- **Wang_2024_ASPStoryGeneration** — Strong. Uses answer set programming with 9 narrative functions and 15 constraints to generate structurally diverse outlines. These narrative functions are a computational operationalization of exactly the kind of structuralist narrative function decomposition that Bremond and Greimas propose theoretically. The ASP approach demonstrates that symbolic narrative constraints (like Bremond's three-phase sequences) can be directly encoded as logic programs.
- **Lima_2024_MultigenreStoryComposition** — Strong. Constructs genre-specific numbered stage-sequence templates (comedy, tragedy, romance, satire, mystery) via most-specific generalization from canonical examples. These stage sequences are genre-specialized instances of Bremond's macro sequences (e.g., tragedy = degradation macro sequence; comedy = amelioration macro sequence), and the romance pattern's convergence on Campbell's Monomyth validates structuralist claims about universal narrative patterns.

**Character role systems:**
- **Park_2023_GenerativeAgents** — Moderate. The generative agents architecture (memory stream, reflection, planning) provides a computational implementation for characters that could be constrained by Greimas's actant roles — the Subject/Object/Helper/Opponent schema could serve as role constraints on agent behavior in a simulation.
- **Han_2024_IBSEN** — Moderate. The director-actor framework with character memory systems (profile, episodic memory, relationships) parallels Greimas's actant model by structuring character roles and their interactions, though using emergent rather than prescribed role assignment.

**Narrative beat and sequence decomposition:**
- **Kumaran_2024_NarrativeGenie** — Moderate. The narrative beat representation (Python objects with dependencies, state changes, character beliefs/intentions) is a computational data structure that could encode Bremond's elementary sequences, with each beat's preconditions mapping to "Potentiality" and effects mapping to "Outcome."
- **Chen_2025_HAMLET** — Moderate. HAMLET's hierarchical narrative structure (topics -> acts -> scenes -> points -> beats) with backward planning provides a concrete implementation of hierarchical narrative decomposition that could incorporate Bremond's sequence nesting (micro sequences within macro sequences).
