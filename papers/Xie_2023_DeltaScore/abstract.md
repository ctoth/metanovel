# Abstract

## Original Text (Verbatim)

Numerous evaluation metrics have been developed for natural language generation tasks, but their effectiveness in evaluating stories is limited as they are not specifically tailored to assess intricate aspects of storytelling, such as fluency and interestingness. In this paper, we introduce DELTASCORE, a novel methodology that uses perturbation techniques for the evaluation of narrated story aspects. We posit that the extent to which a story excels in a specific aspect (e.g., fluency) correlates with the magnitude of its susceptibility to particular perturbations (e.g., the introduction of typos). Given this, we measure the quality of an aspect by calculating the likelihood difference between pre and post perturbation stories using pre-trained language models. We compare DELTASCORE with existing metrics on storytelling datasets from two domains in five fine-grained story aspects: fluency, coherence, relatedness, logicality, and interestingness, demonstrating strong performance, revealing a surprising finding that one specific perturbation proves highly effective in capturing multiple aspects. Source code is available on our GitHub repository.

---

## Our Interpretation

The paper addresses the gap in automatic story evaluation: existing metrics either assess overall quality without distinguishing specific dimensions or require expensive human-written reference texts. DeltaScore's key insight is that story quality on a given dimension can be measured by how much the story's language model likelihood drops when that specific dimension is deliberately degraded via perturbation -- a high-fluency story loses more likelihood from typos than a low-fluency story. For story generation systems, this provides a practical reference-free method to score generated text across five independent quality axes, enabling targeted identification of which aspects need improvement in generated narratives.
