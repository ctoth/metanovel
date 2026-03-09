# Towards Automatic Detection of Narrative Structure

**Authors:** Jessica Ouyang, Kathleen McKeown
**Year:** 2014
**Venue:** LREC 2014 (Proceedings of the Ninth International Conference on Language Resources and Evaluation)
**DOI/URL:** https://aclanthology.org/L14-1108/

## One-Sentence Summary
First computational implementation of Labov's six-part narrative structure model (Abstract, Orientation, Complicating Action, Evaluation, Resolution, Coda), achieving 71.55 f-score on detecting Complicating Actions using a logistic regression classifier with narrative-theory-derived and discourse-relation features.

## Problem Addressed
Labov and Waletzky's (1967) foundational theory of narrative structure had never been approached computationally despite being the dominant framework in narrative analysis for decades. The relationship between narrative structure elements and discourse relations (as in the Penn Discourse Treebank) was unexplored.

## Key Contributions
- First corpus annotated with Labov's six narrative structure elements (1,277 clauses from 49 narratives)
- Mapping between Labov's narrative structure elements and PDTB implicit discourse relation classes
- Supervised classifier achieving 71.55 f-score on detecting Complicating Actions
- Feature analysis showing narrative-theory features (clause length, verb tense, position) outperform discourse features but combining both is best
- Argument that narrative structure detection and implicit discourse relation detection are mutually beneficial tasks

