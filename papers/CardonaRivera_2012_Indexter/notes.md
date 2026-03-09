# Implementation Notes: Indexter

## Paper
Cardona-Rivera, R.E., Cassell, B.A., Ware, S.G., Young, R.M. (2012). "Indexter: A Computational Model of the Event-Indexing Situation Model for Characterizing Narratives." Workshop on Computational Models of Narrative, AAAI Fall Symposium.

## Core Concept

Indexter is a computational implementation of Zwaan's Event-Indexing Situation Model (EISM) that computes **event salience** in narratives by tracking five situational dimensions across events. It builds on top of IPOCL plan representations to characterize how salient each event is in a reader's mental model.

## The Five Situation Model Dimensions

The EISM tracks five indices for every event in a narrative:

1. **Time index** - the time frame in which the event occurs
2. **Space index** - the space in which the event takes place
3. **Protagonist index** - whether or not the event involves the protagonist
4. **Causal index** - the event's causal status with regards to subsequent events
5. **Intentionality index** - the event's relatedness to the intentions of a character

## How the EISM Works (Reader Simulation)

When an event is perceived, a **situation model** is built to identify what situation model indices are shared with respect to all previously perceived events. All previously perceived events represent **Ericsson and Kintsch's idea of Long-Term Working Memory (LTWM)**.

The EISM maintains relevance cues via a **memory hash map**:
- Keys = unique situation model indices (set of values across the five dimensions)
- Values = list of events sharing that particular situation model index set

### Matching Process
1. When a new event arrives, check if there is overlap between the incoming event's indices and the most recently foregrounded events' indices
2. If overlap exists: the new event is **foregrounded** (the situation model values have been encountered before); the corresponding values are updated in memory
3. If no overlap (lookup is **unsuccessful**): a new situation model is created, a new key is created with the new indices, and the key is mapped to the current event in memory

### Salience Prediction
- The EISM predicts that events sharing more indices with the currently-perceived event will be **more salient** in memory than events sharing fewer indices
- Events dealing with the **protagonist** are more likely to be salient than events that do not deal with the protagonist

## Salience Calculation Formula

Salience of event `e_v` with respect to a currently-perceived event `e_c`:

```
salience(e_v, e_c) = w_t * o_t + w_s * o_s + w_p * o_p + w_ca * o_ca + w_in * o_in
```

Where:
- `e_v` = event being evaluated for salience
- `e_c` = the event currently being perceived
- `t` = time index, `s` = space index, `p` = protagonist index, `ca` = causal index, `in` = intentionality index
- `o_x` = overlap on that index (1 if shared, 0 if not)
- `w_x` = weight coefficient for each index

### Weight Constraints
- All coefficients are restricted to sum to 1: `w_t + w_s + w_p + w_ca + w_in = 1`
- Default (straightforward): equal weights `w = 0.2` for each index
- Future work: empirically determine optimal weights

### Formula with Equal Weights (w = 0.2)

```
salience(e_v, e_c) = 0.2 * o_t + 0.2 * o_s + 0.2 * o_p + 0.2 * o_ca + 0.2 * o_in
```

Salience is a value between 0 and 1, where:
- 0 = no situational overlap (completely non-salient)
- 1 = maximum situational overlap (maximally salient)

### All-Steps Salience
The salience of all steps relative to event `e_n` is calculated by summing individual salience values across all events.

## IPOCL Plan Representation

Indexter operates on **IPOCL plans** (Intent-driven Partial Order Causal Link plans), which provide:

### Key Definitions
- **Definition 3 (State)**: A state is a single function/ground predicate literal or a conjunction of literals describing what is true and false in a story world. The initial state completely describes the world before the plot.
- **Definition 4 (Planning Problem)**: The initial and goal states together make up the planning problem to which a partial IPOCL plan is the solution.
- **Definition 5 (Operator)**: A template for an action. It is a three-tuple `(P, E, A)` where P is a set of preconditions (literals that must be true before execution), E is a set of effects (literals made true by execution), and A is a set of characters which must consent to the execution.
- **Definition 7 (Step)**: A step is a three-tuple `(P, E, A)` -- a grounded operator instance.
- **Definition 12 (Plan)**: A plan is a five-tuple `(S, B, O, L, I)` where S is a set of steps, B is a set of variable bindings, O is a set of orderings, L is a set of causal links, and I is a set of frames of commitment.

### Frames of Commitment
A **frame of commitment** is a five-tuple `(S, P, n, s_0, s_f)` where S is a subset of steps in some plan, n is a character, s_0 is some goal of character n, and s_f is a final step which has effect s_0. The steps in S are all the things which character n takes in order to achieve some goal.

