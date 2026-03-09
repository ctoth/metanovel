# A Cognitive Writing Perspective for Constrained Long-Form Text Generation

**Authors:** Kaiyang Wan, Honglin Mu, Rui Hao, Haoran Luo, Tianle Gu, Xiuying Chen
**Year:** 2025
**Venue:** arXiv preprint (arXiv:2502.12568v3)
**DOI/URL:** https://arxiv.org/abs/2502.12568

## One-Sentence Summary

CogWriter is a training-free multi-agent framework that decomposes constrained long-form text generation into hierarchical planning, parallel generation, and iterative monitoring/reviewing stages inspired by Cognitive Writing Theory (Flower, 1981), achieving 22% higher instruction completion accuracy than GPT-4o on the LongGenBench-16K benchmark using Qwen-2.5-14B.

## Problem Addressed

Current LLMs treat long-form text generation as a single-pass end-to-end task, lacking three capabilities that human writers use: (1) hierarchical planning to decompose complex tasks, (2) reviewing to evaluate and revise generated content, and (3) continuous monitoring to assess progress against objectives. This causes failures in generating long (10,000+ word) texts that adhere to complex, structured constraints (e.g., "design a 100-floor skyscraper with specific floor assignments" or "write a year of weekly diary entries").

## Key Contributions

- A cognitive science-grounded framework (CogWriter) that maps Flower's (1981) Cognitive Writing Theory processes (planning, translating, reviewing, monitoring) onto LLM agent roles
- A Planning Agent that performs hierarchical task decomposition with iterative plan revision via monitoring and reviewing feedback loops
- Multiple parallel Generation Agents that each handle a sub-plan, with local plan adjustment and length-controlled revision
- Training-free: works as a prompting/orchestration framework on top of any LLM without fine-tuning
- Demonstrates that even small open-source models (Qwen-2.5-14B) can outperform GPT-4o on constrained long-form generation when equipped with cognitive writing processes

## Methodology

CogWriter implements two main modules coordinated by external monitoring functions:

### Planning Agent (Section 4.2)
1. Receives task instruction T (the full prompt with constraints)
2. Generates initial structured plan P_initial as a set of unit plans {P_initial_1, ..., P_initial_n}
3. Monitoring mechanism checks the plan and signals the reviewing mechanism
4. Reviewing mechanism performs two checks: (a) does plan satisfy task constraints T? (b) are there syntax/structural errors?
5. If issues found, triggers iterative plan revision:
   - P_revised <- PlanRevise(p_revise, P_initial)
   - P <- FormatRevise(P_revised)

