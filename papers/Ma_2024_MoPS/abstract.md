# Abstract

## Original Text (Verbatim)

A story premise succinctly defines a story's main idea, foundation, and trajectory. It serves as the initial trigger in automatic story generation. Existing sources of story premises are limited by a lack of diversity, uneven quality, and high costs that make them difficult to scale. In response, we introduce Modular Story Premise Synthesis (MoPS) which breaks down story premises into modules like background and persona for automated design and generation. MoPS consists of three phases: (1) Pre-collect a consistent set of candidates for each module to form a nested dictionary. (2) Extract a key path from the nested dictionary as the premise design. (3) Instruct an LLM to integrate the design into a coherent premise sentence. Thorough evaluations demonstrate that our synthesized premises excel in diversity, fascination, completeness, and originality compared to those induced from large language models and captured from public story datasets. Similarly, the extended novels and scripts generated from our premises also exhibit higher quality. In supplementary materials, we provide the MoPS code suite, along with 7.6k generated premises and 1k extended stories. Code: https://github.com/GAIR-NLP/MoPS.

---

## Our Interpretation

MoPS tackles the problem of generating diverse, high-quality story premises at scale -- the "seed" from which automatic story generation begins. Rather than asking an LLM to invent premises from scratch (which produces repetitive output) or extracting them from existing datasets (which yields inconsistent quality), MoPS decomposes premises into modular components and combinatorially assembles them, achieving both diversity through combination and quality through structured dependency. For story generation systems, this provides a practical upstream pipeline for producing the diverse narrative starting points needed to generate varied, engaging stories.