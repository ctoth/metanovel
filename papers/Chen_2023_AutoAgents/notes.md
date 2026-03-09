# AutoAgents: A Framework for Automatic Agent Generation

**Authors:** Guangyao Chen, Siwei Dong, Yu Shu, Ge Zhang, Jaward Sesay, Borje F. Karlsson, Jie Fu, Yemin Shi
**Year:** 2023 (IJCAI 2024)
**Venue:** IJCAI 2024
**DOI/URL:** https://arxiv.org/abs/2309.17288

## One-Sentence Summary
AutoAgents provides a framework for dynamically generating task-specific multi-agent teams with specialized roles and execution plans, using observer-mediated collaborative refinement to improve both agent composition and plan quality before and during execution.

## Problem Addressed
Most existing LLM-based multi-agent systems rely on predefined, handcrafted agent roles, limiting adaptability to diverse tasks. Manual role specification restricts the scope of collaborative applications and does not scale across domains. AutoAgents addresses how to automatically generate appropriate specialized agents and coordinate them for arbitrary complex tasks.

## Key Contributions
- A framework that **dynamically generates** both the agent team composition and the execution plan based on task analysis, rather than relying on predefined agents
- A **two-stage architecture** (Drafting Stage + Execution Stage) with distinct predefined meta-agents (Planner, Agent Observer, Plan Observer, Action Observer) that coordinate the generated task-specific agents
- **Self-refinement** (individual agent iteratively improving its output) and **collaborative refinement** (multiple agents refining jointly) mechanisms during execution
- A **three-tier knowledge sharing mechanism** (short-term memory, long-term memory, dynamic memory) to manage context across agent interactions
- Demonstration that dynamic agent generation with collaborative discussion outperforms fixed-agent and single-agent approaches on QA, trivia creative writing, and software development tasks

## Methodology
AutoAgents operates in two critical stages:

### Drafting Stage
Three predefined meta-agents collaborate to produce a task-specific agent team and execution plan:

1. **Planner** $\mathcal{P}$: Generates initial agent team $\{\mathcal{A}_1, \mathcal{A}_2, \ldots, \mathcal{A}_n\}$ and execution plan $P = \{S_1, S_2, \ldots S_n\}$
2. **Agent Observer** $\mathcal{O}_{agent}$: Reviews each agent for completeness (Prompt P, Description D, Toolset T, Suggestions S), compatibility with task, redundancy, and missing roles
3. **Plan Observer** $\mathcal{O}_{plan}$: Reviews execution plan for coherence, completeness, step-agent assignments, and sufficiency

The Planner iterates with both Observers for $n$ rounds (max 3 in experiments) until no further feedback or iteration limit reached.

### Agent Specification Format
Each generated agent $\mathcal{A} = \{P, D, T, S\}$ consists of:
- **Prompt P**: Profile (expertise), Goal (primary objective), Constraints (limitations/principles)
- **Description D**: Detailed identity for comprehensive role establishment
- **Toolset T**: Subset of available tools (not all tools, to prevent confusion)
- **Suggestions S**: Execution guidance, output format, historical information extraction

### Execution Stage
1. **Action Observer** $\mathcal{O}_{action}$ coordinates the generated agent team
2. For each plan step $S_k$, Action Observer generates dynamic memory $M_D$ from long-term memory $M_L$
3. Action Observer assigns the step to corresponding agents $\{\mathcal{A}_i, \ldots, \mathcal{A}_j\}$
4. Agents execute with access to task $S_k$, short-term memory $M_S$, and dynamic memory $M_D$
5. Each agent performs a cycle of: think ($l_t$) -> plan ($p_t$) -> execute ($o_t$), where action $a_t = l_t \cup p_t \cup o_t$
6. Results stored in short-term memory $M_S$, then aggregated into long-term memory $M_L$
7. Continues until unanimous agreement or max iteration limit (5 in experiments)

### Task Execution Actions
Two types of refinement:
- **Self-refinement**: Single agent iterates on its own output (think-plan-execute cycle)
- **Collaborative refinement**: Multiple agents take turns refining shared output sequentially, each incorporating previous agents' utterances

### Knowledge Sharing Mechanism (Figure 4)
- **Long-term memory** $M_L$: Full historical trajectory of all actions across all steps
- **Short-term memory** $M_S$: History within a single action's self/collaborative refinement phases
- **Dynamic memory** $M_D$: Action Observer extracts relevant subset from $M_L$ for current action, tailored to specific agent needs

## Key Equations

$$a_t = l_t \cup p_t \cup o_t$$

