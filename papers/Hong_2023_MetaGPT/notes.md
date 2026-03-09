# MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework

**Authors:** Sirui Hong, Mingchen Zhuge, Jiaqi Chen, Xiawu Zheng, Yuheng Cheng, Ceyao Zhang, Jinlin Wang, Zili Wang, Steven Ka Shing Yau, Zijuan Lin, Liyang Zhou, Chenyu Ran, Lingfeng Xiao, Chenglin Wu, Jurgen Schmidhuber
**Year:** 2023 (published as conference paper at ICLR 2024)
**Venue:** ICLR 2024
**DOI/URL:** https://arxiv.org/abs/2308.00352

## One-Sentence Summary
MetaGPT encodes human-like Standardized Operating Procedures (SOPs) into a multi-agent LLM framework with role specialization, structured communication via a shared message pool with publish-subscribe, and executable feedback loops, providing a directly transferable architecture pattern for orchestrating specialized agents in any collaborative generation pipeline.

## Problem Addressed
Existing LLM-based multi-agent systems (ChatDev, CAMEL, etc.) rely on unstructured natural language dialogue between agents, leading to cascading hallucinations, information loss (like a "telephone game"), idle chatter, and logic inconsistencies when naively chaining LLMs for complex tasks.

## Key Contributions
- **SOP-encoded workflow**: Translates human organizational workflows into structured prompt sequences that define each agent's responsibilities, input/output formats, and handover standards
- **Role specialization with structured outputs**: Five roles (Product Manager, Architect, Project Manager, Engineer, QA Engineer) each produce structured artifacts (PRDs, system designs, task lists, code, tests) rather than free-form dialogue
- **Shared message pool with publish-subscribe**: Replaces point-to-point agent dialogue with a global message pool where agents publish structured messages and subscribe to relevant ones based on role profiles
- **Executable feedback mechanism**: Engineer agent writes and executes code, using runtime errors as feedback to iteratively debug (up to 3 retries), grounding the generation in executable reality
- **State-of-the-art on code generation benchmarks**: 85.9% Pass@1 on HumanEval, 87.7% on MBPP; 100% task completion on SoftwareDev benchmark

## Methodology

### Architecture Overview (Assembly Line Paradigm)

The system follows a sequential SOP pipeline:

1. **Product Manager** -> Produces PRD (Product Requirements Document) with goals, user stories, competitive analysis, requirement pool, UI design draft
2. **Architect** -> Translates PRD into system design (implementation approach, file list, data structures, interface definitions, sequence flow diagrams)
3. **Project Manager** -> Breaks system design into task list with logic analysis, shared knowledge, and per-file task assignments
4. **Engineer** -> Implements code file-by-file based on task assignments, with access to PRD, system design, and existing code in memory
5. **QA Engineer** -> Writes and runs test cases, triggers debug cycles

### Agent Structure

Each agent is defined by:
- **Name**: Identifier
- **Profile**: Role description (e.g., "Engineer")
- **Goal**: What the agent aims to produce (e.g., "Write elegant, readable, extensible, efficient code")
- **Constraint**: Quality standards (e.g., "Code should conform to PEP8, be modular, easy to read and maintain")
- **Tools**: Role-specific capabilities (Product Manager: web search; Engineer: code execution; Architect: diagram tool)

All agents use ReAct-style behavior (observe environment, think, act).

### Communication Protocol

**Structured Communication Interfaces:**
- Agents communicate through documents and structured artifacts, NOT free-form dialogue
- Each role has a defined schema for its output format
- Outputs contain all necessary information, preventing irrelevant or missing content
- Key insight: structured outputs reduce the "telephone game" effect where information degrades through multiple agent hops

**Shared Message Pool (Publish-Subscribe):**
- Global message pool stores all structured messages from all agents
- Each message contains: content, instruction content, cause (triggering action), sent_from (source role), send_to (target role)
- Agents subscribe to messages relevant to their role profile
- An agent activates only after receiving all prerequisite dependency messages
- Example: Architect subscribes to PRDs from Product Manager; Engineer subscribes to system design from Architect and task assignments from Project Manager
- Eliminates need for point-to-point communication or waiting for responses

