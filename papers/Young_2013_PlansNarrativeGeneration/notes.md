# Plans and Planning in Narrative Generation: A Review of Plan-Based Approaches to the Generation of Story, Discourse and Interactivity in Narratives

**Authors:** R. Michael Young, Stephen Ware, Brad Cassell, Justus Robertson
**Year:** 2013
**Venue:** Sprache und Datenverarbeitung 1/2 (2013), pp. 39-62
**DOI/URL:** https://www.justusrobertson.com/papers/Young%20Ware%20Cassell%20and%20Robertson%202013%20-%20Plans%20and%20Planning%20in%20Narrative%20Generation.pdf

## One-Sentence Summary
A comprehensive survey of how AI planning formalisms (STRIPS, POCL, HTN, IPOCL, CPOCL) have been applied to narrative generation, organized into three categories -- story (coherence, character vs. author goals, conflict), discourse (reader model manipulation, visual discourse), and interactivity (character behavior, plot planning, mediation) -- providing the theoretical foundations that all modern plan-based story generation systems build upon.

## Problem Addressed
Before this survey, the connections between AI planning representations and narrative theory were scattered across dozens of papers. This paper consolidates how planning formalisms map onto narratological concepts (story vs. discourse, coherence, conflict, the narrative paradox) and identifies which planning extensions are needed for each narrative generation challenge.

