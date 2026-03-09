# TVStoryGen: A Dataset for Generating Stories with Character Descriptions

**Authors:** Mingda Chen, Kevin Gimpel
**Year:** 2021 (arXiv September 2021, revised October 2022)
**Venue:** arXiv preprint (arXiv:2109.08833v2)
**DOI/URL:** https://arxiv.org/abs/2109.08833
**Code:** https://github.com/mingdachen/TVRecap

## One-Sentence Summary

TVStoryGen provides a 26k-episode story generation dataset where models must generate detailed TV episode recaps from brief summaries and lengthy character description documents, along with a reverse-model-based faithfulness metric (PL) for evaluating whether generated stories are consistent with their input constraints.

## Problem Addressed

Existing story generation datasets (ROCStories, WritingPrompts) either lack character-level constraints or have only short, simple character descriptions. TVStoryGen addresses the gap of generating long, complex multi-character narratives that must be grounded in detailed character biographies -- testing models' ability to retrieve relevant information from lengthy documents and integrate it coherently into generated stories.

## Key Contributions

1. Construction of a 26k-episode story generation dataset from fan-contributed websites (Fandom, TVMegaSite) with three components per instance: detailed episode recap, brief summary, and character description documents
2. A reverse model-based evaluation metric (PL -- perplexity from a reverse model) that outperforms BLEU and BLEURT at predicting human judgments of faithfulness (61.4% accuracy vs 50.0% and 54.5%)
3. Empirical characterization showing that character descriptions improve interestingness while summaries improve relevancy, and that models struggle with meaningless negation and multi-source integration
4. TVStorySUM, a derived abstractive summarization dataset that is more abstractive than standard benchmarks

## Methodology

### Dataset Construction (Section 2.1)

- Sourced from two fan-contributed websites: Fandom (FD) and TVMegaSite (TMS)
- Brief summaries and detailed episode recaps collected from both sites
- Character descriptions collected from Fandom (structured with sections: Introduction, Personality, Physical Appearance, Relationships, Non-canon Appearance)
- String matching algorithm used to link characters to episodes (for TVMegaSite where no hyperlinks exist)
- Episode filtering criteria: (1) >= 3 characters, (2) detailed recap >= 200 word tokens, (3) brief summary >= 20 word tokens

### Hierarchical Story Generation (Section 3)

Two-step approach following Fan et al. (2019):

1. **Text-to-Plot Model**: Generates linearized SRL (Semantic Role Labeling) structures from inputs
   - Plots defined as linearized SRL tags: `<VERB>spots<ARG0>Mummy Pi <ARG1>how messy the car is<SEP>`
   - Oracle plots extracted from reference recaps during training
   - At test time: BM25 retrieval finds most similar plot from training set (same-show matching first)

2. **Plot-to-Text Model**: Generates detailed story sentence-by-sentence conditioned on plots and character descriptions
   - Architecture: Longformer encoder + RoBERTa decoder (sequence-to-sequence)
   - Encoder: one-layer randomly initialized Longformer (for long inputs)
   - Decoder: pretrained RoBERTa-base (following Liu et al., 2019)
   - Type embeddings differentiate plots, summaries, and character descriptions in input
   - BM25 retrieves most salient character description sentence for each story sentence
   - Sentence-by-sentence generation (adjacent SRL tags provided as context per sentence)

### Reverse Model for Evaluation (Section 4.1)

- Pegasus model finetuned on TVStoryGen to generate brief summary from detailed recap
- PL metric = perplexity of the reverse model when generating the input summary from the generated story
- Lower PL indicates better faithfulness to the summary

## Key Equations

No formal equations presented. The methodology is described procedurally.

The PL metric is computed as:
$$PL = \text{Perplexity}_{\text{reverse}}(\text{summary} \mid \text{generated\_story})$$

Where the reverse model is a Pegasus model finetuned to generate summaries from detailed recaps. Lower PL = better faithfulness.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Dataset size (total episodes) | ~26k | Combined FD + TMS |
| Fandom shows | 106 train, 104 dev, 106 test | |
| Fandom episodes | 10833 train, 1320 dev, 1430 test | |
| TVMegaSite shows | 7 train, 7 dev, 9 test | |
| TVMegaSite episodes | 11586 train, 1452 dev, 2392 test | |
| Avg tokens in summaries (FD) | 56.7 | |
| Avg tokens in summaries (TMS) | 366.6 | |
| Avg tokens in detailed recaps (FD) | 1291.7 | |
| Avg tokens in detailed recaps (TMS) | 2375.3 | |
| Avg tokens in char. desc. per char. (FD) | 702.7 | |
| Avg tokens in char. desc. per char. (TMS) | 2300.9 | |
| Avg tokens in char. desc. per episode (FD) | 10891.9 | |
| Avg tokens in char. desc. per episode (TMS) | 40956.0 | |
| Avg characters per story (FD) | 15.5 | |
| Avg characters per story (TMS) | 17.8 | |
| Total unique characters | 34.3k | |
| Avg characters per story | 16.7 | |
| Plot-to-text training epochs | 10 | No early stopping |
| Plot-to-text min decoding steps | 24 | |
| Plot-to-text max decoding steps | 48 | |
| Summarization max sequence length | 4096 | Extended from default |
| Summarization training epochs | 15 | With early stopping |
| Summarization min decoding steps (FD) | 50 | |
| Summarization max decoding steps (FD) | 300 | |
| Summarization min decoding steps (TMS) | 100 | |
| Summarization max decoding steps (TMS) | 600 | |
| Batch size | 200 | For both generation and summarization |
| Beam search size | 5 | |
| N-gram blocking | Repeated trigrams set to 0 probability | |
| Training hardware | RTX 2080Ti | |
| Story generation training time | ~8 days | |
| Reverse model training time | ~12 hours | |
| Human eval setup samples (FD) | 60 episodes (2 per show) | |
| Human eval annotation count per question | 20 AMT annotations | |
| Human eval expert annotation count | 50 per comparison | |
| TMS character overlap filter threshold | 85% | Character overlap between summary and recap |

