# MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework

**Authors:** Sirui Hong, Mingchen Zhuge, Jiaqi Chen, Xiawu Zheng, Yuheng Cheng, Ceyao Zhang, Jinlin Wang, Zili Wang, Steven Ka Shing Yau, Zijuan Lin, Liyang Zhou, Chenyu Ran, Lingfeng Xiao, Chenglin Wu, Jürgen Schmidhuber
**Year:** 2024
**Venue:** ICLR 2024
**DOI/URL:** https://arxiv.org/abs/2308.00352

## One-Sentence Summary
MetaGPT encodes Standardized Operating Procedures (SOPs) into LLM-based multi-agent collaboration, using structured communication interfaces, a shared message pool with publish-subscribe, and executable feedback to achieve state-of-the-art code generation while reducing hallucination from unstructured agent chatter.

## Problem Addressed
Existing LLM-based multi-agent systems (AutoGPT, LangChain, AgentVerse, ChatDev) use unconstrained natural language for inter-agent communication, leading to cascading hallucinations — like a game of telephone where each agent's errors compound. They also lack structured workflows, role specialization with formal outputs, and runtime verification mechanisms.

## Key Contributions

### 1. SOPs as Agent Coordination Mechanism
The central insight: human organizations use SOPs to coordinate specialists. MetaGPT encodes these into the multi-agent framework:
- Each role has a **profile** (name, role description, goal, constraints)
- Each role has specific **tools** (Product Manager gets web search; Engineer gets code execution)
- Each role produces **structured artifacts** (not free-form text) that serve as the interface to the next role
- The workflow is sequential and deterministic: PM → Architect → Project Manager → Engineer → QA Engineer

### 2. Five Agent Roles (Software Company SOP)

| Role | Input | Output (Structured Artifact) |
|------|-------|------------------------------|
| **Product Manager** | User requirement (one line) | PRD: Product Goals, User Stories, Competitive Analysis, Requirement Pool |
| **Architect** | PRD | System Design: File List, Data Structures, Interface Definitions, Program Call Flow |
| **Project Manager** | System Design | Tasks: task list with file assignments |
| **Engineer** | Tasks + System Design | Code: implementation files |
| **QA Engineer** | Code | Test Cases: unit tests |

### 3. Communication Protocol

**Shared Message Pool:**
- Global message pool where all agents publish structured messages
- Each message has: content, sender role, cause (triggering action), and routing info
- Agents **subscribe** to relevant messages based on their role profile — not all agents see all messages
- This prevents information overload while maintaining transparency

**Structured Communication Interfaces:**
- Agents communicate through **documents and diagrams**, not dialogue
- The Architect outputs system design documents, sequence flow diagrams
- This forces precision: you can't hallucinate vague requirements when you must output a concrete file list
- Key quote: "This reduces the risk of hallucinations caused by idle chatter between LLMs"

**Publish-Subscribe Mechanism:**
- Agents monitor the message pool for messages relevant to their role
- Messages can trigger actions or provide context
- An agent activates only after receiving all prerequisite dependencies

### 4. Executable Feedback Mechanism
- After Engineer generates code, it is **actually executed**
- Runtime errors are fed back to the Engineer with: historical code, PRD, system design, and error messages
- Engineer iteratively debugs using its own execution history and debugging memory
- Maximum 5 retries before giving up
- This is the key differentiator: code quality improves from 3.67 to 3.75 executability (scale 1-4), and human revision cost drops from 2.25 to 0.83

## Key Results

### Code Generation Benchmarks
| Benchmark | MetaGPT | GPT-4 (solo) | ChatDev |
|-----------|---------|--------------|---------|
| HumanEval Pass@1 | 85.9% | 67.0% | — |
| MBPP Pass@1 | 87.7% | — | — |

### SoftwareDev Benchmark (Table 1)
| Metric | ChatDev | MetaGPT w/o Feedback | MetaGPT |
|--------|---------|---------------------|---------|
| Executability (1-4) | 2.25 | 3.67 | **3.75** |
| Running Time (s) | 762 | 503 | 541 |
| Token Usage | 19,292 | 24,613 | 31,255 |
| Total Code Lines | 77.5 | 194.6 | **251.4** |
| Productivity (tokens/line) | 248.9 | 126.5 | **124.3** |
| Human Revision Cost | 2.5 | 2.25 | **0.83** |

