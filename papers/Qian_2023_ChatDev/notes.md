# ChatDev: Communicative Agents for Software Development

**Authors:** Chen Qian, Wei Liu, Hongzhang Liu, Nuo Chen, Yufan Dang, Jiahao Li, Cheng Yang, Weize Chen, Yusheng Su, Xin Cong, Juyuan Xu, Dahai Li, Zhiyuan Liu, Maosong Sun
**Year:** 2023 (arXiv v5: June 2024)
**Venue:** arXiv preprint 2307.07924
**DOI/URL:** https://arxiv.org/abs/2307.07924

## One-Sentence Summary
ChatDev is a chat-powered multi-agent software development framework where specialized LLM agents (CEO, CTO, programmer, tester, etc.) collaborate through a "chat chain" that decomposes the waterfall process into sequential atomic chat subtasks, using communicative dehallucination to reduce hallucinations and achieve end-to-end software generation from a single natural language requirement.

## Problem Addressed
Software development requires cooperation among members with diverse skills. Previous deep learning approaches improved specific phases independently, leading to technical inconsistencies and a fragmented development process. ChatDev proposes using LLM agents with natural language communication as a unifying bridge across all phases.

## Key Contributions
- **Chat chain architecture:** Decomposes the entire software development waterfall into a sequence of atomic chat subtasks, each handled by a pair of agents (instructor + assistant) in multi-turn dialogue
- **Communicative dehallucination:** Three mechanisms to reduce LLM hallucinations during agent communication -- role flipping for self-reflection, a "thought instruction" mechanism for task decomposition, and a specific instruction-response format that channels productive dialogue
- **Role specialization:** Agents assigned to roles like CEO, CTO, programmer, art designer, tester -- each with distinct system prompts defining their expertise and perspective
- **End-to-end software generation:** From a single natural language description to working software with code, documentation, and dependencies

## Core Architecture

### Chat Chain
The chat chain is the backbone of ChatDev. It organizes the entire development process as a sequential chain of chat subtasks:

1. **Phases:** Design -> Coding -> Testing (waterfall model phases)
2. **Subtasks within phases:**
   - Design phase: CEO + CTO discuss modality; CTO + Programmer discuss language/framework
   - Coding phase: CTO + Programmer generate code; Programmer + Programmer code completion
   - Testing phase: Programmer + Tester review code; Programmer + Tester debug
3. **Each subtask** is an atomic two-agent chat:
   - **Instructor** (I): Initiates instructions, guides the dialogue toward task completion
   - **Assistant** (A): Responds with solutions following instructions
   - Both share awareness of the current subtask context plus solutions from prior subtasks

### Formalization
- Chat chain: C = {P^1, P^2, ..., P^N_C} (sequence of phases)
- Each phase P^i = {T^1, T^2, ..., T^{N^i}} (sequence of subtasks)
- Each subtask: C(I, A) = {I -> A, A -> I_c} (instructor-assistant communication)
- Agents are instantiated: I = phi(LLM, P_I), A = phi(LLM, P_A) where phi is role customization via system prompts

### Key Principle: Solutions Flow Forward
Solutions from previous subtasks serve as bridges to the next phase, enabling smooth transitions. The approach continues until all subtasks are completed. This is conceptually simple but empirically powerful -- the chain-structured workflow guides agents on WHAT to communicate (task scope) and facilitates cooperation across natural and programming languages.

## Communication Protocol

### Instructor-Assistant Paradigm
Every subtask pairs an instructor with an assistant:
- Instructor provides directions, asks questions, gives feedback
- Assistant follows instructions, proposes solutions, responds to feedback
- Multi-turn dialogue continues until consensus or a termination condition

### Memory Management
Two types of memory:
- **Short-term memory (M_s):** Records current phase utterances; sustains context within a single phase
- **Long-term memory (M_l):** Leveraged to preserve contextual awareness across different phases

Formally, short-term memory at time t: M_s = {I_1^t, A_1^t, I_2^t, A_2^t, ...} collecting utterances up to time t.

The chat chain transmits solutions from previous phases as long-term memories M_l, integrating them at the start of the next phase to enable cross-phase context continuity.

### Cross-Phase Communication
P symbolizes a predetermined prompt that appears exclusively at the start of each phase. By sharing only the solutions of each subtask rather than entire communication history, ChatDev minimizes information overload while simultaneously facilitating cross-phase context continuity.

