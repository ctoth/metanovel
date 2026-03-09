# Revisiting Readability: A Unified Framework for Predicting Text Quality

**Authors:** Emily Pitler, Ani Nenkova
**Year:** 2008
**Venue:** EMNLP 2008 (Proceedings of the 2008 Conference on Empirical Methods in Natural Language Processing)
**DOI/URL:** https://aclanthology.org/D08-1020/

## One-Sentence Summary
Provides the first empirical study combining lexical, syntactic, entity coherence, and discourse relation features to predict human readability judgments, demonstrating that discourse relations and vocabulary are the strongest individual predictors while the combination of all feature classes achieves 88.88% pairwise ranking accuracy.

## Problem Addressed
Prior readability research focused on single factors (vocabulary difficulty, syntactic complexity) aimed at grade-level classification. No unified computational model existed that analyzed the relative importance and interaction of multiple linguistic factors -- vocabulary, syntax, cohesion, entity coherence, and discourse relations -- for predicting perceived text quality among competent adult readers.

## Key Contributions
- First empirical demonstration that discourse relations are strongly associated with perceived text quality
- First unified model combining lexical, syntactic, entity coherence, and discourse features for readability prediction
- Shows that traditional surface readability metrics (words/sentence, characters/word) are NOT good predictors for adult-level text
- Establishes that readability prediction and readability ranking are distinct tasks requiring different feature combinations
- Demonstrates that discourse relations are the most robust feature class across both prediction and ranking tasks