## How Indexter Computes Each Dimension

### 3.1 Time
- Time is implicitly represented in the current IPOCL model
- Steps are modeled as executing instantaneously
- IPOCL's temporal representation provides a partial ordering over all of a plan's steps' times of occurrence
- Each step operator in an IPOCL plan domain contains a **distinguished variable called the time**
- Each step's time frame variable must be bound to one of a list of **constants that refer to time frames** in the given narrative
- These constants are enumerated in a planning problem's initial state description

### 3.2 Space
- Each step operator in an IPOCL plan domain contains a **distinguished variable called the location**
- Each step's location variable must be bound to one of a list of **constants that refer to locations** in the given narrative
- Constants enumerated as part of a planning problem's initial state description

### 3.3 Protagonist
- In the EISM model, the protagonist is a single designated character that fulfills the role for an entire story
- The protagonist index requires an IPOCL initial state description contain an entry **designating a single character as the protagonist**
- For any given step in a plan, the protagonist index captures whether or not events involve a story's protagonist
- The IPOCL plan representation already contains elements that can be used to characterize the protagonist index of each step

### 3.4 Causation
The causation index captures whether or not events have a causal relation. The IPOCL plan representation contains several elements that can be used to represent the causation index. Three causal relation types are represented:

1. **Enablement**: A causal relation involving events which are necessary but not sufficient to cause other events. An IPOCL causal link `s_i -> s_j` represents an enablement causal relation.

2. **Motivation and Psychological Causation**: Causal relations that are similar in that both purposefully effect a change in the world, with the difference that motivation is goal-directed whereas psychological causation is not. A motivating step is a step that causes an actor to adopt a goal. All effects of steps taken in service of the goal that do not establish a causal link to any other step are said to be **psychologically caused** by the action that establishes the effects. All effects that are made true by the final step (that achieves the effects that define the goal) which are not part of the goal condition are said to be **psychologically caused** by the final step.

3. **Physical Causation**: Causal relations contextualized by a specific goal state and an actor that intends to achieve it. Informally, these can be thought of as unwanted/unplanned side-effects of actions taken in service of a goal.

### 3.5 Intention
- The intention index characterizes the role that an event plays in a character's plan to achieve a single goal
- The IPOCL plan representation currently contains elements that can represent the intention index through the IPOCL **frame of commitment** structure
- A frame of commitment describes the steps an actor takes to achieve a specific, designated goal condition
- Steps share an intention index just when they are part of the same IPOCL frame of commitment

## Worked Example: The Knight's Quest

A dragon flies to a castle (`e_1`), steals the treasure in the castle (`e_2`), and flies off to a cave (`e_3`). A couple of hours later the knight smiths a sword at the castle (`e_4`) to prepare for his quest. The following day, the knight travels to the cave (`e_5`), slays the dragon (`e_6`), reclaims the treasure (`e_7`), and returns to the castle (`e_8`).

Protagonist = Knight

Example salience calculation for step `e_6` (slay Knight Dragon):
- `e_6` shares time, space, causation, and intention indices with `e_5` (walk Knight Cave)
- `salience(e_6, e_5) = (0.2 * 1) + (0.2 * 1) + (0.2 * 0) + (0.2 * 1) + (0.2 * 1) = 0.8`
- Missing overlap only on protagonist index in this specific pair (both involve protagonist, so actually protagonist overlap is present too)

For comparison, `e_1` (fly Dragon Castle) shares time and space with `e_6` but not protagonist, causation, or intention:
- `salience(e_1, e_6) = (0.2 * 0) + (0.2 * 0) + (0.2 * 0) + (0.2 * 0) + (0.2 * 1) = 0.2` (only causal link overlap)

## Potential Applications (Section 5)

### 5.1 Fable Planning
- Using EISM information, an AI planner could construct the story in a way that produces a plan according to the expected salience of events
- A planner could manipulate a person's feeling of suspense (Cheong and Young, 2006) or surprise (Bae and Young, 2008)
- Could use an AI planner to **dynamically construct a story that manipulates salience online**, in order to actively affect a reader's inference-making process

### 5.2 Cinematic Discourse Planning
- Most work in cinematic generation reasons about low-level frame-by-frame placement of cameras
- Cinematographers either explicitly or implicitly frame shot sequences to manipulate the mental state of the viewer
- A planning system which reasons about high level narrative goals could provide discourse specifically to bring certain information into focus

### 5.3 Manipulation of Focus
- A character may deliberate on a course of action and decide to change his or her plan -- events salient to the reader would help predict what the character is "thinking"
- A writer/discourse planner would be able to reason directly about the effects on the viewer's mental state

## Limitations (Section 6)

