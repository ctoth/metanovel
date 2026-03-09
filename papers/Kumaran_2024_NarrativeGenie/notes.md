# NarrativeGenie: Generating Narrative Beats and Dynamic Storytelling with Large Language Models

**Authors:** Vikram Kumaran, Jonathan Rowe, James Lester
**Year:** 2024
**Venue:** AIIDE-2024 (Twentieth AAAI Conference on Artificial Intelligence and Interactive Digital Entertainment)
**DOI/URL:** 10.1609/aiide.v20i1.31868

## One-Sentence Summary
NarrativeGenie is a pipeline that converts a designer's short natural language narrative arc into a partially ordered event graph of narrative beats, then generates playable 3D Unity game episodes with NPC dialogues, gestures, and dynamic runtime narrative adaptation via an Adaptive Dialogue Manager.

## Problem Addressed
Creating interactive game narratives requires significant manual authoring and coding effort to translate scripts into playable game levels. Linear dialogue scenes lack player agency, while fully branching narratives are impractical to predefine. NarrativeGenie addresses the gap between high-level story intent and playable interactive narrative content by automating the translation of a designer's brief narrative arc into a partially ordered event graph that supports player-driven sequencing.

## Key Contributions
- Simplifies and automates creating a 3D virtual interactive narrative game from a natural language narrative arc (20-30 words)
- Generated interactive narrative balances player agency and narrative progression with limited out-of-order interaction
- Allows player exploration and player-initiated NPC/game element interactions to progress the narrative
- Adapts scenes dynamically to player choices during gameplay via Adaptive Dialogue Manager
- Validated through both human participant assessments (19 participants) and automated evaluations

## Methodology

The framework consists of five main components operating in a pipeline (Figure 1, page 2):

### 1. Narrative Beat Generator (page 3)
- Takes designer's narrative arc (20-30 word natural language description) as input
- Uses LLMs to match story details to available assets (locations, characters) in a library
- Generates a short story centered around the main protagonist's experiences through settings
- Each setting has 1-2 additional characters who are constant within their setting
- Distills the story into 5-10 partially ordered narrative beats
- Each beat is a structured Python object (Figure 2) with fields:
  - `ID`: integer identifier
  - `location`: setting name
  - `characters`: list of character names
  - `description`: narrative event description
  - `state_change`: what changes in the story world
  - `beliefs_intentions`: per-character beliefs/intentions dict
  - `next_ids`: list of possible next beat IDs
  - `prev_ids`: list of prerequisite beat IDs

### 2. Event Dependency Resolver (page 3)
- Analyzes narrative beats to determine necessary and sufficient conditions for each beat's completion
- Uses `next_ids` and `prev_ids` to construct a directed dependency graph
- Multiple parents: sufficiency condition is satisfied if ANY parent beat has completed
- Single parent: beat progresses when that parent completes
- Generates alternate NPC dialogues for out-of-order progression scenarios
- Produces a Python data structure tracking conditions and alternate dialogues per narrative event

### 3. Character and Prop Locator (pages 3-4)
- Validates NPC and prop positioning throughout the game environment
- Uses LLMs as zero-shot classifiers to map generated elements to asset library elements
- Manages character count per scene (always at least one character besides player)
- Aligns character count with available spawn points to prevent overcrowding
- Handles NPC movement: initial placement at spawn points, then adjusts based on player interactions and chronological event order
- Moves characters to available empty slots to prevent incoherent visual experience
- Records all operations (character mappings, location mappings, movements) in a Python data object

### 4. Scene Generator (page 4)
- Uses LLMs to generate scenes with dialogues, NPC gestures, and emotes
- Iteratively invokes for each narrative beat
- Maintains narrative coherence by including:
  - Overarching plot in LLM context
  - High-level summary of preceding and subsequent events
- Each scene built as a separate Ink script with dialogue flow
- Sets/modifies global variables recording game state as interactions are triggered
- Variables checked against criteria from Event Dependency Resolver

### 5. Playable Game Level Generator (pages 4-5)
- Realization of the StoryLoom architecture (Mott et al. 2019)
- Two key asset types:
  - **Game world assets**: location layout, characters, props (books, food, items)
  - **Narrative scripts**: scene scripts (dialogue graphs with conversation, narration, gestures, emotes, movement instructions) and beat sheets (spreadsheets mapping game interactions to trigger narrative beats)
- Extended Ink scripting language with ability to call custom Unity functions
- Entire game-level generation process is automated, no manual input beyond library selection

### 6. Adaptive Dialogue Manager (page 5, Figure 5)
- Extends NarrativeGenie for runtime dynamic narrative adaptation
- Integrated with game engine via REST interface
- When dynamic NPC interaction is indicated in Ink script:
  1. Game engine calls Dialogue Generation Service
  2. Sends detailed gameplay history log
  3. Service uses LLMs to craft context-aware prompt
  4. Generates appropriate NPC dialogues, gestures, emotes based on current game state
