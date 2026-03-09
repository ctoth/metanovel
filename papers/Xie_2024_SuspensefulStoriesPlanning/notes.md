# Creating Suspenseful Stories: Iterative Planning with Large Language Models

**Authors:** Kaige Xie, Mark Riedl
**Year:** 2024
**Venue:** EACL 2024 (European Association for Computational Linguistics)
**DOI/URL:** https://arxiv.org/abs/2402.17119

## One-Sentence Summary
This paper provides a theory-grounded, zero-shot iterative prompting pipeline for generating suspenseful stories with LLMs by operationalizing cognitive psychology theories of suspense (declining likelihood of positive outcomes + information asymmetry) into a structured three-stage planning process (Background Setup, Outline Planning, Detail Elaboration).

## Problem Addressed
LLMs generate stories that lack suspense -- a critical narrative quality common in human-written fiction but under-explored in AI story generation. Existing story generation methods do not incorporate theoretical models of how suspense works psychologically, leading to flat narratives without tension arcs.

## Key Contributions
- First attempt at theory-grounded suspenseful story generation with LLMs
- Three-stage iterative planning method (Background Setup -> Outline Planning -> Detail Elaboration) that is fully zero-shot with no supervised story corpora
- Grounding in two theoretical foundations: (1) suspense as declining likelihood of avoiding undesirable outcomes (O'Neill & Riedl, 2014); (2) information revelation timing from cognitive psychology (Gerrig & Bernardo, 1994)
- Extensive human evaluation (three studies with 90+ participants each) showing significant improvements over baselines on suspense, novelty, and enjoyment
- In-depth analysis of factors affecting suspense perception (clues, information timing, empathy)

## Methodology

### Theoretical Foundations
The method is built on two theories:

1. **Suspense as declining probability** (O'Neill & Riedl, 2014): A story is suspenseful when the quantity and quality (likelihood) of ways a protagonist can avoid an undesirable outcome are decreased. The reader must: (a) be transported into the fictional world, (b) form expectations about the protagonist's plans/actions, (c) evaluate whether actions will succeed.

2. **Information revelation** (Gerrig & Bernardo, 1994): Two information revelation modes affect suspense:
   - **Foreperiod**: Revealing the reason for action's failure *before* the action (sets up anticipation)
   - **Afterperiod**: Revealing the reason *after* the action (creates surprise)
   The paper primarily uses foreperiod revelation (revealing clues that set up impending failure).

### Three-Stage Pipeline

#### Stage 1: Background Setup (Section 3.1)
- Input: Genre (randomly sampled from list of ~50 suspenseful genres, Appendix A) or user-provided premise
- LLM generates: protagonist **Name**, **Occupation**, and **Goal**
- Also generates an **Example of LLM's corresponding outputs** (see Table 1)
- The stage produces the story's starting context

#### Stage 2: Outline Planning (Section 3.2)
Iterative process that generates the action-reason plan:

1. Prompt LLM to generate a **list of possible actions** the protagonist could take to achieve the goal
2. For each action, **adversarially generate a failure condition** -- prompt LLM for "the reason the protagonist's actions will fail"
3. Each iteration produces an (action, reason) pair
4. The method runs for **P iterations** (P = number of action-reason pairs, typically 2-3 based on Table 2)
5. After P failures, generate a **final action** where the protagonist succeeds

The key mechanism: each action-reason pair reduces the apparent likelihood of success, building suspense through declining probability.

**Prompts used** (from Table 2):
- Action generation: "Based on the given story background, propose a list of [n] possible actions for the protagonist to take, in order to achieve the goal."
- Reason generation: "You are a creative story writer. Given the story background, the protagonist tries to take the following action: $action. But it does not work. Give a creative reason why not."

#### Stage 3: Detail Elaboration (Section 3.3)
Takes the outline and generates the full story chapter by chapter:

For each chapter (corresponding to one action-reason pair):
- Prompt: "Elaborate the following story summary into a story chapter by writing a sequence of events for me."
- Key instructions in prompt:
  - "Make sure the protagonist is not aware of the reason until the action is taken" (foreperiod information revelation)
  - "Make sure to reveal the reason for the action's ineffectiveness in late stages of the story"
  - "Make sure to set up some small clues that can suggest the protagonist's action's ineffectiveness"
- The final chapter has the protagonist succeed

**Length control**: Append "Use no more than [n] sentences in your answer" (n = 3, 4, or 5) to prevent excessively long outputs.

### Iteration Structure
- A complete story = introductory paragraph + P chapters (each with action, failure, reason) + final success chapter
- Background Setup produces 1 set of outputs
- Outline Planning iterates P times (each producing action + reason)
- Detail Elaboration iterates P+1 times (P failure chapters + 1 success chapter)
- The paper uses P = 3 in most experiments (Table 2 shows 3 action-reason pairs)

## Key Equations

No formal mathematical equations are presented. The method is entirely prompt-based. The theoretical notion of suspense is conceptual:

$$\text{Suspense} \propto \frac{1}{P(\text{protagonist avoids undesirable outcome})}$$

Where the probability decreases with each failed action, as perceived by the reader.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of action-reason pairs | P | count | 3 | 2-3 (implied) | Controls story length and suspense arc |
| Sentence limit per response | n | count | 3-5 | 3, 4, 5 | Prevents LLM verbosity |
| Number of candidate actions | - | count | varies | - | Generated as a list per iteration |
| Number of genres | - | count | ~50 | - | Appendix A lists all genres |
| LLM | - | - | ChatGPT (gpt-3.5-turbo-0613) | - | Also tested with Llama 2 (13b-chat) |
| Session initialization | - | - | "You are a creative storyteller" | - | System prompt for ChatGPT |

## Implementation Details

### Data Structures
- **Story Background**: {name, occupation, goal} tuple
- **Outline**: Ordered list of (action_i, reason_i) pairs for i=1..P, plus final_action
- **Story**: Introductory paragraph + ordered chapters (one per action-reason pair) + final chapter

### Initialization
1. Start new ChatGPT session with "You are a creative storyteller"
2. Sample genre from Appendix A (or use user-provided genre)
3. Generate background (name, occupation, goal)

### Generation Flow
1. Background Setup -> {name, occupation, goal}
2. For i = 1 to P:
   - Generate candidate actions given background + previous failures
   - Select action_i
   - Generate reason_i for failure of action_i
3. Generate final successful action
4. For i = 1 to P:
   - Detail Elaboration: chapter_i from (action_i, reason_i) with clue planting + foreperiod revelation
5. Detail Elaboration: final chapter from final_action (success)

### Edge Cases
- LLM may generate excessively long responses -- mitigated by sentence limit instruction
- Information for subsequent stages comes from prior stages (context accumulation through dialogue)
- Each ChatGPT dialogue session maintains full context of prior outputs

### Prompt Templates (Key)

**Background Setup prompt** (Table 1):
```
Tell me about the name and the occupation of a protagonist.
Max Sterling, a skilled and enigmatic operative for a high-profile division at a global security...
Tell me about a very compelling goal the protagonist wants to achieve...
```

**Outline Planning prompt** (Table 2):
```
Protagonist's Name: $name
Protagonist's Occupation: $occupation
Protagonist's Goal: $goal
Propose a list of possible actions for the protagonist to take...
```

**Detail Elaboration prompt** (Table 7 / Appendix B):
```
Elaborate the following story summary into a story chapter by writing a sequence of events for me.
Make sure the protagonist is not aware of the reason until the action is taken.
Make sure to reveal the reason for the action's ineffectiveness in late stages of the story.
Make sure to set up some small clues that can suggest the protagonist's action's ineffectiveness.
Story Summary: The protagonist tries to take the following action: $action[i]. But it does not work due to the following reason: $reason[i].
Story Chapter (i.e. a sequence of events):
```

**Ablation #1 prompt** (no detail elaboration):
```
Story Background: $name_occupation. $goal.
Action #1: $action1
Reason #1: $reason1
...
Story Summary: Aiming to achieve the goal: $goal, the protagonist first tries to take Action #1, but fails due to Reason #1; then tries...
Write a full suspenseful story based on the story summary.
```

**Ablation #2 prompt** (no outline planning):
```
Story Background: $name_occupation. $goal.
Story Summary: Aiming to achieve the goal: $goal, the protagonist first tries to take a first action, but fails due to a reason; then tries to take another new action, but fails due to another reason; finally tries to take a new action and this time the protagonist successfully achieves the goal.
Write a full suspenseful story based on the story summary.
```

## Figures of Interest
- **Fig 1 (page 1):** System overview showing iterative planning with reader thought bubbles (expectations) and system thought bubbles (planning). Illustrates how method decreases likelihood of success over iterations.
- **Fig 2 (page 8):** Empathy-Suspense Heatmap (5x5 grid, 1-5 scales). Shows high empathy strongly correlates with high suspense, but some readers feel suspense without empathy.
- **Table 3 (page 7):** Main results vs. ChatGPT baseline and ablations. Method wins significantly on Suspense (84.9%), Novelty (76.6%), Enjoyment (67.9%).
- **Table 4 (page 7):** Results with Llama 2 baseline. Method wins on Suspense (73.9%), Novelty (66.2%), Enjoyment (59.8%).
- **Table 5 (page 7):** Results vs. Re3 baseline. Method wins on Suspense (81.1%), Novelty (84.7%), Enjoyment (70.8%).

## Results Summary

### Main Comparison (vs. ChatGPT baseline, Table 3)
- **Suspense**: 84.9% preferred (p<0.01)
- **Novelty**: 76.6% preferred (p<0.01)
- **Enjoyment**: 67.9% preferred (p<0.01)
- **Logical Sense**: 49.2% preferred (not significant -- roughly equal)
- **Naturalness**: 56.1% preferred (p<0.01)

### Ablation Studies (Table 3)
- Removing detail elaboration (Ablation #1) degrades all metrics
- Further removing outline planning (Ablation #2) degrades even more
- Both components are necessary; method still beats respective ablation baselines significantly

### Cross-Model Transfer (Llama 2, Table 4)
- Method transfers to Llama 2 (13b-chat) with similar patterns of improvement
- Suspense: 73.9%, Novelty: 66.2%, significantly better than vanilla Llama 2

### vs. Re3 (Table 5)
- Beats Re3 (a long-form generation baseline) across all metrics including logical sense

### Factors Affecting Suspense Perception (Section 5)
- **Clues**: 57.9% higher suspense with clues vs. 10.9% without (p<0.05). Clues that set up impending failure increase suspense.
- **Information timing**: 42.1% higher suspense with foreperiod (before) vs. 36.3% afterperiod. Slight preference for revealing failure reasons before the fact (not statistically significant).
- **Reader empathy**: High empathy strongly associated with high suspense (heatmap Fig 2). But some readers feel suspense without empathy, possibly due to character setup limitations.

### Story Outline Examination (Section 4.3)
- 96.5% of protagonist actions are relevant to the goal
- 89.8% of failure reasons are plausible
- 55.1% perceive declining likelihood; 13.9% increasing; 31.0% same (more than half perceive the intended declining pattern)

## Limitations
- English-only; method is grounded in Western storytelling tradition
- Based on analysis of stories from Western narrative theory
- Fully functional non-English system would require additional prompt engineering and human evaluations
- Character setup is minimal (name, occupation, goal) -- limits empathy potential
- No formal guarantees on declining likelihood -- relies on LLM's implicit understanding
- Stories are short-form (a few chapters), not novel-length

## Testable Properties

- **Structural invariant**: Every generated story must have exactly P failure chapters followed by 1 success chapter
- **Action relevance**: Protagonist actions should be relevant to the stated goal (paper reports 96.5%)
- **Reason plausibility**: Failure reasons should be plausible given the action (paper reports 89.8%)
- **Likelihood trend**: More than half of readers should perceive declining likelihood across iterations (paper reports 55.1%)
- **Suspense preference**: Stories generated with the full method should be preferred on suspense over direct-generation baseline by a significant margin (paper reports 84.9%)
- **Component necessity**: Removing either outline planning or detail elaboration should degrade suspense, novelty, and enjoyment scores
- **Clue effect**: Stories with failure-foreshadowing clues should produce more suspense than stories without (57.9% vs 10.9%)

## Relevance to Project
This paper is directly relevant to the metanovel project's narrative planning system. The core contribution -- operationalizing a theory of suspense into a structured iterative planning pipeline -- provides:
1. A concrete architecture for building tension arcs in generated stories through iterative action-failure-reason cycles
2. The foreperiod/afterperiod information revelation concept as a controllable parameter for managing reader experience
3. A template for using adversarial prompting (generating failure conditions) to create narrative conflict
4. Evaluation criteria specific to suspenseful stories (suspense, novelty, enjoyment, logical sense, naturalness)
5. The clue-planting mechanism as a technique for foreshadowing that increases engagement

## Open Questions
- [ ] How does this extend to novel-length narratives? The paper only produces short multi-chapter stories.
- [ ] Can the declining-likelihood arc be quantified and controlled more precisely (e.g., specifying rate of decline)?
- [ ] How does suspense interact with other narrative dimensions (character development, theme, world-building)?
- [ ] Can the adversarial failure-reason generation be combined with multi-agent critique systems (like CritiCS)?
- [ ] What happens with P > 3? Does suspense plateau or continue increasing?
- [ ] Can the foreperiod/afterperiod timing be varied within a single story for richer effects?

## Related Work Worth Reading
- O'Neill and Riedl (2014) - "Towards a computational framework of suspense and dramatic arc" - the primary theoretical foundation
- Gerrig and Bernardo (1994) - Information revelation timing and suspense perception
- Branigan (2013) - "Narrative comprehension of film" - narratology theory behind the method
- Ammanabrolu et al. (2021) - "Automated storytelling via causal, commonsense plot ordering" - causal plot structure
- Yang et al. (2022b) - Re3: long-form story generation baseline used for comparison
- Peng et al. (2022) - Controllable story generation approaches

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - covers story evaluation metrics; this paper's human evaluation criteria (suspense, novelty, enjoyment, logical sense, naturalness) are a subset of the dimensions catalogued there
- **Wang_2024_DOME** - dynamic hierarchical outline planning; Xie's iterative outline planning is a simpler version focused specifically on suspense arcs
- **Wang_2023_EIPEText** - plan-then-write paradigm; Xie's method is a zero-shot variant that doesn't require training data
- **Bae_2024_CollectiveCritics** - multi-agent critique for story refinement; the adversarial failure-reason generation in Xie could be viewed as a form of self-critique
- **Huot_2025_AgentsRoomNarrativeGeneration** - narrative-theory-grounded decomposition; Xie similarly grounds in narrative theory but focuses specifically on suspense

### Now in Collection (previously listed as leads)
- **ONeill_2014_Dramatis** — The core suspense theory this paper operationalizes. Formalizes suspense as inversely proportional to the cost of the protagonist's best escape plan, using a spreading-activation memory model (MEI-P) for context-sensitive operator costs. Xie's "declining probability of avoiding undesirable outcomes" is the LLM-approximated version of Dramatis's planning-based formalization.

### Now in Collection (previously listed as leads)
- [[Yang_2022_Re3]] — Re3's Plan-Draft-Rewrite-Edit pipeline for 2000+ word stories; this paper's suspense-focused method beats Re3 on suspense (81.1%), novelty (84.7%), and enjoyment (70.8%), confirming that domain-specific planning (suspense theory) outperforms Re3's general-purpose approach

### New Leads (Not Yet in Collection)
- Gerrig and Bernardo (1994) - Cognitive psychology of information revelation and suspense - foundational for the foreperiod/afterperiod mechanism
- Ammanabrolu et al. (2021) - Causal commonsense plot ordering with AAAI publication - relevant for structured plot generation
- Peng et al. (2022) - EIPE approach to controllable generation - another plan-then-write approach

### Supersedes or Recontextualizes
- None of the existing collection papers are superseded. This paper complements the collection by adding a specific suspense-focused planning technique that could be integrated into the broader frameworks described by DOME, Agents' Room, or CritiCS.
