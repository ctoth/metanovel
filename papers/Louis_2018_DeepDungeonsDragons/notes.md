# Deep Dungeons and Dragons: Learning Character-Action Interactions from Role-Playing Game Transcripts

**Authors:** Annie Louis, Charles Sutton
**Year:** 2018
**Venue:** NAACL-HLT 2018 (pages 708-713)
**DOI/URL:** https://aclanthology.org/N18-2111/

## One-Sentence Summary
Demonstrates that neural language models over collaborative RPG transcripts can learn latent ties between character descriptions and action sequences, with each modality improving prediction of the other as measured by perplexity reduction.

## Problem Addressed
Prior narrative processing work induced character types and event types separately, or extracted character-action pairs only as low-level noun-verb tuples. No work had attempted to model the bidirectional interaction between rich natural language character descriptions and complex action sequences -- i.e., predicting actions from characters and inferring character attributes from actions.

## Key Contributions
- Introduces a corpus of 1,544 RPG transcripts (56,576 posts, 25.3M tokens, 9,771 unique characters) from roleplayerguild.com with clean character-action mappings
- Proposes RPGs as a testbed for character-action interaction learning, since character descriptions and action posts are naturally separated and unambiguously linked
- Demonstrates via LSTM language models with side information that character context reduces action prediction perplexity (105.06 -> 96.91) and action context reduces character description perplexity (106.12 -> 100.86)

## Methodology

### Corpus Collection
- Source: roleplayerguild.com online forum
- Each RPG has two threads: (1) character descriptions posted before game starts, (2) story thread with turn-based action posts
- Genres: fantasy, apocalyptic, romance, anime, military, horror, adventure
- Stats: 1,544 RPGs, 56,576 posts, 25.3M tokens total; 9,771 unique characters with 8.5M tokens of descriptions
- Posts per story: min 2, avg 26, max 753; Characters per story: min 1, avg 6, max 24

### Preprocessing
- Character descriptions: keep sentences mentioning character name, "he"/"she" pronouns, or personality keywords (personality, skill, specialize, ability, profile, talent)
- Action descriptions: keep only sentences starting with the character's name (no pronouns since other characters may be referenced)
- Replace main character with "ENT" token, other names with "NAME", numbers with "NUM"
- Drop punctuation and text < 5 tokens
- After preprocessing: 1,439 stories, 1.48M action tokens, 2.95M character tokens

### Model Architecture

**ACTION-LM** (baseline): Standard LSTM language model over concatenated action posts (story line X = x_1...x_K)

$$\mathbf{h}_i = LSTM(\mathbf{h}_{i-1}, \mathbf{x}_{i-1})$$
$$P(x_i | x_1 \ldots x_{i-1}) = \text{softmax}(W_{hv}\mathbf{h}_i + b_v)$$

**ACTION-LMS** (with side information): Augments LSTM with character description embedding concatenated at both input and output layers:

$$\mathbf{h}_i = LSTM\left(\mathbf{h}_{i-1}, \begin{bmatrix} \mathbf{x}_{i-1} \\ \mathbf{e}_i \end{bmatrix}\right)$$
$$P(x_i | x_1 \ldots x_{i-1}) = \text{softmax}\left(W_{rv}\begin{bmatrix} \mathbf{h}_i \\ \mathbf{e}_i \end{bmatrix} + b_v\right)$$

Where $\mathbf{e}_i$ is a character embedding from a feedforward network over averaged pretrained word2vec (300d, Google News) of the character description tokens (stopwords removed). This is a deep averaging network (DAN) approach.

**CHAR-LM** / **CHAR-LMS**: Same structure but for character descriptions, with side information being the averaged embeddings of the character's action tokens.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| ACTION vocab size | 20,000 | |
| CHAR vocab size | 10,000 | |
| ACTION-LM layers | 2 | 256 hidden units each |
| ACTION-LMS feature network | 1 layer, 256 units | h=25 words max for character side info |
| ACTION-LMS RNN | 1 layer, 50 units | |
| CHAR-LM | 1 layer, 100 units | g=200 words max |
| CHAR-LMS feature network | 1 layer, 256 units | h=100 words of action side info |
| CHAR-LMS RNN | 1 layer, 50 units | |
| Dropout | 0.65 | |
| Gradient clipping | 5.0 | |
| Optimizer | Adam | |
| Pretrained embeddings | word2vec 300d | Google News Corpus |
| Train/Dev/Test split | 1319/20/100 stories | |
| Training epochs | ACTION-LM: 14, CHAR-LM: 62, ACTION-LMS: 60, CHAR-LMS: 91 | All train in ~1 hour |

## Implementation Details
- Implemented in TensorFlow
- Description length limits tuned on dev set: g=100 for ACTION models, g=200 for CHAR models
- Side information length: h=25 words for ACTION-LMS, h=100 words for CHAR-LMS
- Feature embedding: feedforward network over average of pretrained word2vec embeddings (stopwords removed)
- Concatenation of feature embedding with token embedding at input layer AND with hidden state at output layer gave best performance (vs. using only one)
- Greedy decoding for generation samples (most likely token at each step, max 12 tokens)

## Results Summary

