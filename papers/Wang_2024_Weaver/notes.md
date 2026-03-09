# Weaver: Foundation Models for Creative Writing

**Authors:** Tiannan Wang, Jiamin Chen, Qingrui Jia, Shuai Wang, Royu Fang, Huilin Wang, Zhaowei Gao, Chunzhao Xie, Chuou Xu, Jihong Dai, Yibin Liu, Jialong Wu, Shengwei Ding, Long Li, Zhiwei Huang, Xinle Deng, Teng Yu, Gangan Ma, Han Xiao, Zixin Chen, Danjun Xiang, Yunxia Wang, Yuanyuan Zhu, Yi Xiao, Jing Wang, Yiru Wang, Siran Ding, Jiayang Huang, Jiayi Xu, Yilihamu Tayier, Zhenyu Hu, Yuan Gao, Chengfeng Zheng, Yueshu Ye, Yihang Li, Lei Wan, Xinyue Jiang, Yujie Wang, Siyu Cheng, Zhule Song, Xiangru Tang, Xiaohua Xu, Ningyu Zhang, Huajun Chen, Yuchen Eleanor Jiang, Wangchunshu Zhou
**Year:** 2024
**Venue:** arXiv preprint (AIWaves Inc.)
**DOI/URL:** https://arxiv.org/abs/2401.17268

## One-Sentence Summary

Weaver is a family of writing-specialized LLMs (1.8B to 34B parameters) that are continually pre-trained on curated literary/writing corpora, aligned using a novel instruction backtranslation and Constitutional DPO pipeline with expert-annotated writing principles, and outperform GPT-4 on creative writing benchmarks.

## Problem Addressed

Generalist LLMs such as GPT-4, despite strong general capabilities, produce texts that lack creativity, human-like style, and literary quality when used for writing tasks. This stems from two issues: (1) pre-training on massive low-quality web text makes backbones prone to generating fluent but uncreative "predictable" text, and (2) alignment via crowdsource annotators (who are not professional writers) using RLHF/DPO on model-generated pairs produces stylistically bland outputs. The paper argues domain-specific LLMs for writing are necessary to bridge this gap.

## Key Contributions

- **Weaver model family**: Four sizes (Mini 1.8B, Base 6B, Pro 14B, Ultra 34B) built on LLaMA-style Transformer decoders, continually pre-trained on curated high-quality writing corpora (books, fiction, stories, articles) with a 1:1 fiction-to-nonfiction ratio and 4:1 Chinese-to-English mix
- **Instruction backtranslation for writing**: A pipeline that synthesizes instruction-response pairs from high-quality human-written texts (stories, fiction, articles, blog posts) rather than relying on crowdsource annotation, producing ~500,000 pairs across 34 subdomains and 10+ task types
- **Constitutional DPO**: A novel preference optimization method where professional editors annotate writing principles (with positive/negative examples and rationales), then GPT-4 generates principled negative examples by deliberately violating these principles -- producing cleaner preference data than standard RLAIF/RLCD pipelines
- **WriteBench**: A benchmark of 1000+ Chinese writing instructions across four domains (fiction, creative non-fiction, technical, marketing) with LLM-based and human evaluation
- **WawaWriter**: A human-AI collaborative writing platform featuring multi-agent co-editing, personal knowledge bases via RAG, personalized writing style profiles, and infinite long text generation via recurrent prompting

## Methodology

### Pre-training
- Initialize from powerful open-source LLMs (LLaMA family)
- Continual pre-training on carefully filtered writing corpus: books, fiction, stories, news articles, papers, reports, social media
- Rule-based + ML-based filtering to remove low-quality text
- 1:1 ratio of fiction to non-fiction; 4:1 Chinese to English
- Context length: 4096 tokens; trained with Megatron-Deepspeed, Flash Attention 2, AdamW optimizer, BFloat16 precision

### Data Synthesis (Instruction Backtranslation)
1. Collect high-quality texts written by professional writers/content creators (sourced from web novels, stories, social media, academic papers, etc. -- see Table 2 for 34 subdomains)
2. For each subdomain-task pair, annotate 5 cases showing how to construct instruction-response pairs
3. Select a text span as the output, then infer the context and instruction that would produce it
4. Use GPT-4 with Chain-of-Thought few-shot prompting to synthesize instruction-response pairs at scale
5. Score and filter using GPT-3.5-turbo; select top-ranked ~400,000 pairs for SFT

### Abilities Trained
- **Instruction following**: Content writing, outlining, polishing/editing, style transferring, expanding/simplifying, brainstorming, reviewing
- **Instruction annotation**: Generate instructions for given text (extends backtranslation)
- **Literary critic/evaluation**: Judge and compare writing quality
- **RAG**: 10% of training data augmented with retrieved relevant context
- **Function calling**: Synthesized tool-use data for editor APIs, web search, etc.

