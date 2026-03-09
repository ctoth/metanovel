# Abstract

## Original Text (Verbatim)

Representation and learning of commonsense knowledge is one of the foundational problems in the quest to enable deep language understanding. This issue is particularly challenging for understanding casual and correlational relationships between events. While this topic has received a lot of interest in the NLP community, research has been hindered by the lack of a proper evaluation framework. This paper attempts to address this problem with a new framework for evaluating story understanding and script learning: the 'Story Cloze Test'. This test requires a system to choose the correct ending to a four-sentence story. We created a new corpus of 50k five-sentence commonsense stories, ROCStories, to enable this evaluation. This corpus is unique in two ways: (1) it captures a rich set of causal and temporal commonsense relations between daily events, and (2) it is a high quality collection of everyday life stories that can also be used for story generation. Experimental evaluation shows that a host of baselines and state-of-the-art models based on shallow language understanding struggle to achieve a high score on the Story Cloze Test. We discuss these implications for script and story learning, and offer suggestions for deeper language understanding.

---

## Our Interpretation

The paper addresses the problem that evaluating whether machines truly understand commonsense narrative knowledge (how everyday events causally and temporally relate to each other) has lacked a rigorous benchmark. The authors create both the resource (ROCStories: 50k simple five-sentence stories) and the evaluation framework (Story Cloze Test: pick the right ending from two choices), then show that all 2016-era models perform poorly compared to humans. For story generation, this establishes the foundational corpus and evaluation paradigm that numerous subsequent papers in the collection build upon, providing a concrete measure of whether a system understands basic narrative coherence at the commonsense level.
