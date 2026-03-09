# Abstract

## Original Text (Verbatim)

Recent research has increasingly focused on evaluating large language models' (LLMs) alignment with diverse human values and preferences, particularly for open-ended tasks like story generation. Traditional evaluation metrics rely heavily on lexical similarity with human-written references, often showing poor correlation with human judgments and failing to account for alignment with the diversity of human preferences. To address these challenges, we introduce PERSE, an interpretable evaluation framework designed to assess alignment with specific human preferences. It is tuned to infer specific preferences from an in-context personal profile and evaluate the alignment between the generated content and personal preferences. PERSE enhances interpretability by providing detailed comments and fine-grained scoring, facilitating more personalized content generation. Our 13B LLaMA-2-based PERSE shows a 15.8% increase in Kendall correlation and a 13.7% rise in accuracy with zero-shot reviewers compared to GPT-4. It also outperforms GPT-4 by 46.01% in Kendall correlation on new domains, indicating its transferability.

---

## Our Interpretation

The paper addresses a fundamental limitation of LLM evaluation: the assumption that there is one "correct" assessment of generated text, when in reality different readers have legitimately different preferences. PerSE solves this by learning to predict what a specific reviewer would think, given a small sample of their past reviews. For story generation evaluation, this means we can build evaluators that assess whether generated stories satisfy specific reader preferences rather than applying a generic quality standard, while the contamination analysis warns that LLM-based evaluation scores on known benchmarks may be dramatically inflated by memorization.
