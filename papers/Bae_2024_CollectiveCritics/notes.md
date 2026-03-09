# Collective Critics for Creative Story Generation

**Authors:** Minwook Bae, Hyounghun Kim
**Year:** 2024
**Venue:** EMNLP 2024
**DOI/URL:** https://arxiv.org/abs/2410.02428
**Code:** https://github.com/EMNLP-2024-CritiCS/Collective-Critics-for-Creative-Story-Generation

## One-Sentence Summary

CritiCS is a two-stage framework (plan refinement + text refinement) that uses multiple LLM critics with diverse personas and a leader to iteratively revise story plans and prose, significantly improving creativity and expressiveness while maintaining narrative coherence.

## Problem Addressed

Existing long-form story generation frameworks (e.g., DOC) focus on narrative coherence but neglect creativity in story planning and expressiveness in the generated text, resulting in stories that lack the originality and vivid language needed to captivate readers.

## Key Contributions

- **CritiCS framework** with two stages: CrPlan (plan refinement via collective critique on originality criteria) and CrText (text refinement via collective critique on expressiveness criteria).
- Extensive human evaluation (300 pairwise comparisons) showing CritiCS significantly outperforms DOC on creativity, interestingness, and coherence metrics.
- Ablation studies demonstrating the importance of each design choice: diverse criteria, leader role, persona assignment, and number of revision rounds.
- Support for interactive human-machine collaboration where humans can participate as any role (critic or leader) in the revision process.

## Methodology

### Overview

CritiCS operates in two stages, each employing a collective critique-and-revise loop:

1. **CrPlan (Plan Refinement Stage):** Refines story plans for creativity/originality.
2. **CrText (Text Refinement Stage):** Refines generated story text for expressiveness.

### CrPlan Stage (Algorithm 1)

- **Input:** A story plan T generated from a premise, iteration count I, number of critics L (default 3).
- **Process per round:**
  1. Three critics each evaluate the plan using **different creativity criteria** (one per critic):
     - *Original theme and background setting* - novelty of the story world
     - *Unusual story structure* - non-linear, flashback, or unconventional narrative structures
     - *Unusual ending* - surprising or twist endings
  2. Each critic is assigned a **persona** (e.g., Psychologist, Author) relevant to the story's theme, providing domain-specific feedback.
  3. A **leader** (embodied as literature editor/creative writing expert) evaluates all three critiques, ranks them, and selects the best one.
  4. The selected critique is used to **refine the plan**.
  5. The refined plan is appended to a list; after all rounds, an **evaluator** selects the best plan balancing creativity with coherence.
- **Default rounds:** 3 (more rounds increase inventiveness but can hurt coherence).

### CrText Stage (Algorithm 2)

- **Input:** Long story text generated from CrPlan output, number of critics L (default 2).
- **Process per round:**
  1. Two critics evaluate individual sentences using **two expressiveness criteria**:
     - *Image* - degree of vivid mental imagery evoked (visual, sensory, emotional)
     - *Voice* - uniqueness of writing style, distinctive language
  2. No personas are used (criteria provide sufficient grounding).
  3. A **leader** selects the best critique suggestion for each sentence.
  4. The selected suggestions are applied to refine the text.
  5. Different sentences are revised each round.
- **No evaluator** in this stage (since different sentences are revised each round, not whole-plan alternatives).

### Key Design Principles

- **Collective critique > single critic:** Multiple perspectives from diverse criteria produce richer revisions.
- **Leader as gatekeeper:** Prevents contradictory or contextually inappropriate revisions.
- **Personas for relevance:** Domain-specific personas produce more detailed, story-relevant critiques.
- **Evaluator for plan selection:** Balances the creativity-coherence trade-off across rounds.

## Key Equations

**Algorithm 1 (CrPlan):**
```
for i = 0, 1, ..., I:
    c_o, c_s, c_e <- L(T_i)          # critics evaluate with criteria and persona
    C_s <- Leader(c_o, c_s, c_e)      # leader selects best critique
    T_i <- Refine(T_p, C_s)           # refine plan with selected critique
    story_list.append(T_i)
return Evaluator(story_list)           # select best plan
```

