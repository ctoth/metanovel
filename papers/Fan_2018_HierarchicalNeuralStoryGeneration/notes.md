# Hierarchical Neural Story Generation

**Authors:** Angela Fan, Mike Lewis, Yann Dauphin
**Year:** 2018
**Venue:** ACL 2018
**DOI/URL:** https://arxiv.org/abs/1805.04833

## One-Sentence Summary
Introduces the WritingPrompts dataset (303K prompt-story pairs from Reddit) and a hierarchical generation approach where the model first generates a premise/prompt then conditions story generation on it, with model fusion and gated multi-scale self-attention mechanisms that produce stories preferred 2:1 over non-hierarchical baselines.

## Problem Addressed
Story generation requires thematic consistency across long documents, long-range dependency modeling, and conditioning on abstract high-level prompts — challenges that flat seq2seq models fail at because they degenerate into generic language models that ignore the prompt.

## Key Contributions
- **WritingPrompts dataset**: 303,358 human-written stories paired with writing prompts from Reddit's r/WritingPrompts, with avg story length 734.5 words and avg prompt length 28.4 words
- **Hierarchical generation**: First generate a premise, then condition a seq2seq model on that premise — humans prefer this 67% vs 33% over non-hierarchical
- **Model fusion**: A second seq2seq model trained on top of a frozen pretrained model, learning residual dependencies between prompt and story that the first model missed
- **Gated multi-scale self-attention**: Novel attention mechanism where different heads operate at different temporal scales via downsampling, improving long-range context modeling
- **Top-k random sampling**: Demonstrated that top-k sampling (k=10) vastly outperforms beam search for creative generation, which produces repetitive text

## Methodology

### Dataset
- Scraped 3 years from Reddit r/WritingPrompts via official API
- Cleaned: removed bot posts, deleted posts, short stories (<30 words)
- Stories limited to 1000 words for experiments
- Vocabulary: 19,025 (prompts), 104,960 (stories), words appearing >10 times
- Split: 272,600 train / 15,620 validation / 15,138 test

### Architecture
- Convolutional seq2seq (Gehring et al. 2017) as base — chosen over RNNs for parallelism on long sequences
- Encoder-decoder with attention at each decoder layer
- Self-attention mechanism added to decoder for unbounded context

### Gated Multi-Scale Self-Attention
Each attention head sees input at a different temporal scale via downsampling:
- Head 1: full input (every timestep)
- Head 2: every other timestep
- Head 3: every third timestep, etc.

$$h_{0:t}^{L+1} = \text{Linear}\left(v(h_{0:t-1}^L) \odot \text{softmax}(q(h_{0:t}^L)k(h_{0:t}^L)^\top)\right)$$

Where $h_{0:t}^L$ contains hidden states up to time $t$ at layer $L$, and $q$, $k$, $v$ are gated downsampling networks with GLU activations.

### Model Fusion
Combine a frozen pretrained seq2seq model with a training seq2seq model:

$$g_t = \sigma(W[h_t^{\text{Training}}; h_t^{\text{Pretrained}}] + b)$$
$$h_t = g_t \circ [h_t^{\text{Training}}; h_t^{\text{Pretrained}}]$$

The gating mechanism lets the second model learn to focus on what the first model missed (prompt relevance).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Top-k sampling k | k | - | 10 | - | For story generation |
| Max story length | - | words | 150 | - | For human evaluation; 1000 for training |
| Vocab size (prompts) | - | - | 19,025 | - | |
| Vocab size (stories) | - | - | 104,960 | - | |
| Embedding size | - | - | 256 | - | Conv seq2seq + self-attention |
| Decoder self-attention heads | - | - | 4 | - | |

## Implementation Details
- Built on fairseq-py (PyTorch)
- Training: Nesterov accelerated gradient, gradient clipping
- Hyperparameters via random search on validation set
- Prompt generation: self-attentive GCNN language model, top-k=10, validation perplexity 63.06
- KNN baseline: TF-IDF + FAISS for nearest neighbor story retrieval

## Figures of Interest
- **Fig 1 (page 1):** Example prompt-story pair from dataset
- **Fig 2-3 (page 3):** Self-attention mechanism architecture with GLU gating and multi-scale downsampling
- **Fig 4 (page 4):** Fusion model architecture showing two seq2seq models with gating
- **Fig 5 (page 6):** Human accuracy at pairing stories with prompts — fusion model reaches 72.3% vs 17% for KNN
- **Fig 7 (page 6):** Prompt-story pairing accuracy vs number of stories — fusion maintains quality while KNN degrades
- **Fig 8 (page 7):** Fusion gate analysis showing pretrained model handles common words, fused model handles prompt-relevant words
- **Table 5 (page 9):** Example generated stories showing qualitative differences

## Results Summary
- **Perplexity**: Fusion model achieves 36.56 (test) vs 45.54 (base Conv seq2seq)
- **Human preference**: Hierarchical model preferred 67.32% vs 32.68% for non-hierarchical
- **Prompt-story pairing**: Fusion achieves 72.3% vs 17% (KNN), 64.8% (Conv seq2seq), 66.1% (self-attention)
- **Multi-scale attention**: Each component (self-attention, multihead, multiscale, gating) contributes incrementally, reducing perplexity from 45.27 to 37.94
- **Key finding**: Top-k random sampling far superior to beam search for creative text — beam search produces repetitive, generic text
- **Fusion insight**: The fused model handles prompt-specific rare words (e.g., "horned", "scythe") while the pretrained model handles common syntactic structure

## Limitations
- Stories limited to ~150 words for evaluation (far from novel-length)
- Generated prompts are fairly generic compared to human prompts (language model struggles with rare/creative vocabulary)
- Repetition remains a problem despite improvements
- Random sampling can introduce errors (tokenization artifacts like "ca n't")
- Dialogue generation lacks newline tokens, causing run-on dialogue
- Average longest common subsequence with training data is 8.9 words (good) vs 10.2 for baseline

## Testable Properties
- Hierarchical generation (premise → story) should produce more prompt-relevant stories than flat generation
- Top-k sampling should produce more diverse output than beam search
- Multi-scale attention should reduce perplexity compared to single-scale
- Fusion model should increase weight on prompt-relevant tokens compared to pretrained model alone

## Relevance to Project
**High relevance — as a foundational dataset and historical baseline.** The WritingPrompts dataset is THE standard training/evaluation resource for story generation research, used across many papers in the collection (Guan 2020, Guan 2021, Chen 2022 StoryER, HANNA, and many others). The hierarchical generation paradigm (premise → story) is the predecessor to the outline → chapters paradigm in DOC, DOME, etc. The finding that top-k sampling dominates beam search for creative generation remains universally accepted. The model fusion concept (training a second model to handle what the first missed) is a precursor to modern multi-agent architectures where different agents handle different aspects of generation.

## Open Questions
- [ ] Is the WritingPrompts dataset still the best training resource, or have newer datasets superseded it?
- [ ] How does the fusion approach compare to modern multi-agent architectures?
- [ ] Can the multi-scale attention concept be applied to chapter-level planning?

## Related Work Worth Reading
- Gehring et al. (2017) — Convolutional sequence-to-sequence learning — base architecture
- Sriram et al. (2017) — Cold fusion for language model integration — original fusion idea
- Martin et al. (2017) — Event representations for automated story generation — event-based approach
- Harrison et al. (2017) — MCMC story generation with deep neural nets — alternative approach
