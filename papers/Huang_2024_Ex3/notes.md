# Ex3: Automatic Novel Writing by Extracting, Excelsior and Expanding

**Authors:** Lei Huang, Jiaming Guo, Guanhua He, Xishan Zhang, Rui Zhang, Shaohui Peng, Shaoli Liu, Tianshi Chen
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2408.08506v2)
**DOI/URL:** https://arxiv.org/abs/2408.08506

## One-Sentence Summary

Ex3 provides a complete pipeline for learning to write novels from existing novel data: extract hierarchical outlines from raw novels via semantic similarity grouping and recursive summarization, fine-tune an LLM on the extracted structure-text pairs, then generate arbitrarily long novels using depth-first tree expansion with entity tracking.

## Problem Addressed

Existing hierarchical plan-then-write approaches for long-form novel generation rely on general-purpose LLMs that lack domain-specific planning and linguistic capability for fiction. The generated novels are sufficiently long but exhibit poor logical coherence, weak characterization, and unnatural language style. The core insight is that LLMs should learn from human novels (like human writers learn from reading) rather than relying solely on prompting.

## Key Contributions

- **Extract**: A bottom-up method for extracting hierarchical structure information (outlines at multiple granularity levels) from raw novel text using semantic similarity-based grouping and recursive LLM summarization
- **Excelsior**: Construction of a fine-tuning dataset pairing structure information with novel text at multiple hierarchical levels, used to fine-tune an open-source LLM (BaiChuan2-13B-Chat) for novel writing
- **Expand**: A depth-first tree-like generation method that enables producing arbitrarily long novels by recursively expanding outlines into sub-outlines then into text, with entity extraction maintaining character coherence
- **Entity Information Extraction**: A running entity database that tracks character information as the novel unfolds, providing contextual knowledge for coherent generation
- Five distinct prompt categories for supervised fine-tuning that cover different hierarchical levels and writing tasks

## Methodology

### Three-Stage Pipeline

**Stage 1: Extracting** - Reverse-engineer hierarchical outlines from existing novels:
1. **Text Grouping by Similarity**: Split novel text into paragraphs, compute pairwise semantic similarity (CoSENT embeddings), use sliding window to find lowest-similarity breakpoints, recursively partition into coherent groups
2. **Chapter Summarizing**: For each chapter, group paragraphs by similarity, summarize each group with LLM, merge group summaries into chapter summary
3. **Recursive Summarizing**: Apply grouping+summarizing recursively across chapters to build multi-level outline hierarchy (chapter summaries -> chapter-group summaries -> novel summary)
4. **Entity Extraction**: Maintain entity database tracking characters, locations, organizations as narrative unfolds; two stages: collection (identify entities in current text + retrieve from DB) and updating (use historical knowledge to update DB entries)

**Stage 2: Excelsior** - Fine-tune LLM on extracted data:
1. Construct five categories of instruction-following prompts at different hierarchical levels (see below)
2. Collect ~800 Chinese web novels (fantasy, suspense, romance, modernity genres)
3. Fine-tune BaiChuan2-13B-Chat for 2 epochs, stopping when loss reaches ~1.0

**Stage 3: Expanding** - Generate novel using depth-first tree expansion:
1. User provides a premise (60-120 words)
2. Writing assistant generates title and introduction
3. Theme and hierarchical depth are specified as hyperparameters
4. Depth-first expansion: outline at each level is expanded into more detailed outlines, until leaf nodes produce actual chapter text
5. Entity database maintained and updated throughout generation
6. Specialized prompts for opening/middle/ending chapters and paragraphs

### Five Prompt Categories for Fine-Tuning

1. **Novel Initialization**: Input: novel tag -> Output: title and introduction
2. **Level Expand (level-0)**: Input: novel tag, title, introduction -> Output: brief outlines (top level)
3. **Level Expand (level-k, k>=1)**: Input: novel tag, title, previous story, previous outline, historical entity info -> Output: more detailed outlines
4. **Opening/Middle-part/Ending Chapters**: Input: novel tag, title, POV, previous outline, current outline, historical entity info -> Output: detailed outlines of chapter sub-parts
5. **Opening/Middle-part/Ending Paragraphs**: Input: novel tag, title, POV, previous outline, current outline, entity info -> Output: main text content

