# IBSEN: Director-Actor Agent Collaboration for Controllable and Interactive Drama Script Generation

**Authors:** Senyu Han, Lu Chen, Li-Min Lin, Zhengshan Xu, Kai Yu
**Year:** 2024
**Venue:** ACL 2024 Main Conference
**DOI/URL:** https://arxiv.org/abs/2407.01093
**Code:** https://github.com/OpenDFM/ibsen

## One-Sentence Summary
IBSEN provides a director-actor multi-agent framework for generating controllable, interactive drama scripts where a director agent manages plot progression through objectives while actor agents role-play characters with independent memory systems, enabling human players to participate without breaking narrative coherence.

## Problem Addressed
Prior LLM agent frameworks (Generative Agents, CAMEL, etc.) focus on individual agent behavior in freestyle interactions, producing diverse but uncontrollable multi-agent conversations. In drama/story contexts, characters must make specific decisions to advance a purposeful plot. IBSEN addresses the gap between agent autonomy and plot controllability, allowing directed narrative progression while preserving character authenticity and supporting human-in-the-loop participation.

## Key Contributions
- **Director-Actor coordination architecture**: A centralized director agent that writes storylines/outlines and instructs distributed actor agents, maintaining plot control while allowing actor autonomy in dialogue generation
- **Objective-driven plot progression**: Plot development modeled as "accomplishing a series of plot objectives" $\langle G_1, G_2, \ldots \rangle$, with the director checking completion after each dialogue turn
- **Three-part actor memory system**: Actor Profile, Memory Database, and Character Database to store different categories of character information, with first-person "monologue" interpretation of memories
- **Player agent integration**: Human players can join as actor agents at any point, with the director dynamically regenerating storylines to accommodate player actions
- **Dialogue paradigm with summarization**: Dialogue log $L = \langle T_1, T_2, \ldots \rangle$ with automatic summarization of older turns into summary points to manage context length

## Methodology

### Director Agent (Centralized Controller)
The director agent performs three core functions in a loop:

1. **Storyline & Script Generation**: Given current plot objective $G_i$, the director writes a continuation story outline $S_G$ that adheres to $G_i$, then translates this outline into a dialogue script format $\langle \hat{T}_1, \hat{T}_2, \ldots \rangle_G$ for several turns. Each turn $\hat{T} = (r, \hat{u})$ specifies role $r$ and expected utterance $\hat{u}$.

2. **Instructing Actors**: For each generated script turn $\hat{T}$, the director creates an "instruction" $I$ containing:
   - Current story outline $S_G$
   - Brief synopsis of the upcoming script line: $Synopsis(\hat{u})$
   - Keywords to hint how the dialogue should fit the script, plot objective $G$, and character $r$
   - The instruction intentionally does NOT provide the actual script line to preserve actor autonomy

3. **Checking Plot Objectives**: After each dialogue turn $T_j = (r_j, u_j)$, the director queries the LLM with dialogue history $\langle \ldots, T_{j-1}, T_j \rangle$ to check if current objective $G_i$ is completed. If completed, advance to $G_{i+1}$. If not, generate the next instruction $\hat{T}_{j+1}$.

### Actor Agent (Distributed Characters)

#### Memory Architecture
Three separate stores per character:
- **Actor Profile**: Basic character information (name, description, relationships)
- **Memory Database**: Past events and perceptions, stored as embedded memory documents retrieved by combination of embedding similarity, TF-IDF term frequency, and document recency
- **Character Database**: Interpersonal relationships from script settings, retrieved when the dialogue log contains the other character's name

#### First-Person Monologue
Inspired by human memorizing behaviors and Chain-of-Thought, memory retrieval uses a "monologue" approach: the actor agent interprets stored memory content from the character's own perspective and voice. This enhances character consistency.

#### Dialogue Log Management
- Dialogue log $L = \langle T_1, T_2, \ldots \rangle$ stores all events in a scene
- Each turn is either dialogue $(r, u)$ or narration $(narration, u)$
- When log $L$ gets too long, earlier turns $\langle T_1, \ldots, T_k \rangle$ are summarized into summary points $P_1, P_2, \ldots$
- Summarized dialogue points rejoin $L$ as the first turn: $T_1 = (narration, P_1 || P_2 || \ldots)$
- Summary points are also stored in the Memory Database for long-term retrieval
- The oldest summarized turn is excluded from new summarization to avoid duplicate points