## Methodology
1. Constructed corpus from 20 oral narratives of personal experience collected and annotated by Labov (2013), expanded to 49 narratives by treating episodes independently
2. Used automatic rule-based chunker to split narratives into clauses (82 joins, 127 splits vs Labov's manual segmentation)
3. Applied Biran & McKeown's (2013) implicit discourse relation classifier to map narrative structure pairs to PDTB relation classes
4. Trained logistic regression classifier (Mallet) for binary classification: Complicating Action vs Other
5. Used bag-of-words + narrative features + discourse features with context window of n=9 preceding clauses

## Labov's Six Elements of Narrative Structure

### Abstract
- Introduction to the story, often containing the "most reportable event"
- The most reportable event = most fantastic (least credible), greatest effect on characters' lives
- Example: "Shall I tell you about the first man got kilt -- killed by a car here..."

### Orientation
- Background information: time, place, persons involved
- Usually at the beginning but can be postponed until just before it becomes relevant
- Strategic placement matters: delaying orientation about a knife until just before a stabbing increases impact

### Complicating Action
- Chain of causal or instrumental events culminating in the most reportable event
- Tells "what happened" -- the core plot events
- Each event causally or instrumentally related to the previous one
- Most common element (~45% of clauses)

### Evaluation
- Narrator's opinions, alternative outcomes, praise/blame, credibility claims
- Usually at the end but can be interjected among complicating actions
- Hardest element for annotators to agree on (depends on interpretation of narrator intent)

### Resolution
- Final resolution of the situation created by the most reportable event
- Not all narratives have one

### Coda
- Signals end of story by bringing listener back to the present
- Example: "An' that was it. That's the only fight I can say I ever lost."

## Key Equations
None (classification-based approach, no novel equations).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Context window | n | clauses | 9 | 0-9 | Number of preceding clauses included as features |
| Training set size | - | clauses | 918 | - | Balanced: 459 CA + 459 Other |
| Test set size | - | clauses | 254 | - | 114 CA + 140 Other (natural distribution) |
| Total corpus | - | clauses | 1,277 | - | From 49 narratives |
| Narratives | - | count | 49 | - | From 20 original stories (episodes split) |

## Corpus Distribution

| Structural Element | Clauses |
|---|---|
| Abstract | 25 |
| Orientation | 340 |
| Complicating Action | 573 |
| Evaluation | 262 |
| Resolution | 47 |
| Coda | 30 |
| **Total** | **1,277** |

## Implementation Details

### Feature Set Organization

**Narrative features** (from Labov's theory):
- Clause length (word count) -- CAs tend to be short and simple
- Narrative length (total clauses in narrative) -- shorter narratives are mostly CAs
- Position in narrative (which quarter) -- CAs occupy middles; Abstract/Orientation at beginnings; Evaluation/Resolution/Coda at ends
- Verb form (tense of main verb, presence of modals) -- CAs tend to be past tense or "historical present"
- Dialogue presence (binary) -- more common in CAs

**Discourse features** (from PDTB work):
- Explicit relation class (4 binary features for PDTB sense classes of connectives)
- Implicit relation class (sense classes of implicit relations with preceding/following clauses)
- First three words and last word of clause (connective-like boundary words)

**Shared features** (motivated by both):
- VP length (words in largest VP subtree) -- approximates clause complexity
- Tense shift (binary: whether main verb tense differs from preceding clause)

### Narrative-to-Discourse Mapping
- Complicating Action pairs: dominated by Contingency relations (causal chains)
- Evaluation pairs: ~50% Contingency (explanatory)
- Orientation pairs: more likely Expansion relations
- Comparison:Concession is the only Comparison subtype in the corpus (life-and-death stories = intrinsically surprising)
- Temporal relations are rare across all element types

### Interannotator Agreement
- Expert annotator (trained by Labov): 86.04% agreement, kappa=0.85
- Undergraduate (2 weeks training): 61.08% agreement, kappa=0.58
- Most disagreements on Evaluation labels (narrator intent is ambiguous)

## Figures of Interest
- **Fig 1 (page 5):** Feature organization diagram showing narrative features, discourse features, shared features, and bag-of-words as four groups

## Results Summary

| Experiment | F-score |
|---|---|
| All features | 71.55 |
| Narrative features only | 68.18 |
| Discourse features only | 65.12 |
| Bag of words only | 64.42 |
| Majority baseline (Other) | 61.96 |
| Random baseline | 49.60 |

- Narrative features significantly outperform BoW baseline (p=0.0050) and discourse features (p=0.0058)
- Discourse features vs BoW: not statistically significant
- Best individual feature by ablation: position in narrative (suggests sequence tagging would help)
- Second best: implicit relation class (supports narrative-discourse connection hypothesis)

### Confusion Matrix (best results)
- Abstracts and Resolutions: easy to distinguish from CAs
- Evaluations and Codas: especially difficult to distinguish from CAs
- CA recall: 81/114 = 71.1%
- 20 Evaluations misclassified as CA (biggest error source)

## Limitations
- Very small corpus (49 narratives, 1,277 clauses) -- only Labov's own annotated narratives used
- Only binary classification (CA vs Other), not full six-way labeling
- Rare elements (Abstract: 25, Coda: 30, Resolution: 47) too scarce for reliable detection
- Corpus is transcribed oral speech, not written narrative -- different from fiction
- Evaluation labels inherently subjective (depends on inferring narrator intent)
- No sequence model used despite position being the best feature

## Testable Properties
- Complicating Action clauses should be shorter on average than Evaluation clauses
- CAs should cluster in the middle quarters of a narrative
- Adjacent CA-CA pairs should predominantly exhibit Contingency discourse relations
- Tense shifts should correlate with transitions between narrative structure elements
- Historical present tense should be associated with the most reportable event
- Orientation information should be more likely at the beginning of narratives but can appear just before relevance
- Narratives organized around a single "most reportable event" -- the least credible, highest-impact event

## Relevance to Project
Labov's six-part narrative structure provides a clause-level annotation schema for analyzing and generating narratives. For story generation systems, the key insight is that human narratives are NOT simply sequences of events -- they interleave orientation (background), complicating actions (plot events), and evaluation (narrator commentary) in specific patterns. The strategic placement of orientation information (delayed reveals) and the causal/instrumental chain structure of complicating actions are directly applicable as structural constraints or evaluation criteria for generated narratives. The finding that position-in-narrative is the strongest feature validates the importance of structural scaffolding in story planning.

## Open Questions
- [ ] How does this six-part structure map to written fiction (vs oral personal narrative)?
- [ ] Can Labov's model be applied at scene/chapter level rather than clause level?
- [ ] How does delayed orientation placement relate to suspense techniques in Xie_2024?
- [ ] Could the "most reportable event" concept be operationalized as a planning constraint?

## Related Work Worth Reading
- Labov, W. (2013). *The Language of Life and Death.* Cambridge University Press -- the foundational theory source
- Labov, W. and Waletzky, J. (1967). *Narrative Analysis* -- the original seminal paper
- Chambers, N. and Jurafsky, D. (2008). Unsupervised learning of narrative event chains -- related to complicating action chains
- Reidl, M. and Young, R. M. (2010). Narrative planning: Balancing plot and character -- generates CA sequences but with simplistic structure

## Collection Cross-References

### Already in Collection
- (none -- no cited papers are in the collection)

### Cited By (in Collection)
- **Zhu_2023_NarrativeUnderstandingSurvey** -- cites this paper as part of cataloguing narrative understanding tasks; the survey's structural analysis task family directly descends from this work's framing of narrative structure detection

### New Leads (Not Yet in Collection)
- Labov, W. (2013). *The Language of Life and Death* -- the foundational theory source with all 20 annotated narratives used as the corpus; essential for understanding the full six-part model
- Labov, W. and Waletzky, J. (1967). *Narrative Analysis* -- the original seminal paper defining narrative structure theory
- Chambers, N. and Jurafsky, D. (2008). Unsupervised learning of narrative event chains -- narrative event chains are closely related to Labov's complicating action chains
- Ouyang, J. and McKeown, K. (2015). Modeling reportable events as turning points in narrative -- follow-up work by the same authors extending this paper

### Conceptual Links (not citation-based)
- **Troiano_2024_CLAUSEATLAS** -- Strong: both papers perform clause-level narrative annotation of fiction. Troiano uses Berman's (1997) three categories (event, subjective experience, contextual information) which map closely to Labov's six-part model: "event" ≈ Complicating Action, "contextual information" ≈ Orientation, "subjective experience" ≈ Evaluation. Troiano cites Labov (1972) as theoretical grounding. The two annotation schemas are complementary -- Labov's is more granular (6 vs 3 categories) but Troiano's corpus is vastly larger (41,715 clauses from novels vs 1,277 from oral narratives). Troiano's finding that label entropy spikes at narrative turning points converges with Ouyang's finding that position-in-narrative is the strongest feature for narrative structure detection.
- **Piper_2023_ComputationalNarrativeUnderstanding** -- Strong: explicitly discusses Labov and Waletzky's "Evaluation" concept as one of the five levels of narrative understanding. Piper's five-level research framework (elements, modes, shapes, schemas, social behavior) provides the broader theoretical context for Ouyang's clause-level structural analysis, situating it at the "elements" and "modes" levels.
- **Liu_2026_NarrativeTheoryLLMSurvey** -- Moderate: surveys how narratology connects to LLM-based NLP; Labov's model is one of several narrative theories catalogued. Provides broader context for where Labov's approach fits among Genette, Propp, Campbell, and other narrative frameworks.
- **Gervas_2025_ProppianMorphologyNarrativeStructures** -- Moderate: different narrative theory (Propp's morphology vs Labov's sociolinguistic model) but same goal of computational narrative structure. Propp addresses function-level plot structure while Labov addresses clause-level discourse structure -- complementary levels of analysis.
- **Reagan_2016_EmotionalArcsStories** -- Moderate: Reagan's six emotional arcs describe macro-level narrative shape while Labov's six elements describe clause-level narrative function. The two frameworks operate at different granularities but both aim to characterize "what makes a narrative well-formed."
- **Tian_2024_LLMHumanLevelNarratives** -- Moderate: Tian's turning point analysis operates at the meso-level between Reagan's macro arcs and Ouyang's clause-level structure. The finding that LLM stories have compressed turning points relates to Ouyang's observation that position-in-narrative is the strongest structural signal.
