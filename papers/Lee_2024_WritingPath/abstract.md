# Abstract

## Original Text (Verbatim)

Large Language Models (LLMs) have impacted the writing process, enhancing productivity by collaborating with humans in content creation platforms. However, generating high-quality, user-aligned text to satisfy real-world content creation needs remains challenging. We propose WritingPath, a framework that uses explicit outlines to guide LLMs in generating goal-oriented, high-quality text. Our approach draws inspiration from structured writing planning and reasoning paths, focusing on reflecting user intentions throughout the writing process. To validate our approach in real-world scenarios, we construct a diverse dataset from unstructured blog posts to benchmark writing performance and introduce a comprehensive evaluation framework assessing the quality of outlines and generated texts. Our evaluations with various LLMs demonstrate that the WritingPath approach significantly enhances text quality according to evaluations by both LLMs and professional writers.

---

## Our Interpretation

The paper addresses the gap between what users want and what LLMs produce in content creation by introducing a structured, outline-first writing pipeline that mirrors how human writers plan before writing. The key finding is that progressively enriching outlines (metadata -> initial outline -> information browsing -> augmented outline) leads to monotonically improving text quality, validated both by automated metrics and professional human writers across 4,500 blog post instances. For story generation, this validates the plan-then-write paradigm and provides both a concrete 5-step pipeline architecture and a reusable 7-aspect evaluation framework (CheckEval) that could be adapted for narrative quality assessment.
