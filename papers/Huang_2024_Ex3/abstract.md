# Abstract

## Original Text (Verbatim)

Generating long-term texts such as novels using artificial intelligence has always been a challenge. A common approach is to use large language models (LLMs) to construct a hierarchical framework that first plans and then writes. Despite the fact that the generated novels reach a sufficient length, they exhibit poor logical coherence and appeal in their plots and deficiencies in character and event depiction, ultimately compromising the overall narrative quality. In this paper, we propose a method named Extracting Excelsior and Expanding. Ex3 initially extracts structure information from raw novel data. By combining this structure information with the novel data, an instruction-following dataset is meticulously crafted. This dataset is then utilized to fine-tune the LLM, aiming for excelsior generation performance. In the final stage, a tree-like expansion method is deployed to facilitate the generation of arbitrarily long novels. Evaluation against previous methods showcases Ex3's ability to produce higher-quality long-form novels.

---

## Our Interpretation

The paper addresses the gap between current plan-then-write novel generation systems and human-quality fiction: existing approaches produce long enough text but fail on coherence, characterization, and natural language style. Ex3's key insight is that LLMs should learn narrative planning and writing from actual human novels (extract outlines from existing books, then train on those outline-text pairs) rather than relying on generic prompting. For story generation systems, this provides a concrete, reproducible pipeline for building domain-adapted writing models that learn both structural planning and genre-specific prose style from any fiction corpus.
