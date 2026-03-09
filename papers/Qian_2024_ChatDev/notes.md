# ChatDev: Implementation Notes

## Core Architecture

ChatDev is a multi-agent software development framework organized around two key innovations:
1. **Chat Chain** — what to communicate (phase decomposition + sequential subtask chaining)
2. **Communicative Dehallucination** — how to communicate (role-playing + structured formats to reduce hallucination)

## Chat Chain Design

### Phase Decomposition
The software development lifecycle is segmented into **three sequential phases**:
- **Design** (subtasks: CEO-CTO design discussions)
- **Coding** (subtasks: CTO-Programmer coding, Programmer-Programmer code completion)
- **Testing** (subtasks: Programmer-Reviewer code review, Programmer-Tester system testing)

### Chain Structure
- Each phase is broken into **atomic subtasks**
- Each subtask is a **two-agent chat** (instructor + assistant)
- Solutions from previous subtasks serve as **bridges** to the next phase
- This continues until all subtasks are completed
- The chain is formalized as: C = {P^1, P^2, ..., P^N(C)} where each P is a phase containing subtasks T

### Subtask Communication Pattern
In every subtask:
- Two agents with specialized roles
- **Instructor** (I) initiates instructions, guides discourse toward subtask completion
- **Assistant** (A) adheres to instructions and responds with solutions
- They engage in **multi-turn dialogue** until consensus
- Extract solutions from the dialogue text (e.g., defining a function point → creating code)

**Key formula:** C(I, A) = {I → A, A → I}

### Role Assignment
Roles are assigned via **inception prompting** — system prompts that define the agent's persona:
- I = φ(LLM, P_i) — instructor with role customization φ
- A = φ(LLM, P_a) — assistant with role customization
- System prompts cover: overview of objectives, current subtask, specialized roles, termination conditions, constraints to avoid undesirable behaviors

## Communicative Dehallucination

### Problem
LLMs produce "coding hallucinations" — incomplete implementations, unexecutable code, inconsistencies that don't meet requirements. This happens because:
- Assistants struggle to follow instructions due to vagueness
- Instructions require multiple adjustments to achieve completion
- Simply exchanging responses cannot achieve effective multi-turn task-oriented communication

### Solution: Structured Communication Formats

**For the instructor — "role reversal":**
- The communicative dehallucination mechanism features a "role reversal" where the instructor proactively seeks specific information (e.g., the precise name of an external dependency, a related class to check)
- After the assistant provides a specific modification suggestion, the assistant proceeds to perform precise optimization

**Instruction-response format:**
```
I → A, A → I_c
```
Where I_c is a "communicative" response — not just content, but structured to reduce ambiguity.

**For termination — "<CONCLUSION>" token:**
- Chat begins with responses back and forth
- When consensus reached, responses include `<CONCLUSION>` marker
- This signals subtask completion

## Memory Architecture

### Two-tier Memory System
1. **Short-term memory** — current phase utterances, sustains continuity of dialogue within a single phase
2. **Long-term memory** — leveraged to preserve contextual awareness across different phases

**Short-term memory formally:**
- M_i collects utterances up to time i as: M_i = {U_1^I, U_1^A, U_2^I, U_2^A, ..., U_i^I, U_i^A}
- Upper limit |M_i^t| on number of communications per subtask

**Cross-phase memory (P symbolizes a predetermined prompt):**
- The chat chain only transmits solutions from previous phases as long-term memories M_δ
- Integrates them at the start of the next phase
- Enables cross-phase transmission of long dialogues

**Formal cross-phase memory equations:**
```
I_1^t+1 = M^t ⊕ P_I^t+1    (instructor sees solutions from previous phases)
A_1^t+1 = M^t ⊕ P_A^t+1    (assistant sees solutions from previous phases)
```

Where M^t = {M_δ^1, M_δ^2, ..., M_δ^t} is accumulated solutions from all previous phases.

## Phases and Roles in Detail

### Design Phase
- **CEO + CTO**: Discuss high-level design based on task requirements
- Output: Design decisions in natural language

### Coding Phase
- **CTO + Programmer**: Code generation from design
- **Programmer + Programmer**: Code completion (filling in gaps)
- Output: Source code files

### Testing Phase
- **Reviewer + Programmer**: Code review (static analysis via dialogue)
- **Tester + Programmer**: System testing (dynamic testing via code execution)
- Output: Refined, tested code

### Communication Language by Phase
- **Design**: Natural language (57.20% of all communication)
- **Coding**: Mix of natural and programming language
- **Testing**: Programming language dominates
- Natural language communication plays a crucial role in design; programming language proves helpful in debugging

## Quality Assurance Mechanisms

### Code Review (Static)
- Reviewer agent examines code through multi-turn dialogue
- Most common issue: "Method Not Implemented" (34.85% of review discussions)
- Also catches: missing code segments, placeholder tags, configuration issues
- Reviewer suggestions follow a Sankey diagram pattern — most errors persist and transform into different errors across rounds, with a natural decrease in total issues

### System Testing (Dynamic)
- Tester agent runs code and reports results
- Multi-round testing process visualized as Sankey diagrams
- Successful compilation at each step is generally higher than encountering errors
- Most frequent error: "ModuleNotFound" (45.76%), followed by "NameError" and "ImportError"
- The communicative dehallucination mechanism effectively resolves certain errors, frequently resulting in "compilation success" after code changes
- Significantly low chance of returning to an error state from a successful compilation

### Thought Instruction Mechanism
- When instructor provides a specific modification suggestion, assistant proceeds to perform precise optimization
- This is more effective than vague instructions

