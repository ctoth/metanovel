# All Stories Are One Story: Emotional Arc Guided Procedural Game Level Generation

**Authors:** Yunge Wen*, Chenliang Huang*, Hangyu Zhou, Zhuo Zeng, Chun Ming Louis Po, Julian Togelius, Timothy Merino, Sam Earle
**Year:** 2025
**Venue:** arXiv preprint (cs.AI)
**DOI/URL:** https://arxiv.org/abs/2508.02132

## One-Sentence Summary

This paper provides a pipeline for using Reagan et al.'s six canonical emotional arcs (Rise/Fall compositions) to structure branching story DAGs that are automatically populated with entities and gameplay attributes via GPT-4o-mini, demonstrating that emotional arc integration significantly enhances player enjoyment and is perceivable by both humans and sentiment classifiers.

## Problem Addressed

Procedural content generation (PCG) with LLMs produces locally fluent narratives but lacks global emotional coherence -- there is no mechanism to ensure that generated story progressions follow meaningful emotional trajectories (rise, fall, tension, relief) across the full span of a branching narrative.

## Key Contributions

- A framework that uses Reagan et al.'s six emotional arc types (Rags to Riches, Tragedy, Man in a Hole, Icarus, Cinderella, Oedipus) as structural backbones for branching story graph generation
- An AI Chaining pipeline that decomposes story generation into focused subtasks: graph structure generation, emotional tone injection via "mind_reset" prompts, and sequential entity generation with state carryover
- A Level Entity Generation phase that automatically adjusts gameplay difficulty (health, attack, ranged capabilities) based on Rise/Fall arc labels
- A human-in-the-loop editing interface (D3.js web UI) for revising story graphs before game compilation
- Mixed-method evaluation (N=16) showing significant improvement in Enjoyment (p=0.016, r=0.789) and 81.25% arc identification accuracy
- Post-hoc sentiment validation using GoEmotions classifier showing structural alignment between intended and generated emotional trajectories

## Methodology

### Pipeline Overview

1. **User Input**: Short narrative prompt (<=30 words) + one of six emotional arc types + optional minimum endings count (default 1)
2. **Story Graph Generation**: LLM generates a directed acyclic graph (DAG) where each node has a Rise or Fall label
3. **Emotional Tone Injection**: Each node's text is refined using "mind_reset" prompts that set the emotional tone
4. **Entity Generation**: Sequential, level-wise generation of NPCs, items, doors with gameplay attributes adjusted per arc label
5. **Sprite Generation**: LayerDiffusion + Stable Diffusion v1.5 for pixel-art sprites with transparent backgrounds
6. **Game Assembly**: Unity WebGL renders dungeon rooms from JSON output

### Story Graph Structure

- Modeled as a directed acyclic graph (DAG)
- **Story Nodes**: Each assigned Rise or Fall structural label
- **Story Edges**: Natural language transition criteria (e.g., "talk to NPC," "pick up item," "defeat enemy")
- Visualized via D3.js web interface for human editing

### Emotional Tone Injection (StoryChainRevision)

```
mind_reset(Rise) = "Embrace an uplifting and hopeful tone,
  highlighting progress and positive transformation."
mind_reset(Fall) = "Adopt a more somber and challenging tone,
  emphasizing setbacks and internal or external conflicts."

StoryChainRevision(
  mind_reset,           // Set emotional tone
  story_list,           // List of previous story nodes
  current_story_node    // Current node to polish
)
```

### Entity Generation Schema

```
playerData: {name, health, attack, desc, sprite}
levelList:
  - idx, arc, storyline
  - next: {idx, criteria}
  - entity:
    - NPCs: {name, desc, dialogue[], atk, ranged, hp, friend, door}
    - items: {name, desc, pickable, atk, hp}
    - doors: {idx, sprite}
```

- Rise nodes: lower difficulty, friendlier NPCs, less hostile environments
- Fall nodes: higher attack, health, ranged capabilities on enemies, heightened tension

### Context-Aware Sequential Generation

Entity generation processes nodes sequentially, carrying forward the full history of prior nodes and entities. State changes persist (e.g., acquiring a sword updates character description and attributes in subsequent nodes). Without new changes, entity states remain unaltered.

## Key Equations

$$V = \sum_{i} p_i \cdot v_i$$

Where:
- $V$ = composite valence score for a story node
- $p_i$ = predicted probability of emotion label $i$ from GoEmotions classifier
- $v_i \in \{-1, 0, +1\}$ = mapped valence (negative, neutral, positive)

### Effect Size

$$r = \frac{|z|}{\sqrt{n}}$$

Where $z$ is the z-score approximation from Wilcoxon signed-rank test, $n$ is sample size.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Story nodes per graph | - | count | 7 | - | Fixed in evaluation |
| Max words per node | - | words | 50 | - | Constraint for evaluation |
| Story prompt max length | - | words | 30 | - | User input constraint |
| Number of endings | - | count | 1 | >=1 | Default 1, user-configurable |
| Emotion label probability threshold | - | probability | 0.1 | [0,1] | For GoEmotions; labels >= 0.1 retained |
| Stories per arc type (sentiment eval) | - | count | 10 | - | For post-hoc analysis |
| Likert scale | - | ordinal | - | 1-7 | For Enjoyment, Relevance, Difficulty |
| Bootstrap samples (CI) | - | count | 1000/10000 | - | Text says 1000, Table 1 says 10000 |
| Participants | N | count | 16 | - | P1-P16, ages 21-34, mean 25.38 |
| LLM | - | - | GPT-4o-mini | - | Core generation model |
| Image model | - | - | SD v1.5 + LayerDiffusion | - | Sprite generation |