## Communicative Dehallucination

### The Problem
LLMs often produce coding hallucinations: incomplete implementations, vague descriptions, missing code segments, inconsistencies. In multi-agent chat, this manifests as role flipping, instruction repetition, and failure to achieve task completion.

### Three Mechanisms

1. **Thought Instruction:** When instructions require multiple adjustments, the assistant proactively seeks more specific information (e.g., the precise name of an external dependency) before delivering a final response. A vanilla communication pattern: I -> A, A -> I_c. The dehallucination version features a "role reversal" mechanism where the assistant can request clarification, and a modification suggestion step for iterative optimization.

2. **Instruction-Response Format:** Agents respond with specific markers. For code generation, the assistant begins responses with "<SOLUTION>". For testing, specific action markers guide the flow.

3. **Self-Reflection via Role Specialization:** Assigning roles such as "code reviewer for bug detection" enhances the chances of discovering code vulnerabilities; without such roles, feedback tends to be high-level, leading to limited adjustments by the programmer.

## Phase Breakdown

### Design Phase
- CEO + CTO: Determine software modality (e.g., GUI application, command-line tool)
- CTO + Programmer: Determine programming language, framework choices

### Coding Phase
- CTO + Programmer: Generate initial code based on design decisions
- Programmer + Programmer: Code completion (filling in implementation details)
- Further subdivided into: code writing subtasks and code completion subtasks

### Testing Phase
- Programmer + Tester: Code review (static testing)
- Programmer + Tester: System testing (dynamic testing)
- The testing phase is segmented into code review and system testing
- Multi-round reviewing process where reviewer agents suggest modifications across categories (Missing Code Segments, Missing Dependencies, Method Not Implemented, etc.)

## Key Results

### Overall Performance (Table 1)
Evaluated on SRDD (Software Requirement Description Dataset) of 70 software tasks across 7 areas: Education, Work, Life, Game, Creation (each with 10 subcategories, 30 unique task prompts).

| Method | Completeness | Executability | Consistency | Quality |
|--------|-------------|---------------|-------------|---------|
| GPT-Engineer | 0.5022 | 0.3583 | 0.7887 | 0.1419 |
| MetaGPT | 0.4834 | 0.4145 | 0.7601 | 0.1523 |
| **ChatDev** | **0.5600** | **0.8800** | **0.8021** | **0.3953** |

ChatDev significantly outperforms baselines on executability (0.88 vs 0.41) and quality (0.40 vs 0.15).

### Pairwise Evaluation (Table 2)
Against GPT-Engineer and MetaGPT with both GPT-4 and human evaluators:
- ChatDev consistently outperforms both baselines
- Higher average win rates with both GPT-4 and human evaluations

### Software Statistics (Table 3)
- Average duration: 148.21 seconds per software
- Average tokens consumed: 22,949.44
- Average files generated: 3.90
- Average lines of code: 144.34

### Ablation Study (Table 4)
Removing any component degrades performance:
- Without Coding phase: Quality drops from 0.3953 to 0.2512
- Without Testing phase: Quality relatively stable but consistency drops
- Without CDH (communicative dehallucination): Quality drops to 0.3953 -> significance confirmed
- Without Roles: Quality drops, confirming role assignment matters

### Communication Analysis (Figure 3)
- Natural language dominates at 57.20% of communications
- Programming language at 42.80%
- Natural language plays crucial role in design; programming language in debugging
- Communication breakdown by category: Coding (code completion, code review, system testing), Design, Data Management, UI/UX, etc.

### Testing Phase Analysis (Figures 4, 5)
- Multi-round review process shows consistent decrease in errors
- Most frequent suggestion: "ModuleNotFound" (45.76%), followed by "NameError" and "ImportError"
- The likelihood of successful compilation at each step is generally higher than encountering errors
- Communicative dehallucination effectively resolves certain errors through "compilation success" after code changes

## Limitations (as stated by authors)
- Capabilities of autonomous agents in software production might be overestimated
- Agents often implement simple logic, resulting in low information density
- Without clear, detailed requirements, agents struggle to grasp task ideas
- Vague guidelines lead to basic representations
- Compared to single-agent approaches, multi-agent requires more tokens and time
- Future research should consider additional factors: robustness, safety, user-friendliness
- These technologies are more suitable for prototype systems than complete real-world applications

## Relevance to Metanovel (Story Generation)

### Directly Transferable Patterns

