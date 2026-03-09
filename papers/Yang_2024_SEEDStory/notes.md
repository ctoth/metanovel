# SEED-Story: Multimodal Long Story Generation with Large Language Model

**Authors:** Shuai Yang, Yuying Ge, Yang Li, Yukang Chen, Yixiao Ge, Ying Shan, Yingcong Chen
**Year:** 2024
**Venue:** arXiv preprint (cs.CV), arXiv:2407.08683
**DOI/URL:** https://arxiv.org/abs/2407.08683

## One-Sentence Summary
SEED-Story is a method for generating long interleaved image-text stories using a Multimodal Large Language Model (MLLM) that predicts both text and visual tokens, with a multimodal attention sink mechanism enabling generation of sequences longer than training length.

## Problem Addressed
Existing multimodal story generation methods struggle with: (1) generating long sequences of coherent interleaved text and images, (2) maintaining character/style consistency across generated images, and (3) efficiently handling sequences longer than training length due to KV cache memory limitations in MLLMs.

## Key Contributions
- SEED-Story: An MLLM-based method that generates multimodal stories with rich narrative text and contextually relevant images, using a unified model that predicts both text tokens and visual tokens
- Multimodal Attention Sink: A novel attention mechanism that retains starting tokens, beginning-of-image (BoI), and end-of-image (EoI) tokens in a sliding window, enabling generation of stories with up to 25+ sequences despite training on only 10 sequences
- StoryStream Dataset: A large-scale, high-resolution (480x854) dataset of 257,850 images across 3 cartoon series (Curious George, Rabbids Invasion, The Land Before Time) with narrative-rich text, story length up to 30 sequences, and average text length of 146 words per sentence

## Methodology

### Three-Stage Training Pipeline

**Stage 1: Visual Tokenization & De-tokenization**
- Use Qwen-VL pre-trained ViT-G as visual tokenizer
- Resize images to 448x448, ViT produces features of shape [256, 4096]
- Q-Former (64 learnable queries) processes image embeddings
- SD-XL based de-tokenizer pre-trained to reconstruct images from ViT features
- Parameters optimized using open-world text-image pair data + story data

**Stage 2: Instruction Tuning (Story Generation)**
- Base LLM: LLAMA2-7B, fine-tuned with LoRA (r=6, lora_alpha=32)
- Sequence format: `<bos>[start of story.][User prompt: ][following sequence 1][following sequence 2]...[target sequence]<eos>`
- Random-length subsets sampled per iteration; loss computed on last sequence only
- Text tokens: next-token prediction with Cross Entropy loss
- Image tokens: learnable queries fed through MLLM, output latents compared to target ViT features via cosine similarity loss
- LoRA modules: q_projection_layer, v_projection_layer, k_projection_layer, o_projection_layer, gate_projection_layer, down_projection_layer, up_projection_layer
- Learning rate: 1e-4, ~6 epochs, 8 NVIDIA A800 GPUs

**Stage 3: De-tokenizer Adaptation**
- Fix all MLLM params, fine-tune only SD-XL de-tokenizer
- MLLM output embeddings fed into SD-XL for pixel-level image generation
- Diffusion loss between generated and ground truth images
- Learning rate: 1e-4, weight decay: 0.03, mixed precision (bf16), 3 epochs, 4 A800 GPUs

### Multimodal Attention Sink
- Observation: in MLLMs, attention concentrates on 4 token types: (1) starting tokens (BOS), (2) punctuation tokens, (3) beginning-of-image (BoI) tokens, (4) end-of-image (EoI) tokens
- Unlike text-only StreamingLLM attention sink, punctuation tokens in multimodal context have minimal latent value norms and are excluded
- Mechanism: fixed-size sliding window on KV cache that always retains: starting tokens, image tokens adjacent to BoI, and image tokens adjacent to EoI
- Enables generation beyond training sequence length without quality collapse

## Key Equations

### Image Feature Regression Loss
$$
\mathcal{L}_{reg} = 1 - \text{cos}(\hat{f}_{img}, f_{img})
$$
Where: $\hat{f}_{img}$ = MLLM output image features from learnable queries, $f_{img}$ = target ViT features of ground truth image

