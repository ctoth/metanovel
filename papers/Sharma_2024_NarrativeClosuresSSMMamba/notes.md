# Crafting Narrative Closures: Zero-Shot Learning with SSM Mamba for Short Story Ending Generation

**Authors:** Divyam Sharma, Divya Santhanam
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2410.10848v1, cs.CL)
**DOI/URL:** https://arxiv.org/abs/2410.10848

## One-Sentence Summary
This paper fine-tunes a small Mamba SSM (370M parameters) using LoRA/PEFT on the ROCStories corpus to generate single-sentence story endings from 4-sentence prompts, achieving comparable BERT/BLEU/ROUGE scores to zero-shot GPT-3.5 but with higher perplexity.

## Problem Addressed
Existing work on the ROCStories/Story Cloze task focused on *selecting* the correct ending from multiple choices rather than *generating* endings. This paper addresses open-ended story ending generation as a text generation task rather than a classification task.

## Key Contributions
- Fine-tuned Mamba-370m (a selective state-space model) for story ending generation using LoRA + PEFT + SFTTrainer, published as the first SSM model for story generation on HuggingFace
- Compared SSM-Mamba against GPT-3.5 (zero-shot with prompt engineering) and two baselines (random selection, N-gram) on BERT, METEOR, BLEU, ROUGE, perplexity, and human evaluation
- Demonstrated that a resource-constrained fine-tuned SSM can approach GPT-3.5 quality on short story ending generation

## Methodology
1. **Data**: ROCStories Corpora (98,161 five-sentence stories from Spring 2016 and Winter 2017). Input = first 4 sentences, target = 5th sentence.
2. **Preprocessing**: Tokenization (AutoTokenizer), text cleaning, segmentation with [SEP] token between body and ending, vectorization.
3. **Baselines**: Random selection from 5th-sentence pool; N-gram model (orders 2, 4, 7, 10; final eval on 10-gram).
4. **SSM-Mamba**: Fine-tuned Mamba-370m-hf using PEFT with LoRA configuration and SFTTrainer. Trained on ~40,000 stories, tested on ~2,000. Checkpoint-based training due to GPU timeout constraints.
5. **GPT-3.5**: Pre-trained model with prompt engineering (Chain-of-Thought and In-Context Learning tested; final prompt: "Write a conclusion to the following story:" + 4 sentences). Tested on ~3,000 data points.

## Key Equations
No novel equations presented. The paper uses standard SSM formulation conceptually:
- State representation encodes narrative elements (plot points, character development) as vectors
- Dynamics model transitions states from narrative beginning through middle to ending via [SEP] token
- Observation model generates text from hidden states

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Learning rate (Mamba) | lr | - | 2e-3 | - | Higher than typical; compensated with L2 regularization |
| Batch size (Mamba) | - | - | 8 | - | |
| Epochs (Mamba) | - | - | 1 | - | Single epoch due to GPU constraints |
| L2 regularization | - | - | 0.01 | - | Weight decay factor |
| LR scheduler | - | - | linear | - | Linear decay |
| Model size (Mamba) | - | params | 370M | 140M-2.8B | Largest that fit on single GPU |
| Training data size | - | stories | ~40,000 | - | Subset of 98,161 total |
| Test data size (Mamba) | - | stories | ~2,000 | - | |
| Test data size (GPT-3.5) | - | stories | ~3,000 | - | |
| Loss function | - | - | Cross-Entropy | - | Standard next-token prediction |
| Optimizer | - | - | AdamW | - | |

## Implementation Details
- **Model**: `state-space/Mamba-370m-hf` from HuggingFace
- **Fine-tuning stack**: PEFT library + LoRA configuration + SFTTrainer wrapper
- **Prompt format for Mamba**: Story sentences followed by "Complete this story by generating its last line to give it a logical ending:"
- **Prompt format for GPT-3.5**: "Write a conclusion to the following story:" + first 4 sentences
- **GPU constraints**: Single GPU on university cluster with SLURM job timeout; used checkpoint save/reload with SLURM dependency chaining to train across multiple jobs (10,000 stories per job)
- **LoRA details**: Rank and target modules determined experimentally (specific values not reported)
- **Output length**: Single sentence (the 5th/concluding sentence)

## Figures of Interest
- **Fig 1 (page 3):** SSM-Mamba Training and Generation pipeline diagram showing ROCStories -> split into 4+1 sentences with [SEP] token -> Mamba-370m -> fine-tuned model -> generation of 5th sentence. Shows checkpoint save/reload loop and evaluation on 1000 stories.