### Generation Agents (Section 4.3)
1. Each agent receives one unit plan P_i from the finalized plan P
2. Local plan adjustment: P'_i <- PlanAdjust(p_adjust_i, P_i) -- reviews local plan against residual information from T
3. Content generation: D_initial_i <- Generate(p_write, P'_i)
4. Length revision: D_i <- LengthRevise(p_length, D_initial_i) -- adjusts to target word count L
5. All generation agents run in parallel
6. Final text D is the union of all D_i segments

### Monitoring Functions
- **Format monitoring**: Checks structural formatting of plans and outputs
- **Length monitoring**: Tracks word counts against targets and triggers revision
- These are external functions (not LLM calls) that provide feedback signals

## Key Equations

$$P_{\text{revised}} \leftarrow \text{PlanRevise}(p_{\text{revise}}, P_{\text{initial}})$$
(Eq. 1) Where $p_{\text{revise}}$ includes revision prompt with task instructions T.

$$\mathcal{P} \leftarrow \text{FormatRevise}(P_{\text{revised}})$$
(Eq. 2) Format correction of the revised plan.

$$P'_i \leftarrow \text{PlanAdjust}(p_{\text{adjust}_i}, P_i)$$
(Eq. 3) Where $p_{\text{adjust}_i}$ is the specialized prompt for reviewing local plan $P_i$ against residual information from T.

$$D_{\text{initial}_i} \leftarrow \text{Generate}(p_{\text{write}}, P'_i)$$
(Eq. 4) Where $p_{\text{write}}$ is the prompt for generating content following the adjusted plan.

$$D_i \leftarrow \text{LengthRevise}(p_{\text{length}}, D_{\text{initial}_i})$$
(Eq. 5) Where $p_{\text{length}}$ adjusts content to target length L by expanding or compressing.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Task instruction | T | text | - | - | Full prompt with all constraints |
| Number of unit plans | n | count | varies | - | Determined by task decomposition |
| Target content length | L | words | varies | 150-200 per unit | Task-dependent; ~150 words for spatial tasks, ~200 for temporal |
| Minimum total word count | - | words | 12,700 | - | LongGenBench-16K threshold |
| Total target words | - | words | ~10,000-15,000 | - | Varies by scenario (10,400 to 15,000) |

## Implementation Details

### Problem Formalization (Section 3)
- Task instruction T is a sequence of tokens T = {T_1, ..., T_m}
- Each token T_j represents a coherent unit of text that must satisfy a set of instructions
- Instructions classified into 3 types:
  1. **Single Instructions (SI)**: Specify a single constraint for a specific unit (e.g., "Floor 51 for gym use")
  2. **Range Instructions (RI)**: Specify constraint for a contiguous range (e.g., "Floors 65-69 for hotel use")
  3. **Periodic Instructions (PI)**: Specify repeating constraint at regular intervals (e.g., "a studio every 5 floors")
- The plan P is hierarchical, comprising unit plans P = {P_1, ..., P_n}
- Each unit plan has fields like floor_id, purpose, etc., output as structured JSON

### Architecture (Algorithm 1)
```
function PLANNINGAGENT(p_*):
    P_initial <- GenerateInitialPlan(p_plan)
    P_revised <- PlanRevise(p_revise, P_initial)
    P <- FormatRevise(P_revised)
    return P

function GENERATIONAGENTS(p_*, P):
    D <- empty document collection
    for each P_i in P do:
        P'_i <- PlanAdjust(p_adjust_i, P_i)
        D_initial_i <- Generate(p_write, P'_i)
        D_i <- LengthRevise(p_length, D_initial_i)
    D <- D_1 U D_2 U ... U D_n
    return D
```

### Key Design Decisions
- Generation agents run in parallel (each handles independent sub-plan)
- Plan format is structured JSON for parseability
- Monitoring is external (programmatic), not LLM-based -- reduces cost and latency
- Reviewing is LLM-based (evaluates semantic alignment with constraints)
- Length control is a separate explicit step, not implicit in generation

### Benchmark: LongGenBench-16K
- 4 scenarios: Diary Writing, Menu Design, Skyscraper Design, Urban Planning
- 400 total test instances (100 per scenario)
- 3 instruction types per scenario (SI, RI, PI)
- Temporal tasks (Diary, Menu): ~200 words/entry, 52 entries = 10,400 words
- Spatial tasks (Skyscraper, Urban): ~150 words/unit, 100 units = 15,000 words
- Metrics: Completion Rate, Acc. Once, Acc. Range, Acc. Periodic, Avg. Acc., Word Count

## Figures of Interest

- **Fig 1 (page 2):** Comparison of human cognitive writing processes (planning/translating/reviewing/monitoring loop) vs. single LLM text generation paradigm (single-pass, no planning, no reviewing, close-loop translating lacking monitor)
- **Fig 2 (page 4):** Full CogWriter framework architecture showing Planning Agent with plan revision loop and parallel Generation Agents with local review and length revision
- **Fig 3 (page 8):** Box plots showing CogWriter achieves much tighter word count distributions around target compared to base models (LLaMA, Qwen)
- **Fig 4 (page 8):** Bar chart showing instruction type performance -- SI easiest, RI moderate, PI hardest for all methods
- **Fig 5 (page 13):** Length control performance across different models and task types
- **Fig 6 (page 13):** Inference time comparison -- CogWriter is ~50% faster than baseline due to parallel generation agents

## Results Summary

### Main Results (Table 1)
- CogWriter with GPT-4o-mini backbone: Comp. Rate 1.00, Avg. Acc. 0.55, 12,484 words
- CogWriter with Qwen-2.5-14B: Comp. Rate 0.79, Avg. Acc. 0.61, 10,091 words
- CogWriter with Llama-3.3-70B: Comp. Rate 1.00, Avg. Acc. 0.70, 12,051 words
- CogWriter with GPT-4o: Comp. Rate 0.91, Avg. Acc. 0.74, 11,618 words
- Key finding: CogWriter + Qwen-2.5-14B surpasses GPT-4o by 22% in instruction completion accuracy (Avg. Acc. 0.61 vs GPT-4o base 0.47)

### Ablation Study (Table 2, GPT-4o-mini backbone)
- Full CogWriter: Avg. Acc. 0.55
- w/o PlanRevise: Avg. Acc. drops to 0.50 (plan revision is crucial)
- w/o PlanAdjust: Avg. Acc. drops to 0.45 (local plan adjustment most impactful)
- w/o LengthReview: Avg. Acc. drops to 0.54 (length control less impactful on accuracy but needed for word count compliance)

### Instruction Type Difficulty
- Single Instructions (SI): highest accuracy across all methods
- Range Instructions (RI): moderate difficulty
- Periodic Instructions (PI): lowest accuracy -- tracking repetitions across intervals is hardest

### Inference Efficiency
- ~50% faster generation than single-pass baseline due to parallel generation agents
- But consumes ~2.8x more output tokens and ~10x more total tokens than baseline
- Can be deployed on lightweight models (Qwen-2.5-14B) for local deployment

## Limitations

- **Computational cost**: Multiple rounds of planning, generation, and reviewing require significantly more tokens than single-pass generation (~10x total tokens)
- **Model dependency**: Framework effectiveness depends on backbone model's internal capabilities; weaker models (Llama-3.1-8B-Instruct) struggle to generate coherent plans even with CogWriter
- **Uniform model**: Current implementation uses the same LLM for all cognitive stages (planning, generation, reviewing); specialized models per stage could improve performance
- **Periodic instructions remain hard**: PI accuracy is lowest across all models; tracking regular intervals over long texts is an unsolved challenge

## Testable Properties

- **Completion rate monotonicity**: CogWriter should achieve completion rate >= base model completion rate for any given backbone
- **Word count convergence**: After LengthRevise, output word count for each segment D_i should be closer to target L than D_initial_i
- **Plan structure validity**: Output of PlanningAgent must be parseable JSON with required fields (varies by task)
- **Segment independence**: Each D_i should be generable independently given only P'_i (no cross-segment dependencies at generation time)
- **Instruction type ordering**: For any model+method combination, Acc(SI) >= Acc(RI) >= Acc(PI) should hold (observed consistently in all experiments)
- **Ablation ordering**: Full CogWriter Avg. Acc. > any single-component-removed variant

## Relevance to Project

This paper is directly relevant to metanovel's approach to long-form story generation. The cognitive writing theory framework (planning -> translating -> reviewing -> monitoring) provides a principled decomposition for multi-agent narrative generation systems. Specifically:

1. **Hierarchical planning with revision** maps directly to story outline generation and refinement
2. **Parallel generation agents** could be adapted for parallel chapter/scene generation from an outline
3. **Monitoring and reviewing as separate mechanisms** (programmatic monitoring + LLM-based reviewing) is a practical architecture pattern for maintaining coherence
4. **Training-free framework** means the architecture can be applied to any backbone model
5. **The failure of periodic instructions** suggests that maintaining recurring narrative elements (themes, motifs, character arcs) across long texts remains a key challenge

The constraint types (single, range, periodic) map loosely to narrative requirements: single = specific scene requirements, range = arc-level constraints, periodic = recurring elements like character appearances or thematic callbacks.

## Open Questions

- [ ] How does CogWriter handle interdependencies between generation segments? The paper assumes segments are largely independent, but story chapters have causal dependencies
- [ ] What happens when the plan revision loop doesn't converge? Is there a maximum iteration count?
- [ ] Could the monitoring functions be extended to check narrative coherence (not just format and length)?
- [ ] How would the framework handle creative/open-ended constraints vs. the rigid structural constraints tested in LongGenBench?
- [ ] What is the optimal granularity of plan decomposition for narrative tasks?

## Related Work Worth Reading

- Wu et al., 2024a. "LongGenBench: Benchmarking long-form generation in long context LLMs." ICLR. (The benchmark used for evaluation)
- Yang et al., 2023. "DOC: Improving long story coherence with detailed outline control." Proc. of ACL. (Hierarchical outline control for stories)
- Yang et al., 2022. "Re3: Generating longer stories with recursive reprompting and revision." Proc. of EMNLP. (Recursive story generation)
- Flower, L. 1981. "A cognitive process theory of writing." Composition and Communication. (The theoretical foundation)
- Wang et al., 2024c. "Generating long-form story using dynamic hierarchical outlining with memory-enhancement." arXiv:2412.13575. (DOME -- dynamic outlining for stories)
- Huot et al., 2024. Agents' Room approach for task decomposition in narrative writing. (Multi-agent narrative generation)
- Bae and Kim, 2024. "Collective critics for creative story generation." Proc. of EMNLP. (Multi-agent critique for stories)

## Collection Cross-References

### Already in Collection
- **Huot_2025_AgentsRoomNarrativeGeneration** - cited as demonstrating "the value of task decomposition in narrative writing"; CogWriter shares the multi-agent decomposition philosophy but focuses on constrained generation rather than creative fiction
- **Bae_2024_CollectiveCritics** - cited in passing; both use multi-agent LLM architectures but CritiCS focuses on creative quality while CogWriter focuses on instruction compliance
- **Wang_2024_DOME** - cited as Wang et al., 2024c for "dynamic hierarchical outlining with memory-enhancement"; both use hierarchical planning but DOME is story-specific while CogWriter is general constrained generation
- **Yang_2024_StoryEvaluationSurvey** - not directly cited but the evaluation approach (instruction accuracy, completion rate) relates to story evaluation methodology

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — detailed outline control for story coherence; DOC's hierarchical three-level outline tree is the story-specific version of CogWriter's plan-based generation, with DOC using FUDGE-based control while CogWriter uses cognitive writing theory agents
- [[Yang_2022_Re3]] — recursive reprompting and revision for longer stories; Re3's plan-draft-rewrite-edit pipeline is an early version of the iterative architecture CogWriter formalizes through cognitive writing theory

### New Leads (Not Yet in Collection)
- Wu et al., 2024a. "LongGenBench" (ICLR) - the benchmark for constrained long-form generation; could be useful for evaluating story generation systems
- Flower, 1981. "A cognitive process theory of writing" - foundational cognitive science theory; useful for understanding the theoretical basis of writing agent architectures
- Salemi et al., 2025a. "Expert: Effective and explainable evaluation of personalized long-form text generation" - evaluation framework for long-form text

### Supersedes or Recontextualizes
- None. CogWriter addresses a different problem domain (constrained factual generation) than the story-generation papers in the collection, though the architectural patterns (planning + generation + review agents) are transferable.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — Paton's empirical five-phase writing process (idea generation, research, development, drafting, editing) documented from 40 professional fiction writers provides real-world validation for CogWriter's Cognitive Writing Theory decomposition (planning, translating, reviewing, monitoring). Both converge on the same core insight: writing is iterative and non-linear, with monitoring/reviewing happening throughout rather than only at the end. Paton's finding that 40% of writers don't use outlines yet still pre-plan supports CogWriter's plan revision and local plan adjustment components as essential rather than optional.