**Algorithm 2 (CrText):**
```
c_I, c_V <- L(T_i)                    # critics evaluate with Image and Voice criteria
C_s <- Leader(c_I, c_V)               # leader selects best critique
T_i <- Refine(T_p, C_s)               # refine text
```

## Parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| CrPlan critics | 3 | One per creativity criterion |
| CrText critics | 2 | One per expressiveness criterion |
| CrPlan criteria | Original themes, Unusual structure, Unusual ending | From Mozaffari (2013) creativity rubric |
| CrText criteria | Image, Voice | From Mozaffari (2013) creativity rubric |
| Revision rounds (both stages) | 3 | Optimal trade-off; more rounds hurt coherence |
| LLM backbone | ChatGPT (gpt-3.5-turbo) | For main experiments; GPT-4 for ablations |
| Story plan source | DOC pipeline (Yang et al., 2023) | 300 premises used |
| Story length | Several thousand words | Long-form generation |

## Implementation Details

- Built on top of the **DOC** (Design an Outline then Complete) pipeline for initial plan and story generation.
- Personas are generated dynamically based on the story's themes and content (e.g., a story about trauma gets a Psychologist critic).
- The leader is always embodied as a **literature editor or creative writing expert**.
- Criteria are derived from **Mozaffari (2013)** creativity assessment rubrics.
- The evaluator in CrPlan uses coherence as the selection criterion to counterbalance the creativity push from critics.
- Code available at: https://github.com/EMNLP-2024-CritiCS/Collective-Critics-for-Creative-Story-Generation
- A web implementation exists for the human-machine interactive writing system (screenshots in Appendix E).

## Results Summary

### CrPlan (Plan Evaluation, Table 3)
- CrPlan vs DOC (300 pairwise comparisons, 3 annotators):
  - **Interesting:** 85.00 vs 57.56 (CrPlan wins)
  - **Coherent:** 77.89 vs 67.33 (CrPlan wins)
  - **Creative:** 84.33 vs 57.33 (CrPlan wins)
  - **Relevant:** 96.00 vs 95.11 (comparable)
- All results statistically significant (p < 0.05).

### CrText (Text Evaluation, Table 4)
- CrText vs DOC (300 pairwise comparisons):
  - **Interesting:** 80.00 vs 69.89 (CrText wins)
  - **Coherence:** 71.89 vs 69.11 (slight CrText edge)
  - **Consistency:** 80.00 vs 76.89 (CrText wins)
  - **Creative:** 89.33 vs 70.67 (CrText wins significantly)

### Ablation Findings
- **Diverse criteria >> single criterion:** Three-criteria critiques produce richer plans (e.g., flashback structures + thematic depth + unusual endings).
- **Leader is critical:** Without leader, critiques can be contradictory or contextually inappropriate; leader maintains narrative coherence.
- **Personas matter:** Persona-driven critics score ~59%/49%/56% win rate vs ~37%/42%/38% for non-persona critics (Interesting/Coherence/Creative).
- **Round trade-off:** Creativity peaks around round 3-5 but coherence degrades after round 2-3. The evaluator is essential for selecting the best round.

### Human-Machine Interactive Writing (Table 8)
- 100% of stories were edited (changed due to critique).
- 83.33% of refined stories were accepted by human leaders.
- Kappa for acceptance: 0.3681 (fair agreement).

## Limitations

- Effectiveness is tied to the capabilities of the underlying LLM; critique quality depends on model ability.
- Currently uses the DOC pipeline, which constrains output format; the framework is designed to be pipeline-agnostic.
- Optimally configured for English; adapting to other languages requires comprehensive prompt revision.
- Creativity criteria are limited to those from Mozaffari (2013), though the framework supports integration of other criteria.

## Relevance to Metanovel

This paper is highly relevant to metanovel's multi-agent story generation architecture:

