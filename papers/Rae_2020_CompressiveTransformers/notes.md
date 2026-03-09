# Compressive Transformers for Long-Range Sequence Modelling

**Authors:** Jack W. Rae, Anna Potapenko, Siddhant M. Jayakumar, Chloe Hillier, Timothy P. Lillicrap
**Year:** 2020 (arXiv Nov 2019, published ICLR 2020)
**Venue:** ICLR 2020
**DOI/URL:** https://arxiv.org/abs/1911.05507

## One-Sentence Summary
Extends the TransformerXL with a secondary compressed memory that stores lossy compressions of old activations instead of discarding them, doubling temporal range at equal attention cost and achieving SOTA on Enwik8 (0.97 bpc) and WikiText-103 (17.1 ppl).

## Problem Addressed
Standard Transformers discard past activations beyond the memory window. TransformerXL keeps a FIFO memory but still drops the oldest activations entirely. This limits the model's temporal range to `l * n` (layers times memory size). The Compressive Transformer addresses this by compressing — rather than discarding — old memories, extending the effective temporal range.

## Key Contributions
- **Compressive Transformer architecture**: adds a secondary "compressed memory" buffer alongside TransformerXL's regular memory, with a learned compression function applied to the oldest memories before they would be discarded
- **Four compression functions** compared: max/mean pooling, 1D convolution, dilated convolution; plus a "most-used" strategy inspired by the Differentiable Neural Computer's garbage collection
- **Two auxiliary compression losses**: auto-encoding loss (reconstruct original from compressed) and attention-reconstruction loss (match content-based attention patterns); attention-reconstruction works best
- **PG-19 benchmark**: a new open-vocabulary book-level language modelling benchmark of 28,752 Project Gutenberg books (11GB text, avg 69K words), over double the size of existing LM benchmarks
- **Multi-modal applicability**: demonstrated on language (character and word level), speech (24kHz raw audio), and reinforcement learning (visual memory task in DMLab-30)

## Methodology
The Compressive Transformer builds on TransformerXL. At each time step:
1. The current sequence of $n_s$ tokens is embedded
2. For each layer, attention is computed over the concatenation of compressed memory, regular memory, and current sequence
3. The oldest $n_s$ activations in regular memory are compressed by factor $c$ and appended to compressed memory
4. Regular memory is updated with current activations; compressed memory is updated with newly compressed memories

The compression function $f_c : \mathbb{R}^{n_s \times d} \to \mathbb{R}^{\lfloor n_s/c \rfloor \times d}$ reduces $n_s$ old memories to $\lfloor n_s/c \rfloor$ compressed memories. The compression is trained via an auxiliary loss that is **stop-gradiented** from the main network — the compression network optimizes its own objective independently.

## Key Equations

**Temporal range comparison:**

TransformerXL: $l \times n$ (layers times memory size)

Compressive Transformer: $l \times (n_m + c \cdot n_{cm})$

where $n_m$ = memory size, $n_{cm}$ = compressed memory size, $c$ = compression rate.

**Attention cost comparison:**

TransformerXL: $\mathcal{O}(n_s^2 + n_s n)$

Compressive Transformer: $\mathcal{O}(n_s^2 + n_s(n_m + n_{cm}))$

Setting $n_{cm} = n_m = n/2$ and $c = 3$ gives 2x temporal range at identical attention cost.

**Auto-encoding loss:**
$$\mathcal{L}^{ae} = ||old\_mem^{(i)} - g(new\_cm^{(i)})||_2$$
where $g : \mathbb{R}^{n_s/c \times d} \to \mathbb{R}^{n_s \times d}$ is a learned reconstruction.

