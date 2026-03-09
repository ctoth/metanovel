# Abstract

## Original Text (Verbatim)

Large language models have demonstrated their capabilities in storyline creation and human-like character role-playing. Current language model agents mainly focus on reasonable behaviors from the level of individuals, and their behaviors might be hard to constraint on the level of the whole storyline. In this paper we introduce IBSEN, a director-actor coordinate agent framework that generates drama scripts and makes the plot played by agents more controllable. The director agent writes plot outlines that the user desires to see, instructs the actor agents to role-play their characters, and reschedules the plot when human players participate in the scenario to ensure the plot is progressing towards the objective. To evaluate the framework, we create a novel drama plot that involves several actor agents and check the interactions between them under the instruction of the director agent. Evaluation results show that our framework could generate complete, diverse drama scripts from only a rough outline of plot objectives, meanwhile maintaining the characteristics of characters in the drama. Our codes and prompts are available at https://github.com/OpenDFM/ibsen.

---

## Our Interpretation

The paper addresses the tension between agent autonomy and narrative control in LLM-based story generation: individual agents can role-play characters convincingly, but their freestyle interactions tend to drift from the intended plot. IBSEN solves this by introducing a "director" agent that maintains a plot outline and sequence of objectives, instructing "actor" agents what to accomplish without dictating their exact words, then checking whether each objective has been met before advancing the story. For story generation systems, this provides a concrete, tested architecture for coordinating multiple character agents under centralized plot control while still allowing character-level creativity and even human participation mid-story.
