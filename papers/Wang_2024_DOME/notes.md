# Generating Long-form Story Using Dynamic Hierarchical Outlining with Memory-Enhancement

**Authors:** Qianyue Wang, Jinwu Hu, Zhengping Li, Yufeng Wang, Daiyuan Li, Yu Hu, Mingkui Tan
**Year:** 2024
**Venue:** arXiv preprint (no conference venue mentioned)
**DOI/URL:** https://arxiv.org/abs/2412.13575

## One-Sentence Summary
DOME is a long-form story generation framework that dynamically interleaves hierarchical outline planning with writing using novel-writing theory (Campbell's five stages), while maintaining contextual consistency through a temporal knowledge graph-based memory module.

## Problem Addressed
Existing long-form story generation methods suffer from two key issues: (1) rigid outlines that cannot adapt to uncertainty during writing, leading to plot incoherence, and (2) LLM memory limitations that cause contextual conflicts (contradictions, repetitions) as stories grow longer. Methods either use fixed plan-then-write pipelines or interactive human-in-the-loop approaches that lack macro-level structure.

## Key Contributions
- **Dynamic Hierarchical Outline (DHO):** A mechanism that fuses planning and writing stages, generating rough outlines guided by Joseph Campbell's five-stage novel writing theory (Exposition, Rising Action, Climax, Falling Action, Denouement), then dynamically expanding detailed outlines one stage at a time during writing.
- **Memory-Enhancement Module (MEM):** A temporal knowledge graph (TKG) that stores generated content as quadruples `<subject, action, object, index>` and provides entity-based retrieval with semantic relevance filtering to supply relevant context during generation.
- **Temporal Conflict Analyzer:** An automatic evaluation metric that uses the TKG to detect contextual conflicts by calculating a conflict rate (CR) among quadruples, replacing expensive human evaluation of consistency.
- **Novel writing theory integration:** First to incorporate Campbell's story structure theory into the outline planning stage of automated story generation.

## Methodology
DOME operates in iterative stages, one per rough outline item:

1. **Rough Outline Generation:** Given user input I (setting, characters, outline, writing theory), generate a rough outline R with one item per story stage, guided by the five-stage writing theory:
   $$R = LLM(WT, I, P_{rough\_outline})$$

2. **Detailed Outline Expansion (per stage i):** For each rough outline item $r_i$, expand into M detailed outlines $d_i = \{do_i^t\}_{t=1}^M$ using relevant content from MEM:
   $$d_i = LLM(r_i, RInfo_{.i}, P_{detailed\_outline})$$

3. **Story Generation (per detailed outline):** Generate partial story $s_i^t$ from each detailed outline $do_i^t$ with relevant content from MEM:
   $$s_i^t = LLM(do_i^t, DInfo_{.i}^t, P_{gen\_story})$$

4. **Memory Update:** After each partial story, extract triples via LLM and store as quadruples in the TKG.

5. **Relevance Filtering:** When querying MEM, entity-based retrieval fetches candidate quadruples, then LLM scores relevance (1-5) on subject, object, action, event, and potential usefulness dimensions.

## Key Equations
- Rough outline: $R = LLM(WT, I, P_{rough\_outline})$ (Eq. 1)
- Detailed outline: $d_i = LLM(r_i, RInfo_{.i}, P_{detailed\_outline})$ (Eq. 2)
- Story generation: $s_i^t = LLM(do_i^t, DInfo_{.i}^t, P_{gen\_story})$ (Eq. 3)
- Conflict rate: $CR = m/N \times 100\%$ where N = total quadruples, m = conflict quadruples (Eq. 4)

## Parameters
| Parameter | Value |
|-----------|-------|
| M (detailed outlines per rough outline) | 3 |
| Embedding model | bge-large-en-v1.5 |
| Cosine similarity filter threshold | 0.75 |
| LLM temperature | 0.5 |
| Max token length | 1000 |
| Hardware | 2x A800 GPU, CUDA 11.3 |
| Primary LLM | Qwen1.5-72B-Chat |
| n-gram entropy n | 2 (Ent-2) |

## Implementation Details
- **Algorithm 1** provides full pseudocode for the DOME inference pipeline
- DHO generates rough outlines first (5 items following Campbell's stages), then for each rough outline item, generates M=3 detailed outlines sequentially
- MEM uses temporal knowledge graphs storing quadruples `<subject, action, object, chapter_index>`
- Entity-based quadruple retrieval followed by LLM-based semantic relevance filtering (scoring 1-5 across 5 dimensions)
- Two types of relevant content: RInfo (for detailed outline generation) and DInfo (for story content generation)
- Code available at: https://github.com/Qianyue-Wang/DOME
- Dataset available at: https://github.com/Qianyue-Wang/DOME_dataset
- Follows DOC (Yang et al., 2023) premise format with 20 story premises for evaluation

## Results Summary
- **Auto evaluation:** DOME achieves best CR (0.56, lower is better) and Ent-2 (12.29, higher is better) among all methods. Generates longest stories (7113.75 words avg).
- **Human evaluation:** Ranks first across all five metrics: Plot Completeness (1.15), Plot Coherence (1.44), Relevance (1.26), Interest (1.77), Expression Coherence (1.16). Lower rank = better.
- **Ablation - without DHO:** Fixed outlines lead to higher conflict rate (0.65 vs 0.56) and worse human evaluation across all metrics.
- **Ablation - without MEM:** Conflict rate jumps dramatically (4.52 vs 0.56), Ent-2 drops (10.00 vs 12.29), all human metrics worsen.
- **Scalability:** DOME reduces CR by >18% on Llama3-70B-Instruct and improves Ent-2 by >29% on Yi1.5-34B-chat, demonstrating cross-LLM applicability.
- **Computation cost:** Only 791 nodes, ~350-435 relations, ~260-405 quadruples in KG, with 16 average API calls for KG construction per story.

## Limitations
- Framework requires multiple LLM API calls (averaging ~200 per story), which is time-consuming
- Generating a story takes about 3 hours on average with ~7000 words
- Limited story generation premises (20 stories evaluated)
- Amount of stored data in TKG is not large, so no scalability issue yet, but this could change
- Authors acknowledge the prompts are designed based on heuristics; automated prompt design could improve results
- The five-stage writing theory may not suit all story types

## Relevance to Metanovel
This paper is highly relevant to Metanovel's narrative planning and generation pipeline:
- **Dynamic outline interleaving:** The key insight of fusing planning and writing stages (rather than rigid plan-then-write) directly addresses the challenge of maintaining coherence in long-form generation. DOME's approach of generating detailed outlines incrementally, informed by what has already been written, is a strong architectural pattern.
- **Memory via knowledge graphs:** The TKG-based memory module provides a concrete implementation of external memory for story generation that avoids relying solely on LLM context windows. The quadruple format and entity-based retrieval are implementable patterns.
- **Writing theory as structural scaffolding:** Using Campbell's five-stage theory to structure rough outlines is a practical technique for ensuring plot completeness. Other writing theories could be substituted.
- **Automatic consistency evaluation:** The Temporal Conflict Analyzer provides a way to automatically measure contextual consistency without human evaluation, useful for evaluation pipelines.
- **Multi-agent potential:** Though DOME uses a single LLM, the separation into outline planning, content generation, memory extraction, and relevance filtering maps naturally onto a multi-agent architecture.

## Open Questions
- [ ] How does the approach handle stories that don't follow the five-stage structure (e.g., non-linear narratives, multi-POV)?
- [ ] What is the quality of the extracted knowledge graph triples? Error rates in triple extraction could compound.
- [ ] Could the MEM approach be combined with RAG-style retrieval over the full text rather than just KG quadruples?
- [ ] How does performance change with stories significantly longer than ~7000 words (e.g., novel-length 50K+)?
- [ ] The semantic filtering uses LLM calls -- does this become a bottleneck for very long stories with large KGs?

## Related Work Worth Reading
- Yang et al., 2023 - DOC: detailed outline control for long-form story generation (SOTA baseline, same premise format)
- Yang et al., 2022 - Re3: generating longer stories via recursive reprompting and revision
- Campbell, 1949 - The Hero with a Thousand Faces (novel writing theory used)
- Vogler and Montez, 2007 - The Writer's Journey (alternative writing structure theory)
- Pan et al., 2024 - Unifying large language models and knowledge graphs (KG+LLM survey)
- Zhou et al., 2023 - RECURRENTGPT: interactive generation with language simulacrum of RNNs
- Brahman et al., 2020 - Content-inducing approach with cue-phrases for story generation

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - the evaluation survey covers story evaluation metrics; DOME's human evaluation methodology and CR metric relate to the evaluation approaches surveyed there
- **Wang_2023_EIPEText** - also a plan-then-write framework for long-form story generation; DOME's dynamic outlining contrasts with EIPE-text's static extracted plans
- **Bae_2024_CollectiveCritics** - also uses DOC (Yang et al., 2023) as a baseline; CritiCS focuses on iterative critique/revision while DOME focuses on dynamic planning + memory
- **Huot_2025_AgentsRoomNarrativeGeneration** - uses the same five-act narrative structure (exposition, rising action, climax, falling action, resolution) derived from Freytag/Campbell; DOME automates this as outline stages while Agents' Room uses it for agent decomposition

### Now in Collection (previously listed as leads)
- **Yang_2023_DOC** — DOC: Improving long story coherence with detailed outline control. The primary SOTA baseline for plan-then-write story generation. DOC uses a fixed three-level hierarchical outline (expanded breadth-first) + FUDGE-based token-level controller. DOME extends this by making outlining dynamic (interleaved with writing) and adding temporal knowledge graph memory, addressing DOC's limitation of fixed outlines that can't adapt to generation uncertainty.
- **Yang_2022_Re3** — Re3: Generating longer stories with recursive reprompting and revision. The direct predecessor to DOC with three-point outlines and recursive reprompting. DOME compares against Re3-based DOC as baseline.
- **Yao_2019_PlanAndWrite** — Plan-and-Write: foundational plan-then-write approach for story generation.
- **Zhou_2023_RecurrentGPT** — RecurrentGPT: interactive long text generation simulating RNN recurrence with LLMs. DOME outperforms RecurrentGPT on both automatic and human evaluations.

### New Leads (Not Yet in Collection)
- Pan et al., 2024 - Unifying LLMs and KGs roadmap - relevant for memory/KG integration approaches

### Supersedes or Recontextualizes
- **Yang_2023_DOC** — DOME extends DOC by replacing its fixed outline with dynamic hierarchical outlining and adding temporal knowledge graph memory. DOME demonstrates that dynamic outlining outperforms DOC's fixed outlines on conflict rate, n-gram entropy, and human evaluation.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — DOME's Dynamic Hierarchical Outline, which interleaves planning and writing rather than fixing the entire plan upfront, is the computational implementation of the discovery-writing approach Paton documents in 16/40 professional fiction writers. These writers describe letting "structure emerge" and using a "problem-finding" style where new goals are discovered during writing — exactly what DOME operationalizes through dynamic outline expansion during generation.
