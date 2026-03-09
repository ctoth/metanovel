# Discourse Mode Identification in Essays

**Authors:** Wei Song, Dong Wang, Ruiji Fu, Lizhen Liu, Ting Liu, Guoping Hu
**Year:** 2017
**Venue:** ACL 2017 (55th Annual Meeting of the Association for Computational Linguistics)
**DOI/URL:** https://doi.org/10.18653/v1/P17-1011

## One-Sentence Summary
Presents a corpus of Chinese narrative essays annotated with five discourse modes (narration, description, exposition, argument, emotion expressing) at sentence level, a hierarchical BiGRU neural sequence labeling model for automatic identification achieving 0.7 average F1, and demonstrates that discourse mode features improve automatic essay scoring.

## Problem Addressed
Discourse modes (narration, description, exposition, argument, emotion expressing) are fundamental to writing composition and assessment, but there was no computational work on automatically identifying them in essays. Manual identification of these modes is needed to study writing quality, and the distribution/combination of modes correlates with essay quality.

## Key Contributions
- Annotated corpus of 415 Chinese narrative essays (~32 sentences avg, ~670 words avg) with sentence-level discourse mode labels, achieving 0.78 average F1 inter-annotator agreement (Cohen's Kappa 0.72)
- Hierarchical neural sequence labeling model (GRU-GRU-SEG) with multi-label output that captures word-level, sentence-level, and discourse-level (inter-sentence) patterns with paragraph boundary awareness
- Demonstration that discourse mode distribution features improve automatic essay scoring (AES), especially when essay lengths are similar and surface features lose discriminative power
- Corpus analysis revealing distribution, co-occurrence, and transition patterns of discourse modes in narrative essays

## Methodology

### Five Discourse Modes
1. **Narration**: Introduces events into the story universe; events temporally related according to narrative time. (Scene/action in fiction terms)
2. **Exposition**: Explains or instructs; provides background information; general/accepted truth. (Summary/telling in fiction terms)
3. **Description**: Re-creates, invents, or vividly shows what things are like according to five senses. (Showing in fiction terms)
4. **Argument**: Makes a point and proves validity; convinces or persuades. (Thematic commentary in fiction terms)
5. **Emotion Expressing**: Presents writer's emotions subjectively, personally, lyrically; involves reader. (Interiority/voice in fiction terms)

### Annotation Scheme
- Sentence-level annotation (not clause or paragraph)
- Each sentence has a **dominant mode** (primary purpose from writer's perspective)
- Multiple modes allowed per sentence (multi-label), but dominant mode required
- Two annotators (high school teachers), with discussion/rechecking after initial round
- Initial average F1: 0.69, Cohen's Kappa: 0.55
- Final average F1: 0.78, Cohen's Kappa: 0.72

### Model Architecture (GRU-GRU-SEG)
Three-level hierarchical neural sequence labeling:

1. **Word Embedding Layer**: Pre-trained Word2Vec embeddings (dim=50) from ~490K student essays, fixed during training
2. **Sentence-level GRU Layer**: Forward GRU encodes each sentence's word sequence; last hidden state = sentence representation
3. **Discourse-level Bidirectional GRU Layer**: BiGRU over sequence of sentence representations to capture inter-sentence context
4. **Multi-Label Output Layer**:
   - BiGRU output -> fully connected hidden layer (dim=100) -> fully connected 5-way output
   - Sigmoid activation per mode (not softmax) for multi-label
   - Training: probability of labeled modes = 1, others = 0
   - Prediction: threshold at 0.5 for each mode

### Paragraph Boundary Handling
- Insert empty sentence (zero vector) at paragraph boundaries
- Empty sentence outputs set to zeros
- Captures position-related information (paragraphs as discourse segments)

## Key Equations

Multi-label prediction:
$$P(mode_i | sentence) = \sigma(W_i \cdot h + b_i)$$

Where $h$ is the hidden layer output after BiGRU, and $\sigma$ is sigmoid. Mode assigned if $P > 0.5$.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Word embedding dim | - | - | 50 | - | Word2Vec, frozen |
| Hidden layer dim (Mul-Label) | - | - | 100 | - | FC layer before output |
| Max sentence length | - | words | 40 | - | Fixed |
| Prediction threshold | - | - | 0.5 | - | For multi-label sigmoid output |
| Optimizer | - | - | Adam | - | Kingma and Ba, 2014 |
| Loss | - | - | Binary cross-entropy | - | Per discourse mode |

## Implementation Details
- Framework: Keras
- Early stopping (Caruana et al., 2000) for training termination
- 100 essays as test data; remaining as training; 10% of training for validation
- Evaluation: F1-score per discourse mode (P and R symmetric between two annotators)

## Figures of Interest
- **Fig 1 (page 4):** Distribution of dominant discourse modes in corpus: Narration 57.6%, Description 23.2%, Exposition 2.0%, Emotion 16.2%, Argument 1.0%
- **Fig 2 (page 6):** Model architecture showing hierarchical word->sentence GRU->discourse BiGRU->multi-label output
- **Fig 3 (page 8):** QWK scores vs. essay length threshold showing discourse mode features provide larger improvements as essays become similar in length

## Results Summary

### Discourse Mode Identification (Table 4)
| Model | Nar | Des | Emo | Arg | Exp |
|-------|-----|-----|-----|-----|-----|
| SVM | 0.672 | 0.588 | 0.407 | 0.152 | 0.095 |
| CNN | 0.793 | 0.764 | 0.594 | 0.333 | 0.293 |
| GRU | 0.800 | 0.784 | 0.615 | 0.402 | 0.364 |
| GG (no paragraph) | **0.822** | **0.797** | 0.680 | 0.423 | 0.481 |
| GG-SEG (with paragraph) | 0.815 | 0.791 | **0.717** | **0.483** | **0.667** |

- Average F1 ~0.7 overall; ~0.76+ for three most common modes (narration, description, emotion)
- Argument and exposition hardest (rarest modes, argument confused with emotion expressing)
- Sequential models (GG, GG-SEG) outperform isolated classifiers (SVM, CNN, GRU)
- Paragraph boundaries (GG-SEG) help minority modes (exposition benefit most)

### Corpus Analysis Key Findings
- **Distribution**: Highly imbalanced -- narration dominates (57.6%), exposition (2%) and argument (1%) rare
- **Co-occurrence**: ~78% of sentences have single mode; ~19% have two modes; ~3% have more
  - Description co-occurs with narration (2552 sentences) and emotion (105 sentences)
  - Emotion and argument also co-occur
- **Transitions**: All modes tend to self-transition (remain same mode in consecutive sentences)
  - Narration and emotion appear more at beginning and end of essays
  - All modes transition to themselves except exposition (which is rare and isolated)
  - Adjacent sentences have high correlation in discourse mode

### AES Impact
- Adding discourse mode features (mode ratio, bag of mode n-grams) consistently improves essay scoring across all three prompt datasets
- Description ratio has strongest positive correlation with essay scores (Table 7)
- Emotion expressing also positively correlated
- Narration ratio negatively correlated (just narrating without other modes = poor scores)
- Argument ratio negatively correlated (hard to identify; presence doesn't mean quality)
- Discourse mode features most valuable when essays are similar in length (Figure 3)

## Limitations
- Corpus is Chinese narrative essays by high school students only -- may not generalize to other genres/languages
- Argument and emotion expressing are difficult to distinguish (similar persuasive functions in narrative essays)
- Small corpus (415 essays) limits neural model performance
- Discourse modes studied are from Chinese composition tradition (emotion expressing is a separate category vs. Western 4-mode taxonomy)
- No evaluation on fiction/novel-length texts

## Testable Properties
- Narration should be dominant mode (>50%) in narrative texts
- Description should co-occur with narration more than with any other mode
- Consecutive sentences should have high probability of sharing the same discourse mode (self-transition dominant)
- Higher ratio of description and emotion expressing should correlate with higher writing quality scores
- Higher ratio of pure narration (without other modes) should correlate with lower quality scores
- Multi-label predictions should be sparse (78% single mode, 19% two modes)

## Relevance to Project
This paper provides the foundational taxonomy and automatic detection method for discourse modes in narrative text, which maps directly to critical fiction writing concepts:

- **Narration vs. Description** maps to **scene vs. summary** and **showing vs. telling** -- the most fundamental distinction in fiction craft
- **Emotion expressing** maps to **interiority/voice** -- character inner life
- **Exposition** maps to **infodumps/worldbuilding** -- the mode most often overused in generated fiction
- **Argument** maps to **thematic commentary** -- author making a point

The mode distribution and transition patterns provide concrete targets for a story generation system:
- Generated text should have appropriate mode distribution for genre (not all narration)
- Mode transitions should follow natural patterns (description co-occurs with narration, not argument)
- Quality correlates with mode variety -- pure narration scores poorly
- A discourse mode classifier could serve as a real-time quality signal during generation, flagging when a passage is too homogeneous in mode

The co-occurrence and transition matrices (Tables 2, 3) provide ground truth patterns that could be used as constraints or rewards in a generation system.

## Open Questions
- [ ] Would the five-mode taxonomy work for English fiction, or should "dialogue" be its own mode?
- [ ] How do mode distributions differ across fiction genres (literary vs. thriller vs. fantasy)?
- [ ] Could a modern LLM-based classifier achieve higher F1 on this task?
- [ ] How do mode transition patterns differ between professional fiction and student essays?
- [ ] Would discourse mode ratio serve as a useful steering signal during paragraph-by-paragraph generation?

## Collection Cross-References

### Already in Collection
- (none of the cited papers are in the collection)

### New Leads (Not Yet in Collection)
- Smith (2003) -- *Modes of discourse: The local structure of texts* -- foundational theoretical framework for discourse modes as linguistic categories; essential for extending Song's taxonomy to fiction
- Friedrich et al. (2016) -- "Situation entity types: automatic classification of clause-level aspect" -- connects discourse modes to event/state distinctions; relevant for mapping Song's modes to narrative event structure

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)
- **Troiano_2024_CLAUSEATLAS** -- Strong: Both papers annotate narrative text at sub-sentence/sentence level with categories that capture *what kind of information* a passage conveys. Song's five discourse modes (narration, description, exposition, argument, emotion expressing) and CLAUSE-ATLAS's three narrative information types (event, subjective experience, contextual information) are complementary taxonomies of the same phenomenon -- classifying the rhetorical/informational function of narrative text. Song's narration maps to CLAUSE-ATLAS's events, Song's emotion expressing maps to subjective experience, and Song's exposition maps to contextual information. Song's description and argument have no direct CLAUSE-ATLAS counterpart, suggesting a combined 5-6 category taxonomy would be more comprehensive. Both find that mode/type distributions are genre-specific and that transitions between types follow predictable patterns. Together they provide two validated annotation schemas for diagnosing narrative texture in generated fiction.
- **Hicke_2024_FocalizationAnnotation** -- Moderate: Both papers develop sentence/clause-level annotation of narrative properties using NLP methods. Song classifies *what rhetorical function* a sentence serves (narration, description, etc.), while Hicke classifies *through whose perceptual lens* information is presented (internal, external, zero focalization). These are orthogonal dimensions that together characterize narrative prose: a sentence can be "description" (Song) delivered through "internal focalization" (Hicke). Combining both could produce a rich diagnostic for generated prose quality.
- **Ashok_2013_SuccessWithStyle** -- Moderate: Ashok's finding that successful novels favor nouns/adjectives over verbs/adverbs aligns with Song's finding that higher description ratios correlate with essay quality. Both suggest that the balance between action-oriented (narration/verbs) and detail-oriented (description/nouns+adjectives) prose predicts quality, providing converging evidence from different methodologies (POS statistics vs. discourse mode classification).
- **Pethe_2023_STONYBOOK** -- Moderate: Pethe finds POS usage clusters novels into "action-oriented" vs. "description-oriented" groups, which maps directly to Song's narration vs. description discourse mode distinction. STONYBOOK's corpus of 49K annotated novels could serve as a large-scale validation corpus for discourse mode classifiers trained on Song's smaller dataset.

## Related Work Worth Reading
- Smith (2003) - *Modes of discourse: The local structure of texts* - The theoretical foundation for discourse modes in linguistics
- Connors (1981) - "The rise and fall of the modes of discourse" - Historical perspective on rhetorical modes
- Brooks and Warren (1958) - *Modern rhetoric* - Classical treatment of discourse modes
- Burstein et al. (2003) - "Finding the write stuff: Automatic identification of discourse structure in student essays" - Earlier work on discourse structure for essay scoring
- Persing et al. (2010) - "Modeling organization in student essays" - Essay organization analysis
