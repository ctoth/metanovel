# EIPE-text: Evaluation-Guided Iterative Plan Extraction for Long-Form Narrative Text Generation

**Authors:** Wang You, Wenshan Wu, Yaobo Liang, Shaoguang Mao, Chenfei Wu, Maosong Cao, Yuzhe Cai, Yiduo Guo, Yan Xia, Furu Wei, Nan Duan
**Year:** 2023
**Venue:** arXiv preprint (Microsoft Research Asia)
**DOI/URL:** https://arxiv.org/abs/2310.08185

## One-Sentence Summary

EIPE-text proposes a three-stage framework (plan extraction, learning, inference) that automatically extracts tree-structured plans from existing narrative corpora and iteratively refines them via QA-based evaluation, then uses the resulting plan corpus to train or prompt a planner for generating coherent long-form narratives.

## Problem Addressed

Existing plan-and-write approaches for long-form narrative generation rely on simply prompting LLMs to create plans, which often yields suboptimal results. LLMs have limited planning ability, and it is difficult to adapt them to specific domains or styles. The paper addresses the gap of how to automatically construct high-quality plans from existing narratives and use those plans to build better planners.

## Key Contributions

- A new framework (EIPE-text) that automatically extracts high-quality plans from narrative corpora and learns better planners for long-form narrative generation, generalizable to multiple domains.
- A QA-based evaluation mechanism that automatically evaluates plan quality and generates detailed refinement instructions (add, modify, adjust operations) to iteratively improve extracted plans.
- Demonstration that both fine-tuning-based and in-context-learning-based planners trained on EIPE-text plan corpora outperform baselines (recurrentGPT, raw GPT-4, raw LLaMA planners) in novel and storytelling (TED Talk) domains.

## Methodology

The framework has three stages:

### Stage A: Plan Extraction
For each narrative in the corpus, four substeps are performed iteratively:

1. **Plan Sketching:** An LLM extracts a tree-structured plan from the narrative. The plan is in a hierarchical format (TOPIC -> Main Topics -> Sub Topics -> Sub-Sub Topics), where each node summarizes a section/subsection of the narrative.

2. **QA-pairs Generation:** Multiple-choice QA pairs are generated from the source narrative, each corresponding to a different segment. The number of QA pairs is proportional to narrative length. QA pairs are validated by having another LLM answer them against the original text, filtering out incorrectly answered pairs.

3. **QA-based Evaluation:** The LLM answers questions based solely on the plan. For each incorrectly answered question, a refinement instruction is generated. Three types of modification instructions:
   - **add**: Insert a missing node into the plan
   - **modify**: Alter the content of a node
   - **adjust**: Relocate a node to another level of the tree

4. **Plan Refinement:** Instructions are applied to the plan simultaneously. The evaluation-refinement loop repeats until the plan passes evaluation (all QA pairs answered correctly from the plan alone).

### Stage B: Learning
Two methods to build a planner from the extracted plan corpus:

- **In-context learning:** Use text-embedding-ada-002 to embed plans, cluster with k-means (k=20), select cluster centroids as demonstrations. Given a topic query, retrieve relevant demonstrations for few-shot prompting.
- **Fine-tuning:** Fine-tune LLaMA-7B using LoRA on the full plan corpus. Can adapt to multiple domains simultaneously.

### Stage C: Inference
Two-step hierarchical generation:
1. **Plan Generation:** Planner takes a topic query and produces a tree-structured plan.
2. **Narrative Generation:** Narrative is generated section-by-section from the plan (using a modified recurrentGPT approach with the generated plan inserted as additional memory).

## Key Equations

$$P(n|q) = P(p|q) P(n|p) \tag{1}$$

