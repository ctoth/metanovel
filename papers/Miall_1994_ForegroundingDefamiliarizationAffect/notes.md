# Foregrounding, Defamiliarization, and Affect: Response to Literary Stories

**Authors:** David S. Miall, Don Kuiken
**Year:** 1994
**Venue:** Poetics 22, 389-407
**DOI/URL:** https://sites.ualberta.ca/~dmiall/MiallPub/Miall_Kuiken_Foregrounding_1994.pdf

## One-Sentence Summary
Provides empirical evidence across four studies that stylistic foregrounding (phonetic, grammatical, semantic deviations) in literary prose reliably increases reading time, strikingness ratings, and affect ratings, independent of reader literary expertise.

## Problem Addressed
Literary theory from Shklovsky, Mukarovsky, and the Prague Linguistic Circle has long claimed that foregrounding (stylistic deviation) in literature causes defamiliarization and emotional response, but these claims lacked systematic empirical validation with actual readers. Prior empirical work on prose comprehension had focused on cognitive meaning representation or affective aspects of narrative content, largely ignoring style.

## Key Contributions
- First systematic empirical demonstration that foregrounding in literary short stories predicts three measurable reader responses: increased reading time, higher strikingness ratings, and stronger affect ratings
- Demonstrated that these effects hold across readers with different levels of literary competence (senior English students vs. introductory Psychology students)
- Identified that different stories use different dominant foregrounding components (phonetic vs. grammatical vs. semantic), but the reader response pattern is consistent
- Proposed a three-phase model of literary response: (1) foregrounding captures attention via defamiliarization, (2) defamiliarization evokes feelings, (3) feelings guide "refamiliarizing" interpretive efforts
- Provided evidence against Fish's (1980) claim that literariness depends on interpretive communities rather than intrinsic text properties

