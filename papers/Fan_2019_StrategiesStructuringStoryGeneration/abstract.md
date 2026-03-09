# Abstract

## Original Text (Verbatim)

Writers often rely on plans or sketches to write long stories, but most current language models generate word by word from left to right. We explore coarse-to-fine models for creating narrative texts of several hundred words, and introduce new models which decompose stories by abstracting over actions and entities. The model first generates the predicate-argument structure of the text, where different mentions of the same entity are marked with placeholder tokens. It then generates a surface realization of the predicate-argument structure, and finally replaces the entity placeholders with context-sensitive names and references. Human judges prefer the stories from our models to a wide range of previous approaches to hierarchical text generation. Extensive analysis shows that our methods can help improve the diversity and coherence of events and entities in generated stories.

---

## Our Interpretation

This is the follow-up to Fan et al. 2018 that moves from premise-based to action-plan-based story decomposition, establishing that SRL predicate-argument structures are the most effective intermediate planning representation for story generation. The entity anonymization-then-resolution pattern is a practical engineering solution to character consistency that could be applied at novel scale, and the systematic comparison of decomposition strategies provides empirical grounding for choosing planning granularity in hierarchical generation systems.