#### Response Generation
When generating a response, the actor agent:
1. Gets characteristics from Actor Profile
2. Retrieves related documents from Memory and Character databases
3. Receives director's instruction (outline + synopsis + keywords)
4. Uses script background and dialogue history as context
5. Generates response; a revision stage checks for hallucination/abnormality using Levenshtein distance (threshold > 0.4 triggers re-generation)

### Player Agent
- Human player acts as an uncontrolled actor agent
- Can enter any act, speak, or do nothing at each turn
- Director dynamically regenerates storyline and script to adapt to player actions
- Player actions always lead to re-generation of current storyline, maintaining plot objective pursuit
- Player can also "interview" characters outside the play (paused interaction that doesn't affect the story)

### Speaker Type Classification
For each turn $\hat{T}$ in the script, the director classifies the speaker into three types:
- **Narration**: Written directly in $\hat{T}$, director only checks if dialogue reached $G$
- **Actor character**: Instructed by director, response $T = (r, u)$ generated following $S_G$
- **Player character**: Not controlled; director adapts after player action

## Key Equations

The paper is primarily architectural rather than mathematical, but key formalisms include:

**Dialogue turn representation:**
$$T_j = (r_j, u_j)$$
Where $r$ = role/speaker, $u$ = utterance content

**Plot objective sequence:**
$$\langle G_1, G_2, \ldots, G_n \rangle$$
Director advances from $G_i$ to $G_{i+1}$ upon completion check

**Dialogue log with summarization:**
$$T_1 = (narration, P_1 || P_2 || \ldots)$$
Where $P_i$ are summary points of earlier dialogue

**Script generation from outline:**
$$S_G \rightarrow \langle \hat{T}_1, \hat{T}_2, \ldots \rangle_G$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Max script length per objective | - | dialogue turns | 9 | - | Force completion if objective not reached after 9 turns |
| Objective check start turn | - | turn index | 5 | - | Start checking objective completion from 5th turn |
| Levenshtein distance threshold | - | ratio | 0.4 | - | If actor response too similar to original script line, re-generate |
| Number of generated plays (basic) | - | count | 10 | - | For basic storyline generation evaluation |
| Number of generated plays (player) | - | count | 5 | - | For player involvement evaluation |
| Storyline evaluation scale | - | integer | 1-4 | 1-4 | 1=significant disagreement, 4=high agreement |
| Backbone LLM | - | - | gpt-3.5-turbo-1106 | - | Main LLM used for all agents |
| Script structure | - | acts/objectives | 7 acts, 14 objectives | - | Based on adapted Hedda Gabler scenario |
| Total dialogue turns generated (basic) | - | turns | 785 | - | Across 10 complete drama plays |
| Average turns per objective | - | turns | 5.61 | - | Mean across all objectives |

## Implementation Details

### Data Structures
- **Script setting**: Place, Characters, Background, Objectives (per act) - structured as a table
- **Actor Profile**: Name, description, key relationships
- **Memory Database**: Indexed documents with embedded vectors, content text, monologue interpretation, creation/access timestamps
- **Character Database**: Interpersonal relationship descriptions from script settings
- **Dialogue Log**: Ordered list of (role, utterance) tuples with negative indexing (newest = -1, oldest = most negative)

### Prompt Architecture (5 core prompts from Table 4)
1. **Director writes story outline**: System prompt establishes director role; User provides characters, descriptions, relations, impressions, existing script, background, current objective, memories. Output: JSON with previous_outline summary and new_outline continuation.
2. **Director generates dialogue script**: Translates outline to script format up to {num_lines} lines in JSON. Format: `[{"role": "Speaker", "content": "..."}, ...]`
3. **Director instructs actor**: Provides brief synopsis and keywords, but NOT the actual script line, for the actor to role-play
4. **Actor generates response**: System tells actor their role and provides context; Second system message adds memories, impressions, director instructions. Actor outputs single line of dialogue.
5. **Director checks objective**: Given dialogue history and plot objective, outputs JSON: `{"completed": true/false, "reason": "..."}`

### Initialization
- Script divided into acts, each with Place, Characters, Background, and numbered Objectives
- Acts flow sequentially (column-based in their experiment): acts in one column begin only after all previous column acts complete
- Character names deliberately changed from original drama to prevent LLM from using pre-trained knowledge about the characters

### Edge Cases
- **Force completion**: If objective not completed after 9 turns, forcibly marked complete to prevent infinite loops
- **Hallucination check**: Levenshtein distance comparison between actor response and original script line; high similarity triggers re-generation to ensure actor isn't just copying
- **Player disruption**: Any player action triggers full storyline re-generation while maintaining current objective
- **Memory overflow**: Older dialogue turns automatically summarized into points; oldest summarized turn excluded from re-summarization

### Code
Available at https://github.com/OpenDFM/ibsen (Python, uses GPT-3.5-turbo)

## Figures of Interest
- **Fig 1 (page 1):** Overview showing Current Objective -> Director writes storyline -> Director instructs actors -> Actor generates response cycle
- **Fig 2 (page 3):** Detailed framework diagram showing director-actor-player interaction loop with memory databases, profile retrieval, and response generation pipeline
- **Fig 3 (page 5):** Example of Hedda's dialogue log with summarization points and monologue interpretation in Memory Database
- **Fig 4 (page 6):** Interactive roadmap showing director-actor-player collaboration flow for a single plot objective
- **Fig 5 (page 8):** Ablation study bar chart: IBSEN vs. w/o instruction vs. w/o monologue on logicality/coherence/consistency
- **Fig 6 (page 11):** Character relationship diagram for the adapted Hedda Gabler scenario
- **Fig 7 (page 12):** Flow of acts showing sequential column-based progression

## Results Summary

### Objective Completion (10 plays, 785 total turns)
- 218 objective checks performed
- 11 force completions (objectives that timed out at 9 turns)
- Average 5.61 turns per objective
- Less than 10% of objectives not completed within limit
- Objective check correctness: Precision 0.82, Recall 0.72, F1 0.77

### Storyline Plausibility (ChatGPT evaluation, 1-4 scale)
- Storyline logicality: 2.96
- Storyline coherence: 3.63
- Character consistency: 2.77

### Ablation Study
- Removing director instructions: Performance drops across all three dimensions (logicality, coherence, consistency)
- Removing first-person monologues: Short-term logicality unaffected, but long-term coherence and character consistency decrease

### Common Issues
- LLM tends toward overly positive character portrayals (safety strategies)
- Director sometimes substitutes narration for character dialogue turns
- In complex acts, LLM fixates on objective wording leading to consecutive check failures
- High repetition in generated dialogue
- Actor agents sometimes misunderstand creator intentions

## Limitations
- Designed for text-based interactive drama only; dialogue format constrains agents from actually interacting with stage entities
- Actor agents actively develop plot forward (to meet objectives in limited turns) rather than engaging in natural daily-life behaviors -- not suitable for detailed human behavior simulation
- Interaction logic based on dialogue turns rather than passage of time, affecting time-related script scenarios
- Uses GPT-3.5-turbo only; different LLMs would influence style and quality
- Moral values issue: LLM tends toward upright ethical concepts rather than maintaining morally ambiguous characters (e.g., Hedda)
- Force completion mechanism is a blunt fallback rather than a graceful degradation

## Testable Properties

- **Objective completion rate**: Given a script with N objectives, IBSEN should complete >90% of objectives within the turn limit (9 turns)
- **Objective check F1**: Director's objective completion judgment should achieve F1 > 0.7 against human annotations
- **Turn count bound**: Average turns per objective should be in [3, 9] range
- **Memory summarization invariant**: After summarization, the total context provided to the actor (profile + retrieved memories + dialogue log + instruction) must fit within the LLM's context window
- **Actor response diversity**: Levenshtein distance between actor response $u$ and script line $\hat{u}$ should be > 0.4 (if not, response is regenerated)
- **Storyline plausibility**: All three dimensions (logicality, coherence, consistency) should score > 2.5 on the 1-4 scale
- **Monotonic relationship**: Removing director instructions should decrease storyline coherence and character consistency compared to full IBSEN
- **Player adaptation**: When a player acts, the director must generate a new storyline before the next actor turn (no stale storylines after player intervention)

## Relevance to Project
This paper is directly relevant to the metanovel project's multi-agent story generation architecture. Key applicable patterns:

1. **Director-actor separation of concerns**: The director handles plot-level control (what should happen) while actors handle character-level execution (how it happens) -- this maps directly to a narrative planning agent + character writing agents architecture
2. **Objective-driven plot progression**: Modeling story development as a sequence of plot objectives with completion checks provides a concrete mechanism for ensuring narrative advances toward intended endpoints
3. **Memory architecture with monologue**: The three-part memory system (profile, episodic memory, relationship database) with first-person interpretation is a reusable pattern for maintaining character consistency in long-form generation
4. **Human-in-the-loop design**: The player agent mechanism shows how to integrate human input mid-generation without breaking narrative coherence -- applicable to interactive story editing workflows
5. **Dialogue summarization for context management**: The progressive summarization strategy for managing growing dialogue logs addresses the context window challenge in long-form generation

## Open Questions
- [ ] How does performance scale with more than 5-6 characters per act?
- [ ] Would the framework work for non-dialogue narrative (prose fiction) rather than script format?
- [ ] Can the objective checking mechanism be made more robust (current F1 = 0.77)?
- [ ] How to handle the moral values/safety alignment issue for characters who should be morally ambiguous?
- [ ] What is the computational cost (API calls per generated play)?
- [ ] How would newer models (GPT-4, Claude) change the quality of generated scripts?

## Related Work Worth Reading
- **Park et al., 2023** - Generative Agents: Interactive simulacra of human behavior (virtual world with LLM agents)
- **Yao et al., 2019** - Plan-and-write: Towards better automatic storytelling (hierarchical planning method adopted by IBSEN for outline generation)
- **Wang et al., 2023b** - RoleLLM: Benchmarking and enhancing role-playing abilities of LLMs
- **Mirowski et al., 2023** - Co-writing screenplays and theatre scripts with language models (evaluation by industry professionals)
- **Lu et al., 2024** - Large language models are superpositions of all characters: Attaining arbitrary role-play via self-alignment

## Collection Cross-References

### Already in Collection
- **Bae_2024_CollectiveCritics** - related multi-agent critique approach; IBSEN's director-actor pattern is complementary (IBSEN controls plot; CritiCS refines quality)
- **Huot_2025_AgentsRoomNarrativeGeneration** - related multi-agent framework for fiction; Agents' Room uses specialized subtask agents vs. IBSEN's director-actor role distinction
- **Wang_2024_DOME** - DOME's dynamic hierarchical outline mechanism parallels IBSEN's objective-driven outline generation, both addressing the challenge of maintaining coherence in long-form generation

### Now in Collection (previously listed as leads)
- [[Park_2023_GenerativeAgents]] — foundational work on LLM-based agent behavior simulation; IBSEN's actor memory system echoes generative agents' memory stream but specialized for dramatic interaction
- [[Yao_2019_PlanAndWrite]] — hierarchical planning for storytelling adopted by IBSEN for outline generation
- [[Mirowski_2023_CoWritingScreenplays]] — professional evaluation of AI-generated scripts; Dramatron's hierarchical approach is a predecessor to IBSEN's director-actor framework, with IBSEN adding interactive control

### New Leads (Not Yet in Collection)
- Shao et al. (2023) - "Character-LLM" - trainable agent for role-playing

### Supersedes or Recontextualizes
- None directly. IBSEN complements rather than supersedes existing collection papers. It offers a concrete implementation of director-actor coordination that the Agents' Room paper theorizes about from a different angle.

---

**See also:** Chen_2025_HAMLET - extends the director-actor collaboration pattern from IBSEN with additional control agents (planner, transfer, advancer), a trained Perceive-And-Decide cognitive module for actor decision-making, environmental interaction adjudication via a narrator agent, and a trained evaluation model (HAMLETJudge). HAMLET's offline+online decoupling and backward planning represent a more complete framework for interactive drama.

**See also:** Wu_2025_ImmersionAgencyInteractiveDrama - extends the director-actor architecture by adding Plot-based Reflection for player agency (adapting plot chains based on player behavior analysis) and comparing Director-Actor vs One-for-All architectures, revealing that Director-Actor produces richer characters but worse narrative progression due to communication loss. Also introduces a hybrid architecture that dynamically switches between Director-Actor and One-for-All based on scene type.
