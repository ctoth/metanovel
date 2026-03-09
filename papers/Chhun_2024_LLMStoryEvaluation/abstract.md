# Abstract

## Original Text (Verbatim)

Storytelling is an integral part of human experience and plays a crucial role in social interactions. Thus, Automatic Story Evaluation (ASE) and Generation (ASG) could benefit society in multiple ways, but they are challenging tasks which require high-level human abilities such as creativity, reasoning and deep understanding. Meanwhile, Large Language Models (LLM) now achieve state-of-the-art performance on many NLP tasks. In this paper, we study whether LLMs can be used as substitutes for human annotators for ASE. We perform an extensive analysis of the correlations between LLM ratings, other automatic measures, and human annotations, and we explore the influence of prompting on the results and the explainability of LLM behaviour. Most notably, we find that LLMs outperform current automatic measures for system-level evaluation but still struggle at providing satisfactory explanations for their answers.

---

## Our Interpretation

This paper asks whether LLMs can replace human judges for rating story quality, testing this across six criteria on over 1,000 stories. The key finding is a split verdict: LLMs are excellent at ranking which story generation *system* is better (system-level evaluation), outperforming all traditional metrics, but they cannot reliably judge individual story quality and their explanations frequently lack grounding in actual story content. For story generation projects, this means LLM-based evaluation is trustworthy for comparing generation approaches (A/B testing pipelines) but should not be relied upon as the sole quality signal for individual outputs.