## Evaluation Results

### Metrics (4 dimensions)
1. **Completeness** — percentage of software that compiles successfully and runs correctly
2. **Executability** — percentage of software that compiles and runs directly (higher = better)
3. **Consistency** — cosine distance between semantic embeddings of requirements and generated software (lower = better match)
4. **Quality** — comprehensive metric multiplying completeness^2 * executability * consistency

### Performance
| Method | Completeness | Executability | Consistency | Quality |
|--------|-------------|---------------|-------------|---------|
| GPT-Engineer | 0.5022 | 0.3583 | 0.7887 | 0.1419 |
| MetaGPT | 0.4834 | 0.4145 | 0.7601 | 0.1523 |
| ChatDev | **0.5600** | **0.8800** | **0.8021** | **0.3953** |

ChatDev's executability (0.88) dramatically exceeds baselines — the multi-phase communication and dehallucination mechanism are the key differentiators.

### Ablation Study
| Variant | Completeness | Executability | Consistency | Quality |
|---------|-------------|---------------|-------------|---------|
| Full ChatDev | 0.5600 | 0.8800 | 0.8021 | 0.3953 |
| -Coding | 0.6180 | 0.7780 | 0.9078 | 0.2512 |
| -Complete | **0.6420** | 0.7400 | 0.8810 | - |
| -Testing | 0.5600 | 0.8800 | 0.8021 | 0.3953 |
| -CDH | 0.4750 | 0.6400 | 0.7783 | 0.3953 |
| -Roles | 0.4500 | 0.5800 | 0.7513 | 0.2213 |

Key findings:
- **Removing roles (-Roles)** has the largest negative impact — assigning specialized roles is critical
- **Removing CDH (communicative dehallucination)** significantly hurts executability
- **Quality steadily rises with each step** — each phase contributes incrementally

### Software Statistics
| Method | Duration(s) | #Tokens | #Files | #Lines |
|--------|-----------|---------|--------|--------|
| GPT-Engineer | 154,000 | 7,182,533 | 3,3425 | 70,3041 |
| MetaGPT | 70,000 | 29,278,930 | 4,4215 | 153,3000 |
| ChatDev | 148,2148 | 22,949,4450 | 4,3900 | 144,3490 |

## Transferable Patterns for Story Generation

### 1. Chat Chain → Narrative Pipeline
The chat chain pattern maps directly to story generation phases:
- **Design** → Premise/World/Character planning (Planner + WorldBuilder)
- **Coding** → Outline expansion + Draft writing (Outliner + Writer)
- **Testing** → Consistency checking + Quality review (Reviewer + Editor)

Each phase is a two-agent dialogue with structured handoff.

### 2. Role-Playing Communication
- Inception prompting for specialized agent roles works identically for narrative roles
- The system prompt defines: role expertise, current phase objectives, termination conditions, quality constraints
- The instructor-assistant pattern provides natural mapping to Director-Writer, Editor-Writer, Critic-Author dynamics

### 3. Communicative Dehallucination → Narrative Consistency
- The "role reversal" mechanism (instructor proactively seeking specific information) maps to an Editor asking a Writer specific questions about character motivation, timeline consistency, etc.
- The `<CONCLUSION>` termination marker maps to consensus signals in iterative revision
- Structured instruction-response formats prevent vague feedback loops

### 4. Memory Architecture → Story Context Management
- **Short-term memory** = current chapter/scene context
- **Long-term memory** = accumulated story state (character arcs, world facts, plot points)
- Cross-phase solution passing = outline → draft → revision pipeline with accumulated artifacts
- The P (predetermined prompt) + M_δ (accumulated solutions) pattern is directly reusable

### 5. Phase-Based Quality Assurance
- Static review (code review → narrative consistency review)
- Dynamic testing (execution testing → reader simulation / coherence checking)
- Multi-round review with diminishing returns — the Sankey diagram analysis shows errors transform rather than disappear, suggesting iterative review with different criteria per round

### 6. Key Insight: Dual-Agent Simplicity
ChatDev deliberately uses **only two agents per subtask** rather than complex multi-agent topologies. This:
- Simplifies communication (avoids consensus problems)
- Makes each interaction focused and tractable
- Chains complexity through sequence rather than parallelism
- Solutions flow forward as context bridges

This is a strong argument for pairwise agent interactions over group discussions in narrative generation.

## Collection Cross-References

### Already in Collection
- [[Qian_2023_ChatDev]] — earlier version of the same ChatDev system
- [[Hong_2023_MetaGPT]] — primary competitor using SOP-based structured communication vs ChatDev's dialogue-based approach
- [[Hong_2024_MetaGPT]] — later MetaGPT version
- [[Park_2023_GenerativeAgents]] — generative agents simulation influencing multi-agent design
- [[Chen_2023_AutoAgents]] — dynamic agent generation framework, alternative multi-agent approach

### Cited By (in Collection)
- [[Bai_2024_LongWriter]] — references ChatDev as multi-agent decomposition example
- [[Gurung_2025_ReasonLongStory]] — cites in multi-agent context
- [[Wang_2024_ASPStoryGeneration]] — references as multi-agent baseline
- [[Wan_2025_CogWriter]] — cites as multi-agent framework

### Conceptual Links (not citation-based)
- [[Bae_2024_CollectiveCritics]] — CritiCS's multi-critic revision loop vs ChatDev's dual-agent dialogue pattern — different approaches to quality assurance through iterative refinement
- [[Chen_2024_HoLLMwood]] — HoLLMwood's Writer/Editor/Actor screenplay framework is the story-generation analog of ChatDev's phased dual-agent pipeline