## Results Summary

### Baseline Results (Table 3)
| Metric | Random Selection | N-gram (n=10) |
|--------|-----------------|---------------|
| BERT (F1) | 0.869 | 0.852 |
| METEOR | 0.083 | 0.053 |
| BLEU | 0.001 | 0.000 |
| ROUGE1 | 0.070 | 0.053 |
| Perplexity | 140.054 | 518.247 |
| Human Score (1-5) | 1.0 | 1.5 |

### Final Model Results (Table 4)
| Metric | SSM-Mamba | GPT-3.5 |
|--------|-----------|---------|
| BERT (F1) | 0.878 | 0.878 |
| METEOR | 0.100 | 0.206 |
| BLEU | 0.013 | 0.013 |
| ROUGE1 | 0.180 | 0.186 |
| Perplexity | 171.000 | 48.881 |
| Human Score (1-5) | 3.9 | 4.2 |

- Both final models significantly outperform baselines on all metrics
- GPT-3.5 and SSM-Mamba have identical BERT and BLEU scores
- GPT-3.5 wins on METEOR (0.206 vs 0.100), perplexity (48.9 vs 171.0), and human score (4.2 vs 3.9)
- SSM-Mamba's high perplexity attributed to insufficient training time to learn writing style
- Without fine-tuning, Mamba just repeated input context; fine-tuning was essential

## Limitations
- Only tested Mamba-370m due to single-GPU memory constraints (wanted 2.8B)
- SSM-Mamba perplexity much worse than GPT-3.5 (171 vs 49), attributed to limited training
- GPT-3.5 not fine-tuned on the corpus (too expensive), so comparison is zero-shot vs fine-tuned
- Human evaluation done only by the two authors (225 endings each), not independent evaluators
- Single-sentence endings only; no long-form generation
- ROCStories are very simple 5-sentence everyday stories; no evaluation on complex narratives
- LoRA rank and target module specifics not reported
- No statistical significance testing on metric differences

## Testable Properties
- BERT F1 score for generated endings should be >= 0.87 (both models achieved this on ROCStories)
- Generated endings should be single sentences (model trained on single-sentence targets)
- Fine-tuned Mamba without any fine-tuning repeats input context (baseline behavior)
- Increasing training data should improve metrics (paper saw iterative improvement with more training)
- Higher learning rate (2e-3) with L2 regularization (0.01) needed for fast convergence under GPU time constraints

## Relevance to Project
This paper has **marginal** relevance to the metanovel project. It addresses single-sentence story ending generation for very short (5-sentence) commonsense stories, not long-form narrative generation. The key potentially relevant aspects are:
1. The use of SSM (Mamba) architecture for narrative text, suggesting SSMs could be explored as alternatives to transformers for story generation
2. The evaluation framework (BERT, METEOR, BLEU, ROUGE, perplexity, human scores) as a reference for comparing story generation models
3. The LoRA/PEFT fine-tuning approach for adapting small models to narrative tasks with limited compute

However, the paper does not address planning, multi-agent generation, long-form coherence, character development, or any of the core challenges relevant to novel-length story generation.

## Open Questions
- [ ] Would larger Mamba models (1.4B, 2.8B) significantly outperform GPT-3.5 on this task?
- [ ] How would SSM-based models perform on longer narrative generation tasks (paragraphs, chapters)?
- [ ] What were the specific LoRA rank and target module configurations that worked best?
- [ ] How does the model perform on stories outside the ROCStories distribution (different genres, complexity levels)?

## Related Work Worth Reading
- Gu and Dao (2023) - "Mamba: Linear-time sequence modeling with selective state spaces" - the foundational SSM architecture used here
- Mostafazadeh et al. (2016) - ROCStories corpus and Story Cloze benchmark - the dataset and evaluation framework
- Radford et al. (2018) - GPT pre-training on BooksCorpus, SOTA on ROCStories - transformer baseline for story understanding

## Collection Cross-References

### Already in Collection
- No directly cited papers appear in the current collection.

### New Leads (Not Yet in Collection)
- Gu and Dao (2023) - "Mamba: Linear-time sequence modeling with selective state spaces" - foundational SSM architecture; relevant if exploring non-transformer models for story generation
- Mostafazadeh et al. (2016) - ROCStories corpus and Story Cloze benchmark - standard short story dataset/evaluation
- Radford et al. (2018) - "Improving language understanding by generative pre-training" - GPT pre-training, relevant as transformer baseline for story tasks

### Supersedes or Recontextualizes
- None. This paper does not extend or correct any paper in the current collection.
