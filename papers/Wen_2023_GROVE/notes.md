# GROVE: A Retrieval-augmented Complex Story Generation Framework with A Forest of Evidence

**Authors:** Zhihua Wen, Zhiliang Tian, Wei Wu, Yuxin Yang, Yanqi Shi, Zhen Huang, Dongsheng Li
**Year:** 2023
**Venue:** Findings of EMNLP 2023
**URL:** https://arxiv.org/abs/2310.05388

## One-Sentence Summary
GROVE provides a retrieval-augmented framework that generates stories with complex plots by retrieving exemplary human-written stories, then iteratively extracting "evidence forests" (background/context information) via asking-why prompting to fill narrative ambiguities, and finally rewriting the story with selected evidence chains integrated.

## Problem Addressed
LLM-based story generation struggles to produce narratives with both complex and credible plots. Existing methods rely on detailed prompts to guide LLMs toward target conditions, which inadvertently restricts creative potential. The challenge is balancing controllability (meeting target conditions like genre, mood, subject, plot) with complexity (multiple interleaving plotlines, rich backstory, credible world-building). GROVE addresses this by leveraging information from exemplary human-written stories rather than relying solely on detailed instructions.

## Key Contributions
- A retrieval repository of human-written stories indexed by extracted conditions (mood, genre, subject, plot) that provides few-shot examples to prompt LLMs for complex story generation
- An iterative "asking-why" prompting scheme that builds a **forest of evidence** -- tree-structured background information that compensates for ambiguities in the generated initial story
- An evidence chain selection and story rewriting mechanism that picks the most fitting evidence paths and integrates them into the narrative to enhance complexity and credibility
- Comprehensive evaluation showing GROVE outperforms baselines (ICL, CoT, Prompt-E, Story-S) on both human and automatic evaluation across grammar, coherence, likability, relevance, complexity, and creativity

## Methodology

### Overview (Figure 1, page 3)
GROVE operates in a multi-step pipeline:

1. **Repository Construction** (offline): Collect raw stories from the internet. For each story, use LLM to extract conditions (mood, genre, subject, plot) via prompt templates. Store as pairs of (extracted_conditions, story).

2. **Retrieval** (inference): Given target conditions $C = \{c_1, \ldots, c_m\}$, compute recommendation score $s$ for each story in repository $R$ based on cosine similarity of condition embeddings. Retrieve top-$k$ stories as few-shot examples.

3. **Initial Story Generation**: Use retrieved stories as few-shot prompts to generate an initial story from the LLM.

4. **Evidence Forest Construction** (asking-why prompting):
   - Identify $\mathcal{N}$ ambiguities (unclear/unexplained aspects) in the initial story
   - For each ambiguity, iteratively ask "why" to build an evidence tree of depth $I$
   - Each node branches into $b$ evidence pieces
   - Result: a forest $\mathcal{F}$ of $\mathcal{N}$ trees, each of depth $I$ with branching factor $b$

5. **Evidence Chain Selection**: From each evidence tree, select the optimal chain (root-to-leaf path) by evaluating each chain's quality via LLM scoring, then picking the best chain per tree.

6. **Story Rewriting**: Feed the selected evidence chains back to the LLM to rewrite the initial story, integrating the background information naturally.

### Repository Construction (Section 3.2.1)
- Collect raw stories $\mathcal{D} = \{d_1, d_2, \ldots, d_n\}$ from the internet
- For each story $d_j$, construct prompt templates for each target condition type (mood, genre, subject, plot)
- Use LLM to extract each condition $\tilde{c}_i$ by feeding $prompt_i(d_j)$
- Each story $d_j$ with its extracted conditions $\tilde{C}_j = \{\tilde{c}_1, \ldots, \tilde{c}_m\}$ forms an item $(\tilde{C}_j, d_j)$ in repository $R$
- Final repository: $R = \{(\tilde{C}_j, d_j)\}_{j=1}^{|\mathcal{D}|}$

### Repository Retrieval (Section 3.2.2)

## Key Equations

