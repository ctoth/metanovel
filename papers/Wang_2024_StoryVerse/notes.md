# StoryVerse: Towards Co-authoring Dynamic Plot with LLM-based Character Simulation via Narrative Planning

**Authors:** Yi Wang, Qian Zhou, David Ledo
**Year:** 2024
**Venue:** Proceedings of the 19th International Conference on the Foundations of Digital Games (FDG 2024)
**DOI/URL:** https://arxiv.org/abs/2405.13042

## One-Sentence Summary
StoryVerse provides a plot creation workflow that mediates between a writer's high-level authorial intent (expressed as "abstract acts" with prerequisites, narrative goals, and placeholders) and emergent LLM-driven character simulation, using an iterative narrative planning process with three-part feedback (coherency, game environment, character motivation) to generate executable character action sequences.

## Problem Addressed
Fully autonomous LLM-driven character simulation (e.g., Generative Agents) produces emergent narratives but gives writers no control over plot progression -- it "struggles with herding cats when the narrative is required to contain certain content." Traditional symbolic narrative planning gives writers control but requires extensive knowledge engineering and produces limited complexity. There is no established authorial structure compatible with LLM-based emergent narrative that allows writers to direct plot while preserving emergent detail.

## Key Contributions
- A **plot creation workflow** that mediates between writer's creative input and emergent character behaviors
- **Abstract acts**: an authorial structure enabling co-creation of dynamic plot between writer and LLM-based character simulation
- An **LLM-based iterative narrative planning process** that generates and reviews character action sequences using three feedback channels
- **StoryVerse**: a proof-of-concept prototype demonstrating the workflow across different story domains

## Methodology

### Architecture (Three Major Components)

1. **Act Director** - Processes writer's abstract acts, uses LLM-based narrative planner to generate character action sequences
   - Contains: Act Selector, Placeholder Resolution, Narrative Planner
2. **Character Simulator** - LLM-driven character behaviors that run when no eligible abstract act is pending (default behavior)
   - Minimal AgentVerse-like implementation: character description + structured memory storage
3. **Game Environment** - Contains Story Domain (characters, locations, action schemas, settings) and maintains World State
   - World State: character locations, attributes (strength, health), relationship scores, memories

### Abstract Acts

An abstract act is defined by:
- **Narrative goal**: High-level dramatic conflict or turning point (e.g., "a character gets into a life-threatening accident")
- **Prerequisites**: Connected by logical AND/OR. Each can be:
  1. World state statement evaluable by LLM or game environment (e.g., "John is loved by all characters")
  2. Player action statement (e.g., "player executes eat(X) with X being poisonous")
  3. Fulfillment or failure of another abstract act (dependency)
- **Placeholders**: Code-name + natural language description pairs (like Promises in programming). Carry over content from one act's instantiation to subsequent acts (e.g., "X - the character who got into the accident")

Abstract acts are NOT executed sequentially -- each has its own prerequisites. This enables branching stories. Acts can be grouped to indicate a complete storyline.

### Iterative Narrative Planning Process (Figure 3)

The planning loop:
1. **Plan Generator** takes: narrative goal + world state + story domain -> generates action sequence
2. **Plan Reviewer** provides three types of feedback:
   - **Overall Coherency Evaluation**: LLM comments on coherency + improvement suggestions
   - **Game Environment Evaluation**: Execute action sequence in simulated environment, report success/failure observations
   - **Character Simulation Evaluation**: For each action, prompt LLM as the action's subject character (with its memory and world state), ask if motivation for the action is established. If not, include explanation in feedback.
3. Plan Generator revises based on feedback
4. Repeat for $maxStep$ iterations or until plan is executable

Additional: LLM checks at each action if narrative goal is already met; if yes, truncate plan at that point.

### Placeholder Resolution

After final action sequence is generated and executed:
- LLM identifies specific content referred to by each placeholder
- Stores placeholder-content mapping for future act execution
- Example: Placeholder X = "character who got into accident" -> resolved to "the ant"

