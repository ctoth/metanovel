# SummScreen: A Dataset for Abstractive Screenplay Summarization

**Authors:** Mingda Chen, Zewei Chu, Sam Wiseman, Kevin Gimpel
**Year:** 2022
**Venue:** ACL 2022
**DOI/URL:** https://arxiv.org/abs/2104.07091

## One-Sentence Summary

SummScreen provides a large-scale dataset of TV series transcripts paired with human-written episode recaps, along with entity-centric evaluation metrics for measuring character overlap and character relation overlap in generated summaries.

## Problem Addressed

Existing abstractive summarization datasets do not adequately cover narrative text where plot details are communicated indirectly through character dialogue, scattered across long transcripts, and interleaved with non-plot content (character development, humor, scene descriptions). No prior dataset combines long source inputs, large numbers of speakers, dialogue-centric content, and entity-focused narrative summarization at scale.

## Key Contributions

- **SummScreen dataset**: 26.9k instances of TV series transcript-recap pairs from two sources: ForeverDreaming (FD, community-contributed transcripts from 88 shows across 22+ genres) and TVMegaSite (TMS, 10 soap opera shows with 22,503 episodes)
- **Entity-centric evaluation metrics**: Bag of Characters (BoC) precision/recall measuring character name overlap, and Bag of Character Relations (BoR) precision/recall measuring co-occurrence of character pairs between generated and reference summaries
- **Comprehensive benchmarking**: Neural models (Longformer encoder-decoder), nearest neighbor extractive models (BM25, ROUGE-based), and hybrid models (nearest neighbor content selection + abstractive generation)
- **Anonymized dataset variant**: Character names replaced with random IDs to reduce memorization of character-specific behaviors, shown to improve rare entity handling
- **Qualitative analysis of dataset challenges**: Plot information expressed indirectly through dialogue, information scattered across wide transcript ranges, multiple parallel subplots, non-plot content that must be filtered

## Methodology

### Data Sources
- **ForeverDreaming (FD)**: 88 TV shows, 4,348 episodes. Community-contributed transcripts with dialogue utterances, speaker names, and scene/action descriptions. Recaps sourced from the same site.
- **TVMegaSite (TMS)**: 10 soap opera shows, 22,503 episodes. Transcripts from TV MegaSite. Recaps from Wikipedia and TVMaze.

### Dataset Construction Filters
1. **Character overlap ratio**: Overlap of TV show characters appearing in both recap and transcript must exceed 85%
2. **Speaker information threshold**: Transcript must have >100 lines with speaker information (character utterances with colon-delimited speaker names in first 8 tokens)

### Dataset Splits
- FD: Train 66 shows, Dev 78 episodes, Test 81 episodes (roughly 10:1:1 ratio)
- TMS: Train 18,915, Dev 1,795, Test 1,793

### Modeling Approaches

1. **Neural Model**: Longformer encoder (1-layer, max 14,336 tokens) with standard transformer decoder (12-layer, 1,024 hidden units). Encodes transcript with special [EOS] tokens appended to each line, linearized, with only [EOS] token vectors passed to decoder.

2. **Nearest Neighbor Models (NNM)**:
   - **Transcript-to-transcript (NNM-t2t)**: Query = test transcript, candidates = training transcripts, retrieve by BM25, return corresponding recap
   - **Recap-to-transcript (NNM-r2t)**: Query = each recap sentence, candidates = transcript lines, concatenate nearest neighbor lines as extractive summary (oracle approach using gold recap)
   - **Recap-to-recap (NNM-r2r)**: Query = recap, candidates = other recaps (also oracle)

3. **Hybrid Models**: Use NNM-r2t to select salient transcript content, then fine-tune BART-large on the selected (shorter) content for abstractive generation. Max sequence length 1,024 for BART.

### Evaluation Metrics

**Generic metrics**: BLEU, ROUGE-1, ROUGE-2, ROUGE-L (averaged as "generic avg")

**Entity-centric metrics**:
- Bag of Characters precision (BoC-p) and recall (BoC-r)
- Bag of Character Relations precision (BoR-p) and recall (BoR-r)

## Key Equations

### Bag of Characters (BoC) Precision

$$
\text{BoC-p} = \frac{|f(\text{generation}) \cap f(r)|}{|f(\text{generation})|}
$$
(Eq. 1)

Where $f$ extracts the bag of character names from text via string matching against automatically extracted character name lists. $\cap$ computes intersection, $|\cdot|$ returns bag size, and $r$ is the gold standard recap.

### Bag of Characters (BoC) Recall

$$
\text{BoC-r} = \frac{|f(\text{generation}) \cap f(r)|}{|f(r)|}
$$
(Eq. 2)

### Bag of Character Relations (BoR)

