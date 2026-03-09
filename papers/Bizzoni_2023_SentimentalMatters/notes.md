# Sentimental Matters: Predicting Literary Quality with Sentiment Analysis and Stylistic Features

**Authors:** Yuri Bizzoni, Pascale Feldkamp Moreira, Mads Rosendahl Thomsen, Kristoffer L. Nielbo
**Year:** 2023
**Venue:** WASSA 2023 (13th Workshop on Computational Approaches to Subjectivity, Sentiment, & Social Media Analysis)
**DOI/URL:** 10.18653/v1/2023.wassa-1.2

## One-Sentence Summary
Demonstrates that fractal complexity (Hurst exponent) and approximate entropy of sentiment arcs are stronger predictors of literary quality (GoodReads ratings) than traditional stylometric features alone, on a corpus of 9,089 English novels.

## Problem Addressed
Whether sentiment arc dynamics (persistence, complexity, predictability) add predictive power beyond traditional stylometric features (POS frequencies, readability, lexical diversity) for modelling reader appreciation of literary fiction.

## Key Contributions
- First large-scale demonstration (9,089 novels) that adding sentiment arc features improves literary quality prediction across most regression models
- Identification of the Hurst exponent as the single strongest sentiment predictor of quality in the filtered corpus (novels rated >2.5)
- Feature analysis showing that literary quality is associated with an equilibrium between simplicity and diversity at both stylistic and sentiment levels
- Evidence that the bottom 2% of titles (rated <2.5) have distinctly different textual and sentiment profiles, easily separable from the rest

## Methodology
1. **Corpus**: Chicago corpus of 9,089 English-language novels (1880-2000), plus a filtered subset excluding 140 titles rated below 2.5 on GoodReads
2. **Sentiment analysis**: VADER (sentence-level compound scores) to build sentiment arcs for each novel
3. **Feature extraction**: Two categories:
   - **Stylometric**: lexical diversity, text compressibility, 5 readability measures, POS frequencies, syntactic features (subjects, passive auxiliaries, relative clauses)
   - **Sentiment arc**: mean sentiment, std deviation, beginning/ending 10% sentiment, main-to-ending difference, Hurst exponent (on detrended arcs), approximate entropy
4. **Models**: Linear Regression, Ridge, Lasso, ElasticNet, Bayesian Ridge, Huber, Polynomial, PLS, TheilSen -- 5-fold cross-validation
5. **Comparison**: Each model run with and without sentiment features

## Key Equations

The paper does not present novel equations but relies on established measures:

**Hurst exponent** (H): Computed on detrended sentiment arcs. Measures long-term memory/persistence of the time series.
- $H > 0.5$: persistent (trending) -- sentiment tends to continue in the same direction
- $H = 0.5$: random walk
- $H < 0.5$: anti-persistent (mean-reverting)

**Approximate Entropy** (ApEn): Measures complexity/irregularity of the sentiment time series -- likelihood that patterns will NOT repeat.

Both computed on VADER compound sentiment scores at sentence level.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Corpus size | N | novels | 9,089 | - | Chicago corpus, English, 1880-2000 |
| Filtered corpus size | N_f | novels | ~8,900 | - | Excluding 140 titles rated <2.5 |
| Low-rating threshold | - | GoodReads stars | 2.5 | - | Bottom ~2% of corpus |
| Sentiment tool | - | - | VADER | - | Sentence-level compound score |
| Beginning segment | - | % of arc | 10% | - | First 10% of sentences |
| Ending segment | - | % of arc | 10% | - | Last 10% of sentences |
| Cross-validation | k | folds | 5 | - | k-fold CV |
| Avg. corpus rating | - | stars | 3.74 | 1.0-5.0 | Across all titles |

## Implementation Details

### Sentiment Arc Construction
1. Apply VADER to each sentence, extract compound score
2. Plot scores as time series (x = sentence index, y = compound score)
3. Extract simple features: mean, std dev, beginning 10% mean, ending 10% mean, (main mean - ending mean)
4. Compute Hurst exponent on **detrended** version of arc
5. Compute Approximate Entropy on arc

### Feature Categories (Complete List from Appendix)
**Readability measures**: Flesch Reading Ease, Flesch-Kincaid Grade Level, SMOG, Automated Readability Index, New Dale-Chall
**Stylometric features**: Lexical diversity, text compressibility, sentence length
**Syntactic features**: Verb/noun/adjective/adverb/pronoun frequency, punctuation frequency, stopword frequency, nominal subject frequency, auxiliary frequency, passive auxiliary frequency, relative clause modifier frequency, negation modifier frequency
**Simple sentiment arc features**: Mean sentiment, std deviation sentiment, ending sentiment, beginning sentiment, difference between main and ending
**Sentiment arc measures**: Hurst exponent, approximate entropy

