# PlotMachines: Outline-Conditioned Generation with Dynamic Plot State Tracking

**Authors:** Hannah Rashkin, Asli Celikyilmaz, Yejin Choi, Jianfeng Gao
**Year:** 2020
**Venue:** EMNLP 2020
**URL:** https://arxiv.org/abs/2004.14967
**Code:** https://github.com/hrashkin/plotmachines

## One-Sentence Summary
PlotMachines is a GPT-based narrative transformer that generates multi-paragraph stories from keyword outlines by maintaining a dynamic memory matrix (the "plot state") that tracks which outline elements have been used and captures the evolving document topic, updated via a gated mechanism after each paragraph.

## Problem Addressed
Large language models like GPT-2 generate fluent text but fail to maintain coherent plots when conditioned on outlines -- they either ignore outline elements, over-repeat certain points, or lose track of what has already been mentioned. The core problem is that standard LMs have no mechanism for tracking which parts of a plan have been executed and what the current narrative state is.

## Key Contributions
- Formulation of **outline-conditioned story generation**: given a set of keyword phrases describing key characters/events, generate a coherent multi-paragraph narrative
- **Dynamic plot state tracking** via a memory matrix M = [K; D] with gated updates that tracks outline usage (K) and latent document state (D)
- **Discourse structure tokens** (_i_, _b_, _c_) that let the model learn different writing styles for introduction, body, and conclusion paragraphs
- **Preceding context representation** (h^{i-1}) that summarizes the previous paragraph as a fixed vector to condition the next paragraph
- Three new datasets for outline-conditioned generation: Wikiplots, WritingPrompts, NYTimes
- Evidence that dynamic plot state tracking produces tighter, more consistent plots than GPT-2/Grover baselines

## Methodology

### Task Definition
Given an outline o (a list of keyword phrases separated by special _kw_ tokens, terminated by _endkw_), generate a multi-paragraph story P = {p^1, p^2, ..., p^T}.

At each time step i, PlotMachines generates paragraph p^i conditioned on:

$$
(P^i, h^i) = \text{PM}(o, d^i, h^{i-1}, M^{i-1})
$$

Where:
- $o$ = outline representation (Sec 3.1)
- $d^i$ = discourse representation for paragraph position (Sec 3.2)
- $h^{i-1}$ = preceding context vector from previous paragraph (Sec 3.3)
- $M^{i-1}$ = memory/plot state matrix (Sec 3.4)

### 3.1 Outline Representation
The plot outline is the **constant** input to the model -- it is treated as a sequence of tokens and used as input for the transformer for each paragraph that is generated. Special tokens delimit plot points:

```
strange phone call _kw_ detective _endkw_
```

The outline is truncated to maximum n tokens and prepended to the generation input sequence.

### 3.2 Discourse Representation
Three special tokens encode narrative position:
- **_i_** = introduction paragraph (first paragraph)
- **_b_** = body paragraph (middle paragraphs)
- **_c_** = conclusion paragraph (last paragraph)

Appended to the outline in the input sequence. This lets the model learn different writing styles for different story parts (e.g., scene-setting in intros, resolution in conclusions).

### 3.3 Preceding Context Representation (h^{i-1})
An embedded representation of the previous paragraph, computed as the **average embedding** of GPT output representations of words from the previous paragraph, using a **static** (non-finetuned) GPT model.

$h^{i-1}$ is used as the initial input to the transformer architecture (prepended to the input sequence as shown in Figure 2).

### 3.4 Memory Representation (THE PLOT STATE)

This is the core contribution. Memory M is a $\mathbb{R}^{d \times 2n}$ matrix consisting of two stacked sub-matrices:

$$M = [K; D]$$

Where:
- **K** ($\mathbb{R}^{d \times n}$): A set of vectors keeping track of **outline points** -- which parts of the outline have been mentioned. K is initialized with embeddings representing each of the tokens in the outline.
- **D** ($\mathbb{R}^{d \times n}$): A matrix storing a **latent topic distribution** of what's been written so far. D is randomly initialized.

The j-th column of memory at timestep i is denoted $M^i_j$.

#### Memory Update (Gated Mechanism)

After generating paragraph i, the memory is updated using the **average GPT output representation** of the previous paragraph ($h^{i-1}$) and the current memory:

$$
g = \sigma(W_1 M^{i-1}_j + W_2 h^{i-1})
$$

$$
\hat{M}^i_j = \tanh(W_3 M^{i-1}_j + W_4 h^{i-1})
$$

$$
M^i_j = (1 - g) \odot \hat{M}^i_j + g \odot M^{i-1}_j
$$

Where:
- $W_1, W_2, W_3, W_4$ are all $\mathbb{R}^{d \times d}$ matrices
- $g$ is a gating vector (sigmoid output) controlling how much each memory cell updates
- $\sigma$ = sigmoid function
- $\odot$ = element-wise multiplication
- The update is applied independently to **each column j** of the memory

