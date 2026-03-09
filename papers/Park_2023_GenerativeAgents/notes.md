# Generative Agents: Interactive Simulacra of Human Behavior

**Authors:** Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, Michael S. Bernstein
**Year:** 2023
**Venue:** UIST '23 (The 36th Annual ACM Symposium on User Interface Software and Technology)
**DOI/URL:** https://doi.org/10.1145/3586183.3606763

## One-Sentence Summary
Provides a complete agent architecture (memory stream + retrieval + reflection + planning) that enables LLM-powered characters to maintain consistent personality, accumulate experiences, form relationships, and coordinate social behavior over extended time periods -- the closest existing blueprint for "runnable characters" in story generation.

## Problem Addressed
Large language models can generate plausible behavior for a single moment, but believable agents require long-term coherence: remembering past experiences, generalizing from them, planning ahead, and reacting to a changing environment. First-order prompting alone cannot handle the vast accumulation of experiences over time because it exceeds context windows and lacks mechanisms for synthesis.

## Key Contributions
- **Generative agents**: computational agents that simulate believable human behavior by storing, synthesizing, and retrieving experiences using an LLM
- **Agent architecture** with three core components: memory stream, reflection, and planning -- each shown via ablation to contribute critically to believability
- **Smallville sandbox**: a 25-agent community demonstrating emergent social behaviors (information diffusion, relationship formation, coordination) from a single user-specified seed
- **Controlled evaluation** (N=100) showing the full architecture produces the most believable behavior (TrueSkill mu=29.89) with each ablated component degrading performance, plus an end-to-end evaluation over two simulated days

## Methodology
25 agents inhabit a sandbox world ("Smallville") inspired by The Sims. Each agent is initialized with a one-paragraph natural language description (name, occupation, relationships, traits). The architecture uses gpt3.5-turbo (ChatGPT) as the underlying LLM. Agents perceive their environment, store observations in a memory stream, retrieve relevant memories, reflect on them, create and update plans, and generate actions/dialogue -- all in natural language. The simulation runs in real-time game time (1 second real = 1 minute game time).

## Key Equations

### Retrieval Scoring Function

$$
score = \alpha_{recency} \cdot recency + \alpha_{importance} \cdot importance + \alpha_{relevance} \cdot relevance
$$

Where:
- **recency**: exponential decay function over sandbox game hours since memory was last retrieved. Decay factor = **0.995**
- **importance**: integer score 1-10 assigned by the LLM at memory creation time (1 = mundane like brushing teeth; 10 = extremely poignant like a breakup)
- **relevance**: cosine similarity between the embedding vector of the memory's text description and the query memory's embedding vector
- All three component scores are normalized to [0, 1] using min-max scaling before weighting
- In the paper's implementation, all alpha weights are set to **1** (equal weighting)
- Top-ranked memories that fit within the LLM's context window are included in the prompt

### Reflection Trigger

Reflections are generated when the **sum of importance scores** of the latest events perceived by the agent exceeds a threshold of **150**. In practice, agents reflected roughly **2-3 times per day**.

### Network Density (for measuring emergent relationships)

$$
\eta = 2 \times |E| / (|V| \times (|V| - 1))
$$

Where |V| = 25 vertices (agents), |E| = edges (mutual knowledge). Increased from 0.167 to 0.74 over two simulated days.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Recency decay factor | - | per game hour | 0.995 | (0, 1) | Exponential decay on hours since last access |
| Importance score | - | integer | - | 1-10 | LLM-assigned at memory creation |
| Recency weight | alpha_recency | - | 1 | - | Weight in retrieval scoring |
| Importance weight | alpha_importance | - | 1 | - | Weight in retrieval scoring |
| Relevance weight | alpha_relevance | - | 1 | - | Weight in retrieval scoring |
| Reflection threshold | - | importance points | 150 | - | Sum of recent importance scores to trigger reflection |
| Reflection frequency | - | per day | ~2-3 | - | Empirical observation |
| Recent memories for reflection questions | - | count | 100 | - | Most recent records used to generate reflection questions |
| Reflection insights per question | - | count | 5 | - | "What 5 high-level insights can you infer?" |
| Plan chunks (broad) | - | count | 5-8 | - | High-level daily plan items |
| Plan decomposition granularity | - | minutes | 5-15 | - | Finest grain of action planning |
| Number of agents | - | count | 25 | - | In Smallville simulation |
| Simulation duration | - | game days | 2 | - | For evaluation |
| Time ratio | - | real:game | 1s:1min | - | Real-time to game-time mapping |

