# TALE-SPIN, An Interactive Program that Writes Stories

**Authors:** James R. Meehan
**Year:** 1977
**Venue:** IJCAI-5 (5th International Joint Conference on Artificial Intelligence)
**URL:** https://cs.uky.edu/~sgware/reading/papers/meehan1977tale.pdf

## One-Sentence Summary
TALE-SPIN is the first goal-driven story generator, producing Aesop-style fables by simulating characters with goals, plans, interpersonal relationships, and world knowledge, where narrative emerges from the problem-solving behavior of autonomous agents rather than from templates or grammars.

## Problem Addressed
Prior story generation systems used templates or grammar-based approaches. Meehan argues that storytelling is fundamentally a knowledge-intensive activity requiring models of physical space, interpersonal relationships, character traits, bodily needs, and problem-solving -- and that stories emerge naturally when characters pursue goals in a simulated world.

## Key Contributions
- First story generator driven by character goals and planning rather than story grammars
- Architecture with three active components: goal system, problem solver (producing subgoals and events), and inference/assertion mechanism (producing consequences)
- Knowledge representation spanning five domains: plans, relationships, personalities, physical space (maps), and stories (goal structures)
- Demonstration that "mis-spun tales" (bugs) are as instructive as successes -- missing knowledge produces recognizable narrative failures
- Interactive system where user sets initial conditions (setting, characters, relationships, moral) and the program generates a story

## Methodology

### System Architecture
TALE-SPIN is a top-down, goal-directed problem solver. Given a main character and a starting goal (drawn from "sigma-states": hunger, thirst, rest, sex), the system:

1. Creates a problem for the main character from the selected sigma-state
2. The character's goal triggers the problem solver
3. The problem solver produces subgoals (which become new goals) and actual events
4. An inference mechanism computes consequences of each event and asserts them
5. Some consequences are themselves goals, which re-enter the problem solver
6. The cycle continues until the goal stack is resolved

### Knowledge Domains

**Plans (Problem Domain)**
- Built on Roger Schank's Conceptual Dependency theory and Schank & Abelson's theory of plans
- Plans are "delta-acts" defined in terms of goalstate primitives
- Key delta-acts: DELTA-PROX (move Y near Z), DELTA-CONTROL (X controls Z), DELTA-KNOW (X knows information), TELL (communicate), PERSUADE (get someone to do something)
- Each delta-act has multiple "planboxes" -- techniques for achieving it, with pre- and post-conditions
- Algorithm decides order of planbox attempts; if one fails, tries another

**Planbox Structure (DELTA-PROX example):**
```
Planbox 1: X tries to move Y to Z
  preconditions:
    X is self-movable
    If X is different from Y, then DPROX(X, X, Y) and DO-GRASP(X, Y)
    DKNOW(X, where is Z?)
  act: DO-PTRANS(X, Y, loc(Z))
  postcondition:
    Is Y really at Z? (DKNOW could have been wrong)
  postact: If X is different from Y, then DO-NEG-GRASP(X, Y)
```

**Relationships**
- Characterized in terms of: competition, dominance, familiarity, affection, trust, deceit, indebtedness
- Used in two ways:
  1. As preconditions to planboxes (especially PERSUADE -- must be near someone, must consider personal relationship)
  2. As consequences to actions (ATRANSes produce affection changes, compliments affect vain characters differently)

**Personalities**
- Character traits: kindness, vanity, honesty, intelligence
- Used in "solo" environment (least dependent on other domains)
- Traits affect plan selection: dishonesty is a precondition to "steal" planbox in DELTA-CONTROL; insulting someone's intelligence changes affection
- Vain characters react more strongly to compliments

**Physical Space (Maps)**
- Hierarchical map system: maps contain submaps (e.g., California contains Southern California contains Irvine contains UCI)
- Two route-finding problems: inter-map (find lowest-level map containing both origin and destination) and intra-map (navigate within a map using adjacency)
- "Doors" connect adjacent maps; doors have two conceptual images (one per side), may be asymmetric (locked from outside only)
- "Blueprints" abstract map types (e.g., generic office building blueprint with floor subtypes)
- Maps constructed interactively with user during story creation