BoR metrics follow the same precision/recall structure as BoC but operate on bags of character pairs (two characters co-occurring in the same sentence). Relations are non-directional and do not consider frequency. Averages of BoC and BoR precisions and recalls are reported as "entity avg".

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Max encoder sequence length | 14,336 tokens | For Longformer encoder |
| Max decoder sequence length | 1,024 tokens | Standard transformer decoder |
| Encoder layers | 1 | Longformer |
| Decoder layers | 12 | Standard transformer |
| Hidden units | 1,024 | Decoder |
| Vocabulary size | ~10k | Byte-pair encoding |
| Batch size | 200 | Effective |
| Training epochs | 50 | With early stopping |
| Beam size | 5 | Trigram blocking at test time |
| BART max sequence length | 1,024 | For hybrid model |
| BART decoder layers | 6 | For copy mechanism experiments |
| Character overlap filter | >85% | Dataset construction |
| Min speaker lines | >100 | Dataset construction |
| Dev/test min recap length | >30 tokens | Filtering criterion |
| Content selector min lines | 10% of transcript | Minimum selection threshold |
| Content selector context | +/- 2 lines | Around each selected transcript line |
| Neural content selector F1 | 19.0 (FD), 19.2 (anon FD), 41.5 (TMS), 40.1 (anon TMS) | Test performance |

## Implementation Details

- **Encoder architecture**: Longformer with [EOS] token appended to each transcript line. Only [EOS] vectors are passed to decoder (linearization strategy to handle long transcripts).
- **NER for character extraction**: spaCy named entity recognizer (Honnibal and Montani, 2017) for extracting character names from transcripts, combined with colon-symbol-based speaker name extraction.
- **Content selector**: 3-layer Longformer encoder + 2-layer feedforward with GELU activations. Early stopping on dev set F1. Threshold chosen by averaging oracle thresholds per instance on dev set.
- **Nearest neighbor retrieval**: BM25 for transcript-to-transcript. ROUGE scores for recap-to-transcript (used for evaluation metric computation rather than BM25, since ROUGE is the evaluation metric).
- **Copy mechanism**: Tested on anonymized dataset variant; helps for anonymized data but gives mixed results on non-anonymized data.
- **Anonymization**: Character names replaced with random ENTITY IDs, permuted across episodes so models cannot learn character-specific behavior patterns.

## Figures of Interest

- **Fig 1 (page 1):** Example from The Big Bang Theory showing transcript excerpt with character dialogue, scene descriptions, and corresponding recap. Demonstrates how generating the recap requires inferring character feelings from dialogue (not explicitly stated).
- **Fig 2 (page 3):** Genre distribution. FD covers 22+ genres (Drama 65, Romance 24, Comedy 23, Crime 18...). TMS covers 5 genres (Drama 10, Romance 6, Family 4, Medical 1).
- **Fig 3 (page 5):** Two transcript excerpts from Doctor Who and Hell on Wheels showing that generating summaries requires drawing information from wide ranges of the transcript. Line numbers indicate original positions in full transcript.
- **Fig 4 (page 13):** Anonymized SummScreen example corresponding to Fig 1, with character names replaced by ENTITY IDs.

## Results Summary

### Nearest Neighbor Models
- NNM-r2t (oracle, ROUGE-based) achieves the best overall performance across both generic and entity metrics for FD (avg generic 23.5, avg entity 38.4) and TMS (avg generic 28.9, avg entity 44.4)
- NNM-r2t with Entity Metrics for retrieval shows best entity-specific scores (BoR-p 43.7, BoR-r 52.1 on FD)
- NNM-t2t (non-oracle) performs comparably to oracle models on entity metrics, demonstrating transcript similarity across episodes within shows

### Neural Models
- Strong on generic semantic matching (BLEU 2.6 FD / 7.9 TMS) but weak on entity metrics relative to oracle baselines
- Shows the neural model generates generic summaries that match topics but miss specific character details

### Hybrid Models
- Non-oracle hybrid: comparable to oracle on predicate/event faithfulness per human evaluation (2.3 vs 2.4 on predicates, 2.0 vs 2.4 on character relations)
- Oracle hybrid: most faithful overall, but still generates unfaithful content

### Human Evaluation (Table 7)
- Predicates match (1-5 scale): NNM-t2t 1.6, Hybrid 2.3, Hybrid oracle 2.4
- Character relations (1-5 scale): NNM-t2t 2.1, Hybrid 2.0, Hybrid oracle 2.4

### Key Dataset Statistics (Table 2)

| Statistic | FD | TMS |
|-----------|-----|------|
| Number of shows | 88 | 10 |
| Number of episodes | 4,348 | 22,503 |
| Avg episodes per show | 49.4 | 2,250.0 |
| Avg tokens in recaps | 113.7 | 380.6 |
| Avg tokens in transcripts | 7,605.4 | 6,420.7 |
| Avg lines in transcripts | 447.6 | 360.8 |
| Avg char utterances in transcripts | 330.7 | 327.0 |
| Avg unique chars in recaps | 5.8 | 14.3 |
| Avg unique chars in transcripts | 20.6 | 29.8 |

## Limitations

