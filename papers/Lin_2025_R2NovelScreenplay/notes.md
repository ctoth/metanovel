# R^2: A LLM Based Novel-to-Screenplay Generation Framework with Causal Plot Graphs

**Authors:** Zefeng Lin, Yi Xiao, Zhiqiang Mo, Qifan Zhang, Jie Wang, Jiayang Chen, Jiajing Zhang, Hui Zhang, Zhengyi Liu, Xianyong Fang, Xiaohua Xu
**Year:** 2025
**Venue:** ICLR 2025
**DOI/URL:** https://arxiv.org/abs/2503.15655

## One-Sentence Summary
R^2 provides a two-module Reader-Rewriter framework for automatically adapting novels into screenplays, using hallucination-aware iterative refinement (HAR) and causal plot-graph construction (CPC) to maintain consistency and causality across the adaptation.

## Problem Addressed
Automatically converting novels into screenplays (N2SG) faces two fundamental challenges: (1) LLM hallucinations cause inconsistent plot extraction and screenplay generation when processing long-form novel text, and (2) extracting causality-embedded plot lines (not just sequential event lists) is necessary for coherent screenplay rewriting.

## Key Contributions
- **Hallucination-Aware Refinement (HAR):** An iterative self-refinement method that prompts the LLM to identify hallucination locations, retrieve relevant context, and refine its own output until consistency is achieved. Applied in both the Reader (event extraction) and Rewriter (outline/screenplay generation) modules.
- **Causal Plot-graph Construction (CPC):** A greedy cycle-breaking algorithm (variant of Prim's algorithm) that constructs a directed acyclic graph (DAG) of plot events with weighted causal relationships, removing cycles and low-strength edges.
- **Reader-Rewriter (R^2) Framework:** A two-module system mimicking human screenwriter workflow -- Reader extracts events and character profiles via sliding window, Rewriter generates outlines via plot graph traversal then screenplays scene-by-scene, with HAR integrated at every stage.

## Methodology

### Overall Architecture (Figure 2)
Two main modules:

**Reader Module:**
1. **Character Event Extraction** -- Slides a chapter-sized window through the novel, extracting plot events (description, place, time, background) and character profiles (biographies, relationships) chapter by chapter using structured LLM prompts.
2. **HAR Refinement** -- Iteratively identifies and corrects hallucinated/inconsistent events and profiles against the novel context.
3. **Plot Graph Extraction** -- LLM recursively identifies causal relationships between events within each chapter context, then CPC eliminates cycles and low-weight edges to produce a DAG.

**Rewriter Module:**
1. **Outline Generation** -- Traverses the causal plot graph to generate screenplay structure (title, genre, theme, scene count) plus per-scene storylines and goals. Three traversal methods tested: depth-first (DFT), breadth-first (BFT), and chapter order. HAR refines the outline for event-character alignment.
2. **Screenplay Generation** -- Generates each scene using its writing plan (storyline, goal, place, time, character experiences) plus scene-related context (relevant chapter + previous scene). HAR verifies each scene meets its storyline goals.

### Hallucination-Aware Refinement (HAR) -- Algorithm 1
**Inputs:** Initial input $x_0$, support text $s$, LLM $\mathcal{M}$, prompts $\{p_{\text{fb}}, p_{\text{refine}}\}$, stop condition $\text{stop}(\cdot)$, task-specific prompt $p_{\text{fb}}$, input-output-feedback refined quadruple examples $p_{\text{refine}}$.

**Process (iterative):**
1. $loc_t, sug_t \leftarrow \mathcal{M}(p_{\text{fb}} \| x_t)$ -- Locate hallucinations and provide suggestions
2. $c_t \leftarrow \text{retrieve}(loc_t, s)$ -- Retrieve hallucination-aware context from source text
3. If $\text{stop}(loc_t, sug_t, t)$: break
4. $r_t \leftarrow \mathcal{M}(p_{\text{refine}} \| c_t \| sug_t)$ -- Refine the hallucinated part
5. $x_{t+1} \leftarrow \text{Merge}(r_t \text{ into } x_t)$ -- Update input with refined part

**Stop condition:** No more hallucinations detected, or max rounds reached.

### Causal Plot-graph Construction (CPC) -- Algorithm 2
**Formal definition:** Causal plot graph $G = \langle E, D, W \rangle$
- $E$: set of plot events (nodes), each composed of place, time, background, description
- $D$: set of causal relationships (directed edges)
- $W$: relationship strengths -- **High** (direct/significant), **Medium** (partial/indirect), **Low** (minimal/weak)

**Greedy cycle-breaking algorithm:**
1. Sort edges $D$ by weight $W$ from high to low; break ties by preferring edges connecting lower-degree nodes
2. For each edge $d(a,b)$ in sorted order:
   - If $a$ is already reachable from $b$ via previously selected edges (would form cycle): skip
   - Otherwise: add to edge set $F$; update forward reachable sets $S_x$ for all endpoints
3. Return $F$ as the acyclic edge set of the DAG

**Key property:** Preserves the most significant causal relationships while preventing cycles. This is a variant of Prim's algorithm adapted for DAG construction.

## Key Equations

$$
\text{WR}_{X,i} = \frac{N_{X,i} + N_{AB,i}}{N_T \times Q_i}
$$
Where:
- $\text{WR}_{X,i}$: win rate of screenplay $X \in \{A, B\}$ for aspect $i$
- $N_{X,i}$: number of evaluators preferring screenplay $X$ in aspect $i$
- $N_{AB,i}$: number of evaluators finding both $A$ and $B$ suitable in aspect $i$
- $N_T$: total number of evaluators
- $Q_i$: number of questions in aspect $i$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| HAR refinement rounds | $t$ | rounds | 4 | 1-6 | Optimal at 4; suggestions peak at round 4 then decline |
| Plot graph traversal method | - | - | BFT | DFT/BFT/Chapter | BFT best overall; DFT good for intertwined plots |
| Causal relationship weights | $W$ | levels | - | High/Medium/Low | High = direct influence, Medium = partial, Low = minimal |
| LLM backbone | - | - | GPT-4o-mini | - | Chosen for cost-effectiveness |
| Generation temperature | - | - | 0 | - | Set to 0 for reproducibility |
| Novel excerpts per evaluation | - | count | 15 | - | ~1000 tokens each |
| Human evaluators | - | count | 15 | - | Per experiment |

## Implementation Details

### Sliding Window for Event Extraction
- Window size = one chapter
- Slides through the full novel chapter by chapter
- Ensures cross-chapter consistency of extracted events
- Also used for character profile extraction

### Structured Output Format
Events extracted with elements: description, place, time, background (Figure 3)
Character profiles: biographies + inter-character relationships per chapter
Causal relationships stored with strength labels (High/Medium/Low)

### Outline Structure
Generated outline contains:
- Screenplay title, genre, number of scenes, theme, core conflict
- Per-scene: storyline and goal

### Scene Generation Context
Each scene generated with:
- Writing plan (storyline + goal from outline)
- Scene-related context = relevant chapter text + previously generated scene
- HAR verification that scene meets storyline goals

### Edge Cases
- Cycles in plot graph: handled by greedy cycle-breaking
- Low-strength relationships: removed during CPC to reduce noise
- Hallucinated events/characters: caught and corrected by HAR at each stage

## Figures of Interest
- **Fig 1 (page 2):** Human screenwriter workflow -- read (extract events/profiles/plot lines) then rewrite (outline then screenplay) with iterative refinement at both stages
- **Fig 2 (page 3):** R^2 architecture diagram showing Reader (event extraction + CPC) and Rewriter (outline + screenplay generation) with HAR integration points
- **Fig 3 (page 5):** Causal plot graph visualization as DAG -- events as nodes, causal relationships as edges with thickness indicating strength, plus character profiles per chapter
- **Fig 4 (page 8):** (a) Traversal method comparison (BFT vs DFT vs Chapter); (b) Refinement rounds analysis showing suggestions peak at round 4, adoption rate ~60% rounds 2-4
- **Fig 5 (page 8):** Case study comparing R^2 output vs ROLLING, Dramatron, Wawa Writer for a Mozart biography scene

## Results Summary

### GPT-4o Evaluation (Table 1)
R^2 vs ROLLING: +51.3% overall win rate gain (75.6% vs 24.4%)
R^2 vs Dramatron: +22.6% overall gain (61.9% vs 39.3%)
R^2 vs Wawa Writer: +57.1% overall gain (79.2% vs 22.0%)
Strongest improvements in Dict & Gram and Interesting aspects.

### Human Evaluation (Table 2)
R^2 vs ROLLING: 74.9% vs 34.5% overall
R^2 vs Dramatron: 57.4% vs 50.6% overall (closer, Dramatron strong in Dict & Gram and Consistency)
R^2 vs Wawa Writer: 62.1% vs 44.4% overall

### Ablation Study (Table 3)
- Without HAR: Dict & Gram drops 38.4%, Consistency drops 10.1% -- HAR critical for language quality
- Without CPC: Interesting drops 64.2%, Consistency drops 71.4% -- CPC essential for plot structure
- Without context: Transition drops 66.6%, Consistency drops 77.8% -- context crucial for continuity

### Traversal Methods (Figure 4a)
- BFT best overall for coherence, transition, format, consistency
- DFT best for interesting and human-like qualities (good for intertwined plots)
- Chapter order consistently worst

### Refinement Rounds (Figure 4b)
- Suggestions count rises through round 4, then declines
- Adoption rate ~60% during rounds 2-4, drops at round 5
- Time cost increases linearly
- **Optimal: 4 rounds** (best quality-efficiency balance)

## Limitations
- Relies on GPT-4o-mini as backbone -- results may vary with other LLMs
- Dataset is relatively small (5 test novels, 2 popular + 3 unpopular)
- Cohen's kappa between human evaluators is low (max 0.44), suggesting screenplay evaluation is highly subjective
- Human evaluation only compared vs. Dramatron showed R^2 has slightly poor Dict & Gram and Consistency performance
- No explicit mechanism for handling very long novels beyond sliding window
- Code and data promised but not yet released at time of publication

## Testable Properties
- **DAG property:** CPC output must be acyclic -- no directed cycles in the final causal plot graph
- **Edge weight ordering:** CPC should preferentially retain High-strength edges over Medium over Low
- **HAR convergence:** Number of hallucinations detected should decrease (or stay same) across refinement rounds
- **HAR suggestions adoption rate:** Should stabilize around 60% in middle rounds (2-4) and decline after round 4
- **Traversal completeness:** All plot events in the graph must appear in at least one scene's storyline after outline generation
- **Scene-outline alignment:** Each generated scene should address the goals specified in its writing plan (verifiable via HAR check)

## Relevance to Project
This paper is highly relevant to the metanovel project for several reasons:
1. **Novel-to-structured-output pipeline:** The Reader module's approach of extracting events, character profiles, and causal plot graphs from novels provides a reusable pattern for any system that needs to understand and restructure long-form narrative.
2. **Hallucination-aware refinement (HAR):** The iterative self-refinement pattern with source-grounded context retrieval is directly applicable to any LLM-based story generation system that needs factual/narrative consistency.
3. **Causal plot graphs as intermediate representation:** Using DAGs with weighted causal edges (not just sequential event lists) provides a richer planning structure than linear outlines.
4. **Sliding window for long documents:** The chapter-by-chapter extraction with cross-chapter consistency checking addresses the practical challenge of processing novel-length text within LLM context windows.
5. **Multi-stage generation with verification:** The pattern of generate-then-verify at each stage (extraction, outline, screenplay) with HAR provides a quality assurance architecture.

## Open Questions
- [ ] How well does CPC scale with novels that have hundreds of events? The greedy algorithm needs reachability checks.
- [ ] What is the actual prompt structure for HAR's hallucination detection ($p_{\text{fb}}$)? Paper doesn't provide full prompts.
- [ ] How does the sliding window handle events that span multiple chapters?
- [ ] Would the HAR pattern work with open-source LLMs, or does it depend on GPT-4o-mini's self-critique ability?
- [ ] What is the computational cost breakdown between Reader and Rewriter modules?

## Related Work Worth Reading
- Yang et al. (2022) -- Re3: Generating Longer Stories With Recursive Reprompting and Revision (EMNLP) -- iterative story generation baseline
- Yang et al. (2023) -- DOC: Improving long story coherence with detailed outline control (ACL) -- outline-based story generation baseline
- Mirowski et al. (2023) -- Co-Writing Screenplays and Theatre Scripts with Language Models (CHI) -- Dramatron, hierarchical screenplay generation
- Han et al. (2024) -- IBSEN: Director-Actor Agent Collaboration for Controllable and Interactive Drama Script Generation (ACL) -- multi-agent screenplay generation
- Madaan et al. (2023) -- Self-Refine: Iterative Refinement with Self-Feedback (NeurIPS) -- foundational self-refinement method
- Peng et al. (2023) -- LLM-Augmenter: Check your facts and try again (external knowledge + automated feedback)
- Li et al. (2013) -- Story Generation with Crowd-sourced Plot Graphs (AAAI) -- early plot graph work

## Collection Cross-References

### Already in Collection
- **Han_2024_IBSEN** -- cited as IBSEN, the director-actor multi-agent screenplay generation framework; R^2 differs by being fully automatic without human-in-the-loop
- **Huang_2024_Ex3** -- cited as Ex3, automatic novel writing via extracting/expanding; R^2 addresses the reverse direction (novel-to-screenplay rather than novel generation)
- **Yang_2024_StoryEvaluationSurvey** -- provides evaluation methodology context; R^2's seven evaluation criteria (Interesting, Coherent, Human-like, Dict & Gram, Transition, Format, Consistency) align with the survey's taxonomy

### Now in Collection (previously listed as leads)
- [[Yang_2022_Re3]] — recursive reprompting and revision for long story generation; R^2's HAR iterative refinement pattern is analogous to Re3's plan-draft-rewrite-edit pipeline
- [[Yang_2023_DOC]] — detailed outline control for story coherence; R^2's causal plot graph serves a similar function to DOC's hierarchical outline but uses DAG structure for causal coherence
- [[Mirowski_2023_CoWritingScreenplays]] — Dramatron's human-AI collaborative screenplay generation; R^2 automates the full pipeline that Dramatron requires human intervention for

### New Leads (Not Yet in Collection)
- Madaan et al. (2023) -- Self-Refine -- foundational self-refinement pattern applicable to any LLM generation task
- Peng et al. (2023) -- LLM-Augmenter -- external knowledge integration for fact-checking

### Supersedes or Recontextualizes
- None directly. R^2 solves a distinct problem (novel-to-screenplay) rather than extending existing papers in the collection. However, it validates the importance of iterative refinement patterns also seen in Bae_2024_CollectiveCritics (critique-and-revise) and the multi-stage generation approach of Huot_2025_AgentsRoomNarrativeGeneration.
