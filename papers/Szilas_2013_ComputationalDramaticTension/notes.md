# Towards a Computational Model of Dramatic Tension

**Authors:** Nicolas Szilas and Urs Richle
**Year:** 2013
**Venue:** Workshop on Computational Models of Narrative (CMN 2013), OASIcs
**DOI:** 10.4230/OASIcs.CMN.2013.257

## One-Sentence Summary
Proposes a computational model of narrative based on structuralist deep structures (goals, tasks, obstacles, side-effects) with a paradox-based formalization of dramatic tension that tracks trajectory through a 2D "paradox space" to select narratively interesting actions and manage endings.

## Problem Addressed
Dramatic tension is widely recognized as central to narrative but poorly formalized -- existing computational models of narrative lack a mechanism for measuring and managing tension. The Freytag dramatic curve (ascending/descending tension) describes what tension does but not what causes it. This paper attempts to ground tension in the structural concept of narrative paradox.

## Key Contributions
- A hierarchical, modular structural model of narrative using four node types (goals, tasks, obstacles, side-effects) and five relation types (reaching, attachment, sub-goaling, inhibiting, needing)
- Formalization of dramatic tension as arising from narrative paradox (the logical impossibility of simultaneously satisfying contradictory goals)
- A "paradox space" -- a 2D coordinate system where each action is positioned relative to two contradictory goals -- with tension increasing when the trajectory crosses axes (switches between goal orientations)
- A tension decay mechanism (tension decreases over time without axis-crossing actions)
- A four-quadrant ending classification based on success/failure of each goal in the paradox
- An Action Generator + Narrative Sequencer architecture for producing and selecting narratively relevant actions