- Neural models fail to fully exploit long input transcripts; oracle extractive models consistently outperform them on automatic metrics
- Entity metrics (BoC, BoR) do not capture character relationships beyond co-occurrence (no semantic relation types)
- The dataset filtering criteria (85% character overlap, 100+ speaker lines) may exclude certain types of episodes
- BART-based hybrid models are limited to 1,024 token input, losing information from longer selected content
- Human evaluation was limited in scale (120 instances for two questions)
- Both oracle and non-oracle models generate unfaithful content, indicating faithfulness remains a core challenge
- FD dataset is relatively small (4,348 episodes) compared to TMS, limiting training for certain genres
- Anonymization helps rare entity modeling but does not hold for non-anonymized setting where character name embeddings carry useful information

## Testable Properties

- BoC precision must be in [0, 1] for all generated summaries
- BoC recall must be in [0, 1] for all generated summaries
- BoR precision <= BoC precision (character relation overlap is strictly harder than character overlap since it requires both characters to be present and co-occurring)
- For NNM-r2t with oracle recap queries, BoC-r should be higher than for non-oracle methods (confirmed: 76.7 vs 59.2 on FD with ROUGE retrieval)
- Combining FD and TMS training data helps FD but hurts TMS (Table 6), due to TMS's larger size and domain differences
- Copy mechanism helps on anonymized dataset but gives mixed results on non-anonymized (Table 11)
- Anonymization should improve rare entity performance while hurting common entity performance (Table 10)

## Relevance to Project

SummScreen is relevant to the metanovel project in several ways:

1. **Evaluation metrics for character consistency**: The BoC and BoR metrics provide a simple, implementable approach for evaluating whether generated narratives correctly reference and relate characters. These could be adapted for evaluating multi-agent story generation output against character lists and relationship maps.

2. **Narrative summarization challenges**: The paper's analysis of why screenplay summarization is hard -- plot information expressed indirectly through dialogue, scattered across wide ranges, multiple parallel subplots -- mirrors the challenges of long-form story generation where maintaining coherent plot threads across chapters requires similar information synthesis.

3. **Content selection as a bottleneck**: The finding that content selection (identifying which transcript lines are plot-relevant) is the key bottleneck, rather than generation quality, is relevant for designing multi-agent systems where a "content selector" or "editor" agent must identify the most narratively important elements.

4. **Entity-centric evaluation paradigm**: The principle that character-focused metrics capture quality dimensions missed by generic ROUGE/BLEU scores is directly applicable to evaluating generated stories where character consistency and relationship coherence are primary quality concerns.

## Open Questions

- [ ] How would BoC/BoR metrics perform on generated story text (not summaries) for measuring character consistency?
- [ ] Could the nearest-neighbor extractive approach be adapted as a retrieval mechanism for story continuation (finding similar narrative patterns)?
- [ ] Would the Longformer [EOS] linearization strategy work for encoding very long story chapters?
- [ ] How does the entity-centric evaluation approach compare to the character tracking in SCORE (Yi_2025) or FACTTRACK (Lyu_2024)?

## Related Work Worth Reading

- Chen and Gimpel, 2021 (TVRecap) - Dataset for generating stories with character descriptions, direct predecessor
- Gorinski and Lapata, 2015 - Movie script summarization as graph-based scene extraction
- Beltagy et al., 2020 (Longformer) - The long-document transformer architecture used as encoder
- Zhu et al., 2021 (MediaSum) - Large-scale media interview dialogue summarization, most similar dataset
- Zhong et al., 2021 (QMSum) - Query-based meeting summarization benchmark

## Collection Cross-References

### Already in Collection
- **Chang_2024_BooookScore** - Also addresses long-form text summarization coherence; BoC/BoR entity metrics complement BooookScore's coherence error taxonomy
- **Papoudakis_2024_BookWorm** - Character description/analysis extraction from book-length texts; BookWorm's PRISMA character fact taxonomy is more detailed than BoC/BoR but operates in a similar entity-centric evaluation space
- **Yi_2025_SCORE** - Item state tracking for narrative consistency; SCORE's dynamic tracking is more sophisticated than BoC/BoR but serves related goal of entity-level evaluation
- **Lyu_2024_FACTTRACK** - World state tracking with pre-facts/post-facts; addresses similar entity consistency concerns at a more granular level

### New Leads (Not Yet in Collection)
- Gorinski and Lapata, 2015 - Movie script summarization as graph-based scene extraction - relevant for structured narrative extraction
- Chen and Gimpel, 2021 (TVRecap) - Story generation with character descriptions from TV transcripts
- Zhu et al., 2021 (MediaSum) - Large-scale dialogue summarization, most similar dataset to SummScreen
- Zhong et al., 2021 (QMSum) - Query-based multi-domain meeting summarization

### Supersedes or Recontextualizes
- None identified. This paper occupies a distinct niche (screenplay/transcript summarization) not directly addressed by existing collection papers.
