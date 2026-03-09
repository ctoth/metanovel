# With Greater Text Comes Greater Necessity: Inference-Time Training Helps Long Text Generation

**Authors:** Yan Wang, DM, Deng Cai
**Year:** 2024
**Venue:** COLM 2024
**DOI/URL:** https://arxiv.org/abs/2401.11504
**Code:** https://github.com/TemporaryLoRA/Temp-LoRA/tree/main

## One-Sentence Summary

Temp-Lora stores context information from previously generated text into a temporary LoRA module that is progressively trained during inference, enabling long text generation far beyond the model's context window without permanent weight modification or expanded KV caches.

## Problem Addressed

Current long text generation methods (length extrapolation, context window extension) attempt to store all context in the KV cache, which demands substantial hardware resources and degrades beyond ~4x the training window. There is no efficient way to maintain contextual coherence over extremely long sequences (200K-600K+ tokens) without massive memory and compute costs.

## Key Contributions

- **Temp-Lora framework**: A method that embeds context information into a temporary LoRA module during generation, progressively trained on previously generated chunks, then discarded after generation is complete
- **Orthogonal to existing methods**: Compatible with and enhances length extrapolation and context window extension techniques (demonstrated with To-Llama2-7B-32K)
- **Significant efficiency gains**: Can reduce context window to 1/12 of maximum while still improving PPL (51.5% memory reduction, 60.0% latency reduction)
- **Cache reuse strategy**: Reusing cached KV states after LoRA updates (instead of recomputing) accelerates generation without quality loss
- **Attention sink compatibility**: Can be combined with attention sinks (4 initial tokens permanently cached) to eliminate KV recomputation entirely

## Methodology

The framework operates as follows:
1. Text is generated chunk-by-chunk in an autoregressive manner
2. At each step, the most recent $L_\mathcal{X}$ tokens serve as input context
3. When the number of generated tokens reaches chunk size $\Delta$, the chunk is used to train the Temp-Lora module
4. Training input: the $L_T$ tokens preceding the chunk; training output: the chunk itself
5. After training, generation continues with the updated Temp-Lora module
6. On completion, the Temp-Lora module is destroyed (no permanent model modification)

Two deployment strategies:
- **Cascaded**: Pause inference, train Temp-Lora, resume (sequential)
- **Parallelized**: Train Temp-Lora in a background process while inference continues; swap in updated module when ready

## Key Equations

The algorithm is described procedurally (Algorithm 1) rather than with closed-form equations.

Key relationships:

$$L_\mathcal{X} + \Delta \leq \mathcal{W}$$

Where:
- $L_\mathcal{X}$ = input length (number of recent tokens used as context)
- $\Delta$ = chunk size (number of tokens generated before training)
- $\mathcal{W}$ = model's context window size

Training objective: standard language modeling loss where input is $L_T$ tokens preceding the chunk and output is the chunk itself.

$$L_\mathcal{X} = \mathcal{W} - \Delta$$

(Default: $L_\mathcal{X}$ set to maximize context usage within the window)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Chunk size | $\Delta$ | tokens | 1024 | 1024-4096 | Larger = slightly worse PPL but more efficient |
| Input length | $L_\mathcal{X}$ | tokens | $\mathcal{W} - \Delta$ | varies | Most recent tokens used as context |
| Training input length | $L_T$ | tokens | 1024 | - | Tokens preceding chunk used as training input |
| Learning rate | $\alpha$ | - | $5 \times 10^{-5}$ | sensitive | Too small = under-learning; too large = overfitting |
| Epochs | $n$ | - | 2 | 1-5 | 1 epoch gives ~0.2 PPL reduction; >2 risks catastrophic forgetting |
| LoRA rank | $r$ | - | 64 | 16-256 | Robust; PPL essentially stable across this range |
| LoRA alpha | $a$ | - | 64 | - | Standard LoRA scaling |
| LoRA dropout | - | - | 0.05 | - | |
| Warmup | - | chunks | 2 | - | Linear learning rate warmup for first 2 chunks |
| Repetition penalty | - | - | 1.12 | - | For greedy search decoding (translation task) |
| Attention sinks | - | tokens | 4 | - | Number of initial tokens permanently cached |
| Context window | $\mathcal{W}$ | tokens | model-dependent | 2K-32K | 24K optimal for To-Llama2-7B-32K |

