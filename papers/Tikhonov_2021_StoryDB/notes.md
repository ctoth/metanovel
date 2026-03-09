# StoryDB: Broad Multi-language Narrative Dataset

**Authors:** Alexey Tikhonov, Igor Samenko, Ivan P. Yamshchikov
**Year:** 2021
**Venue:** 2nd Workshop on Evaluation and Comparison of NLP Systems (Eval4NLP @ EMNLP 2021)
**DOI/URL:** https://arxiv.org/abs/2109.14396

## One-Sentence Summary
StoryDB provides a cross-lingually indexed corpus of 500+ story plot descriptions per language across 42 languages, extracted from Wikipedia, with genre/topic tags and character catalogs, usable as training data and evaluation benchmarks for narrative classification and generation.

## Problem Addressed
Existing narrative datasets are almost exclusively English-only, very small (493-112K entries), and typically limited to constrained short scenarios rather than full storylines, creating a bottleneck for multilingual narrative NLP research and end-to-end narrative generation experiments.

## Key Contributions
- A multilingual narrative corpus spanning 42 languages (minimum 568, median 2,772, maximum 63,756 stories per language) extracted from Wikipedia plot sections
- Cross-language indexing: every story has a unique ID shared across all languages it appears in, with a plot_matrix.tsv for navigation
- Genre/topic tagging system derived from Wikipedia categories, with both per-language tags and cross-language averaged tag scores
- Character catalog linking characters with Wikipedia pages to their appearances in stories
- RAKE-extracted keywords for every story (plot_rake.tsv)
- Benchmark evaluation on three multilabel tag classification tasks using mDistilBERT, mBERT, and XLM-RoBERTa

## Methodology
1. **Extraction**: Stories extracted from any Wikipedia article containing a sub-header with the word "plot" (in the corresponding language)
2. **Filtering (precision-focused)**:
   - Use English Wikipedia as reference; exclude pages that have a plot section in another language but no corresponding plot section in English Wikipedia
   - Build a cross-language graph where edges connect same-story entries across languages
   - Exclude fully connected components containing more than one entry in the same language (to avoid ambiguity)
3. **Tagging**: For every plot, collect all translated Wikipedia categories across all languages, then match against a manually curated tag list to assign genre/topic tags
4. **Tag scoring**: For each story, count how many languages assign a given tag, divide by total languages the story appears in, yielding a [0,1] score per tag
5. **Character extraction**: If a character with an individual Wikipedia page is mentioned in a story, save that character's description alongside the story ID and language

## Key Equations

No novel equations. Tag score formula:

$$
\text{tag\_score}(s, t) = \frac{\text{count of languages where story } s \text{ has tag } t}{\text{total languages in which story } s \text{ appears}}
$$

Where: $s$ = story, $t$ = tag, score is in $[0, 1]$.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Number of languages | 42 | All with 500+ stories |
| Median stories per language | 2,772 | |
| Maximum stories per language | 63,756 | English |
| Minimum stories per language | 568 | |
| Top 10 tags used for evaluation | drama, comedy, television, fiction, series, action, thriller, black-and-white, science fiction, horror | 'film' excluded as redundant |
| Task A training size | 16,000 plots (2,000 per language x 10 languages) | |
| Task B training size | 1,600 plots per language | |
| Task C training size | 1,200 plots per language | 1,500 overlapping plots in 6 languages |

## Implementation Details
- **Dataset structure**: TSV files per language (e.g., `hy_plots.tsv` for Armenian), each with fields: ID, Lang, Link, Title, Text, Categories
- **Index files**: `plot_matrix.tsv` (cross-language navigation), `ID_lang_tag.tsv` (per-language tags), `ID_tag_average.tsv` (averaged tag scores), `plot_rake.tsv` (keywords)
- **Character catalog**: Separate TSV files linking character Wikipedia descriptions to story IDs and languages
- **Language codes**: ISO 639-1 two-letter codes used as filename prefixes
- **Data availability**: Google Drive link provided, plus filtering pipeline code for reproducibility
- **Loss function for evaluation**: Binary cross-entropy over tag vectors (multilabel, unbalanced dataset)
- **Models used**: mBERT (bert-base-multilingual-cased), mDistilBERT (distilbert-base-multilingual-cased), XLM-RoBERTa (xlm-roberta-base)

