# A Narratological Approach for Narrative Discourse: Implementation and Evaluation of the System based on Genette and Jauss

**Authors:** Taisuke Akimoto, Takashi Ogata
**Year:** 2012
**Venue:** Proceedings of the Annual Meeting of the Cognitive Science Society, Vol. 34, pp. 1272-1277
**URL:** https://escholarship.org/uc/item/9xx344rq

## One-Sentence Summary
This paper computationally formalizes Genette's narrative discourse theory as 13 tree-transformation techniques controlled by 10 discourse parameters, with Jauss's reception theory providing a narrator-narratee feedback loop that drives iterative discourse generation cycles.

## Problem Addressed
Previous narrative generation systems (TALE-SPIN, BRUTUS) focused on story generation but not discourse -- how to organize and present a story's events. The authors formalize the distinction between story (what happens) and discourse (how it is told), implementing Genette's categories as computable transformations and Jauss's reception theory as a control mechanism, which had never been done computationally.

## Key Contributions
- Computational formalization of Genette's discourse theory as 13 tree-transformation techniques using 5 procedural primitives (deletion, copy, conjunction, substitution, creation)
- 10 discourse parameters (supplement, complexity, suspense, length, hiding, descriptiveness, repetition, diffuseness, implication, temporal-independency) that control technique selection
- A narrator-narratee interaction cycle based on Jauss's reception theory that drives iterative discourse generation
- Correlation analysis across all 59,049 parameter combinations showing parameter-to-output correspondence
- Demonstration that two distinct literary theories (Genette structuralism + Jauss reception) can be organically integrated into one computational mechanism

## Methodology
The system operates on tree structures. A story is a tree where leaf nodes are events (case frames: verb concept + 8 cases like agent, object) and internal nodes are relations (cause-effect, serial). Discourse is a transformed tree with 7 additional relation types. The narrator-narratee cycle iterates through 5 steps: select techniques, apply techniques, evaluate reception, rewrite expectations, adjust parameters.

## Key Data Structures

### Story Tree
- Leaf nodes: events as case frames (1 verb concept + 8 case types including agent, object)
- Internal nodes: relations (cause-effect, serial)

### Discourse Tree
- Same tree form as story, but transformed
- 7 discourse-only relation types: "recall", "present-backward", "prophecy", "present-feature", "episode", "description", "repetition_discourse"

## 13 Discourse Techniques (Table 1)

### Tense Category (temporal reordering)
1. **External analepsis**: Insert past events from outside story's time range
2. **Complementary analepsis_ellipsis**: Insert past events that were omitted from their original position
3. **Complementary analepsis_paralipsis**: Insert past events that were partially omitted
4. **Repetitive analepsis**: Narrate past events again
5. **External prolepsis**: Insert future events from outside story's time range
6. **Complementary prolepsis_ellipsis**: Insert future events, omitting them from original position
7. **Complementary prolepsis_paralipsis**: Insert future events, partially omitting from original position
8. **Repetitive prolepsis**: Insert future events that will also appear at original position
9. **Achronie**: Insert events with unidentified temporal relation to story time

### Duration Category
10. **Pause**: Stop temporal progress by inserting descriptions
11. **Implicit ellipsis**: Skip one part of story

### Frequency Category
12. **Repeating**: Narrate same events twice

### Mood Category
13. **Paralipsis**: Narrate less information than original event sequence

## 5 Procedural Primitives
All 13 techniques are defined using combinations of:
- **Deletion**: Remove a node
- **Copy**: Duplicate a node
- **Conjunction**: Join nodes under a new parent
- **Substitution**: Replace a node
- **Creation**: Create a new node

## 10 Discourse Parameters

| Name | Symbol | Values | Description |
|------|--------|--------|-------------|
| Supplement | p1 | 1-3 | Amount of supplementary material added |
| Complexity | p2 | 1-3 | Structural complexity of discourse |
| Suspense | p3 | 1-3 | Degree of suspense created |
| Length | p4 | 1-3 | Total length of discourse |
| Hiding | p5 | 1-3 | Information withheld from reader |
| Descriptiveness | p6 | 1-3 | Amount of descriptive pauses |
| Repetition | p7 | 1-3 | Amount of repeated narration |
| Diffuseness | p8 | 1-3 | Spread/scatter of narrative |
| Implication | p9 | 1-3 | Degree of implied content |
| Temporal-independency | p10 | 1-3 | Degree of temporal disorder |

Each parameter takes values 1 (small), 2 (medium), 3 (large).

## Control Mechanism (5-Step Cycle)

### Step 1: Selection of Techniques
- Narrator selects techniques based on generative parameters and selection rules
- Rules map parameter values to techniques, e.g.: [If "supplement" is 1 then nothing, 2 then "external analepsis", 3 then "external analepsis" & "external prolepsis"]
- When same technique selected by multiple rules, take the highest count

### Step 2: Application of Techniques
- Apply all selected techniques to tree structure
- Priority ordering prevents interference (removal techniques like "implicit ellipsis" have higher priority than additive techniques like "pause")
- Heuristic constraints on position (e.g., internal nodes with >7 leaves cannot be targets of "implicit ellipsis")

