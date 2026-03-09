# Abstract

## Original Text (Verbatim)

While accurately detecting and correcting factual contradictions in language model outputs has become increasingly important as their capabilities improve, doing so is highly challenging. We propose a novel method, FACTTRACK, for tracking atomic facts and addressing factual contradictions. Crucially, FACTTRACK also maintains time-aware validity intervals for each fact, allowing for change over time. At a high level, FACTTRACK consists of a four-step pipeline to update a world state data structure for each new event: (1) decompose the event into directional atomic facts; (2) determine the validity interval of each atomic fact using the world state; (3) detect contradictions with existing facts in the world state; and finally (4) add new facts to the world state and update existing atomic facts. When we apply FACTTRACK to contradiction detection on structured story outlines, we find that FACTTRACK using LLaMA2-7B-Chat substantially outperforms a fair baseline using LLaMA2-7B-Chat, and achieves performance comparable to a GPT4 baseline. Moreover, when using GPT4, FACTTRACK significantly outperforms the GPT4 baseline.

---

## Our Interpretation

The paper addresses the problem of detecting when LLM-generated story outlines contain contradictory facts -- for example, a character being in two places at once, or an event happening that should have been precluded by an earlier event. The key insight is that facts in narratives have temporal validity (a character's location can legitimately change between scenes), so the system tracks when each fact is valid rather than treating all facts as permanent, enabling it to distinguish real contradictions from normal state transitions. This is directly relevant to multi-agent story generation because it provides a concrete, implementable mechanism for catching consistency errors during or after hierarchical outline planning, which is where such errors are cheapest to fix.