Where:
- $a_t$ = action at step $t$
- $l_t$ = thought/reasoning trace (does not alter external environment)
- $p_t$ = execution plan for task completion
- $o_t$ = execution output

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Max drafting discussions | $n$ | rounds | 3 | - | Bidirectional Planner-Observer iterations |
| Max self-refinement iterations | - | rounds | 5 | - | Per agent per action |
| Max collaborative refinement iterations | - | rounds | 5 | - | Multi-agent sequential turns |
| LLM model | - | - | GPT-4-0613 | - | Temperature = 0 |
| Communication paradigm | - | - | Vertical | - | Action Observer as team leader |

## Implementation Details

### Architecture
- Built on MetaGPT's environment and workspace (footnote 3, page 6)
- All experiments use GPT-4 API (specifically "GPT-4-0613") at temperature 0
- Code available at: https://github.com/Link-AGI/AutoAgents

### Predefined Agent Roles (4 total)
1. **Planner**: Generates and refines agent teams + execution plans
2. **Agent Observer**: Validates agent team quality and composition
3. **Plan Observer**: Validates execution plan quality and completeness
4. **Action Observer**: Coordinates execution, manages memory, assigns tasks

### Generated Agent Specification (JSON format)
Each dynamically generated agent is output as JSON with keys:
- `name`: Expert role name reflecting domain of expertise
- `description`: Detailed expertise domain description
- `tools`: List of tool names from predefined toolset
- `suggestions`: Execution guidance
- `prompt`: Template following format "You are [description], named [name]. Your goal is [goal], and your constraints are [constraints]. You could follow these execution suggestions: [suggestions]."

### Execution Plan Format
- Numbered list of steps
- Each step specifies which expert role(s) are involved
- Steps include expected outputs and required inputs for subsequent steps
- Final step always assigns a "Language Expert" to synthesize and respond

### Prompt Templates (Appendix D)
The paper provides complete prompt templates for all 5 agent types:
1. **Planner prompt**: Instructions for understanding tasks, selecting/creating roles, and building execution plans
2. **Agent Observer prompt**: Instructions for evaluating selected and created roles
3. **Plan Observer prompt**: Instructions for evaluating execution plans
4. **Action Observer prompt**: Instructions for coordinating execution and managing step progression
5. **Custom Agent prompt**: Template for generated agents, with self-refinement and collaborative refinement procedures

### Self-Refinement Procedure
- First execution: Agent omits step 3.1 (analyzing completed steps) and completes remaining steps
- If criteria not met or step limit not reached: execution outcomes become "completed steps" in next iteration prompt
- Subsequent iterations: Agent executes all steps including analysis of prior completed steps
- Continues until task deemed complete

### Collaborative Refinement Procedure
- Agent A executes first (bypassing step 3.1), Agent B receives A's results as "completed steps"
- B executes all steps; then A receives B's results, and so on
- Alternating cycle until joint conclusion reached

## Figures of Interest
- **Fig 1 (page 3):** Schematic of AutoAgents for novel writing - shows Planner generating Researcher, Story Planner, Character Developer, Writer agents with observers
- **Fig 2 (page 4):** Full execution process showing Drafting Stage (3 predefined agents) and Execution Stage (generated agents with self-refinement)
- **Fig 3 (page 6):** Self-refinement (single agent) vs. collaborative refinement (multiple agents) examples
- **Fig 4 (page 7):** Three knowledge sharing mechanisms: long-term, short-term, and dynamic memory
- **Fig 5 (page 11):** Agent generation with vs. without collaborative discussion - without discussion, Planner only generates programmers; with discussion, generates diverse team (Game Design Expert, UI/UX Design Expert, etc.)
- **Fig 6 (page 12):** Complete software development case study (Tetris game) showing Draft Stage -> Execution Stage pipeline

## Results Summary

### Open-ended QA (MT-bench, 80 questions)
- AutoAgents vs ChatGPT: 96.3% win rate (FairEval), 75% (HumanEval)
- AutoAgents vs Vicuna-13B: 96.3% (FairEval), 75% (HumanEval)
- AutoAgents vs GPT-4: 76.3% (FairEval), 62.5% (HumanEval)

### Trivia Creative Writing (100 instances, N=5 and N=10 trivia questions)
- N=5: AutoAgents scores 82.0 (+9.9% vs Standard), beats SPP (79.9), SPP-Profile (79.1), CoT (67.1)
- N=10: AutoAgents scores 85.3 (+10.8% vs Standard), beats SPP (84.7), SPP-Profile (83.0), CoT (68.5)
- Metric: String matching of trivia answers against TriviaQA target answers

### Ablation Studies (20 instances, N=5)
| Configuration | Score | Delta vs Standard |
|---|---|---|
| Standard prompting | 74.6 | 0.0% |
| AutoAgents w/o observers | 87.0 | +16.6% |
| AutoAgents w/o self-refinement | 87.0 | +16.6% |
| AutoAgents w/o collaborative refinement | 88.0 | +18.0% |
| AutoAgents w/o dynamic memory | 89.0 | +19.3% |
| **AutoAgents (full)** | **90.0** | **+20.6%** |

