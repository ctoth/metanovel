# Abstract

## Original Text (Verbatim)

We propose the task of outline-conditioned story generation: given an outline as a set of phrases that describe key characters and events to appear in a story, the task is to generate a coherent narrative that is consistent with the provided outline. This task is challenging as the input only provides a rough sketch of the plot, and thus, models need to generate a story by interweaving the key points provided in the outline. This requires the model to keep track of the dynamic states of the latent plot, conditioning on the input outline while generating the full story. We present PlotMachines, a neural narrative model that learns to transform an outline into a coherent story by tracking the dynamic plot states. In addition, we enrich PlotMachines with high-level discourse structure so that the model can learn different writing styles corresponding to different parts of the narrative. Comprehensive experiments over three fiction and non-fiction datasets demonstrate that large-scale language models, such as GPT-2 and Grover, despite their impressive generation performance, are not sufficient in generating coherent narratives for the given outline, and dynamic plot state tracking is important for composing narratives with tighter, more consistent plots.

---

## Our Interpretation

PlotMachines addresses the fundamental problem that language models generating stories from outlines have no mechanism to track which outline elements have been used or what the current narrative state is, leading to repetitive or incoherent narratives. The key contribution is a memory matrix split into plan-tracking (K) and document-state (D) components with gated updates after each paragraph, which is the first explicit formalization of "plot state" as a dynamic, updatable representation during conditioned generation. This is a foundational architecture paper for plan-conditioned story generation, establishing that static outline conditioning alone is insufficient and that dynamic state tracking produces measurably better narrative coherence and outline coverage.
