# Abstract

## Original Text (Verbatim)

We propose the Detailed Outline Control (DOC) framework for improving long-range plot coherence when automatically generating several-thousand-word-long stories. DOC consists of two complementary components: a detailed outliner and a detailed controller. The detailed outliner creates a more detailed, hierarchically structured outline, shifting creative burden from the main drafting procedure to the planning stage. The detailed controller ensures the more detailed outline is still respected during generation by controlling story passages to align with outline details. In human evaluations of automatically generated stories, DOC substantially outperforms a strong Re3 baseline (Yang et al., 2022) on plot coherence (22.5% absolute gain), outline relevance (28.2%), and interestingness (20.7%). Humans also judged DOC to be much more controllable in an interactive generation setting.

---

## Our Interpretation

DOC addresses the fundamental problem that brief high-level outlines are insufficient to guide coherent long-form story generation, and that even when plans exist, language models frequently deviate from them during drafting. The key insight is that more detailed planning (expanding a 3-item outline into a ~20-node hierarchical tree) combined with token-level generation control (FUDGE discriminator) shifts creative work from improvisation during drafting to structured planning, yielding dramatically better coherence and outline faithfulness. This is the single most important baseline paper in our collection, as virtually every subsequent story generation system positions itself relative to DOC's hierarchical outline + controlled generation paradigm.