**Intuition:** The gate $g$ learns to control how much each memory cell should change based on what was just written. For K (outline tracking), this means marking outline elements as "used" when they appear in generated text. For D (document state), this captures how the narrative topic evolves.

#### Memory Attention in Transformer Blocks

The memory is integrated into the GPT transformer via **extra attention** over the memory matrix. Each transformer block includes:
1. Standard **self-attention** over the input sequence
2. Additional **cross-attention** over the memory matrix $M^i$

The attention module uses the transformer's hidden states as queries (Q) and the memory matrix for keys (K) and values (V). This allows every generated token to attend to the current plot state.

### 3.5 Training and Decoding

- Training: standard language model next-token prediction
- At training time, gold representations of previous paragraphs update memory and compute $h^{i-1}$
- At decoding time: model generates paragraph, uses its own predictions to compute $h^{i-1}$ and update memory
- Assumes 5 paragraph structure: introduction, 3 body, conclusion (based on dataset)

## Key Equations

Memory state definition:
$$M = [K; D] \in \mathbb{R}^{d \times 2n}$$

Gated memory update:
$$g = \sigma(W_1 M^{i-1}_j + W_2 h^{i-1})$$
$$\hat{M}^i_j = \tanh(W_3 M^{i-1}_j + W_4 h^{i-1})$$
$$M^i_j = (1 - g) \odot \hat{M}^i_j + g \odot M^{i-1}_j$$

Generation conditioned on:
$$(P^i, h^i) = \text{PM}(o, d^i, h^{i-1}, M^{i-1})$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Embedding dimension | d | - | 1024 | - | GPT-2 medium |
| Max outline tokens | n | tokens | 100 | - | Truncation limit |
| Memory dimensions | M | d x 2n | 1024 x 200 | - | [K;D] stacked |
| Max paragraph tokens | - | tokens | 400 | - | Per paragraph for Wikiplots |
| Max sequence length | - | tokens | 922 | - | GPT-2 limit |
| Outline memory dimensions | - | d x n | 1024 x 100 | - | K matrix |
| Document state dimensions | - | d x n | 1024 x 100 | - | D matrix |
| Sampling | - | - | nucleus (p=0.9) | - | With repetition penalties |
| Backbone | - | - | GPT-2 | - | Also tested with Grover (345M) |

## Implementation Details
- Built on top of GPT-2 (also tested with GPT-2 medium 345M param and Grover 345M)
- Used HuggingFace GPT-2 implementation, fine-tuned using ADAM optimizer
- Nucleus sampling with p=0.9 and repetition penalties (Holtzman et al., 2019; Keskar et al., 2019)
- h^{i-1} computed via a **separate static GPT** model (not finetuned) -- average of output embeddings
- Memory attention added as extra attention mechanism in transformer blocks (parallel to self-attention)
- Outline extraction uses RAKE (Rapid Automatic Keyword Extraction) -- domain-independent keyword extraction based on word frequency and co-occurrence
- 5 paragraph structure: intro + 3 body + conclusion
- Training generates entire document conditioned on outline (not paragraph-by-paragraph teacher forcing across paragraphs)

### Data Structures
- **Memory matrix M**: $\mathbb{R}^{d \times 2n}$ -- top half K initialized from outline embeddings, bottom half D randomly initialized
- **Context vector h**: $\mathbb{R}^d$ -- average GPT embedding of previous paragraph
- **Outline token sequence**: keyword phrases separated by _kw_ tokens
- **Discourse tag**: single token (_i_, _b_, or _c_) appended to input

### Outline Extraction (for dataset creation)
- Uses RAKE algorithm (Rose et al., 2010)
- Filters keywords with overlapping n-grams
- Inspired by similar RAKE-based methods for story skeletons (Peng et al., 2018)
- Extracts ordered list of 3-8 word phrases from each paragraph

## Figures of Interest
- **Fig 1 (page 1):** Outline-conditioned generation concept. Shows outline phrases dispersed across a plot dynamics graph, with the story weaving them together.
- **Fig 2 (page 4):** Full PlotMachines architecture. Shows memory update (gated mechanism), memory attention in transformer blocks, input representation (h^{i-1} + outline + discourse tag), and output paragraph representation.
- **Fig 3 (page 7):** Head-to-head comparison bar chart -- PlotMachines vs. other models on narrative flow, utilization, ordering.
- **Fig 4 (page 8):** Number of paragraphs mentioning each outline point -- shows PlotMachines with memory covers outline points more evenly than baselines (which over-repeat certain points).

## Results Summary

