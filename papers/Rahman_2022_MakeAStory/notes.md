# Make-A-Story: Visual Memory Conditioned Consistent Story Generation

**Authors:** Tanzila Rahman, Hsin-Ying Lee, Jian Ren, Sergey Tulyakov, Shweta Mahajan, Leonid Sigal
**Year:** 2022 (submitted Nov 2022, revised May 2023)
**Venue:** arXiv preprint (cs.CV), arXiv:2211.13319v3
**DOI/URL:** https://arxiv.org/abs/2211.13319
**Code:** https://github.com/ubc-vision/Make-A-Story

## One-Sentence Summary
Provides an autoregressive diffusion-based framework (Story-LDM) with a visual memory-attention module that resolves co-references (pronouns like "he", "she", "they") across story frames and maintains character/background consistency in sequential image generation from text descriptions.

## Problem Addressed
Existing text-to-image story generation models require each sentence to explicitly name all characters and settings. Real stories use pronouns and co-references ("she", "they", "it"), which cause existing models to lose track of who is who and what the background should be. No prior work had addressed co-reference resolution in visual story generation.

## Key Contributions
- **Story-LDM**: An autoregressive latent diffusion model that extends LDM with a memory-attention module for sequential story frame generation
- **Memory-attention module**: A novel attention mechanism that uses sentence similarity to retrieve relevant visual context from previously generated frames, enabling implicit co-reference resolution
- **Extended datasets**: Modified MUGEN (added 2 characters, 4 backgrounds, referential text), FlintstonesSV (added pronoun references), and PororoSV (added pronoun references) datasets for evaluating reference resolution in story generation
- **Novel evaluation metrics**: Character and background classification accuracy/F1 using fine-tuned Inception-v3 for measuring consistency

## Methodology
1. **Latent Diffusion Backbone**: Use a pre-trained Latent Diffusion Model (LDM) that operates in compressed latent space via an encoder E and decoder D, rather than pixel space
2. **Autoregressive Structure**: Generate frames sequentially -- each frame Z^m is conditioned on all previous frames Z^{<m} and all sentences S^{<=m}
3. **Memory-Attention Module**: At each diffusion step, combine:
   - **Cross-attention** (C_attn): Current frame features attend to current sentence
   - **Memory-attention** (M_attn): Current sentence queries previous sentences to weight previous frame features
   - Output = C_attn + M_attn
4. **Text Encoding**: BERT tokenizer + pre-trained text transformer from LDM
5. **Frame Encoding**: Frame encoder E with positional information for sequence position

## Key Equations

### Forward/Reverse Diffusion (Eq. 1)
$$q(\mathbf{x}_{1:T} | \mathbf{x}_0) := \prod_{i=1}^{T} \mathcal{N}(\mathbf{x}_t; \sqrt{1-\beta_t}\mathbf{x}_{t-1}, \beta_t \mathbf{I})$$
$$p_\theta(\mathbf{x}_{0:T}) = p_\theta(\mathbf{x}_T) \prod_{i=1}^{T} p(\mathbf{x}_{t-1} | \mathbf{x}_t)$$
Where: $\{\beta_i\}_{i=1}^T$ is the variance schedule, $\mathbf{x}_T \sim \mathcal{N}(0, \mathbf{I})$

### Standard Diffusion Objective (Eq. 2)
$$\mathcal{L}_{DM} := \mathbb{E}_{t, \mathbf{x}, \epsilon} \left[ \|\epsilon - \epsilon_\theta(\mathbf{x}_t, t)\|_2^2 \right]$$
Where: $\epsilon \sim \mathcal{N}(0, \mathbf{I})$, $\epsilon_\theta(\mathbf{x}_t, t)$ are denoising autoencoders

### Latent Diffusion Objective (Eq. 3)
$$\mathcal{L}_{LDM} := \mathbb{E}_{t, E(\mathbf{Z}), \epsilon} \left[ \|\epsilon - \epsilon_\theta(\mathbf{Z}_t, t)\|_2^2 \right]$$
Where: $E$ is the encoder mapping $\mathbf{I} \in \mathbb{R}^{H \times W \times 3}$ to $\mathbf{Z} \in \mathbb{R}^{h \times w \times c}$

### Cross-Attention (Eq. 4)
$$\text{Attention}(\mathbf{K}, \mathbf{Q}, \mathbf{V}) = \text{softmax}\left(\frac{\mathbf{Q}\mathbf{K}^T}{\sqrt{d}}\right) \cdot \mathbf{V}$$
Where: $\mathbf{Q} = \mathbf{W}_Q \cdot \hat{f}(\mathbf{Z})$, $\mathbf{K} = \mathbf{W}_K \cdot f(\mathbf{y})$, $\mathbf{V} = \mathbf{W}_V \cdot f(\mathbf{y})$

### Conditional LDM Objective (Eq. 5)
$$\mathcal{L}_{LDM} := \mathbb{E}_{t, E(\mathbf{I}), \epsilon} \left[ \|\epsilon - \epsilon_\theta(\mathbf{Z}_t, f(\mathbf{y}), t)\|_2^2 \right]$$

