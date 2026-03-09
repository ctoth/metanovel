# Abstract

## Original Text (Verbatim)

Large Language Models (LLMs) have achieved remarkable success in various natural language processing tasks, yet their ability to generate long-form content remains poorly understood and evaluated. Our analysis reveals that current LLMs struggle with length requirements and information density in long-text generation, with performance deteriorating as text length increases. To quantitatively locate such a performance degradation and provide further insights on model development, we present LongEval, a benchmark that evaluates long-text generation through both direct and plan-based generation paradigms, inspired by cognitive and linguistic writing models. The comprehensive experiments in this work reveal interesting findings such as that while model size correlates with generation ability, the small-scale model (e.g., LongWriter), well-trained on long texts, has comparable performance. All code and datasets are released in https://github.com/Wusiwei0410/LongEval.

---

## Our Interpretation

This paper tackles the gap in evaluating how well LLMs can *generate* long documents (as opposed to merely *understanding* long contexts). The authors build a benchmark with 166 real human-written documents and test whether LLMs can reproduce them given structured content plans, finding that plan-based section-by-section generation vastly outperforms one-shot direct generation, and that all models struggle severely with length control beyond 1K words. For story generation systems that rely on hierarchical planning, this provides both empirical justification for the plan-based approach and a reusable evaluation framework with concrete metrics for content fidelity, redundancy, consistency, and domain-specific quality.
