# Abstract

## Original Text (Verbatim)

Standard multi-task benchmarks are essential for developing pretraining models that can generalize to various downstream tasks. Existing benchmarks for natural language processing (NLP) usually focus only on understanding or generating short texts. However, long text modeling requires many distinct abilities in contrast to short texts, such as the modeling of long-range discourse and commonsense relations, and the coherence and controllability of generation. The lack of standardized benchmarks makes it difficult to assess these abilities of a model and fairly compare different models, especially Chinese models. Therefore, we propose a story-centric benchmark named LOT for evaluating Chinese long text modeling, which aggregates two understanding tasks and two generation tasks. We construct new datasets for these tasks based on human-written Chinese stories with hundreds of words. Furthermore, we release an encoder-decoder-based Chinese long text pretraining model named LongLM with up to 1 billion parameters. We pretrain LongLM on 120G Chinese novels with two generative tasks including text infilling and conditional continuation. Extensive experiments show that LongLM outperforms similar-sized pretraining models substantially on both the understanding and generation tasks in LOT.

---

## Our Interpretation

LOT addresses the absence of standardized benchmarks for evaluating long-text modeling capabilities in Chinese NLP by providing four complementary tasks that test commonsense reasoning, discourse relation modeling, and controllable generation using human-written stories. The benchmark reveals that even the best-performing model (LongLM at 1B parameters) falls dramatically short of human performance, highlighting fundamental gaps in current models' ability to handle narrative-level text understanding and generation. For story generation research, LOT provides both a reusable evaluation framework with principled task design and a demonstration that domain-specific pretraining on novels significantly improves narrative modeling abilities.