| Model | Train PPL | Dev PPL | Test PPL |
|-------|-----------|---------|----------|
| ACTION-LM | 82.56 | 106.83 | 105.06 |
| ACTION-LMS | 57.38 | 94.95 | 96.91 |
| CHAR-LM | 69.45 | 118.78 | 106.12 |
| CHAR-LMS | 61.84 | 110.13 | 100.86 |

- ACTION-LMS reduces test perplexity by 7.8% (105.06 -> 96.91) over ACTION-LM
- CHAR-LMS reduces test perplexity by 5.0% (106.12 -> 100.86) over CHAR-LM
- Large train-test gap indicates significant room for model improvement
- Qualitative generation samples show meaningful character-action ties (e.g., "brutal violent" character context generates combat-oriented actions; "strike slap" action context generates "a bad boy" character description)

## Limitations
- Only perplexity-based evaluation; no task-based or human evaluation of generation quality
- Large train/test perplexity gap suggests overfitting / model capacity issues
- Preprocessing is aggressive (sentence filtering by name/pronoun/keywords)
- No explicit modeling of temporal dynamics within a story
- Generation quality is acknowledged as limited ("much scope for improved models")
- Side information representation is a simple bag-of-words average -- no sequential structure preserved

## Testable Properties
- Adding character side information to action LM must reduce perplexity (ACTION-LMS < ACTION-LM)
- Adding action side information to character LM must reduce perplexity (CHAR-LMS < CHAR-LM)
- Character embedding should differentiate characters with distinct attributes (e.g., aggressive vs. timid characters should produce different action continuations)
- Preprocessing filters should retain character-relevant sentences while excluding background

## Relevance to Project
This paper is an early demonstration that character descriptions and action sequences are mutually predictive in collaborative fiction. The key insight -- that conditioning text generation on character context produces more coherent, character-appropriate output -- is foundational for multi-agent story generation systems where character consistency is a primary challenge. The RPG corpus structure (separate character sheets + sequential action posts) is a natural analog for how multi-agent systems might organize character state and narrative output. However, the 2018-era LSTM approach and perplexity-only evaluation are superseded by modern LLM-based methods (Park_2023_GenerativeAgents, Han_2024_IBSEN, Chen_2024_HoLLMwood).

## Open Questions
- [ ] Is the corpus still available at http://groups.inf.ed.ac.uk/cup/ddd/?
- [ ] How does this approach compare to modern character-conditioned generation with LLMs?
- [ ] Would the RPG corpus be useful for training/evaluating character consistency in generated fiction?

## Related Work Worth Reading
- Bamman et al. 2013, 2014 — Learning latent personas of film characters (character type induction)
- Chambers and Jurafsky 2009 — Unsupervised learning of narrative schemas (event sequences)
- Flekova and Gurevych 2015 — Personality profiling of fictional characters
- Iyyer et al. 2016 — Unsupervised learning for dynamic fictional relationships

## Collection Cross-References

### Already in Collection
- (none of the cited references are in the collection)

### New Leads (Not Yet in Collection)
- Bamman et al. (2013, 2014) — Learning latent personas of film characters / Bayesian models of literary character — foundational character type induction work
- Chambers and Jurafsky (2009) — Unsupervised learning of narrative schemas — event sequence learning

### Cited By (in Collection)
- [[Akoury_2020_STORIUM]] — cites this as a related RPG transcript dataset
- [[Du_2023_StoryWars]] — cites this in context of collaborative storytelling corpora
- [[Guan_2022_STORAL]] — cites this in references
- [[Guan_2022_LOT]] — cites this in references
- [[Chang_2024_BooookScore]] — cites this in references
- [[Ahuja_2025_FlawedFictions]] — cites this in references
- [[Yang_2024_StoryEvaluationSurvey]] — cites this in references

### Conceptual Links (not citation-based)
**Collaborative storytelling corpora:**
- [[Akoury_2020_STORIUM]] — both provide collaborative storytelling datasets with structured character metadata (character cards in STORIUM, character descriptions in this RPG corpus); STORIUM is the spiritual successor with richer annotation and larger scale
- [[Du_2023_StoryWars]] — another multi-author collaborative story dataset; shares the property of turn-based collaborative narrative with quality signals
- [[Venkatraman_2024_CollabStory]] — LLM-LLM collaborative stories; validates that multi-agent sequential story generation maintains coherence, extending this paper's human-collaborative paradigm to AI agents

**Character-conditioned generation:**
- [[Park_2023_GenerativeAgents]] — the generative agents memory stream architecture is the modern realization of what this paper demonstrated in miniature: that character context (descriptions, memories) should condition action generation for coherent behavior
- [[Han_2024_IBSEN]] — director-actor framework with three-part character memory (profile, episodic, relationships) is a sophisticated evolution of this paper's simple character-description-as-side-information approach
- [[Chen_2024_HoLLMwood]] — first-person character role-playing for dialogue enrichment directly builds on the insight that character identity should condition text generation

**Character analysis and evaluation:**
- [[Papoudakis_2024_BookWorm]] — character description generation from books is the inverse task: this paper conditions actions on descriptions, BookWorm generates descriptions from book text
