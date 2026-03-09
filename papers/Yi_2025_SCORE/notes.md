# SCORE: Story Coherence and Retrieval Enhancement for AI Narratives

**Authors:** Qiang Yi, Yangfan He, Jianhui Wang, Xinyuan Song, ShiYao Qian, Xinhang Yuan, Yi Xin, Yijin Wang, Jingqun Tang, Yuchen Li, Junjiang Lin, Hongyang He, Zhen Tian, Tianxiang Xu, Keqin Li, Kuan Lu, Menghao Huo, Jiaqi Chen, Miao Zhang, Tianyu Shi, Jianyuan Ni
**Year:** 2025
**Venue:** arXiv preprint (cs.CL), arXiv:2503.23512v6
**DOI/URL:** https://arxiv.org/abs/2503.23512

## One-Sentence Summary
SCORE is a RAG-based framework that tracks key item states and generates episode summaries to detect and resolve narrative inconsistencies in LLM-generated episodic stories, improving coherence and consistency scores across multiple LLM backends.

## Problem Addressed
LLMs generating long-form episodic narratives suffer from continuity errors: items reappear after being lost/destroyed, character behavior becomes inconsistent, and emotional tone shifts abruptly between episodes. Without external tracking, LLMs have no mechanism to maintain state across episodes.

## Key Contributions
- A three-component framework (item state tracking, episode summarization, RAG-based retrieval) for detecting and correcting narrative inconsistencies
- Demonstration that the framework improves consistency, coherence, item status tracking, and complex QA across seven different LLMs (GPT-4, GPT-4o, Claude 3, Gemini-Pro, Qwen-14B, GPT-4o-mini, Llama-13B)
- Ablation study showing Dynamic Tracking is the most critical component (removal causes -17.6 consistency, -37.1 item accuracy)

## Methodology
SCORE operates in three stages on episodic stories:

1. **Continuity Analysis and Key Item Status Correction (Section 2.1):** For each episode, GPT-4 extracts key item states. If an item reappears as "active" after being marked "lost" or "destroyed" without narrative explanation, it is flagged as a continuity error and the state is not updated.

2. **Key Item Interaction Analysis (Section 2.2):** For each episode, the model generates summaries capturing character actions $A_c(t)$, item interactions $I_i(t)$, relationships, and emotional changes. These are stored for retrieval.

3. **Similarity-Based Episode Evaluation and Sentiment Analysis (Section 2.3):** Episode content is chunked, embedded via OpenAI embeddings, and indexed in FAISS. For a given query or current episode, the top N most similar past episodes are retrieved via cosine similarity $S(e_c, e_p)$. Sentiment scores $\sigma(e) \in [0, 1]$ are assigned by GPT-4 to each episode. Retrieved episodes plus sentiment context are fed to the LLM for evaluation/generation.

## Key Equations

**Item state continuity check:**
$$S_i(t) \in \{\text{active}, \text{lost}, \text{destroyed}\}$$
If $S_i(t_k) = \text{active}$ after $S_i(t_{k-1}) \in \{\text{lost}, \text{destroyed}\}$ without narrative explanation, flag as continuity error and retain $S_i(t_{k-1})$.

**Episode similarity:**
$$S(e_c, e_p) = \text{cosine\_similarity}(\text{embed}(e_c), \text{embed}(e_p))$$
Where $e_c$ is the current episode and $e_p$ is a past episode. Top N highest scores are retrieved.

**Sentiment score:**
$$\sigma(e) \in [0, 1]$$
Assigned by GPT-4, reflecting emotional tone of episode $e$.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Item state | $S_i(t)$ | categorical | - | {active, lost, destroyed} | Tracked per item per episode |
| Similarity score | $S(e_c, e_p)$ | dimensionless | - | [0, 1] | Cosine similarity between episode embeddings |
| Sentiment score | $\sigma(e)$ | dimensionless | - | [0, 1] | GPT-4-assigned emotional tone |
| Top-N retrieval | $N$ | count | not specified | - | Number of most-similar episodes to retrieve |
| Avg episode length | - | tokens | ~2,000 | - | Per episode in dataset |
| Avg episodes per story | - | count | 12 | 10-15 | Stories in evaluation dataset |
| Dataset size | - | episodes | 5,000 | - | From 1,000 stories across 4 genres |

