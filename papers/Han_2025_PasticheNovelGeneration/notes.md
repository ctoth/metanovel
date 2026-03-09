# Pastiche Novel Generation: Creating Fan Fiction You Love in Your Favorite Author's Style

**Authors:** Xueran Han, Yuhan Liu, Mingzhe Li, Wei Liu, Sen Hu, Rui Yan, Zhiqiang Xu, Xiuying Chen
**Year:** 2025
**Venue:** arXiv preprint (arXiv:2502.15616)
**DOI/URL:** https://arxiv.org/abs/2502.15616

## One-Sentence Summary
This paper provides a curriculum-learning-based fine-tuning framework (WriterAgent with WriterLoRA) for training LLMs to generate novel-length pastiche fiction that imitates a specific author's character profiles, plot structure, and writing style.

## Problem Addressed
Current novel generation methods produce texts with generic language, simplistic outlines, and poor stylistic fidelity to target authors. They fail to capture the "irreplaceable qualities of real-world literary classics: engaging plots, vivid characters, and distinctive language." The paper introduces "Pastiche Novel Generation" as a formal task: generating novels that imitate the distinctive features of an original work including character profiles, plot development, and expressive language.

## Key Contributions
- Introduces the **Pastiche Novel Generation** task, requiring generated novels to imitate character profiles, plot structure, and writing style of a specific source work
- Proposes **WriterAgent**, a novel generation system trained via curriculum learning that progresses from stylistic mastery to narrative coherence
- Proposes **WriterLoRA**, a hierarchical LoRA framework with task-specific B-matrices and a shared frozen A-matrix, enabling multi-task specialization without catastrophic forgetting
- Demonstrates superiority on two multilingual datasets (Dream of the Red Chamber in Chinese, Harry Potter in English) over multiple baselines
- Introduces six advanced aspect-based evaluation metrics for writing style and plot development

## Methodology

### Task Formulation
The training data for a novel is hierarchically structured into:
- **Character profiles** $C_i$: name, detailed description, key traits, relationships
- **Plot summaries** $P_j$: key story developments per text segment (sections, not chapters)
- **Text segments** $\{x_1^i, x_2^i, \ldots, x_n^i\}$: narrative text corresponding to each plot

Two core subtasks:
1. **Plot prediction**: predict next plot $\hat{P}_t$ based on previous plots $\{P_1, \ldots, P_{t-1}\}$
2. **Stylish writing**: generate word sequence $\hat{\mathcal{Y}}_t$ from predicted plot $\hat{P}_t$

### Curriculum Learning (3 stages)

**Stage 1 - World Building**: Model learns to generate character profiles from character names.
$$\hat{C}_i = f_{\text{world}}(N_i)$$

**Stage 2 - Plot Structure Learning**: Model predicts next plot from recent $N_p$ plots, using character profiles from Stage 1.
$$\hat{P}_t = f_{\text{plot}}(P_{t-N_p}, \ldots, P_{t-1})$$

**Stage 3 - Stylish Writing**: Model generates narrative text from predicted plots.
$$\hat{\mathcal{Y}}_t = f_{\text{writing}}(\hat{P}_t)$$

### WriterLoRA Architecture

Standard LoRA decomposes weight updates as:
$$\mathbf{h}' = \mathbf{W}_0\mathbf{x} + \Delta\mathbf{W}\mathbf{x} = \mathbf{W}_0\mathbf{x} + \mathbf{B}\mathbf{A}\mathbf{x} \quad (1)$$

Where $\mathbf{W}_0 \in \mathbb{R}^{d \times k}$ is frozen, $\mathbf{B} \in \mathbb{R}^{d \times r}$, $\mathbf{A} \in \mathbb{R}^{r \times k}$, and $r \ll \min(d, k)$.

WriterLoRA extends this with:
- **Shared foundation**: $\mathbf{A}_{\text{Fdn.}}$ (frozen after pretraining) shared across all tasks as a compression matrix extracting core representations
- **Task-specific B-matrices**: $\mathbf{B}_{\text{world}}$, $\mathbf{B}_{\text{plot}}$, $\mathbf{B}_{\text{writing}}$ for each curriculum task