### Ablation: Role Addition (Table 3)
| Configuration | #Agents | Executability | Revisions |
|--------------|---------|---------------|-----------|
| Engineer only | 1 | 1.0 | 10 |
| + Product Manager | 2 | 2.0 | 6.5 |
| + Architect | 3 | 2.5 | 4.0 |
| + Project Manager | 3 | 2.0 | 3.5 |
| All roles | 4 | **4.0** | **2.5** |

Each additional role consistently improves executability and reduces revision cost.

## Implementation Details
- Base LLM: GPT-4 (for all agent roles)
- All agents use ReAct-style behavior (Yao et al., 2022)
- Structured outputs enforced through prompt templates
- Message pool implemented as global shared memory
- 100% task completion rate on SoftwareDev benchmark
- Code available at: https://github.com/geekan/MetaGPT

## Relevance to Metanovel

### Directly Transferable Patterns

1. **SOP-based workflow**: The idea of encoding a writing process as an SOP with structured handoffs between agents maps directly to novel generation:
   - Premise Analyst → World Builder → Character Designer → Plot Architect → Chapter Planner → Chapter Writer → Consistency Checker → Quality Evaluator
   - Each agent produces a structured artifact (world bible, character sheets, chapter outline, prose draft, consistency report)

2. **Structured communication over free-form chat**: Instead of agents chatting about the story in natural language (which would hallucinate), each agent should produce a structured document:
   - World Builder produces a world bible (structured)
   - Character Designer produces character sheets (structured)
   - Plot Architect produces a hierarchical outline (structured)
   - Chapter Writer produces prose (the only free-form output)

3. **Publish-subscribe for selective context**: Not every agent needs every piece of information. The Chapter Writer needs the current chapter outline + relevant character sheets + world rules, not the full deliberation history of the Plot Architect. Subscription-based message routing solves this.

4. **Executable feedback analog**: For code, "executable" means "runs without errors." For fiction, the analog is consistency checking — does the chapter contradict established facts? FACTTRACK or SCORE could serve as the "runtime" that provides feedback to the Writer agent.

5. **Role ablation validates decomposition**: MetaGPT's ablation showing each role independently improves quality supports the multi-agent decomposition approach over monolithic generation.

### Key Differences from Story Generation
- Software has objective correctness (tests pass/fail); fiction quality is subjective
- Software SOPs are well-established; writing SOPs are less formalized (though our craft research reports provide the foundation)
- Code is modular and composable; narrative must flow continuously
- MetaGPT's sequential waterfall may be too rigid for creative work — story generation likely needs more iteration between planning and writing (as DOME demonstrates)

## Open Questions
- [ ] How would the SOP pattern handle the inherent ambiguity and subjectivity of creative writing?
- [ ] Could the publish-subscribe mechanism be extended to handle narrative state (character states, world facts) as a special message type?
- [ ] What is the right granularity of structured artifacts for story generation — too structured kills creativity, too free-form enables hallucination?
- [ ] How does the executable feedback pattern translate when there's no binary pass/fail criterion?

## Collection Cross-References

### Already in Collection
- [[Hong_2023_MetaGPT]] — earlier preprint version of the same work
- [[Park_2023_GenerativeAgents]] — cited; agent simulation concept
- [[Qian_2023_ChatDev]] — primary comparison baseline using chat-based multi-agent approach
- [[Qian_2024_ChatDev]] — later ChatDev version

### Cited By (in Collection)
- [[Chen_2023_AutoAgents]] — references MetaGPT as baseline
- [[Huot_2025_AgentsRoomNarrativeGeneration]] — references as multi-agent framework

### Conceptual Links (not citation-based)
- [[Wan_2025_CogWriter]] — CogWriter's cognitive writing theory pipeline (planning/translating/reviewing) parallels MetaGPT's SOP-based role pipeline
- [[Chen_2024_HoLLMwood]] — Writer/Editor/Actor role decomposition parallels MetaGPT's specialized agent roles
