# Abstract

## Original Text (Verbatim)

Generating a long story of several thousand words with narrative coherence using Large Language Models (LLMs) has been a challenging task. Previous research has addressed this challenge by proposing different frameworks that create a story plan and generate a long story based on that plan. However, these frameworks have been mainly focusing on maintaining narrative coherence in stories, often overlooking creativity in story planning and the expressiveness of the stories generated from those plans, which are desirable properties to captivate readers' interest. In this paper, we propose Collective Critics for Creative Story Generation framework (CritiCS), which is composed of plan refining stage (CrPlan) and story generation stage (CrText), to integrate a collective revision mechanism that promotes those properties into long-form story generation process. Specifically, in each stage, a group of LLM critics and one leader collaborate to incrementally refine drafts of plan and story throughout multiple rounds. Extensive human evaluation shows that the CritiCS can significantly enhance story creativity and reader engagement, while also maintaining narrative coherence. Furthermore, the design of the framework allows active participation from human writers in any role within the critique process, enabling interactive human-machine collaboration in story writing.

---

## Our Interpretation

The paper addresses the problem that existing plan-then-write story generation frameworks optimize for coherence but produce bland, uncreative narratives. CritiCS solves this by introducing a multi-agent collective critique loop where specialized LLM critics (with personas and creativity-specific criteria) propose revisions, a leader selects the best one, and an evaluator manages the creativity-coherence trade-off -- achieving large gains in creativity and expressiveness without sacrificing coherence. For story generation systems, this demonstrates a concrete, evaluated architecture for iterative plan and prose refinement using multi-agent collaboration with role specialization, criteria-driven feedback, and human-in-the-loop support.