Key findings from ablations:
- Removing observers: -3% (collaborative discussion is crucial for rational agent generation)
- Removing self-refinement: -3% (individual refinement augments proficiency)
- Removing collaborative refinement: -2% (cross-domain knowledge integration matters)
- Removing dynamic memory: -1% (context-relevant extraction from history helps)

## Limitations
- May still produce erroneous outcomes even with dynamic role generation (irrational role generation and planning)
- Differences between agent roles mainly hinge on prompt and tool usage variations, not deep expertise differentiation
- Relies heavily on GPT-4's capabilities; adaptability to weaker LLMs is poor
- Memory capacity limited by LLM token limits
- Professional skills of generated agents are limited to what prompting can achieve (could be improved by retraining or an "Agent Bank")
- Initial plans may not suffice for desired outcomes; dynamic plan adjustment during execution is a future direction

## Testable Properties
- **Agent completeness**: Every generated agent must have all four components {P, D, T, S} (Prompt, Description, Toolset, Suggestions)
- **Plan coverage**: Every step in the execution plan must have at least one assigned agent
- **Plan completeness**: The final step must always be a Language Expert summarization step
- **Tool subset constraint**: Each agent's toolset must be a subset of the predefined available tools (no new tools created)
- **Iteration convergence**: Both drafting and execution must terminate within max iteration limits (3 for drafting, 5 for execution)
- **Memory hierarchy**: Dynamic memory $M_D$ must be a subset/derivation of long-term memory $M_L$
- **Performance monotonicity**: Adding observers, self-refinement, collaborative refinement, and dynamic memory each independently improve score (demonstrated in ablation Table 4)

## Relevance to Project
AutoAgents is directly relevant to the metanovel project's multi-agent story generation architecture. The key applicable patterns are:

1. **Dynamic agent generation for writing tasks**: The paper explicitly demonstrates novel writing as a use case (Figure 1), generating Researcher, Story Planner, Character Developer, and Writer agents from a single prompt
2. **Observer pattern for quality control**: The Agent Observer and Plan Observer provide a reusable pattern for validating that generated plans and agent compositions are rational before execution begins
3. **Drafting + Execution two-stage design**: Separating team/plan design from execution maps well to story planning (design the narrative structure) vs. story writing (execute the plan)
4. **Self-refinement and collaborative refinement**: Both refinement types are directly applicable to iterative story revision (individual agent improving a chapter, multiple agents collaboratively refining plot consistency)
5. **Knowledge sharing via memory tiers**: The short-term/long-term/dynamic memory pattern addresses the context window limitation problem that is central to long-form narrative generation

## Open Questions
- [ ] How does the framework scale with task complexity (number of generated agents)?
- [ ] What is the actual token cost / API call count per task?
- [ ] How does the Planner decide how many agents to create - is there an explicit constraint on team size?
- [ ] Would the framework benefit from persistent agent profiles across tasks (Agent Bank concept mentioned in limitations)?
- [ ] How do the prompt templates generalize to open-source LLMs smaller than GPT-4?

## Related Work Worth Reading
- MetaGPT [12]: Multi-agent collaborative framework for software development (execution environment basis)
- AgentVerse [5]: Multi-agent collaboration with emergent behaviors
- SPP [34]: Multi-persona self-collaboration for task-solving
- ExpertPrompting [38]: Instructing LLMs to be distinguished experts
- AutoGen [37]: Next-gen multi-agent conversation framework
- Generative Agents [23]: Interactive simulacra of human behavior

## Collection Cross-References

### Already in Collection
- **Huot_2025_AgentsRoomNarrativeGeneration** - related multi-agent framework for fiction writing with specialized agents and scratchpad communication; AutoAgents offers dynamic agent generation vs. Agents' Room's fixed agent taxonomy
- **Bae_2024_CollectiveCritics** - related multi-agent critique-and-revise architecture; AutoAgents' observer pattern is analogous to CritiCS's leader agent coordination

### Now in Collection (previously listed as leads)
- [[Hong_2023_MetaGPT]] — multi-agent collaborative framework with SOP-based structured communication; AutoAgents dynamically generates agent teams while MetaGPT uses predefined roles
- [[Park_2023_GenerativeAgents]] — interactive simulacra of human behavior; foundational agent architecture with memory/reflection/planning

### New Leads (Not Yet in Collection)
- AgentVerse (Chen et al., 2023) - facilitating multi-agent collaboration and emergent behaviors
- SPP (Wang et al., 2023) - multi-persona self-collaboration through cognitive synergy

### Supersedes or Recontextualizes
- None - AutoAgents is a general multi-agent coordination framework, not a direct successor to any paper in the current collection