## Figures of Interest
- **Fig 1 (page 3):** t-SNE visualization of story tag space showing genre cluster centroids (animated, anime, horror, drama, comedy, western, documentary, etc.) -- demonstrates rich topical variation
- **Fig 2 (page 5):** Bar chart of story counts per language -- English dominates at ~63K, followed by French (~28K), Italian, Russian, German (~25K), with a long tail of 20+ languages at 3K+

## Results Summary

**Task A** (multilingual tag classification, mixed training):
- Hamming Score: mDistilBERT 0.47, mBERT 0.50, XLM-RoBERTa 0.50
- Multilabel Accuracy: mDistilBERT 0.31, mBERT 0.33, XLM-RoBERTa 0.33
- Per-tag AUC-ROC ranges from 0.62 (Black and White, XLM-R) to 0.81 (Fiction and Sci-Fi, XLM-R)

**Task B** (cross-lingual transfer, train on one language, test on another):
- Same-language accuracy highest on diagonal (0.21-0.51)
- Cross-lingual transfer drops significantly but tends to be better within language families
- Best same-language: French (0.51 with mBERT)

**Task C** (cross-lingual with overlapping plots only):
- Performance somewhat better than Task B when plots overlap across languages
- Limited to 1,500 plots in 6 languages
- Demonstrates dataset can be used for controlled cross-lingual narrative ablation experiments

## Limitations
- Stories are Wikipedia plot summaries, not full narratives -- they are plot descriptions, typically a few paragraphs
- English-centric filtering: stories without an English Wikipedia plot section are excluded, biasing toward globally known narratives
- Tag quality depends on Wikipedia category consistency across languages (varies)
- No evaluation of actual narrative generation -- only classification benchmarks
- Character catalog quality depends on Wikipedia entity linking, which varies by language
- Dataset will drift as Wikipedia is updated (mitigated by publishing the pipeline code)

## Testable Properties
- Every story ID must appear in at least two languages (cross-language indexing requirement)
- Tag scores must be in [0, 1] for every story-tag pair
- No fully connected component in the story graph should contain more than one entry in the same language (preprocessing invariant)
- Every language in the dataset must have 500+ stories (stated minimum threshold)
- Filename prefix must be a valid ISO 639-1 code

## Relevance to Project
StoryDB is a potential data source for narrative research: its cross-language plot summaries with genre tags could serve as training data for genre-conditioned story planning, as evaluation benchmarks for narrative classification, or as a source of structured plot summaries for studying narrative patterns across cultures. However, the stories are Wikipedia plot summaries (not full narratives), so they are most useful for outline-level or premise-level work rather than full story generation. The genre tagging system and cross-language alignment could inform genre-specific planning scaffolds like those in Lima_2024_MultigenreStoryComposition.

## Open Questions
- [ ] What is the average length (in words/tokens) of stories across languages? Not reported.
- [ ] How current is the dataset? Wikipedia evolves -- when was the extraction snapshot taken?
- [ ] Are the character descriptions full Wikipedia articles or just introductory paragraphs?
- [ ] How does tag coverage vary across languages? Some languages may have very sparse tagging.

## Related Work Worth Reading
- Mostafazadeh et al. (2016) - ROCStories corpus of 50k five-sentence commonsense stories
- Kar et al. (2018) - MPST: 14K movie plot synopses with tags
- WikiPlots (Riedl) - 112,936 story plots from English Wikipedia (direct predecessor)
- Rashkin et al. (2020) - PlotMachines: outline-conditioned generation with dynamic plot state tracking
- Fan et al. (2019) - Strategies for structuring story generation (predicate-argument + hierarchical approaches)
- Reiter et al. (2014) - NLP-based cross-document approach to narrative structure discovery

## Collection Cross-References

### Already in Collection
None of the cited papers are currently in the collection.

### New Leads (Not Yet in Collection)
- Mostafazadeh et al. (2016) - ROCStories corpus -- foundational commonsense story dataset, widely cited
- Kar et al. (2018) - MPST dataset -- movie plot synopses with tags, similar domain
- Rashkin et al. (2020) - PlotMachines -- outline-conditioned generation with plot state tracking, directly relevant to narrative planning
- Fan et al. (2019) - Strategies for structuring story generation -- hierarchical generation approaches

### Supersedes or Recontextualizes
- None. This is a dataset paper that extends WikiPlots to multilingual settings but does not supersede any paper in the collection.
