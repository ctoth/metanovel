# Abstract

## Original Text (Verbatim)

Automated long-form story generation typically employs long-context large language models (LLMs) for one-shot creation, which can produce cohesive but not necessarily engaging content. We introduce Storytelling With Action Guidance (SWAG), a novel approach to storytelling with LLMs. Our approach frames story writing as a search problem through a two-model feedback loop: one LLM generates story content, and another auxiliary LLM is used to choose the next best "action" to steer the story's future direction. Our results show that SWAG can substantially outperform previous end-to-end story generation techniques when evaluated by GPT-4 and through human evaluation. Our SWAG pipeline using only small open-source models surpasses GPT-3.5-Turbo.

---

## Our Interpretation

SWAG addresses the problem that LLMs generating long stories in one shot produce bland, predictable narratives even when the text is grammatically coherent. The key insight is to decompose story generation into a search problem: at each paragraph, a separate "action discriminator" model picks the best narrative direction (from actions like "add suspense" or "add plot twist"), and a story model writes the next paragraph following that direction. This is relevant for story generation because it provides a concrete, trainable mechanism for controlling narrative engagement paragraph-by-paragraph, and demonstrates that small open-source models with this steering mechanism can outperform much larger models generating stories end-to-end.