## Figures of Interest
- **Fig 1 (page 2):** Distribution of GoodReads ratings (peaked around 3.5-4.0) and number of ratings (log-scaled, heavy tail)
- **Fig 2 (page 3):** Sentiment arc of Hemingway's *The Old Man and the Sea* with polynomial fits showing correspondence to narrative events
- **Fig 3 (page 3):** First sentences of Hemingway annotated with VADER -- demonstrates sentence-level annotation quality
- **Fig 4 (page 4):** Real vs predicted ratings for Bayesian Ridge -- shows clear predictability of low-rated novels and reasonable prediction across the 2.5-5.0 range

## Results Summary

### Best Model: Bayesian Ridge
- **Whole corpus**: R2 = 0.24 (with sentiment) vs 0.21 (without sentiment)
- **Filtered corpus**: R2 = 0.07 (with sentiment) vs 0.05 (without sentiment)

### Most Predictive Non-Sentiment Features (Bayesian Ridge)
**Whole corpus** (coefficient sign indicates direction):
- Punctuation freq (-3.261), text compressibility (-2.841), Flesch reading ease (-2.205), stopword freq (-2.100) -- all negative
- Flesch-Kincaid grade level (+1.380), noun freq (+0.941), lexical richness (+0.697) -- positive

**Filtered corpus**: Pronoun freq (-1.419), nominal subject freq (-0.761), lexical richness (+0.602)

### Most Predictive Sentiment Features (Bayesian Ridge)
**Whole corpus**:
- Approximate entropy (-1.500): chaotic, unpredictable arcs = lower ratings
- Mean sentiment (-1.352): lower mean sentiment = lower ratings
- Difference main-ending (+1.152): positive ending shift = higher ratings
- Hurst (-0.649): negative in whole corpus context

**Filtered corpus** (the key finding):
- **Hurst (+0.576)**: strongest single sentiment predictor -- persistent arcs = higher quality
- Std deviation sentiment (+0.214): wider emotional range = higher quality
- Approximate entropy (+0.148): slightly more complex patterns = higher quality (reverses sign from whole corpus)
- Beginning sentiment (-0.169): starting lower = higher quality

### Key Interpretation
Higher-quality novels (when excluding the easily-separable low-rated tail) have:
- **Persistent** sentiment arcs (high Hurst) -- emotional trajectories that maintain coherent direction
- **Dynamic** arcs -- not flat, with broad emotional range (high std dev)
- **Nuanced complexity** -- slightly higher approximate entropy (not chaotic, not repetitive)
- Tend to start lower in sentiment and maintain slightly more positive tone
- Balance of stylistic simplicity and vocabulary diversity

## Limitations
- GoodReads ratings are a noisy proxy for literary quality (reduces diverse preferences to single score)
- Cultural/geographic bias in corpus (strong Anglophone over-representation)
- VADER is a simple lexicon-based tool not specifically designed for literary text
- R2 values are modest (0.07-0.24), indicating these features explain only a fraction of variance
- No genre-level analysis (different genres may have different quality-sentiment relationships)
- Simple regression models chosen for interpretability over predictive power

## Testable Properties

- **Hurst > 0.5 correlates with higher quality**: In the filtered corpus, novels with higher Hurst exponent (more persistent sentiment arcs) should tend to have higher GoodReads ratings
- **Sentiment features improve prediction**: Adding sentiment arc features to stylometric features should increase R2 for most regression models
- **Low-rated novels are separable**: Novels rated below 2.5 should be distinguishable from the rest using textual + sentiment features with high accuracy
- **Ending sentiment matters**: The difference between main arc sentiment and ending sentiment should be positively correlated with ratings (positive ending shift = higher ratings)
- **Approximate entropy has different effects at different quality levels**: In the whole corpus (including very low-rated), high ApEn = low quality; in filtered corpus (>2.5), moderate ApEn = slightly higher quality

## Relevance to Project

This paper provides concrete, computable metrics for evaluating the emotional trajectory quality of generated stories. The Hurst exponent and approximate entropy of sentiment arcs can serve as:
1. **Post-generation quality metrics**: Compute sentiment arc, extract H and ApEn, compare to empirical distributions from the Chicago corpus
2. **Generation constraints**: During story planning, target Hurst values > 0.5 (persistent arcs) and moderate approximate entropy (complex but not chaotic)
3. **Complement to Reagan's 6 arc shapes**: While Reagan_2016 identifies *which* arc shape, this paper identifies *how well-executed* the arc is -- fractal complexity adds a quality dimension orthogonal to shape