### Step 3: Evaluation of Reception
- Narratee calculates degree of satisfaction for each expectation parameter
- Higher satisfaction when strongly desired parameters are satisfied
- Narratee indicates parameter with lowest satisfaction (tie-breaking by subscript number)

### Step 4: Rewriting Expectation
- Narratee updates number of sufficiency and degree of desire
- Satisfaction follows a rise-then-fall pattern controlled by saturation point n_p
- Smaller n_p = narratee gets tired more easily
- Deviated parameter values are also renewed

### Step 5: Adjusting Generative Parameters
- Narrator adjusts one parameter based on narratee's indication
- "Deviation": when narratee gets tired, randomly change parameter value to something different (1-3, excluding current)

## Key Parameters for Control Mechanism

| Name | Type | Description |
|------|------|-------------|
| n_p | Integer >= 1 | Saturation point for satisfaction (smaller = faster boredom) |
| Number of generation cycles | Integer >= 1 | How many iterations to run |
| Generative parameters | 10 values (1-3 each) | Narrator's generation goals |
| Expectation parameters | 10 values (1-3 each) | Narratee's expectations |
| Degree of desire | Numeric >= 0 | Strength of each expectation |
| Number of sufficiency | Integer >= 0 | Times parameter was satisfied |

## Correlation Coefficients (Table 4)

Strong diagonal correlations (parameter maps well to its measured value):
- Temporal-independency: **0.88**
- Implication: **0.81**
- Supplement: **0.76**
- Hiding: **0.69**
- Descriptiveness: **0.61**

Weak diagonal correlations (technique reorganization needed):
- Complexity: 0.41
- Repetition: 0.40
- Length: 0.39
- Suspense: 0.35
- Diffuseness: 0.34

Notable cross-correlations:
- Length is influenced by Descriptiveness (0.45)
- Hiding negatively correlates with Length (-0.28) and Diffuseness (-0.37)
- Implication is influenced by Supplement (0.38) and Complexity (0.40)

## Implementation Details
- Implemented in Common Lisp
- ~60 defined functions
- Story and discourse represented as lists
- Supplemental data pre-provided for external analepsis, external prolepsis, achronie, and pause techniques
- Outputs: discourse tree (list form) + Japanese natural language text (via simple NLG program)
- Input stories can come from a separate story generation module using Propp-based story grammar

## Figures of Interest
- **Fig 1 (page 3):** Transformation process of "complementary analepsis_ellipsis" showing copy, conjunction, deletion steps
- **Fig 2 (page 3):** Overview of 5-step control mechanism with narrator/narratee interaction
- **Fig 3 (page 4):** Satisfaction curve showing rise-then-fall pattern controlled by n_p
- **Fig 4 (page 5):** Measured values (length, supplement, complexity, hiding) changing through 500 generation cycles for n_p=20 vs n_p=200

## Results Summary
- Generated 59,049 discourse variants (all 3^10 parameter combinations) from a single input story
- 100 generations from same parameters produced "length" measured values ranging 6-11, confirming bounded stochastic diversity
- 10,000 cycles with n_p=20 produced frequent macro-level parameter shifts; n_p=200 produced infrequent shifts
- From 20,000 generated discourses, 18,765 unique measured-value patterns emerged
- Maximum measured "length" value of 149 achieved through intentional parameter manipulation

## Limitations
- Does not comprehensively cover all Genette categories (mood and voice are incomplete)
- Measured values are structural features (node counts, ordering), not cognitive/perceptual effects on readers
- Narratee mechanism does not examine generated discourse content, only parameter match
- Satisfaction rise-and-fall pattern is fixed/predetermined
- Technique interference can cause logical errors in discourse structure (partially addressed by priority rules and heuristic constraints)
- Only individual narrator/narratee models implemented (not collective)

## Testable Properties
- All 13 discourse techniques must preserve semantic content of the story (events are reordered/omitted/added, but story meaning is conserved)
- Removal techniques must have higher application priority than additive techniques
- Internal nodes with >7 leaves must not be targets of implicit ellipsis
- Satisfaction degree must rise then fall as number of sufficiency increases, with turning point at n_p
- Changing generative parameters must produce measurably different discourse structures
- Each parameter's measured value should have highest correlation with its own parameter (diagonal dominance in correlation matrix)
- Discourse tree must contain only the 7 discourse-specific relations plus original story relations

## Relevance to Project
This paper provides the most systematic computational formalization of Genette's narrative discourse theory in the collection. The 13 discourse techniques, defined as tree transformations using 5 primitives, offer a directly implementable taxonomy for converting a story plan (what happens) into a discourse plan (how it is told). The 10 discourse parameters provide a controllable interface for specifying desired narrative effects (suspense, hiding, complexity, etc.). The narrator-narratee feedback loop is an early example of the multi-agent critique-and-revise pattern seen in modern systems (CritiCS, HoLLMwood), but grounded in literary theory rather than ad-hoc design. For the metanovel project, this paper's value is primarily as a formalization reference: the technique taxonomy and parameter space can inform how a discourse planning agent decides to reorder, omit, repeat, or supplement story events when transforming an outline into presentable narrative.