**Dependency-based Activation:**
- Agents activate only when all prerequisite inputs are available
- Creates an implicit DAG of agent execution order
- The Architect waits for the PRD; the Project Manager waits for the system design; Engineers wait for task assignments

### Executable Feedback Loop

After initial code generation:
1. Engineer writes code based on PRD + system design + existing code
2. Engineer executes the code
3. If errors occur: Engineer checks historical execution memory + original PRD + system design + existing code files
4. Engineer debugs and re-executes
5. Iterates until tests pass or max 3 retries reached

This grounds generation in runtime reality rather than just textual plausibility.

### Self-Improvement Mechanism (Appendix A)

- **Handover feedback**: After each project, agents summarize feedback received and update their constraint prompts
- **Long-term memory**: Summarized information stored for inheritance by future projects
- **React action**: When starting new project, each agent evaluates past feedback and adjusts constraints
- Currently only modifies role constraints, not communication protocols

## Key Equations

$$\text{Pass}@k = \mathbb{E}_{\text{Problems}}\left[1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}\right]$$
Where: n = total generated samples, c = correct samples, k = number of attempts

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Max debug retries | - | count | 3 | - | Engineer iterates until pass or max retries |
| Number of roles | - | count | 5 | 1-5 | Product Manager, Architect, Project Manager, Engineer, QA Engineer |
| Token usage (MetaGPT) | - | tokens | 31,255 | - | Per SoftwareDev task |
| Token usage (ChatDev) | - | tokens | 19,292 | - | Per SoftwareDev task |
| Running time (MetaGPT) | - | seconds | 541 | - | Per SoftwareDev task |
| Productivity (MetaGPT) | - | tokens/LOC | 124.3 | - | Lower is better |
| Human revision cost (MetaGPT) | - | corrections | 0.83 | - | Per task average |

## Implementation Details

### Agent Profile Data Structure
```
Agent:
  name: str
  profile: str  # role description
  goal: str     # objective
  constraint: str  # quality standards
  tools: List[Tool]  # role-specific capabilities
  subscriptions: List[MessageType]  # what messages to watch
```

### Message Structure
```
Message:
  content: str           # the structured artifact
  instruct_content: str  # instructions for recipient
  cause: str             # what action triggered this
  sent_from: str         # source role
  send_to: str           # target role
```

### SOP Pipeline (Software Development)
1. Product Manager: user requirement -> PRD (goals, user stories, competitive analysis, requirement pool, UI draft)
2. Architect: PRD -> System Design (implementation approach, file list, data structures, interfaces, sequence diagrams)
3. Project Manager: System Design -> Task List (shared knowledge, per-file logic analysis, task assignments)
4. Engineer: Task List + System Design + PRD -> Code (file-by-file implementation)
5. QA Engineer: Code -> Tests (test cases, acceptance checks)

### Key Design Decisions
- **Documents over dialogue**: Agents exchange structured artifacts (PRD, system design, task list) rather than conversing
- **Assembly line over discussion**: Sequential pipeline with clear handoffs rather than multi-round debate
- **Subscription over polling**: Agents receive only relevant messages, reducing noise
- **Executable verification**: Code execution provides ground-truth feedback, not just textual review

