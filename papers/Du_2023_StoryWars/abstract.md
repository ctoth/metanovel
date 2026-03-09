# Abstract

## Original Text (Verbatim)

Collaborative stories, which are texts created through the collaborative efforts of multiple authors with different writing styles and intentions, pose unique challenges for NLP models. Understanding and generating such stories remains an underexplored area due to the lack of open-domain corpora. To address this, we introduce STORYWARS, a new dataset of over 40,000 collaborative stories written by 9,400 different authors from an online platform. We design 12 task types, comprising 7 understanding and 5 generation task types, on STORYWARS, deriving 101 diverse story-related tasks in total as a multi-task benchmark covering fully-supervised, few-shot, and zero-shot scenarios. Furthermore, we present our instruction-tuned model, INSTRUCTSTORY, for the story tasks showing that instruction tuning, in addition to achieving superior results in zero-shot and few-shot scenarios, can also obtain the best performance on the fully-supervised tasks in STORYWARS, establishing strong multi-task benchmark performances on STORYWARS.

---

## Our Interpretation

This paper addresses the gap in NLP resources for multi-author collaborative storytelling by creating a large-scale dataset from a real collaborative writing platform where different users contribute chapters to shared stories. The key finding is that instruction tuning on a diverse mix of both understanding and generation tasks produces a model that generalizes well across all learning scenarios, including zero-shot transfer to unseen tasks. For story generation systems, this is relevant because it provides both a real-world benchmark for evaluating how well systems handle multi-author coherence (the core challenge of multi-agent generation) and a proven approach for building models that understand collaborative narrative structure.
