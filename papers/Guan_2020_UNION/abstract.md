# Abstract

## Original Text (Verbatim)

Despite the success of existing referenced metrics (e.g., BLEU and MoverScore), they correlate poorly with human judgments for open-ended text generation including story or dialog generation because of the notorious one-to-many issue: there are many plausible outputs for the same input, which may differ substantially in literal or semantics from the limited number of given references. To alleviate this issue, we propose UNION, a learnable UNreferenced metrIc for evaluating Open-eNded story generation, which measures the quality of a generated story without any reference. Built on top of BERT, UNION is trained to distinguish human-written stories from negative samples and recover the perturbation in negative stories. We propose an approach of constructing negative samples by mimicking the errors commonly observed in existing NLG models, including repeated plots, conflicting logic, and long-range incoherence. Experiments on two story datasets demonstrate that UNION is a reliable measure for evaluating the quality of generated stories, which correlates better with human judgments and is more generalizable than existing state-of-the-art metrics.

---

## Our Interpretation

The paper addresses a fundamental evaluation challenge in story generation: when there are many valid ways to continue a story, comparing against a handful of references is unreliable. UNION solves this by learning to assess story quality directly -- training BERT to detect common NLG failures (repetition, incoherence, logical contradictions, chaos) by practicing on artificially corrupted human stories. For story generation systems, this provides a reference-free quality signal that can evaluate any generated story in isolation, though the modest ~0.37 Pearson correlation with human judgments means it works best as one component in a broader evaluation pipeline rather than a standalone quality arbiter.
