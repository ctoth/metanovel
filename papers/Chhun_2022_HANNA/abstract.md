# Abstract

## Original Text (Verbatim)

Research on Automatic Story Generation (ASG) relies heavily on human and automatic evaluation. However, there is no consensus on which human evaluation criteria to use, and no analysis of how well automatic criteria correlate with them. In this paper, we propose to re-evaluate ASG evaluation. We introduce a set of 6 orthogonal and comprehensive human criteria, carefully motivated by the social sciences literature. We also present HANNA, an annotated dataset of 1,056 stories produced by 10 different ASG systems. HANNA allows us to quantitatively evaluate the correlations of 72 automatic metrics with human criteria. Our analysis highlights the weaknesses of current metrics for ASG and allows us to formulate practical recommendations for ASG evaluation.

---

## Our Interpretation

This paper addresses a fundamental gap in story generation research: there was no standard set of human evaluation criteria and no systematic study of whether automatic metrics actually measure what humans care about. By proposing six social-science-grounded criteria (Relevance, Coherence, Empathy, Surprise, Engagement, Complexity) and benchmarking 72 metrics against them on over 1,000 annotated stories, the authors provide the field's first comprehensive meta-evaluation for story generation. For story generation systems, this means we now have both a principled rubric for human evaluation and concrete guidance on which automatic metrics to trust (chrF, BARTScore) versus which to avoid (BLEU) -- though the overall finding is sobering: no automatic metric reliably captures human judgment at the individual story level.