**Attention-reconstruction loss:**
$$L^{attn} = L^{attn} + ||attn(\mathbf{h}^{(i)}, old\_mem^{(i)}) - attn(\mathbf{h}^{(i)}, new\_cm^{(i)})||_2$$
This is a lossy objective — reconstructs content-based attention over memory, not the memories themselves.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Sequence length | $n_s$ | tokens | 512 (WT103), 768 (Enwik8) | - | Fixed-size window |
| Memory size | $n_m$ | activations | 512 (WT103), 768 (Enwik8) | - | Per layer |
| Compressed memory size | $n_{cm}$ | activations | 512-1536 (WT103), 768-3072 (Enwik8) | 256-4096 | Tuned on validation |
| Compression rate | $c$ | ratio | 2-4 | 2-8 | c=3 best for Enwik8; c=4 for WT103 |
| Model dimension | $d$ | - | 1024 | - | Embedding size |
| Layers | $l$ | - | 18 (WT103), 24 (Enwik8), 36 (PG-19) | - | |
| Attention heads | - | - | 16 (WT103), 8 (Enwik8) | - | |
| MLP hidden size | - | - | 4096 (WT103), 3072 (Enwik8) | - | |
| Learning rate | - | - | 3e-4 peak | 1e-6 to 3e-4 | Linear warmup + cosine decay to 1e-n6 |
| Gradient clip norm | - | - | 0.1 | - | Critical for successful optimization |
| Vocab size (PG-19) | - | subwords | 32000 | - | SubwordTextEncoder via tfds |
| Batch size (PG-19) | - | - | 512 | - | Total across 256 TPUv3 cores |
| Optimization frequency | - | steps | every 4 | - | Update params every 4 steps; reduces meta-learning artifacts |

## Implementation Details

### Algorithm 1: Compressive Transformer (per time step)
1. Initialize memory $\mathbf{m}_0 \leftarrow \mathbf{0}$ ($l \times n_m \times d$)
2. Initialize compressed memory $\mathbf{cm}_0 \leftarrow \mathbf{0}$ ($l \times n_{cm} \times d$)
3. Embed input sequence: $\mathbf{h}^{(1)} \leftarrow \mathbf{x}\mathbf{W}_{emb}$ ($n_s \times d$)
4. For each layer $i = 1, \ldots, l$:
   - $\mathbf{mem}^{(i)} \leftarrow \text{concat}(\mathbf{cm}_t^{(i)}, \mathbf{m}_t^{(i)})$ — concatenate compressed and regular memory
   - $\tilde{\mathbf{a}}^{(i)} \leftarrow \text{multihead\_attention}^{(i)}(\mathbf{h}^{(i)}, \mathbf{mem}_t^{(i)})$ — MHA over both memory types
   - $\mathbf{a}^{(i)} \leftarrow \text{layer\_norm}(\tilde{\mathbf{a}}^{(i)} + \mathbf{h}^{(i)})$ — skip + layernorm
   - $old\_mem^{(i)} \leftarrow \mathbf{m}_t^{(i)}[:n_s]$ — oldest memories to be compressed
   - $new\_cm^{(i)} \leftarrow f_c^{(i)}(old\_mem^{(i)})$ — compress by factor $c$
   - $\mathbf{m}_{t+1}^{(i)} \leftarrow \text{concat}(\mathbf{m}_t^{(i)}, \mathbf{h}^{(i)})[-n_m:]$ — update memory (FIFO)
   - $\mathbf{cm}_t^{(i)} \leftarrow \text{concat}(\mathbf{cm}_t^{(i)}, new\_cm^{(i)})[-n_{cm}:]$ — update compressed memory (FIFO)
   - $\mathbf{h}^{(i+1)} \leftarrow \text{layer\_norm}(\text{mlp}^{(i)}(\mathbf{a}^{(i)}) + \mathbf{a}^{(i)})$ — mixing MLP

### Algorithm 2: Attention-Reconstruction Loss
- Gradients from compression loss are **stopped** from flowing into the main Transformer
- Attention weights from main network are reused (stop_gradient on Q, K, V)
- Content-based attention (no relative positional encoding) is used for the loss
- The compression network is optimized to preserve the information that the attention mechanism actually uses

### Key Design Decisions
- Compression loss gradients are stopped from the main network — prevents interference
- Attention-reconstruction loss outperforms auto-encoding loss (lossy > lossless objective)
- Convolution with attention-reconstruction loss achieves best results (0.973 bpc on Enwik8)
- Reducing optimization update frequency (every 4 steps) helps generalization during long-context training

### Edge Cases
- At start of sequence, memory and compressed memory are empty (initialized to zeros)
- The model is trained without state resetting — at evaluation, it starts slightly out of sample because memory/compressed memory are empty (whereas during training they are always full)
- Samples improve toward the end as memory fills up

## Figures of Interest
- **Fig 1 (page 3):** Architecture diagram showing three-tier memory: compressed memory, regular memory, current sequence, with compression functions $f_c$ per layer
- **Fig 2 (page 8):** Attention weight distribution on Enwik8 — shows increased attention at transition from regular to compressed memory, suggesting network learns to preserve salient information
- **Fig 3 (page 8):** Learning rate analysis — reducing learning rate to zero during training degrades performance; reducing optimization frequency is preferable
- **Fig 5 (page 9):** RL object matching task — compression rate 4 achieves best performance, matching human-level; rate 1 (no compression) fails entirely
- **Fig 6 (page 15):** Compression loss by layer — first layer highly compressible; no clear trend with depth; non-contiguous layers with similar loss suggest skip-connection information routing