### Conditional Generative Process for Single Frame (Eq. 6)
$$p(\mathbf{Z}^m | \mathbf{Z}^{<m}, \mathbf{S}^{\leq m}) = p(\mathbf{Z}^m_T | \mathbf{Z}^{<m}, \mathbf{S}^{\leq m}) \prod_{i=1}^{T} p(\mathbf{Z}^m_{i-1} | \mathbf{Z}^m_i, \mathbf{Z}^{<m}, \mathbf{S}^{\leq m})$$

### Memory-Attention Keys/Queries/Values (Eq. 7)
$$\mathbf{Q} = \mathbf{W}_Q \cdot f(\mathbf{S}^m), \quad \mathbf{K} = \mathbf{W}_K \cdot f(\mathbf{S}^{<m}), \quad \mathbf{V} = \mathbf{W}_V \cdot \hat{f}(\mathbf{Z}^{<m})$$
Where: Query is current sentence, Keys are previous sentences, Values are previous frame latents

### Story-LDM Objective for Single Frame (Eq. 8)
$$\mathcal{L}_{story\text{-}LDM} = \mathbb{E}_{\mathbf{Z}, \epsilon, t} \left[ \|\epsilon - \epsilon_{\theta^m}(\mathbf{Z}^m_t, \mathbf{S}^{\leq m}, \mathbf{Z}^{<m}, t)\|_2^2 \right]$$

### Full Story Generation (Eq. 9)
$$p(\mathbf{Z}^{0:M} | \mathbf{S}^{0:M}) = p(\mathbf{Z}^0 | \mathbf{S}^0) \prod_{m=1}^{M} p(\mathbf{Z}^m | \mathbf{Z}^{<m}, \mathbf{S}^{\leq m})$$

### Cross-Attention Computation (Eq. 10)
$$C_{attn} = \sum_i \hat{f}(\mathbf{Z}^m)_i f(\mathbf{S}^m)_i$$

### Memory-Attention Computation (Eq. 11)
$$M_{attn} = \sum_{k=1}^{m-1} \sum_i \hat{f}(\mathbf{Z}^k)_i f(\mathbf{S}^k)_i f(\mathbf{S}^m)_i$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Diffusion time-steps | T | steps | Not specified (standard LDM) | - | Fixed Markov chain length |
| Variance schedule | {beta_i} | - | Standard LDM schedule | - | Per time-step noise schedule |
| Image dimensions | H x W | pixels | Dataset-dependent | - | Input image spatial dims |
| Latent dimensions | h x w x c | - | LDM default | - | Compressed latent space |
| Query projection | W_Q | R^{d x d_q} | Learned | - | Attention projection matrix |
| Key projection | W_K | R^{d x d_k} | Learned | - | Attention projection matrix |
| Value projection | W_V | R^{d x d_v} | Learned | - | Attention projection matrix |
| Story length | M | frames | 4 (MUGEN), varies (others) | - | Number of frames per story |
| Avg references per story | - | count | 3 (MUGEN), 4.61 (Flintstones), 1.16 (Pororo) | - | Co-references in text |
| Number of characters | - | count | 3 (MUGEN), 7 (Flintstones), 9 (Pororo) | - | Per dataset |
| Number of backgrounds | - | count | 6 (MUGEN), 323 (Flintstones), None (Pororo) | - | Per dataset |