## Implementation Details

### SRL-based Plot Representation
- Uses pretrained SRL model from Shi and Lin (2019)
- Eliminates SRL tags for sentences without ARG0 or with only pronouns
- Only keeps SRL tags for the first verb per sentence
- Discards generic verbs: "is", "was", "were", "are", "be", "'s", "'re", "'ll", "can", "could", "must", "may", "have to", "has to", "had to", "will", "would", "has", "have", "had", "do", "does", "did"
- Eliminates arguments longer than 5 tokens
- `<SEP>` token separates SRL structures for different sentences

### Input Format for Plot-to-Text Model
- Type embeddings: subscript 0 for plots, subscript 1 for character descriptions
- Character names prepended to their descriptions
- Global attention on `<SEP>` tokens for Longformer encoder
- For each target sentence: concatenate adjacent sentence's SRL tags + target sentence's SRL tags + summary + selected character description sentences

### BM25 Content Selection
- During test, retrieve most similar plot from training set based on summaries or detailed recaps
- For character descriptions: retrieve one sentence per target sentence using BM25

### Decoding
- Beam search with size 5
- N-gram blocking: probabilities of repeated trigrams set to 0
- Nucleus sampling not used (found beam search + n-gram blocking better for faithfulness and fluency)

## Figures of Interest