### Alignment
- **SFT**: Fine-tune on 400,000 selected instruction-response pairs; 3-5 epochs; cosine LR schedule
- **Constitutional DPO**:
  1. Professional editors annotate 200+ principles across domains (with positive/negative examples + rationales)
  2. Select 500 highest-rated SFT samples per subdomain as positive examples
  3. GPT-4 identifies which principle best explains the quality, then generates a counterpart violating that principle
  4. Results in 25,000 preference pairs
  5. Standard DPO training for 3-5 epochs with beta=0.1

### Routing Agent
- A routing agent dynamically dispatches queries to the appropriate Weaver model size based on complexity, balancing quality and compute cost

## Key Equations

The paper uses standard DPO loss (Rafailov et al., 2023):

$$\mathcal{L}_{\text{DPO}}(\pi_\theta; \pi_{\text{ref}}) = -\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma \left( \beta \log \frac{\pi_\theta(y_w|x)}{\pi_{\text{ref}}(y_w|x)} - \beta \log \frac{\pi_\theta(y_l|x)}{\pi_{\text{ref}}(y_l|x)} \right) \right]$$

Where $(y_w, y_l)$ are the preferred and dispreferred responses, $\pi_\theta$ is the policy model, $\pi_{\text{ref}}$ is the reference model, and $\beta = 0.1$ controls divergence from reference.

## Parameters

| Model | Params | Layers | d_model | Heads | Context | Seq Batch | LR | Pre-train Tokens |
|---|---|---|---|---|---|---|---|---|
| Weaver Mini | 1.8B | 24 | 2048 | 16 | 4096 | 512 | 1e-4 | 50B |
| Weaver Base | 6B | 32 | 4096 | 32 | 4096 | 512 | 1e-4 | 50B |
| Weaver Pro | 14B | 40 | 5120 | 40 | 4096 | 512 | 1e-4 | 40B |
| Weaver Ultra | 34B | 60 | 7168 | 56 | 4096 | 520 | 5e-5 | 18B |

Architecture: Pre-Norm with RMSNorm, SwiGLU activation, Rotary Embedding (RoPE), Grouped-Query Attention (GQA).

## Implementation Details

- **Training infrastructure**: Megatron-Deepspeed with Flash Attention 2
- **SFT dataset**: ~1,000,000 samples synthesized, filtered to 400,000 for training
- **DPO dataset**: 25,000 preference pairs from Constitutional DPO pipeline
- **SFT training**: 3-5 epochs, global batch size 256, cosine LR (1e-5/2e-5 for large models, 4e-5 for small)
- **DPO training**: 3-5 epochs, global batch size 40 (Ultra) or 32 (others), linear LR 5e-7, 5% warmup
- **Routing**: Agent dispatches to Mini/Base/Pro/Ultra based on query complexity
- **WawaWriter platform features**:
  - Human-AI co-editing with customizable writing agents in collaborative editors
  - Personal knowledge bases (document upload, web page saving, VectorDB storage, semantic retrieval during writing)
  - User profile-based personalized writing (style analysis from writing history)
  - Infinite long text generation via recurrent prompting (outline-then-generate iteratively)

## Results Summary

### LLM-based Evaluation (WriteBench, GPT-4 as judge)
- Weaver Ultra achieves the highest overall score (8.54) across Style, Relevance, and Creativity
- Weaver Ultra surpasses GPT-4 (8.19) and GLM-4 (8.32) despite being ~10x smaller than GPT-4
- Weaver Pro (14B) outperforms all open-source models including those 5x larger (Qwen-72B-Chat: 7.80)
- Even Weaver Mini (1.8B, score 7.71) is competitive with generalist 6-14B models

### Human Evaluation (Elo Rating, 44 professional Chinese writers/editors, 3540 comparisons)
- Fiction writing: Weaver Ultra (1657) > GPT-4 (1508) > ERNIE-Bot-4.0 (1477) > Gemini Pro (1430) > GLM-4 (1425)
- Overall: Weaver Ultra (1576) > GLM-4 (1521) > GPT-4 (1501) > Gemini Pro (1454) > ERNIE-Bot-4.0 (1445)
- Weaver Ultra leads on creativity, style, and fluency; GPT-4/GLM-4 better on relevance (instruction-following)

### User Study (5 professional writers, fiction + blog post tasks)
- Compared to GPT-4, Weaver Ultra improves writer productivity by 47% (3x faster)
- Weaver stories preferred by editors 4 out of 5 times
- Main advantage: generates more creative, human-like text requiring less post-editing

## Limitations

- WriteBench first release is Chinese-only (models support both Chinese and English, but benchmark evaluation is Chinese-focused)
- Models are bilingual (Chinese/English) with 4:1 Chinese bias in pre-training
- Context length limited to 4096 tokens (shorter than many current models)
- Constitutional DPO requires expert annotators (professional editors) for principle annotation -- not easily scalable to new domains without expert involvement
- User study is small-scale (5 writers)
- The paper acknowledges GPT-4 and GLM-4 have better instruction-following/relevance, suggesting Weaver sacrifices some controllability for creativity