- **Multi-agent critique pattern:** The critics + leader + evaluator architecture maps directly onto a multi-agent system where specialized agents review and refine narrative artifacts.
- **Iterative refinement of plans:** CrPlan demonstrates that story outlines benefit significantly from multiple rounds of critique-driven revision -- directly applicable to metanovel's planning phase.
- **Creativity criteria as controllable dimensions:** The framework shows how specific creativity criteria (structure, themes, endings) can be used to steer revision in desired directions. Metanovel could define its own criteria taxonomy.
- **Persona-driven specialization:** Assigning domain-expert personas to critics produces more relevant, detailed feedback. This validates the approach of giving agents specialized roles/expertise.
- **Text expressiveness refinement:** CrText shows that sentence-level revision for Image and Voice can meaningfully improve prose quality without breaking coherence.
- **Human-in-the-loop:** The framework's support for human participation at any role (critic or leader) is a useful model for interactive story generation tools.
- **Trade-off management:** The creativity-coherence trade-off and the evaluator's role in managing it is a key design insight for any iterative refinement system.

## Open Questions

- [ ] How does CritiCS scale with longer stories (novel-length)? The paper tests "several thousand words."
- [ ] What is the actual token/cost overhead of the multi-round critique process?
- [ ] How would the framework perform with more powerful models (GPT-4, Claude) as the base generator?
- [ ] Can the criteria be dynamically adapted during generation rather than fixed upfront?
- [ ] How does the evaluator's coherence-focused selection interact with different genre expectations?
- [ ] Could the CrText stage operate on paragraph or scene level rather than sentence level for efficiency?

## Related Work Worth Reading

- **Yang et al., 2023** - DOC: Design an Outline then Complete (the baseline pipeline CritiCS builds on)
- **Fan et al., 2018** - Hierarchical neural story generation
- **Kong et al., 2021** - Writing style refinement for stories
- **Mozaffari, 2013** - Assessment in creative writing (source of the creativity criteria)
- **Chen et al., 2024a** - Reconcile: Round-table conference for consensus among diverse LLMs
- **Du et al., 2023** - Improving factuality and reasoning through multiagent debate
- **Wang et al., 2023b** - Story plan structure improvement
- **Huang et al., 2023b** - Creative long-range narrative generation

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** - cited as You et al., 2023 (EIPE-text: Evaluation-guided iterative plan extraction for long-form narrative text generation). Directly comparable iterative plan refinement approach.
- **Wang_2024_DOME** - not directly cited, but related work on dynamic outline-based long-form story generation with memory enhancement.
- **Yang_2024_StoryEvaluationSurvey** - not directly cited, but the evaluation criteria and human evaluation methodology in Bae et al. align with topics covered in this survey.

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — the baseline pipeline CritiCS builds on; DOC's hierarchical three-level outline tree with character tracking and FUDGE-based control provides the generation foundation that CritiCS improves via multi-critic revision
- [[Yao_2019_PlanAndWrite]] — foundational plan-then-write approach; establishes the paradigm that DOC extends and CritiCS builds upon
- [[Zhou_2023_RecurrentGPT]] — interactive long-form generation with recurrent memory; alternative approach to long-form story generation without the outline-based planning CritiCS uses

### New Leads (Not Yet in Collection)
- **Fan et al., 2018** - "Hierarchical neural story generation" - foundational hierarchical approach to story generation.
- **Mozaffari, 2013** - "An analytical rubric for assessing creativity in creative writing" - source of CritiCS creativity criteria; relevant for operationalizing writing quality dimensions.
- **Du et al., 2023** - "Improving factuality and reasoning in language models through multiagent debate" - multi-agent debate pattern adapted by CritiCS for creative writing.
- **Chen et al., 2024a (Reconcile)** - "Round-table conference improves reasoning via consensus among diverse LLMs" - related multi-agent consensus approach.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — CritiCS's multi-agent critique-and-revise architecture with diverse persona-assigned critics directly implements Paton's empirically documented "field of experts" — the publishers, editors, agents, and critics who actively shape creative output through feedback rather than passively judging finished work. The iterative refinement cycles in CritiCS mirror the feedback loops Paton documents between Australian fiction writers and their editors/publishers.