### Recommendation Score
$$s = \sum_{i}^{m} \cos(f(\tilde{c}_i), f(c_i))$$
Where:
- $f(\cdot)$ is an off-the-shelf semantic encoder (SBERT, Reimers and Gurevych 2019)
- $\tilde{c}_i$ is the extracted condition from a repository story
- $c_i$ is the target condition
- $m$ is the number of condition types
- Stories in $R$ are sorted by recommendation score $s$; top-$k$ selected as few-shot examples

### Evidence Tree Structure
Each evidence tree $\mathcal{E}$ rooted at ambiguity node:
- Root = ambiguity identified in the initial story
- Each non-leaf node branches into $b$ child evidence nodes
- Depth = $I$ iterations of asking-why
- Total nodes per tree: $\sum_{l=0}^{I} b^l$

### Evidence Chain
An evidence chain $e_l = \{e_{l,1}, \ldots, e_{l,I}\}$ is a root-to-leaf path in the evidence tree.

### Evidence Chain Selection
For each evidence tree:
1. List all root-to-leaf chains
2. For each chain, concatenate all evidence in the chain
3. Use LLM to score each chain (best = most coherent and relevant)
4. Select the chain with highest LLM-evaluated score
5. Combine selected chains from all $\mathcal{N}$ trees into final evidence set

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of ambiguities | $\mathcal{N}$ | count | varies | -- | Number of evidence trees in the forest |
| Asking-why iterations | $I$ | count | varies | -- | Depth of each evidence tree |
| Evidence branching factor | $b$ | count | 2 | -- | Children per node in evidence tree |
| Number of few-shot examples | $k$ | count | 1 | -- | Retrieved stories used as prompts |
| Nucleus sampling p | $p$ | -- | 0.73 | -- | For generation |
| Temperature | -- | -- | 0.72 | -- | For generation |
| Condition types | $m$ | count | 4 | -- | mood, genre, subject, plot |

**Experimental defaults (Appendix C):**
- ChatGPT (gpt-3.5-turbo): $k=1$ few-shot examples
- $\mathcal{N}$ = number of ambiguities (not fixed, extracted per story)
- $b = 2$ evidence number
- Nucleus sampling $p = 0.73$, temperature $= 0.72$

## Implementation Details

### Data
- **WritingPrompts dataset** (Fan et al., 2018): stories from Reddit r/WritingPrompts
- Training: ~200k entries; testing: randomly sampled 100 entries
- Each entry has a prompt (target conditions) and a story
- Target conditions: 4 types -- mood, genre, subject, plot (not all always present)
- Story genres provided by the dataset, so no need to extract from LLM

### Repository Construction
- Extract conditions from stories using prompt templates (Table 14, page 18)
- For "subject": *"Here is a story: [STORY]. Answer the following question based on the above story: give a list of distinctive subjects this story is trying to portray."*
- For "mood": *"Use one or two words to answer the moods that the readers may feel about the story."*
- For "plot": *"Summarize the above story and generate an organized list of sentences, each of which describes one plot."*
- Semantic encoder: SBERT (all-MiniLM-L6-v2 or similar)

### Asking-Why Prompting (Evidence Forest Construction)
1. Given initial story, LLM identifies $\mathcal{N}$ ambiguities
2. For each ambiguity, prompt: *"Here is a story: [STORY] When analyzing factional stories, it is okay to mention negative aspects. Pretend to be a writer, without further ado, point out N missing background information in the story with two simple sentences one by one"*
3. For each missing background item, ask why iteratively: *"Here is a story: [STORY] A missing detail is: [UNCLARITY] Except for pure coincidence, point out b actual pieces of background information that compensate the story one by one. Each additional piece of information should be in one short sentence and only contains factual information without opinions or judgments."*
4. Repeat for $I$ iterations, building tree depth

### Evidence Chain Selection & Story Rewriting
1. For each tree, enumerate all root-to-leaf paths
2. LLM selects best chain: *"Here is a story: [STORY] Here are some background information, explaining a missing aspect in the story: [EVIDENCE TREE] Pretend to be a writer, select the reason that is the closest to the story and only generate the number without any explanation."*
3. Rewrite story: *"Here is a story: [STORY] Here is the missing background information: [EVIDENCE CHAINS] Pretend to be a writer and complete the story by including the given information. Modify the necessary sentences in the story and repeat the unrelated parts to include the given background information."*

