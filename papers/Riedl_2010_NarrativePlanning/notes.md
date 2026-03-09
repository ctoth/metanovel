# Narrative Planning: Balancing Plot and Character

**Authors:** Mark O. Riedl, R. Michael Young
**Year:** 2010
**Venue:** Journal of Artificial Intelligence Research (JAIR), Volume 39, pages 217-267
**DOI/URL:** https://jair.org/index.php/jair/article/view/10626

## One-Sentence Summary
IPOCL (Intent-driven Partial Order Causal Link) is a narrative planning algorithm that generates story event sequences satisfying both logical causal progression of plot AND character believability by ensuring every character action is motivated by identifiable character goals and intentions, using a refinement search over partial-order plans.

## The Core Problem: Plot vs Character

Standard AI planners find action sequences that achieve a goal state — but they don't care WHY characters do things. This produces "valid" but unbelievable stories.

**The princess example (page 222):**
- Standard planner solution: (1) Princess kills king. (2) Princess locks herself in tower. → Goal achieved, but WHY?
- Better: (1) King proposes to princess. (2) Princess refuses. (3) King locks princess in tower. (4) Knight kills king. → Each action has motivation.

The key insight: **characters must appear to be intentional agents** — the audience must be able to infer goals and motivations for every character action. A plan that achieves the author's goals but contains inexplicable character behavior breaks suspension of disbelief.

## Two Approaches to Narrative Generation

| Approach | Strengths | Weaknesses |
|----------|-----------|------------|
| **Simulation-based** (e.g., Generative Agents) | Good character believability (characters act on local goals) | Prone to local maxima; no globally coherent plot |
| **Deliberative** (e.g., traditional planners) | Good causal plot coherence (reasons about entire narrative) | Characters lack motivations; actions feel arbitrary |

IPOCL is deliberative but adds character intentionality, getting benefits of both.

## IPOCL Algorithm

### Foundation: POCL (Partial Order Causal Link) Planning

A POCL plan is a tuple ⟨S, B, O, L⟩:
- **S** = set of plan steps (character actions)
- **B** = binding constraints (variable assignments)
- **O** = temporal ordering constraints (s₁ < s₂)
- **L** = causal links ⟨s₁, e, p, s₂⟩ meaning step s₁ establishes condition p needed by step s₂

The planner iteratively fixes **flaws**:
- **Open condition flaw**: a precondition not yet satisfied by any causal link
- **Causal threat**: a step that could undo a condition established by a causal link

### IPOCL Extension: Intent Flaws

IPOCL adds a new type of flaw: **intentionality flaws**. For every character action in the plan, IPOCL checks whether the audience can infer WHY that character performed the action.

**Frame of commitment**: For each step performed by a character, there must be a goal that the character is pursuing and a plan structure showing how the action contributes to that goal. This is formalized as:

- Each character action needs an associated **character goal** (what the character wants)
- Each goal needs a **motivation** (why the character adopted this goal — either inherent to the character, or triggered by story events)
- Each action must be part of a **plan frame** showing how it logically contributes to the goal

### The Algorithm Steps

1. Select a flaw (open condition, causal threat, or intentionality flaw)
2. For open conditions and threats: standard POCL resolution
3. For intentionality flaws:
   - Non-deterministically attribute a goal to the character
   - Generate an event sequence (sub-plan) showing how the action achieves the goal
   - Ensure the goal itself is motivated (either inherent or caused by prior events)
   - This may introduce new steps, which may introduce new intentionality flaws → recursive

### Key Formal Definitions

**Character believability** = the perception by the audience that character actions do not negatively impact suspension of disbelief. Characters must be perceived as *intentional agents*.

**Perceived intentionality** = the audience can observe that characters have goals and act to achieve them.

**Frame of commitment** = structure showing: character C has goal G, and action A is part of C's plan to achieve G, and G is motivated by either C's nature or prior story events.

## Evaluation

### Method
- Story domain based loosely on Aladdin
- Characters: Aladdin, King Jafar, Princess Jasmine, dragon, genie
- Initial state: locations, objects, characters, relationships
- Outcome goal: Jasmine and Jafar are married, genie is dead
- Compared POCL-generated plans vs IPOCL-generated plans
- Evaluated using QUEST model (Graesser et al., 1991) for measuring audience comprehension of character intentions

### Results
- IPOCL plans support significantly better audience comprehension of character intentions than standard POCL plans
- The improvement is directly attributable to the intent-driven planning enhancements
- IPOCL produces longer plans (more events) because it adds motivating actions
- The added events are NOT padding — they are the character development and motivation that make the story believable

### Example IPOCL Trace (Aladdin domain, page 262)
```
plan 0:   goal: married-to(jafar, jasmine)
plan 9:   add marry(jafar, jasmine, castle) → needs intends(jafar, married-to(jafar, jasmine))
plan 105: add fall-in-love(jafar, jasmine, castle) → solves jafar's motivation
plan 122: add love-spell(genie, jasmine, jafar) → needs intends(jasmine, married-to(jasmine, jafar))
plan 141: add command(jafar, genie, lamp, loves(jasmine, jafar)) → needs intends(genie, loves(jasmine, jafar))
plan 591: add give(aladdin, jafar, lamp, castle) → needs intends(aladdin, has(jafar, lamp))
plan 4675: add order(jafar, aladdin, castle, has(jafar, lamp)) → needs loyal-to(aladdin, jafar)
plan 21597: add pillage(aladdin, dragon, lamp, mountain) → needs alive(aladdin)
```
Each step backward adds the motivation chain: why does Jafar want to marry Jasmine? (fell in love). Why does Jasmine agree? (love spell). Why does genie cast spell? (commanded by Jafar who has lamp). Why does Jafar have lamp? (Aladdin gave it). Why did Aladdin give it? (ordered by Jafar, Aladdin is loyal)...

