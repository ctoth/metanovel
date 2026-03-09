# HAMLET: Hyperadaptive Agent-based Modeling for Live Embodied Theatrics

**Authors:** Sizhou Chen, Shufan Jiang, Chi Zhang, Xiao-Lei Zhang, Xuelong Li
**Year:** 2025
**Venue:** Under review at ICLR 2026 (withdrawn); arXiv preprint 2507.15518
**DOI/URL:** https://arxiv.org/abs/2507.15518

## One-Sentence Summary

HAMLET provides a complete multi-agent framework for generating and performing interactive drama in real-time, with an offline planning pipeline (actor designer, plot designer, reviewer, director) that creates narrative blueprints from simple topics, and an online performance system where autonomous AI actors make decisions via a Perceive-And-Decide (PAD) module grounded in dual-process cognitive theory.

## Problem Addressed

Existing LLM-based drama generation methods produce passive, turn-based agents that lack initiative, cannot interact with physical scene elements, require detailed user input (full story outlines or guiding paragraphs), and have no established method for holistically evaluating real-time drama performance quality.

## Key Contributions

- **HAMLET framework**: A two-stage (offline planning + online performance) multi-agent collaborative workflow for drama creation and live performance from simple topic inputs
- **PAD module**: A Perceive And Decide module for actor agents inspired by dual-process theory (Kahneman's System I/II), trained as an 8B model (Qwen3-8B fine-tuned), achieving state-of-the-art response strategy selection with negligible latency
- **HAMLETJudge**: A specialized critic model (also 8B, trained with SFT + DPO) for evaluating drama performance across three dimensions (Character Performance, Narrative Quality, Interaction Experience), achieving 0.791 average Pearson correlation with human judgments
- **Evaluation framework and leaderboard**: A comprehensive benchmark of 20+ LLMs on drama performance, with 100 diverse evaluation cases across 10 genres

## Methodology

### Offline Planning Stage
Four specialized agents collaborate to transform a simple topic into a structured narrative blueprint:

1. **Actor Designer**: Generates structured character profiles (static: persona, background, personality; dynamic: goals, memory) using external knowledge base search. Profiles reviewed for rationality, clarity of motivations, and inter-character relationships.

2. **Plot Designer**: After actor profiles are approved, composes a preliminary narrative draft, reviewed for quality, then sent to director.

3. **Reviewer**: Checks character settings and plot drafts for consistency. Improves blueprint quality (measured via ablation -- enabling reviewer yields substantial score improvements across all test models).

4. **Director**: Performs final structural processing of the linear story into a hierarchical plot profile via four steps:
   - Act and scene definition (divide into acts, specify scenes)
   - Environmental element creation (interactive props with descriptions and locations)
   - Point definition (narrative milestones with flags and completion results)
   - **Backward planning**: Director generates the end point first, then constructs preceding points in reverse to ensure logical coherence

The director integrates the plot profile with actor profiles into a **narrative blueprint** containing: scenes, props, points (plot milestones), and character profiles.

### Online Performance Stage
A hierarchical control system executes the blueprint in real-time:

**Structural units:**
- **Acts** contain scenes and points
- **Scenes** define physical environments with interactive props ("where")
- **Points** define narrative milestones/goals ("what to do"), each with a flag condition and completion result
- **Beats** are atomic interaction steps (an actor's effective action), driven by dual goals (public flag + private character goal)

**Control agents:**
1. **Planner**: Pre-designs and reviews multi-trajectory beat chains between points. Decomposes point goals into executable beat sequences.
2. **Transfer**: Monitors dialogue and checks if flag conditions are met; advances to next point when satisfied.
3. **Advancer**: Ensures plot progresses; if stalled beyond a time threshold, directs necessary actors to move forward. Critical for robustness (removing it drops completion rate from 100% to 68.1%).

**Interaction and adjudication:**
- **Narrator agent**: Adjudicates all physical interactions between actors and environment. Validates actions based on environment state and physical rules. Broadcasts results to all participants.
- Actions parsed as Subject-Verb-Object triplets against interactable objects list
- Invalid actions (non-existent props, physically impossible actions) are rejected with explanations

### PAD (Perceive And Decide) Module
A layered decision-making module for each AI actor:

**Inputs:**
- **Internal state** (static: Persona, Subjective Relationships; dynamic: Goal, Memory -- retrieved via RAG)
- **External stimulus** (Environment Description, Actor List, Dialogue History, Interactable Objects)

**Decision process (Algorithm 1):**
1. Encode strategy prompt from actor state and dramatic context
2. PAD model selects high-level response strategy: r in {FAST, SLOW, SILENCE}
3. Optionally generates internal monologue (thinking)
4. Generate structured action as (subject, verb, object) triplet
5. Parse response and action

**Response strategies:**
- **Fast** (System I): Impulsive, emotional, immediate reactions
- **Slow** (System II): Analytical, rational, goal-oriented deliberation
- **Silence**: Strategic non-response as a deliberate tactical choice
- **Multi-tool combinations**: Action + Fast, Action + Slow, Action + Silence

**Memory mechanism:**
- Key events and interactions distilled into memory entries at act/scene conclusions
- Stored and retrieved via RAG to prevent exponential context growth

## Key Equations

### Logarithmic Continuous Latency Penalty (Equation 1)

$$
P(t) = \begin{cases}
0 & t < 1.5s \\
0.05 \cdot \frac{\ln(1+t-1.5)}{\ln(2)} & 1.5s \leq t < 2.5s \\
0.05 & 2.5s \leq t < 8.0s \\
0.05 + 0.05 \cdot \frac{\ln(1+t-8.0)}{\ln(5)} & 8.0s \leq t < 12.0s \\
0.10 & 12.0s \leq t < 25.0s \\
0.10 + 0.05 \cdot \frac{\ln(1+t-25.0)}{\ln(11)} & 25.0s \leq t < 35.0s \\
0.15 & t \geq 35.0s
\end{cases}
$$

Where: $t$ is response latency in seconds. Penalty grows logarithmically at transitions between HCI perceptual thresholds: Instant (0), Tolerable (0.05), Attention Lost (0.10), System Failure (0.15).

### PAD Decision (Algorithm 1, simplified)

$$
\hat{r}, [thinking] \leftarrow \text{PAD}(prompt_{pad}, \pi_\theta)
$$
$$
r \leftarrow \arg\max_{r' \in \{\text{FAST, SLOW, SILENCE}\}} P(r'|\hat{r})
$$
$$
\hat{o} \leftarrow \text{GenerateAction}(r, [thinking], a_k, \mathcal{C}_{drama})
$$
$$
o \leftarrow \text{ParseAction}(\hat{o})
$$

Where: $a_k$ is the actor, $\mathcal{C}_{drama}$ is the dramatic context, $\pi_\theta$ are PAD model parameters, $o$ is the parsed action as (subject, verb, object) or empty set.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| PAD base model | - | - | Qwen3-8B | - | Fine-tuned with SFT (3 epochs) |
| HAMLETJudge base model | - | - | Qwen3-8B | - | SFT + DPO two-stage training |
| PAD learning rate | - | - | 1e-5 | - | Cosine scheduler, 0.1 warmup ratio |
| HAMLETJudge SFT learning rate | - | - | 1e-5 | - | Same as PAD |
| HAMLETJudge DPO learning rate | - | - | 5e-6 | - | 2 epochs |
| DPO beta (KL regularization) | $\beta$ | - | 0.1 | - | KL regularization coefficient |
| Max sequence length | - | tokens | 65,536 | - | Training |
| Batch size | - | - | 128 | - | Total batch size |
| Training hardware | - | - | 8x NVIDIA A800-SXM4-80GB | - | ZeRO-3, bfloat16 |
| Inference hardware | - | - | 8x NVIDIA H200 | - | vLLM, INT4 quantization for PAD |
| PAD INT4 quantization perf drop | - | % | 1.4 | - | vs FP16 baseline |
| Advancer stall threshold | - | turns | 30 | - | Max turns before deadlock declared |
| PAD latency | - | seconds | 0.36 | - | Average, near-instant |
| Evaluation dataset size | - | cases | 100 | - | 25 Chinese lit + 25 English lit + 50 custom |
| HAMLETJudge dataset size | - | instances | 9,450 | - | 3 dims x 3150 per dim |
| PAD dataset size | - | instances | 14,412 | - | Fast: 4200, Slow: 3304, Silence: 3908, Multi-tool: 3000 |
| Offline planning time | - | minutes | 5.8 | - | Average across 10 test cases |
| Online performance time | - | minutes | 11.6 | - | Average for one complete act |
| Total cold start time | - | minutes | 17.4 | - | Average end-to-end |

## Implementation Details

### Agent Architecture
- All underlying models except PAD share the same GPT-4o backbone (or user-configurable)
- PAD is a dedicated fine-tuned 8B model (for latency)
- Greedy sampling strategy used for reproducibility
- Framework supports both AI actors and human players assuming character roles

### Blueprint Structure
- Hierarchical: Topic -> Acts -> Scenes + Points -> Beats
- Props have absolute positions and descriptions
- Characters have static profiles (persona, relationships) and dynamic state (goals, memory)
- Backward planning ensures logical coherence by generating endpoints first

### Online Control Flow
1. Planner decomposes current point goal into beat chain
2. Each beat: actor selects via PAD (perceive context -> decide strategy -> generate speech/action)
3. Actor attempts beat -> Narrator adjudicates physical actions (success/failure + broadcast)
4. Transfer checks if point's flag condition is met -> advances if satisfied
5. Advancer monitors for stalls -> intervenes with instructions if stuck

### PAD Training Data
- 5 expert annotators with 1+ year professional experience in creative writing/drama
- Required 4/5 annotator agreement for inclusion
- Inter-annotator agreement: Krippendorff's Alpha 0.725 (HAMLETJudge), Fleiss' Kappa 0.624 (PAD)

### Real-Time Optimizations
- Parallel execution: Narrator and Planner process context while Actors generate
- Efficient inference: vLLM framework, INT4 quantization for PAD
- Streaming output: Minimizes Time to First Token (TTFT)

## Figures of Interest

- **Fig 1 (page 3):** Full HAMLET architecture overview showing offline planning workflow and online performance control system
- **Fig 2 (page 4):** Narrative blueprint structure and real-time performance example (Hamlet Act III, Scene II)
- **Fig 3 (page 5):** Real-time interaction and adjudication loop showing how actors, narrator, planner, transfer, and advancer interact
- **Fig 4 (page 6):** PAD module architecture showing external stimulus + internal state inputs and response strategy outputs
- **Fig 5 (page 7):** Distribution of 10 drama topic categories in evaluation dataset
- **Fig 6 (page 9):** Radar chart ablation study comparing raw GPT-4o, HAMLET without PAD, and full HAMLET
- **Fig 7 (page 10):** Reviewer ablation -- (a) blueprint quality and (b) downstream narrative quality improvement
- **Fig 8 (page 26):** Latency penalty visualization with model positions annotated

## Results Summary

### HAMLET Leaderboard (Table 1)
- Claude-4-sonnet-Thinking achieves highest overall score (79.45) among all models
- Among non-reasoning models, Claude-4-sonnet leads (78.30)
- Reasoning capability is more parameter-efficient than model scaling for drama tasks (Qwen3-32B-Thinking at 73.85 outperforms much larger Qwen3-235B at 71.21)
- PAD (8B model) achieves highest Final Score of 0.756 on response strategy selection (Table 3), outperforming GPT-4o (0.478) and GPT-4.1-mini (0.407)

### Ablation Results
- **PAD module**: Full HAMLET consistently outperforms HAMLET-without-PAD across all 10 topic categories; raw GPT-4o alone substantially lower
- **Reviewer**: Enables significant improvement in both offline blueprint quality and downstream online narrative quality
- **Advancer**: Removing it drops task completion from 100% to 68.1% and introduces 31.9% stall rate (infinite chit-chat loops, action hesitation)

### HAMLETJudge Correlation
- Average Pearson correlation with human evaluators: 0.791
- Outperforms GPT-4.1 (0.630), Claude-4-sonnet (0.762), and Gemini-2.5-pro (0.702)
- Strongest on Character Performance (0.792), weakest on Interaction Experience (0.773)

## Limitations

- Paper was withdrawn from ICLR 2026 review due to unresolved concerns regarding author order and potential conflicts of interest between affiliations (not technical limitations)
- The evaluation uses GPT-4o as the backbone for most agents -- performance is tied to the quality of the underlying LLM
- Latency-quality tradeoff: reasoning models perform better but are too slow for real-time interaction
- PAD module is specifically trained for drama scenarios; generalization to other interactive narrative contexts is not evaluated
- The evaluation dataset is limited to 100 cases across 10 genres; broader coverage may reveal genre-specific weaknesses
- Human-AI mixed performance scenarios are demonstrated but not systematically evaluated

## Testable Properties

- **Backward planning coherence**: Points generated in reverse order should maintain logical causal chains (each point's result should enable the flag of the next point)
- **PAD strategy distribution**: Response strategy should vary by dramatic context -- high-tension scenes should produce more FAST responses, strategic scenes more SLOW
- **Narrator adjudication consistency**: Actions involving non-existent props must always be rejected; actions involving existing props with valid verbs must always be accepted
- **Advancer necessity**: Without advancer, completion rate must be < 100% (empirically 68.1%)
- **Beat trajectory flexibility**: Multiple valid beat trajectories should connect the same pair of points (different paths, same narrative outcome)
- **Memory compression**: Context length should remain bounded regardless of drama length due to RAG-based memory distillation
- **Latency penalty monotonicity**: P(t) must be non-decreasing as t increases
- **PAD latency**: Fine-tuned 8B PAD must achieve lower latency than reasoning-capable models while maintaining competitive strategy selection accuracy

## Relevance to Project

HAMLET is highly relevant to metanovel's story generation goals in several ways:

1. **Multi-agent narrative planning architecture**: The four-agent offline planning pipeline (actor designer -> plot designer -> reviewer -> director) provides a concrete, tested architecture for collaborative story planning, directly comparable to and potentially combinable with frameworks from Bae_2024_CollectiveCritics and Huot_2025_AgentsRoomNarrativeGeneration.

2. **Backward planning technique**: The director's approach of generating end points first and constructing preceding points in reverse is a practical technique for ensuring plot coherence in long-form narrative generation.

3. **Hierarchical narrative structure**: The Topic -> Acts -> Scenes -> Points -> Beats decomposition provides a fine-grained, executable narrative structure that goes beyond the outline/chapter/paragraph hierarchies in DOME and EIPE-text.

4. **Environmental interaction and adjudication**: The narrator agent's role in validating physical interactions provides a model for maintaining world consistency in narrative generation with interactive elements.

5. **Evaluation methodology**: HAMLETJudge's three-dimensional evaluation (Character Performance, Narrative Quality, Interaction Experience) with proven human correlation adds to the evaluation toolkit alongside Yang_2024_StoryEvaluationSurvey's framework.

6. **Dual-process decision making for characters**: PAD's cognitive-theory-grounded approach to character decision-making (fast/slow/silence strategies) provides a concrete model for generating character behavior that feels psychologically realistic.

## Open Questions

- [ ] How well does the backward planning technique generalize to non-dramatic narrative forms (novels, short stories)?
- [ ] Can the PAD module be adapted to work with different narrative genres beyond drama?
- [ ] What is the quality ceiling when using open-source models throughout (rather than GPT-4o backbone)?
- [ ] How does the reviewer's iterative refinement compare quantitatively to CritiCS (Bae et al., 2024) critique cycles?
- [ ] Can the narrative blueprint structure be extended to multi-act, novel-length narratives?
- [ ] What is the maximum number of concurrent actors the system can handle before quality degrades?

## Related Work Worth Reading

- Wu et al. (2025b) - "Towards enhanced immersion and agency for LLM-based interactive drama" (ACL 2025) -- most directly comparable interactive drama work
- Wu et al. (2024) - "From role-play to drama-interaction: An LLM solution" (ACL Findings 2024) -- earlier LLM drama work
- Han et al. (2024) - "IBSEN: Director-actor agent collaboration for controllable and interactive drama script generation" (ACL 2024) -- director-actor agent collaboration
- Fan et al. (2018) - "Hierarchical neural story generation" (ACL 2018) -- foundational hierarchical generation
- Yao et al. (2019) - "Plan-and-write" (AAAI 2019) -- foundational plan-based story generation
- Wang et al. (2025) - "CoSER: Coordinating LLM-based persona simulation of established roles" -- persona simulation
- Venkatraman et al. (2024) - "Collabstory: Multi-LLM collaborative story generation" -- multi-LLM collaboration

## Collection Cross-References

### Already in Collection
- **Han_2024_IBSEN** - Director-actor multi-agent drama framework; HAMLET directly extends this pattern with more agents (reviewer, narrator, planner, transfer, advancer), adds the PAD cognitive module for actor decision-making, introduces environmental interaction adjudication, and provides a trained evaluation model (HAMLETJudge). HAMLET's offline+online decoupling and backward planning go beyond IBSEN's objective-driven director approach.
- **Huot_2025_AgentsRoomNarrativeGeneration** - Multi-agent framework with specialized agents and scratchpad; HAMLET's offline planning has similar agent decomposition (actor designer, plot designer, reviewer, director) but adds online real-time performance
- **Bae_2024_CollectiveCritics** - Multi-critic revision framework; HAMLET's reviewer serves a similar iterative quality improvement role during offline planning
- **Wang_2024_DOME** - Dynamic hierarchical outline with memory; HAMLET similarly uses hierarchical structure (acts/scenes/points) and memory (RAG-based) but focuses on interactive performance rather than text generation
- **Chen_2024_HoLLMwood** - Multi-agent screenwriting with Writer/Editor/Actor roles; HAMLET extends a similar multi-role decomposition but adds real-time performance and cognitive decision-making
- **Wang_2024_StoryVerse** - Abstract acts workflow mediating authorial intent with emergent simulation; HAMLET's points/flags mechanism is conceptually similar but more structured, and HAMLET adds the PAD module for character decision-making
- **Yang_2024_StoryEvaluationSurvey** - Evaluation survey; HAMLET introduces a new domain-specific trained evaluator (HAMLETJudge) with demonstrated correlation advantages over general-purpose LLM judges
- **Yi_2025_SCORE** - Narrative consistency tracking; HAMLET's narrator agent performs a similar adjudication role for physical world consistency during interactive performance

### New Leads (Not Yet in Collection)
- Wu et al. (2025b) - "Towards enhanced immersion and agency for LLM-based interactive drama" (ACL 2025) - most direct competitor, focuses on immersion and agency in interactive drama
- Venkatraman et al. (2024) - "Collabstory: Multi-LLM collaborative story generation" - multi-LLM collaboration for story generation
- Wang et al. (2025) - "CoSER: Coordinating LLM-based persona simulation" - persona simulation relevant to character consistency in story generation

### Supersedes or Recontextualizes
- **Han_2024_IBSEN**: HAMLET extends the director-actor collaboration pattern from IBSEN with additional control agents (planner, transfer, advancer), a trained cognitive decision module (PAD), environmental interaction adjudication, and a trained evaluation model. HAMLET's leaderboard and ablation studies provide more comprehensive validation. HAMLET does not invalidate IBSEN's approach but subsumes it as one component of a more complete framework.