## Methodology
The model is theoretical/architectural, illustrated with a full worked example (interactive drama for teenagers coping with a parent's traumatic brain injury). No quantitative evaluation -- the paper presents the formalism and demonstrates it on one scenario.

## Core Structural Model

### Four Node Types
1. **Goals** - States a character may wish to reach; have an *actor* and an *achievement value* (0 to 1, continuous)
2. **Tasks** - Concrete actions to reach a goal; succeed or fail; connected to goals via reaching relations
3. **Obstacles** - Events attached to tasks that may hinder goal-reaching; have a *chance* parameter (probability of triggering, 0 to 1, default 1); free obstacles are triggered by the narrative engine
4. **Side-effects** - Events attached to tasks that trigger when tasks are performed (unlike obstacles, they don't prevent goal-reaching); represent involuntary consequences

### Five Relation Types
1. **Reaching** - Connects task to goal; carries *achievement increment* value
2. **Attachment** - Connects obstacle or side-effect to the task that triggers it
3. **Sub-goaling** - Connects obstacle to a goal; obstacle triggers activation of the sub-goal; has *achievement threshold*
4. **Inhibiting** - Connects goal to obstacle/side-effect; sets chance to 0 if source goal (the *inhibiting goal*) is reached; has *inhibiting factor* (0 to 1); also modulated by achievement value of inhibiting goal. Symmetrically, an *exciting relation* exists.
5. **Needing** - Connects side-effect to a goal (different from the goal reached by the task); when side-effect triggers, activates the target goal; has *decrement* value that diminishes target goal achievement

### Hierarchy via Task Modules
- A *task module* groups tasks, goals, obstacles, side-effects into a sub-unit
- Single task inside can connect to external goal via reaching link
- Internal side-effects can fire external reaching links
- Internal elements can be modulated by external goals via inhibiting/exciting relations
- Only two hierarchy levels considered in this paper

### Abstract vs Active Structure
- **Abstract structure** = author-defined graph of nodes and relations (no characters, no specific narrative)
- **Active structure** = instantiation with characters assigned to goals; elements must be *activated* before participating
- Activation algorithms manage transitions when relations fire

## Key Equations

The paper explicitly states that precise formulas for tension calculation are not provided ("needs further investigation and formalization"), but describes the key properties:

### Tension Calculation Properties
- Tension is initialized at 0
- When the trajectory in paradox space crosses an axis between two displayed actions, tension increases proportionally to the distance between the two successive actions in the paradox space
- Tension decays with time (if nothing happens or actions don't cross axes, tension decreases progressively)

### Paradox Space
Each action is positioned in a 2D space with axes corresponding to the two goals of the paradox:
- Positive on Goal A axis = action moves toward achieving Goal A
- Negative on Goal A axis = action moves away from Goal A
- Same for Goal B axis
- Crossing an axis = switching from progress toward one goal to progress toward the other = creates tension

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Achievement value | - | - | 0 | [0, 1] | How close a goal is to being reached |
| Achievement increment | - | - | varies | > 0 | Added to achievement value when task succeeds |
| Chance | - | probability | 1 | [0, 1] | Probability of obstacle/side-effect triggering |
| Inhibiting factor | - | - | varies | [0, 1] | 0 = no modulation, 1 = maximum modulation of chance |
| Achievement threshold | - | - | varies | [0, 1] | Sub-goal activates when obstacle's blocking exceeds this |
| Decrement | - | - | varies | > 0 | Amount target goal achievement is diminished by needing relation |

## Implementation Details

### Architecture (Figure 3)
1. **Abstract Structure** (author-defined graph)
2. **Activation Algorithms** produce **Active Structure** (with characters)
3. **Action Generator** produces **Possible Actions** using:
   - *Possibility rules* (what actions are logically valid given current state)
   - *Preference rules* (which actions to prioritize, can use planning/lookahead)
4. **Execution** selects and executes one action -> **Executed Action** added to story
5. **Visualization Engine** renders action for display

### Action Types (from the example)
- PERFORM(task) - character performs a task
- ASK_ADVICE(actor1, actor2, task) - ask advice about a task
- ASK_ADVICE2(actor1, actor2, task) - present two alternatives
- ENCOURAGE/DISSUADE(actor1, actor2, task) - influence with variants (_CSQ, _PREV, _CSQN)
- COMPARE(actor1, task1, task2) - compare two alternative tasks
- DELEGATE(actor1, actor2, goal) - delegate a goal to another character
- ACCEPT_DLG/REFUSE_DLG - accept/refuse delegation
- REGRET/CONFIRM_REGRET - express/confirm regret about a performed task

### Ending Management
- Four types of endings from the four quadrants of paradox space (Goal A success/fail x Goal B success/fail)
- Author writes ending *types* that classify into quadrants
- Each ending is a script with preconditions on user's actions and variant support
- Ending is triggered when tension reaches a certain level AND an ending's preconditions are met
- Happy endings require "creative thinking" to re-interpret/dissolve the paradox
- Sad endings: paradox remains, tension rises until main goal disappears (hero dies, renounces, etc.)

### Narrative Sequencer Strategy
- To increase tension: regularly choose actions that cross an axis in the paradox space
- Actions must be visualized differently according to desired tension level (e.g., higher emotional valence for higher tension, if the medium supports it)

## Figures of Interest
- **Fig 1 (page 6/262):** Legend and example of abstract structure graphical notation
- **Fig 2 (page 7/263):** Hierarchical task module example with two goals (Aladdin scenario)
- **Fig 3 (page 8/264):** Causal chain from abstract structure -> active structure -> action generator -> execution -> visualization
- **Fig 4 (page 10/266):** The paradox space with a sample trajectory showing numbered action positions
- **Fig 5 (page 13/269):** Full abstract structure for the TBI teenager scenario
- **Fig 6 (page 14-15/270-271):** Script for ending 2, showing template-based text generation
- **Fig 7 (page 16/273):** Tentative trajectory through paradox space for the 14-action example story

## Results Summary
No quantitative evaluation. The paper is a theoretical formalism demonstrated on a single interactive narrative scenario. The conclusion notes that many components "need to be more formally described" including: precise paradox space positioning, tension assessment formula, action selection mechanism, and ending specification/management.

## Limitations
- No formal specification of how actions are positioned in paradox space (acknowledged)
- No formula for tension calculation (acknowledged -- only properties described)
- Only two hierarchy levels considered
- No variables in abstract structures (cannot represent "a character steals an object" generically)
- Only one paradox per story (future work: multiple paradoxes, one per main character)
- Example is "relatively simple" and acknowledged as a "toy" example
- No evaluation beyond the walkthrough
- Designed for interactive drama (user is a character) -- not directly for non-interactive fiction

## Testable Properties
- Tension must be initialized at 0
- Tension must increase when trajectory crosses an axis in paradox space
- Tension must decay over time when no axis-crossing actions occur
- Achievement value must remain in [0, 1]
- Chance must remain in [0, 1]
- Inhibiting factor must remain in [0, 1]
- A structure with no circularity/paradox (no contradictory goals) should produce no dramatic tension
- Endings must fall into exactly one of four quadrants based on success/failure of the two paradox goals
- An obstacle with chance=0 should never trigger
- An inhibiting relation with factor=1 should fully suppress the target obstacle/side-effect's chance when the inhibiting goal is achieved

## Relevance to Project
The paradox-based model of dramatic tension is a novel theoretical contribution that could inform tension management in story generation. Key applicable concepts:
- **Narrative paradox as structural foundation**: The idea that good stories require contradictory goals that create an unsolvable tension is a powerful authoring constraint for story planning systems
- **Paradox space for tension tracking**: The 2D trajectory concept could be implemented as a tension evaluation metric -- measuring how often the narrative switches between favoring contradictory goals
- **Ending classification via paradox quadrants**: A principled way to categorize and select endings based on the resolution (or non-resolution) of the core paradox
- **Goal-task-obstacle-side-effect ontology**: The structural node types and relations provide a formal vocabulary for narrative planning that is more specific than generic "event" representations

However, the model is designed for interactive drama (with a user/player character), not generative fiction. Adapting it to non-interactive story generation would require the Narrative Sequencer to operate autonomously rather than responding to user choices.

## Open Questions
- [ ] How exactly should actions be positioned in the paradox space? The paper explicitly leaves this unformalized.
- [ ] What is the precise tension calculation formula? Only qualitative properties are given.
- [ ] Can the paradox model handle stories with more than two contradictory goals?
- [ ] How does this relate to Reagan et al.'s six emotional arcs? The paradox trajectory could potentially be mapped to emotional arc shapes.
- [ ] Could the goal-task-obstacle ontology be used as a planning representation alongside LLM-based generation?

## Related Work Worth Reading
- Nichols [28] - *Ideology and the Image* - source of the narrative paradox concept
- Bremond [7] - *Logique du recit* - structural narratology foundation
- Sgouros [31] - Dynamic generation and resolution of interactive plots (1999)
- Barber & Kudenko [4] - Dynamic generation of dilemma-based interactive narratives (AIIDE 2007)
- Cheong & Young [11] - Narrative generation for suspense: modeling and evaluation (ICIDS 2008)
- Souriau [32] - *Les deux cent mille situations dramatiques* (1950) - dramaturgical situations catalog
- Szilas [35,36,37] - Author's prior work on computational narrative models and IDtension system

## Collection Cross-References

### Already in Collection
- (none of the key citations are in the collection)

### New Leads (Not Yet in Collection)
- Ware et al. (2012) — "Four quantitative metrics describing narrative conflict" (ICIDS 2012) — quantitative approach to conflict measurement that could complement the paradox-based tension model
- Cheong & Young (2008) — "Narrative generation for suspense: Modeling and evaluation" (ICIDS 2008) — computational suspense model from the planning tradition, directly comparable
- Sgouros (1999) — "Dynamic generation, management and resolution of interactive plots" — early formal approach to dynamic plot management

### Cited By (in Collection)
- **ONeill_2014_Dramatis** — directly compares paradox-based tension (Szilas) with escape-plan-cost-based suspense (O'Neill), noting both formalize narrative affect as arising from story structure rather than event-level annotation
- **Young_2013_PlansNarrativeGeneration** — references IDtension (Szilas 2003) as an example of "narrative physics" where characters are driven to violate moral principles
- **CardonaRivera_2012_Indexter** — cites Szilas 2003 (IDtension) and Szilas 2010 (requirements for computational narrative models) in context of interactive narrative systems
- **Lima_2024_MultigenreStoryComposition** — references Szilas indirectly through Ryan's interactive storytelling work

### Conceptual Links (not citation-based)
**Tension/suspense formalization:**
- **ONeill_2014_Dramatis** — (Strong) Both formalize narrative tension/suspense computationally from structural properties. Szilas uses paradox space trajectories between contradictory goals; O'Neill uses planning-based escape plan costs. Complementary formalizations of the same intuition.
- **Wilmot_2020_SuspenseUncertaintyReduction** — (Strong) Provides a neural/computational method for measuring sentence-level suspense via uncertainty reduction over story representations. Could serve as the empirical measurement layer for Szilas's theoretical paradox-space tension model.
- **Xie_2024_SuspensefulStoriesPlanning** — (Strong) Operationalizes suspense theory for LLM story generation via action-failure-reason cycles. The "declining probability of positive outcomes" is an LLM-approximated version of the structural tension Szilas formalizes. Szilas provides the theory; Xie provides the LLM implementation pattern.

**Emotional arcs and narrative structure:**
- **Reagan_2016_EmotionalArcsStories** — (Strong) Reagan's six emotional arc shapes are macro-level sentiment trajectories; Szilas's paradox space trajectory is a micro-level structural mechanism that could *generate* specific arc shapes. The paradox space axis-crossings could be the structural cause of the rise/fall patterns Reagan observes empirically.
- **Tian_2024_LLMHumanLevelNarratives** — (Moderate) Documents that LLM stories have flat arousal curves and compressed turning points. Szilas's paradox-based tension model explains *why*: without contradictory goals creating axis-crossings, no structural tension can arise.
- **Wen_2025_EmotionalArcGameLevelGeneration** — (Moderate) Uses Reagan's arcs as structural backbones for game narratives. Szilas's paradox model could provide a structural mechanism for *generating* those arcs rather than imposing them externally.

**Narrative planning and structure:**
- **Huot_2025_AgentsRoomNarrativeGeneration** — (Moderate) Agents' Room decomposes narrative into conflict/character/setting/plot planning agents. Szilas's goal-task-obstacle-side-effect ontology could formalize the "conflict" agent's representation.
- **Pei_2024_SWAG** — (Moderate) SWAG's discrete action vocabulary (30 narrative actions) is conceptually similar to Szilas's action types (PERFORM, ASK_ADVICE, ENCOURAGE, etc.) -- both frame story generation as action selection from a defined vocabulary.