### Play-time Loop

Each timestep:
1. Check if any pending abstract acts have met prerequisites
2. If yes -> Act Director processes the act (Act Selector -> Placeholder Resolution -> Narrative Planner -> execute)
3. If no -> Character Simulator generates character actions
4. Game Environment executes actions, updates world state
5. Player can intervene (change world states)
6. Updated world states fed back for next timestep

## Key Equations

No formal equations presented. The system is architecture-driven rather than formula-driven.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Max plan revision steps | $maxStep$ | count | 2 | user-specified | Number of iterative plan generation-review cycles |
| LLM model | - | - | gpt-4-0125-preview | - | Used for all experiments |

## Implementation Details

- **Character Simulator**: Minimal AgentVerse-like implementation. Each character has pre-authored textual description + structured memory storage updated upon action execution. Each timestep, each character takes one LLM-generated action.
- **Game Environment**: Proxy that maintains list of variables defining world state, updates variables upon action execution.
- **Prompt Engineering**: Prompt chaining for complex tasks, dynamically assembling multiple prompts. Hand-crafted few-shot examples used in prompts.
- **Action Schema**: Actions are domain-specific (e.g., The Ville: MoveTo(x), Think(x), ShopFor(x), TalkTo(x,y), Work(x), Sleep(), Cook(x), Eat(x), Drink(x), Study(x); Ant & Dove: MoveTo(x), TryToKill(x), SlipIntoWater(), Kill(), DrownToDeath(), Save(x), Think(x))
- **Plan format**: List of tuples with action (following schema), subject, and thought. Example:
  ```json
  {
    "subject": "dove",
    "action": "moveTo(oak_tree)",
    "thought": "I sense danger! I must fly away quickly to avoid the hunter."
  }
  ```

## Figures of Interest
- **Fig 1 (page 1):** System overview diagram showing Abstract Acts -> Act Director (Act Selector, Placeholder Resolution, Narrative Planner) -> Game Environment, with Character Simulator as default behavior generator
- **Fig 2 (page 3):** Two example story domains (The Ville and Ant & Dove) with their characters, locations, action schemas, and full instantiated act sequences showing LLM-generated narrations, dialogs, and monologues
- **Fig 3 (page 5):** Iterative narrative planning process detail - Plan Generator -> Plan Reviewer -> feedback -> revision cycle, with concrete example of Act 3 revision
- **Fig 4 (page 5):** Adaptation example - same abstract acts instantiated with ant dead, showing how Act Director adapts story to available characters

## Results Summary