- Generation implemented asynchronously to maintain interactivity
- Incorporates both original story prompt and current game state as dual context
- Guides narrative forward in a manner aligned with designer goals

## Key Equations
No formal equations are presented. The framework is algorithmic/architectural rather than mathematical.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Narrative arc input length | 20-30 words | Designer's natural language description |
| Beats per episode | 5-10 | Partially ordered narrative events |
| Characters per setting | 1-2 (+ player) | Additional characters besides protagonist |
| Settings per episode | ~3 | Each with constant characters |
| Human study participants (NarrativeGenie) | 19 | Ages 25-53 |
| Human study participants (ADM) | 19 | Same participants, separate evaluation |
| Evaluation prompts (automated) | 10 | Each yielding 5 beat sets |
| Gameplay samples (ADM automated) | 30 | Mystery episode simulations |
| Likert scale | 1-7 | Used for both evaluations |
| Clues in mystery episode | up to 16 | Including deliberate red herrings |
| ROUGE-L same-prompt vs different-prompt | Significant (p<0.001) | Higher similarity within same prompt |
| Cosine distance input-to-generated | Significant (p<0.001) | Input more similar to own beats |

## Implementation Details
- **Game engine**: Unity 3D
- **Scripting language**: Ink (extended with Unity function calls)
- **Architecture**: StoryLoom (Mott et al. 2019)
- **Asset library**: Pre-built 3D character models and physical objects from artists/game designers
- **Dialogue format**: Text-based dialogue trees
- **LLM integration**: Via prompting (specific LLM not named -- likely GPT-series based on citation patterns)
- **Narrative beat output**: Structured Python objects (dict/JSON-like)
- **Adaptive Dialogue Manager**: REST API + Web Service API + asynchronous generation
- **State management**: Unity state variables in Ink script, checked against Event Dependency Resolver criteria
- **Character matching**: Zero-shot LLM classification to map generated characters/locations to asset library

## Figures of Interest
- **Fig 1 (page 2):** Complete NarrativeGenie architecture diagram showing all five components and their data flow from designer input through to Unity & StoryLoom output
- **Fig 2 (page 3):** Example narrative beat as structured Python object with all fields
- **Fig 3 (page 4):** NPC (Andrea) movement example showing character relocation across Beach, Diner, and Lab settings based on narrative progression
- **Fig 4 (page 5):** Screenshots from 3D Unity game episode generated by NarrativeGenie
- **Fig 5 (page 5):** Adaptive Dialogue Manager architecture with Dialogue Generation Service, asynchronous monitoring, and dynamic dialogue generation
- **Fig 7 (page 6):** ROUGE-L distribution comparison between same-input and different-input narrative beats
- **Fig 8 (page 7):** Cosine distance distribution between designer input and generated beat embeddings
- **Fig 9 (page 7):** Box plots of human evaluation scores across five metrics (Ease-of-Use, Creativity, Alignment, Believability, Satisfaction)
- **Fig 10 (page 7):** Three cosine distance distribution plots for ADM evaluation (hint vs relevant/irrelevant clues, hint vs known/undiscovered clues, summary vs known/unknown clues)
- **Fig 11 (page 8):** Box plots of ADM human evaluation scores (Engaging, Coherent, Believability, Satisfaction)

## Results Summary

### Automated Evaluation (NarrativeGenie)
- ROUGE-L scores for beats from same narrative arc are significantly higher than from different arcs (p<0.001), confirming intra-prompt consistency
- Same-prompt ROUGE-L SD (0.046) slightly greater than different-prompt SD (0.038), suggesting diversity within consistency
- Sentence-BERT cosine similarity: designer input embeddings significantly closer to corresponding generated beats than to unrelated beats (p<0.001)

### Human Evaluation (NarrativeGenie, N=19)
- Ease-of-Use: mean 5.42 (highest)
- Creativity: mean 4.63
- Alignment with intent: mean 4.58
- Believability: mean 4.58 (lowest, SD=1.465)
- Satisfaction: not explicitly stated but shown in figure
- Low Creativity scores attributed to monotony and shallow character interactions
- Low Alignment scores due to mismatches between open-ended prompts and story output
- Low Believability due to repetitive dialogue and visual-dialogue disconnect

### Automated Evaluation (Adaptive Dialogue Manager)
- Hint text significantly closer to "Relevant" clues than "Irrelevant" clues (p<0.001) via cosine distance
- Hint text significantly closer to "Relevant but undiscovered" clues than "Known" clues (p<0.001)
- Summary dialogues significantly closer to "Known" clues than other clues (p<0.001)

### Human Evaluation (Adaptive Dialogue Manager, N=19)
- Coherence: mean 6.53 (highest, SD=0.772)
- Engagement: mean 5.37
- Satisfaction: mean 5.53
- Believability: mean 5.42 (SD=1.465, highest variance)

