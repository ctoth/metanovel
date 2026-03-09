# Abstract

## Original Text (Verbatim)

Existing LLM-based systems for writing long-form stories or story outlines frequently suffer from unnatural pacing, whether glossing over important events or over-elaborating on insignificant details, resulting in a jarring experience for the reader. We propose a CONCrete Outline ConTrol (CONCOCT) system to improve pacing when automatically generating story outlines. We first train a *concreteness evaluator* to judge which of two events is more concrete (low-level-detailed). This evaluator can then be used to control pacing in hierarchical outline generation; in this work, we explore a *vaguest-first* expansion procedure that aims for uniform pacing. We further use the evaluator to filter new outline items based on predicted concreteness. Compared to a baseline hierarchical outline generator, humans judge CONCOCT's pacing to be more consistent over 57% of the time across multiple outline lengths; the gains also translate to downstream stories. All code, data, and models are open-sourced.

---

## Our Interpretation

This paper tackles the problem of uneven pacing in AI-generated story outlines, where some plot points are described at a much higher or lower level of detail than others. The authors solve this by training a dedicated classifier to measure how "concrete" (detailed) a plot point is, then using it to guide which parts of an outline to expand next (always the vaguest part) and to reject generated sub-events that don't add enough detail. For story generation systems, this provides a practical, reusable mechanism for ensuring that hierarchical narrative plans maintain consistent granularity across all their branches, which directly improves the resulting stories' pacing quality.