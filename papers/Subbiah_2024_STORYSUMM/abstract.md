# Abstract

## Original Text (Verbatim)

Human evaluation has been the gold standard for checking faithfulness in abstractive summarization. However, with a challenging source domain like narrative, multiple annotators can agree a summary is faithful, while missing details that are obvious errors only once pointed out. We therefore introduce a new dataset, STORYSUMM, comprising LLM summaries of short stories with localized faithfulness labels and error explanations. This benchmark is for testing whether a given evaluation methods, testing whether a given method can detect challenging inconsistencies. Using this dataset, we first show that any one human annotation protocol is likely to miss inconsistencies, and we advocate for pursuing a range of methods when establishing ground truth for a summarization dataset. We finally test recent automatic metrics and find that none of them achieve more than 70% balanced accuracy on this task, demonstrating that it is a challenging benchmark for future work in faithfulness evaluation.

---

## Our Interpretation

The paper addresses the gap between how faithfulness evaluation works for news/factual summarization versus narrative summarization, where subtle interpretation errors (double meanings, implicit character states, unreliable narrators) make consistency checking much harder. The central finding is that no single human annotation protocol catches all errors in story summaries, and that current automatic metrics perform poorly on this more challenging domain. For story generation, this matters because it means we cannot trust any single evaluation method to verify that summaries, synopses, or condensed representations of generated stories are actually faithful to the source material -- multiple complementary evaluation approaches are needed.
