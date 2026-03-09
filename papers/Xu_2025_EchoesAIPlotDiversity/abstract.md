# Abstract

## Original Text (Verbatim)

With rapid advances in large language models (LLMs), there has been an increasing application of LLMs in creative content ideation and generation. A critical question emerges: can current LLMs provide ideas that are diverse enough to truly bolster collective creativity? We examine two state-of-the-art LLMs, GPT-4 and LLaMA-3, on story generation and discover that LLM-generated stories often consist of plot elements that are echoed across a number of generations. To quantify this phenomenon, we introduce the Sui Generis score, the first automatic metric that measures the uniqueness of a plot element among alternative storylines generated using the same prompt under an LLM. Evaluating on 100 short stories, we find that LLM-generated stories often contain combinations of idiosyncratic plot elements echoed frequently across generations and across different LLMs, while plots from the original human-written stories are rarely recreated or even echoed in pieces. Moreover, our human evaluation shows that the ranking of Sui Generis scores among story segments correlates moderately with human judgment of surprise level, even though score computation is completely automatic without relying on human judgment.

---

## Our Interpretation

This paper tackles a problem highly relevant to anyone building story generation systems: LLMs don't just occasionally repeat themselves -- they systematically converge on the same narrative developments, with different models independently arriving at similar plot choices. The Sui Generis score provides the first automatic way to measure this at the narrative level (not just word overlap), showing that human stories are dramatically more unique than LLM stories. For story generation projects, this both quantifies the core diversity problem and suggests a concrete (though expensive) mitigation: sampling multiple candidate continuations and selecting the most unique one.
