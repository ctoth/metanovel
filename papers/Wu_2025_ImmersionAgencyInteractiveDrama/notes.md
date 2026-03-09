# Towards Enhanced Immersion and Agency for LLM-based Interactive Drama

**Authors:** Hongqiu Wu, Weiqi Wu, Tianyang Xu, Jiameng Zhang, Hai Zhao
**Year:** 2025
**Venue:** ACL 2025
**DOI/URL:** https://arxiv.org/abs/2502.17878

## One-Sentence Summary
This paper provides a two-pronged framework for LLM-based interactive drama that improves story quality via playwriting-technique-guided generation (immersion) and adapts plot chains to player behavior via plot-based reflection (agency).

## Problem Addressed
LLM-based interactive dramas -- where a human player takes on a character role and converses with AI-controlled characters -- have two underexplored quality dimensions: **immersion** (the player's sense of being present in the story) and **agency** (the player's ability to influence the narrative). Prior work (Wu et al., 2024; Han et al., 2024) defined the format but didn't carefully address these two aspects or their relationship.

## Key Contributions
- Definition and operationalization of **immersion** and **agency** as the two core quality dimensions for LLM-based interactive drama
- **Playwriting-Guided Generation**: a multi-agent story generation pipeline that samples dramatic situations and narrative techniques, generates multiple story versions, uses a critic-revise loop, votes across independent LLMs, and progressively refines detail -- significantly improving conflict, suspense, emotional tension, and character arc compared to outline-first baselines
- **Plot-based Reflection**: a mechanism enabling role agents to periodically analyze player behavior (emotion, intention) and adapt the plot chain (insert/complete/modify plots) to align with player intentions, significantly improving player influence and intention following
- Two role agent architectures: **Director-Actor** (multi-agent, director generates motivations, actors decide independently) and **One-for-All** (single agent handles all characters), plus a **hybrid** that dynamically switches between them based on scene type
- Comprehensive evaluation framework with four immersion metrics (character consistency, character attractiveness, narrative completeness, narrative progression) and two agency metrics (player influence, intention following)

## Methodology

### Playwriting-Guided Generation (Section 3)

**Dramatic Situations** (Section 3.1): Eight dramatic situation types derived from Polti (1945) and Baker (2022), each described using Aristotle's three-act structure (Setup, Confrontation, Resolution):
- Love, Phoenix, Cinderella, Love Triangle, Revenge, Family, Reunion, Savior

**Narrative Techniques** (Section 3.2): Six micro-level narrative techniques from Archer (1913) and modern storytelling:
- Suspense, Twist, Non-linear Narrative, Multiple Narrative, Irony, Symbolism

**Algorithm 1 -- Playwriting-Guided Generation**:
1. For $i = 1$ to 3:
   - Sample 1 dramatic situation $d_i$ from set $\mathcal{D}$
   - Sample 3 narrative techniques $n_i^{1\sim3}$ from set $\mathcal{N}$
   - Generate story $S_i = \mathcal{A}(\mathbf{w}, d_i, n_i^{1\sim3})$ using writer LLM $\mathcal{A}$
   - Get critic comment $c_i = \mathcal{B}(S_i, d_i, n_i^{1\sim3})$ using critic LLM $\mathcal{B}$
   - Revise story $S_i \leftarrow \mathcal{A}(S_i, c_i)$
2. Vote for best story: $\mathcal{S} = \{s_k\}$ from $S_{1\sim3}$ (using 3 additional independent LLMs)
3. For $i = 1$ to 3:
   - Refine with finer details: $\{s_k^*\} \leftarrow \mathcal{A}(\{s_k\})$

**Transfer to Drama Script** (Section 3.4): The story $\mathcal{S}$ is post-processed into a drama script with episodic structure:
- Segment into 3-5 scenes
- For each scene: extract narrative sentences, convert to plot sequence
- Flashback/flashforward treated as independent scenes
- Craft background, location, character setup from the generated story

### Plot-based Reflection (Section 4)

**Role Agent Decision Function** (Section 4.1):

$$p_{t+1}, y_t = \text{Decision}(x_t, p_t, m_t, o_t, \sigma) \quad (1)$$

