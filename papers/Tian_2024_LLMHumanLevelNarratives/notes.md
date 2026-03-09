# Are Large Language Models Capable of Generating Human-Level Narratives?

**Authors:** Yufei Tian, Tenghao Huang, Miri Liu, Derek Jiang, Alexander Spangher, Muhao Chen, Jonathan May, Nanyun Peng
**Year:** 2024
**Venue:** EMNLP 2024
**DOI/URL:** https://arxiv.org/abs/2407.13248
**Code:** https://github.com/PlusLabNLP/Narrative-Discourse

## One-Sentence Summary

This paper provides a computational framework for measuring three levels of narrative discourse (story arcs, turning points, arousal/valence) and demonstrates that LLM-generated stories are systematically deficient in suspense, emotional tension, narrative diversity, and proper pacing compared to human-written stories, with discourse-aware generation improving storytelling quality by over 40%.

## Problem Addressed

No quantitative computational framework existed for systematically comparing the discourse-level quality of LLM-generated narratives against human-authored ones. Prior evaluations focused on fluency and coherence but ignored macro-level narrative structure (story arcs), meso-level plot progression (turning points), and micro-level affective dynamics (arousal/valence).

## Key Contributions

- A three-level analytical framework for narrative discourse: story arcs (macro), turning points (meso), arousal & valence (micro)
- A benchmark dataset of 819 movie synopses (human-written from Wikipedia) plus 1638 paired GPT-4 generated synopses, with expert annotations for story arcs and turning points
- Quantitative evidence that LLM stories are homogeneously positive, lack tension, have poor pacing of major setback and climax, and avoid negative plot progressions
- Two benchmark tasks for narrative comprehension: story arc identification and turning point identification, evaluated across five LLMs (Gemini Pro, GPT-4, GPT-3.5, Claude 3 Opus, Llama3)
- Demonstration that incorporating discourse features (story arcs and turning points) into the generation process improves diversity (+45%), suspense (+40%), and arousal in machine storytelling

## Methodology

### Data Collection
- Crawled recent English-language films from Wikipedia, filtered out well-known movies to avoid data leakage, resulting in 819 synopses
- Rephrased titles and initial settings, replaced proper nouns via GPT-4 to avoid memorization
- Generated paired GPT-4 synopses (1638 total) using rephrased titles, settings, and genres
- Narratives averaged 705.6 words and 37.8 sentences

### Three-Level Discourse Framework

**Level 1 - Story Arcs (Macro):** Seven arc types derived from Vonnegut (1995) expanded via Reagan et al. (2016):
1. Rags to Riches - starts low, gradually rises, ends high
2. Riches to Rags - starts high, gradually falls, ends low
3. Man in a Hole - starts high, has a dilemma/crisis, finds a way out
4. Double Man in a Hole - two cycles of fall and rise
5. Icarus - a rise followed by a sharp fall
6. Cinderella - a rise, followed by a fall, ending with a significant rise
7. Oedipus - a fall, followed by a rise, ending with a significant fall

**Level 2 - Turning Points (Meso):** Five types from Papalampidi et al. (2019):
1. TP1 - Opportunity: introductory event setting the stage
2. TP2 - Change of Plans: pivotal moment where main goal is defined/altered
3. TP3 - Point of No Return: commitment point beyond which protagonists are invested in goals
4. TP4 - Major Setback: critical juncture with significant challenges or failures
5. TP5 - Climax: peak of the narrative arc, resolving the central conflict

**Level 3 - Arousal & Valence (Micro):** Sentence-level affective dimensions:
- Arousal: intensity of emotions (0-1 scale)
- Valence: positivity/negativity of emotions (0-1 scale)
- Measured using NRC-VAD lexicon (Mohammad, 2018) on adjectives inferred by GPT-4 for each sentence

