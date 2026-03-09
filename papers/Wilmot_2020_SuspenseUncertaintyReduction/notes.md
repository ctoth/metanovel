# Modelling Suspense in Short Stories as Uncertainty Reduction over Neural Representation

**Authors:** David Wilmot, Frank Keller
**Year:** 2020
**Venue:** ACL 2020 (58th Annual Meeting of the Association for Computational Linguistics)
**DOI/URL:** https://aclanthology.org/2020.acl-main.161/

## One-Sentence Summary
Provides a computational method for measuring sentence-level suspense in stories by computing uncertainty reduction over neural story representations, achieving near-human correlation with human suspense judgments.

## Problem Addressed
Suspense is crucial for engaging narrative fiction, but is computationally not well understood. Previous computational models of suspense existed only in game/interactive fiction contexts (O'Neill and Riedl 2014; Cheong and Young 2014). No method existed for measuring suspense at the sentence level in written stories using neural representations.

## Key Contributions
- Comparison of two suspense modelling approaches: **surprise** (backward-looking: how unexpected the current state is) vs. **uncertainty reduction** (forward-looking: how the expected continuation changes)
- Both computed either directly over story representations or over their probability distributions
- A hierarchical language model (GPT + RNN + RNN) that encodes stories sentence-by-sentence and computes suspense measures
- Evaluation against human suspense annotations on WritingPrompts stories
- Best model (Ely uncertainty reduction, U^Ely) achieves rho = .698, near human upper bound of .614-.711
- Out-of-domain application: predicting turning points in movie synopses (TRIPOD dataset)

## Methodology

### Two Families of Suspense Measures

**1. Surprise (backward-looking):** How unexpected is the current state given story so far?

**2. Uncertainty Reduction (forward-looking):** How much does the current sentence reduce uncertainty about how the story will continue?

Both can be computed in two ways:
- **Hale variant:** Over probability distributions of next sentences
- **Ely variant:** Over story state representations (sentence embeddings) directly

### Hierarchical Model Architecture (Figure 1, page 4)

Three-level hierarchy:
1. **word_enc (GPT):** Pre-trained GPT encodes each word in a sentence into contextual word embeddings
2. **sent_enc (RNN):** Processes word embeddings to produce sentence embedding gamma_i; hidden state of last word represents the sentence
3. **story_enc (RNN):** Processes sentence embeddings to produce contextualized story representation e_t; hidden state captures cumulative story state

The model is unidirectional at all levels, matching how human readers process stories incrementally.

## Key Equations

### Hale Surprise (Eq. 1)
$$
S_t^{\text{Hale}} = -\log P(e_t)
$$
Where: $P(e_t)$ is the probability of the current sentence embedding given the story so far.

### Hale Uncertainty Reduction (Eq. 2)
$$
H_t = -\sum_i P(e_{t+1}^i) \log P(e_{t+1}^i)
$$
$$
U_t^{\text{Hale}} = H_{t-1} - H_t
$$
Where: $H_t$ is the entropy over possible next sentence embeddings $e_{t+1}^i$, and uncertainty reduction is the change in this entropy.

### Ely Surprise (Eq. 3)
$$
S_t^{\text{Ely}} = (e_t - e_{t-1})^2
$$
Where: $e_t$ is the story embedding at time $t$; this is the squared L1 or L2 distance between consecutive story states.

### Ely Uncertainty Reduction (Eq. 4)
$$
U_t^{\text{Ely}} = \mathbb{E}[(e_t - e_{t+1}^i)^2]
$$
$$
= \sum_i P(e_{t+1}^i)(e_t - e_{t+1}^i)^2
$$
Where: expectation of squared distance between current state and possible next states. This is closely related to Hale entropy reduction but computed over sentence embeddings rather than probability distributions.

### Sentiment-Weighted Variants (alpha prefix, Eq. 5)
$$
S_t^{\alpha\text{Ely}} = \alpha_t (e_t - e_{t-1})^2
$$
$$
U_t^{\alpha\text{Ely}} = \mathbb{E}[\alpha_{t+1}(e_t - e_{t+1}^i)^2]
$$
Where: $\alpha_t$ is a sentiment score (from VADER) weighting each state by emotional valence. **Result: sentiment weighting always reduces performance** (introduces considerable noise).

### Discriminatory Loss (Eq. 6)
$$
\ell_{disc}(e_{t+1}^{i=s}) = -\log \frac{\exp(e_{t+1}^{j=s} \cdot e_t)}{\sum_i \exp(e_{t+1}^i \cdot e_t)}
$$
Where: $s$ is the correct next sentence; cross-entropy over dot products of story embedding with candidate next sentences. Forces model to maximize dot product with correct next sentence vs. negatives from other stories.

### Generative Loss (Eq. 7)
$$
\ell_{gen} = -\sum_j \log P(w_j | w_{j-1}, w_{j-2}, \ldots; e_{\max(t)})
$$
Where: standard LM loss conditioned on story context $e_{\max(t)}$, via Deep Fusion (affine ELU layers concatenating word embeddings with story state).

### Total Loss
$$
\ell = \ell_{disc} + \ell_{gen}
$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Word encoder | - | - | GPT (117M) | - | Pre-trained, fine-tuned |
| Sent encoder | sent_enc | - | RNN (GRU or LSTM) | - | LSTM always better than GRU |
| Story encoder | story_enc | - | RNN (GRU or LSTM) | - | LSTM always better than GRU |
| Learning rate | - | - | 0.01 | - | SGD with Nesterov momentum |
| Momentum | - | - | 0.9 | - | - |
| Batch size | - | sentences | 50 | - | From 2 different stories per batch |
| Rollout depth | k | sentences | 1 | 1-3 | 1 is best; >1 never improves |
| Distance metric | - | - | L1 | L1, L2 | L1 always outperforms L2 |
| Continuations source | - | - | Corpus (Cor) | Gen, Cor | Corpus-sampled alternatives preferred |
| Top-k continuations | k | - | 10 | - | Top 10 sentences from batch |
| Annotation scale | - | - | 5-point relative | - | Big Decrease, Decrease, Same, Increase, Big Increase |
| Stories annotated | - | stories | 200 | - | 100 dev + 100 test from WritingPrompts |
| Story length | - | sentences | 25-75 | - | - |
| Annotators per story | - | - | 5 | - | AMT master workers |
| Inter-annotator alpha | - | - | 0.52-0.57 | - | Krippendorff's alpha (dev/test) |

## Implementation Details

### Inference for Generating Alternative Continuations
- **Beam search** over a tree of future sentences, looking 1-3 sentences ahead (rollout)
- Probability of continuation is computed using cosine similarity (outperformed dot product) between $e_t$ and $e_{t+1}^i$, fed into softmax
- Top k=10 continuations sampled from the batch
- Cosine similarity produces less concentrated probability distributions than dot product, which is better for inference

### Training Details
- Pre-trained GPT weights fine-tuned along with RNN encoder/decoder
- Early stopping based on mean accuracy of training tasks
- LSTM outperforms GRU in all cases (Table 1)
- Trained on WritingPrompts (300k stories, 90% train / 5% dev / 5% test)

### Pre-processing (Appendix A)
1. Filter non-English sentences (using fastText language ID)
2. Replace non-dictionary words with POS tags (using PyDictionary/PyEnchant)
3. Replace repeating character strings (e.g., ************) with single character
4. Skip sentences with >= 3 GPT word pieces after POS replacement

### Annotation Protocol
- Framed as "dramatic tension" not "suspense" (pilot showed "suspense" biased toward mystery genre)
- Annotators judge from character's perspective, not their own
- **Relative** scale (change from previous sentence), not absolute
- Two factors: **Uncertainty** (what will happen next?) and **Significance** (how important are the consequences?)
- 5-point scale: Big Decrease (A), Decrease (S), Same (Space), Increase (K), Big Increase (L)
- Quality control: 85% accuracy on training story required; annotators with mean alpha < 0.35 or RT < 600ms excluded

## Figures of Interest
- **Fig 1 (page 4):** Architecture diagram showing three-level hierarchy: word_enc (GPT) -> sent_enc (RNN) -> story_enc (RNN), with discriminatory and generative losses
- **Fig 2 (page 7):** Story 27 example showing human annotations vs. model predictions; U^Ely (green) tracks human suspense (yellow) most closely
- **Fig 3 (page 9):** Movie synopsis turning point prediction; model suspense peaks align with gold-standard turning points
- **Fig 4 (page 15):** Story 27 full example with all measures plotted

## Results Summary

### WritingPrompts Suspense Prediction (Table 3, test set)
| Measure | Kendall tau | Spearman rho |
|---------|------------|--------------|
| Human upper bound | .652 (.039) | .711 (.033) |
| U^Ely-Gen (LSTM, rollout=1) | **.620** (.067) | **.710** (.053) |
| U^Ely-Cor (LSTM, rollout=1) | .605 (.069) | .693 (.056) |
| S^Ely | .391 (.092) | .504 (.082) |
| S^Hale-Cor (LSTM) | .454 (.085) | .523 (.079) |
| S^Hale-Gen (LSTM) | .407 (.089) | .495 (.081) |

**Key finding:** U^Ely (Ely uncertainty reduction) is **statistically indistinguishable from human performance** on the test set (based on confidence intervals).

### Movie Turning Points (TRIPOD, Table 4)
- Best model: U^alphaEly-Cor with D = 7.78 (normalized distance to gold TP)
- Close to Theory Baseline (7.47) which requires TP annotations at training time
- Model has no TP supervision and is trained on a different domain (stories vs. movies)

### Key Findings
1. Uncertainty reduction (forward-looking) outperforms surprise (backward-looking) in all configurations
2. Ely variant (over representations) outperforms Hale variant (over distributions) for uncertainty reduction
3. LSTM always outperforms GRU
4. Rollout > 1 never improves performance
5. Sentiment weighting (alpha) always hurts on suspense prediction
6. Corpus-sampled continuations and generated continuations perform similarly
7. Turning points in movies correlate with peaks in suspense measures

## Limitations
- Model picks up textual cues accompanying dramatic changes rather than truly understanding event structure
- No higher-level understanding of narrative events; operates at surface text level
- Generating plausible future continuations is computationally expensive (beam search over exponential tree)
- Sentiment weighting introduces noise rather than helping
- Only evaluated on short stories (25-75 sentences); unknown scaling to novel-length
- Pre-processing required to handle noisy WritingPrompts text

## Testable Properties
- Uncertainty reduction U^Ely must correlate positively with human suspense judgments (rho >= 0.6 for well-calibrated models)
- LSTM models must outperform GRU models on suspense prediction
- Rollout of 1 must perform at least as well as rollout of 2 or 3
- Sentiment weighting must not improve over unweighted measures
- Forward-looking measures (U) must outperform backward-looking measures (S)
- Representation-based measures (Ely) must outperform or match distribution-based measures (Hale) for uncertainty reduction
- Suspense peaks should correspond to narrative turning points

## Relevance to Project
This paper provides the foundational computational framework for measuring suspense/tension at the sentence level in generated stories. For the metanovel project:

1. **Evaluation metric:** U^Ely can serve as an automatic suspense curve evaluator for generated prose, complementing Reagan_2016's macro-level emotional arcs with sentence-level tension tracking
2. **Generation guidance:** Suspense curves could be used as a steering signal during paragraph-by-paragraph generation (cf. SWAG's action discriminator in Pei_2024), selecting continuations that maximize or control tension
3. **Tension arc design:** Combined with Xie_2024_SuspensefulStoriesPlanning's outline-level suspense control, this provides prose-level tension measurement to verify that the generated text actually delivers the planned suspense
4. **Turning point detection:** The correlation between suspense peaks and turning points enables automatic verification that key plot points create appropriate tension changes

## Open Questions
- [ ] How does this scale to novel-length texts? The hierarchical model was only tested on 25-75 sentence stories
- [ ] Can modern transformer-based encoders (replacing GPT-1 + RNN) improve performance?
- [ ] Would this work with modern LLM embeddings instead of the custom hierarchical model?
- [ ] How does the measure interact with genre? (Mystery vs. literary fiction vs. thriller)
- [ ] Can U^Ely be used as a reward signal for RL-based story generation (cf. Gurung_2025)?

## Related Work Worth Reading
- Ely, Frankel, and Kamenica (2015) - "Suspense and surprise" - the economic theory this paper operationalizes
- Hale (2006) - "Uncertainty about the rest of the sentence" - the psycholinguistic theory of uncertainty reduction
- Papalampidi et al. (2019) - "Movie plot analysis via turning point identification" - the TRIPOD dataset used for evaluation
- Smuts (2008) - "The desire-frustration theory of suspense" - alternative theoretical framework
- Cheong and Young (2014) - "Suspenser: A story generation system for suspense" - prior computational suspense work
- O'Neill (2013) / O'Neill and Riedl (2014) - "A computational model of suspense" - prior computational models

## Collection Cross-References

### Already in Collection
- **ONeill_2014_Dramatis** — cited as prior computational model of suspense (O'Neill and Riedl 2014); Dramatis uses planning-based escape plan costs while Wilmot uses neural uncertainty reduction over story representations. Complementary: Dramatis provides structural/causal suspense theory, Wilmot provides empirical measurement.
- **Mostafazadeh_2016_StoryClozeROCStories** — cited as example of unsuitable corpus (ROCStories too short, crowdsourced, narrow objectives); Wilmot uses WritingPrompts instead for natural creative fiction.

### Cited By (in Collection)
- **Szilas_2013_ComputationalDramaticTension** — conceptual link: Wilmot provides the empirical measurement layer for Szilas's theoretical paradox-space tension model
- **Piper_2023_ComputationalNarrativeUnderstanding** — cites Wilmot as operationalizing one aspect of narrative temporal experience under Piper's "Shapes" framework
- **Piper_2021_NarrativeTheoryComputational** — cites Wilmot 2020 in reference list
- **Chhun_2022_HANNA** — cites Wilmot & Keller 2021 (TD-VAE, a follow-up paper) as one of 10 ASG systems evaluated
- **Chhun_2024_LLMStoryEvaluation** — cites Wilmot & Keller 2021 in references
- **Zhu_2023_NarrativeUnderstandingSurvey** — cites Wilmot & Keller 2021 for event salience approaches
- **Pei_2024_SWAG** — cites Wilmot & Keller 2021 in references

### New Leads (Not Yet in Collection)
- Ely, Frankel, and Kamenica (2015) — "Suspense and surprise" in *Journal of Political Economy* — the foundational economic theory operationalized by this paper; defines the formal surprise/uncertainty reduction framework
- Papalampidi, Keller, and Lapata (2019) — "Movie plot analysis via turning point identification" — TRIPOD dataset for TP detection; directly relevant to narrative structure analysis
- Smuts (2008) — "The desire-frustration theory of suspense" — alternative theoretical framework where suspense = desire for outcome + frustration of that desire

### Conceptual Links (not citation-based)

**Suspense/tension measurement and control:**
- **Xie_2024_SuspensefulStoriesPlanning** — (Strong) Xie operationalizes suspense at the outline level via adversarial failure generation and information revelation timing; Wilmot provides the sentence-level measurement that could verify whether Xie's planned suspense actually manifests in generated prose. Together they form a complete plan-to-prose suspense pipeline.
- **Reagan_2016_EmotionalArcsStories** — (Strong) Reagan measures macro-level emotional arcs (sentiment time series over whole books); Wilmot measures sentence-level suspense/tension. These operate at complementary scales: Reagan's six arc shapes provide the structural backbone, Wilmot's U^Ely provides the local texture. A story generation system could use Reagan arcs for chapter-level planning and Wilmot measures for paragraph-level quality control.
- **Tian_2024_LLMHumanLevelNarratives** — (Strong) Tian's three-level framework (story arcs, turning points, arousal/valence) maps directly onto Wilmot's measures: Tian identifies that LLM stories have flat arousal curves and compressed turning points, while Wilmot's U^Ely provides a mechanism to detect and correct these specific deficiencies at generation time.
- **Bizzoni_2023_SentimentalMatters** — (Moderate) Bizzoni uses Hurst exponent and approximate entropy to characterize sentiment arc quality; Wilmot's uncertainty reduction is a related but distinct signal (forward-looking expectation vs. sentiment valence). The two could be combined: Bizzoni's persistence/complexity metrics for global arc quality, Wilmot's U^Ely for local suspense verification.

**Narrative action guidance:**
- **Pei_2024_SWAG** — (Moderate) SWAG's action discriminator selects narrative actions like "add suspense" from a discrete vocabulary; Wilmot's U^Ely could serve as the reward signal or validation metric for whether the "add suspense" action actually increased suspense in the generated text.
- **Zhu_2023_E2EStoryPlotGenerator** — (Moderate) Zhu trains aspect-specific reward models including one for "suspense"; Wilmot's U^Ely provides a theoretically-grounded, validated suspense signal that could replace or augment Zhu's learned reward model.

**Turning point and structure detection:**
- **Troiano_2024_CLAUSEATLAS** — (Moderate) Troiano finds label entropy spikes at narrative turning points; Wilmot finds suspense peaks at turning points. These are different operationalizations of the same phenomenon (structural discontinuity at key narrative moments) and could cross-validate each other.
