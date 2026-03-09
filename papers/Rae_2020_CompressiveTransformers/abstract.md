# Abstract

## Original Text (Verbatim)

We present the Compressive Transformer, an attentive sequence model which compresses past memories for long-range sequence learning. We find the Compressive Transformer obtains state-of-the-art language modelling results in the WikiText-103 and Enwik8 benchmarks, achieving 17.1 ppl and 0.97 bpc respectively. We also find it can model high-frequency speech effectively and can be used as a memory mechanism for RL, demonstrated on an object matching task. To promote the domain of long-range sequence learning, we propose a new open-vocabulary language modelling benchmark derived from books, PG-19.

---

## Our Interpretation

The paper addresses the fundamental limitation that Transformer models discard old context beyond their memory window, proposing to compress rather than discard those activations into a secondary memory buffer. The key finding is that this compression (especially using convolutions with an attention-reconstruction auxiliary loss) enables state-of-the-art language modelling by preserving salient long-range information, with the most dramatic gains on rare words that depend on distant context. For the metanovel project, the three-tier memory hierarchy and the PG-19 book-level benchmark are directly relevant to long-form narrative generation, and the principle that task-relevant lossy compression outperforms lossless reconstruction has implications for designing summarization-based context management in story generation pipelines.
