# Generating Narrative Variation in Interactive Fiction

**Authors:** Nick Montfort
**Year:** 2007
**Venue:** PhD Dissertation, University of Pennsylvania (Computer and Information Science)
**URL:** https://nickm.com/articles/Montfort__Generating_Narrative_Variation_in_Interactive_Fiction.pdf

## One-Sentence Summary
This dissertation provides a fully implemented computational architecture ("nn") that separates world simulation from narrative expression, enabling systematic variation of narration along Genette's five narratological categories (order, speed, frequency, mood, voice) in interactive fiction.

## Problem Addressed
Existing interactive fiction systems and story generation systems conflate world simulation with narrative expression -- they directly print text describing what happened rather than maintaining a formal separation between the simulated world model and the discourse/narration layer. This makes it impossible to systematically vary *how* events are told (perspective, tense, temporal ordering, level of detail) independently from *what* events occur.

## Key Contributions
- Formal computational model separating the IF Actual World (IFAW) from narrative expression, with per-character Focalizer Worlds enabling perspective-based narration
- Implementation of Genette's five narratological categories (Order, Speed, Frequency, Mood, Voice) as configurable parameters in a working IF system
- A Plan for Narrating (PFN) data structure that controls all narrative variation through a single configuration dictionary
- Reply Planner → Microplanner → Realizer three-stage narrator pipeline
- Formalization of Reichenbach's tense system (Event time E, Reference time R, Speech time S) with five computational rules (MAX, MIN, N, HOLD, FOLLOW) for generating grammatically correct tense
- Demonstration across three implemented IF works: "The Battle of Walcot Keep," "Cloak of Darkness," and "Adventure in Style"
- Taxonomy of primitive event types (IMPEL, CONFIGURE, SENSE, BRING-ABOUT) with special cases (BUNGLE, REFUSE, CONCLUDE)

## Methodology
The "nn" system is implemented in Python and consists of seven modules:
1. **Preparer** (tokenizer): Converts raw input to token lists
2. **Recognizer** (parser): Maps tokens to actions
3. **Joker**: Handles meta-commands (save, restore, quit)
4. **Clarifier**: Resolves ambiguous input
5. **Simulator**: Advances world state in the IFAW
6. **Narrator**: Generates natural language text from world state changes (the core contribution)
7. **Presenter**: Formats and delivers output

The Narrator itself has a three-stage pipeline:
- **Reply Planner**: Examines world state changes (spin) and discourse model, produces an ordered tree of Proposed Expressions (PEs) -- what to say and in what order
- **Microplanner**: Converts PEs to sentence-level specifications with tense, aspect, mood
- **Realizer**: Generates actual English text from sentence specifications

### World Model Architecture
- **IF Actual World (IFAW)**: The authoritative world state where simulation runs. Contains all existents (entities), their properties, and spatial relationships. Updated by the Simulator.
- **Focalizer Worlds**: Per-character partial copies of the IFAW, representing what each character knows/has perceived. Derived from IFAW through perception events (SENSE). Enable internal focalization (narrating only what a specific character knows).
- **COSMOS actor**: A special omniscient entity whose Focalizer World mirrors the IFAW exactly, enabling zero focalization (omniscient narration).
- **Discourse Model**: Tracks what has been expressed to the reader, enabling the narrator to avoid redundancy and make references.

### Existents, Events, and Actions
- **Existents**: Entities in the world (actors, items, rooms, doors, etc.) with properties (openable, lockable, wearable, etc.)
- **Events**: Primitive occurrences in the world
  - IMPEL: Physical force/movement
  - CONFIGURE: Change an object's state
  - SENSE: Perception (seeing, hearing, etc.)
  - BRING-ABOUT: Cause an event to happen
  - BUNGLE: Failed attempt
  - REFUSE: Deliberate non-action
  - CONCLUDE: Cognitive event (understanding, deciding)
- **Actions**: Intentional sequences of events by an actor

## Key Equations

### Reichenbach Tense System
Grammatical tense is computed from three time points:
- $E$ = Event time (when the narrated event occurred)
- $R$ = Reference time (narrative "now" or temporal anchor)
- $S$ = Speech time (when the narration is produced)

Five computational rules determine tense:
1. **MAX rule**: $R = \max(R, E)$ — Reference time advances to at least the event time
2. **MIN rule**: $R = \min(R, E)$ — Reference time retreats to at most the event time
3. **N rule**: $R = E$ — Reference time equals event time (simple narration)
4. **HOLD rule**: $R$ unchanged — Reference time stays fixed (for analepsis/prolepsis)
5. **FOLLOW rule**: $R = R_{\text{prev}} + 1$ — Reference time advances sequentially

Tense selection based on temporal relations:
- $E < R < S$ → Past perfect ("had done")
- $E = R < S$ → Simple past ("did")
- $E < R = S$ → Present perfect ("has done")
- $E = R = S$ → Simple present ("does")
- $S < E = R$ → Simple future ("will do")