The generalized weight update:
$$\mathbf{h}' = \mathbf{W}_0\mathbf{x} + (\mathbf{B}_{\text{Fdn.}}\mathbf{A}_{\text{Fdn.}} + \sum_t \alpha_t \mathbf{B}_t \mathbf{A}_{\text{Fdn.}})\mathbf{x}$$

Task-specific weights $\alpha_t$ computed via softmax gating:
$$\alpha_t = \frac{\exp(w_t)}{\sum_{t'} \exp(w_{t'})}$$

Where $w_t = 1$ for the active task and $w_{t'} = 0$ for others. This ensures the active task's $\mathbf{B}_t$ dominates while others provide auxiliary contributions.

### Data Preparation
- Text segmented into sections (smaller than chapters, larger than paragraphs) using GPT-4 for semantic similarity-based grouping
- Plot summaries generated per section via GPT-4
- Character profiles sourced from external references (Sohu website for Dream of the Red Chamber, Wikipedia for Harry Potter)

## Key Equations

$$\mathbf{h}' = \mathbf{W}_0\mathbf{x} + \mathbf{B}\mathbf{A}\mathbf{x} \quad \text{(Standard LoRA, Eq. 1)}$$

$$\mathbf{h}' = \mathbf{W}_0\mathbf{x} + (\mathbf{B}_{\text{Fdn.}}\mathbf{A}_{\text{Fdn.}} + \sum_t \alpha_t \mathbf{B}_t \mathbf{A}_{\text{Fdn.}})\mathbf{x} \quad \text{(WriterLoRA)}$$

$$\alpha_t = \frac{\exp(w_t)}{\sum_{t'} \exp(w_{t'})} \quad \text{(Task gating weights)}$$

$$\hat{C}_i = f_{\text{world}}(N_i) \quad \text{(World building)}$$

$$\hat{P}_t = f_{\text{plot}}(P_{t-N_p}, \ldots, P_{t-1}) \quad \text{(Plot prediction)}$$

$$\hat{\mathcal{Y}}_t = f_{\text{writing}}(\hat{P}_t) \quad \text{(Stylish writing)}$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| LoRA rank | $r$ | - | 8 | - | Same for both LoRA and each WriterLoRA module |
| Learning rate | - | - | 1.0e-4 | - | With cosine decay schedule |
| Warmup ratio | - | - | 0.1 | - | Fraction of training steps |
| Dropout rate | - | - | 0.05 | - | Applied to prevent overfitting |
| Batch size | - | - | 1 | - | Per GPU |
| Gradient accumulation steps | - | - | 8 | - | Simulates larger batch |
| Training epochs | - | - | 3 | - | Total training epochs |
| Max sequence length | - | tokens | 2048 | - | Cutoff length |
| Sample limit | - | - | 1000 | - | Max samples per task to control training time |
| Precision | - | - | BF16 | - | For efficiency |
| Recent plots for prediction | $N_p$ | - | not specified | - | Number of recent plots used in plot prediction |
| Parallel workers | - | - | 8 | - | Data preprocessing |
| Checkpoint interval | - | steps | 500 | - | Checkpoint saving frequency |
| Monitoring interval | - | steps | 10 | - | Loss curve monitoring |

## Implementation Details

### Backbone Models
- **Chinese tasks**: ChatGLM, Qwen (ChatGLM2-6B using GLM architecture with bidirectional and autoregressive training)
- **English tasks**: Llama3-8B
- Also tested: Qwen2-7B-Instruct

### Training Infrastructure
- NVIDIA A100 GPU
- AdamW optimizer (decoupled weight decay)
- PyTorch with HuggingFace Transformers
  - ChatGLM2-6B: Transformers v4.30.2
  - Llama 3-8B and Qwen2-7B-Instruct: Transformers v4.45.0
- Training dataset follows Alpaca instruction format
- Multi-task MoE model uses a `task_id` field to classify tasks during training

### Datasets
- **Dream of the Red Chamber**: First 80 chapters for training, last 40 for testing
- **Harry Potter**: First 6 books for training, final book (Deathly Hallows) for testing
- Supplementary data: human-written character introductions, plot summaries via GPT-4

### Evaluation Metrics

**Traditional metrics**: ROUGE-1, ROUGE-2, ROUGE-L