### Automatic Metrics (ROUGE on Wikiplots, WritingPrompts, NYTimes)
- PlotMachines (GPT-2) achieves higher ROUGE scores than GPT-2 baseline and comparable/higher than Grover across all datasets
- Memory component is critical: PM-NoMem variants consistently underperform full model
- Discourse tokens help but are less critical than memory

### Human Evaluation
- **Narrative Flow**: PlotMachines rated best on repetitiveness, transition quality, and on-topic consistency
- **Outline Utilization**: PlotMachines preferred >50% of time over GPT and Grover for better keyword utilization
- **Full Story Ratings**: PlotMachines preferred in majority vote across utilization, narrative flow, and ordering
- **Ordering**: PlotMachines achieves ~60% accuracy on ordering task (humans can tell correct paragraph order)

### Key Ablation Findings
- PM-NoMem-NoDisc (no memory, no discourse tokens): performs slightly better than base GPT-2, confirming importance of context representation
- PM-NoMem (has discourse but no memory): worse than full model, showing discourse alone insufficient
- Full PlotMachines: consistently best across all metrics
- **Memory is the most critical component** -- it provides both outline tracking and document state

### Diversity
- PlotMachines has generally lower self-BLEU diversity scores than some models but higher than others
- Grover tends to over-repeat outline points (2x as much as gold reference)
- PlotMachines with memory covers outline points more evenly

## Limitations
- Limited to 5-paragraph structure (simplifying assumption)
- Outline extraction via RAKE is imperfect -- not all key narrative elements may be captured
- Memory size fixed at n (outline token count) -- doesn't scale independently
- Still uses relatively small GPT-2 (345M) -- modern LLMs may change the picture
- Document state D is randomly initialized with no semantic grounding
- No explicit mechanism for ensuring ALL outline points are covered
- Evaluation on relatively short stories (avg 5-15 paragraphs)

## Testable Properties
- Memory matrix M must always be $\mathbb{R}^{d \times 2n}$ (dimensions preserved through updates)
- Gate values g must be in [0, 1] (sigmoid output)
- K portion of memory should change more for columns corresponding to outline tokens that appeared in the generated paragraph
- Full model should achieve higher ROUGE than PM-NoMem variant (memory ablation must degrade performance)
- Discourse tokens _i_, _b_, _c_ should produce stylistically different text for same outline
- Each paragraph's generation must be conditioned on ALL four inputs: outline, discourse tag, previous context, memory

## Relevance to Project

**Directly applicable patterns for metanovel:**

1. **Plot state as memory matrix**: The M = [K; D] decomposition into "what's in the plan" (K) and "what's happened so far" (D) is a clean architecture for any plan-conditioned generation system. K tracks plan coverage, D tracks narrative state.

2. **Gated memory update**: The gated update mechanism is a principled way to evolve state between generation steps. Applicable to chapter-by-chapter novel generation where you need to track which plot points have been addressed.

3. **Discourse structure tokens**: Simple but effective way to get different writing styles for different story positions. Could extend to more granular tags (rising action, climax, falling action, resolution).

4. **Outline as constant input + memory as evolving state**: This separation of static plan from dynamic state is exactly the architecture pattern needed for long-form generation. The outline stays fixed; the memory captures what's been written.

5. **Cross-attention over plot state**: Integrating the memory into the transformer via cross-attention (rather than just prepending to input) is more parameter-efficient and allows the model to selectively attend to relevant state.

**Comparison to other papers in collection:**
- DOME (Wang_2024) extends this with temporal knowledge graphs instead of flat memory
- SCORE (Yi_2025) uses item-state tracking which is more structured than PlotMachines' latent D matrix
- FACTTRACK (Lyu_2024) decomposes events into pre/post facts -- more explicit than PlotMachines' implicit tracking
- RecurrentGPT (Zhou_2023) uses natural language memory instead of vector memory
- This paper is conceptually foundational: it established that **dynamic state tracking during outline-conditioned generation** is necessary and beneficial

## Open Questions
- [ ] How does this scale to novel-length (100+ paragraphs) generation?
- [ ] Would the K matrix benefit from structured attention (attending to specific outline points rather than all)?
- [ ] How does this compare to modern LLMs with 100K+ context windows that could hold the full outline + all previous text?
- [ ] Could the gated update mechanism be replaced with a more explicit "mark as used" operation for outline points?

## Related Work Worth Reading
- **Fan et al., 2018** - WritingPrompts dataset and hierarchical neural story generation (foundational dataset used here)
- **Yao et al., 2019** - Plan-and-Write (AAAI) -- the outline-to-story baseline approach
- **Fan et al., 2019** - Strategies for structuring story generation with controllable entities
- **Peng et al., 2018** - Skeleton-based model for coherence in narrative generation (RAKE-based outline extraction)
- **Tambwekar et al., 2019** - Controllable neural story plot generation via reward shaping (IJCAI)
- **Shen et al., 2019** - Towards generating long and coherent text with multi-level latent variable models (ACL)