- **Fig 1 (page 3):** Example TVStoryGen instance from "The Simpsons" showing detailed episode recap, brief summary, and two character descriptions (Selma Bouvier, Troy McClure) with colored character mentions and underlined text matching character descriptions
- **Table 1 (page 3):** Dataset comparison showing TVStoryGen has moderate story count (29k) but high avg tokens (1868.7), many characters (16.7/story), and 34.3k total unique characters
- **Table 4 (page 4):** Cross-episode consistency examples showing character traits (Selma's dislike for Homer) maintained across different episodes
- **Tables 5-6 (page 6):** Main results on Fandom and TVMegaSite showing oracle character descriptions + oracle plot + summary achieves best performance
- **Table 7 (page 6-7):** Human evaluation showing expert annotators prefer summaries for relevancy (60%) and character descriptions for interestingness (70%)
- **Table 8 (page 7):** PL metric achieves 61.4% accuracy on human faithfulness judgments vs BLEU 50.0% and BLEURT 54.5%
- **Table 9 (page 7):** Generation examples showing meaningless negation problem and faithfulness issues

## Results Summary

### Automatic Metrics (Fandom, test set, best neural model: Oracle plot + summary + oracle char. desc.)
- BLEU: 28.4
- ROUGE-1: 63.0
- ROUGE-2: 32.8
- ROUGE-L: 61.2
- PL: 17.9

### Automatic Metrics (TVMegaSite, test set, best neural model)
- BLEU: 28.1
- ROUGE-1: 67.0
- ROUGE-2: 40.9
- ROUGE-L: 66.2
- PL: 18.3

### Key Findings
- Oracle content selectors (knowing which plot/char. desc. to use) significantly outperform non-oracle BM25 retrieval
- Adding summaries improves BLEU/ROUGE consistently
- Adding character descriptions improves interestingness (human eval) but may not improve automatic metrics
- Return-input baselines with character descriptions are lengthy, leading to low precision and sometimes worse metrics
- Nearest neighbour baselines are competitive with non-oracle neural models
- The "oracle plot+summary" model suffers from meaningless negation (0.53 "but" frequency vs 0.13 in reference)
- Adding oracle character descriptions reduces negation (0.24 "but" frequency) -- character info helps models understand character states

### Summarization (TVStorySUM)
- BART-base and BART-large benchmarked on the inverse task
- Pegasus finetuned on the dataset
- Dataset is more abstractive than CNNDM, comparable to XSum
- Extractive oracle outperforms pretrained models by large margin

## Limitations

1. **Data quality variation**: Fan-contributed content from Fandom and TVMegaSite varies in quality; some summaries don't include story endings
2. **Model scale**: Models are relatively small-scale with BM25-based components; authors suggest exploring larger pretrained retrieval models (REALM, RETRO)
3. **Human evaluation scope**: Small number of expert annotations; only story beginnings shown to annotators (first 100 tokens), ignoring ending quality
4. **Character description noise**: String matching algorithm may include all characters mentioned on a show's Fandom page rather than only those actually appearing in the episode

## Testable Properties

- **Episode filtering invariants**: Every instance must have >= 3 characters, >= 200 word tokens in recap, >= 20 word tokens in summary
- **TMS overlap filter**: Character overlap ratio between summary and recap must be < 85% (to ensure alignment)
- **Character description structure**: Each Fandom character description has sections from {Introduction, Personality, Physical Appearance, Relationships, Non-canon Appearance}
- **PL metric direction**: Lower PL should correlate with higher faithfulness to summary (validated at 61.4% accuracy against human judgments)
- **Negation frequency**: Models without character descriptions should show higher "but" frequency than models with character descriptions (0.53 vs 0.24 observed)
- **N-gram overlap monotonicity**: Adding both summaries and character descriptions should increase n-gram overlap with source inputs compared to either alone (demonstrated in Table 12)

## Relevance to Project

TVStoryGen is relevant to the metanovel project in several ways:

1. **Character-constrained generation**: The core challenge of generating stories that faithfully incorporate information from lengthy character description documents is directly applicable to any story generation system where characters have established traits, backstories, and relationships that must be maintained across the narrative.

2. **Faithfulness evaluation via reverse models**: The PL metric concept (training a reverse model to check if generated content could produce the original constraints) is a reusable pattern for evaluating whether generated stories are faithful to their planning constraints -- applicable as a post-generation quality check in multi-agent pipelines.

3. **Multi-source integration**: The paper demonstrates the difficulty of models integrating multiple information sources (plots, summaries, character descriptions) into coherent output. This informs the design of multi-agent systems where different agents produce different types of constraint documents.

4. **Meaningless negation problem**: The documented failure mode where models generate sentences that negate earlier content with "but" clauses is a concrete diagnostic to watch for in generated narratives.

5. **Dataset for character consistency evaluation**: The episodic structure across TV shows could serve as a benchmark for evaluating whether a model can maintain consistent character portrayal across multiple generated episodes.

## Open Questions

- [ ] How does the PL metric scale to longer stories beyond episode recaps?
- [ ] Would modern LLMs (GPT-4, Claude) perform better at retrieving relevant character information from long descriptions?
- [ ] Can the reverse-model faithfulness evaluation approach be adapted for evaluating adherence to character sheets in general story generation?
- [ ] What happens when character descriptions conflict across episodes (character development)?

## Related Work Worth Reading

- Fan et al. (2019) - "Hierarchical story generation" - the plan-then-write approach TVStoryGen builds on
- Akoury et al. (2020) - STORIUM dataset - closest comparable dataset with character descriptions and story constraints
- Rashkin et al. (2020) - PlotMachines: Outline-conditioned generation with dynamic plot state tracking
- Riedl and Young (2010) - Narrative planning balancing plot and character
- Clark et al. (2018) - Entity representations for story generation (prior work on entity tracking without character descriptions)

## Collection Cross-References

### Already in Collection
- **Huang_2024_Ex3** - Also addresses long-form story generation with entity tracking for character consistency
- **Zhou_2023_RecurrentGPT** - Also addresses long-form generation with memory management, compared against DOC and RE3 baselines
- **Wang_2024_DOME** - Dynamic hierarchical outline with temporal knowledge graph for consistency, addresses similar character/entity tracking needs
- **Lyu_2024_FACTTRACK** - Fact tracking in story outlines for contradiction detection, related to faithfulness evaluation
- **Yi_2025_SCORE** - Item state tracking for narrative consistency, directly related to character consistency challenges
- **Papoudakis_2024_BookWorm** - Character description generation from book-length texts, the inverse problem of TVStoryGen (generating descriptions vs generating from descriptions)
- **Huang_2024_GPTWritingPromptsDataset** - Character portrayal analysis in generated stories, related character modeling concerns

### New Leads (Not Yet in Collection)
- Fan et al. (2019) - "Strategies for structuring story generation" - hierarchical generation approach used as baseline
- Akoury et al. (2020) - "STORIUM: A Dataset and Evaluation Platform for Machine-in-the-Loop Story Generation" - most comparable dataset
- Clark et al. (2018) - "Neural Text Generation in Stories Using Entity Representations and Knowledge" - entity representation approach
- Shi and Lin (2019) - "Simple BERT models for relation extraction and semantic role labeling" - SRL model used for plot extraction

### Supersedes or Recontextualizes
- None -- this paper addresses a distinct niche (TV episode generation from character descriptions) not covered by existing collection entries.
