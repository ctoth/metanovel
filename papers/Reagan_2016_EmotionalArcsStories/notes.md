# The emotional arcs of stories are dominated by six basic shapes

**Authors:** Andrew J. Reagan, Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, Peter Sheridan Dodds
**Year:** 2016
**Venue:** EPJ Data Science (arXiv: 1606.07772)
**DOI/URL:** https://arxiv.org/abs/1606.07772

## One-Sentence Summary
Computational analysis of 1,327 Project Gutenberg fiction books using sentiment time series and three independent methods (SVD, hierarchical clustering, SOM) identifies six core emotional arc shapes that serve as building blocks for all complex narrative trajectories, with certain arc shapes correlating with greater story popularity.

## Problem Addressed
Previous theories of story shapes (Vonnegut, Booker, Foster-Harris, Tobias, Polti) were qualitative and hand-coded. This paper provides the first large-scale computational evidence that stories cluster into a small number of emotional arc archetypes, testing whether data supports the theoretical claims from folkloristics and narratology.

## Key Contributions
- Identifies exactly six core emotional arcs from data using three independent methods
- Provides mathematical representation of emotional arcs as sentiment time series
- Shows that specific arc shapes correlate with story popularity (downloads)
- Validates Vonnegut's informal hypothesis with computational evidence
- Provides a reusable methodology for extracting emotional arcs from any text

## The Six Emotional Arcs

1. **"Rags to riches"** (rise) -- steady emotional rise throughout the story
   - SVD Mode 1, positive coefficients
   - Characteristic stories: *The Winter's Tale*, Oscar Wilde's *Art and Morality*
   - Captures ~30% of variance (combined with its negation)

2. **"Tragedy" / "Riches to rags"** (fall) -- steady emotional decline
   - SVD Mode 1, negative coefficients (negation of arc 1)
   - Characteristic stories: *Lady Susan*, *Warlord of Kor*

3. **"Man in a hole"** (fall-rise) -- things get worse then recover
   - SVD Mode 2, positive coefficients
   - Characteristic stories: *The Magic of Oz*, *Children of the Frost*
   - Vonnegut's most famous example

4. **"Icarus"** (rise-fall) -- things improve then collapse
   - SVD Mode 2, negative coefficients (negation of arc 3)
   - Characteristic stories: *Shadowings*, *Battle-Pieces and Aspects of the War*

5. **"Cinderella"** (rise-fall-rise) -- fortune, loss, then recovery
   - SVD Mode 3, positive coefficients
   - Characteristic stories: *Mystery of the Hasty Arrow*, *Through the Magic Door*

6. **"Oedipus"** (fall-rise-fall) -- misfortune, brief hope, then final fall
   - SVD Mode 3, negative coefficients (negation of arc 5)
   - Characteristic stories: *This World is Taboo*, *Old Indian Days*, *The Evil Guest*

## Methodology

### Emotional Arc Construction
1. Take a book of N words
2. Apply a sliding window of size $N_w = 10{,}000$ words
3. For each window position, compute average happiness score using the labMT sentiment dictionary (Hedonometer)
4. Generate $n$ sentiment scores forming the emotional arc time series
5. Normalize all arcs to the same length for cross-book comparison
6. Subtract the mean from each arc before analysis

### Segment Length Formula
The number of points in the time series:

$$N_s = \frac{N - (N_w + 1)}{n}$$

for $N$ the length of the book in words and $n$ the number of points in the time series. The overlap between samples is set to $(N - k - 1)/l$ where $k$ is the sample length and $l$ is the desired time series length.

### Average Happiness Score (Eq. C1)

$$h_{\text{avg}}(T) = \frac{\sum_{i=1}^{N} h_{\text{avg}}(w_i) \cdot f_i(T)}{\sum_{i=1}^{N} f_i(T)} = \sum_{i=1}^{N} h_{\text{avg}}(w_i) \cdot p_i(T)$$

Where:
- $w_i$ = words in the dictionary
- $h_{\text{avg}}(w_i)$ = sentiment score for word $w_i$ from labMT dictionary
- $f_i(T)$ = frequency of word $w_i$ in text window $T$
- $p_i(T) = f_i(T) / \sum_{i=1}^{N} f_i(T)$ = normalized frequency

### Three Analysis Methods

