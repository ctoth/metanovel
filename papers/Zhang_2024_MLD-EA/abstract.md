# Abstract

## Original Text (Verbatim)

Narrative understanding and story generation are critical challenges in natural language processing (NLP), with much of the existing research focused on summarization and question-answering tasks. While previous studies have explored predicting plot endings and generating extended narratives, they often neglect the logical coherence within stories, leaving a significant gap in the field. To address this issue, we introduce the Missing Logic Detector by Emotion and Action (MLD-EA) model, which leverages large language models (LLMs) to identify narrative gaps and generate coherent sentences that integrate seamlessly with the story's emotional and logical flow. The experimental results demonstrate that the MLD-EA model enhances narrative understanding and story generation, highlighting LLMs' potential as effective logic checkers in story writing with logical coherence and emotional consistency. This work fills a gap in NLP research and advances border goals of creating more sophisticated and reliable story-generation systems.

---

## Our Interpretation

The paper addresses a neglected problem in story generation: detecting where a sentence is missing in a narrative and generating a replacement that maintains both logical and emotional consistency. MLD-EA does this by extracting structured character actions and Plutchik-based emotions from each sentence, using these sequences to locate the gap, then predicting what actions/emotions should fill it before generating the actual sentence. For story generation systems, this provides a concrete post-hoc coherence checking mechanism -- rather than just generating stories, the system can verify that each transition between sentences is logically and emotionally justified, and fill gaps where it is not.