## Figures of Interest
- **Fig 1 (page 2):** SOP workflow diagram showing the five roles and their sequential handoffs, with parallel to human software development teams
- **Fig 2 (page 4):** Communication protocol (left: shared message pool with publish-subscribe; right: iterative programming with executable feedback showing the Engineer's debug loop)
- **Fig 3 (page 5):** Complete software development process showing concrete outputs of each agent for a 2048 game task
- **Fig 4 (page 7):** Pass@1 results on HumanEval and MBPP benchmarks

## Results Summary

### Code Generation Benchmarks
- HumanEval Pass@1: 85.9% (vs GPT-4 alone at 67.0%)
- MBPP Pass@1: 87.7% (vs GPT-4 alone at 67.0%)
- 100% task completion rate on SoftwareDev

### SoftwareDev Comparison (Table 1)
- MetaGPT executability: 3.75/4.0 (vs ChatDev 2.25)
- MetaGPT human revision cost: 0.83 (vs ChatDev 2.5)
- MetaGPT running time: 541s (vs ChatDev 762s)
- MetaGPT more code files (5.1 vs 1.9) and more total lines (251.4 vs 77.5)

### Ablation: Role Effectiveness (Table 3)
- Engineer only: 1.0 executability, 10 revisions needed
- + Product Manager: 2.0 executability, 6.5 revisions
- + Architect: 2.5 executability, 4.0 revisions
- + Project Manager: 2.0 executability, 3.5 revisions (interestingly lower without Architect)
- All roles: 4.0 executability, 2.5 revisions

### Executable Feedback Impact
- +4.2% Pass@1 on HumanEval
- +5.4% Pass@1 on MBPP
- Executability: 3.67 -> 3.75
- Human revision: 2.25 -> 0.83

## Limitations
- Each project executed independently (no cross-project learning in main paper, addressed in Appendix A as future work)
- Self-improvement mechanism only modifies role constraints, not communication protocols
- Higher token usage than ChatDev (31K vs 19K) due to structured document generation
- Evaluated only on software engineering tasks; transferability to other domains not validated
- Sequential pipeline may not capture creative iterative processes well

## Testable Properties
- Adding roles monotonically improves executability (Table 3 trend, with one exception)
- Adding roles monotonically decreases human revision cost
- Executable feedback should reduce human revision cost (2.25 -> 0.83 observed)
- Structured communication should produce fewer cascading hallucination errors than dialogue-based systems
- Subscription-based message filtering should reduce irrelevant context in agent prompts compared to broadcasting all messages

## Relevance to Project

### Directly Transferable Architecture Patterns

**1. SOP-Encoded Workflow for Story Generation:**
The sequential SOP pipeline maps naturally to story generation:
- Product Manager -> **Story Planner** (premise, themes, constraints, target audience)
- Architect -> **World Builder / Structure Designer** (world rules, character sheets, plot architecture, chapter structure)
- Project Manager -> **Chapter Planner** (chapter-by-chapter task decomposition, scene assignments)
- Engineer -> **Writer** (prose generation per chapter/scene)
- QA Engineer -> **Consistency Checker / Editor** (coherence validation, fact-checking against world bible)

**2. Structured Communication Over Dialogue:**
The key insight that structured artifacts (PRDs, designs) beat free-form dialogue is directly applicable. In story generation:
- Character sheets > "let's discuss the protagonist"
- Plot outlines with causal links > "what should happen next?"
- World bible entries > "remember that the magic system works like..."

**3. Shared Message Pool with Publish-Subscribe:**
For story generation, a shared scratchpad (as in Agents' Room) or message pool where:
- The Writer subscribes to chapter outlines and character sheets
- The Editor subscribes to draft chapters
- The Consistency Checker subscribes to world bible updates and draft text
- Avoids the n^2 communication problem of pairwise agent dialogue

**4. Executable Feedback Analog:**
The executable feedback loop (write code -> run -> check errors -> fix) maps to:
- Write chapter -> run consistency check (FACTTRACK/SCORE) -> check contradictions -> revise
- Write dialogue -> run character voice validator -> check style deviation -> revise
- The principle: ground generation in verifiable checks, not just textual review

**5. Dependency-Based Activation:**
Agents only activate when prerequisites are met. For story:
- Writer waits for chapter outline + relevant character sheets + world bible entries
- Editor waits for completed draft chapter
- Creates clean execution DAG without coordination overhead

### Comparison with Existing Collection Papers
- **vs Agents' Room** (Huot_2025): Both use shared communication (scratchpad vs message pool). MetaGPT's publish-subscribe is more selective than Agents' Room's shared scratchpad.
- **vs HoLLMwood** (Chen_2024): Both decompose into specialized roles. MetaGPT's structured artifacts contrast with HoLLMwood's XML-based messages.
- **vs CritiCS** (Bae_2024): CritiCS uses iterative critique loops; MetaGPT uses sequential pipeline. Different trade-offs for creativity vs consistency.
- **vs HAMLET** (Chen_2025): HAMLET's offline/online split parallels MetaGPT's planning/execution phases. Both use hierarchical decomposition.
- **vs CogWriter** (Wan_2025): CogWriter's planning/translating/reviewing maps to MetaGPT's PM/Engineer/QA pipeline. Similar cognitive-theory grounding.

## Open Questions
- [ ] How well does the sequential SOP pipeline work for creative tasks that benefit from iterative back-and-forth (vs. software's more linear flow)?
- [ ] Can the publish-subscribe mechanism be extended with priority/urgency levels for story-critical information (e.g., "character dies in chapter 3" should propagate immediately)?
- [ ] How to define "executable feedback" for prose quality - what is the story equivalent of "the code compiles and tests pass"?
- [ ] Would a hybrid approach (SOP pipeline for structure, iterative critique for prose quality) outperform pure sequential?
- [ ] The self-improvement mechanism in Appendix A (cross-project learning via handover feedback) could enable a story generation system to improve its prompts across multiple novels - how to implement this?

## Related Work Worth Reading
- Qian et al. 2023 - ChatDev: Communicative agents for software development (direct competitor, uses dialogue-based approach)
- Park et al. 2023 - Generative Agents (already in collection as Park_2023_GenerativeAgents)
- Li et al. 2023 - CAMEL: Communicative agents for "mind" exploration
- Zhuge et al. 2023 - NLSOM: Mindstorms in natural language-based societies of mind
- Chen et al. 2024 - S-agents: Self-organizing agents in open-ended environment

## Collection Cross-References

### Already in Collection
- [[Park_2023_GenerativeAgents]] — cited; generative agents simulation, MetaGPT draws on agent simulation concept
- [[Qian_2023_ChatDev]] — cited as primary competitor; dialogue-based vs SOP-based multi-agent communication
- [[Hong_2024_MetaGPT]] — later version of same paper (ICLR 2024 publication)

### New Leads (Not Yet in Collection)
- Li et al. (2023) — CAMEL: Communicative agents for "mind" exploration — role-playing multi-agent paradigm
- Zhuge et al. (2023) — NLSOM/Mindstorms — natural language society of mind, agent credit assignment

### Cited By (in Collection)
- [[Chen_2023_AutoAgents]] — references MetaGPT as baseline for multi-agent frameworks
- [[Huot_2025_AgentsRoomNarrativeGeneration]] — references as multi-agent framework comparison
- [[Qian_2023_ChatDev]] — references as related multi-agent work
- [[Bae_2024_CollectiveCritics]] — cites in multi-agent system context

### Conceptual Links (not citation-based)
**Multi-agent story generation architectures:**
- [[Huot_2025_AgentsRoomNarrativeGeneration]] — Agents' Room's shared scratchpad vs MetaGPT's publish-subscribe message pool — different communication patterns for coordinating specialized agents
- [[Chen_2024_HoLLMwood]] — HoLLMwood's Writer/Editor/Actor decomposition parallels MetaGPT's role pipeline but uses XML-based messages instead of structured artifacts
- [[Wan_2025_CogWriter]] — CogWriter's planning/translating/reviewing maps to MetaGPT's PM/Engineer/QA pipeline, both grounded in cognitive/process theory
- [[Chen_2025_HAMLET]] — HAMLET's offline/online split parallels MetaGPT's planning/execution phases with hierarchical decomposition