## Methodology
- **Stories used:** Three literary short stories: "The Trout" (Sean O'Faolain, 1387 words, 84 segments), "The Wrong House" (Katherine Mansfield, 1106 words, 86 segments), "A Summing Up" (Virginia Woolf, 77 segments)
- **Foregrounding coding:** Three independent judges (2 graduate students + first author) coded each segment for foregrounding features at three levels:
  - **Phonetic:** alliteration, rhyme, assonance, adjacent stresses (spondees)
  - **Grammatical:** inversion, ellipsis, subordinate clauses, unusual word order, structure variations
  - **Semantic:** metaphor, irony, capitalization used semantically
- **Foregrounding index:** Frequency of features per syllable, z-scored across three levels, then averaged into composite index
- **Reading measurement:** Segment-by-segment computer presentation, reading time recorded in 1/100th second increments
- **Rating tasks:** 5-point scales for strikingness ("stands out as striking"), affect ("arouses feeling in you"), plus importance, discussion value, and imagery in some studies
- **Participants:** Study 1: 60 senior English students; Study 2: 60 senior English students; Study 3: 48 introductory Psychology students; Study 4: 30 introductory Psychology students

## Key Equations

Foregrounding index per segment:

$$
FG_i = \frac{1}{3}\left(z_{phon,i} + z_{gram,i} + z_{sem,i}\right)
$$

Where: $z_{phon,i}$, $z_{gram,i}$, $z_{sem,i}$ are z-scored frequencies of phonetic, grammatical, and semantic foregrounding features per syllable in segment $i$.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Segments per story | N | count | - | 77-86 | Stories divided at phrase/sentence boundaries |
| Words per segment | - | words | 12.86-17.34 | - | Mean across stories |
| Syllables per segment | - | syllables | 16.8-24.47 | - | Used for normalization |
| Rating scale | - | Likert | - | 1-5 | 1=not at all, 5=extremely |
| Inter-judge agreement | r | Pearson | - | 0.516-0.577 | p < 0.001 across all features |

## Implementation Details

### Foregrounding Feature Categories

**Phonetic level:**
- Adjacent stresses (spondees, e.g., "tough brown", "smooth, sinewy")
- Alliteration (letter followed by number = repetition count, e.g., "l x 7" means 'l' sound appears 7 times)
- Assonance
- Consonance (e.g., "crackle/trickle")

**Grammatical level:**
- Subordinate clauses ("sub")
- Unusual phrase structure ("phrase")
- Structural variations ("struct")
- Word order reversal ("w/o")
- Balance/parallelism ("balance")
- Sentence/phrase underfoot patterns

**Semantic level:**
- Metaphor ("met")
- Capitalization used for semantic emphasis ("Caps")
- Semantic opposition ("oppos")
- Suggestion/implication

### Three-Phase Reader Response Model
1. **Defamiliarization (per se):** Novel linguistic features capture attention through their unusualness
2. **Feeling emergence:** Defamiliarization evokes affect; alliterations and metaphors allow time for feeling connotations to emerge
3. **Refamiliarization:** Feelings guide constructive interpretive work; reader uses evoked feelings to find or create contexts where defamiliarized aspects can be located and understood

### Foregrounding as Hierarchical Structure
- Foregrounding in literature tends to be **systematic and hierarchical** (unlike sporadic occurrences in everyday language)
- Features cluster: a pattern of assonance often co-occurs with related metaphors
- One feature set typically **dominates** the others (Jakobson's "dominant")
- Different authors use different dominant components:
  - O'Faolain ("The Trout"): phonetic + semantic co-dominate
  - Mansfield ("The Wrong House"): grammatical + semantic co-dominate
  - Woolf ("A Summing Up"): grammatical dominates alone

## Figures of Interest
- **Table 1 (page 397):** Example foregrounding analysis of four segments from "The Trout" showing phonetic, grammatical, and semantic coding
- **Table 2 (page 398):** Correlations of reading times with foregrounding across all four studies — consistently significant (r = 0.205 to 0.583)
- **Table 3 (page 400):** Correlations of reading times with individual foregrounding components — phonetic and semantic most reliably significant
- **Table 4 (page 401):** Correlations of foregrounding with strikingness and affect ratings — consistently significant across all studies
- **Table 5 (page 403):** Intercorrelations of phonetic, grammatical, and semantic foregrounding showing story-specific dominance patterns

## Results Summary

### Reading Time
- Foregrounding reliably predicts reading time across all four studies (partial correlations: 0.205-0.583, p < 0.001 in most cases)
- Effect persists after controlling for segment position, syllable count, and stress count
- Phonetic and semantic components most reliably predict reading time; grammatical component inconsistent

### Strikingness Ratings
- Foregrounding correlates significantly with strikingness in all four studies (r = 0.220 to 0.507, p < 0.001)
- Strongest for semantic foregrounding, followed by phonetic
- Grammatical foregrounding not reliably correlated with strikingness

### Affect Ratings
- Foregrounding correlates significantly with affect ratings in all four studies (r = 0.229 to 0.376, p < 0.001)
- Again strongest for semantic and phonetic components
- Grammatical component not reliably correlated with affect

### Reader Expertise Independence
- Psychology students (low literary competence) showed the same core pattern as English students
- Psychology students gave significantly lower strikingness and affect ratings overall (M=2.65 vs M=3.10 for strikingness; M=2.45 vs M=2.65 for affect), but the relationship between foregrounding and ratings was preserved
- Mean reading times were comparable between groups

### Story-Specific Foregrounding Functions
- In "The Trout": foregrounding predominantly creates mood/atmosphere (setting descriptions)
- In "The Wrong House": foregrounding peaks coincide with important narrative events, correlating with importance ratings
- Different stories use foregrounding for different narrative purposes

## Limitations
- Studies demonstrate correlational, not causal, relationships between foregrounding and reader response
- Reading times are a coarse measure of interpretive processing
- Cannot determine from this data whether prolonged contemplation of foregrounded passages enables affect-guided thematization or other interpretive efforts
- Foregrounding feature identification involves some subjective judgment (though inter-judge agreement was significant)
- Only three stories tested; broader generalization requires more diverse texts
- Segment-by-segment presentation may not fully replicate natural continuous reading

## Testable Properties
- **Foregrounding-reading time positive correlation:** Segments with higher foregrounding density should be read more slowly (r > 0.2, p < 0.05)
- **Foregrounding-strikingness positive correlation:** Higher foregrounding should predict higher strikingness ratings (r > 0.2, p < 0.05)
- **Foregrounding-affect positive correlation:** Higher foregrounding should predict higher affect ratings (r > 0.2, p < 0.05)
- **Expertise independence:** The foregrounding-response correlations should hold for readers regardless of literary training level
- **Component hierarchy:** Each story should have an identifiable dominant foregrounding component, but the aggregate effect should be consistent
- **Phonetic and semantic > grammatical:** Phonetic and semantic foregrounding should more reliably predict strikingness and affect than grammatical foregrounding alone

## Relevance to Project

This paper provides the empirical foundation for why prose style matters for reader engagement in generated fiction. For the metanovel project:

1. **Style as measurable quality dimension:** The three-level foregrounding taxonomy (phonetic, grammatical, semantic) provides a concrete, operationalizable framework for evaluating whether generated prose contains the stylistic features that make literary writing engaging. An evaluation module could score generated text for foregrounding density and distribution.

2. **The defamiliarization-feeling-refamiliarization pipeline:** This three-phase model directly informs how a story generation system should deploy stylistic devices — not uniformly, but strategically at points where the narrative needs to slow the reader, evoke feeling, and prompt interpretive engagement.

3. **Style variation across authors/genres:** The finding that different stories use different dominant foregrounding components (phonetic vs. grammatical vs. semantic) supports configurable style profiles in the generation system, where different authorial voices or genre conventions emphasize different foregrounding strategies.

4. **Complement to narrative structure:** Most papers in the collection focus on plot coherence, character consistency, and narrative structure. This paper addresses the orthogonal dimension of prose quality at the sentence/phrase level — the linguistic texture that makes generated text feel literary rather than merely coherent.

5. **Evaluation metric potential:** Foregrounding density per passage could serve as an automated quality metric for generated prose, complementing coherence and plot metrics. The finding that it correlates with human strikingness and affect ratings validates it as a proxy for reader engagement.

## Open Questions
- [ ] Can foregrounding features be reliably detected automatically in generated text (e.g., via NLP tools for alliteration, metaphor detection, syntactic complexity)?
- [ ] What is the optimal density of foregrounding for generated fiction — too much may be overwhelming, too little bland?
- [ ] How does foregrounding interact with genre conventions (e.g., literary fiction vs. thriller vs. romance)?
- [ ] Can LLMs be prompted or fine-tuned to produce text with specific foregrounding profiles?

## Collection Cross-References

### Already in Collection
- (none — this paper's citations predate the computational story generation literature)

### New Leads (Not Yet in Collection)
- Van Peer, W. (1986) — "Stylistics and psychology: Investigations of foregrounding" — the foundational empirical work on foregrounding effects in poetry that this paper extends to prose; essential for complete foregrounding measurement methodology
- Shklovsky, V. (1965 [1917]) — "Art as technique" — theoretical origin of defamiliarization; defines the core concept that art exists to make perception difficult and prolonged

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)

**Prose style evaluation and control:**
- **Ashok_2013_SuccessWithStyle** — Both papers provide empirical evidence that measurable linguistic features of prose predict reader response. Ashok shows POS distributions, syntactic complexity, and lexical choices predict novel success; Miall shows phonetic/grammatical/semantic foregrounding predicts reading time and affect. Together they define complementary feature sets for a prose quality evaluator: Ashok's features capture "what successful prose looks like statistically" while Miall's capture "what makes prose experientially engaging."
- **Tao_2024_CATLLM** — CAT-LLM decomposes writing style into quantifiable word-level and sentence-level features for style transfer prompting. Miall's three-level foregrounding taxonomy (phonetic, grammatical, semantic) provides a theoretically grounded alternative decomposition specifically targeting literary engagement rather than surface style matching. The TSD module could be extended with foregrounding features.
- **Khan_2023_StyleMC** — StyleMC controls authorial style at inference time via energy-based models. Miall's finding that different authors use different dominant foregrounding components (O'Faolain: phonetic+semantic, Woolf: grammatical) suggests that foregrounding profile could serve as a style representation axis complementary to StyleMC's contrastive embeddings.
- **Han_2025_PasticheNovelGeneration** — WriterAgent's curriculum learning for authorial voice includes "language style" and "expression" metrics. Miall's foregrounding taxonomy provides a theoretical grounding for what "language style" means at the prose-craft level — the specific phonetic, grammatical, and semantic devices that create distinctive voice.

**Reader engagement and affect:**
- **HarelCanada_2024_PsychologicalDepthScale** — PDS measures psychological depth via authenticity, empathy, engagement, emotion provocation, and narrative complexity. Miall provides the empirical mechanism for how prose technique produces two of these (engagement and emotion provocation): foregrounding causes defamiliarization, which evokes affect. PDS measures the outcome; Miall identifies the textual cause.
- **Reagan_2016_EmotionalArcsStories** — Reagan analyzes macro-level emotional trajectories across entire novels via sentiment analysis. Miall operates at the micro-level: within-passage foregrounding that modulates local reading experience. These are complementary scales — a story generation system needs both global emotional arc planning (Reagan) and local prose-level engagement control (Miall).
- **Tian_2024_LLMHumanLevelNarratives** — Documents that LLM stories have flat arousal curves and homogeneous positivity. Miall's framework suggests a specific mechanism: LLM prose may lack foregrounding density variation, producing uniformly "automatic" reading without the defamiliarization peaks that create arousal spikes in human-written fiction.

**Creativity and literary quality evaluation:**
- **Chakrabarty_2023_FalsePromiseCreativity** — TTCW identifies LLM failure modes including "flat metaphors" and "over-explained emotions." Miall's framework explains WHY these are failures: flat metaphors lack semantic foregrounding (low defamiliarization), and over-explanation eliminates the interpretive work (refamiliarization) that feeling-guided engagement requires. Foregrounding density could operationalize detection of these specific failure modes.
- **Ismayilzada_2024_CreativeShortStoryEvaluation** — Finds LLMs produce "stylistically complex but less novel" stories. Miall's distinction between systematic/hierarchical foregrounding (literary) vs. sporadic foregrounding (non-literary) may explain this: LLMs may produce surface complexity without the structured, dominant-based foregrounding patterns that create genuine literary engagement.
- **Marco_2025_SLMsCreativeWriting** — Documents the creativity-coherence trade-off: larger models achieve coherence but lose "surprising associations." Miall's foregrounding theory predicts this exactly: coherence optimization would reduce semantic foregrounding (metaphor, irony) and grammatical foregrounding (inversion, ellipsis) because these are by definition deviations from "normal" (coherent) language use.

**Figurative language:**
- **He_2023_HAUSER** — HAUSER evaluates simile quality via component-level analysis (topic, vehicle, property). Miall's framework places simile/metaphor as one component of semantic foregrounding within a larger three-level system. The two approaches are complementary: HAUSER for evaluating individual figures of speech, Miall's foregrounding index for evaluating their density and distribution across passages.
- **Shao_2024_CMDAG** — Decomposes metaphor into tenor/vehicle/ground for controllable generation. Miall provides the reader-response evidence for WHY metaphor matters: it's a primary vehicle for semantic foregrounding that drives defamiliarization and affect. Generation systems should not just produce correct metaphors but deploy them at the right density and in the right structural relationship with phonetic/grammatical features.

**Narrative information types:**
- **Troiano_2024_CLAUSEATLAS** — CLAUSE-ATLAS annotates clauses as event/subjective experience/contextual information, finding entropy spikes at narrative turning points. Miall's foregrounding analysis could extend this: do foregrounding peaks co-occur with information-type transitions? The finding that "The Wrong House" has foregrounding peaks at narrative events while "The Trout" uses foregrounding for mood/setting suggests the answer varies by authorial strategy.

## Related Work Worth Reading
- Van Peer, W., 1986. Stylistics and psychology: Investigations of foregrounding. London: Croom Helm. (The foundational empirical work this paper extends)
- Shklovsky, V., 1965 [1917]. Art as technique. (The theoretical origin of defamiliarization)
- Mukarovsky, J., 1964 [1932]. Standard language and poetic language. (Origin of the term "foregrounding")
- Hunt, R. and D. Vipond, 1985. Crash-testing a transactional model of literary reading. (Prior empirical work on foregrounding and reader response)
- Jakobson, R., 1987. Language in literature. (The "dominant" concept in foregrounding hierarchies)
