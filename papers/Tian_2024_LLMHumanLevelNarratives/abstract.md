# Abstract

## Original Text (Verbatim)

This paper investigates the capability of LLMs in storytelling, focusing on narrative development and plot progression. We introduce a novel computational framework to analyze narratives through three discourse-level aspects: i) story arcs, ii) turning points, and iii) affective dimensions, including arousal and valence. By leveraging expert and automatic annotations, we uncover significant discrepancies between the LLM- and human- written stories. While human-written stories are suspenseful, arousing, and diverse in narrative structures, LLM stories are homogeneously positive and lack tension. Next, we measure narrative reasoning skills as a precursor to generative capacities, concluding that most LLMs fall short of human abilities in discourse understanding. Finally, we show that explicit integration of aforementioned discourse features can enhance storytelling, as is demonstrated by over 40% improvement in neural storytelling in terms of diversity, suspense, and arousal.

---

## Our Interpretation

The paper asks whether LLMs can tell stories as well as humans, and finds they cannot -- specifically, LLM stories are too uniformly positive, rush through major setbacks and climaxes, and lack the emotional tension and arc diversity that characterize human storytelling. The most actionable finding for story generation systems is that simply instructing the LLM to explicitly mark key turning points (Point of No Return, Major Setback, Climax) in its outline before writing produces substantially better narratives, improving suspense and diversity by roughly 40% without requiring any model fine-tuning or external data.