1. **Chat Chain as Pipeline Architecture:** The chat chain maps directly to a story generation pipeline. Instead of Design -> Coding -> Testing, a story system could use Premise -> Outline -> Characters -> Drafting -> Revision -> Editing. Each phase decomposes into instructor-assistant subtask pairs (e.g., Story Planner + Character Developer discuss character arcs).

2. **Instructor-Assistant Pair Pattern:** The two-agent dialogue per subtask is a clean, modular communication primitive. For story generation: a Director (instructor) could guide a Writer (assistant) through scene drafting, while a Critic (instructor) could guide a Writer (assistant) through revision.

3. **Phase-Based Solution Passing:** ChatDev's mechanism of passing solutions (not full dialogue) between phases as long-term memory is directly applicable to passing outlines, character sheets, and world-building documents between story generation stages without overwhelming context windows.

4. **Communicative Dehallucination for Narrative Consistency:** The thought instruction mechanism (assistant requests clarification before acting) maps to a Writer agent asking a Continuity Checker to verify facts before writing a scene. Self-reflection via role specialization maps to assigning a "plot hole detector" role during revision.

5. **Role Specialization:** ChatDev shows that assigning specific roles (CEO, CTO, Programmer, Tester) with distinct system prompts significantly improves output quality. For stories: Premise Designer, Worldbuilder, Character Developer, Outline Planner, Prose Writer, Dialogue Writer, Continuity Editor, Style Editor.

6. **Sequential Chain with Cross-Phase Memory:** The short-term (within-phase) and long-term (cross-phase) memory distinction is directly applicable to chapter-level vs. novel-level context management.

### Key Differences to Account For
- Software has executable verification (tests pass/fail); stories require subjective quality evaluation
- ChatDev subtasks have clear completion criteria (code compiles); story subtasks need different termination signals (quality thresholds, revision round limits)
- Code is largely deterministic in correctness; narrative quality is multidimensional and subjective
- ChatDev's chat chain is strictly sequential; story generation may benefit from more flexible orchestration (revisiting earlier phases based on later discoveries)

### Architectural Insight
The paper's most important finding for story generation is that the **chat chain structure itself** -- decomposing a complex creative task into a sequence of two-agent dialogues with structured handoffs -- is sufficient to produce substantially better results than monolithic or single-agent approaches. The quality improvement comes from the decomposition and communication protocol, not from any single agent being particularly capable.

## Open Questions
- [ ] How would the chat chain pattern adapt to non-sequential story generation (e.g., discovering a plot hole in chapter 5 that requires revising the outline)?
- [ ] Can the instructor-assistant pair pattern be extended to multi-party conversations for story brainstorming?
- [ ] How does the communicative dehallucination mechanism compare to the critic-revise loops in CritiCS and HoLLMwood?
- [ ] Would the "solutions only" cross-phase memory approach lose important narrative nuance that full dialogue history would preserve?

## Collection Cross-References

### Already in Collection
- **Chen_2023_AutoAgents** -- Dynamic agent generation framework; ChatDev uses predefined roles while AutoAgents generates them dynamically. Both demonstrate multi-agent collaboration improves over single-agent approaches.
- **Chen_2024_HoLLMwood** -- Multi-agent screenwriting with Writer/Editor/Actor roles. HoLLMwood's iterative feedback-revision loop is similar to ChatDev's testing phase dialogue pattern.
- **Huot_2025_AgentsRoomNarrativeGeneration** -- Agents' Room uses a scratchpad for inter-agent communication; ChatDev uses solution passing between phases. Both decompose complex generation into specialized agent subtasks.
- **Han_2024_IBSEN** -- Director-Actor framework for drama. ChatDev's instructor-assistant pattern parallels IBSEN's director-actor communication.

### Now in Collection (previously listed as leads)
- [[Hong_2023_MetaGPT]] / [[Hong_2024_MetaGPT]] — multi-agent collaborative framework with SOPs; direct ChatDev competitor using structured artifacts instead of dialogue-based communication, achieving comparable results through a different coordination paradigm

### New Leads (Not Yet in Collection)
- **Osika (2023) - GPT-Engineer** -- Single-agent baseline for code generation. Useful as comparison point.
- **Li et al. (2023a) - CAMEL** -- Communicative agents for "mind" exploration of large-scale language model society. Foundational work on instructor-assistant agent communication that ChatDev builds upon.