## Parameters

| Name | Symbol | Values | Default | Notes |
|------|--------|--------|---------|-------|
| focalized | FC | character ID or COSMOS | FC (player character) | Who perceives events |
| commanded | CC | character ID or None | CC (player character) | Who receives commands |
| order | - | CHRONICLE, RETROGRADE | CHRONICLE | Temporal ordering of narration |
| speed | - | 0.0-1.0 float | 0.75 | Proportion of events narrated (1.0 = full detail) |
| frequency | - | (DEFAULT, SINGULATIVE), (DEFAULT, ITERATIVE), etc. | (DEFAULT, SINGULATIVE) | How often to narrate repeated events |
| time | - | SIMULTANEOUS, SUBSEQUENT, ANTERIOR | SIMULTANEOUS | Temporal relation of narration to events |
| explicit_I | - | 0 or 1 | 0 | Whether narrator uses "I" |
| implicit_I | - | 0 or 1 | 0 | Whether narrator is implied first-person |
| explicit_you | - | 0 or 1 | 0 | Whether narrative addresses "you" |
| implicit_you | - | 0 or 1 | 0 | Whether implied second-person |
| narrator | - | character ID or None | None | Who is telling the story |
| narratee | - | character ID, FC, or None | FC | Who is being told the story |
| window | - | CURRENT, ALL | CURRENT | What events are available for narration |
| progressive | - | True/False | False | Use progressive aspect |
| perfect | - | True/False | False | Use perfect aspect |
| time-words | - | True/False | True | Include temporal adverbs |
| indicate_known_directions | - | True/False | - | Show available exits |
| room_name_headings | - | True/False | - | Show room names |

## Implementation Details

### Plan for Narrating (PFN) Dictionary
The PFN is a Python dictionary that configures all narrative parameters. Example configurations from Appendix C:

**"Hesitant" style** — includes an output_filter (uh_filter) that randomly inserts hesitation markers ("uh", "um") with 1/6 probability:
```python
pfn = {
    'focalized': 'FC', 'commanded': 'CC',
    'order': 'CHRONICLE', 'speed': .75,
    'frequency': [('DEFAULT','SINGULATIVE')],
    'time': 'SIMULTANEOUS',
    'explicit_I': 0, 'implicit_I': 0,
    'explicit_you': 0, 'implicit_you': 0,
    'narrator': None, 'narratee': 'FC',
    'window': 'CURRENT', 'progressive': False,
    'perfect': False, 'time-words': True
}
output_filter = uh_filter()
```

**"Personal" style** — first-person narrator who is the focalizer:
```python
pfn = {
    'focalized': 'FC', 'commanded': 'CC',
    'order': 'CHRONICLE', 'speed': .75,
    'frequency': [('DEFAULT','SINGULATIVE')],
    'time': 'SIMULTANEOUS',
    'narrator': 'FC', 'narratee': None,
    'window': 'CURRENT', 'progressive': False,
    'perfect': False, 'time-words': True
}
```

**"Previous" style** — subsequent narration (past tense):
```python
pfn = {
    'focalized': 'FC', 'commanded': 'CC',
    'order': 'CHRONICLE', 'speed': .75,
    'frequency': [('DEFAULT','SINGULATIVE')],
    'time': 'SUBSEQUENT',
    'narrator': None, 'narratee': None,
    'window': 'CURRENT', 'progressive': False,
    'perfect': False, 'time-words': True
}
```

### Reply Planning Process
1. Simulator produces a "spin" — the set of world state changes from the current turn
2. Reply Planner examines spin + Focalizer World + Discourse Model
3. Builds an ordered tree of Proposed Expressions (PEs)
4. PEs are ordered according to the `order` parameter (chronicle, retrograde, etc.)
5. Speed parameter controls which PEs are included vs. elided (ellipsis)
6. Frequency parameter controls whether repeated events are re-narrated

### Genette's Five Categories as Implemented
1. **Order**: Chronicle (chronological), retrograde (reverse), analepsis (flashback), prolepsis (flash-forward), achrony (atemporal)
2. **Speed**: Float 0-1 controlling detail density. Four levels: ellipsis (0), summary (<1), scene (~1), stretch (>1), pause (description without event progression)
3. **Frequency**: Singulative (one telling per event), repetitive (multiple tellings of same event), iterative (one telling for repeated events)
4. **Mood**: Distance (degree of detail/directness) and perspective (who perceives — zero/internal/external focalization)
5. **Voice**: Time of narrating (simultaneous/subsequent/anterior), narrator identity, narratee identity, person (1st/2nd/3rd)