## Implementation Details

### Data Structures
- **Item state dictionary:** Maps item ID to state {active, lost, destroyed} at each time step
- **Episode summaries:** JSON files containing per-episode summaries, character actions $A_c(t)$, item interactions $I_i(t)$
- **FAISS vector index:** Episode content chunked via text segmenter, embedded with OpenAI embeddings, stored in FAISS for similarity search

### Pipeline Steps
1. Input: episodic story (10-15 episodes, ~2000 tokens each)
2. For each episode: extract key item statuses via GPT-4 analysis
3. Compare item statuses against previous episodes; flag continuity errors where items transition from lost/destroyed back to active
4. Generate episode summaries capturing characters, actions, items, emotions
5. Chunk and embed all episode content + summaries into FAISS
6. For evaluation/query: retrieve top-N similar episodes via cosine similarity
7. Apply sentiment analysis to current + retrieved episodes
8. Feed retrieved context to LLM for final evaluation or narrative correction

### Embedding and Retrieval
- Text segmenter chunks episodes into smaller pieces
- OpenAI embeddings used for vectorization
- FAISS used for efficient similarity search
- Cosine similarity for ranking

### Evaluation Process
- Two-stage: (1) baseline - upload files directly to ChatGPT without prompts; (2) SCORE - preprocessed files with RAG support providing enriched context

## Figures of Interest
- **Fig 1 (page 2):** Overview diagram showing the three SCORE stages: (a) key item status extraction per episode, (b) detailed episode analysis and summarization, (c) RAG-based query answering and inconsistency resolution
- **Fig 2 (page 4):** Case study histograms showing score distributions (1-5) across Emotional/Psychological Realism, Continuity/Consistency, Character Consistency, Plot Progression, and Overall Score. Most scores cluster at 3-4.

## Results Summary

### Main Results (Table 1)
SCORE improves all four metrics across all seven tested LLMs:
- **Consistency:** +1.9 to +7.8 points (largest gain: Llama-13B)
- **Coherence:** +0.8 to +7.7 points (largest gain: GPT-4o)
- **Item Status:** From 0 to 76.2-98 (baselines score 0 because they have no item tracking)
- **Complex QA:** +7.1 to +38.6 points (largest gains for open-source models)

Open-source models (Qwen-14B, Llama-13B) see the largest improvements, especially on Complex QA (+36 to +38 points).

### Ablation Results (Table 2)
Full SCORE: 89.7 / 91.2 / 98.3 / 88.5 (Consistency / Coherence / Item Acc / Complex QA)
- **w/o Dynamic Tracking:** -17.6 / -5.8 / -37.1 / -21.2 (most critical component)
- **w/o Context Summary:** -6.5 / -22.5 / -9.2 / -17.1 (critical for coherence)
- **w/o Hybrid Retrieval:** -3.3 / -2.3 / -4.1 / -10.9
- **w/o Sentiment:** -2.6 / -1.7 / -1.5 / -6.2

### Case Study
Average 555 tokens and 13.2s runtime per episode. Quality scores average 3-4/5 across character consistency, plot progression, emotional realism, and continuity.

## Limitations
- Authors acknowledge challenges remain in **retrieval accuracy** and **computational efficiency**
- The framework relies on GPT-4 for item state extraction, creating a dependency on a specific commercial model
- Item states are limited to {active, lost, destroyed} -- no finer-grained status tracking
- Sentiment scoring is a single scalar per episode, which may not capture emotional complexity
- The baseline comparison is somewhat unfair: baselines score 0 on item status because they have no tracking mechanism at all, so the "improvement" numbers for that metric are trivially large
- No code or data publicly released (as of the paper)
- Dataset is primarily GPT-generated stories, limiting validation on human-authored fiction