1. **Single protagonist only** -- the current EISM treats salience for elements other than events (characters beyond protagonist)
2. **Space is coarsely represented** -- does not capture types of spatial relationships (e.g., rooms within buildings, spaces within spaces, movable spaces)
3. **Moderate situational relations** -- two events either connected in an index or not (binary); does not represent the spatial continuum or "moderate" causal relationships
4. **No non-dichotomous indexing** -- the current EISM uses binary (Zwaan et al., 1995a) for indices; two events are either connected or not
5. **Equal weighting** -- does not yet have empirically validated weights for the five indices

## Key Theoretical References

- **Zwaan et al., 1995a/b**: Original Event-Indexing Situation Model
- **Zwaan and Radvansky, 1998**: Situation models in language comprehension and memory
- **Ericsson and Kintsch**: Long-Term Working Memory (LTWM) concept
- **IPOCL**: Riedl and Young, 2010 -- Intent-driven Partial Order Causal Link planning
- **Trabasso and Sperry, 1985**: Four types of causal relations between events

## Relevance to Story Generation

This paper provides a **cognitive-science-grounded model for computing what readers will find salient** in a narrative. For a story generation system, this means:

1. **Salience-aware planning**: An AI planner could use salience predictions to ensure important plot points are maximally salient (high overlap on multiple dimensions) while background events are appropriately less salient
2. **Consistency checking**: The five-dimension model provides a structured way to verify that events maintain appropriate continuity across time, space, protagonist, causality, and intentionality
3. **Reader model**: The EISM memory hash map provides a concrete computational model of what a reader "remembers" and finds relevant at any point in the narrative
4. **Suspense/surprise manipulation**: By controlling which dimensions overlap between consecutive events, a system can manipulate reader attention and expectations
5. **Complementary to FACTTRACK/SCORE**: While FACTTRACK tracks factual consistency and SCORE tracks item states, Indexter tracks *cognitive salience* -- what the reader's mental model foregrounds at each point

## Collection Cross-References

### Already in Collection
- [[Riedl_2010_NarrativePlanning]] — cited as foundation; Indexter builds directly on IPOCL plan representations to compute event salience
- [[Riedl_2016_ComputationalNarrativeIntelligence]] — broader survey by same research group covering narrative planning approaches
- [[Young_2013_PlansNarrativeGeneration]] — directly related work on plan-based narrative generation from the same lab
- [[Meehan_1977_TALESPIN]] — foundational story generation system cited in the planning tradition Indexter extends
- [[Szilas_2013_ComputationalDramaticTension]] — cited in Indexter's references; Szilas's IDtension system addresses similar narrative tension management

### New Leads (Not Yet in Collection)
- Zwaan et al. (1995a) — "The Construction of Situation Models in Narrative Comprehension" — the original Event-Indexing Situation Model, foundational cognitive science paper
- Cheong and Young (2006/2008) — "A Computational Model of Narrative Generation for Suspense" — computational suspense model using salience
- Bae and Young (2008) — "A Use of Flashback and Foreshadowing for Surprise" — discourse-level surprise manipulation

### Cited By (in Collection)
- [[Damiano_2022_NarrativeStructureSurvey]] — references Indexter in survey of computational narrative structure approaches
- [[ONeill_2014_Dramatis]] — references Indexter's event salience model
- [[Siler_2022_OpenWorldNarrativeGeneration]] — cites as related work on narrative planning
- [[Wang_2024_ASPStoryGeneration]] — references as prior narrative planning work
- [[Wang_2024_StoryVerse]] — references in narrative planning context
- [[Yang_2022_Re3]] — cites as prior narrative planning work

### Conceptual Links (not citation-based)
**Narrative consistency tracking:**
- [[Lyu_2024_FACTTRACK]] — FACTTRACK tracks factual consistency via pre-facts/post-facts with time intervals; Indexter tracks cognitive salience via five situational dimensions — complementary approaches to monitoring narrative state
- [[Yi_2025_SCORE]] — SCORE tracks item states for episodic consistency; Indexter tracks what readers foreground in working memory — different levels of the same consistency problem
- [[Wang_2024_DOME]] — DOME's temporal knowledge graph stores narrative context as quadruples; Indexter's five-dimension event indexing provides a reader-cognition-grounded alternative representation

**Suspense and reader experience:**
- [[Xie_2024_SuspensefulStoriesPlanning]] — operationalizes suspense as declining likelihood of positive outcomes; Indexter provides the cognitive mechanism (salience manipulation) that could implement such suspense control
- [[Wilmot_2020_SuspenseUncertaintyReduction]] — models suspense via uncertainty reduction; Indexter's salience scores could provide the reader-model grounding for predicting what information the reader foregrounds
