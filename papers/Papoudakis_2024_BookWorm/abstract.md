# Abstract

## Original Text (Verbatim)

Characters are at the heart of every story, driving the plot and engaging readers. In this study, we explore the understanding of characters in full-length books, which contain complex narratives and numerous interacting characters. We define two tasks: *character description*, which generates a brief factual profile, and *character analysis*, which offers an in-depth interpretation, including character development, personality, and social context. We introduce the BOOKWORM dataset, pairing books from the Gutenberg Project with human-written descriptions and analyses. Using this dataset, we evaluate state-of-the-art long-context models in zero-shot and fine-tuning settings, utilizing both retrieval-based and hierarchical processing for book-length inputs. Our findings show that retrieval-based approaches outperform hierarchical ones in both tasks. Additionally, fine-tuned models using coreference-based retrieval produce the most factual descriptions, as measured by fact- and entailment-based metrics. We hope our dataset, experiments, and analysis will inspire further research in character-based narrative understanding.

---

## Our Interpretation

This paper addresses the gap in evaluating how well language models understand characters across full novels (not just short stories or summaries). By creating a dataset of real books paired with expert-written character profiles and analyses, and testing multiple retrieval strategies, they find that extracting character-relevant passages (especially using coreference resolution) works better than hierarchical chunk-and-merge approaches. For story generation, this matters because it provides both a benchmark for character understanding and evidence that targeted retrieval of character-relevant context is more effective than processing entire long texts -- a pattern applicable to maintaining character consistency during generation.