## Limitations
1. **Cannot model character failure**: Planners find plans where goals succeed. But stories often require characters to fail — tragedy, comedy, growth arcs. IPOCL cannot produce a story where a character tries and fails.
2. **All characters succeed at their goals**: Conflict between characters results in serial goal achievement, not genuine opposition.
3. **No audience model**: The algorithm assumes a "hypothetical audience" but doesn't model what the audience knows or expects.
4. **Computational cost**: The search space is much larger than standard POCL because of the added intentionality constraints.
5. **Domain-dependent**: Requires hand-authored action operators with preconditions and effects.

## Relevance to Metanovel

### The Central Tension This Paper Formalizes
This paper formally defines the exact tension that matters most for novel generation: **plot coherence vs character believability**. Every story generation system in our collection grapples with this:

- **DOC/DOME** (outline-driven): Strong on plot coherence, weak on character believability — characters do what the outline says, not what they would naturally do
- **Generative Agents** (simulation): Strong on character believability, weak on plot coherence — characters do what makes sense for them, but the overall story may go nowhere
- **IPOCL**: Attempts both simultaneously through formal planning

### Transferable Principles

1. **Every character action needs a motivation chain**: This is checkable. For any action in a generated chapter, the system should be able to trace: Character C does action A because C has goal G because of prior event E. If this chain is broken, the action feels arbitrary.

2. **Intentionality as a quality metric**: A consistency checker could verify that character actions are motivated by their established goals and personality. This maps to FACTTRACK's pre/post-fact tracking — but for character motivations specifically.

3. **The simulation vs deliberation spectrum**: The metanovel framework should support BOTH approaches and their hybrid:
   - Outline-first (deliberative): Plan the plot, then make characters fit → needs motivation repair (IPOCL's contribution)
   - Character-first (simulation): Simulate characters, see what emerges → needs plot steering (SWAG's contribution)
   - Hybrid: Plan rough plot, simulate character reactions within that structure, adjust plot based on what characters would actually do

4. **Motivation chains as a data structure**: Character goals, their motivations, and the plan frames connecting actions to goals could be tracked as a structured artifact — similar to DOME's temporal knowledge graph but focused on character intentionality.

## Open Questions
- [ ] How would IPOCL's formal motivation tracking translate to LLM-based generation where actions aren't formal operators?
- [ ] Can character motivation chains be generated/checked by LLMs without full formal planning?
- [ ] How to handle the character-failure limitation — characters who try and fail are essential to drama
- [ ] Could a lightweight "motivation audit" agent check generated chapters for unmotivated character actions?

## Collection Cross-References

### Already in Collection
- [[Meehan_1977_TALESPIN]] — cited as foundational; TALE-SPIN is the first story generator, purely character-simulation approach that IPOCL bridges with plot-first approaches
- [[Riedl_2016_ComputationalNarrativeIntelligence]] — by same first author; broader survey covering narrative planning approaches including IPOCL
- [[Young_2013_PlansNarrativeGeneration]] — by co-author Young; directly related work on plan-based narrative generation
- [[CardonaRivera_2012_Indexter]] — builds on IPOCL plan representations to compute event salience
- [[Siler_2022_OpenWorldNarrativeGeneration]] — cites IPOCL in narrative planning context

### New Leads (Not Yet in Collection)
- Mateas and Stern (2003) — Facade: interactive drama system using simulation + drama manager hybrid
- Penberthy and Weld (1992) — UCPOP: partial order causal link planning foundation
- Turner (1994) — MINSTREL/The Creative Process: case-based story generation

### Cited By (in Collection)
- [[CardonaRivera_2012_Indexter]] — builds directly on IPOCL plans
- [[Gervas_2013_ProppMorphologyGrammar]] — references as planning-based approach
- [[Riedl_2016_ComputationalNarrativeIntelligence]] — same author's later survey
- [[Wang_2024_ASPStoryGeneration]] — references as narrative planning baseline
- [[Wang_2024_DOME]] — cites as foundational narrative planning work
- [[Wang_2024_StoryVerse]] — references for narrative planning
- [[Xie_2024_SuspensefulStoriesPlanning]] — references planning approach
- [[Yao_2019_PlanAndWrite]] — cites as prior planning-based generation
- [[Young_2013_PlansNarrativeGeneration]] — directly extends this work
- [[Yun_2026_CodifiedForeshadowingPayoff]] — references for narrative planning

### Conceptual Links (not citation-based)
**Character motivation and consistency:**
- [[Lyu_2024_FACTTRACK]] — FACTTRACK's pre-fact/post-fact tracking is analogous to IPOCL's precondition/effect operators, but IPOCL additionally tracks character *motivations* for actions — a dimension FACTTRACK doesn't capture
- [[Zhao_2024_DetectiveNarrativeRelationships]] — Zhao's character relationship extraction (including secret and inferred relationships) relates to IPOCL's frame of commitment structure tracking character goals and beliefs

**Deliberative vs emergent narrative:**
- [[Park_2023_GenerativeAgents]] — generative agents represent the pure character-simulation end of the spectrum that IPOCL's hybrid deliberative-simulation approach bridges; IPOCL's motivation chains could be the missing planning layer for generative agent story coherence
- [[Pei_2024_SWAG]] — SWAG's action discriminator for steering story direction is a modern analog of IPOCL's plot-character mediation, using learned rather than formal planning
