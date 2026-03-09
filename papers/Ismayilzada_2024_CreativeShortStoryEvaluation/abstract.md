# Abstract

## Original Text (Verbatim)

Story-writing is a fundamental aspect of human imagination, relying heavily on creativity to produce narratives that are novel, effective, and surprising. While large language models (LLMs) have demonstrated the ability to generate high-quality stories, their creative story-writing capabilities remain under-explored. In this work, we conduct a systematic analysis of creativity in short story generation across 60 LLMs and 60 people using a five-sentence cue-word-based creative story-writing task. We use measures to automatically evaluate model- and human-generated stories across several dimensions of creativity, including novelty, surprise, diversity, and linguistic complexity. We also collect creativity ratings and Turing Test classifications from non-expert and expert human raters and LLMs. Automated metrics show that LLMs generate stylistically complex stories, but tend to fall short in terms of novelty, surprise and diversity when compared to average human writers. Expert ratings generally coincide with automated metrics. However, LLMs and non-experts rate LLM stories to be more creative than human-generated stories.

---

## Our Interpretation

This paper tackles the question of whether LLMs are genuinely creative storytellers or merely produce text that appears creative due to linguistic complexity. The key finding is a fundamental disconnect: while LLM stories are longer, more syntactically elaborate, and use more varied vocabulary, they are significantly less novel, surprising, and diverse than stories written by average humans -- and expert judges confirm this, while non-experts and LLM judges are fooled by the surface complexity into rating AI stories as more creative. For story generation systems, this means that evaluation pipelines relying on LLM-as-judge or non-expert ratings will systematically overestimate creative quality, and that true creativity metrics must measure semantic novelty, surprise variation, and thematic diversity rather than lexical sophistication.
