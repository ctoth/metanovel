# Abstract

## Original Text (Verbatim)

We consider the problem of automatically generating longer stories of over two thousand words. Compared to prior work on shorter stories, long-range plot coherence and relevance are more central challenges here. We propose the Recursive Reprompting and Revision framework (Re3) to address these challenges by (a) prompting a general-purpose language model to construct a structured overarching plan, and (b) generating story passages by repeatedly injecting contextual information from both the plan and current story state into a language model prompt. We then revise by (c) reranking different continuations for plot coherence and premise relevance, and finally (d) editing the best continuation for factual consistency. Compared to similar-length stories generated directly from the same base model, human evaluators judged substantially more of Re3's stories as having a coherent overarching plot (by 14% absolute increase), and relevant to the given initial premise (by 20%).

---

## Our Interpretation

Re3 tackles the specific challenge of generating stories at 2000+ words -- a length regime where maintaining plot coherence and premise relevance becomes qualitatively harder than in short story generation. The key innovation is "recursive reprompting": rather than feeding a fixed prompt, the system dynamically recomposes the prompt at each generation step by selecting the most relevant pieces of the plan and story state, combined with trained rerankers that filter continuations for coherence and relevance. This paper is foundational to the metanovel project as the most-cited baseline for long-form story generation, establishing the plan-draft-revise pipeline pattern that DOME, HoLLMwood, Agents' Room, and other multi-agent systems in the collection build upon.