## Methodology
- Corpus: 30 Wall Street Journal articles from Penn Treebank / Penn Discourse Treebank
- Human ratings: At least 3 college students per article, 1-5 Likert scale on "how well-written is this article?" (plus 3 other questions that correlated so highly they were collapsed into this one)
- Rating statistics: Range 1.5-4.33, mean 3.2008, SD 0.7242, median 3.286
- Analysis: Pearson correlation for individual feature analysis, best-subset linear regression (R's leaps package) for combined prediction, SVM (WEKA SMO, linear kernel) with 10-fold cross-validation for pairwise ranking
- 243 pairwise examples formed from article pairs differing by >= 0.5 on the 1-5 scale

## Key Equations

### Unigram Language Model (Vocabulary)

Article probability:

$$\prod_w P(w|M)^{C(w)}$$

Log likelihood:

$$\sum_w C(w) \log(P(w|M))$$

Where: $P(w|M)$ = probability of word type $w$ under background corpus $M$, $C(w)$ = count of $w$ in article. Biased toward shorter articles (compensated by including article length as additional regression variable).

### Discourse Relation Multinomial Model

$$P(n) \frac{n!}{x_1! \ldots x_k!} p_1^{x_1} \ldots p_k^{x_k}$$

Log likelihood:

$$\log(P(n)) + \log(n!) + \sum_{i=1}^{k} (x_i \log(p_i) - \log(x_i!))$$

Where: $P(n)$ = probability of article having $n$ discourse relations (MLE from PDTB), $x_i$ = count of relation type $i$, $p_i$ = probability of relation type $i$ from PDTB. Advantage over unigram: handles articles with zero relations via $P(N=0)$.

### Cosine Similarity (Cohesion)

$$\cos(s,t) = \frac{s \cdot t}{|s| |t|}$$

Where: $s$, $t$ are tf-idf vectors of adjacent sentences (document frequency from WSJ corpus).

## Parameters

| Name | Symbol | Default | Notes |
|------|--------|---------|-------|
| Avg characters/word | baseline | - | r = -.0859, p = .6519 (NOT significant) |
| Avg words/sentence | baseline | - | r = .1637, p = .3874 (NOT significant) |
| Max words/sentence | baseline | - | r = .0866, p = .6489 (NOT significant) |
| Article length (words) | F7 | - | r = -.3713, p = .0434 (significant, longer = worse) |
| Log likelihood WSJ | F5 | - | r = .3723, p = .0428 (significant) |
| Log likelihood NEWS | F6 | - | r = .4497, p = .0127 (significant) |
| LL + length, NEWS | - | - | r = .6359, p = .0002 (strongest vocabulary predictor) |
| Avg parse tree height | F1 | - | r = -.0634, p = .7439 (NOT significant individually, but appears in best 5+ feature models) |
| Avg noun phrases/sent | F2 | - | r = .2189, p = .2539 (NOT significant) |
| Avg verb phrases/sent | F3 | - | r = .4213, p = .0228 (significant, surprising positive correlation) |
| Avg SBARs/sent | F4 | - | r = .3405, p = .0707 (marginal, positive -- subordination helps for adult readers) |
| Avg cosine overlap | F8 | - | r = -.1012, p = .5947 (NOT significant) |
| Avg word overlap | F9 | - | r = -.0531, p = .7806 (NOT significant) |
| Avg noun+pronoun overlap | F10 | - | r = .0905, p = .6345 (NOT significant alone, appears in best 5+ models) |
| Avg pronouns/sent | F11 | - | r = .2381, p = .2051 (NOT significant alone, appears in best 8-feature model) |
| Avg definite articles/sent | F12 | - | r = .2309, p = .2196 (NOT significant) |
| Discourse relation LogL | F13 | - | r = .4835, p = .0068 (strongest individual predictor) |
| # discourse relations | F14 | - | r = -.2729, p = .1445 (NOT significant alone) |
| Explicit relations only | F15 | - | r = .1528, p = .4203 (NOT significant) |
| Implicit relations only | F16 | - | r = .2403, p = .2009 (NOT significant) |
| Entity grid transitions | F17-F32 | - | 16 features (S/O/X/N pairs), none individually significant |

## Implementation Details

### Feature Classes (6 total)
1. **Baseline surface**: chars/word, words/sentence, max words/sentence, article length
2. **Vocabulary**: unigram log likelihood under WSJ and NEWS language models (with Laplace smoothing, stoplist)
3. **Syntax**: parse tree height, NP count, VP count, SBAR count (from Penn Treebank parses)
4. **Lexical cohesion**: cosine overlap, word overlap, noun+pronoun overlap between adjacent sentences; pronoun and definite article density
5. **Entity coherence**: 16 entity grid transition probabilities (Barzilay & Lapata 2008, Brown Coherence Toolkit)
6. **Discourse relations**: multinomial log likelihood over PDTB relation types (explicit/implicit/AltLex/EntRel/NoRel with Expansion/Comparison/Contingency/Temporal senses)

### Best Regression Models (by number of features)
- 1 feature: F13 (discourse LogL), R^2 = 0.2662
- 2 features: F6 + F7, R^2 = 0.4351
- 3 features: F6 + F7 + F13, R^2 = 0.5029
- 4 features: F6 + F7 + F13 + F14, R^2 = 0.6308
- 5 features: F1 + F6 + F7 + F10 + F13, R^2 = 0.6939
- 8 features: F1 + F6 + F7 + F10 + F11 + F13 + F19 + F30, R^2 = 0.776

### SVM Ranking Results (10-fold CV, 243 pairwise examples)
- ALL features: 88.88%
- Grid only: 79.42%
- Discourse only: 77.36%
- Syntax only: 74.07%
- Vocab only: 66.66%
- Length only: 65.84%
- Cohesion only: 64.60%
- Removing syntax causes biggest drop (88.88% -> 82.71%)
- Removing cohesion actually IMPROVES performance (88.88% -> 89.30%)

## Figures of Interest
- **Table 1 (p. 189):** Baseline features -- none significant except article length
- **Table 6 (p. 192):** Discourse features -- LogL of discourse relations is strongest single predictor (r = .4835)
- **Table 7 (p. 193):** SVM ranking accuracy -- full feature ablation study

## Results Summary
- Discourse relation log likelihood is the single strongest predictor of readability (r = .4835)
- Vocabulary (NEWS language model) is second strongest (r = .4497)
- Traditional surface metrics (words/sentence, characters/word) are NOT significant for adult text
- Average VP count per sentence is a significant positive predictor (r = .4213) -- more VPs = more readable
- Entity grid features are weak individually but strong collectively (79.42% ranking accuracy as a class)
- Combined model explains 77.6% of variance (R^2) and achieves 88.88% pairwise ranking accuracy
- Syntax removal causes the largest drop in ranking accuracy despite weak individual correlations
- The proportion of explicit vs. implicit relations matters but neither alone is sufficient

## Limitations
- Very small corpus (30 articles, 29 with parse trees)
- Only Wall Street Journal text -- a single genre/domain
- Uses gold-standard discourse annotations from PDTB (no robust automatic discourse parser available at time of writing)
- Explicit discourse relations alone are not sufficient predictors (disappointing since they're easier to detect automatically)
- Readability assessed by college students only -- one demographic
- All four rating questions collapsed into one ("how well-written") because answers correlated -- may lose nuance

## Testable Properties
- Articles with higher vocabulary log likelihood under a general news language model should be rated more readable (positive correlation)
- Articles with more verb phrases per sentence should be rated more readable (positive correlation, r = .4213)
- Longer articles should be rated less readable (negative correlation, r = -.3713)
- Average words/sentence and characters/word should NOT be significant predictors for adult-level text
- Discourse relation log likelihood should correlate more strongly with readability than any single surface metric
- Entity grid S-S transitions (same subject in adjacent sentences) should be negatively correlated with readability (counterintuitive vs. centering theory)
- Removing syntax features from a combined model should cause the largest accuracy drop in ranking tasks

## Relevance to Project
This paper provides empirically validated features for evaluating the readability and perceived quality of generated text. For a story generation system:
- **Evaluation**: The feature hierarchy (discourse > vocabulary > VPs > length) provides a principled basis for automated quality assessment of generated narratives
- **Discourse awareness**: The finding that discourse relations are the strongest predictor directly supports the importance of explicit discourse planning in story generation (connecting to PDTB-style connectives and relations)
- **Anti-patterns**: The finding that surface metrics don't predict quality for adult readers means Flesch-Kincaid and similar measures are insufficient for evaluating generated fiction
- **Entity coherence**: Entity grid features are weak individually but powerful collectively, supporting the use of entity tracking systems (SCORE, FACTTRACK) as quality signals
- **VP density**: The positive correlation of VP count with readability suggests generated text should favor action-rich, multi-predicate sentences over choppy simple sentences

## Open Questions
- [ ] How well do these findings transfer from news articles to fiction/narrative text?
- [ ] With modern NLP, can discourse relations be automatically detected well enough to use as readability features?
- [ ] Does the VP-readability correlation hold for creative writing, or is it specific to journalistic prose?
- [ ] Would these features work as reward signals in an RL-based story generation system?

## Cross-References in Collection
- **Ashok_2013_SuccessWithStyle** -- Cites this paper; applies readability and style features to predict book success
- **Lee_2024_WritingPath** -- Cites this paper; uses readability evaluation in their CheckEval framework
- **Ouyang_2014_NarrativeStructureDetection** -- Cites other Pitler & Nenkova work on discourse connectives

## Related Work Worth Reading
- Barzilay and Lapata 2008 -- Entity-based coherence model (entity grids used here)
- Prasad et al. 2008 -- Penn Discourse Treebank 2.0 (source of discourse annotations)
- Halliday and Hasan 1976 -- Cohesion in English (theoretical foundation for cohesion features)
- Grosz, Joshi, and Weinstein 1995 -- Centering theory (foundation for entity coherence)