## Implementation Details

**Data structures:**
- Standard LoRA module (low-rank weight matrices applied to transformer attention layers)
- KV cache (standard; optionally reduced via shortened context window)

**Initialization:**
- If initial input length exceeds $L_\mathcal{X}$: pre-train Temp-Lora on the full initial context first (line 1-3 of Algorithm 1)
- Otherwise: start with untrained LoRA module

**Training details:**
- Training format: bfloat16
- DeepSpeed ZeRO Stage 2
- Flash Attention V2
- Gradient checkpointing
- Single NVIDIA A800 GPU

**Cache reuse optimization:**
- After updating Temp-Lora, normally must recompute KV states for current $L_\mathcal{X}$ tokens
- Alternative: reuse existing cached KV states with updated model -- empirically no quality loss
- Combined with attention sinks: permanently store 4 initial token KV states, no recomputation needed

**Edge cases:**
- When context tokens < $L_\mathcal{X}$: use all available context as input
- When text is shorter than model's training window: Temp-Lora provides no benefit (acknowledged limitation)
- Dynamic-NTK degrades catastrophically beyond 4x training window; Temp-Lora does not

**Algorithm 1 pseudocode:**
1. If input longer than $L_\mathcal{X}$, pre-train initial Temp-Lora
2. Initialize token counter $i$, chunk counter $k=0$, within-chunk counter $m=0$
3. Set initial context $\mathcal{X}$ to last $\min(L_\mathcal{X}, len(\mathcal{X}))$ tokens
4. While generating:
   - If $m < \Delta$: generate next token using $\Theta_k(\mathcal{X} + \mathcal{Y}[-m:])$, increment counters
   - Else: extract chunk, construct training input ($L_T + m$ tokens), train $\Theta_k$ for $n$ epochs at rate $\alpha$, reset context to last $L_\mathcal{X}$ tokens, reset $m=0$
5. Destroy Temp-Lora module

## Figures of Interest

- **Fig 1 (page 2):** Framework overview showing chunk-by-chunk generation with progressive LoRA training and deletion after completion
- **Fig 2 (page 8):** Three subplots showing PPL sensitivity to (a) epochs, (b) LoRA rank, and (c) learning rate. Key finding: rank is very robust (16-256), epochs optimal at 2, learning rate is the most sensitive parameter

## Results Summary

**PG19 (Novel Generation):**
- Llama2-7B-4K + TL: 5.9% average PPL reduction (9.81 -> 9.23), up to 13.2% on 500K+ segments
- Llama2-13B-4K + TL: 5.3% average PPL reduction
- Mistral-7B + TL: 4.5% average PPL reduction
- To-Llama2-7B-32K + TL: 5.0% average PPL reduction (works on top of already-extended models)
- Cache reuse adds negligible degradation (<0.1% difference)
- Attention sink + TL: slightly better than TL alone (5.5% vs 4.9% in some segments)

**GuoFeng (Discourse-Level Literary Translation, Yi-Chat-6B):**
- zh2en: PPL -23.8%, BLEU +53.2%, COMET +8.4%
- en2zh: PPL -29.1%, BLEU +113.1%, COMET +7.2%

**Efficiency (To-Llama2-7B-32K, parallelized deployment):**
- At $\Delta=1K$, $\mathcal{W}=4K$: PPL -3.4%, memory -51.5%, latency -60.0%
- At $\Delta=1K$, $\mathcal{W}=24K$: PPL -5.0%, memory +0.3 GB (minimal), latency +0.1s (minimal)
- Training Temp-Lora is faster than inference (parallel processing of chunk vs autoregressive generation)

**Dynamic-NTK comparison:**
- Dynamic-NTK collapses at 24K+ context (PPL explodes from 11.2 to 420.6)
- Temp-Lora maintains consistent improvements regardless of length

## Limitations