### Total Training Loss (Stage 2)
$$
\mathcal{L} = \mathcal{L}_{CE} + \lambda \mathcal{L}_{reg}
$$
Where: $\mathcal{L}_{CE}$ = cross-entropy loss for next text token prediction, $\mathcal{L}_{reg}$ = cosine similarity regression loss for image features, $\lambda$ = balancing hyperparameter (value not specified)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| ViT input resolution | - | pixels | 448x448 | - | Qwen-VL ViT-G |
| ViT feature length | - | tokens | 256 | - | Shape: [256, 4096] |
| Learnable queries (Q-Former) | - | count | 64 | - | For image embedding processing |
| LoRA rank | r | - | 6 | - | For LLAMA2-7B fine-tuning |
| LoRA alpha | - | - | 32 | - | Scaling factor |
| Learning rate (Stages 2&3) | lr | - | 1e-4 | - | Both instruction tuning and de-tokenizer |
| Weight decay (Stage 3) | - | - | 0.03 | - | De-tokenizer adaptation only |
| Training epochs (Stage 2) | - | - | ~6 | - | Instruction tuning |
| Training epochs (Stage 3) | - | - | 3 | - | De-tokenizer adaptation |
| Max training sequence length | - | sequences | 10 | - | Number of image-text pairs in training |
| Max inference sequence length | - | sequences | 25-30 | - | Enabled by multimodal attention sink |
| Image output resolution | - | pixels | 480x854 | - | StoryStream dataset resolution |
| GPUs (Stage 2) | - | - | 8x A800 | - | - |
| GPUs (Stage 3) | - | - | 4x A800 | - | - |

## Implementation Details
- Visual tokenizer: Qwen-VL pre-trained ViT-G
- Visual de-tokenizer: SD-XL based, conditioned on Q-Former output that transforms MLLM output to SD-XL condition embedding shape
- LLM backbone: LLAMA2-7B with LoRA fine-tuning via peft library
- Mixed precision: bf16 for Stage 3
- Sequence format uses special tokens: `<bos>`, `<eos>`, BoI (beginning of image), EoI (end of image)
- Training data: random-length subsequences sampled from full stories

## Figures of Interest
- **Fig 1 (page 1):** Example of 12-sequence multimodal story generation showing consistent characters
- **Fig 3 (page 5):** Full training pipeline overview showing all 3 stages
- **Fig 4 (page 6):** Attention map visualization showing sink tokens + comparison of 4 attention strategies (dense, window, attention sink, multimodal attention sink)
- **Fig 5 (page 7):** StoryStream dataset samples compared to Flintstone and Pororo datasets
- **Fig 6 (page 8):** Quantitative evaluation comparing SEED-Story vs MM-Interleaved (FID + GPT-4V preference)
- **Fig 8 (page 10):** Visual comparison of attention mechanisms for long story generation showing quality degradation without multimodal attention sink

## Results Summary

### FID Scores (lower is better)
- SEED-Story: 62.23 FID
- MM-Interleaved: 65.71 FID

### GPT-4V Preference (SEED-Story vs MM-Interleaved)
- Image Style Consistency: SEED wins 16.1%, MM wins 12.2%, Ties 71.7%
- Story Engagement: SEED wins 35.6%, MM wins 51.7%, Ties 12.8%
- Image-Text Coherence: SEED wins 47.8%, MM wins 17.2%, Ties 35.0%

### Attention Mechanism Comparison (Table 2)
| Mechanism | FID | CLIP Score | Inference Time (s) | Memory (GB) |
|-----------|-----|------------|---------------------|-------------|
| Dense Attn | 119.72 | 0.705 | 569.67 | 37.99 |
| Window Attn | 334.90 | 0.598 | 450.64 | 30.81 |
| Attn Sink | 221.53 | 0.676 | 451.94 | 30.81 |
| Multimodal Attn Sink | **79.67** | **0.728** | 473.98 | 31.82 |

