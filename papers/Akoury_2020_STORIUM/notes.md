# STORIUM: A Dataset and Evaluation Platform for Machine-in-the-Loop Story Generation

**Authors:** Nader Akoury, Shufan Wang, Josh Whiting, Stephen Hood, Nanyun Peng, Mohit Iyyer
**Year:** 2020
**Venue:** EMNLP 2020
**DOI/URL:** https://arxiv.org/abs/2010.01717

## One-Sentence Summary
Provides a large-scale dataset of 5,743 collaborative stories (125M tokens) with fine-grained structural annotations from the STORIUM platform, along with a machine-in-the-loop evaluation methodology where real authors edit model-generated text and the edits serve as a quality metric.

## Problem Addressed
Existing story generation datasets (ROCStories, r/writingprompts) either lack structural annotations or are too short/unconstrained to meaningfully guide models, and existing evaluation methods (crowdsourced ratings, automatic metrics like BLEU/ROUGE) are unreliable for long-form creative text. STORIUM addresses both: rich annotations from a gamified storytelling platform, and an evaluation methodology based on real author edits rather than disconnected crowd judgments.

## Key Contributions
- A dataset of 5,743 long stories (~19K tokens avg) broken into 448,264 scene entries with 232,596 natural language annotation cards (characters, strengths, weaknesses, goals, challenges)
- A topic model analysis revealing diverse thematic content across STORIUM worlds (Fantasy Classic, Cyberpunk, Medical Drama, etc.) and common topic transitions within stories
- Fine-tuned GPT-2 (355M) with segment embeddings and Cassowary-based context packing for generating scene entries conditioned on rich story context
- A machine-in-the-loop evaluation platform where real STORIUM authors request, edit, and rate model suggestions
- The USER (User Story Edit Ratings) metric based on preserved text from edits, which correlates with human relevance judgments better than ROUGE
- Demonstration that crowdsourced evaluation (Amazon Mechanical Turk) is unreliable for long-form story evaluation, validating the need for expert/invested-author evaluation

## Methodology

### Dataset Construction
- Source: STORIUM (storium.com), an online collaborative storytelling game
- 5,743 publicly available stories collected from January 2015 to August 2019
- 569 stories reserved for validation, 570 for test (8:1:1 split on both story count and tokens)
- Stories structured as: World -> Story -> Scenes -> Scene Entries
- Each scene entry conditioned on cards (strengths, weaknesses, challenges, etc.)

### STORIUM Game Mechanics
- Turn-based collaborative writing game: one narrator + multiple character players
- Narrator introduces scenes with challenges; characters play cards to address them
- Cards have natural language titles and descriptions defining character properties
- Scene entries written from character perspective or narrator perspective

### Topic Model
- Relationship Modeling Network (RMN) variant with 50 topics
- GloVe-840B embeddings, global dictionary matrix R
- Trains on entry and challenge text jointly
- Used to analyze thematic diversity and topic transitions across story worlds

### Generation Model (GPT-2 Fine-tuning)
- Base: GPT-2 Medium (355M parameters)
- Segment embeddings to differentiate context types (intro, character, challenge card, strength card, previous entry, title, description)
- Cassowary constraint solver for optimal token packing within 1024-token limit
- Linear constraints on segment sizes with priorities (higher priority = keep more tokens)
- Final embedding at position i: $e_i = p_i + v_i + \sum_{m=1}^{n} s_{i_m}$
- Generates max 4 sentences per entry (based on user feedback from preliminary experiments)

### Evaluation Platform
- Web service: FastAPI + Docker + ASGI + PostgreSQL
- Frontend mediates between STORIUM and backend model services
- Authors press button to get generated entry, then add/delete text, then rate on 5-point Likert scale
- Four rating dimensions: relevance, fluency, coherence, likability
- Models deployed: two configurations (top-k with k=40, nucleus with p=0.9)

### USER Metric
- Inspired by ROUGE-L (longest common subsequence)
- USER(X, Y) = |MATCH(X, Y)| / |X|, where MATCH considers contiguous substrings with at least one non-stopword
- Diff-based: find longest contiguous substring as pivot, recursively process remaining halves
- Uses Python's SequenceMatcher from difflib
- Advantage over ROUGE: favors contiguous substrings (actual preserved text) over scattered subsequence matches

## Key Equations

$$e_i = p_i + v_i + \sum_{m=1}^{n} s_{i_m}$$
(Eq. 1)

Where:
- $e_i$ = final embedding vector at position $i$
- $p_i$ = positional embedding
- $v_i$ = token embedding
- $s_{i_m}$ = segment embedding for segment type $m$ (a token can belong to multiple segments)

$$\text{USER}(X, Y) = \frac{|\text{MATCH}(X, Y)|}{|X|}$$