**1. SVD (Singular Value Decomposition)**
- Story matrix $A$ (rows = books, columns = time points in emotional arc)
- $A = U \Sigma V^T = W V^T$ where $W = U\Sigma$
- Right singular vectors ($V^T$ rows) = the modes (arc shapes)
- $W$ columns = coefficients mapping each book onto each mode
- First 12 modes explain 80% (mean-centered) / 94% (raw) of variance
- First 6 modes chosen as core arcs (higher modes contribute little and don't align with clustering)

**2. Hierarchical Clustering (Ward's method)**
- Distance function: $D(b_i, b_j) = l^{-1} \sum_{t=1}^{l} |b_i(t) - b_j(t)|$ (mean-centered books, L1 distance over time)
- Ward's minimum variance method to build dendrogram
- Cut at various linkage thresholds (C2=5121, C4=3495, C8=2066) to examine cluster structure
- First four of six arcs appear among the eight most different clusters
- "Man in a hole" accounts for 30% of corpus; "Tragedy" 32%; "Rags to riches" 5%; "Oedipus" 31%

**3. Self-Organizing Map (SOM)**
- 8x8 grid (64 nodes), 5% of books (~66 books) for training
- Connected on a square grid, winner-take-all with scaling functions for distance and magnitude
- Neighborhood function: $\text{Nbdl}_k(i) = \{j \in \mathcal{N} \mid D(k,j) < \sqrt{N} \cdot (i+1)^{\alpha}\}$
- Learning adaptation: $f(i) = (i+1)^{\beta}$, $\alpha = -0.15$, $\beta = -0.15$
- Seven spatially coherent groups found on the 2D map, with five matching the emotional arc types
- B-Matrix shows clear spatial clustering

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Sliding window size | $N_w$ | words | 10,000 | -- | Minimum for meaningful sentiment scores |
| Book length minimum | -- | words | 20,000 | -- | Filter criterion |
| Book length maximum | -- | words | 100,000 | -- | Filter criterion |
| Minimum downloads | -- | count | 40 (tested at 10, 20, 40, 80) | 10-80 | Results stable across thresholds |
| SOM grid size | -- | nodes | 8x8 (64) | -- | ~5% of corpus per node |
| SOM learning rate alpha | $\alpha$ | -- | -0.15 | -- | Neighborhood decay |
| SOM learning rate beta | $\beta$ | -- | -0.15 | -- | Adaptation decay |
| SVD modes retained | -- | count | 6 | 1-12 | First 6 chosen; 12 explain 80%/94% |
| Number of books in corpus | $N$ | count | 1,327 | -- | After filtering from 51,250 Gutenberg |

## Implementation Details

### Corpus Filtering Pipeline
1. Start: 51,250 Project Gutenberg eBooks
2. Filter to Library of Congress Class "Fiction": 18,561
3. Filter for English only, 20k-100k words, >40 downloads, remove collections/poems/etc.: 1,385
4. After removing front/back matter via regex pattern matching: 1,327 usable books

### Front/Back Matter Removal
- Front: Match "START OF THIS PROJECT GUTENBERG EBOOK" or "START OF THE PROJECT GUTENBERG EBOOK"
- Back: Match "END OF THIS/THE PROJECT GUTENBERG EBOOK", or check last 25% for declining line lengths, or take first 90%
- Regex for chapter detection validates: matches 98.9% of books

### Sentiment Tool
- labMT dictionary (Hedonometer) -- dictionary-based sentiment scoring
- Chosen for lexical coverage and ability to generate meaningful word shift graphs
- 10,000 words minimum for meaningful sentiment scores
- Mean-center each arc before comparing across books

### Null Model Validation
- Compare real story arcs against two null models:
  - "Word salad": randomly shuffled words from the book
  - "Nonsense": 2-gram Markov chain model trained on the book
- Real stories produce structured arcs; null models produce flat/noisy signals
- SVD spectrum flatter for null models (higher modes appear faster, total = 45% vs real story variance)
- Hierarchical clustering: lower final linkage cost for null (1400 vs 7000)
- SOM: winning nodes lack coherent structure for null models

## Figures of Interest
- **Fig 1 (page 2):** Schematic of sliding window emotional arc construction method
- **Fig 2 (page 3):** Annotated emotional arc of Harry Potter and the Deathly Hallows -- shows how sub-narratives create complex arc from simple building blocks
- **Fig 3 (page 5):** Top 12 SVD modes with singular value weighting and coefficient distributions
- **Fig 4 (page 6):** First 3 SVD modes with closest 20 books overlaid, plus negations -- the six core arcs visualized
- **Fig 5 (page 7):** Dendrogram from hierarchical clustering with 60 leaf clusters and silhouette coefficients
- **Fig 6 (page 8):** SOM results -- 8x8 grid showing spatial clustering of arc types
- **Fig 7 (page 9):** Download statistics table for stories by SVD mode -- KEY RESULT showing arc-popularity relationship
- **Fig S2 (page S3):** Complete workflow infographic showing the entire pipeline
- **Fig S3 (page S4):** Extended download statistics for all modes with >0.5% of books

## Results Summary

### Arc Popularity (Downloads)
From Fig. 7, the most successful arcs by download statistics:
- **"Icarus" (-SV 2)**: Highest median downloads among the core six (97.0), mean 251.6, 18.7% above average
- **"Oedipus" (-SV 3)**: Second highest median (94.0), mean 361.5, 16.5% above average
- **"Man in a hole" (SV 2 sequential)** and **"Cinderella" (SV 4)**: Both polarities show markedly higher median downloads
- The first four modes (which contain the most books) are NOT the most popular
- Complex arcs (modes 3-4) tend to be more popular than simple arcs (mode 1)

### Variance Explained
- Mode 1 (Rags to riches / Tragedy): ~30% of variance
- First 12 modes: 80% mean-centered, 94% raw
- Less than 10 modes needed to reconstruct arcs "to a degree of accuracy visible to the eye"

### Cluster Distribution (from hierarchical clustering)
- "Man in a hole": 30% of Gutenberg corpus
- "Tragedy": 32%
- "Rags to riches": 5%
- "Oedipus": 31%

## Limitations
- Emotional arc is NOT plot -- distinct concept (fabula vs syuzhet); the same emotional arc can arise from very different plots
- labMT dictionary approach is coarse; cannot capture irony, subtext, or complex sentiment
- Corpus limited to Project Gutenberg (pre-1923 public domain works predominantly)
- Downloads are a rough proxy for success; not the same as sales, cultural influence, or literary quality
- 10,000-word window smooths out fine-grained emotional shifts
- Books filtered to 20k-100k words, excluding both short stories and very long novels
- The six arcs are building blocks; real stories are often compositions of multiple arcs

## Testable Properties
- Any sentiment time series from a real story should have more structured SVD spectrum than shuffled/null versions
- Projecting a story onto the first 6 SVD modes should capture the dominant emotional trajectory
- The first SVD mode should always capture the most variance (~30%) and represent simple rise or fall
- Higher-order modes should capture progressively less variance
- Complex arcs (2+ turns) should correlate with higher engagement metrics than simple arcs
- Emotional arcs from the same cluster should have low L1 distance: $D(b_i, b_j) = l^{-1} \sum_{t=1}^{l} |b_i(t) - b_j(t)|$
- Null model arcs should cluster with lower linkage cost than real story arcs

## Relevance to Project
This paper provides the foundational framework for emotional arc shapes used by multiple papers in the collection (Tian 2024, Wen 2025). For a story generation system, the six arcs serve as:
1. **Planning scaffolds**: Choose a target arc shape before generating, ensuring the story has deliberate emotional structure
2. **Evaluation metrics**: Compare generated story's sentiment trajectory against the six canonical shapes to assess narrative structure quality
3. **Diversity controls**: Ensure a generation system produces stories across multiple arc types rather than defaulting to one
4. **Popularity optimization**: Bias toward arcs associated with higher engagement (Icarus, Oedipus, Cinderella)
5. **Composition rules**: Complex stories combine multiple arcs; the SVD decomposition provides a mathematical framework for this

The mathematical representation (sentiment time series + SVD projection) is directly implementable as both a generation constraint and an evaluation metric.

## Open Questions
- [ ] How do the six arcs map to modern fiction (post-Gutenberg corpus)?
- [ ] Can the labMT dictionary be replaced with a more nuanced LLM-based sentiment scorer?
- [ ] How do arc shapes interact when composed (nested sub-arcs within chapters)?
- [ ] What is the relationship between arc shape and genre?
- [ ] Does the 10,000-word window size matter for shorter modern novels?

## Related Work Worth Reading
- Vonnegut, K. "Shapes of stories" (YouTube lecture, 1995) [19] -- the original informal hypothesis
- Booker, C. *The Seven Basic Plots* (2006) [24] -- seven narrative structures, partially overlapping
- Jockers, M. "A novel method for detecting plot" (2014) [12] -- hierarchical clustering of plot shapes
- Dodds et al. "Human language reveals a universal positivity bias" PNAS (2015) [28] -- the labMT/Hedonometer methodology
- Reagan et al. "Benchmarking sentiment analysis methods" (2015) [20] -- justification for labMT choice
- Propp, V. *Morphology of the Folktale* (1968) [8] -- foundational folkloristics
- Campbell, J. *The Hero with a Thousand Faces* (2008) [2] -- monomyth structure
- **Tian_2024_LLMHumanLevelNarratives** (in collection) -- uses Reagan's six arcs as framework for analyzing LLM-generated story discourse
- **Wen_2025_EmotionalArcGameLevelGeneration** (in collection) -- uses Reagan's six arcs as structural backbones for procedural narrative generation

## Collection Cross-References

### Already in Collection
- (None of Reagan's cited references are in the collection)

### Cited By (in Collection)
- **Tian_2024_LLMHumanLevelNarratives** -- uses Reagan's six-arc taxonomy as Level 1 (macro story arcs) in a three-level discourse analysis framework; finds LLM stories are homogeneously positive with flat arcs, validating the need for arc-aware generation
- **Wen_2025_EmotionalArcGameLevelGeneration** -- directly uses Reagan's six arc types as structural backbones for branching story DAG generation in games, demonstrating that arc-constrained generation significantly improves player enjoyment

### New Leads (Not Yet in Collection)
- Jockers (2014) -- "A novel method for detecting plot" -- independent computational work on plot shape clustering; comparison point for the SVD methodology
- Booker (2006) -- *The Seven Basic Plots* -- seven narrative structures partially overlapping with the six emotional arcs; operates at plot level rather than emotional trajectory
- Dodds et al. (2015) -- "Human language reveals a universal positivity bias" PNAS -- the labMT/Hedonometer methodology underlying the sentiment analysis

### Conceptual Links (not citation-based)
**Emotional arc as structural constraint:**
- **Xie_2024_SuspensefulStoriesPlanning** -- Xie operationalizes suspense as "declining likelihood of positive outcomes," which corresponds to the falling portion of Reagan's arcs (Tragedy, Icarus, Oedipus). Reagan's arc shapes provide the macro-level trajectory that Xie's suspense mechanisms operate within at the scene level.
- **Lima_2024_MultigenreStoryComposition** -- Lima's five genre-specific narrative patterns (comedy, romance, tragedy, satire, mystery) encode structural stage sequences that produce specific emotional arcs. The romance pattern independently rediscovering Campbell's Monomyth mirrors Reagan's Cinderella arc (rise-fall-rise). The two papers operate at different levels: Reagan identifies emotional shapes, Lima provides genre-grounded stage sequences that produce them.

**Narrative structure analysis:**
- **Troiano_2024_CLAUSEATLAS** -- Troiano's finding that label entropy spikes at key narrative turning points is the clause-level manifestation of what Reagan observes at the macro-level: the inflection points between rise and fall segments in the six arc shapes. Both papers provide computational methods for detecting narrative structure, at different granularities.
- **Tian_2024_LLMHumanLevelNarratives** -- (also cited above) Tian's finding that LLM stories have "homogeneously positive" flat arcs with "compressed turning points" is a direct empirical extension of Reagan's work to LLM-generated text, demonstrating that the arc diversity Reagan found in human fiction is absent in machine fiction.

**Evaluation of narrative diversity:**
- **Xu_2025_EchoesAIPlotDiversity** -- Xu's Sui Generis score measures plot-level uniqueness across LLM generations. Reagan's SVD modes provide a complementary measure: projecting stories onto the six arc modes gives an "emotional diversity" metric that captures a different dimension than Xu's entailment-based approach.

**Arc quality beyond shape:**
- **Bizzoni_2023_SentimentalMatters** -- Bizzoni extends Reagan's arc shape analysis to arc *quality*: using Hurst exponent (persistence) and approximate entropy (complexity) on VADER sentiment arcs from 9,089 novels, shows that the fractal dynamics of emotional trajectories predict GoodReads ratings beyond what stylometric features capture. Reagan identifies *which* shapes exist; Bizzoni provides metrics for *how well-executed* any given arc is. The Hurst exponent is the strongest single sentiment predictor of quality in the filtered corpus (H > 0.5 = persistent, coherent arcs = higher ratings).
