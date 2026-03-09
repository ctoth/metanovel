# Dramatis: A Computational Model of Suspense

**Authors:** Brian O'Neill, Mark Riedl
**Year:** 2014
**Venue:** Proceedings of the Twenty-Eighth AAAI Conference on Artificial Intelligence (AAAI-14)
**DOI/URL:** https://cdn.aaai.org/ojs/8836/8836-13-12364-1-2-20201228.pdf

## One-Sentence Summary
Formalizes suspense as inversely proportional to the perceived likelihood of success of the protagonist's best escape plan, using a spreading-activation memory model (MEI-P) and STRIPS-based planning to produce suspense curves that match human ratings.

## Problem Addressed
Prior computational approaches to suspense either required enumerating all possible plans (intractable) or assigned fixed dramatic values to events without considering narrative context. No system existed that could read a story representation and produce context-sensitive suspense ratings matching human judgments.

## Key Contributions
- Reformulation of Gerrig & Bernardo's psychological suspense model into a computationally tractable form: search for ONE best escape plan instead of enumerating all paths
- The MEI-P (Modified Event Indexing with Prediction) spreading activation memory model that tracks reader salience and provides context-sensitive operator costs
- Script-based negative outcome prediction that identifies when the protagonist faces danger
- Three evaluations across three story domains (Casino Royale, Rear Window, Harry Potter) showing Dramatis ordering matches human ordering of story suspensefulness

## Methodology

### Core Insight (Reformulation)
Original Gerrig & Bernardo model: suspense correlates with diminishing quantity/quality of paths through hero's problem space.

Dramatis reformulation:
> Given the belief that the protagonist can face a negative outcome, assume that outcome will occur and search for the single most likely plan in which the protagonist avoids that outcome.

This avoids three intractability problems:
1. Not all failed paths are due to story state (some are planning algorithm artifacts)
2. Humans don't regenerate the search space constantly -- only when expecting negative outcomes
3. Humans are resource-bounded and cannot generate the entire search space

### Architecture Components

**1. Story Input (Time-Slices)**
- Discretized symbolic-logic format
- Each time-slice = one action as an instantiated STRIPS operator
- Also contains: characters in scene, location, additional effects

**2. Script Library (Negative Outcome Prediction)**
- Directed graphs representing typical story situations
- Two arc types: temporal arcs (event sequences) and causal arcs (necessity relations with labeled conditions)
- Scripts match against observed time-slices to predict negative outcomes
- Alternative: villain's stated plans can substitute for scripts

**3. MEI-P Situation Model (Memory)**
- Spreading activation network
- Nodes: events, characters, locations, propositions, literals
- New edges weight = 1.0; pre-existing edges decay with distance from new event node
- Activation: all nodes start at 1.0, spread iteratively via edge weights until stable
- Predicted future events (from scripts) added with salience decreasing by distance from current event
- Higher activation = easier retrieval = perceived as more likely

**4. Escape Plan Generation**
- Convert active script into planning problem
- Initial state: current story world state
- Goal: negation of any condition on any causal arc between current state and negative outcome (i.e., break any causal chain leading to bad outcome)
- Solved with modified HSP (Heuristic Search Planner)
- HSP modification: peek at delete lists to handle negated goal propositions (ORed together)
- Operator cost = inversely correlated with MEI-P activation of operator's elements (operator itself, preconditions, effects, literals)
- Plan cost = sum of action costs = suspense level

**5. Tracking and Update**
- When subsequent time-slices match escape plan events: recalculate cost of remainder
- When events don't overlap: regenerate escape plan from scratch
- Suspense curve = plan cost over all time-slices; overall suspense = area under curve

## Key Equations

$$
\text{Suspense}(t) = \text{Cost}(\text{EscapePlan}(t))
$$

$$
\text{Cost}(\text{plan}) = \sum_{a \in \text{plan}} \text{Cost}(a)
$$

$$
\text{Cost}(a) \propto \frac{1}{\text{Activation}_{\text{MEI-P}}(a)}
$$

Where:
- $\text{Suspense}(t)$: suspense level at time-slice $t$
- $\text{EscapePlan}(t)$: the plan with lowest perceived cost that averts the negative outcome at time $t$
- $\text{Cost}(a)$: cost of action $a$, inversely proportional to MEI-P activation of $a$'s elements
- $\text{Activation}_{\text{MEI-P}}(a)$: combined activation of operator node, precondition/effect proposition nodes, and literal nodes in the MEI-P network