## Implementation Details

### Memory Stream
- A list of **memory objects**, each containing:
  - Natural language description (the observation/reflection/plan text)
  - Creation timestamp
  - Most recent access timestamp
- Three types of entries: **observations** (perceived events), **reflections** (higher-level inferences), **plans** (intended future actions)
- All stored in the same stream -- reflections and plans are retrievable alongside observations

### Memory Retrieval
1. Given the agent's current situation as a query
2. Score ALL memories using the weighted sum of recency, importance, and relevance
3. Normalize each component to [0,1] via min-max scaling
4. Return top-K memories that fit in the context window
5. Relevance is computed as cosine similarity between embedding vectors (generated by the LLM) of memory text and query text

### Importance Scoring (at memory creation)
- Full prompt: "On the scale of 1 to 10, where 1 is purely mundane (e.g., brushing teeth, making bed) and 10 is extremely poignant (e.g., a break up, college acceptance), rate the likely poignancy of the following piece of memory: [memory text]. Rating: <fill in>"
- Returns integer (e.g., 2 for "cleaning up the room", 8 for "asking your crush out on a date")

### Reflection Generation (two-step process)
1. **Generate questions**: Take the 100 most recent memory stream records, prompt: "Given only the information above, what are 3 most salient high-level questions we can answer about the subjects in the statements?"
2. **Generate insights**: For each question, retrieve relevant memories (including other reflections), prompt: "What [N] high-level insights can you infer from the above statements? (example format: insight (because of 1, 5, 3))"
3. Parse and store each insight as a reflection in the memory stream, with pointers to the cited memory objects
4. Reflections can cite other reflections, forming **trees of reflections** (leaf nodes = observations, higher nodes = increasingly abstract insights)

### Planning (hierarchical, top-down)
1. **Broad strokes**: Generate day's agenda in 5-8 chunks using agent's summary description, traits, recent experiences, and previous day summary
   - Example prompt includes: "Name: Eddy Lin (age: 19) / Innate traits: friendly, outgoing, hospitable / [background] / Today is Wednesday February 13. Here is Eddy's plan today in broad strokes: 1)"
2. **Recursive decomposition**: Each broad chunk is decomposed into hour-long actions, then into 5-15 minute granularity
   - Example: "work on music composition 1:00-5:00 pm" becomes "1:00 pm: brainstorming ideas [...] 4:00 pm: take a quick break [...] 4:50 pm: clean up his workspace"
3. Plans are stored in the memory stream and included in retrieval
4. Plans can be **revised mid-stream** when agents react to new observations

### Reacting and Updating Plans
- At each time step, agent perceives world and new observations enter memory
- LLM prompted to decide: should the agent continue with their existing plan, or react?
- Context summary generated via two queries: "What is [observer]'s relationship with [observed entity]?" and "[Observed entity] is [action status of observed entity]"
- If reaction indicated, the agent's plan is regenerated from the reaction point forward
- If interaction with another agent, dialogue is generated

### Dialogue Generation
- Each agent's utterance is conditioned on:
  - Agent's Summary Description (cached, synthesized from memory)
  - Current time and status
  - The observation triggering the conversation
  - Summary of relevant context from memory (about the other agent and their relationship)
  - Dialogue history so far
- Conversation continues turn-by-turn until one agent decides to end it

