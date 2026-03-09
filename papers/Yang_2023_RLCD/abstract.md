# Abstract

## Original Text (Verbatim)

We propose Reinforcement Learning from Contrastive Distillation (RLCD), a method for aligning language models to follow principles expressed in natural language (e.g., to be more harmless) without using human feedback. RLCD creates preference pairs from two contrasting model outputs, one using a positive prompt designed to encourage following the given principles, and one using a negative prompt designed to encourage violating them. Using two different prompts causes model outputs to be more differentiated on average, resulting in cleaner preference labels in the absence of human annotations. We then use the preference pairs to train a preference model, which is in turn used to improve a base unaligned language model via reinforcement learning. Empirically, RLCD outperforms RLAIF (Bai et al., 2022b) and context distillation (Huang et al., 2022) baselines across three diverse alignment tasks--harmlessness, helpfulness, and story outline generation--and when using both 7B and 30B model scales for simulating preference data.

---

## Our Interpretation

RLCD solves the problem of generating high-quality preference training data for LLM alignment without relying on human annotators or a separate scoring model. The key insight is that generating two outputs from contrasting prompts (one encouraging the desired behavior, one discouraging it) produces more clearly differentiated preference pairs than the RLAIF approach of generating two outputs from the same prompt and scoring them after the fact. For story generation, this is directly relevant because it demonstrates a practical way to align models for narrative quality attributes (interestingness, structure, relevance) by simply designing appropriate positive/negative prompt pairs, rather than collecting expensive human preference judgments on story quality.