Where:
- $X$ = generated text
- $Y$ = final published (edited) text
- MATCH = contiguous substrings with at least one non-stopword as matches

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Model | - | - | GPT-2 Medium | - | 355M parameters |
| Max sequence length | - | tokens | 1024 | - | GPT-2 limit |
| Temperature | - | - | 0.9 | - | For generation |
| Repetition penalty | - | - | 1.2 | - | Keskar et al., 2019 |
| Length penalty | - | - | analogous | - | Penalizes end-of-sequence inversely proportional to desired length $l_d$ |
| Top-k | k | - | 40 | - | Fan et al., 2018 sampling |
| Nucleus sampling | p | - | 0.9 | - | Holtzman et al., 2020 |
| Max output sentences | - | sentences | 4 | - | Based on user feedback: shorter is better |
| Topic model topics | K | - | 50 | - | RMN with 50 rows in dictionary R |
| GloVe embeddings | - | dim | 300 | - | 840B.300d |
| Segment priorities | Pri | - | 1-6 | 1-6 | intro=1, character=1, challenge=2, strength=3, prev entry=4, title=5, description=6 |
| Segment min lengths | Len | tokens | varies | 20-250 | intro>=50, character>=50, challenge>=30, strength>=20, prev entry>=100, constraint>=250 |
| Number of segment types | - | - | 7+ | - | intro, character, challenge card, strength card, prev entry, title, description |

## Implementation Details

### Context Packing (Cassowary Solver)
- Each metadata segment has linear constraints: minimum token length (Len) and priority (Pri)
- Higher priority segments get more space
- Include at least 250 tokens from the current entry
- Cassowary dual simplex method solves the linear program for optimal arrangement
- Compared to naive fixed-length allocation, this improves both perplexity and human ratings

### Hyperparameter Selection (Preliminary Experiments)
- Four model configurations tested: {with/without Cassowary} x {with/without history}
- Cassowary + history = best configuration: perplexity 21.0, fluency 3.7, coherence 3.2, likability 4.1, relevance 2.7, 85 user judgments
- History inclusion is key for low perplexity
- Cassowary inclusion is key for human evaluation scores

### Web Service Architecture
- Frontend: mediates between STORIUM platform and model backend
- Backend: Docker containers, FastAPI, ASGI
- PostgreSQL database for ratings and metrics
- Dashboard for real-time monitoring of metrics and correlations
- Models served by implementing four methods: startup, shutdown, preprocess, generate
- Hosted on-premise with four 2080Ti GPUs

## Figures of Interest
- **Fig 1 (page 2):** High-level diagram of dataset and platform showing character cards, challenge cards, model integration, and editing workflow
- **Fig 2 (page 4):** Topic transition diagrams for Fantasy Classic and Space Adventure worlds
- **Fig 3 (page 5):** Segment embedding and packing strategy illustration showing token, position, and multiple segment embeddings with priority-based allocation
- **Table 1 (page 3):** Comparison of STORIUM vs other story datasets (roleplayerguild, PG-19, ROCStories, r/writingprompts) showing STORIUM has prompts, turns, AND annotations
- **Table 2 (page 3):** Dataset overview: 5,743 stories, 30,119 authors, 25,955 characters, 448,264 entries, 126M tokens
- **Table 4 (page 6):** Hyperparameter ablation showing Cassowary + history as best
- **Table 5 (page 7):** Correlation of USER with human ratings -- relevance has highest correlation (0.51 for top-k)
- **Table 6 (page 8):** Crowdsourced vs STORIUM evaluation showing low crowdsourced agreement

## Results Summary

### Generation Quality
- Best model: GPT-2 Medium + Cassowary + history, perplexity 21.0
- Top-k (k=40) sampling preferred by users over nucleus (p=0.9) for all human rating categories
- Model outputs truncated to max 4 sentences (user-validated design choice)
- ~200 ratings and 175 edits collected per model over 3 months (Feb-May 2020)

### USER Metric Performance
- USER scores: 15.63 (top-k), 9.86 (nucleus) -- users delete most generated text
- Relevance has strongest Pearson's r correlation with USER: 0.51 (top-k), 0.39 (nucleus)
- Relevance identified as most important area by 9 of 10 interviewed users
- USER correlates significantly with both ROUGE-L and ROUGE-W

### Crowdsourced Evaluation Failure
- Fleiss' kappa extremely low across all dimensions (<0.17 first run, <0.46 second run)
- Median task completion time analysis: most workers did not actually read the story context
- Second run (without context, without relevance) improved agreement somewhat
- Validates that invested authors provide much better evaluation than crowd workers

### Linguistic Analysis of Preserved Text
- Only 29.5% of generated proper nouns preserved in edited text (vs 13.5% for other POS)
- 63% of generated named entities already existed in story context
- 37% were completely new character names -- users actually valued this
- Users keep character names and place names but rewrite most other content

### User Interview Findings (10 STORIUM users)
- Surprised by overall fluency
- Relevance is #1 desired improvement (9/10 users)
- Model fabricates facts and introduces new characters (noted as concern by 4 users)
- 3 users explicitly stated model inspired them or provided useful text
- Some users wrote stories using only generated text without edits

## Limitations
- Evaluation requires significant author effort, combined with small STORIUM community -> slow data collection (hundreds of judgments took months)
- Platform not suitable for "instant" evaluation of generated stories
- Platform tied to STORIUM format -- cannot trivially evaluate models trained on other datasets
- Users invested in STORIUM narratives follow the STORIUM format, limiting generalization
- GPT-2's 1024-token context limit is a severe bottleneck for stories averaging 19K tokens