## Implementation Details
- **Backbone**: Pre-trained Latent Diffusion Model (LDM) from [45] (https://github.com/CompVis/latent-diffusion)
- **Text encoding**: BERT tokenizer + pre-trained text transformer from LDM
- **U-Net modification**: Standard 2D U-Net augmented with both cross-attention and memory-attention layers after each downsampling/upsampling operation
- **Frame encoder**: Includes positional encoding for frame sequence position
- **Attention module output**: Sum of cross-attention and memory-attention (C_attn + M_attn)
- **Generation**: Autoregressive -- frame 0 generated from sentence 0 alone, subsequent frames conditioned on all prior frames and sentences
- **Initialization**: Diffusion model parameters initialized from pre-trained LDM weights
- **Memory grows linearly**: For frame m, memory contains m-1 previous (frame latent, sentence) pairs
- **Conditioning applied at every diffusion step**: Both cross-attention and memory-attention applied at all T denoising steps for each frame

## Figures of Interest
- **Fig 1 (page 1):** Comparison of referential vs non-referential story text for FlintstonesSV and MUGEN datasets
- **Fig 2 (page 3):** Full Story-LDM architecture diagram showing autoregressive structure, memory-attention module, and how query/key/value work across frames
- **Fig 3 (page 6):** MUGEN qualitative results -- Story-LDM vs LDM showing character/background consistency improvements
- **Fig 4 (page 6):** FlintstonesSV qualitative results showing consistent characters across frames
- **Fig 5 (page 7):** Comparison with DuCo-StoryGAN and VLC-StoryGAN on FlintstonesSV
- **Fig 6 (page 7):** Comparison with story continuation methods (StoryGANc, StoryDALL-E) -- Story-LDM solves harder problem without first-frame input
- **Fig 7 (page 8):** Story diversity -- different outputs for same storyline
- **Fig 8 (page 8):** Branching storylines -- generating different consistent continuations from shared prefix

## Results Summary

### FlintstonesSV (with referential text)
| Metric | LDM (no refs) | LDM (with refs) | Story-LDM (with refs) |
|--------|---------------|------------------|----------------------|
| Char-acc | 79.86 | 57.38 | **69.19** |
| Char-F1 | 92.33 | 78.68 | **86.59** |
| BG-acc | 48.02 | 44.19 | 35.21 |
| BG-F1 | 37.86 | 28.25 | **28.80** |
| FID | 61.40 | 87.39 | **69.49** |

### MUGEN (with referential text)
| Metric | LDM | Story-LDM |
|--------|-----|-----------|
| Char-acc | 31.39 | **93.40** (+62pp) |
| Char-F1 | 21.28 | **95.60** (+74pp) |
| BG-acc | 15.74 | **92.19** (+76pp) |
| BG-F1 | 18.66 | **92.37** (+74pp) |
| FID | 120.99 | **62.16** |

Key observation: References make the task considerably harder (LDM drops ~22pp char-acc when references added to Flintstones). Story-LDM recovers most of this gap. On MUGEN (more cross-scene references), gains are massive (~62pp char-acc improvement).

## Limitations
- Background consistency on FlintstonesSV is not fully resolved (BG-acc 35.21 vs 48.02 for reference-free LDM)
- Evaluation limited to relatively simple cartoon/game domains (Flintstones, Pororo, MUGEN platformer)
- No evaluation on photorealistic or complex natural scene domains
- Memory grows linearly with story length -- scalability to very long stories not addressed
- The model resolves co-references implicitly through visual similarity rather than explicit entity tracking
- No human evaluation reported (only automatic metrics)
- Does not handle story generation from scratch -- requires paired text-image training data

## Testable Properties
- **Character consistency**: When the same character is referenced (by name or pronoun) across frames, the generated character should be visually consistent (measurable via character classification accuracy)
- **Background consistency**: When story text implies the same location, background should be preserved; when text indicates a scene change, background should change (measurable via background classification)
- **Reference resolution**: Replacing character names with pronouns should not degrade character accuracy if the memory module is working correctly (the gap between ref/no-ref performance should be small)
- **Memory ablation**: Removing the memory-attention module should cause significant degradation in character/background consistency scores
- **Monotonic improvement with memory**: As more frames are generated (more memory context available), reference resolution should improve or at least not degrade
- **FID quality**: Generated images should have FID comparable to or better than non-memory baselines

## Relevance to Project
This paper is primarily about **visual** story generation (text-to-image sequences), not text-to-text narrative generation. However, its core architectural pattern -- using a memory-attention module where the current step queries previous steps based on textual similarity to retrieve relevant context -- is a transferable design pattern for maintaining entity/setting consistency in sequential narrative generation of any modality. The co-reference resolution problem (resolving "he/she/they" to the correct entity based on context) is directly relevant to long-form text story generation where tracking characters across chapters/scenes is critical. The evaluation metrics (character/background classification for consistency) suggest analogous approaches for evaluating entity consistency in text-based stories.

## Open Questions
- [ ] How does the memory module scale to very long stories (e.g., 50+ frames)?
- [ ] Would an explicit entity tracking mechanism outperform the implicit soft-attention approach?
- [ ] Can the memory-attention pattern be adapted for text-only story generation (e.g., LLM-based) to maintain character/setting consistency?
- [ ] What is the computational overhead of the memory-attention module vs. standard LDM?
- [ ] How sensitive is performance to the number of co-references in the text?

## Related Work Worth Reading
- Rombach et al. (2022) [45] - Latent Diffusion Models (LDM) -- the backbone architecture
- Li et al. (2019) [30] - StoryGAN -- original story visualization task definition
- Maharana & Bansal (2022) [36] - StoryDALL-E -- story continuation with pretrained transformers
- Maharana & Bansal (2021) [34] - VLCStoryGAN -- integrating visuospatial, linguistic, commonsense structure
- Seo et al. (2017) [47] - Visual reference resolution using attention memory for visual dialog -- inspiration for the memory module
- Chen et al. (2022) [5] - Character-centric story visualization via visual planning and token alignment
- Hayes et al. (2022) [19] - MUGEN dataset -- the base dataset extended in this paper

## Collection Cross-References

### Already in Collection
- None of the cited papers are currently in the collection.

### New Leads (Not Yet in Collection)
- Rombach et al. (2022) "High-resolution image synthesis with latent diffusion models" - Foundation model architecture, relevant for understanding diffusion-based generation
- Li et al. (2019) "StoryGAN: A sequential conditional GAN for story visualization" - Original story visualization formulation
- Maharana & Bansal (2022) "StoryDALL-E: Adapting pretrained text-to-image transformers for story continuation" - Alternative approach using pretrained models
- Seo et al. (2017) "Visual reference resolution using attention memory for visual dialog" - The memory pattern that inspired this work

### Supersedes or Recontextualizes
- None -- this paper addresses visual story generation, which is a different domain from the text-based narrative generation papers currently in the collection.