## Testable Properties
- Item state transitions must be monotonically constrained: once an item is "destroyed," it cannot return to "active" without an explicit narrative explanation being present
- Cosine similarity scores $S(e_c, e_p)$ must be in [0, 1] for normalized embeddings
- Sentiment scores $\sigma(e)$ must be in [0, 1]
- Removing Dynamic Tracking should cause the largest drop in item status accuracy (established by ablation)
- SCORE-augmented evaluation should always score >= baseline on consistency and coherence (Table 1 shows this holds across all 7 models)

## Relevance to Project
This paper presents a practical approach to maintaining narrative coherence in episodic/long-form AI-generated stories through item state tracking and RAG-based episode retrieval. The key design patterns applicable to metanovel are:
1. **Explicit item/entity state tracking** across episodes to catch continuity errors
2. **Episode-level summarization** that captures characters, actions, items, and emotions in a structured format suitable for retrieval
3. **RAG pipeline** using FAISS + embeddings for retrieving relevant past narrative context during generation or evaluation
4. The ablation shows that **dynamic tracking is the highest-value component** -- implementing even basic item state tracking yields the largest coherence improvements

## Open Questions
- [ ] What specific prompts does SCORE use for GPT-4 item extraction? (Not provided in paper)
- [ ] How is the text segmenter configured for chunking episodes? (Chunk size, overlap not specified)
- [ ] What value of N is used for top-N retrieval? (Not specified)
- [ ] How does sentiment scoring interact with similarity ranking? (Weighting/combination not detailed)
- [ ] Would the framework work with local/open-source embedding models instead of OpenAI embeddings?
- [ ] How does performance scale with story length beyond 15 episodes?

## Related Work Worth Reading
- [14] Zhang et al. (2024) - "A survey on the memory mechanism of large language model based agents" - directly relevant to memory design for narrative agents
- [15] Park et al. (2023) - "Generative agents: Interactive simulacra of human behavior" - inspired the state-tracking design; relevant for agent-based narrative systems
- [16] Lewis et al. (2020) - "Retrieval-augmented generation for knowledge-intensive NLP tasks" - foundational RAG paper
- [11] Khatun and Brown (2024) - "Assessing language models' worldview for fiction generation" - thematic consistency evaluation
- [7] Tao et al. (2024) - "RoleCraft-GLM: Advancing personalized role-playing in LLMs" - character consistency in narrative

## Collection Cross-References

### Already in Collection
- **Wang_2024_DOME** - DOME also uses memory-based context retrieval (temporal knowledge graphs) for narrative coherence; SCORE's RAG approach is a simpler alternative to DOME's knowledge graph approach
- **Yang_2024_StoryEvaluationSurvey** - The evaluation survey covers coherence and consistency metrics; SCORE's metrics align with criteria catalogued there
- **Huot_2025_AgentsRoomNarrativeGeneration** - Agents' Room uses a shared scratchpad for inter-agent communication; SCORE's episode summaries serve a similar context-sharing purpose

### New Leads (Not Yet in Collection)
- Park et al. (2023) - "Generative agents" - state tracking for interactive agents, directly inspired SCORE's design
- Zhang et al. (2024) - "Memory mechanism survey for LLM agents" - comprehensive survey on memory designs applicable to narrative agents
- Lewis et al. (2020) - "RAG for knowledge-intensive NLP" - foundational RAG paper, useful reference for retrieval-augmented story generation

### Supersedes or Recontextualizes
- None. SCORE is complementary to existing papers in the collection rather than superseding them. Its RAG-based approach is a different mechanism from DOME's knowledge graphs or Agents' Room's scratchpad, and could potentially be combined with either.

---

**See also:** Ahuja_2025_FlawedFictions - provides quantitative evidence that LLMs produce 50-100%+ more plot holes than humans in story summarization and adaptation tasks, validating the need for explicit consistency-checking mechanisms like SCORE's state tracking and RAG pipeline.