## Key Equations

### Text Grouping by Similarity

Semantic similarity between adjacent paragraphs is computed using cosine distance on CoSENT embeddings:

$$\text{sim}(p_i, p_{i+1}) = \frac{\mathbf{e}_i \cdot \mathbf{e}_{i+1}}{|\mathbf{e}_i||\mathbf{e}_{i+1}|}$$

Where $\mathbf{e}_i$ is the CoSENT embedding of paragraph $i$.

A sliding window of fixed length is applied over the similarity scores; within each window, the paragraph pair with the **lowest** similarity becomes the partition point.

### Termination Criterion for Recursive Summarizing

The algorithm terminates when:
- Only two level-group summaries remain, OR
- Total text length of summaries in previous hierarchy falls below a preset threshold

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Min text length (grouping) | - | Chinese chars | 400 | - | Minimum text in a group |
| Max text length (grouping) | - | Chinese chars | 1800 | - | Maximum text in a group; set by model context window |
| Model window length | - | tokens | 2048 | - | BaiChuan2-13B-Chat context limit |
| Training corpus size | - | novels | ~800 | - | Chinese web novels from internet |
| Genres covered | - | - | 4 | - | Fantasy, suspense, romance, modernity |
| Fine-tuning epochs | - | - | 2 | - | Stopped when loss ~1.0 |
| Premise length | - | words | - | 60-120 | Input premise for generation |
| Medium novel length | - | Chinese chars | ~4k | - | Each char is a word |
| Long novel length | - | Chinese chars | ~10k | - | Each char is a word |
| Hierarchy depth | - | levels | variable | - | Controls output length; user-specified |
| Novel tag | - | - | genre label | - | e.g., "Wuxia", "Fantasy" |
| Number of annotators | - | - | 20 | - | Graduate students, 3 per novel pairwise |
| Embedding model | - | - | CoSENT | - | Pre-trained (Xu, 2023) for Chinese |

## Implementation Details

### Text Grouping Algorithm
1. Embed all paragraphs with CoSENT
2. Compute cosine similarity between all adjacent paragraph pairs
3. Create sliding window over similarity scores; window length = max text length the model can handle
4. Within each window, find the paragraph pair with minimum similarity -> that's the partition point
5. Repeat on remaining unpartitioned text until all groups are within [min_length, max_length]

### Chapter Summarizing Algorithm
1. Group paragraphs within chapter by semantic similarity (same method)
2. For each text group, prompt LLM: "Please write a brief summary of the plot"
3. Concatenate all group summaries as input to LLM
4. Prompt LLM to produce overall chapter summary

### Recursive Summarizing Algorithm
1. Start with chapter summaries for entire novel
2. Group chapter summaries by semantic similarity
3. For each group, summarize with LLM
4. Repeat until termination criterion met (2 groups remaining or below length threshold)
5. This produces a tree of outlines at multiple granularity levels

### Entity Extraction
- Two phases: **Collection** and **Updating**
- Collection: Use LLM to identify entity names in current text; retrieve historical entries from entity DB
- Updating: Feed current text + historical knowledge to LLM; extract key background information about entities
- DB stores: character descriptions, relationships, important events
- Selectively discards less important past info, incorporates new info
- Entity DB evolves with the story's progress

### Depth-First Expansion for Generation
- Hyperparameters: novel tag, level number (hierarchy depth)
- Process: Init -> Level-0 outline -> Level-1 outlines -> ... -> Level-k outlines -> Chapter outlines -> Paragraph text
- At each node, only the current outline branch is expanded (depth-first, not breadth-first)
- Entity extraction runs alongside: after generating text, extract entities and update DB
- Intermediate-level outline expansion can only start after parent outline subtree is complete
- The fine-tuned writing assistant handles text expansion; a separate general-purpose LLM handles entity extraction and DB updates

### Training Details
- Base model: BaiChuan2-13B-Chat (Baichuan, 2023)
- Training: 2 epochs, loss target ~1.0
- Corpora: ~800 Chinese web novels
- Five instruction formats covering all hierarchical levels
- The writing assistant maintains contextual consistency through previous outline, current outline, and historical entity knowledge