Where $x_t$ = player input, $p_t$ = current plot chain state, $m_t$ = memories, $o_t$ = observations, $\sigma$ = drama script, $y_t$ = agent output, $p_{t+1}$ = next plot chain state.

**Reflection Step** (Section 4.2):

$$p_t^* = \text{Reflection}(x_t, p_t, m_t, o_t, \sigma) \quad (2)$$

Where $p_t^*$ = reflected (adapted) version of the plot chain. The reflection analyzes player behavior (emotion, intention) and adapts plots to better align with the player. The decision step then follows using $p_t^*$ instead of $p_t$.

**Reflection frequency**: Every $k$ moments, where $k = 5$ (empirically chosen). Too small $k$ means insufficient context; too large means no agency.

**Reflection constraints**: Each reflection can adjust at most one incomplete plot or insert at most one new plot. This bounding prevents the LLM from introducing incoherent or unrelated plots.

### Role Agent Architectures (Section 4.3)

**Director-Actor**: Multi-agent. Director generates motivation $z_t$ for each actor:
$$p_t, z_t = \text{Motivation}(x_t, p_t, m_t, o_t, \sigma)$$
Actor decides based on profile $\rho$ and motivation (no direct access to script $\sigma$):
$$y_t = \text{Decision}(x_t, z_t, m_t, o_t, \rho)$$
Advantage: Independent character thinking, better character attractiveness. Disadvantage: Communication overhead, information loss between director and actor.

**One-for-All**: Single global agent handles all characters. Bypasses motivation step. Reflection and decision same as Eq. 2 and Eq. 1. Advantage: Computational efficiency (1 inference vs 2). Disadvantage: Limited character depth.

**Hybrid Architecture**: Dynamically switches between Director-Actor and One-for-All based on scene type:
- Scenes emphasizing interaction (e.g., investigating clues) -> Director-Actor
- Scenes emphasizing narrative/exposition -> One-for-All

## Key Equations

$$p_{t+1}, y_t = \text{Decision}(x_t, p_t, m_t, o_t, \sigma) \quad (1)$$

$$p_t^* = \text{Reflection}(x_t, p_t, m_t, o_t, \sigma) \quad (2)$$

Where:
- $x_t$: player input at moment $t$
- $p_t$: current state of plot chain (sequence of plots, each tagged true/false for completion)
- $m_t$: character memories
- $o_t$: observations
- $\sigma$: drama script
- $p_t^*$: reflected (adapted) plot chain
- $y_t$: agent output (dialogue/action)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Reflection frequency | $k$ | moments | 5 | - | How often reflection occurs; too small = insufficient context, too large = no agency |
| Story generation iterations | - | - | 3 | - | Number of dramatic-situation/technique combinations sampled |
| Narrative techniques per iteration | - | - | 3 | - | Randomly sampled from 6 available techniques |
| Scene count | - | scenes | 3-5 | 3-5 | Number of scenes in the drama script |
| Story length | - | words | ~500 | - | Medium-length target for generated stories |
| Plot outline length | - | words | ~100 | - | Target for plot outlines |
| Premise paragraph length | - | words | 50-100 | 50-100 | Input premise paragraphs |
| Voting LLMs | - | - | 3 | - | Additional independent LLMs for best-story selection |
| Generator LLM | - | - | GPT-4o | - | Writer LLM $\mathcal{A}$ |
| Director/Actor LLM | - | - | GPT-4o | - | Role agent backbone |
| Reasoning LLM option | - | - | OpenAI o1 / DeepSeek-R1 | - | General LLM, not reasoning-specific |

## Implementation Details
- **Model**: GPT-4o for both story generation and role agents. General LLMs (not reasoning models like o1) work fine.
- **Memory**: All memories are retained and flattened in the prompt (no external memory store).
- **Scene Transitions**: A scene transitions to the next when all plots in the plot chain have been completed.
- **Replying Strategies** (Appendix B): Player inputs are classified into three categories before responding:
  - **In-plot**: aligns with ongoing plot
  - **Daily**: outside plot but relevant to story context
  - **Breaking**: irrelevant, nonsensical, provocative, or offensive