### User Study (Table 3, 125 samples)
| Criteria | MM-Interleaved | SEED-Story | Ties |
|----------|----------------|------------|------|
| Image Quality | 21.3% | 66.2% | 12.5% |
| Image Style Consistency | 7.5% | 78.8% | 13.7% |
| Image Diversity | 21.3% | 75.0% | 3.7% |
| Story Engagement | 37.5% | 55.0% | 7.5% |
| Image-Story Coherence | 5.0% | 86.3% | 8.7% |

### De-tokenizer Adaptation Ablation (Table 4)
- Before 3rd stage: FID 153.93
- After 3rd stage: FID 99.79

### Story Visualization Comparison (Table 6)
| Model | FID | CLIP Score |
|-------|-----|------------|
| LDM | 67.29 | 0.7585 |
| StoryGen | 73.74 | 0.7573 |
| SEED-Story | **67.01** | **0.7793** |

### GPT-4 Score Evaluation (Table 7)
- Style: 8.61/10
- Engaging: 6.27/10
- Coherence: 8.24/10

## Limitations
- **Lack of Realistic Data Experimentation:** Model only validated on animation/cartoon data, not realistic photographic storytelling scenarios
- **Training on Non-Diverse Dataset:** Training limited to 3 cartoon series (Curious George, Rabbids Invasion, The Land Before Time), severely limiting generalization to diverse artistic and narrative styles
- **Closed-set setting:** Only generates stories with characters seen during training; generalizing to unseen characters is acknowledged as future work

## Testable Properties
- Multimodal attention sink must produce lower FID than window attention and standard attention sink when generating sequences longer than training length
- Model trained on sequences of length 10 must be able to generate coherent sequences of length 25+
- De-tokenizer adaptation (Stage 3) must reduce FID compared to no adaptation
- ViT features from tokenizer must have shape [256, 4096] for 448x448 input images
- Learnable query count (64) for Q-Former must match between tokenizer and de-tokenizer paths
- Image features regressed by MLLM must have positive cosine similarity with ground truth ViT features

## Relevance to Project
This paper is primarily about **multimodal** (image+text) story generation, which is tangential to the metanovel project's focus on text-based narrative generation. However, several concepts are relevant:
- The **train-short-test-long** approach via attention sinks could inform strategies for generating stories longer than training context
- The **StoryStream dataset construction pipeline** (keyframe extraction -> MLLM description -> GPT-4 narrative generation) demonstrates a practical pipeline for creating story training data from video sources
- The **multimodal attention analysis** (which tokens receive disproportionate attention) provides insights into how LLMs process long narrative sequences
- The **GPT-4V evaluation methodology** for story quality (style consistency, engagement, coherence) provides a reusable evaluation framework

## Open Questions
- [ ] How does the multimodal attention sink perform when adapted to text-only long story generation?
- [ ] What is the actual value of the loss balancing hyperparameter lambda?
- [ ] How does story quality degrade beyond 25 sequences?
- [ ] Could the dataset construction pipeline (video -> keyframes -> MLLM descriptions -> narrative) be adapted for pure text story datasets?

## Related Work Worth Reading
- Shen & Elhoseiny (2023) - StoryGPT-V: LLMs as consistent story visualizers
- Tian et al. (2024) - MM-interleaved: Interleaved image-text generation via multi-modal feature synchronizer (primary baseline)
- Xiao et al. (2023) - StreamingLLM: Efficient streaming language models with attention sinks (basis for the attention sink mechanism)
- Beltagy et al. (2020) - Longformer: The long-document transformer (window attention basis)
- Liu et al. (2023a) - Intelligent Grimm: Open-ended visual storytelling via latent diffusion models (StoryGen baseline)

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - same first-author last name but different author; that survey covers story evaluation metrics which are relevant to the GPT-4V evaluation approach used here

### New Leads (Not Yet in Collection)
- Shen & Elhoseiny (2023) - StoryGPT-V - relevant for understanding LLM-based story visualization approaches
- Tian et al. (2024) - MM-Interleaved - primary baseline, represents the state-of-the-art in interleaved multimodal generation
- Xiao et al. (2023) - StreamingLLM - attention sink mechanism applicable to long text generation

### Supersedes or Recontextualizes
- None - this paper occupies a distinct niche (multimodal story generation) not covered by existing collection papers