### Agent Summary Description (cached)
- Synthesized from three parallel retrievals on queries:
  1. "[name]'s core characteristics"
  2. "[name]'s current daily occupation"
  3. "[name]'s feeling about his recent progress in life"
- Retrieved records are summarized by the LLM
- Concatenated with the agent's name, age, and traits
- Cached and regenerated at regular intervals (not every prompt)

### Environment Representation
- Tree data structure: root = world, children = areas (houses, cafe, stores), leaves = objects (table, bookshelf, stove)
- Each agent maintains a **subgraph** of the environment tree reflecting what they've seen
- Agents are NOT omniscient -- their tree gets out of date when they leave an area, updated when they re-enter
- Location selection: traverse the tree recursively, prompting the LLM at each level to choose the most appropriate subarea

### Initialization
- Each agent starts with a one-paragraph semicolon-delimited natural language description
- This is split into individual memories that seed the memory stream
- As the simulation runs, these initial memories are supplemented and eventually overshadowed by experiential memories

## Figures of Interest
- **Fig 5 (page 7):** Core architecture diagram: Perceive -> Memory Stream -> Retrieve -> Retrieved Memories -> Act, with Plan and Reflect feeding back into Memory Stream
- **Fig 6 (page 8):** Memory stream with retrieval scoring example showing recency/importance/relevance scores for three memories
- **Fig 7 (page 9):** Reflection tree for Klaus Mueller showing observations at leaves synthesized into increasingly abstract reflections
- **Fig 8 (page 13):** TrueSkill evaluation results showing Full Architecture > No Reflection > No (Reflection, Plan) > No (Reflection, Plan, Observation) > Human Crowdworker
- **Fig 9 (page 15):** Information diffusion graph for Valentine's Day party invitation spreading through 12 of 25 agents

## Results Summary

### Controlled Evaluation (N=100 participants, TrueSkill ranking)
| Condition | TrueSkill mu | sigma |
|-----------|-------------|-------|
| Full Architecture | 29.89 | 0.72 |
| No Reflection | 26.88 | 0.69 |
| No (Reflection, Plan) | 25.64 | 0.68 |
| Human Crowdworker | 22.95 | 0.69 |
| No (Reflection, Plan, Observation) | 21.21 | 0.70 |

- Full architecture produces standardized effect size d = 8.16 (eight standard deviations) over the fully ablated baseline
- Kruskal-Wallis H(4) = 150.29, p < 0.001; all pairwise Dunn post-hoc tests significant at p < 0.001 except between crowdworker and fully ablated conditions

### End-to-End Evaluation (2 simulated days)
- **Information diffusion**: Knowledge of Sam's mayoral candidacy spread from 1 (4%) to 8 (32%) agents; knowledge of Isabella's party from 1 (4%) to 13 (52%)
- **Relationship formation**: Network density increased from 0.167 to 0.74
- **Coordination**: 5 of 12 invited agents showed up to the Valentine's Day party; 3 others cited specific conflicts; hallucination rate in agent responses was 1.3% (n=6 of 453)

### Failure Modes
- Memory retrieval errors: agents sometimes fail to retrieve the most relevant memories
- Fabricated embellishments: agents add details not in their memory
- Overly formal/polite dialogue: artifact of instruction tuning
- Overly cooperative: agents rarely say no to suggestions, leading to personality drift over time
- Location misclassification: agents don't always understand physical norms conveyed in natural language (e.g., bathroom occupancy)
- As memory grows, retrieval becomes harder -- agents sometimes choose less typical locations

## Limitations
- Cost: thousands of dollars in token credits for 25 agents over two simulated days
- Time: multiple real days to complete
- Uses gpt3.5-turbo; authors note GPT-4 would likely improve results
- Evaluation limited to two game days -- longer-term stability unknown
- Instruction tuning makes agents overly polite and cooperative
- Vulnerability to prompt hacking and memory hacking
- Inherits all biases of the underlying language model
- Environment was manually designed, not auto-generated