**Advanced aspect-based metrics (GPT-4o scored 1-5)**:
- **Language Style (LS)**: Vocabulary, sentence structure, tone, mood similarity to original
- **Expression Methods (EX)**: Emotional expressions, descriptive language, metaphor consistency
- **Sentence Length and Complexity (SLC)**: Sentence length, structural complexity, paragraph organization
- **Story Mainline (SM)**: Core plotline similarity, thematic/narrative progression alignment
- **Character Behavior and Motivation (CBM)**: Character personality, actions, motivations consistency
- **Emotions (EM)**: Emotional flow, conflict dynamics, relationship consistency

### Curriculum Learning Order
Tasks are presented in order of increasing complexity:
1. Language style learning (pretrain on next-word prediction with $\mathbf{B}_{\text{Fdn.}}$ and $\mathbf{A}_{\text{Fdn.}}$)
2. World building (character profile generation using $\mathbf{B}_{\text{world}}$)
3. Plot structure learning (plot prediction using $\mathbf{B}_{\text{plot}}$ and $\mathbf{B}_{\text{world}}$)
4. Stylish writing (narrative generation using $\mathbf{B}_{\text{writing}}$, $\mathbf{B}_{\text{world}}$, $\mathbf{B}_{\text{plot}}$)

### Key Design Decisions
- $\mathbf{A}_{\text{Fdn.}}$ is frozen after pretraining to prevent catastrophic forgetting and maintain stable representations
- $\mathbf{B}_{\text{Fdn.}}$ collaborates with task-specific B-matrices
- Active task's B-matrix dominates via softmax gating; inactive tasks contribute auxiliary knowledge
- Comparison model MoELoRA uses three pairs of A and B matrices (one per task: world building, plot learning, stylish writing)

## Figures of Interest
- **Fig 1 (page 0):** Comparison of traditional vs. pastiche novel generation showing enhanced narrative depth, character development, and stylistic fidelity
- **Fig 2 (page 3):** Architecture diagram showing pretrain stage and fine-tuning stage with three curriculum phases (world building, plot planning, stylish writing) and how LoRA modules connect
- **Fig 3 (page 6):** Case study showing model output progression through curriculum stages on Dream of the Red Chamber
- **Fig 4 (page 6):** Ablation bar chart showing each component's contribution (curriculum learning, WriterLoRA, frozen A_fdn, WriterAgent)
- **Fig 5 (page 7):** Side-by-side comparison of reference text vs. generated outputs from different models showing character relationship errors, plot inconsistencies, and stylistic deviations
- **Fig 12 (page 13):** Human annotation pie chart showing WriterAgent preferred 73.1% of the time

## Results Summary

### Main Results (Table 1)
WriterAgent consistently achieves the best or second-best scores across all metrics on both datasets:

**Dream of the Red Chamber (Qwen backbone)**:
- ROUGE-1: 34.81 (best), ROUGE-2: 9.73 (best), ROUGE-L: 24.11 (best)
- All six advanced metrics: best scores (LS 3.58, EX 3.25, SLC 3.27, SM 3.19, CBM 3.15, EM 3.12)

**Harry Potter (Llama backbone)**:
- ROUGE-1: 29.24 (best), ROUGE-2: 8.79 (best), ROUGE-L: 23.91 (best)
- All six advanced metrics: best scores (LS 3.05, EX 2.86, SLC 3.29, SM 3.54, CBM 3.03, EM 2.75)

### Ablation Findings
- Removing curriculum learning causes significant performance drop across all metrics
- Removing WriterLoRA (using single LoRA) weakens task-specific adaptation
- Finetuning (unfreezing) the foundation matrix $A_{\text{fdn.}}$ leads to performance degradation
- All components contribute independently

### Human Evaluation
- Two PhD annotators with literary backgrounds
- WriterAgent preferred in 73.1% of cases
- Kappa score of 0.78 (substantial agreement)
- SFT (15.4%) slightly higher than MoELoRA (7.7%) due to better instruction-following