- For out-of-plot inputs (daily/breaking), three replying strategies:
  - **Avoid**: redirect conversation back on track
  - **Ignore-Question**: pretend not to hear, then turn the table with a question to the player
  - **Associate**: connect the extraneous input to something plot-relevant (most sophisticated, requires world knowledge)
- **Drama Script Format**: Episodic structure with independent character setup per scene. Each scene has background, location, characters with motivations, and a sequence of plots.

## Figures of Interest
- **Fig 1 (page 1):** Demonstration of LLM-based interactive drama -- dialogue-form drama with player as protagonist (adapted from Detective Conan)
- **Fig 2 (page 2):** The immersion-agency paradigm showing the cyclical relationship between player, dramatic story generator, drama script, role agents, and the audience/player
- **Fig 3 (page 5):** Plot-based reflection architecture -- Director-Actor vs One-for-All with scene-based switching
- **Fig 4 (page 6):** Distribution of topics and dramatic situations generated by the algorithm across 50 premise paragraphs
- **Table 1 (page 3):** Eight dramatic situations with descriptions using Aristotle's three-act structure
- **Table 2 (page 4):** Narrative technique usage comparison: GPT-4o and Qwen2.5 rarely use techniques without explicit prompting; playwriting-guided method achieves 42% suspense, 74% twist, 28% non-linear
- **Table 3 (page 6):** Win-rates for story generation showing playwriting-guided beats outline-first on conflict (32% vs 18%), suspense (32% vs 10%), emotion (48% vs 10%), character (34% vs 18%); 92% of stories follow selected techniques
- **Table 4 (page 7):** Multi-dimension evaluation of role agent architectures showing Director-Actor excels in attractiveness (4.2) and influence (4.2), while plot-based reflection provides significant boost to both immersion and agency

## Results Summary

### Dramatic Story Generation (Section 5.1)
- Playwriting-guided generation significantly outperforms outline-first baseline across all four dimensions
- Biggest gains in suspense (10% -> 32% best rate) and emotional tension (10% -> 48% best rate)
- Critic-revise contributes greatly to emotional tension (24% -> 48%)
- Refinement step contributes to emotional tension via progressive detail enrichment
- 92% of generated stories successfully follow the selected playwriting techniques
- Generation takes 10-12x longer than vanilla prompting due to multi-agent process

### Role Agent Evaluation (Section 5.2)
- Plot-based reflection significantly enhances agency: Influence 3.5 -> 4.2, Intention 3.3 -> 3.9-4.0
- Also improves immersion: Attractiveness 3.5 -> 3.9-4.2, Progression 3.9 -> 3.6-4.3
- Director-Actor architecture: better for character attractiveness (4.2) due to independent thinking, but lower narrative progression (3.6) due to director-actor communication loss
- One-for-All: better narrative progression (4.3), lower character depth
- Hybrid architecture: 1.49-1.90x speedup over pure Director-Actor
- Aggressive agent players score higher on character attractiveness (4.0 vs 3.8) and influence (4.1 vs 3.9) than human players -- agents are more eager to interact

### Qualitative Issues (Table 6)
- **Script leakage**: Director agent with global access can inadvertently reveal future plot points
- **Hallucinated scenes**: Reflection may introduce nonexistent scenes in response to player input
- Both issues addressable via SFT/RLHF alignment within close-domain story data

## Limitations
- Authors acknowledge LLMs still lack human-level storytelling power -- humans' emotions and real-life experiences create works of greater depth and resonance
- Playwriting-guided generation is 10-12x slower than vanilla prompting
- Director-Actor architecture has information loss due to director-actor communication
- Script leakage problem: global agent may reveal future plots
- Reflection can hallucinate nonexistent scenes
- The evaluation data (story scripts) may become out-of-date as LLM agents improve
- Only tested on GPT-4o; no experiments with open-source models as backbone

## Testable Properties
- Reflection frequency $k = 5$: changing $k$ should trade off between context richness and agency responsiveness
- Each reflection step can modify at most 1 incomplete plot or insert at most 1 new plot (bounding constraint)
- 92% of generated stories follow the selected playwriting techniques (technique adherence)
- Director-Actor requires 2 inferences per decision step; One-for-All requires 1
- Hybrid architecture should achieve 1.49-1.90x speedup over pure Director-Actor
- Plot chain completeness triggers scene transitions: all plots tagged "true" -> advance to next scene
- Playwriting-guided generation should produce stories with higher suspense and twist usage than vanilla prompting (Table 2 baseline: GPT-4o achieves 12% suspense, 6% twist without guidance)