## Results Summary

### Language Modelling
- **Enwik8**: 0.97 bpc (SOTA), vs TransformerXL 0.99 bpc
- **WikiText-103**: 17.1 ppl (SOTA), vs prior best 18.3 ppl (TransformerXL)
- **PG-19**: 33.6 ppl vs TransformerXL 36.3 ppl

### Key Insight: Rare Word Modelling
- Compressive Transformer improves rare word modelling by **10x** over prior LSTM SOTA
- Infrequent words (appearing <100 times in training) see 19.9% relative gain over TransformerXL
- Frequent words see only 2.6% gain — the benefit is overwhelmingly in long-range context

### Compression Function Comparison (Enwik8)
| Compression fn | Aux loss | BPC |
|---|---|---|
| Conv | BPTT | 0.996 |
| Max Pooling | - | 0.986 |
| Conv | Auto-encoding | 0.984 |
| Mean Pooling | - | 0.982 |
| Most-used | - | 0.980 |
| Dilated conv | Attention | 0.977 |
| Conv | Attention | **0.973** |

### Compressed Memory Size Sweep
- Enwik8: optimal compressed memory size = 3072 (BPC 0.97)
- WikiText-103: optimal compressed memory size = 1536 (PPL 17.1)
- Diminishing returns beyond optimal; slight degradation at very large sizes

## Limitations
- Additional complexity from compression function and auxiliary loss
- If the task does not require long-range reasoning, compression provides no benefit
- The model's temporal range is still finite — compression buys a constant factor improvement, not unbounded memory
- Trained without state resetting, so at inference start the model is slightly out of sample
- Only simple compression functions tested (pooling, 1D conv); more sophisticated approaches (e.g., RNNs as compressors) left to future work

## Testable Properties
- Compression rate $c > 1$ must strictly increase temporal range vs TransformerXL with same attention cost
- Setting $n_{cm} = n_m = n/2$ and $c = 3$ should yield exactly 2x temporal range at equal attention cost
- Attention-reconstruction loss should outperform auto-encoding loss (lossy > lossless for downstream task)
- Compressed memory attention weights should show increased attention at the memory/compressed-memory boundary (Fig 2 pattern)
- Rare word perplexity improvement should be proportionally larger than frequent word improvement
- First layer should be most compressible (lowest compression loss)

## Relevance to Project

The Compressive Transformer is directly relevant to the metanovel project's need for long-range context in story generation:

1. **Memory architecture pattern**: The three-tier memory (current context / recent memory / compressed old memory) maps directly to the kind of memory hierarchy needed for novel-length generation — recent chapter detail, earlier chapter summaries, and compressed whole-book context
2. **PG-19 benchmark**: The book-level benchmark (28,752 Gutenberg books, avg 69K words) is directly useful for training and evaluating long-form narrative models
3. **Conceptual parallel to narrative memory**: The compression approach mirrors how human readers maintain story comprehension — detailed recall of recent events, compressed summaries of earlier events, with important/salient details preserved regardless of recency
4. **Complementary to existing collection**: This architecture underpins the kind of context window extension that makes systems like DOME, RecurrentGPT, and Temp-Lora practical; understanding the compression mechanism helps evaluate those papers' context management strategies

## Open Questions
- [ ] How does compression quality degrade with very long sequences (100K+ tokens)?
- [ ] Could the compression function be replaced with a summarization model at the text level (bridging to RecurrentGPT's approach)?
- [ ] What is the interaction between compression and retrieval-augmented approaches (e.g., SCORE's FAISS-based retrieval)?
- [ ] Has the PG-19 benchmark been superseded by newer long-context benchmarks?

## Related Work Worth Reading
- Dai et al. (2019) — TransformerXL: the direct predecessor architecture
- Child et al. (2019) — Sparse Transformer: alternative approach using sparse attention
- Sukhbaatar et al. (2019) — Adaptive attention span: complementary idea (different heads attend different ranges)
- Graves et al. (2016) — Differentiable Neural Computer: inspiration for "most-used" compression
- Kočiskỳ et al. (2018) — NarrativeQA: long-range narrative comprehension task using Gutenberg books