## Key Contributions
- Establishes a clear three-part taxonomy for plan-based narrative generation: **Story** (what happens), **Discourse** (how it's told), and **Interactivity** (how users participate)
- Maps specific AI planning formalisms to specific narrative problems (POCL for coherence, IPOCL for character-author goal balance, CPOCL for conflict, HTN for interactive character behavior)
- Identifies the **narrative paradox** (Louchart & Aylett, 2003) as the fundamental tension in interactive narrative: plot coherence vs. user agency
- Documents the evolution from TALE-SPIN (1977, character-driven) through AUTHOR (1981, author-intent-driven) to IPOCL (2010, both balanced) to CPOCL (2013, conflict-aware)
- Introduces the concept of **planning landmarks** for enforcing narrative arc constraints (rising action, climax, falling action)
- Reviews discourse generation systems that use planning to manipulate reader mental models for suspense (Suspenser) and surprise/foreshadowing (Prevoyant)

## Methodology
Literature review and synthesis. No experiments. Organizes ~50+ systems and papers into a coherent taxonomy.

## Key Concepts

### Story vs. Discourse (from Chatman, 1980)
- **Story**: everything present in the world of a narrative -- locations, objects, characters, personalities, mental attitudes, relationships, actions, events
- **Discourse**: the telling -- the medium-specific communicative elements an author uses to convey the story to reader/viewer/player (lexical choices, sentences, paragraphs, camera angles, voiceover narration, etc.)

### Planning Problem Formalism
- **Initial state**: description of world as currently configured (first-order logic)
- **Goal state**: desired world configuration
- **Action library**: operators defined by preconditions and effects
- **Plan**: sequence of instantiated actions transforming initial state into goal state

### Key Planning Formalisms for Narrative

| Formalism | What It Provides | Narrative Application |
|-----------|-----------------|----------------------|
| STRIPS (Fikes & Nilsson, 1971) | Linear action sequences with preconditions/effects | Basic story generation (TALE-SPIN) |
| Hierarchical Plans / HTN (Erol et al., 1994) | Action decomposition into sub-plans | Genre-stereotypic plot fragments, script-like sequences |
| POCL (Partial Order Causal Link) | Explicit causal dependencies between actions | Story coherence -- ensures every action is causally motivated |
| Decompositional Planning (Young & Moore, 1994) | HTN + script-like expansion | Fast planning for interactive systems |
| IPOCL (Riedl & Young, 2010) | POCL + frames of commitment per character goal | Balances character goals and author goals in same plan |
| CPOCL (Ware et al., 2013) | IPOCL + non-executed steps and threatened causal links | Represents narrative conflict explicitly |

### Three Core Problems in Plan-Based Story Generation

**1. Maintaining Coherence (Section 2.1)**
- Coherence = not violating audience expectations about how world changes based on actions
- POCL and hierarchical plans model causal/temporal narrative structure directly
- Causal chain membership correlates with reader recall (Trabasso & Sperry, 1985)
- **Dead ends**: events that don't causally contribute to future events; should be avoided (Niehaus, Li, & Riedl, 2011)
- **Planning landmarks** (Porteous et al., 2010a): states that must be true at some point during the plan, used to enforce genre constraints (rising action, climax, falling action)
- Pizzi et al. (2007): represent not just world dynamics but emotional states of characters, ensuring consistent emotional trajectories

**2. Character vs. Author Goals (Section 2.2)**
- TALE-SPIN (Meehan, 1977): purely character-driven, no authorial intent
- AUTHOR (Dehn, 1981): purely author-driven, characters sometimes act without clear motivation
- UNIVERSE (Lebowitz, 1985): first reconciliation attempt -- hierarchical planning with author-level episodes and character-level atomic actions
- IPOCL (Riedl & Young, 2010): unified framework where author goals and character goals are same type of constraint; **frames of commitment** track which action subsequences serve which character goals; every action must be intended by the character performing it
- IPOCL limitation: author's goal = planning problem's goal (final state), making it hard to impose constraints other than the end state

**3. Conflict (Section 2.3)**
- Narratologists identify conflict as essential to narrative (Brooks & Warren, 1943; Ryan et al., 2005; Abbott, 2008; Egri, 2009)
- Conflict motivates characters, structures discourse, causes audience to form expectations about outcome
- Most planning algorithms are designed to *avoid* conflict (plan failure); narrative needs conflict to be *desirable*
- Carbonell (1981): counterplanning -- agents intentionally thwart each other's plans
- Smith & Witten (1987): adversarial mini-max game tree search for generating conflict
- IDtension (Szilas, 2003): "narrative physics" -- system attempts to generate stories where characters violate their moral principles, creating internal conflict
- **Causal link threats** as conflict representation: in POCL, when step s3 threatens causal link between s1 and s2 (by undoing a condition s1 established for s2), this threat models narrative conflict
- Emile (Gratch, 2000) and EMA (Marsella & Gratch, 2009): compare plans of multiple agents to discover when one agent's plan threatens another's -- used for affective responses
- CPOCL (Ware et al., 2013): extends IPOCL with non-executed steps -- a step a character intended to take but failed due to conflict with another character's plans

### Discourse Generation (Section 3)

**Discourse as communicative action:**
- Discourse elements serve communicative goals (affecting reader's mental state)
- Grounded in speech act theory (Searle, 1969) and reader comprehension models (Zwaan & Radvansky, 1998)

**Key discourse systems:**
- **Suspenser** (Cheong & Young, to appear): selects discourse content to maximize suspense by finding plans where the protagonist's goals seem unlikely to be achieved; uses a planning algorithm as proxy for reader's comprehension process
- **Prevoyant** (Bae & Young, 2008): generates foreshadowing and flashback; uses generator + evaluator in iterative generate-and-test approach; identifies causal chains that support the goal, reorders them for temporal effect
- **Indexter** (Cardona-Rivera et al., 2012): maps the cognitive Event Index Situation Model (EISM) with five indexes (time, space, protagonist, causality, intentionality) to plan step annotations for predicting reader salience

**Visual discourse:**
- **Darshak** (Jhala & Young, 2010): plan-based cinematic discourse -- primitive actions = camera shots, hierarchical groupings = cinematic idioms; preconditions/effects express viewer beliefs about story world
- **Ember** (Cassell & Young, 2013): extends Darshak with shots that explain character deliberation, using plan data to reveal internal mental states

### Interactivity (Section 4)

**The Narrative Paradox** (Louchart & Aylett, 2003):
- Tension between system's ability to present well-structured plot and freedom of interaction it offers users
- Content needed for branching narrative grows with number of meaningful choices
- Two approaches: (1) believable autonomous agents, (2) well-formed plot planning

**Character Behavior Planning (Section 4.1):**
- Teatrix (Paiva et al., 2001): characters with predefined goals use planning to achieve desired world states
- Cavazza et al. (2002): HTN-based character planning in 3D environments; user intervenes by changing world state; characters replan
- Facade (Mateas & Stern, 2003a): reactive planning (ABL) within pre-scripted beats; user influences story progression
- FearNot! (Aylett et al., 2005): emotional model + partial order planner for each character; unplanned reactive behavior also

**Plot Planning (Section 4.2):**
- OPIATE (Fairclough, 2004): Propp's morphology as planning operators
- LOGTELL (Karlsson et al., 2006): genre-specific inference rules + plan library
- Barber & Kudenko (2007): dramatic dilemmas as planning goals

**Mediation (Section 4.2, Mimesis and extensions):**
- **Mimesis** (Riedl et al., 2003): mediator monitors user activity, responds to out-of-plan actions by either **intervening** (preventing the action) or **accommodating** (allowing it but replanning to maintain coherence)
- **Proactive mediation** (Harris & Young, 2009): plan recognition to anticipate user deviations
- **Bidirectional accommodation** (Robertson & Young, 2013): considers player's knowledge and history for broader accommodation
- **ASD** (Riedl et al., 2008): four-tiered accommodation with goal-substitution when original plan cannot be repaired
- **PAST** (Ramirez & Bulitko, 2012; 2013): combines ASD with PaSSAGE for player-adaptive storytelling

## Implementation Details

### POCL Plan Representation (for story coherence)
- Plan = partially ordered set of steps with causal links
- Causal link: `s1 --[condition]--> s2` means s1 establishes a condition required by s2's preconditions
- Threat: step s3 that could undo the condition, invalidating the causal link
- Resolution: order s3 before s1 or after s2 (promotion/demotion)

### IPOCL Extension (for character motivation)
- Each action annotated with which character(s) intend it
- Frame of commitment: subsequence of actions all devoted to a specific character goal, all performed by that character
- Planning algorithm tracks frames during search, ensuring no unmotivated actions

### CPOCL Extension (for conflict)
- Adds non-executed steps: actions a character intended but failed to take
- Non-executed step in a frame of commitment = the character tried but conflict prevented success
- Threatened causal links between characters' plans represent conflict

### Indexter (EISM-to-plan mapping)
- Five situation indexes mapped to plan annotations:
  - Time index -> temporal ordering of step execution
  - Space index -> location arguments of actions
  - Protagonist index -> character arguments
  - Causality index -> causal links (which step establishes which precondition)
  - Intentionality index -> IPOCL-style intentionality annotations

## Figures of Interest
- No numbered figures in this paper (survey article, no diagrams)

## Results Summary
This is a survey paper -- no experimental results. The contribution is the organizational taxonomy and the identification of which planning formalisms address which narrative problems.

## Limitations
- Written in 2013, predates neural/LLM approaches entirely
- All surveyed systems operate on small, hand-authored microworlds with limited action libraries
- No coverage of natural language generation -- all systems operate at the plot/action level
- Does not address evaluation metrics for narrative quality
- The P-SPACE completeness of planning (Bylander, 1991) limits scalability, though heuristics and HTNs partially mitigate this
- Narratological concepts like unreliable narrators, focalization, and salience are identified as not yet addressed by planning models

## Testable Properties
- A valid POCL plan must have no unresolved threats to causal links
- Every action in an IPOCL plan must be within a frame of commitment (i.e., intended by its performing character)
- In CPOCL, conflict is present iff there exists a threatened causal link between two different characters' frames of commitment
- Planning landmarks must be satisfiable at some point during plan execution
- A coherent story plan must have every non-initial step supported by at least one causal link from a prior step

## Relevance to Project
This paper provides the theoretical foundation for understanding *why* plan-based approaches work for narrative generation and *which planning formalism* is appropriate for *which narrative property*. For the metanovel project:

1. **Story/Discourse separation** maps directly to the plan-then-write architecture used by DOC, DOME, and other systems in the collection -- the plan is the "story" layer and the text generation is the "discourse" layer
2. **IPOCL's character motivation tracking** is the formal ancestor of character consistency mechanisms in modern systems (SCORE's item tracking, Park_2023's generative agents)
3. **The narrative paradox** is the same tension modern multi-agent systems face between following the outline and generating novel/interesting content
4. **Conflict as causal link threats** provides a formal model that could ground the ad-hoc conflict generation in modern LLM planning (Agents' Room, HAMLET)
5. **Suspenser and Prevoyant** are direct precursors to the suspense planning in Xie_2024_SuspensefulStoriesPlanning
6. **Planning landmarks** for arc enforcement prefigure the emotional arc constraints in Reagan_2016 and Wen_2025

## Open Questions
- [ ] How do IPOCL-style character motivation constraints translate to LLM prompt engineering? (Modern systems use character sheets but lack formal motivation tracking)
- [ ] Can CPOCL's conflict representation be implemented as a lightweight checker over LLM-generated outlines?
- [ ] How does the Indexter model of reader comprehension relate to modern narrative evaluation rubrics?
- [ ] Could planning landmarks be implemented as structural checkpoints in hierarchical outline expansion?

## Collection Cross-References

### Already in Collection
- **Riedl_2010_NarrativePlanning** — the IPOCL paper (Riedl & Young, 2010), the most extensively discussed system in this survey; provides the formal framework for balancing character goals and author goals
- **CardonaRivera_2012_Indexter** — the Indexter system (Cardona-Rivera et al., 2012) mapping cognitive EISM to plan representations; discussed in Section 3.1 of this survey
- **Meehan_1977_TALESPIN** — TALE-SPIN, the first narrative generation system to be driven by character goals (Meehan, 1977); discussed as the starting point of the character-vs-author-goals lineage
- **Szilas_2013_ComputationalDramaticTension** — IDtension system (Szilas, 2003) is reviewed in Section 2.3 on conflict; Szilas's "narrative physics" generates stories where characters violate moral principles
- **Siler_2022_OpenWorldNarrativeGeneration** — builds on plan-based interactive narrative traditions surveyed here

### Cited By (in Collection)
- **Szilas_2013_ComputationalDramaticTension** — cites this survey in the context of plan-based narrative generation
- **Kumaran_2024_NarrativeGenie** — cites this survey for plan-based narrative generation foundations
- **Wang_2024_StoryVerse** — cites this survey for planning-based interactive narrative generation

### New Leads (Not Yet in Collection)
- Ware, S. G., Young, R. M., Harrison, B., & Roberts, D. L. (2013) — CPOCL: formal model of narrative conflict as threatened causal links between characters' frames of commitment
- Cheong, Y.-G., & Young, R. M. — Suspenser: discourse planning for suspense using planning algorithms as reader comprehension proxies
- Porteous, J., Cavazza, M., & Charles, F. (2010a) — Planning landmarks for enforcing narrative arc constraints (rising action, climax, falling action)

### Conceptual Links (not citation-based)

**Narrative structure and planning:**
- **Yao_2019_PlanAndWrite** — the foundational plan-then-write paradigm that all modern hierarchical story generation builds on is a direct descendant of the story/discourse separation formalized in this survey; Yao's "storyline" (keyword sequence) is a minimal version of the POCL plan structure
- **Yang_2023_DOC** — DOC's hierarchical outline expansion with character/setting tracking is the LLM-era realization of the hierarchical planning + character consistency approach this survey describes; DOC's three-level outline tree parallels the HTN decomposition discussed in Section 1.1
- **Wang_2024_DOME** — DOME's dynamic hierarchical outline with temporal knowledge graph memory directly addresses the story coherence problem (Section 2.1) and the dynamic replanning discussed in the interactivity section
- **Lyu_2024_FACTTRACK** — FACTTRACK's pre-fact/post-fact decomposition with validity intervals is a direct modern implementation of the preconditions/effects formalism for tracking world state consistency, addressing the coherence problem from Section 2.1
- **Chen_2025_HAMLET** — HAMLET's backward planning technique and hierarchical narrative structure (topics to acts to scenes to points to beats) directly implements the HTN-style hierarchical planning discussed in Section 1.1

**Conflict and suspense:**
- **Xie_2024_SuspensefulStoriesPlanning** — directly implements the suspense generation principles from Suspenser (Section 3.1) using LLM prompting; the adversarial failure generation maps to the CPOCL concept of threatened plans
- **Wu_2025_ImmersionAgencyInteractiveDrama** — addresses the narrative paradox (Section 4) in LLM-based interactive drama, with the Director-Actor architecture paralleling the mediator pattern from Mimesis (Section 4.2)
- **Wilmot_2020_SuspenseUncertaintyReduction** — formalizes suspense as uncertainty reduction, providing a complementary theoretical grounding to the plan-based suspense model in Suspenser

**Character autonomy vs. authorial control:**
- **Han_2024_IBSEN** — the director-actor framework with objective-based plot control directly addresses the narrative paradox; the director = author's plan, actors = character agents with autonomous behavior
- **Park_2023_GenerativeAgents** — generative agents with memory streams and hierarchical planning are the modern realization of the autonomous character agents discussed in Section 4.1 (Teatrix, FearNot!)
- **Wang_2024_StoryVerse** — abstract acts mediating between authorial intent and character simulation directly addresses the character-vs-author tension from Section 2.2

**Reader comprehension models:**
- **Reagan_2016_EmotionalArcsStories** — the six emotional arc shapes provide empirical data for the planning landmarks concept (Section 2.1, Porteous et al. 2010a), showing which arc trajectories readers find most engaging
- **Lehnert_1981_PlotUnits** — plot units provide an alternative narrative representation to plan-based approaches, with affect states rather than causal links as the organizing principle

## Related Work Worth Reading
- Riedl, M. O., & Young, R. M. (2010). Narrative planning: balancing plot and character. JAIR 39, 217-268. [IPOCL -- the core formalism for balancing character/author goals]
- Ware, S. G., Young, R. M., Harrison, B., & Roberts, D. L. (2013). A computational model of narrative conflict at the fabula level. [CPOCL -- formal conflict representation]
- Cheong, Y.-G., & Young, R. M. (to appear). Suspenser: A story generation system for suspense. [Discourse planning for reader experience]
- Cardona-Rivera, R. E., et al. (2012). Indexter: A computational model of the event-indexing situation model for characterizing narratives. [Reader comprehension model mapped to plans]
- Porteous, J., Cavazza, M., & Charles, F. (2010a). Applying planning to interactive storytelling: Narrative control using state constraints. [Planning landmarks for arc control]