$$
\text{OverallSuspense} = \int \text{Suspense}(t) \, dt \quad \text{(area under curve)}
$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Initial edge weight | - | unitless | 1.0 | - | Weight for new edges in MEI-P |
| Initial node activation | - | unitless | 1.0 | - | Starting activation for all nodes before spreading |
| Edge decay | - | - | distance-based | - | Pre-existing edges decay by distance from new event node |
| Likert scale | - | ordinal | - | 1-7 | Human suspense rating scale |
| Sample size (Eval 3) | - | count | 1000 | - | Number of random curves sampled |

## Implementation Details

### Data Structures
- **Time-slice**: STRIPS operator + characters + location + additional effects
- **Script**: directed graph with temporal arcs and labeled causal arcs
- **MEI-P**: spreading activation network (nodes + weighted edges)
- **Escape plan**: sequence of STRIPS operators with associated costs

### Algorithm (per time-slice)
1. Read time-slice, update MEI-P network (add event node, connect to characters/location/props/effects)
2. Decay pre-existing edge weights by distance from new event
3. Spread activation until stable
4. Match time-slice against script library; track script pointer
5. Add predicted future events from script to MEI-P (with distance-based salience decay)
6. If negative outcome predicted:
   a. Extract goal states from causal arcs (negate conditions on paths to negative outcome)
   b. Select causal link leading to most easily retrieved escape plan
   c. Generate escape plan using modified HSP with MEI-P-based costs
   d. If previous escape plan exists and overlaps: recalculate remainder cost instead
7. Record plan cost as suspense value for this time-slice

### Planner Details
- Based on HSP (Bonet & Geffner 2001)
- Heuristic: relaxed planning problem (ignore delete lists) for cost estimation
- Modification: peek at delete lists to check if operators achieve negated goal propositions
- Not guaranteed optimal but converges on low-cost solutions
- Supports non-uniform operator costs (from MEI-P activation)

## Figures of Interest
- **Table 1 (page 5):** Evaluation results comparing reader preferences, reader ratings, Dramatis AUC, and ablated Dramatis AUC across three story pairs

## Results Summary

### Evaluation 1: Dramatis vs. Human Readers (N=32)
| Story | Reader Pref (Orig) | Reader Pref (Alt) | Orig Rating | Alt Rating | Dramatis AUC (Orig) | Dramatis AUC (Alt) |
|-------|-------------------|-------------------|-------------|------------|--------------------|--------------------|
| Casino Royale | 31 (p<0.001) | 1 | 5.59 (p<0.001) | 3.23 | 20526 | 7468 |
| Rear Window | 18 | 14 | 4.90 (p<0.05) | 4.73 | 4176 | 1170 |
| Harry Potter | 23 (p<0.05) | 9 | 4.83 (p<0.01) | 4.14 | 27428 | 16293 |

Dramatis correctly orders all three pairs (original > alternate).

### Evaluation 2: Without MEI-P
- Without MEI-P, operator costs are uniform; suspense = plan length
- Fails on Rear Window (identical curves for both versions)
- Confirms MEI-P is necessary for context-sensitive suspense measurement

### Evaluation 3: Random Goal Selection
- Random causal link selection with 1000 samples
- Casino Royale: 92.3% correct ordering
- Rear Window: 99.8% correct (but humans only weakly preferred original -- overshoot)
- Harry Potter: 62.9% correct
- Deterministic selection more reliable than random sampling

## Limitations
- Requires hand-authored STRIPS operators, scripts, and time-slice story representations -- not applicable to natural language input directly
- Only tested on short scenes (not full stories/novels)
- Scripts must be pre-defined for each story domain
- Crowdsourced scripts/operators to avoid experimenter bias, but methodology not detailed in paper
- No comparison to other computational suspense models beyond Suspenser (Cheong 2007)
- MEI-P spreading activation parameters not fully specified (convergence criteria, decay function)
- Only 32 human participants in evaluation

## Testable Properties
- **Ordering invariant:** If story A is designed to be more suspenseful than story B (same plot, solutions removed/introduced earlier in B), Dramatis AUC(A) > Dramatis AUC(B)
- **MEI-P necessity:** Without MEI-P (uniform costs), at least one story pair ordering will fail to match human judgments
- **Cost monotonicity:** Higher MEI-P activation for an operator's elements must produce lower operator cost
- **Escape plan cost = suspense:** The cost of the generated escape plan at each time-slice equals the suspense value at that point
- **Script activation:** A script with more recently observed matching events must be preferred over one with older matches
- **Plan tracking:** If subsequent events match the escape plan, the system must recalculate remainder cost rather than regenerate

## Relevance to Project
Directly applicable to story generation systems as a suspense evaluation metric. A generator could:
1. Produce a candidate story outline
2. Convert to time-slice representation
3. Run Dramatis to get a suspense curve
4. Compare against target suspense arc (e.g., Reagan et al. 2016 emotional arcs)
5. Iteratively revise outline to match target