## Relevance to Project
This paper is highly relevant to the metanovel project's multi-agent story generation architecture. The key takeaways are:
1. **Playwriting technique integration**: The method of sampling dramatic situations and narrative techniques and explicitly prompting LLMs to apply them could be adapted for novel chapter generation to ensure structural variety and dramatic quality
2. **Critic-revise pattern**: The writer-critic-revise loop with voting across multiple LLM outputs is a proven pattern for improving story quality (similar to CritiCS pattern in Bae_2024_CollectiveCritics)
3. **Plot-based reflection for agency**: The mechanism for adapting plot chains based on observed behavior is transferable to any system where narrative plans need to respond to runtime events (e.g., reader feedback, character simulation outcomes)
4. **Director-Actor vs One-for-All tradeoff**: The finding that multi-agent character architectures produce richer characters but worse narrative coherence (due to communication loss) is important for designing multi-agent story systems
5. **Replying strategies for out-of-scope inputs**: The Avoid/Ignore-Question/Associate taxonomy for handling off-plot player behavior is useful for any interactive narrative system

## Open Questions
- [ ] How well does the approach generalize beyond detective/mystery genre (only tested on Detective Conan adaptation)?
- [ ] Would the playwriting-guided generation approach work for novel-length narrative planning (not just ~500 word stories)?
- [ ] What is the optimal reflection frequency $k$ for different story pacing requirements?
- [ ] Can the script leakage problem in Director-Actor be solved architecturally (rather than via alignment training)?
- [ ] How does the system perform with open-source LLMs as backbone?

## Related Work Worth Reading
- Wu et al. (2024) "From role-play to drama-interaction: An LLM solution" -- predecessor defining the interactive drama format and plot chain concept
- Han et al. (2024) -- director-actor architecture for interactive drama (likely IBSEN, already in collection)
- Polti (1945) -- 36 dramatic situations (source for the 8 dramatic situations used)
- Baker (2022) -- streamlined dramatic situations adapted to modern stories
- Archer (1913) -- foundational narrative techniques taxonomy
- Mateas (2000) -- interactive drama theory (immersion/agency concepts)
- Todorov (1969) -- narratology (Grammaire du decameron)
- Tian et al. (2024) -- "Are large language models capable of generating human-level narratives?" (evaluation benchmark)

## Collection Cross-References

### Already in Collection
- **Han_2024_IBSEN** -- cited as the first director-actor architecture for interactive drama; this paper extends and improves upon IBSEN's approach with plot-based reflection and hybrid architecture switching
- **Bae_2024_CollectiveCritics** -- shares the critic-revise pattern for story quality improvement; Wu et al.'s approach differs by also sampling dramatic situations/techniques and voting across multiple story versions
- **Xie_2024_SuspensefulStoriesPlanning** -- shares the focus on suspense as a narrative technique; Wu et al. identifies suspense as one of six narrative techniques and shows LLMs rarely apply it without explicit prompting

### New Leads (Not Yet in Collection)
- Wu et al. (2024) "From role-play to drama-interaction" -- predecessor paper defining the LLM interactive drama format and plot chain mechanism
- Mateas (2000) "An interactive drama architecture" -- foundational theory on immersion and agency for interactive narratives
- Tian et al. (2024) "Are large language models capable of generating human-level narratives?" -- evaluation methodology for narrative quality
- Baker (2022) "Dramatic situations" -- streamlined set of dramatic situations for modern stories
- Magee et al. (2024) -- models a single character with ego and superego for dramatic development

### Supersedes or Recontextualizes
- **Han_2024_IBSEN**: This paper directly extends the director-actor architecture from IBSEN by adding plot-based reflection for agency and comparing Director-Actor vs One-for-All architectures. The hybrid switching strategy and the finding that Director-Actor produces richer characters but worse narrative progression (due to communication loss) adds important nuance to IBSEN's approach.