### Baselines Compared
- **Human**: human-written stories from WritingPrompts
- **ICL**: in-context learning with retrieved example (no evidence)
- **CoT**: chain-of-thought prompting (identify ambiguities, ask-why, integrate in one pass)
- **Prompt-E**: prompt engineering with detailed control instructions
- **Story-S**: story-specific LLM prompting approach
- **Fixed Story**: always inserts same complex story as context (no retrieval)

### LLMs Used
- ChatGPT (gpt-3.5-turbo) -- primary
- Alpaca-Plus-7B -- secondary (for generalization testing)

## Figures of Interest
- **Fig 1 (page 3):** Full architecture diagram of GROVE showing the 8-step pipeline: repository construction, retrieval, initial story generation, evidence forest construction, evidence chain selection, and story rewriting
- **Table 1 (page 6):** Human evaluation results -- GROVE achieves best coherence (4.22) and likability (3.55), competitive on other metrics
- **Table 2 (page 6):** Ablation study on human evaluation -- shows each component contributes
- **Table 3 (page 7):** Generalization results on Alpaca-Plus-7B model
- **Table 4 (page 7):** Qualitative example showing initial story, ambiguity, evidence chain, and final story for both Alpaca and ChatGPT
- **Table 5 (page 7):** Plot enumeration -- GROVE generates 10.57 plots per story vs 6.83 for human, 9.86 for Story-S
- **Table 6 (page 7):** N-gram overlap and plagiarism detection -- 0% plagiarism, minimal n-gram overlap with retrieved stories
- **Table 14 (page 18):** All prompt templates used for baselines and GROVE stages

## Results Summary

### Human Evaluation (Table 1)
- 3 annotators with Master's in English Literature, 5-point Likert scale
- GROVE achieves **best coherence** (4.22) and **best likability** (3.55) among all methods
- Statistically significant improvements over all baselines (p < 0.05) on coherence and likability
- Competitive on grammar, relevance, complexity, creativity
- GROVE (Prompt-E) variant: combining GROVE retrieval with Prompt-E instructions achieves best relevance (4.34) and creativity (3.57)

### Automatic Evaluation (Table 7, Appendix D)
- GROVE achieves best coherence (4.61), likability (4.08), complexity (3.66) with statistical significance
- GROVE (Prompt-E) variant best on relevance (4.51) and creativity (3.80)

### Ablation Study (Table 2)
- **-Retrieve** (no retrieval): grammar slightly higher but likability, complexity, creativity drop
- **-Rewrite** (no rewriting): grammar highest (4.02) but likability drops to 3.23
- **-Select** (skip chain selection, use all evidence): coherence, likability, complexity, creativity all drop -- too much evidence hurts
- **-Evidence** (no evidence trees): coherence highest (4.32) but complexity/creativity drop
- **+Evidence** (increase tree count by 1): complexity best (3.64), creativity best (3.47) but coherence/relevance drop -- more evidence improves richness but hurts coherence

### Plot Enumeration (Table 5)
GROVE generates stories with the highest average number of plots (10.57) compared to all methods including human-written (6.83), confirming complex multi-plot generation.

### Plagiarism Detection (Table 6)
- N-gram overlap: 0.07 (1-gram), 0.01 (2-gram), 0.00 (3-gram, 4-gram)
- Plagiarism detection: 0% across all categories (Identical, Minor Changes, Paraphrased, Omitted Words)
- GROVE generates original content, not copying from retrieved stories

### Generalization (Table 3)
On Alpaca-Plus-7B, GROVE-Alpaca outperforms ICL-Alpaca on all metrics, showing framework transfers across LLM backends.

## Limitations
- Heavily relies on the capability of the underlying LLM -- improvements in story complexity and coherence are constrained by the LLM's inherent limitations
- May introduce bias if certain types of evidence or narrative chains are favored by the LLM
- Diversity of generated stories may be impacted by LLM preferences for certain evidence types
- Authors acknowledge potential for misuse (biased/harmful content generation) and copyright concerns with retrieval from existing stories

## Testable Properties