Qualitative demonstration only (no quantitative evaluation):
- **Ant & Dove domain**: Successfully recreates Aesop's fable structure. Narrative planner introduces the hunter character in Act 3 even though not explicitly mentioned in abstract acts. Post-act character simulation reflects events from the four acts.
- **Adaptation to world state changes**: When ant is set to dead, Act Director adapts story to available characters (hunter and dove save each other instead).
- **The Ville domain**: Same abstract acts transfer to different story domain. Isabella excluded from acts due to busy schedule (Valentine's Day party), demonstrating that character selection considers world state.
- **Cross-domain transferability**: Same set of abstract acts ("Kindness is never wasted") works across both story domains.

## Limitations
- **No quantitative evaluation**: Paper is proof-of-concept only; no standard metrics or user studies reported
- **LLM long-term dependency**: Quality limited by LLMs' known challenge of preserving long-term coherence
- **Latency**: Frequent LLM calls raise concerns about delays during gameplay
- **No player modeling**: Current system only simulates player intervention via world state changes; no persona-based player modeling
- **Simple game environment**: Proxy implementation only maintains variables; no real game engine integration shown
- **maxStep=2**: Very few revision iterations; unclear how quality scales with more iterations

## Testable Properties

- **Prerequisite satisfaction**: An abstract act must never be executed unless ALL its prerequisites evaluate to true
- **Placeholder consistency**: A placeholder resolved in Act N must carry the same value when referenced in Act N+1 (cross-act coherence)
- **Action schema compliance**: Every action in a generated plan must match an action in the story domain's action schema
- **Game environment executability**: After maxStep revisions, the plan should be executable in the game environment (all actions succeed)
- **Goal truncation**: If the narrative goal is met at action K, no actions after K should appear in the final plan
- **Character motivation**: For each action in the plan, the subject character should have established motivation given their memory and world state
- **World state consistency**: After executing an action sequence, the world state must reflect all changes from those actions

## Relevance to Project

This paper is relevant to metanovel's story generation architecture in several ways:
- The **abstract acts** concept maps directly to hierarchical narrative planning where high-level story beats are specified by an author/planner and then "instantiated" into detailed text
- The **placeholder mechanism** is a practical approach for maintaining cross-chapter/cross-scene coherence in long-form narrative generation
- The **three-part iterative review** (coherency, executability, character motivation) is a concrete multi-critic architecture for plan refinement, analogous to the CritiCS approach but applied to action-level planning
- The **mediation between authorial intent and emergent behavior** is directly applicable to any system that combines structured planning with LLM generation

However, this is a short proof-of-concept paper focused on game environments, not literary narrative. The action schemas are game-specific (MoveTo, Kill, Save), and there is no evaluation of narrative text quality.

## Open Questions
- [ ] How does plan quality scale with maxStep > 2?
- [ ] What happens when prerequisites create deadlock (circular dependencies between abstract acts)?
- [ ] How well does this approach scale to stories with many characters (>5) and many abstract acts (>10)?
- [ ] Can abstract acts be defined at different levels of abstraction (acts within acts)?
- [ ] How would this integrate with actual game engines beyond the proxy implementation?
- [ ] What is the latency per act instantiation with gpt-4?

## Related Work Worth Reading
- Park et al. (2023) - Generative Agents: foundational work on LLM-based character simulation with memory
- Chen et al. (2023) - AgentVerse: multi-agent collaboration framework (basis for StoryVerse's character simulator)
- Riedl and Young (2010) - Narrative planning: Balancing plot and character (symbolic narrative planning foundations)
- Ware and Siler (2021) - Sabre: Narrative planner supporting intention and deep theory of mind
- Wang et al. (2023) - Describe, Explain, Plan and Select (DEPS): Interactive planning with LLMs (basis for iterative planning approach)

## Collection Cross-References

### Already in Collection
- **Huot_2025_AgentsRoomNarrativeGeneration** - Related multi-agent framework for fiction writing; both decompose narrative into subtasks handled by specialized agents, but Agents' Room focuses on literary output while StoryVerse focuses on game narrative with character simulation
- **Bae_2024_CollectiveCritics** - Related iterative critique-and-revise approach; StoryVerse's three-part plan review is analogous to CritiCS's multi-critic architecture
- **Wang_2024_DOME** - Related dynamic outline approach; both interleave planning with generation rather than fixing everything upfront, but DOME operates at text level while StoryVerse operates at action/game level

### Now in Collection (previously listed as leads)
- [[Park_2023_GenerativeAgents]] — foundational LLM-based character simulation with memory, reflection, and planning; StoryVerse's character simulation builds on the same agent architecture patterns
- [[Riedl_2010_NarrativePlanning]] — key symbolic narrative planning work; IPOCL's plan-character mediation is the formal predecessor to StoryVerse's abstract acts mechanism

### New Leads (Not Yet in Collection)
- Ware and Siler (2021) "Sabre" - Narrative planner with intention and theory of mind, directly relevant to plan-based story generation

### Supersedes or Recontextualizes
- None. This paper occupies a distinct niche (game narrative with character simulation) that complements rather than supersedes existing collection entries.