## Testable Properties
- Retrieval scores must be in [0, 1] after min-max normalization for each component
- Importance scores must be integers in [1, 10]
- Recency score must monotonically decrease with time since last access (exponential decay with factor 0.995)
- Reflection should trigger when cumulative importance of recent events >= 150
- Agents should reflect approximately 2-3 times per simulated day
- Plans should decompose hierarchically: day -> multi-hour chunks -> 5-15 minute actions
- Memory stream entries must have creation timestamp and last access timestamp
- Reflection entries must contain pointers to the memory objects that were cited as evidence
- Agent summary description should be derivable from three parallel queries on memory
- Removing any component (observation, reflection, planning) must decrease believability relative to the full architecture

## Relevance to Project
This is arguably the most directly relevant paper in the collection for building "runnable characters" in a story generation system. The memory stream architecture provides a concrete, implementable pattern for maintaining character state across long narratives. The retrieval mechanism (recency/importance/relevance) solves the core problem of what a character should "remember" at any given narrative moment. The reflection system enables characters to form higher-level beliefs and self-concepts that persist and evolve -- essential for character development arcs. The planning system ensures characters act with temporal coherence rather than moment-to-moment randomness. For metanovel, this architecture could be adapted to power character agents that maintain consistent personality, accumulate narrative experiences, form evolving relationships, and make decisions that reflect their full history within the story world.

Key adaptations needed for story generation:
- Replace real-time simulation loop with narrative-time stepping
- Add authorial/directorial control layer on top of autonomous agent behavior (cf. HAMLET's director-actor pattern, IBSEN's objective-driven control)
- Integrate with hierarchical outline planning (cf. DOME, DOC) to constrain agent behavior within narrative structure
- Scale memory management for novel-length narratives (cf. FACTTRACK for consistency, SCORE for item tracking)

## Open Questions
- [ ] How does the architecture scale to novel-length timescales (weeks/months of story time)?
- [ ] What happens to reflection trees as they grow very deep -- do higher-level reflections become too abstract?
- [ ] Can the importance scoring be adapted for narrative salience rather than personal poignancy?
- [ ] How to balance agent autonomy with authorial intent in a story generation context?
- [ ] What is the optimal reflection threshold for story-relevant character development vs. simulation-relevant behavior?
- [ ] How to handle character knowledge boundaries (what Character A knows vs. what the narrator knows)?

## Related Work Worth Reading
- Park et al. 2022 "Social Simulacra" [80] -- predecessor work using prompt chains for social simulation
- Cognitive architectures: SOAR [61], ACT-R [6], ICARUS [64] -- classical approaches to agent cognition
- Kaiya et al. 2023 [53] -- augmenting LLMs with static knowledge base and information retrieval
- Humphreys et al. 2019 [48] -- LLMs for planning robotics tasks via action decomposition

## Collection Cross-References

### Already in Collection
- (none -- this paper is not explicitly cited by name in existing collection papers)

### New Leads (Not Yet in Collection)
- Park et al. 2022 "Social Simulacra" -- direct predecessor using prompt chains for social computing system prototypes; shows the evolution to stateful agents
- Yao et al. 2022 "ReAct" -- alternative agent architecture interleaving reasoning and acting; different approach to agent cognition
- Mateas and Stern 2003 "Facade" -- pioneering fully-realized interactive drama with believable agents; historical reference for character-driven narrative

### Supersedes or Recontextualizes
- (none in collection)

### Cited By (in Collection)
- (none found -- no existing collection papers cite Park 2023)

### Conceptual Links (not citation-based)