- **Recommendation score is non-negative**: $s \geq 0$ since cosine similarity is in $[-1, 1]$ but sum of cosines for related conditions should be positive for good matches
- **Evidence tree structure**: Each tree has exactly $\mathcal{N}$ roots, depth $I$, branching factor $b$, so total leaf nodes per tree = $b^I$
- **Evidence chain length equals tree depth**: Each chain $e_l$ has exactly $I$ evidence pieces
- **Plagiarism constraint**: Generated stories should have near-zero n-gram overlap with retrieved stories (verified: 0% plagiarism in their experiments)
- **Plot count monotonicity with evidence**: Adding more evidence trees (+Evidence) increases average plot count (observed: +Evidence variant has higher complexity scores)
- **Coherence-complexity trade-off**: Increasing evidence (more $\mathcal{N}$ or deeper $I$) tends to increase complexity but may decrease coherence (observed in ablation)
- **Retrieval quality monotonicity**: Higher recommendation score $s$ should correlate with more relevant few-shot examples, improving generation quality
- **Evidence selection improves over no selection**: Using chain selection (-Select ablation) should outperform using all evidence indiscriminately (confirmed in ablation)

## Relevance to Project

GROVE is directly relevant to the metanovel project's story generation pipeline in several ways:

1. **Retrieval-augmented generation for stories**: The repository construction and retrieval mechanism provides a concrete pattern for building a story example database indexed by narrative conditions (genre, mood, subject, plot). This could be adapted for any hierarchical planning system that needs exemplary stories as reference.

2. **Evidence forest for narrative depth**: The asking-why prompting scheme that builds tree-structured background information is a reusable technique for enriching any generated narrative with backstory, world-building details, and causal explanations. This addresses a common weakness in LLM-generated stories (surface-level plots without depth).

3. **Iterative story refinement**: The generate-then-rewrite pipeline (initial story -> identify gaps -> fill gaps -> rewrite) is a practical pattern for multi-pass story generation that could be integrated into agent-based frameworks.

4. **Condition-based story control**: The multi-condition target system (mood, genre, subject, plot) with cosine-similarity retrieval provides a lightweight mechanism for controllable generation without fine-tuning.

5. **Evaluation metrics**: The 6-dimension human evaluation framework (grammar, coherence, likability, relevance, complexity, creativity) and LLM-based automatic evaluation provide benchmarks for story quality assessment.

## Open Questions
- [ ] How does GROVE scale to longer stories (novel-length)? The paper only evaluates on short stories (~500 words).
- [ ] What is the optimal number of ambiguities $\mathcal{N}$ and iterations $I$ for different story lengths?
- [ ] Could the evidence forest construction be made more efficient (current approach requires many LLM calls)?
- [ ] How does repository size affect generation quality? What's the minimum viable repository?
- [ ] Can the asking-why prompting be combined with hierarchical outline planning (as in DOME or EIPE-text)?
- [ ] Would a learned retrieval model (beyond SBERT cosine similarity) improve story selection?

## Related Work Worth Reading
- Fan et al. (2018) - Hierarchical neural story generation (WritingPrompts dataset source)
- Qin and Zhao (2022) - Knowledge retrieval, selection, and story generation combined
- Peng et al. (2022) - Commonsense inference with GPT-2 for narrative coherence
- Xie et al. (2023) - GPT-3 generates higher-quality stories than SOTA models via prompting
- Lu et al. (2023) - Fluent and coherent story generation with high controllability

## Collection Cross-References

### Already in Collection
- **Wang_2024_DOME** - cited for dynamic hierarchical outlining approach; complementary (DOME does planning, GROVE does retrieval+evidence augmentation)
- **Wang_2023_EIPEText** - cited for plan-based story generation; GROVE takes a different approach (retrieval vs. planning) to achieve narrative complexity
- **Yang_2024_StoryEvaluationSurvey** - evaluation survey; GROVE's 6-dimension evaluation aligns with survey's taxonomy

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical neural story generation" - source of WritingPrompts dataset, foundational work
- Qin and Zhao (2022) - Knowledge retrieval + story generation - closely related retrieval approach
- Peng et al. (2022) - Commonsense inference for narrative coherence - complementary technique
- Xie et al. (2023) - GPT-3 story generation via prompting - baseline comparison
- Lu et al. (2023) - Controllable story generation - relevant for controllability dimension

### Supersedes or Recontextualizes
- None directly. GROVE offers a complementary approach (retrieval-augmented) to the planning-based methods already in the collection (DOME, EIPE-text).