- **No benefit for short text**: When text length is within the model's training window, Temp-Lora adds nothing
- **Open-domain generation less dramatic**: Novel completion is harder to improve than translation because there's no single "correct" continuation -- PPL improvements are real but more modest than in translation
- **Chunk size trade-off**: Larger chunks are more compute-efficient but store less current information in the LoRA module
- **Requires training hardware during inference**: Unlike pure inference methods, needs GPU memory/compute for LoRA training at generation time
- **Only evaluated on 7B-13B models**: No results on larger models (70B+)

## Testable Properties

- **Constraint**: $L_\mathcal{X} + \Delta \leq \mathcal{W}$ must always hold
- **Monotonic relationship**: PPL improvement increases as text length grows beyond context window ("with greater text comes greater necessity")
- **Robustness**: LoRA rank 16-256 should produce approximately equal PPL (within noise)
- **Epochs bound**: PPL should decrease from 0 to ~2 epochs, then plateau or increase (catastrophic forgetting)
- **Learning rate sensitivity**: Too low or too high learning rates should degrade PPL (U-shaped curve in log space)
- **Cache reuse invariant**: PPL with cache reuse should be within ~0.1 of PPL without cache reuse
- **No permanent modification**: After discarding Temp-Lora, model weights must be identical to original

## Relevance to Project

Temp-Lora is directly relevant to long-form story generation (novel-length text). For a metanovel system:

1. **Chapter-by-chapter generation**: Each chapter can be treated as a chunk, with Temp-Lora trained on previously generated chapters to maintain narrative consistency
2. **Unlimited length**: The framework theoretically supports arbitrary-length generation since context is stored in parameters, not the KV cache
3. **Combinable with planning**: Can be layered on top of hierarchical planning frameworks (like DOME or Agents' Room) -- the planning provides structure while Temp-Lora provides contextual memory
4. **Resource-efficient**: Parallelized deployment means Temp-Lora training can happen while the next chunk is being generated, adding minimal overhead
5. **Pre-training on existing context**: For story generation, the entire outline/plan could be used to pre-train the initial Temp-Lora module before chapter generation begins

## Open Questions

- [ ] How does Temp-Lora perform on 70B+ models? The paper only tests up to 13B
- [ ] Can the Temp-Lora module be selectively updated (e.g., character knowledge vs plot progression)?
- [ ] What happens with branching narratives -- can multiple Temp-Lora checkpoints be maintained?
- [ ] How does Temp-Lora interact with RAG-based approaches? The paper mentions external memory but doesn't combine with it
- [ ] What is the maximum practical text length? Paper tests up to 600K tokens but doesn't establish an upper bound
- [ ] Can Temp-Lora be applied to instruction-tuned/chat models for story generation (vs base models for perplexity)?

## Related Work Worth Reading

- **Sun et al. (2024)** - "Learning to (learn at test time)" - Test-Time Training (TTT) layer, concurrent work using RNN architecture instead of Transformer
- **Hu et al. (2021)** - LoRA: Low-rank adaptation - the foundation technique
- **Xiao et al. (2024)** - Attention sinks - compatible technique for eliminating KV recomputation
- **Chen et al. (2023b)** - Position Interpolation for context extension - representative of the orthogonal approaches Temp-Lora enhances
- **Lan et al. (2023)** - "Copy is all you need" - chunked text retrieval approach, relevant alternative

## Collection Cross-References

### Already in Collection
- **Wang_2024_DOME** - DOME uses dynamic hierarchical outlines with a Memory-Enhancement Module; Temp-Lora could provide an alternative or complementary memory mechanism via parameter-based context storage
- **Wang_2024_Weaver** - Weaver's infinite long text generation feature could potentially benefit from Temp-Lora's approach to context management
- **Huot_2025_AgentsRoomNarrativeGeneration** - Agents' Room's multi-agent framework produces long-form fiction; Temp-Lora could be used as the underlying generation engine to maintain cross-chapter consistency

### New Leads (Not Yet in Collection)
- Sun et al. (2024) - "Learning to (learn at test time)" - TTT layers as RNN-based alternative to Temp-Lora for long context
- Rae et al. (2019) - PG19 benchmark paper - foundational for long text evaluation
- Chen et al. (2024a) - "Long context is not long at all" - data-centric perspective on long-dependency modeling

### Supersedes or Recontextualizes
- None directly. Temp-Lora is orthogonal to the planning and multi-agent approaches in the collection.
