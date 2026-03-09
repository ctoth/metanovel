# Abstract

## Original Text (Verbatim)

We evaluate recent Large Language Models (LLMs) on the challenging task of summarizing short stories, which can be lengthy, and include nuanced subtext or scrambled timelines. Importantly, we work directly with authors to ensure that the stories have not been shared online (and therefore are unseen by the models), and to obtain informed evaluations of summary quality using judgments from the authors themselves. Through quantitative and qualitative analysis grounded in narrative theory, we compare GPT-4, Claude-2.1, and LLama-2-70B. We find that all three models make faithfulness mistakes in over 50% of summaries and struggle with specificity and interpretation of difficult subtext. We additionally demonstrate that LLM ratings and other automatic metrics for summary quality do not correlate well with the quality ratings from the writers.

---

## Our Interpretation

This paper tackles whether LLMs truly understand fiction by having them summarize unpublished short stories and then having the original authors grade the results across coverage, faithfulness, coherence, and thematic analysis. The key finding is that even the best models (GPT-4, Claude) make factual errors about character actions and emotions in more than half their summaries and fail to interpret subtext, metaphor, and unreliable narrators -- and critically, automated evaluation metrics and LLM self-evaluation cannot detect these failures. For story generation systems, this means that LLM-based quality critics cannot be trusted to catch faithfulness or analysis errors in generated narratives without calibration against human expert judgment.