### Key Error Categories in Baselines
1. **Character relationship errors**: Baselines misidentify family roles (e.g., misidentifying Lady Wang as Jia Lian's mother)
2. **Plot inconsistencies**: Baselines prioritize wrong thematic elements (financial vs. political)
3. **Stylistic deviations**: Baselines modernize classical language, lose conciseness, add inappropriate emotional tone

## Limitations
- Relies on GPT-4 for data preparation (plot summaries, text segmentation), creating a dependency on proprietary models
- Evaluated only on two literary works (Dream of the Red Chamber, Harry Potter); generalization to other authors/genres not demonstrated
- Maximum sequence length of 2048 tokens limits the length of individual generated passages
- The paper acknowledges the "pre-trained textual style may not be fully preserved during multi-task learning" for MoELoRA, which WriterAgent addresses but the fundamental tension remains
- Ethical considerations: raises questions about intellectual property when imitating specific authors' styles
- Several limitations remain in capturing the full depth of literary language

## Testable Properties

- **WriterAgent must outperform vanilla LoRA on style metrics**: On both datasets, WriterAgent(backbone) > LoRA(backbone) for LS, EX, SLC metrics
- **Curriculum ordering matters**: Removing curriculum learning (training all tasks simultaneously) must degrade all metrics compared to staged training
- **Frozen A_fdn improves stability**: Unfreezing A_fdn must degrade performance relative to keeping it frozen
- **Task gating concentrates on active task**: For the active task $t$, $\alpha_t$ must be significantly larger than $\alpha_{t'}$ for inactive tasks
- **Plot prediction quality correlates with writing quality**: SM, CBM, and EPM metrics on plot prediction should correlate with overall novel generation quality
- **ROUGE metrics and style metrics can diverge**: A model may score high on ROUGE but low on style metrics (as observed with LoRA models), meaning these capture different aspects

## Relevance to Project
This paper is directly relevant to story generation systems aiming to produce fiction in a specific author's voice. The WriterLoRA architecture demonstrates how to decompose novel writing into learnable subtasks (world building, plot planning, stylish writing) and train them progressively. The curriculum learning approach -- from style mastery to narrative coherence -- provides a principled ordering for multi-aspect story generation training. The six aspect-based evaluation metrics (LS, EX, SLC, SM, CBM, EM) provide a reusable evaluation framework for assessing generated fiction quality. The key insight that style is best learned first (via pretraining) and then preserved while adding plot/character capabilities is applicable to any hierarchical story generation system.

## Open Questions
- [ ] How does WriterLoRA perform with more than 3 curriculum tasks (e.g., adding dialogue, setting description)?
- [ ] What is the optimal value of $N_p$ (number of recent plots for prediction)?
- [ ] How does performance scale with the amount of training data (e.g., more than 80 chapters)?
- [ ] Can the approach work for generating in the style of an author with multiple distinct works (not just one)?
- [ ] How does the approach handle authors with highly distinctive but difficult-to-quantify stylistic features?
- [ ] Would the curriculum learning approach work with prompt-based (non-fine-tuning) methods?

## Related Work Worth Reading
- Hu et al. (2024b) - Nova: iterative planning and search for novelty and diversity in LLM generation
- Ma et al. (2024) - MOPS: modular story premise synthesis for open-ended story generation
- Li et al. (2024a) - MixLoRA: enhancing LLMs via LoRA-based mixture of experts
- Luo et al. (2024) - MoELoRA: contrastive learning guided mixture of experts for parameter-efficient fine-tuning
- Wang et al. (2024a) - Learning personalized alignment for evaluating open-ended text generation
- Han et al. (2024) - IBSEN: Director-actor agent collaboration for controllable and interactive drama script generation

## Collection Cross-References

### Already in Collection
- **Han_2024_IBSEN** - cited as "Han et al., 2024" for director-actor agent collaboration for controllable drama script generation

### Now in Collection (previously listed as leads)
- [[Ma_2024_MoPS]] — modular story premise synthesis; MoPS's combinatorial sampling from nested dictionaries of theme/background/persona/plot provides diverse premises that WriterAgent could use as input
- [[Yao_2019_PlanAndWrite]] — foundational plan-then-write framework; WriterAgent's curriculum learning approach builds on the same hierarchical decomposition principle

### New Leads (Not Yet in Collection)
- Hu et al. (2024b) - "Nova: An iterative planning and search approach to enhance novelty and diversity of LLM generated ideas" - relevant for planning diversity in story generation
- Fan et al. (2018, 2019) - "Hierarchical neural story generation" and "Strategies for structuring story generation" - foundational story generation architectures

### Supersedes or Recontextualizes
- None directly. This paper introduces a new task (pastiche novel generation) rather than extending an existing approach in the collection.