## Figures of Interest

- **Fig 1 (page 3):** The Ex3 framework overview - three stages: Extract (structure extraction from novels), Excelsior (corpus construction + fine-tuning), Expand (depth-first novel generation)
- **Fig 2 (page 3):** Text grouping by similarity - shows sliding window over paragraph similarity scores, partition at minimum
- **Fig 3 (page 4):** Chapter Summarizing example - 38 paragraphs grouped into 8 groups, each summarized, then merged
- **Fig 4 (page 4):** Structure-Info Extraction - recursive grouping and summarizing from chapters up to novel summary
- **Fig 5 (page 5):** Entity Information Extraction example - entity database with character entries (King of Morlak, Alice, etc.) showing collection and updating
- **Fig 6 (page 6):** Five categories of prompts for fine-tuning at different hierarchical levels
- **Fig 7 (page 7):** Depth First Generation overview - subgraph A shows outline expansion, subgraph B shows text generation with entity tracking
- **Fig 8 (page 8):** Automation metrics distributions comparing Ex3, baselines, and human-written novels
- **Fig 9 (page 17):** Distribution of word counts in training corpus (~800 novels)
- **Fig 10 (page 17):** Distribution of chapter counts in training corpus

## Results Summary

### Human Evaluation (Pairwise Comparison)

**Medium-length novels (~4k Chinese chars):**
| Comparison | Relevant | Coherent | Event | Diction | Transition | Interesting | Human-like |
|---|---|---|---|---|---|---|---|
| Ex3 vs Rolling-GPT | 13.34 vs **63.34** | **83.34** | **53.33** | **80.00** | **93.34** | **80.00** | **96.67** |
| Ex3 vs DOC | **63.33** | **56.67** | **53.33** | **70.00** | **53.33** | **70.00** | **53.33** |
| Ex3 vs RE3 | **63.33** | **56.67** | **53.33** | **70.00** | **53.33** | **63.33** | **73.33** |
| Ex3 vs RECURRENTGPT | **46.67** | **70.00** | **66.67** | **86.67** | **80.00** | **83.33** | **100.00** |

**Long-length novels (~10k Chinese chars):**
Ex3 maintains significant advantages over all baselines across most metrics.

**Ex3 vs Human-authored novels:**
Still a gap -- human novels score higher on all metrics, but Ex3 is close on Event, Diction, and Interesting.

### Automation Metrics
- **Self-BERTscore**: Ex3 distribution closely matches human-written novels
- **Generation Perplexity**: Ex3 similar to human novels; baselines have higher perplexity
- **Distinct Ratio**: Ex3 comparable to human novels (vocabulary diversity)
- **Protagonist Ratio**: Ex3 closer to human novels than baselines

### Ablation Study
- **NO-TRAIN** (no fine-tuning): Significant degradation across all metrics -- fine-tuning is critical
- **NO-ENTITY** (no entity extraction): Slight degradation in Diction and Interesting, significant in other metrics -- entity tracking helps coherence

### Intermediate Results Validation
- Text grouping: 77.5% appropriate (human judgment)
- Chapter summarizing: 92.5% concise, 80.0% complete (human judgment)
- Recursive summarizing: 92% of annotators confirmed different levels of detail across hierarchy levels; Kendall tau rank correlation coefficient of 0.1777

## Limitations