## Implementation Details

- **LLM**: GPT-4o-mini chosen for instruction-following, contextual understanding, low latency
- **AI Chaining strategy** (Wu, Terry, and Cai 2022): decompose complex generation into focused subtasks with intermediate validations
- **Visualization**: D3.js-based web interface for story graph editing
- **Game engine**: Unity WebGL
- **Entity classes**: C# base classes -- Player, NPC, Item, Dialogue -- populated from JSON
- **Sprite generation**: LayerDiffusion with Stable Diffusion v1.5, produces pixel-art with transparent backgrounds
- **Output format**: Structured JSON per story node containing: emotional label, storyline, player objectives, entities with gameplay attributes

### Six Canonical Emotional Arcs (from Reagan et al. 2016)

1. **Rags to Riches** (Rise)
2. **Tragedy** (Fall)
3. **Man in a Hole** (Fall -> Rise)
4. **Icarus** (Rise -> Fall)
5. **Cinderella** (Rise -> Fall -> Rise)
6. **Oedipus** (Fall -> Rise -> Fall)

## Figures of Interest

- **Fig 1 (page 3):** End-to-end framework diagram showing full pipeline from user input through story graph generation, entity generation, sprite generation, to Unity WebGL output
- **Fig 2 (page 5):** Interface screenshots showing (A) story prompt input, (B) visualized story graph, (C) node editing with NPC attributes, (D) sprite generation/regeneration, (E) Unity dungeon gameplay
- **Fig 3 (page 6):** Boxplot comparison of user ratings for Enjoyment, Relevance, Difficulty under Baseline vs Emotional Arc conditions
- **Fig 4 (page 7):** Emotion valence trajectories for all six arc types across 7 story levels, showing structural alignment for non-monotonic arcs

## Results Summary

### User Ratings (Table 1)
| Metric | Baseline Mean [95% CI] | Emotional Arc Mean [95% CI] |
|--------|------------------------|----------------------------|
| Enjoyment | 4.265 [3.500, 4.938] | 5.261 [4.812, 5.750] |
| Relevance | 4.450 [3.625, 5.188] | 4.749 [3.750, 5.625] |
| Difficulty | 3.794 [3.000, 4.500] | 3.949 [3.188, 4.689] |

### Statistical Tests (Table 2)
| Metric | Wilcoxon W | p-value | Effect Size r |
|--------|-----------|---------|---------------|
| Enjoyment | 7.0 | **0.016** | 0.789 (large) |
| Relevance | 32.0 | 0.086 | 0.465 (moderate-large) |
| Difficulty | 35.0 | 0.573 | 0.427 (moderate) |

### Arc Perception
- 13/16 participants (81.25%) correctly identified the emotional arc condition
- Arc-generated narratives described as "more dramatic," "better written," "more realistic"
- Baseline described as "rigid," "linear and without much detail"

### Sentiment Analysis
- Non-monotonic arcs (Rise-Fall-Rise, Fall-Rise-Fall, Rise-Fall, Fall-Rise) show clear structural alignment with target shapes
- Monotonic arcs (steady Rise, steady Fall) do NOT show strong directional trends -- trajectories remain flat or fluctuate around positive baseline
- Systemic positive bias: most valence points fall above zero across all arc types, obscuring negative/downward trajectories

## Limitations

- **Small sample**: N=16 with homogeneous backgrounds (mostly CS/academic)
- **Weak baseline**: Baseline condition had no difficulty modulation, limiting comparison validity
- **Confounding**: Ranged-attack enemies present in both conditions may confound difficulty analysis
- **Text-only emotional shaping**: No systemic gameplay responses (adaptive enemy behavior, context-sensitive events, branching consequences)
- **Monotonic arc failure**: Model cannot reliably enforce step-wise emotional progression for steady Rise/Fall arcs without explicit valence supervision
- **Positive bias**: GoEmotions classifier and/or LLM generation systematically skew toward positive affect
- **Single genre**: Only tested in ARPG template
- **Static difficulty**: LLM-derived difficulty values are static, not dynamically adjusted during gameplay

## Testable Properties

- **Arc structure constraint**: Each node in a story graph must have exactly one label from {Rise, Fall}
- **DAG property**: Story graph must be a directed acyclic graph (no cycles)
- **Difficulty alignment**: Fall nodes should have higher mean enemy attack/health/ranged stats than Rise nodes within the same story graph
- **Entity state persistence**: If no changes occur at a node, entity states from the previous node must carry forward unchanged
- **Valence alignment for non-monotonic arcs**: For arcs like Rise-Fall-Rise, the composite valence score V should decrease in Fall-labeled nodes and increase in Rise-labeled nodes (validated for non-monotonic arcs, fails for monotonic)
- **Transition criteria grounding**: Every edge in the story graph must have a natural-language transition criterion mappable to one of: talk to NPC, pick up item, or defeat enemy
- **Node content constraint**: Each node storyline should be <=50 words (evaluation constraint)

