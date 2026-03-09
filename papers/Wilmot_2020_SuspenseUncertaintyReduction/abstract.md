# Abstract

## Original Text (Verbatim)

Suspense is a crucial ingredient of narrative fiction, engaging readers and making stories compelling. While there is a vast theoretical literature on suspense, it is computationally not well understood. We compare two ways for modelling suspense: surprise, a backward-looking measure of how unexpected the current state is given the story so far; and uncertainty reduction, a forward-looking measure of how unexpected the continuation of the story is. Both can be computed either directly over story representations or over their probability distributions. We propose a hierarchical language model that encodes stories and computes surprise and uncertainty reduction. Evaluating against short stories annotated with human suspense judgements, we find that uncertainty reduction over representations is the best predictor, resulting in near human accuracy. We also show that uncertainty reduction can be used to predict suspenseful events in movie synopses.

---

## Our Interpretation

This paper tackles the question of how to computationally measure suspense in written stories at the sentence level, comparing backward-looking "how surprising was this?" with forward-looking "how much did this change what I expect next?" measures. The key finding is that forward-looking uncertainty reduction computed over neural story embeddings (not probability distributions) best predicts human suspense judgments, achieving correlation statistically indistinguishable from inter-annotator agreement. This is directly relevant to the metanovel project as it provides both an automatic evaluation metric for tension curves in generated prose and a theoretical grounding (uncertainty reduction, not surprise, drives suspense) that can inform how story generation systems control narrative tension at the sentence level.