## Open Questions
- [ ] How to extend the 13 techniques to cover Genette's full taxonomy including distance, perspective/focalization, and voice categories
- [ ] Whether the structural measured values (node counts) correlate with actual reader perception of suspense, complexity, etc.
- [ ] How to handle technique interference more robustly than heuristic priority rules
- [ ] Whether the narrator-narratee cycle could be replaced by or combined with LLM-based critique-and-revise loops
- [ ] How the 10 parameters map to the emotional arc framework (Reagan_2016) or suspense control (Xie_2024)

## Collection Cross-References

### Already in Collection
- **Meehan_1977_TALESPIN** — cited as example of story-only narrative generation system (TALE-SPIN) that this paper contrasts with by focusing on discourse
- **Gervas_2013_ProppMorphologyGrammar** — implements Propp's morphology as computational story generation; Akimoto's system uses a Propp-based story grammar (Ogata & Terano 1991) as its story-phase input, making Gervas's work a direct complement for the story generation stage

### Now in Collection (previously listed as leads)
- [[Lonneker_2005_NarratologicalKnowledgeNLG]] -- Proposes the architecture (Story Generator + Narratological Structurer + NLG) that Akimoto's system partially implements. Lonneker provides the taxonomic framework (Table 1 of narratological parameters) and formalizes narrative levels; Akimoto formalizes the discourse transformation techniques. Together they cover the architectural design (Lonneker) and the transformation engine (Akimoto).

### New Leads (Not Yet in Collection)
- Genette, G. (1972). *Narrative discourse: an essay in method.* — The foundational theory being formalized; essential for understanding the full taxonomy
- Montfort, N. (2007). *Generating narrative variation in interactive fiction.* — Another computational Genette application, for interactive fiction
- Callaway & Lester (2002). Narrative prose generation — Surface-level NLG that complements this discourse-level work

### Supersedes or Recontextualizes
- (none)

### Conceptual Links (not citation-based)

**Genette formalization:**
- **Hicke_2024_FocalizationAnnotation** — (Strong) Implements Genette's focalization (mood category) as an LLM annotation task, achieving F1=84.79% on internal/external/zero focalization classification. Akimoto's system only partially implements mood and does not cover focalization; Hicke provides a modern computational treatment of exactly the Genette category Akimoto leaves incomplete.
- **Liu_2026_NarrativeTheoryLLMSurvey** — (Strong) Surveys LLM narrative systems using Genette's tripartite model (fabula/discourse/narration) as its organizing taxonomy. Maps ~30 papers to Genette's levels; Akimoto's system is the earliest attempt to computationally implement the story-to-discourse transformation that Liu identifies as the dominant level for LLM narrative systems.
- **Piper_2021_NarrativeTheoryComputational** — (Strong) Introduces Genette's narrative triangle (story-discourse-narrating with tense/mood/voice relations) to the NLP community and identifies under-explored research directions. Akimoto's system is a direct implementation of the tense and partial mood categories that Piper maps as core narratological concepts.

**Narrative discourse analysis:**
- **Livytska_2021_NarrativeDiscourseEmergent** — (Moderate) Argues narrative discourse is an emergent, self-organizing phenomenon using biosemiotics, challenging the static structuralist view (including Genette) that Akimoto formalizes. Provides a theoretical counterpoint: Akimoto treats discourse as rule-governed transformation; Livytska argues meaning emerges dynamically from reader-text interaction.
- **Troiano_2024_CLAUSEATLAS** — (Moderate) Annotates clause-level narrative information types (event, subjective experience, contextual info) in novels. The three-category scheme relates to Genette's distinction between narration of events, description (pause), and commentary, providing empirical data on how these discourse modes distribute in actual fiction.

**Story generation (Propp-based input):**
- **Gervas_2025_ProppianMorphologyNarrativeStructures** — (Strong) Extends Propp into ProppOSER with fabula-to-discourse conversion via greedy interleaving of character function sequences across moves. Directly addresses the same story-to-discourse transformation as Akimoto but from a different formalism (interleaving character arcs vs. tree transformation with Genette techniques).

**Suspense and discourse control:**
- **Xie_2024_SuspensefulStoriesPlanning** — (Moderate) Operationalizes suspense as controllable narrative parameter in LLM story generation via adversarial failure planning. Akimoto defines suspense as one of 10 discourse parameters (p3) with structural measurement criteria; Xie provides a modern cognitive-psychology-grounded approach to the same controllability goal.

### Cited By (in Collection)
- (none found)

## Related Work Worth Reading
- Genette, G. (1972). *Narrative discourse: an essay in method.* -- The foundational theory being formalized
- Montfort, N. (2007). *Generating narrative variation in interactive fiction.* -- Another computational application of Genette's discourse theory
- Lonneker-Rodman, B. (2005). Narratological knowledge for NLG -- Introduces Genette's "voice" category into NLG
- Callaway & Lester (2002). Narrative prose generation -- Surface-level narrative generation (complements this discourse-level work)