## Relevance to Project

This paper is directly relevant to the metanovel project's narrative planning architecture. The key transferable ideas are:

1. **Emotional arc as structural constraint**: Using Reagan et al.'s six arc types to shape story progression applies directly to chapter/scene planning -- each chapter could be labeled Rise or Fall to enforce global emotional coherence
2. **AI Chaining for decomposed generation**: The pattern of breaking story generation into (a) structure generation, (b) emotional tone injection, (c) entity/detail population mirrors the hierarchical plan-then-write approach used in other papers in this collection
3. **StoryChainRevision pattern**: The mind_reset + story_list + current_node prompt pattern for injecting emotional tone while maintaining context is a reusable prompt engineering technique
4. **Sequential entity generation with state carryover**: Processing nodes sequentially while carrying forward full history addresses the same continuity problem that SCORE and DOME address with their respective memory mechanisms
5. **Sentiment validation methodology**: The GoEmotions-based valence scoring provides a concrete, automated evaluation pipeline for verifying whether generated narratives actually follow intended emotional trajectories

## Open Questions

- [ ] Can the monotonic arc failure be resolved with explicit valence supervision (e.g., including target valence in prompts)?
- [ ] Would the six-arc framework work for longer narratives (novels, multi-chapter stories) rather than 7-node game levels?
- [ ] How does the positive bias in LLM generation interact with story genres that require sustained negative emotional tone (horror, tragedy)?
- [ ] Could the entity state carryover mechanism scale to longer stories without context window limitations?
- [ ] What is the minimum node count needed for non-monotonic arcs to be perceptible?

## Related Work Worth Reading

- Reagan et al. (2016) - "The emotional arcs of stories are dominated by six basic shapes" -- the foundational empirical work on emotional arcs
- GENEVA (Leandro et al. 2024) - GPT-4o-mini for narrative beat generation as DAGs with emotional progression
- NarrativeGenie (Kumaran, Rowe, and Lester 2024) - Real-time LLM-driven character dialogue aligned with gameplay
- Word2World (Nasir, James, and Togelius 2024) - Mapping story semantics to spatial level layouts
- PANGeA (Buongiorno et al. 2024) - Procedural narrative using generative AI for RPGs
- Wu, Terry, and Cai (2022) - AI Chains: the chaining strategy used in this paper's pipeline

## Collection Cross-References

### Already in Collection
- **Wang_2024_ASPStoryGeneration** - Uses Propp's narrative functions (also cited in this paper) for symbolic story structure; both papers address the problem of structural diversity in LLM-generated narratives, but from different angles (emotional arc vs. symbolic planning)
- **Wang_2024_DOME** - Uses Joseph Campbell's narrative structure (cited in this paper) for hierarchical outline planning; the dynamic outline expansion complements the emotional arc approach
- **Xie_2024_SuspensefulStoriesPlanning** - Directly related: also uses emotional trajectory (specifically declining likelihood of positive outcomes) to control narrative generation, but focuses on suspense rather than the full six-arc taxonomy
- **Yi_2025_SCORE** - Sentiment analysis for narrative consistency is related to this paper's GoEmotions-based valence validation; SCORE's item state tracking parallels this paper's entity state carryover mechanism
- **Han_2024_IBSEN** - Director-actor framework with objective-driven plot control; the objective-based progression parallels this paper's arc-labeled node progression
- **Yang_2024_StoryEvaluationSurvey** - Survey covers evaluation metrics relevant to assessing emotional arc adherence in generated stories

### Now in Collection (previously listed as leads)
- **Reagan_2016_EmotionalArcsStories** -- The foundational empirical work identifying six canonical emotional arcs (Rags to Riches, Tragedy, Man in a Hole, Icarus, Cinderella, Oedipus) via SVD/clustering/SOM on 1,327 Project Gutenberg fiction books. Provides the mathematical framework (sentiment time series + SVD decomposition) underlying the six-arc taxonomy used throughout this paper. Key finding: complex arcs (Icarus, Oedipus, Cinderella) correlate with higher download popularity.

### New Leads (Not Yet in Collection)
- GENEVA (Leandro et al. 2024) - Most directly comparable system for branching narrative DAG generation with emotional control
- NarrativeGenie (Kumaran, Rowe, and Lester 2024) - Real-time LLM dialogue aligned with narrative dynamics
- Wu, Terry, and Cai (2022) - AI Chains methodology for LLM task decomposition; broadly applicable
- Ware et al. (2022) - Multi-agent narrative experience management via story graph pruning

### Supersedes or Recontextualizes
- None. This paper addresses a complementary concern (emotional arc structure) rather than superseding existing collection entries. It does, however, provide empirical validation that emotional trajectory control improves narrative engagement, which strengthens the theoretical basis for the suspense-focused approach in Xie_2024_SuspensefulStoriesPlanning.
