# Abstract

## Original Text (Verbatim)

Metaphor is a prominent linguistic device in human language and literature, as they add color, imagery, and emphasis to enhance effective communication. This paper introduces a large-scale high quality annotated Chinese Metaphor Corpus, which comprises around 28K sentences drawn from a diverse range of Chinese literary sources, such as poems, prose, song lyrics, etc. To ensure the accuracy and consistency of our annotations, we introduce a comprehensive set of guidelines. These guidelines address the facets of metaphor annotation, including identifying tenors, vehicles, and grounds to handling the complexities of similes, personifications, juxtapositions, and hyperboles. Breaking tradition, our approach to metaphor generation emphasizes grounds and their distinct features rather than the conventional combination of tenors and vehicles. By integrating "ground" as a CoT (Chain of Thoughts) input, we are able to generate metaphors that resonate more with real-world intuition. We test generative models such as Belle, Baichuan, and Chinese-alpaca-33B using our annotated corpus. These models are able to generate creative and fluent metaphor sentences more frequently induced by selected samples from our dataset, demonstrating the value of our corpus for Chinese metaphor research.

---

## Our Interpretation

This paper tackles the problem that existing Chinese metaphor datasets lack annotations of the "ground" -- the shared conceptual basis that makes a metaphor work (e.g., "elongated shape" is the ground connecting "rain" to "spider silk"). By annotating ~28K metaphorical sentences with all three components (tenor, vehicle, ground) and using the ground as a Chain-of-Thought prompt, the authors show that LLMs can generate a higher proportion of reasonable metaphors. For story generation, this matters because it provides a concrete, structured method for controlling figurative language output: rather than hoping an LLM produces good metaphors spontaneously, a system can specify the conceptual ground and let the model generate around it.