**Character memory and state management:**
- **Han_2024_IBSEN** (Strong) -- IBSEN's three-part actor memory system (Profile, Memory Database, Character Database) with monologue interpretation is a direct descendant of the generative agents memory stream architecture, adapted for interactive drama. Both use recency-weighted retrieval over stored observations, but IBSEN adds first-person "monologue" reinterpretation of memories for character consistency, and pairs autonomous actor agents with a centralized director for plot control -- addressing Park's open question of how to balance agent autonomy with authorial intent.
- **Chen_2025_HAMLET** (Strong) -- HAMLET's online performance system with AI actors that have static profiles and dynamic state (goals, memory via RAG) is architecturally descended from generative agents. HAMLET adds backward planning (generating endpoints first) and a trained Perceive-And-Decide module based on dual-process cognitive theory, providing a more structured decision-making layer than Park's pure LLM prompting approach. The offline/online split addresses scalability concerns Park raises about cost.
- **Yi_2025_SCORE** (Strong) -- SCORE's dynamic item state tracking (active/lost/destroyed) with RAG-based retrieval directly complements the generative agents memory stream by adding structured object-level consistency checking that Park's free-text memory lacks. Where Park tracks everything as natural language observations, SCORE extracts and maintains typed state for specific entities -- a necessary extension for novel-length narratives.
- **Lyu_2024_FACTTRACK** (Strong) -- FACTTRACK's time-aware world state with atomic facts and validity intervals provides formal contradiction detection that the generative agents architecture lacks. Park's memory stream stores everything but has no mechanism to detect when a new observation contradicts an earlier one; FACTTRACK's pre-fact/post-fact decomposition with interval overlap checking fills this gap.

**Long-form generation memory:**
- **Wang_2024_DOME** (Strong) -- DOME's temporal knowledge graph storing quadruples (<subject, action, object, index>) is a structured alternative to Park's free-text memory stream, trading expressiveness for queryability. Both solve the problem of maintaining context beyond the LLM window, but DOME's entity-based retrieval and automatic conflict detection via the Temporal Conflict Analyzer provide more rigorous consistency guarantees for story generation than Park's embedding-similarity retrieval.
- **Zhou_2023_RecurrentGPT** (Moderate) -- RecurrentGPT's natural language LSTM simulation (short-term memory + VectorDB long-term memory + plans) parallels generative agents' memory stream + planning architecture, but designed for paragraph-level story generation rather than agent simulation. Both use the pattern of storing state in natural language and retrieving relevant context at each generation step.

**Multi-agent coordination:**
- **Chen_2023_AutoAgents** (Moderate) -- AutoAgents' three-tier memory hierarchy (short-term, long-term, dynamic) with an Action Observer that extracts relevant subsets is a task-execution analog of generative agents' memory retrieval. Both face the challenge of selecting relevant context from a growing memory, but AutoAgents operates on task execution rather than character behavior.
- **Huot_2025_AgentsRoomNarrativeGeneration** (Moderate) -- Agents' Room uses specialized agents communicating through a shared scratchpad, which is a different coordination pattern from Park's autonomous agents with individual memory streams. Park's architecture gives each agent its own memory and lets coordination emerge; Agents' Room centralizes coordination through the scratchpad. Both are valid patterns for different aspects of story generation.
- **Chen_2024_HoLLMwood** (Moderate) -- HoLLMwood's Actor role-playing mechanism (LLMs acting as characters in first person) is a simplified version of generative agents' character simulation, used specifically for dialogue enrichment rather than full behavioral simulation. Both demonstrate that first-person character embodiment improves output quality.

**Narrative control over autonomous agents:**
- **Pei_2024_SWAG** (Moderate) -- SWAG's action discriminator that selects high-level narrative actions to steer generation addresses the same autonomy-vs-control tension that generative agents face. Park's agents are fully autonomous; SWAG provides a trained steering mechanism that could be layered on top of generative agents to guide character behavior toward narrative goals.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — Paton's interview finding that professional writers experience characters as "taking over" or "hijacking" storylines — interpreted as deep empathic engagement where accumulated knowledge enables intuitive decisions — is precisely what Park's generative agents architecture implements computationally. Characters with memory streams, reflection, and hierarchical planning that produce emergent social behavior are the computational realization of what human fiction writers describe as character autonomy.