## Limitations
- Small sample size (19 participants) limits statistical power at subgroup level
- Creativity rated poorly due to monotony and shallow character interactions
- Narrative criticized for repetitive and vague dialogue
- LLM generating scenes independently without complete dialogue history causes visual-dialogue disconnect
- Open-ended prompts may lead to misaligned narratives
- Believability variance high -- some participants found clues too obvious, game too predictable
- Some hints too obvious, making game feel too easy
- Framework limited to pre-built asset library (characters, locations, props)
- Specific LLM used not disclosed in paper

## Testable Properties
- Narrative beats from the same input prompt must have higher ROUGE-L similarity than beats from different prompts
- Cosine distance between designer input embedding and corresponding beat embeddings must be significantly lower than between input and unrelated beats
- Each generated narrative beat must contain all required fields: ID, location, characters, description, state_change, beliefs_intentions, next_ids, prev_ids
- The dependency graph constructed from next_ids/prev_ids must be a valid DAG (no cycles)
- Each scene must have at least one NPC character besides the player
- Character count per scene must not exceed available spawn points
- Adaptive Dialogue Manager hints must be semantically closer to relevant undiscovered clues than to already-known clues

## Relevance to Project
This paper is relevant to the metanovel project primarily for its **partially ordered event graph** representation of narrative beats and its **event dependency resolution** mechanism. The concept of generating a directed graph of narrative events with explicit dependency tracking (next_ids, prev_ids) and necessary/sufficient conditions for progression is directly applicable to:

1. **Narrative planning**: The beat structure (5-10 partially ordered events with dependencies) provides a concrete template for representing narrative plans as DAGs rather than linear sequences
2. **State tracking**: The structured beat format with state_change and beliefs_intentions per character provides a reusable pattern for tracking story world state during generation
3. **Dynamic adaptation**: The Adaptive Dialogue Manager pattern of incorporating both original story plan and current state as dual context for generation is applicable to any iterative story generation system
4. **Out-of-order handling**: The Event Dependency Resolver's approach to generating alternate content when events are encountered in non-standard order is relevant to branching narrative generation

However, the framework is heavily game-specific (Unity, 3D assets, Ink scripting, StoryLoom) and focused on short interactive episodes rather than long-form narrative text generation, limiting direct reuse.

## Open Questions
- [ ] What specific LLM(s) are used for generation? Paper does not disclose.
- [ ] How does performance scale with longer narrative arcs (beyond 20-30 words)?
- [ ] What is the quality ceiling for the partially ordered beat generation -- how complex can the dependency graphs get before coherence breaks down?
- [ ] How would the beat structure and dependency resolution adapt to novel-length narratives with hundreds of events?

## Related Work Worth Reading
- Mott et al. 2019 - StoryLoom architecture (the underlying game platform)
- Kumaran et al. 2023 - SceneCraft: Earlier work by same authors on automating scene generation in games
- Peng et al. 2024 - Player-Driven Emergence in LLM-Driven Game Narrative
- Ware et al. 2022 - Multiagent Narrative Experience Management as Story Graph Pruning
- Riedl and Bulitko 2013 - Interactive narrative: An intelligent systems approach
- Rashkin et al. 2020 - PlotMachines: Outline-Conditioned Generation with Dynamic Plot State Tracking

## Collection Cross-References

### Already in Collection
- **Han_2024_IBSEN** - Related director-actor framework for controllable interactive drama scripts with objective-driven plot control
- **Chen_2024_HoLLMwood** - Multi-agent screenwriting with Writer/Editor/Actor roles and iterative feedback-revision
- **Chen_2025_HAMLET** - Multi-agent AI drama framework with offline planning and online performance agents
- **Wang_2024_StoryVerse** - Plot creation workflow mediating between authorial intent and emergent character simulation
- **Wu_2025_ImmersionAgencyInteractiveDrama** - Interactive drama framework enhancing immersion and agency
- **Zhou_2025_STORY2GAME** - Multi-stage pipeline generating text-based interactive fiction games with preconditions/effects

### New Leads (Not Yet in Collection)
- Mott et al. 2019 - StoryLoom architecture for Unity-based interactive narrative (underlying platform)
- Peng et al. 2024 - Player-Driven Emergence in LLM-Driven Game Narrative (emergent narrative in games)
- Ware et al. 2022 - Multiagent Narrative Experience Management as Story Graph Pruning (story graph management)
- Calderwood et al. 2022 - Finetuned PLM on Twine stories for mixed-initiative interactive story tool
- Lin and Riedl 2021 - Author-provided control codes for blending human and LLM creativity in story generation

### Supersedes or Recontextualizes
- None -- this paper occupies a distinct niche (LLM-driven game narrative beat generation with Unity integration) that complements but does not directly supersede existing collection entries.