## Relevance to Metanovel

**Highly relevant across multiple dimensions:**

1. **Domain-specific LLM training pipeline**: The complete pre-training-to-alignment pipeline for building writing-specialized models is directly applicable. The instruction backtranslation method (collecting professional writing then reverse-engineering instructions) is a practical data synthesis approach for training creative writing models.

2. **Constitutional DPO for writing quality**: The idea of having professional editors define writing principles (e.g., "fiction perspective should remain consistent with the outline," "outlines should not be too brief or general, omitting key plot points") and using these to generate principled negative examples for DPO is a powerful approach for aligning models to literary quality standards.

3. **Multi-agent co-editing (WawaWriter)**: The platform design where multiple writing agents collaborate in a shared document, each with customizable goals, directly relates to Metanovel's multi-agent generation approach. Agents operate inside the editor alongside humans.

4. **Recurrent prompting for infinite text**: The "outline-then-generate" iterative approach for long text generation (from RecurrentGPT, Zhou et al. 2023a) integrated into WawaWriter is relevant for generating novel-length content.

5. **RAG for writing**: Training models to natively use retrieved context during writing (not just prompt engineering) -- 10% of SFT data includes retrieved passages -- is relevant for maintaining consistency in long narratives.

6. **Routing agent**: Dynamic model selection based on query complexity could be useful for a system that needs to balance quality and cost across different writing subtasks (e.g., outline generation vs. prose generation).

7. **WriteBench evaluation**: The benchmark design (covering fiction writing, outlining, polishing, brainstorming, style transfer, etc.) provides a template for evaluating creative writing systems.

## Open Questions

- [ ] How well do Weaver models perform on English-only creative writing tasks (given 4:1 Chinese bias)?
- [ ] Can the Constitutional DPO pipeline be replicated with English-language editors and principles?
- [ ] How does the routing agent decide complexity? What features/criteria are used for dispatch?
- [ ] What specific recurrent prompting strategy does WawaWriter use for infinite long text -- how does it maintain coherence over very long (100K+ word) narratives?
- [ ] How do the writing agents in WawaWriter communicate and coordinate during multi-agent co-editing?
- [ ] Is the SFT/DPO data or WriteBench available publicly? (Paper mentions github.com/aiwaves-cn/WriteBench)

## Related Work Worth Reading

- **RecurrentGPT (Zhou et al., 2023a)**: Recurrent prompting for long text generation; integrated into WawaWriter
- **Agents framework (Zhou et al., 2023b)**: Framework for building controllable language agents; used for WawaWriter's writing agents
- **LongForm (Koksal et al., 2023)**: Instruction backtranslation with corpus extraction
- **Humpback (Li et al., 2023)**: Self-alignment with instruction backtranslation
- **RLCD (Yang et al., 2023a)**: Prompting LLMs for positive/negative examples for reward model training
- **Constitutional AI (Bai et al., 2022)**: Foundation for principle-based alignment
- **Self-Align (Sun et al., 2023)**: Self-alignment methods for LLMs
- **DPO (Rafailov et al., 2023)**: Direct preference optimization without reward models

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** - EIPE-text uses RecurrentGPT (Zhou et al., 2023a) as a baseline, which Weaver integrates into WawaWriter for infinite long text generation
- **Bae_2024_CollectiveCritics** - CritiCS uses DOC (Yang et al., 2023b) as its primary baseline; Weaver cites the same DOC paper for long story coherence with outline control
- **Yang_2024_StoryEvaluationSurvey** - The evaluation survey covers LLM-as-judge approaches that are used in Weaver's WriteBench evaluation (GPT-4 as judge, Elo rating from human eval)

### Now in Collection (previously listed as leads)
- [[Zhou_2023_RecurrentGPT]] — core technique for infinite-length story generation via recurrent prompting; integrated into WawaWriter platform for long-form generation
- [[Yang_2023_DOC]] — hierarchical outline control for long-form stories; DOC is the baseline approach that Weaver's WawaWriter platform builds beyond

### New Leads (Not Yet in Collection)
- Rafailov et al. (2023) - "Direct preference optimization" - foundational alignment method underlying Constitutional DPO
- Li et al. (2023) - "Self-alignment with instruction backtranslation" - basis for Weaver's data synthesis pipeline
- Bai et al. (2022) - "Constitutional AI" - principle-based alignment framework extended by Weaver to writing quality

### Supersedes or Recontextualizes
- None identified. Weaver is complementary to existing collection papers rather than superseding them. It provides the model-training perspective (how to build writing-specialized LLMs) while papers like DOME, EIPE-text, and Agents' Room focus on generation frameworks/architectures.