**Stories (Goal Structure)**
- Stories are narrations of rational events -- what it's about and how to tell it
- Story quality depends on degree of difficulty in solving the problem and nature of problem being solved
- "Trials and Tribulations" stories (hard problems, many subproblems) are more interesting than "Sweetness and Light" stories (easy solutions)

### Goal System
- Simple goal stack initially, with extensions needed:
  - Concurrent goals (X is subgoal of Y; X, Y, and Z are concurrent)
  - Goal subdivision (X subdivided into A, B, C with resource allocation)
  - Goal recognition: recognizing when a goal has been superseded or can be abandoned
  - Goal re-evaluation: recognizing when "mildly hungry" turns into "desperate for food" based on new information
  - Recovery: distinguishing achievement (non-recoverable, like time) from preservation (recoverable, like money)
- Pi-states: permanent goalstates for preservation; goal lists contain only achievement goals but inference maker considers preservation too
- Characters simulate consequences of favors before agreeing (if doing favor causes pain, sickness, loss of property -- refuse; if it increases happiness, wealth -- agree)

### English Generator
- Unique problem domain: no external knowledge sources, but uses other domains' information extensively
- Generator accesses memory to check if character has been to a location before (determines "returned to the cave" vs "went to the cave")
- Uses MAP system for route descriptions ("walked from his cave, down the mountain trail, across the valley, over the bridge, to the oak tree")
- No grammar per se -- uses meaning representations directly
- Translation done by hand for the paper's examples; all events produced by program

### Morals and Story Selection
- User chooses from a list of morals (e.g., "Never trust flatterers")
- Program determines initial setting to match moral
- Moral analysis: "Never do X" means if you do X, something bad will happen; "A flatters B" means A says something nice but insincere to B
- The moral-to-world-setup mapping establishes character traits and relationships that will naturally produce a story illustrating the moral

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Sigma-states | - | - | 4 types | hunger, thirst, rest, sex | Top-level character goals |
| Personality traits | - | - | 4 types | kindness, vanity, honesty, intelligence | Per-character attributes |
| Relationship dimensions | - | - | 7 types | competition, dominance, familiarity, affection, trust, deceit, indebtedness | Between character pairs |
| Map hierarchy | - | levels | variable | continent to room | Nested submaps |
| Planbox count per delta-act | - | - | variable | multiple | Ordered techniques for goal achievement |

## Implementation Details

### Data Structures
- **Goal stack** (per character): list of active goals with achievement/preservation distinction
- **Pi-states**: permanent goalstates for preservation goals
- **Memory/assertion store**: events and their consequences, used for narrative generation and inference
- **Maps**: hierarchical, with adjacency, doors (asymmetric), blueprints (type abstractions)
- **Planboxes**: ordered techniques per delta-act, each with preconditions, actions, postconditions

### Key Algorithms
1. **Goal resolution**: Pop goal from stack -> invoke problem solver -> produces subgoals (pushed to stack) and/or events -> inference mechanism computes consequences -> some consequences become new goals -> repeat
2. **Plan selection**: For each delta-act, try planboxes in order; each has preconditions to check; if precondition fails, may generate subgoal to satisfy it or try next planbox
3. **Route finding**: Find lowest common map -> solve inter-map (navigate map hierarchy) -> solve intra-map (use adjacency and doors within each map level)
4. **Inference/consequence chain**: Event asserted -> consequences computed -> consequences asserted -> some consequences are goals -> goals enter stack

