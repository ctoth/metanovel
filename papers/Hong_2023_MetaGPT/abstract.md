# Abstract

## Original Text (Verbatim)

Remarkable progress has been made on automated problem solving through societies of agents based on large language models (LLMs). Existing LLM-based multi-agent systems can already solve simple dialogue tasks. Solutions to more complex tasks, however, are complicated through logic inconsistencies due to cascading hallucinations caused by naively chaining LLMs. Here we introduce MetaGPT, an innovative meta-programming framework incorporating efficient human workflows into LLM-based multi-agent collaborations. MetaGPT encodes Standardized Operating Procedures (SOPs) into prompt sequences for more streamlined workflows, thus allowing agents with human-like domain expertise to verify intermediate results and reduce errors. MetaGPT utilizes an assembly line paradigm to assign diverse roles to various agents, efficiently breaking down complex tasks into subtasks involving many agents working together. On collaborative software engineering benchmarks, MetaGPT generates more coherent solutions than previous chat-based multi-agent systems.

---

## Our Interpretation

MetaGPT addresses the core problem that multi-agent LLM systems degrade when agents communicate through unstructured dialogue, causing hallucinations to cascade and compound across the chain. The key insight is that imposing structured communication protocols (structured documents, publish-subscribe message pools, dependency-based activation) inspired by real-world organizational SOPs dramatically reduces these errors. For story generation, this validates the architectural principle that specialized agents should exchange structured artifacts (character sheets, plot outlines, world bibles) through a shared message pool rather than engaging in free-form creative discussion, and that each agent should only activate when its prerequisite inputs are complete.