- Length control is indirect (via hierarchy depth); comprehensive evaluation on longer novels was not performed
- Training and generation focused on **Chinese novels**; cross-language performance untested
- Initial outline may have shortcomings; no auditing/revision mechanism
- Outline expansion in the Expanding stage is transparent and modifiable by users, but this interactive aspect was not evaluated
- Annotator agreement (Fleiss' kappa) is generally low across evaluation metrics, with some values below 0
- The entity extraction module shows modest improvement in ablation; its effectiveness may be genre-dependent

## Testable Properties

- **Grouping similarity**: Paragraphs within the same group should have higher average pairwise similarity than paragraphs across group boundaries
- **Summarization hierarchy**: Higher-level summaries should be strictly shorter than lower-level ones, and each level should contain fewer entries
- **Termination**: Recursive summarizing must terminate (either 2 groups remaining or below length threshold)
- **Entity consistency**: Entity information referenced during generation should match the entity database state at that point in the story
- **Depth-first ordering**: Text generation must follow depth-first traversal of the outline tree -- no sibling outline can be expanded until the current subtree is fully generated
- **Prompt format compliance**: Generated text at each level must match the instruction format for that hierarchical level (e.g., outline vs paragraph text)
- **Premise relevance**: Generated novel content should be semantically related to the input premise (evaluated via Relevant metric)
- **Length monotonicity**: Increasing hierarchy depth should produce longer novels

## Relevance to Project

This paper is directly relevant to the metanovel project's narrative planning and generation pipeline. The three-stage framework provides:

1. **A method for learning narrative structure from existing fiction**: The Extract stage shows how to reverse-engineer hierarchical outlines from raw novels using semantic similarity and recursive summarization. This could be applied to learn planning patterns from any fiction corpus.

2. **A fine-tuning pipeline for domain-specific novel writing**: The Excelsior stage demonstrates that LLMs fine-tuned on structure-text pairs from novels significantly outperform general-purpose LLMs. The five prompt categories provide a reusable template for structuring training data.

3. **A scalable generation architecture**: The depth-first tree expansion with entity tracking provides a concrete mechanism for generating arbitrarily long coherent narratives. The entity database approach maintains character consistency across long texts.

4. **Evaluation framework**: The paper uses both human evaluation (7 metrics: Relevant, Coherent, Event, Diction, Transition, Interesting, Human-like) and automation metrics (Self-BERTscore, Generation Perplexity, Distinct Ratio, Protagonist Ratio) that could be adopted for evaluating metanovel outputs.

The main limitation for direct application is that the paper focuses on Chinese novels and the BaiChuan2-13B-Chat model. The methodology (extract-excelsior-expand) is language-agnostic but would need adaptation for English corpora and different base models.

## Open Questions

- [ ] How does the semantic similarity threshold for text grouping interact with different genres or writing styles?
- [ ] Could the entity extraction approach be extended to track not just characters but also plot threads, themes, and narrative arcs?
- [ ] What is the minimum corpus size needed for effective fine-tuning? (Paper uses ~800 novels)
- [ ] How does the approach perform with larger, more capable base models (e.g., 70B parameter models)?
- [ ] Could the recursive summarization extraction be replaced with or augmented by LLM-based outline extraction?
- [ ] How does performance degrade with increasing hierarchy depth (very long novels)?

## Related Work Worth Reading

- Yang et al. (2022, 2023) - DOC and RE3: Hierarchical story generation baselines that Ex3 outperforms
- Zhou et al. (2023) - RECURRENTGPT: Recurrent generation method for long novels
- Fan et al. (2018, 2019) - Hierarchical neural story generation and strategies for structuring story generation
- Xu et al. (2018) - Coarse-to-fine strategy for extracting events and arranging logical progression

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - Ex3 cites Yang et al. (2022, 2023) for the DOC/RE3 baselines and evaluation setup; the survey provides broader evaluation context
- **Wang_2024_DOME** - Both papers address hierarchical outline-based long-form generation with memory/entity mechanisms; DOME uses dynamic hierarchical outlining while Ex3 uses depth-first tree expansion
- **Wang_2023_EIPEText** - Both papers extract plans from existing narrative corpora; EIPE-text uses QA-based refinement while Ex3 uses similarity-based grouping and recursive summarization

### New Leads (Not Yet in Collection)
- Zhou et al. (2023) - RECURRENTGPT: Recurrent generation baseline for long novels, directly compared in this paper
- Fan et al. (2018) - "Hierarchical neural story generation" - foundational work on hierarchical story generation at ACL 2018
- Fan et al. (2019) - "Strategies for structuring story generation" - follow-up on structuring strategies at ACL 2019
- Xu et al. (2018) - Coarse-to-fine event extraction for story generation planning

### Supersedes or Recontextualizes
- None directly; Ex3 complements the existing papers by providing a distinct data-driven approach (learn from novels) vs. prompt-engineering approaches (DOME, EIPE-text) or critique-based refinement (CritiCS).