The core insight -- suspense is inversely proportional to best escape plan cost -- can be approximated with LLMs: prompt an LLM to generate escape plans for the protagonist at each plot point, rate their feasibility, and use feasibility as an inverse suspense proxy. This avoids the STRIPS formalism requirement.

Connects directly to:
- Xie_2024_SuspensefulStoriesPlanning (iterative suspense generation via failure-foreshadowing)
- Reagan_2016_EmotionalArcsStories (target arc shapes)
- Pei_2024_SWAG (action discriminator for narrative steering)
- Wen_2025_EmotionalArcGameLevelGeneration (emotional arc as structural constraint)

## Open Questions
- [ ] Can the escape-plan-cost model be approximated with LLM-based "how would the protagonist escape?" prompting?
- [ ] How does this interact with information revelation timing (Xie 2024)?
- [ ] Does the model account for suspense from uncertainty about WHICH negative outcome will occur (vs. whether any will)?
- [ ] What is the relationship between plan cost and Reagan et al.'s emotional valence arcs?

## Collection Cross-References

### Already in Collection
- **Xie_2024_SuspensefulStoriesPlanning** — directly operationalizes Dramatis's suspense theory using LLM prompting; Xie's "declining probability of avoiding undesirable outcomes" is the LLM-approximated version of Dramatis's planning-based formalization
- **Riedl_2016_ComputationalNarrativeIntelligence** — cites Dramatis as an example of affective response prediction in computational narrative intelligence

### New Leads (Not Yet in Collection)
- Gerrig & Bernardo (1994) — "Readers as Problem-Solvers in the Experience of Suspense" — the psychological model Dramatis reformulates; foundational for understanding suspense as search space traversal
- Cheong (2007) — "A Computational Model of Narrative Generation for Suspense" (Suspenser) — prior computational suspense model using ratio of failed/successful plans
- O'Neill (2013) — PhD thesis with full operators, scripts, time-slice representations, and crowdsourcing methodology

### Conceptual Links (not citation-based)
- **Szilas_2013_ComputationalDramaticTension** — both formalize narrative affect computationally, but from different angles: Dramatis models suspense via escape plan cost, Szilas models dramatic tension via paradox space trajectories between contradictory goals. Both share the insight that affect arises from story structure rather than being an assigned property of individual events.
- **CardonaRivera_2012_Indexter** — both implement variants of Zwaan's Event Indexing situation model; Indexter uses EISM with five binary dimensions for event salience, Dramatis extends to MEI-P with spreading activation and prediction. Complementary implementations of the same cognitive theory.
- **Reagan_2016_EmotionalArcsStories** — Dramatis's suspense curves are analogous to Reagan's emotional arcs but measure a specific affect (suspense) rather than overall sentiment valence. A story generation system could target both simultaneously: Reagan arcs for overall emotional shape, Dramatis curves for suspense intensity.
- **Pei_2024_SWAG** — SWAG's action discriminator selects narrative actions including "add suspense"; Dramatis provides the formal definition of what suspense IS that could ground such selections in theory rather than preference learning.
- **Wen_2025_EmotionalArcGameLevelGeneration** — uses emotional arcs as structural constraints for game narratives; Dramatis's suspense curves could serve as an additional constraint layer specifically targeting tension/suspense.
- **Zhu_2023_E2EStoryPlotGenerator** — trains aspect-specific reward models including one for suspense; Dramatis's formalization could provide a theory-grounded alternative to learned suspense rewards.

### Cited By (in Collection)
- **Xie_2024_SuspensefulStoriesPlanning** — cites Dramatis as the core theoretical foundation for its suspense generation method
- **Riedl_2016_ComputationalNarrativeIntelligence** — cites Dramatis in the context of affective response prediction

## Related Work Worth Reading
- Gerrig, R. J. & Bernardo, A. B. 1994. "Readers as Problem-Solvers in the Experience of Suspense." Poetics 22:459-472. (The psychological model Dramatis reformulates)
- Cheong, Y. 2007. "A Computational Model of Narrative Generation for Suspense." PhD diss., NCSU. (Prior computational suspense model -- generates all possible plans, ratio of failed to successful)
- O'Neill, B. 2013. "A Computational Model of Suspense for the Augmentation of Intelligent Story Generation." PhD diss., Georgia Tech. (Full thesis with all operators, scripts, and story representations)
- Zwaan et al. 1995. "The Construction of Situation Models in Narrative Comprehension." Psychological Science 6:292-297. (Event Indexing model that MEI-P extends)