## Testable Properties
- USER metric must produce values in [0, 1] since it is |MATCH(X,Y)| / |X|
- USER score should be 1.0 when Y contains X entirely (user added text but preserved all generated text)
- USER score should be 0.0 when Y shares no non-stopword contiguous substrings with X
- Cassowary packing must satisfy all minimum segment length constraints or collapse segments
- Segment priority ordering: higher-priority segments should receive proportionally more tokens in the packed context
- Including history (previous entry) should reduce perplexity compared to no-history models
- Topic model with 50 topics should produce interpretable topic clusters for distinct STORIUM worlds
- Card influence annotation: at least 77% of scene entries should reference played cards (validated on 235 entries)
- 80% of entries address the current challenge (validated on annotation subset)

## Relevance to Project
The STORIUM dataset provides a model for how structural annotations (character cards, challenges, strengths/weaknesses) can guide story generation -- directly relevant to designing annotation schemas and planning metadata for multi-agent narrative systems. The USER metric concept -- measuring quality through author edits rather than reference comparison -- offers a practical evaluation paradigm for human-in-the-loop story generation where no gold standard exists. The finding that crowdsourced evaluation is unreliable for long-form stories validates the metanovel project's need for invested evaluators or LLM-based evaluation. The Cassowary-based context packing strategy is applicable to any system that must fit heterogeneous story metadata into limited context windows. The topic model analysis demonstrates how to characterize thematic diversity in collaborative story corpora.

## Open Questions
- [ ] How well do modern LLMs (GPT-4, Claude) perform on STORIUM-style conditioned generation compared to fine-tuned GPT-2?
- [ ] Can the USER metric be adapted for evaluating longer multi-paragraph or multi-chapter generation, not just scene entries?
- [ ] Is the STORIUM dataset still publicly available and maintained? (storium.cs.umass.edu referenced as hosting)
- [ ] How transferable are the card-based structural annotations to non-gamified narrative planning frameworks?
- [ ] Could the segment embedding approach be scaled to modern transformer architectures with longer context windows?

## Related Work Worth Reading
- Fan et al. (2018) - "Hierarchical neural story generation" - r/writingprompts dataset and hierarchical generation baseline
- Fan et al. (2019) - "Strategies for structuring story generation" - SRL-based structural annotations on story datasets
- Goldfarb-Tarrant et al. (2019) - "Plan, write, and revise: an interactive system for open-domain story generation"
- Goldfarb-Tarrant et al. (2020) - "Content planning for neural story generation with Aristotelian rescoring"
- Clark et al. (2018) - "Creative writing with a machine in the loop" - original machine-in-the-loop concept
- Louis and Sutton (2018) - "Deep Dungeons and Dragons" - roleplayerguild dataset from RPG transcripts
- Holtzman et al. (2020) - "The curious case of neural text degeneration" - nucleus sampling

## Collection Cross-References

### Already in Collection
- **Huang_2024_GPTWritingPromptsDataset** - uses the same r/writingprompts dataset that STORIUM compares against
- **Guan_2020_UNION** - evaluates on ROCStories and WritingPrompts, another dataset STORIUM compares against
- **Guan_2021_OpenMEVA** - evaluates automatic metrics on ROCStories/WritingPrompts, directly related to STORIUM's argument that these metrics are inadequate
- **Chhun_2022_HANNA** - evaluates automatic metrics against human judgments on story generation, parallel to STORIUM's evaluation methodology findings
- **Zhou_2023_RecurrentGPT** - long-form generation with memory management, could benefit from STORIUM-style structural annotations
- **Pei_2024_SWAG** - action-guided story generation that could use STORIUM's card-based action vocabulary as inspiration

### New Leads (Not Yet in Collection)
- Rae et al. (2020) - "Compressive transformers for long-range sequence modeling" - PG-19 dataset of long-form fiction
- Badros et al. (2001) - Cassowary constraint solver - potentially useful for token-packing optimization in context management

### Now in Collection (previously listed as leads)
- [[Louis_2018_DeepDungeonsDragons]] — RPG transcript corpus (1,544 games, 9,771 characters) from roleplayerguild.com with LSTM language models showing character descriptions reduce action prediction perplexity by 7.8%. Earlier and smaller-scale than STORIUM (1.5K vs 5.7K stories), with simpler character metadata (free-text descriptions vs structured cards), but validates the same core insight: character context improves narrative generation.
- [[Roemmele_2015_CreativeHelp]] — Original machine-in-the-loop storytelling system using case-based reasoning over a 20M-story corpus. STORIUM's USER metric (measuring preserved text from author edits) is a direct generalization of Creative Help's normalized Levenshtein edit distance evaluation, both establishing that user modifications to AI suggestions serve as an objective quality signal.

### Supersedes or Recontextualizes
- None directly -- this is a foundational dataset paper rather than a methods improvement over an existing paper in the collection.
