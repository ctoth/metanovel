# Abstract

## Original Text (Verbatim)

We introduce TVSTORYGEN, a story generation dataset that requires generating detailed TV show episode recaps from a brief summary and a set of documents describing the characters involved. Unlike other story generation datasets, TVSTORYGEN contains stories that are authored by professional screenwriters and that feature complex interactions among multiple characters. Generating stories in TVSTORYGEN requires drawing relevant information from the lengthy provided documents about characters based on the brief summary. In addition, we propose to train reverse models on our dataset for evaluating the faithfulness of generated stories. We create TVSTORYGEN from fan-contributed websites, which allows us to collect 26k episode recaps with 1868.7 tokens on average. Empirically, we take a hierarchical story generation approach and find that the neural model that uses oracle content selectors for character descriptions demonstrates the best performance on automatic metrics, showing the potential of our dataset to inspire future research on story generation with constraints. Qualitative analysis shows that the best-performing model sometimes generates content that is unfaithful to the short summaries, suggesting promising directions for future work.

---

## Our Interpretation

TVStoryGen tackles a gap in story generation research: generating long, multi-character narratives that must respect detailed character biographies. The key finding is that providing character descriptions improves story quality (especially interestingness) but models still struggle to faithfully integrate information from lengthy documents, and a reverse-model metric better captures this faithfulness than standard automatic metrics. This is relevant for story generation systems that need to maintain character consistency across narratives, as it provides both a benchmark dataset and a reusable evaluation pattern for checking whether generated content adheres to character constraints.
