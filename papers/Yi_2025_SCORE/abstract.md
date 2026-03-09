# Abstract

## Original Text (Verbatim)

Large Language Models (LLMs) can generate creative and engaging narratives from user-specified input, but maintaining coherence and emotional depth throughout these AI-generated stories remains a challenge. In this work, we propose SCORE, a framework for Story Coherence and Retrieval Enhancement, designed to detect and resolve narrative inconsistencies. By tracking key item statuses and generating episode summaries, SCORE uses a Retrieval-Augmented Generation (RAG) approach to identify related episodes and enhance the overall story structure. Experimental results from testing multiple LLM-generated stories demonstrate that SCORE significantly improves the consistency and stability of narrative coherence compared to baseline GPT models, providing a more robust method for evaluating and refining AI-generated narratives.

---

## Our Interpretation

SCORE addresses the problem of narrative continuity breakdown in AI-generated episodic stories -- specifically, items reappearing after being destroyed and emotional tone shifting abruptly between episodes. The framework takes a practical engineering approach: track item states explicitly, summarize episodes structurally, embed everything in a vector store, and retrieve relevant context when evaluating or generating new episodes. For story generation, the key insight is that even simple explicit state tracking (active/lost/destroyed for key items) provides the largest coherence improvement, suggesting that external state management is more impactful than sophisticated retrieval when maintaining narrative consistency.