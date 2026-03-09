# Abstract

## Original Text (Verbatim)

Discourse modes play an important role in writing composition and evaluation. This paper presents a study on the manual and automatic identification of narration, exposition, description, argument and emotion expressing sentences in narrative essays. We annotate a corpus to study the characteristics of discourse modes and describe a neural sequence labeling model for identification. Evaluation results show that discourse modes can be identified automatically with an average F1-score of 0.7. We further demonstrate that discourse modes can be used as features that improve automatic essay scoring (AES). The impacts of discourse modes for AES are also discussed.

---

## Our Interpretation

This paper tackles the problem of automatically classifying individual sentences in essays into one of five discourse modes (narration, description, exposition, argument, emotion expressing), providing both an annotated corpus and a neural model for the task. The key finding is that these modes can be detected with reasonable accuracy and that the distribution of modes in an essay correlates with writing quality -- particularly, higher ratios of description and emotion expressing predict better scores. For the metanovel project, this is directly relevant as a framework for diagnosing and controlling "narrative texture" in generated prose: a discourse mode classifier could serve as a real-time quality signal to ensure generated text maintains appropriate variety between showing, telling, action, and interiority rather than defaulting to homogeneous narration.