Directly extends Reagan_2016_EmotionalArcsStories in the collection by moving from arc shape classification to arc quality measurement.

## Open Questions
- [ ] What are the empirical distributions of Hurst and ApEn values across the 9,089 novels? (Paper gives coefficients but not feature distributions)
- [ ] How do Hurst/ApEn values differ across genres?
- [ ] Would a modern transformer-based sentiment model (instead of VADER) change the results?
- [ ] Can these metrics be computed on chapter-level or scene-level arcs, not just whole-novel arcs?
- [ ] What Hurst values do LLM-generated stories typically produce?

## Collection Cross-References

### Already in Collection
- **Reagan_2016_EmotionalArcsStories** — Bizzoni cites Reagan et al. 2016 for VADER benchmarking methodology. Reagan identifies *which* arc shapes exist; Bizzoni adds *how well-executed* those arcs are via fractal complexity metrics (Hurst, ApEn).

### Cited By (in Collection)
- **Liu_2026_NarrativeTheoryLLMSurvey** — cites this paper in a table on sentiment classification for novels

### New Leads (Not Yet in Collection)
- Bizzoni et al. 2022b — "Fractality of sentiment arcs for literary quality assessment: The case of Nobel laureates" — predecessor paper with Nobel Prize focus, likely contains more methodological detail on Hurst computation
- Hu et al. 2021 — "Dynamic evolution of sentiments in Never Let Me Go" — multifractal analysis (richer than monofractal Hurst); may capture quality signals this paper's single-exponent approach misses
- Bizzoni et al. 2022a — "Fractal sentiments and fairy tales" — tests whether fractal scaling works on shorter texts (fairy tales vs. novels)
- Koolen et al. 2020 — "Literary quality in the eye of the Dutch reader" — alternative quality oracle (Dutch National Reader Survey) for cross-validation

### Conceptual Links (not citation-based)
**Emotional arc quality evaluation:**
- **Tian_2024_LLMHumanLevelNarratives** — Tian diagnoses that LLM stories have "homogeneously positive" flat arcs with compressed turning points. Bizzoni provides the metric to quantify this: LLM-generated stories would be expected to have low Hurst exponents (anti-persistent, chaotic arcs) and/or low standard deviation (flat arcs), both associated with lower quality in Bizzoni's analysis. Together they form diagnosis (Tian) + measurement tool (Bizzoni).
- **Wen_2025_EmotionalArcGameLevelGeneration** — Wen uses Reagan's six arc *shapes* as structural constraints for generation; Bizzoni's Hurst/ApEn metrics could serve as a quality check on the *execution* of those arcs — verifying that the generated arc within each shape has appropriate persistence and complexity, not just the right shape.
- **Xie_2024_SuspensefulStoriesPlanning** — Xie's suspense corresponds to specific sentiment arc dynamics (declining positive sentiment with uncertainty). Bizzoni's finding that higher approximate entropy (in filtered corpus) correlates with quality aligns with Xie's goal: generating arcs that are complex and not fully predictable, while maintaining persistence (Hurst > 0.5).

**Stylometric quality prediction:**
- **Ashok_2013_SuccessWithStyle** — Both papers predict literary success from textual features, but at different levels: Ashok uses POS distributions, n-grams, and syntactic complexity on Gutenberg books; Bizzoni adds sentiment arc dynamics on a much larger corpus (9,089 vs ~800 novels) with GoodReads ratings instead of download counts. The two feature sets are complementary — Ashok's finding that successful novels favor nouns/adjectives over verbs/adverbs aligns with Bizzoni's finding that pronoun and adverb frequency negatively predict quality.

## Related Work Worth Reading
- Bizzoni et al. 2022b - "Fractality of sentiment arcs for literary quality assessment: The case of Nobel laureates" -- predecessor paper with Nobel Prize focus
- Hu et al. 2021 - "Dynamic evolution of sentiments in Never Let Me Go: Insights from multifractal theory" -- multifractal analysis of single novel
- Bizzoni et al. 2022a - "Fractal sentiments and fairy tales" -- fractal scaling as predictor of quality in Andersen's fairy tales
- Reagan et al. 2016 - Benchmarking sentiment analysis for large-scale texts (also uses VADER)
