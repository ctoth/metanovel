# Abstract

## Original Text (Verbatim)

Evaluating creative text such as human-written stories has always been a challenging task -- owing to the subjectivity of multi-annotator ratings. To mimic the thinking process of humans, chain of thought (Wei et al., 2023) (CoT) generates free-text explanations that help guide a model's predictions and Self-Consistency (Wang et al., 2022) (SC) marginalizes predictions over multiple generated explanations. In this study, we discover that the widely-used self-consistency reasoning methods cause suboptimal results due to an objective mismatch between generating "fluent-looking" explanations vs. actually leading to a good rating prediction for an aspect of a story. To overcome this challenge, we propose Chain-of-Keywords (CoKe), that generates a sequence of keywords before generating a free-text rationale, that guide the rating prediction of our readers/annotator language model. Then, we generate a diverse set of such keywords, and aggregate the scores corresponding to these generations. On the StoryER dataset, CoKe based on our small fine-tuned evaluation models not only reach human-level performance and significantly outperform GPT-4 with a 2x boost in correlation with human annotators, but also requires drastically less number of parameters.

---

## Our Interpretation

This paper tackles the problem of automatically evaluating stories on fine-grained aspects (like character development, endings, scene descriptions) where human annotators naturally disagree. The authors discover that standard chain-of-thought reasoning actually hurts evaluation accuracy because the model optimizes for generating plausible-sounding explanations rather than accurate scores, and their solution -- generating keywords first as an intermediate step before rationales -- achieves human-level correlation with a model 58x smaller than GPT-3.5. For story generation systems, this provides a practical, cost-effective evaluation approach that can score generated narratives on specific quality dimensions during development iteration, replacing expensive GPT-4 judging with fine-tuned small models that actually perform better.
