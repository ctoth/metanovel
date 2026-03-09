# Abstract

## Original Text (Verbatim)

Focalization describes the way in which access to narrative information is restricted or controlled based on the knowledge available to knowledge of the narrator. It is encoded via a wide range of lexico-grammatical features and is subject to reader interpretation. Even trained annotators frequently disagree on correct labels, suggesting this task is both qualitatively and computationally challenging. In this work, we test how well five contemporary large language model (LLM) families and two baselines perform when annotating short literary excerpts for focalization. Despite the challenging nature of the task, we find that LLMs show comparable performance to trained human annotators, with GPT-4o achieving an average F1 of 84.79%. Further, we demonstrate that the log probabilities output by GPT-family models frequently reflect the difficulty of annotating particular excerpts. Finally, we provide a case study analyzing sixteen Stephen King novels, demonstrating the usefulness of this approach for computational literary studies and the insights gleaned from examining focalization at scale.

---

## Our Interpretation

This paper takes Genette's narratological concept of focalization (how a narrative controls what information the reader has access to -- through one character's eyes, an external observer, or an omniscient narrator) and demonstrates that GPT-4o can reliably classify literary text paragraphs into these three modes at human-level accuracy using a simple zero-shot prompt. For the metanovel project, this provides a ready-to-use perspective verification tool: after generating text intended to be written from a specific character's internal perspective, the system can automatically check whether the text actually maintains that focalization mode or has slipped into omniscient narration, and the correlation between focalization mode and sensory language density offers concrete guidance for making internally-focalized text feel more immersive.