## Collection Cross-References

### Already in Collection
- **Mostafazadeh_2016_StoryClozeROCStories** — cited as ref 19; ROCStories corpus used as foundational commonsense story resource
- **Yang_2023_DOC** — DOC builds directly on PlotMachines, extending outline-conditioned generation with detailed hierarchical outlines; DOC is the most-cited baseline in the collection and explicitly cites PlotMachines
- **Yang_2022_Re3** — Re3 iterative generation framework cites PlotMachines as a prior outline-conditioned approach

### Cited By (in Collection)
- **Yang_2023_DOC** — cites PlotMachines as a key prior work in outline-conditioned generation
- **Yang_2022_Re3** — cites as outline-conditioned generation baseline
- **Chen_2021_TVStoryGen** — cites in context of story generation with structured inputs
- **Chen_2024_HoLLMwood** — cites as prior work on narrative generation
- **Du_2023_StoryWars** — cites in survey of story generation methods
- **Guan_2022_STORAL** — cites in related work on story generation
- **Guan_2022_LOT** — cites in related work
- **Chhun_2022_HANNA** — cites in evaluation benchmark context
- **Wang_2023_CONCOCT** — cites as outline-conditioned generation method
- **Pei_2024_SWAG** — cites as prior story generation approach
- **Zhu_2023_E2EStoryPlotGenerator** — cites as baseline for plot generation
- **Zhu_2023_NarrativeUnderstandingSurvey** — cites in survey of narrative generation methods
- **Lyu_2024_FACTTRACK** — cites in context of state tracking for narratives

### Now in Collection (previously listed as leads)
- [[Yao_2019_PlanAndWrite]] — the foundational plan-and-write paradigm that PlotMachines builds upon; Yao's static/dynamic schema comparison directly informed PlotMachines' dynamic memory approach

### New Leads (Not Yet in Collection)
- Kiddon et al. (2016) — "Globally coherent text generation with neural checklist models" (EMNLP) — pioneered checklist-based tracking of input coverage, directly inspiring the K matrix
- Fan et al. (2018) — "Hierarchical neural story generation" (ACL) — foundational WritingPrompts dataset; hierarchical generation baseline

### Conceptual Links (not citation-based)
**Outline/plan-conditioned generation lineage:**
- **Wang_2024_DOME** — Strong. DOME's Dynamic Hierarchical Outline extends PlotMachines' core insight (dynamic state during plan-conditioned generation) but replaces the flat memory matrix with temporal knowledge graphs and uses Campbell's five-stage theory instead of intro/body/conclusion discourse tags. Both address the same fundamental problem: static outlines are insufficient, state must evolve during generation.
- **Wang_2023_CONCOCT** — Strong. CONCOCT addresses the upstream problem of outline quality (ensuring uniform concreteness/pacing) that feeds into outline-conditioned generators like PlotMachines. The vaguest-first expansion algorithm produces the kind of well-paced outlines PlotMachines consumes.
- **Wang_2023_EIPEText** — Strong. EIPEText's QA-based plan evaluation and iterative refinement addresses plan quality before generation, complementing PlotMachines' focus on plan execution with state tracking.
- **Zhou_2023_RecurrentGPT** — Strong. RecurrentGPT solves the same problem (maintaining coherence across paragraphs with memory) but replaces PlotMachines' vector memory matrix with natural language memory (short-term + long-term VectorDB), representing the natural-language-memory vs. vector-memory design axis.

**State tracking approaches:**
- **Yi_2025_SCORE** — Strong. SCORE's item state tracking (extracting and updating object/character states per episode) is a more structured, explicit version of PlotMachines' latent D matrix. Where PlotMachines uses a learned gated update, SCORE uses explicit extraction and structured representation.
- **Lyu_2024_FACTTRACK** — Strong. FACTTRACK decomposes narrative events into pre-facts and post-facts with time-validity intervals -- a more explicit, auditable version of what PlotMachines' memory implicitly captures. Both track "what's true now" during generation, but FACTTRACK makes it symbolic and checkable.

**Generation architecture:**
- **Huang_2024_Ex3** — Moderate. Ex3's entity information database for character consistency during depth-first tree expansion addresses the same consistency challenge as PlotMachines' memory, but at a different granularity (entity-level vs. document-level state).
- **Wan_2025_CogWriter** — Moderate. CogWriter's cognitive writing theory decomposition (planning, translating, reviewing, monitoring) provides a higher-level framework that could incorporate PlotMachines-style state tracking within its generation ("translating") phase.
- **Zhu_2023_E2EStoryPlotGenerator** — Moderate. Distills multi-call DOC pipeline (which descends from PlotMachines) into single-call models via SFT, showing that the planning capabilities PlotMachines introduced can be compressed into end-to-end models.