### Focalizer World Mechanics
- Each actor has a Focalizer World initialized as empty
- SENSE events copy information from IFAW to the actor's Focalizer World
- When focalized = character X, narrator can only reference what's in X's Focalizer World
- This naturally prevents omniscient narration when internal focalization is set
- Example: In Adventure, pirate knows where treasure is hidden but adventurer doesn't — focalizing on pirate reveals treasure location, focalizing on adventurer doesn't

## Figures of Interest
- **Fig 5.1 (page ~75)**: Architecture diagram showing seven modules (Preparer, Recognizer, Joker, Clarifier, Simulator, Narrator, Presenter) and their connections
- **Fig 5.2 (page ~83)**: Narrator pipeline diagram: Reply Planner → Microplanner → Realizer
- **Appendix C (pages 184-197)**: Complete Python configuration files for multiple narration styles (Hesitant, Personal, Previous, and others)

## Results Summary
The system successfully demonstrates:
- The same IF world ("Adventure" / Colossal Cave) narrated in radically different styles by changing only the PFN
- Perspective shifts between characters (pirate vs adventurer) revealing different information
- Tense variation (simultaneous present vs subsequent past)
- Speed variation (full detail vs summary)
- Voice variation (first person vs second person vs third person)
- Three complete IF works implemented as proof of concept

## Limitations
- The NLG (Natural Language Generation) component is relatively simple -- the Realizer produces basic English sentences, not literary prose
- The system is designed for interactive fiction specifically; adaptation to non-interactive long-form fiction would require significant architectural changes
- No formal evaluation with human readers/players is reported
- The world model is limited to IF-scale worlds (rooms, objects, simple physics) rather than the complex social/psychological worlds of literary fiction
- Frequency variation (iterative narration) is partially implemented
- Output filters (like the hesitant style) are ad-hoc rather than principled

## Testable Properties
- Focalizer World for character X must be a subset of IFAW at all times: $FW_X \subseteq IFAW$
- COSMOS Focalizer World must equal IFAW: $FW_{COSMOS} = IFAW$
- Setting order=CHRONICLE must produce events in non-decreasing temporal order
- Setting order=RETROGRADE must produce events in non-increasing temporal order
- Speed=0 must produce no event narration (ellipsis)
- Speed=1 must narrate all events
- Increasing speed must monotonically increase the number of events narrated
- Subsequent time must produce past tense; simultaneous time must produce present tense
- Internal focalization must never reveal information not in the focalized character's Focalizer World
- The Discourse Model must track all expressed PEs, preventing re-narration unless frequency=REPETITIVE

## Relevance to Project
This is the most thorough computational formalization of narratology in the collection. The key transferable concepts for story generation systems are:

1. **World/Discourse separation**: The IFAW/Narrator split maps directly to the planning/writing decomposition in modern multi-agent systems. The "world" is the outline/plan; the "narrator" is the writing agent.

2. **Focalizer Worlds as character knowledge models**: Each character's partial world knowledge can be maintained independently, enabling POV-consistent narration -- critical for novels with multiple viewpoint characters.

3. **PFN as narrative configuration**: The Plan for Narrating dictionary is essentially a "style sheet" for narration. A story generation system could have different PFN-like configurations for different chapters, scenes, or characters.

4. **Genette's categories as a design space**: Order, Speed, Frequency, Mood, and Voice provide a complete vocabulary for specifying narrative variation that could be used as parameters in a story generation system's planning phase.

5. **Reichenbach's tense system**: The five rules for computing grammatical tense from temporal relationships provide a principled approach to tense consistency, a common failure mode in LLM-generated fiction.

## Open Questions
- [ ] How would Focalizer Worlds scale to novel-length fiction with dozens of characters?
- [ ] Can the PFN concept be extended to control LLM-based narration rather than template-based NLG?
- [ ] How do the Speed and Frequency parameters interact with pacing in long-form narratives?
- [ ] Could the Reichenbach tense rules be used as a post-generation consistency checker?
- [ ] How does the IFAW/Narrator separation relate to DOME's temporal knowledge graph or SCORE's item state tracking?

## Related Work Worth Reading
- Genette, Gérard (1980) *Narrative Discourse: An Essay in Method* -- the foundational narratological framework formalized here
- Prince, Gerald (1982) *Narratology: The Form and Functioning of Narrative* -- alternate narratological framework
- Reichenbach, Hans (1947) *Elements of Symbolic Logic* -- original tense system
- Ryan, Marie-Laure (1991) *Possible Worlds, Artificial Intelligence, and Narrative Theory* -- possible worlds theory for narrative
- Young, R. Michael (2007) "Story and discourse: A bipartite model of narrative generation in virtual worlds" -- closest parallel work
- Szilas, Nicolas (2001) "A new approach to interactive drama" -- intelligent virtual narrator
- Reiter, Ehud and Robert Dale (2000) *Building Natural Language Generation Systems* -- NLG pipeline reference