### Annotation Process
- 16 annotators (bachelor's degree in English or story analysis experience)
- Multiple training sessions, qualification task administered
- IAA: 0.90 (Spearman's Correlation), 0.62 (Cohen's Kappa)
- 440 narratives annotated (3 workers per narrative)
- Limited to human and GPT-4-0613 stories for in-depth annotation

### Benchmark Tasks
- **Task 1 - Story Arc Identification:** Classify a narrative into one of 7 arc types
- **Task 2 - Turning Point Identification:** Given n sentences, identify 5 turning points as (position, label) tuples
- Two variants per task: (1) just narrative text, (2) with additional discourse-level hints

## Key Equations

**Turning point relative position:**
$$\text{Relative Position} = \frac{\text{Index}(\text{TP}_i)}{\text{Total Length}}$$
Where: Index(TP_i) is the sentence index of turning point i, Total Length is the total number of sentences in the narrative.

**Arousal/Valence per sentence:**
For each sentence $s_i$, GPT-4 infers three adjectives $W_i = \{w_{i1}, w_{i2}, w_{i3}\}$ describing protagonist emotions. NRC-VAD lexicon provides arousal and valence scores for each $w_{ij}$ (0 to 1, $j \in \{1,2,3\}$). Average scores give $A(s_i)$ (arousal) and $V(s_i)$ (valence) per sentence.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Story arc types | - | categorical | - | 7 types | Vonnegut-derived schema |
| Turning point types | - | categorical | - | 5 types | Papalampidi et al. (2019) |
| Arousal score | A(s_i) | dimensionless | - | [0, 1] | NRC-VAD lexicon |
| Valence score | V(s_i) | dimensionless | - | [0, 1] | NRC-VAD lexicon |
| Adjectives per sentence | - | count | 3 | fixed | Inferred by GPT-4 |
| Annotators | - | count | 16 | - | Bachelor's+ in English/story analysis |
| Workers per narrative | - | count | 3 | - | For annotation reliability |
| Narratives annotated | - | count | 440 | - | Human + GPT-4 pairs |
| Avg narrative length | - | words | 705.6 | - | Both human and machine |
| Avg sentences | - | count | 37.8 | - | Both human and machine |
| Total synopses collected | - | count | 819 | - | From Wikipedia film synopses |
| Fuzzy match window | - | sentences | +/-3 | - | For turning point identification |

## Implementation Details

### Story Arc Annotation
- Annotators label each narrative with one of 7 arc types
- Short questions assist annotators: humble start? significant gain? number of rises/falls?
- "Hard pairs" identified for arcs that blur together (e.g., Man in Hole vs. Cinderella)
- Fuzzy matching used: credit given if model's label falls within hard pair of ground truth

### Arousal/Valence Measurement (Agentic)
1. GPT-4 identifies the main character of the story
2. For each sentence, GPT-4 infers 3 adjectives describing protagonist's emotions
3. NRC-VAD lexicon maps each adjective to arousal and valence scores
4. Average of 3 adjective scores = sentence-level arousal/valence
5. Plot curves by sentence relative position (i/N on x-axis, A(s_i) or V(s_i) on y-axis)
6. Interpolate individual curves to smooth, then average across multiple narratives

### Discourse-Enhanced Generation (Section 6)
Three variations of plan-and-write (Yao et al., 2019):
1. **Outline-Only:** Generate outline, then expand to full story
2. **+ Self TP:** LLM generates outline marking TP3 (Point of No Return), TP4 (Major Setback), TP5 (Climax) with definitions, then writes full story
3. **+ Human TP:** Replace machine-generated major setback and climax with oracle human-crafted equivalents

### Data Contamination Avoidance
- Filtered out well-known movies using Wikipedia page length as popularity proxy
- Rephrased titles and initial settings
- Replaced proper nouns (names, places) via GPT-4 instruction

## Figures of Interest

- **Fig 1 (page 1):** Core comparison diagram - human stories show Oedipus arc with well-spaced turning points; LLM stories show Rags to Riches with compressed turning points. Key visual summary of the paper.
- **Fig 2 (page 4):** Violin plots of turning point positions - TP4 and TP5 arrive early in AI outputs, showing bad pacing and lack of intensity
- **Fig 3 (page 5):** Arousal curves - human stories consistently higher arousal than GPT-4, gap enlarges from midpoint to end
- **Fig 4 (page 5):** Pie charts of story arc distribution - human: diverse (Man in Hole 30.7%, Cinderella 21%, Oedipus 15.1%); GPT-4: dominated by Man in Hole (51.3%), with Rags to Riches at 13% vs human's 4.4%
- **Fig 5 (page 6):** Valence curves - human stories have more setbacks (lower valence), GPT-4 stories much more positive, gap from midpoint to end
- **Fig 6 (page 6):** Story arc identification accuracy bar chart - all models below human levels, but providing turning point info significantly boosts performance
- **Fig 7 (page 8):** Annotator feedback quotes comparing Outline-Only vs Arc-Enhanced stories

## Results Summary

### Human vs. AI Narrative Comparison (Section 4)
1. **LLMs incorrectly pace turning points:** TP4 (Major Setback) and TP5 (Climax) arrive substantially earlier in AI narratives. LLMs grasp initial setup (TP1-TP3) but fail to develop TP4 and TP5 adequately.
2. **Poor pacing leads to flat narratives without suspense:** Late turning points (Major Setback, Climax) are introduced briefly and resolved rapidly, making resulting arcs flatter and less exciting. Human stories show consistently higher arousal, with the gap enlarging from midpoint to end.
3. **LLMs are biased toward positive endings and lack narrative diversity:** GPT-4's story arc distribution is heavily skewed toward Man in Hole (51.3% vs human 30.7%) and Rags to Riches (13% vs human 4.4%). Negatively-ending arcs (Riches to Rags: 14.6% human vs 1.7% GPT-4; Oedipus: 9.3% human vs 2.9% GPT-4) are nearly absent. RLHF likely contributes to this positivity bias.
4. **Human stories have more setbacks (lower valence):** GPT-4 narratives are much more positive throughout, especially from midpoint to end.

### Narrative Comprehension Benchmarks (Section 5)
- **Turning Point Identification (Table 3):** Human avg accuracy 46.6%. Best machine without hints: Gemini 31.3%. With arc prior: Claude 30.5%, GPT-4 27.3%. All models substantially below human.
- **Story Arc Identification (Figure 6):** All models below human. GPT-3.5 near random (~0.20 with 7 classes). GPT-4, Claude, Llama3 above 0.35. Human above 0.45.
- **Cross-level reinforcement:** Providing arc info improves TP identification; providing TP info improves arc identification. Discourse levels are conceptually linked.

### Discourse-Enhanced Generation (Section 6, Table 4)
- **Suspense:** +Self TP wins best 48.3% vs Outline-Only 7.9%. +Human TP wins 46.1%.
- **Emotion Provoking:** +Human TP wins best 48.3% vs Outline-Only 14.6%.
- **Overall Preference:** +Self TP wins best 43.8% vs Outline-Only 13.5%.
- Incorporating self-generated turning points improves diversity by ~45% over vanilla
- Incorporating turning point info improves suspense and arousal by ~40% over vanilla
- **Key insight:** +Human TP was not significantly preferred over +Self TP overall because externally-imposed human events can disrupt the LLM's natural narrative flow, making plots feel illogical. +Self TP maintains flow while adding structural discipline.

## Limitations

- In-depth human annotation limited to GPT-4-0613 only; comparisons with Claude, Llama, Gemini are not directly annotated
- Evaluation based on movie synopses (condensed narratives), not full-length stories or novels
- Primarily English-focused dataset and framework
- Story arc schema simplified to 7 types; more nuanced structures may exist
- NRC-VAD lexicon-based arousal/valence measurement is a proxy, not ground truth
- Gender and other biases in the generation pipeline may be perpetuated
- Annotator comment suggests LLMs lean away from racial bias in Outline-Only mode but include it in Arc-Enhanced mode when forced to create realistic tension

## Testable Properties

- **Story arc distribution:** LLM-generated stories should show measurably less diversity in arc types than human-written stories (specifically, over-representation of Man in Hole and Rags to Riches, under-representation of Riches to Rags and Oedipus)
- **Turning point timing:** In LLM stories, TP4 (Major Setback) and TP5 (Climax) relative positions should cluster earlier (lower values) than in human stories
- **Arousal monotonicity:** Human stories should show increasing arousal from midpoint (0.5) to end (1.0); LLM stories should show flat or decreasing arousal in the same range
- **Valence bias:** LLM stories should have higher average valence (more positive) than human stories, especially in the second half
- **Cross-level reinforcement:** Providing story arc information to a turning point identification model should improve accuracy; providing turning point info should improve arc identification accuracy
- **Self-TP generation benefit:** Stories generated with self-generated turning point outlines should outperform outline-only stories on suspense and diversity metrics

## Relevance to Project

This paper is highly relevant to the metanovel project's narrative generation goals:

1. **Diagnostic framework:** The three-level discourse analysis (arc, turning points, arousal/valence) can serve as an automated quality evaluation pipeline for generated stories. The arc distribution analysis can detect if a generation system is producing homogeneous narratives.

2. **Generation guidance:** The +Self TP approach (having the LLM mark TP3/TP4/TP5 in its outline before writing) is a lightweight, immediately implementable technique for improving narrative structure. It outperforms both vanilla generation and externally-imposed turning points.

3. **Pacing control:** The turning point timing analysis provides concrete metrics for evaluating whether a narrative planning system distributes dramatic events properly across the story timeline. A generation system could enforce minimum spacing between turning points.

4. **Emotional arc targets:** The arousal and valence curve analysis provides reference curves for what human-level narrative tension looks like, enabling comparison against generated output.

5. **RLHF positivity bias awareness:** The finding that RLHF pushes LLMs toward positive, tension-free narratives is critical for any system using aligned LLMs for story generation. Explicit counterbalancing (forcing negative arcs, setbacks, conflict) is necessary.

6. **Dataset resource:** The 819 movie synopses with arc and turning point annotations can be used for training/evaluating narrative planning components.

## Open Questions

- [ ] How do these findings extend to novel-length narratives (not synopses)?
- [ ] Would the same discourse deficiencies appear in stories generated with multi-agent frameworks vs. single LLM calls?
- [ ] Can the arousal/valence measurement pipeline be applied to evaluate chapters in a long-form generation system?
- [ ] Does the positivity bias finding hold for models trained without RLHF (base models)?
- [ ] What is the minimum set of discourse constraints needed to produce human-like narrative structure?

## Related Work Worth Reading

- Papalampidi et al. (2019) - Turning point definitions and identification in narratives
- Reagan et al. (2016) - Emotional arcs of stories (original seven-type schema)
- Vonnegut (1995) - Shapes of stories (foundational story arc theory)
- Yao et al. (2019) - Plan-and-write: towards better automatic storytelling
- Xie and Riedl (2024) - Creating suspenseful stories with iterative planning (directly relevant companion work)
- Spangher et al. (2021, 2022) - Discourse classification in news and controlled text generation
- Van Dijk (1980) - Macrostructures in discourse (theoretical foundation)
- Wu et al. (2023) - Word category arcs in literature across languages and genres

## Collection Cross-References

### Already in Collection
- **Xie_2024_SuspensefulStoriesPlanning** - cited as Xie and Riedl (2024); directly addresses the suspense deficit identified here via adversarial failure generation and information revelation timing
- **Brei_2024_RENarGen** - cited as Brei et al. (2024); examines narrative closure/bookending, complementary to the turning point framework here
- **Wen_2025_EmotionalArcGameLevelGeneration** - uses Reagan et al.'s six emotional arcs (same taxonomy foundation as this paper) as structural backbones for game narrative generation
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; this paper's three-level framework adds discourse-specific dimensions not covered in the survey
- **Pei_2024_SWAG** - the SWAG action vocabulary includes "add suspense" and "add plot twist" actions that could help address the flat narrative issue identified here
- **Wang_2024_ASPStoryGeneration** - addresses the same narrative diversity problem via symbolic structural constraints rather than discourse features

### Now in Collection (previously listed as leads)
- **Reagan_2016_EmotionalArcsStories** -- Foundational computational analysis identifying six canonical emotional arcs (rise, fall, fall-rise, rise-fall, rise-fall-rise, fall-rise-fall) via SVD/clustering/SOM on 1,327 Gutenberg fiction books. Provides the arc taxonomy that this paper uses at Level 1 (macro story arcs). Note: Tian uses seven arcs (adds "Steady" flat arc) while Reagan identifies six; the "Steady" arc is not in the original Reagan taxonomy.

### Now in Collection (previously listed as leads)
- [[Yao_2019_PlanAndWrite]] — the baseline plan-then-generate framework; Tian's discourse analysis could serve as a diagnostic tool for evaluating whether plan-based generation produces more structurally diverse narratives than direct generation

### New Leads (Not Yet in Collection)
- Papalampidi et al. (2019) - "Movie plot analysis via turning point identification" - foundational for the TP taxonomy used here; directly implementable for narrative planning evaluation
- Vonnegut (1995) - "Shapes of stories" - foundational story arc theory referenced throughout
- Mohammad (2018) - NRC-VAD lexicon for arousal/valence measurement - practical resource for implementing the affective measurement pipeline

### Supersedes or Recontextualizes
- Complements **Xie_2024_SuspensefulStoriesPlanning**: Tian et al. diagnoses the problem (LLM stories lack suspense due to poor pacing and positivity bias), Xie and Riedl provides one solution (adversarial failure generation). Together they form a diagnose-then-treat pair.
- Provides empirical grounding for **Wen_2025_EmotionalArcGameLevelGeneration**: Tian et al. quantifies how LLMs fail at emotional arcs; Wen et al. shows how to enforce them via structural constraints.
- Adds evaluation methodology to **Pei_2024_SWAG**: SWAG's action-guided generation could be evaluated using the three-level discourse framework from this paper to verify whether action guidance actually improves arc diversity and turning point pacing.

### Conceptual Links (not citation-based)
- **Bizzoni_2023_SentimentalMatters** -- Bizzoni provides the quantitative metric (Hurst exponent, approximate entropy) to measure exactly the deficiency Tian diagnoses: LLM stories with flat, homogeneously positive arcs should exhibit low Hurst values (anti-persistent or random) and low standard deviation, both associated with lower quality in Bizzoni's 9,089-novel analysis. Bizzoni's metrics could serve as automatic diagnostics for the arc flatness and positivity bias Tian documents.