### Mis-Spun Tales (Instructive Failures)
1. Missing knowledge about indirect answers (Joe asks Irving about honey; Irving says "there's a beehive in the oak tree" -- Joe walks to tree and eats beehive)
2. Missing "noticing" concept (characters don't notice things in their environment unless explicitly asked)
3. Drowning bug: character falls in river, can't call for help (being in water prevents speech); friend doesn't notice because no "noticing" mechanism
4. Gravity bug: adding gravity knowledge causes Henry Ant to fall in river because [having neither legs, wings, nor friends] he has no way to escape
5. Fox and Crow retelling goes wrong: crow's self-awareness of dominance prevents the intended flattery trick from working (crow refuses to give up cheese because he recognizes his position of power)
6. Infinite loop: asking/bargaining cycles when characters don't know something but keep trying the same approach

## Figures of Interest
- No numbered figures in this paper; all illustrations are inline story examples

## Results Summary
- Successfully generates Aesop-style fables ("The Fox and the Crow", "The Ant and the Dove", "Joe Bear and Jack Bear")
- Quality depends heavily on richness of knowledge base and user's initial setup choices
- "Trials and Tribulations" stories (high difficulty) are more interesting than "Sweetness and Light" stories (all characters cooperate easily)
- The "mis-spun tales" demonstrate that every knowledge gap produces a recognizable, specific narrative failure

## Limitations
- Simple goal stack inadequate for complex stories; needs concurrent goals, goal subdivision, recovery vs. achievement distinction
- English generator is rudimentary (no real grammar, hand-translated for paper)
- Knowledge engineering is the bottleneck: every new domain requires extensive manual encoding
- Physical space is "perhaps the easiest domain to model" -- social, emotional, planning domains are much harder
- Character personality traits have limited effect ("only mildly different from relationships")
- No procedures for personality trait achievement (unlike problem-solving procedures)
- Limited to short fable-length stories with animal characters
- No model of reader expectations or narrative structure beyond goal difficulty

## Testable Properties
- Every story event must be a consequence of some character's goal-directed action or the inference mechanism
- Characters must only act on knowledge they actually possess (DKNOW preconditions)
- Route descriptions must follow valid paths through the map hierarchy (no teleportation)
- Relationship changes must be triggered by specific events (ATRANS -> affection change)
- Personality traits must affect plan selection deterministically (dishonest character can access "steal" planbox; honest cannot)
- Planboxes must be tried in defined order; next planbox attempted only when current one fails
- Goal stack must not contain duplicate goals (lesson from story 6: "don't put a goal on the stack if it's already there")

## Relevance to Project
TALE-SPIN is the foundational ancestor of all goal-driven and agent-based story generation systems. Its core insight -- that narrative emerges from simulating autonomous characters pursuing goals through planning in a world with consequences -- is the direct precursor to modern multi-agent story generation architectures like Park_2023_GenerativeAgents, Han_2024_IBSEN, and Chen_2025_HAMLET. The specific knowledge domains (plans, relationships, personalities, physical space, goal structures) map directly onto the components needed in any character-driven narrative system. The "mis-spun tales" provide a taxonomy of knowledge gaps that still plague modern systems (characters acting on information they shouldn't have, missing inference about environment, infinite loops in goal pursuit). The moral-to-story-setup mechanism is an early form of theme-constrained generation (cf. Guan_2022_STORAL). The hierarchical map system prefigures modern world-state representations. For the metanovel project, TALE-SPIN establishes the theoretical foundation that story generation IS goal-directed agent simulation, not template filling.

## Open Questions
- [ ] How does Schank's Conceptual Dependency representation compare to modern LLM-based action representations?
- [ ] Could the planbox mechanism be reimplemented as LLM tool-use with structured precondition checking?
- [ ] The personality trait system is acknowledged as underdeveloped -- modern approaches (Park_2023) have much richer personality models
- [ ] How would the moral-to-setup mapping work for longer, more complex narratives?

## Related Work Worth Reading
- Meehan, J.R. (1976). "The Metanovel: Writing Stories by Computer." PhD dissertation, Yale University. (Full thesis with complete system details)
- Schank, R.C. (1975). "Conceptual Information Processing." (Foundation for TALE-SPIN's knowledge representation)
- Schank, R.C. and Abelson, R.P. (1975). "Scripts, plans, and knowledge." (Theory of plans used by TALE-SPIN)
- Wilensky, R. (1976). "Using plans to understand stories." (PAM system for story understanding, complementary to TALE-SPIN's generation)

## Collection Cross-References

### Already in Collection
- (none of TALE-SPIN's 8 references are in the collection)

### Cited By (in Collection)
- **Young_2013_PlansNarrativeGeneration** — places TALE-SPIN as the origin of character-driven narrative planning, tracing the evolution from TALE-SPIN (purely character-driven) through AUTHOR (purely author-driven) to IPOCL (balanced)
- **Riedl_2010_NarrativePlanning** — cites TALE-SPIN as foundational first story generator in the narrative planning lineage
- **Riedl_2016_ComputationalNarrativeIntelligence** — cites TALE-SPIN as a historical landmark in computational narrative
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — positions TALE-SPIN as a system focused on story generation but lacking discourse (how to present/order events), which their work addresses
- **Wang_2022_KnowledgeEnhancedStoryGen** — references TALE-SPIN in surveying knowledge-enhanced story generation approaches
- **Wang_2024_StoryVerse** — cites TALE-SPIN in context of character simulation for interactive storytelling

### New Leads (Not Yet in Collection)
- Meehan 1976 — "The Metanovel: Writing Stories by Computer" PhD dissertation, Yale — full system details for TALE-SPIN, essential primary source
- Schank 1975 — "Conceptual Information Processing" — foundational knowledge representation underlying TALE-SPIN
- Schank & Abelson 1975 — "Scripts, plans, and knowledge" — plan theory TALE-SPIN builds on
- Wilensky 1976 — "Using plans to understand stories" — PAM system, the understanding complement to TALE-SPIN's generation

### Conceptual Links (not citation-based)

**Character-as-autonomous-agent architecture (direct lineage):**
- **Park_2023_GenerativeAgents** — The most direct modern descendant of TALE-SPIN's core idea: autonomous agents with goals, memory, planning, and relationships producing emergent behavior. Park's memory stream + reflection + planning architecture is the LLM-era equivalent of TALE-SPIN's goal stack + inference mechanism + planbox system. TALE-SPIN's five knowledge domains (plans, relationships, personality, space, goals) map onto Park's agent components (planning, memory, reflection, profile). Strong conceptual link.
- **Han_2024_IBSEN** — Director-actor framework where actor agents maintain independent memory (profile, episodic, relationships) and make autonomous decisions, directly echoing TALE-SPIN's character autonomy with added authorial control via the director role
- **Chen_2025_HAMLET** — Autonomous AI actors with cognitive-theory-grounded decision-making (PAD module) parallel TALE-SPIN's personality-influenced plan selection; the offline/online split mirrors TALE-SPIN's distinction between world setup and simulation

**Planning-based story generation (the paradigm TALE-SPIN founded):**
- **Young_2013_PlansNarrativeGeneration** — Comprehensive survey placing TALE-SPIN as the origin point of the character-driven vs. author-driven tension in narrative planning, resolved by IPOCL/CPOCL
- **Riedl_2010_NarrativePlanning** — IPOCL directly addresses TALE-SPIN's limitation of having no authorial intent by introducing "frames of commitment" that ensure every character action is both plot-motivated and character-motivated
- **Wang_2024_ASPStoryGeneration** — Uses symbolic planning (ASP) for story outlines, a modern echo of TALE-SPIN's symbolic planning approach but decoupled from character simulation

**World state and consistency tracking (addressing TALE-SPIN's knowledge gaps):**
- **Lyu_2024_FACTTRACK** — Pre-fact/post-fact decomposition with validity intervals is a formalized version of what TALE-SPIN's inference mechanism attempted informally; directly addresses the class of "mis-spun tale" bugs where characters act on stale or incorrect world state
- **Yi_2025_SCORE** — Item state tracking addresses the same consistency problem TALE-SPIN's assertion mechanism was designed to solve, but with modern RAG instead of a symbolic knowledge base
- **Wang_2024_DOME** — Temporal knowledge graph memory module addresses TALE-SPIN's world-state tracking challenge at scale

**Theme-to-story generation (moral-driven generation):**
- **Guan_2022_STORAL** — Moral-to-story generation task directly parallels TALE-SPIN's moral-to-initial-conditions mechanism, but using retrieval-augmented neural methods instead of hand-coded moral analysis