Where:
- $q$ = premise/topic query
- $n$ = desired narrative output
- $p$ = plan
- $P(n|q)$ = probability of desired output given query
- $P(p|q)$ = probability of a good plan given query (improved by EIPE-text's planner)
- $P(n|p)$ = probability of good narrative given plan (high when plan is high quality)

This decomposes narrative generation into plan generation and plan-conditioned narrative generation.

## Parameters

| Parameter | Value |
|---|---|
| LLM for plan extraction | GPT-4 (Azure OpenAI) |
| Embedding model | text-embedding-ada-002 |
| Clustering | k-means, k=20 |
| Fine-tune base model | LLaMA-7B |
| Fine-tuning method | LoRA |
| Novel training set | 1292 stories (Project American Literature + Writing Prompts) |
| Novel test set | 120 prompts (6 genres from Writing Prompts) |
| TED Talk training set | 2468 transcripts (Kaggle, 1984-2016) |
| TED Talk test set | 130 transcripts (post-2021) |
| Novel avg/max length | 3741 / 14493 words |
| TED Talk avg/max length | 2078 / 9044 words |
| Average refinement epochs | 2.98 |
| Average QA questions per narrative | 35.71 |
| Average node increase after refinement | 11.41 |

## Implementation Details

### Plan Structure
Plans are represented as trees in indented text format:
```
TOPIC
- Main Topic
    - Sub Topic
        - Sub-Sub Topic
        - Sub-Sub Topic
    - Sub Topic
- Main Topic
    - Sub Topic
```
Each node contains a summarization of the corresponding narrative section.

### Plan Extraction Algorithm (Algorithm 1)
```
Input: Narrative corpus C_n = {n_1, ..., n_m}
Output: Plan corpus C_p = {p_1, ..., p_m}

C_p <- empty
for i = 1 to m:
    p_i^0 <- plan_sketching(n_i)          # Initial plan from LLM
    C_q <- qa_pairs_generation(n_i)       # Generate QA pairs {q_1,...,q_k}
    t <- 0
    while NOT pass_evaluation(p_i^t, C_q):
        C_i <- qa_based_evaluation(p_i^t, n_i, C_q)  # Get refinement instructions
        p_i^{t+1} <- plan_refinement(p_i^t, C_i)     # Apply instructions
        t <- t + 1
    C_p <- C_p union {p_i^t}
```

### Refinement Operations
During iterative refinement, three operations are used on the plan tree:
- **add** (avg 8.26 per narrative): Insert missing nodes
- **modify** (avg 3.22): Change content of existing nodes
- **adjust** (avg 2.25): Move nodes to different tree levels

### Demonstration Selection for In-Context Learning
1. Use LLM to extract "distinctive characteristics" of each plan
2. Convert characteristics to embeddings via text-embedding-ada-002
3. Cluster with k-means (k=20)
4. Use cluster centroids as demonstrations
5. At inference, match input topic to nearest cluster for demonstration selection

### Narrative Generation (Modified recurrentGPT)
The generated plan is inserted as additional memory into recurrentGPT's long-term memory system. At each generation step, recurrentGPT operates on dual inputs: the preceding paragraph and a directive instruction. The plan serves as persistent structural guidance throughout generation.

## Results Summary

### Novel Domain
- **Human evaluation** (pairwise, 120 novels): EIPE-text (in-context) vs recurrentGPT:
  - Interesting: 56.7 vs **60.0** (recurrentGPT slightly better)
  - Coherent: **64.2** vs 59.2 (EIPE-text wins)
  - Relevant: **75.8** vs 62.5 (EIPE-text wins significantly)
- **GPT-4 automatic evaluation**: EIPE-text achieves 84.2 coherent, 92.5 relevant vs recurrentGPT's 65.8 and 84.2

### Storytelling (TED Talk) Domain
- EIPE-text (finetune) vs LLaMA raw planner: 93.8% win ratio for EIPE-text
- EIPE-text (in-context) vs GPT4 raw planner: 75.2% win ratio for EIPE-text

### Ablation Studies
- More demonstrations improve planner (20-shot > 5-shot by ~70.9% vs 26.8%)
- Clustering-based selection outperforms retrieval-based (67.2% vs 32.0% at 20-shot)
- Hierarchical generation is effective: 0-shot planner beats 0-shot without planner (76.7% vs 20.9%)
- Plan refinement converges fast (avg 2.98 epochs) with accuracy improving from ~0.60 to ~0.90

## Limitations

- The authors acknowledge that the QA-based evaluation is a heuristic approach; the two steps of QA-pairs generation and QA-based evaluation largely depend on LLM reasoning capability (GPT-4, ChatGPT). If the method can only produce partial results, it may lead to refinement processes failing to converge (though convergence is observed empirically at avg 2.98 epochs).
- The framework is a data-driven approach; it does not improve the overall generation when plan quality is already very high (diminishing returns).
- The narrative generation step itself was not the focus; they modified recurrentGPT rather than designing a novel narrative generator.
- Computational cost: plan extraction requires multiple GPT-4 calls per narrative (plan sketching + QA generation + iterative evaluation/refinement).
- Code was promised but may not have been released ("will be released in the future").

## Relevance to Metanovel

This paper is highly relevant to narrative planning in Metanovel:

1. **Plan Representation:** The tree-structured plan format (hierarchical outline with summarizations at each level) is directly applicable to story outline generation. The indented text format is simple and LLM-friendly.

2. **Plan Quality Evaluation via QA:** The QA-based evaluation mechanism for assessing whether a plan captures all important aspects of a narrative is a transferable technique. Instead of vague "rate this plan 1-10" evaluations, generating reading-comprehension QA pairs and checking if a plan can answer them is a concrete, verifiable quality metric.

3. **Iterative Refinement:** The add/modify/adjust operations on plan trees provide a structured vocabulary for plan improvement that could be used in any multi-agent planning system. The fast convergence (avg 2.98 iterations) suggests this is practical.

4. **Learning from Existing Narratives:** The idea of extracting plans from existing high-quality stories to build a plan corpus, then using those as demonstrations or training data, is directly applicable. For Metanovel, one could extract plans from published novels to learn genre-specific planning patterns.

5. **Hierarchical Generation:** The plan-then-write approach with section-by-section generation guided by the plan tree is the same architecture Metanovel likely needs.

6. **Evaluation Metrics:** The pairwise evaluation criteria (Interesting, Coherent, Relevant) with majority voting are well-defined and reproducible.

## Open Questions

- [ ] Has the code been released? The paper says "will be released in the future" but this was 2023.
- [ ] How well does the QA-based evaluation transfer to fiction specifically (vs TED Talks which are more factual/structured)?
- [ ] What is the actual GPT-4 API cost per narrative for the plan extraction pipeline?
- [ ] Could the QA-based evaluation be applied at generation time (not just plan extraction time) to check if generated text follows the plan?
- [ ] How does plan granularity (depth of tree) affect narrative quality?
- [ ] The paper uses a fixed tree format. Would more flexible plan representations (e.g., DAGs for non-linear narratives) improve results for complex plots?

## Related Work Worth Reading

- **Re3** (Yang et al., 2022): Generating longer stories with recursive reprompting and revision. EMNLP 2022. Hierarchical story generation with recursive prompting and revision.
- **DOC** (Yang et al., 2023): Improving long story coherence with detailed outline control. ACL 2023. Detailed outline-based story generation.
- **recurrentGPT** (Zhou et al., 2023): Interactive generation of arbitrarily long text. Uses LLM with natural language simulating Long Short-Term Memory in an LSTM.
- **Wordcraft** (Yuan et al., 2022): Story writing with large language models. Human-AI co-writing system.
- **TaleBrush** (Chung et al., 2022), **CoAuthor** (Lee et al., 2022), **Dramatron** (Mirowski et al., 2023): Human-AI co-writing systems.
- **Plan-and-write** (Yao et al., 2019): Original plan-and-write approach for story generation. AAAI 2019.
- **DiscoDVT** (Ji and Huang, 2021): Discrete variational Transformers for long-range coherence.

## Collection Cross-References

### Already in Collection
- **Wang_2024_DOME** - Related work on dynamic hierarchical outline-based long-form narrative generation with memory enhancement. Shares the hierarchical plan-then-write paradigm with EIPE-text but adds dynamic outline expansion and temporal knowledge graph memory.
- **Wang_2024_Weaver** - Writing-specialized LLMs with collaborative writing platform. Relevant as a downstream consumer of planning frameworks like EIPE-text.
- **Yang_2024_StoryEvaluationSurvey** - Comprehensive survey of story evaluation metrics. EIPE-text's QA-based evaluation mechanism is a novel approach that this survey's framework could contextualize.
- **Huot_2025_AgentsRoomNarrativeGeneration** - Multi-agent framework for long-form fiction with narrative-theory-inspired decomposition. Complementary approach to EIPE-text's corpus-driven plan extraction.
- **Gurung_2025_ReasonLongStory** - RL framework for chapter plan generation. Shares EIPE-text's focus on improving plan quality, but via reinforcement learning rather than iterative QA-based refinement.
- **Bae_2024_CollectiveCritics** - Multi-agent critique-and-revise for story generation. EIPE-text's iterative refinement via QA evaluation is analogous to CritiCS's collective critique mechanism.

### Now in Collection (previously listed as leads)
- **Yang_2023_DOC** — DOC: Improving long story coherence with detailed outline control. Uses fixed three-level hierarchical outline + FUDGE controller. EIPE-text's QA-based iterative plan refinement addresses DOC's limitation that outline quality depends entirely on the initial generation pass with no mechanism for revision.
- **Yang_2022_Re3** — Re3: Generating longer stories with recursive reprompting and revision. EIPE-text directly compares against Re3 variants (recurrentGPT, raw GPT-4, raw LLaMA) and outperforms them.
- **Yao_2019_PlanAndWrite** — Plan-and-Write: foundational plan-then-write paradigm.
- **Zhou_2023_RecurrentGPT** — RecurrentGPT: interactive long text generation. EIPE-text uses recurrentGPT as a baseline.

### New Leads (Not Yet in Collection)
- Goldfarb-Tarrant et al. 2020 - "Content planning for neural story generation with Aristotelian rescoring" - structured content planning approach

### Supersedes or Recontextualizes
- None identified. EIPE-text is a 2023 paper that complements rather than supersedes existing collection entries.
