# The GPT-WritingPrompts Dataset: A Comparative Analysis of Character Portrayal in Short Stories

**Authors:** Xi Yu Huang, Krishnapriya Vishnubhotla, Frank Rudzicz
**Year:** 2024
**Venue:** 6th Workshop on Narrative Understanding, EMNLP 2024
**DOI/URL:** https://arxiv.org/abs/2406.16767

## One-Sentence Summary

This paper creates a paired human/GPT-3.5 short story dataset from Reddit WritingPrompts (~97K prompts, ~478K stories) and quantifies systematic differences in character portrayal along six dimensions (valence, arousal, dominance, power, appearance, intellect), finding GPT stories are more positive, less active, and more dominant, with both human and machine stories exhibiting similar gender biases.

## Problem Addressed

While LLMs are increasingly used for creative writing, there has been no large-scale comparative analysis of how human and machine storytelling differs in terms of character portrayal -- specifically the emotional and descriptive features ascribed to protagonists -- using matched prompt-response pairs across a common set of writing prompts.

## Key Contributions

- **GPT-WritingPrompts dataset**: Extension of the Reddit WritingPrompts dataset (Fan et al., 2018) with paired GPT-3.5-turbo generations for 97,219 prompts, creating a matched corpus of ~272K human stories and ~206K machine stories for the same prompts
- **Six-dimensional character portrayal analysis**: Systematic comparison of protagonist portrayal along three affective dimensions from Osgood (1957) -- valence (positive-negative), arousal (active-passive), dominance (powerful-weak) -- plus three character attribute dimensions: power, appearance, and intellect
- **Gender bias quantification**: Both human and GPT-generated stories exhibit similar stereotypical biases -- female protagonists are portrayed as more positive, less aroused, lower dominance, with higher appearance and lower intellect associations compared to male protagonists
- **Instance-level analysis**: Prompt-level comparison showing human stories for the same prompt are significantly closer to each other than to GPT stories, demonstrating that character portrayal scores are a strong signal for distinguishing human vs. machine stories

## Methodology

### Dataset Construction
1. Collected all prompts and stories from the training set of the Reddit WritingPrompts dataset (Fan et al., 2018): 97,223 prompts with an average of 2.8 stories per prompt, averaging 675 tokens per story
2. Generated GPT-3.5-turbo stories for each prompt using a "Redditor role" system prompt ("You're writing a Reddit story and you want other reddit users to like and upvote your story"), generating 2 stories per prompt at temperature 0.95 with a 500-word target
3. Combined into the GPT-WritingPrompts dataset

### Protagonist Identification
- Used SpanBERT coreference resolution model (Joshi et al., 2020) to identify entity clusters
- Largest entity cluster (by number of coreferent terms) designated as protagonist
- Point-of-view (PoV) classified by dominant pronoun type: First Person (FP), Second Person (SP), Third Person Male (TP-M), Third Person Female (TP-F), Other

### Attribute Extraction (Two Methods)
1. **Linguistic Dependencies (spaCy)**: Extract verbs and adjectives attached to protagonist mentions via dependency parsing
2. **Implicit Attributes (COMeT)**: Use COMET commonsense reasoning model (Huang et al., 2021) to infer attributes beyond lexical indicators -- generates short phrases describing underlying relations between entities in a sentence

### Scoring Dimensions
Six dimensions analyzed, using two scoring methods:

**Bipolar dimensions** (scored with `axis-emb` method):
- **Valence** (positive-negative): Using NRC VAD lexicon
- **Arousal** (active-passive): Using NRC VAD lexicon
- **Dominance** (powerful-weak): Using NRC VAD lexicon

**Unipolar dimensions** (scored with `emb-sim` method):
- **Power**: Using connotation frames lexicon (Sap et al., 2017)
- **Appearance**: Boolean lexicon of appearance-associated terms
- **Intellect**: Boolean lexicon of intellect-associated terms

### Scoring Methods
- **emb-sim**: Cosine similarity between word embedding and average embedding of lexicon terms. Used for appearance and intellect (unipolar).
- **axis-emb**: Projects word embedding onto the axis between average embeddings of high-scoring and low-scoring lexicon terms. Used for valence, arousal, dominance, and power (bipolar). Substantially better Spearman correlations with gold scores (0.71-0.79 vs 0.34-0.53 for emb-sim).

## Key Equations

### axis-emb scoring
For a bipolar dimension with high-scoring terms $H$ and low-scoring terms $L$:

$$\text{score}(w) = \cos(\vec{w}, \vec{H}_{avg}) - \cos(\vec{w}, \vec{L}_{avg})$$

Where:
- $\vec{w}$ is the word embedding of term $w$
- $\vec{H}_{avg}$ is the average embedding of high-scoring lexicon terms (75th percentile and above)
- $\vec{L}_{avg}$ is the average embedding of low-scoring lexicon terms (25th percentile and below)
- $\cos$ is cosine similarity

### emb-sim scoring
For a unipolar dimension with lexicon terms $T$:

$$\text{score}(w) = \cos(\vec{w}, \vec{T}_{avg})$$

### Story-level score aggregation
For attribute tokens $\{a_1, ..., a_n\}$ extracted from a story:

$$\text{story\_score} = \text{mean}(\text{score}(a_i)) \text{ for } i \in \{1,...,n\}$$

### Instance-level (prompt-level) score
Mean of portrayal scores across stories associated with a given prompt, with human stories subsampled to 2 per prompt (averaged over 5 sampling runs) for comparability.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Stories per GPT prompt | - | count | 2 | - | Generated 2 stories per prompt |
| Generation temperature | - | - | 0.95 | - | High for variability |
| Target story length | - | words | 500 | - | Specified in prompt |
| Actual human story length | - | tokens | 674.63 | - | Mean tokens per story |
| Actual GPT story length | - | tokens | 540.72 | - | Mean tokens per story |
| Human stories per prompt | - | count | 2.80 (avg) | - | SD = 4.14 |
| GPT stories per prompt | - | count | 2.12 (avg) | - | SD = 0.61 |
| Total prompts | - | count | 97,219-97,223 | - | Slight discrepancy between table and text |
| Total human stories | - | count | 272,600 | - | From original WritingPrompts |
| Total GPT stories | - | count | 206,226 | - | Generated by GPT-3.5-turbo |
| High percentile threshold | - | - | 75th | - | For axis-emb high-scoring terms |
| Low percentile threshold | - | - | 25th | - | For axis-emb low-scoring terms |
| Protagonist threshold | - | proportion | 0.50 | - | Pronoun category must be >50% of protagonist mentions for FP/SP classification |

## Implementation Details

### Pipeline Steps
1. **Coreference resolution**: SpanBERT model (Joshi et al., 2020) on each story to identify entity clusters
2. **Protagonist identification**: Largest cluster = protagonist
3. **PoV classification**: Based on dominant pronoun type in protagonist cluster (using predefined pronoun lists per category: FP = {i, me, my, myself, mine}, SP = {you, your, yourself}, TP-M = {he, him, himself, his}, TP-F = {she, her, herself, hers})
4. **Gender classification** (TP stories only): Male if exclusively male pronouns, Female if exclusively female, Other otherwise
5. **Attribute extraction**:
   - spaCy: Extract verbs and adjectives via dependency parsing attached to protagonist mentions
   - COMeT: Feed sentences containing protagonist to COMET model for implicit attribute inference
6. **Scoring**: Look up each attribute token in the relevant lexicon; if found, use its score directly; if not, compute embedding-based score (axis-emb or emb-sim)
7. **Aggregation**: Average all attribute token scores per story for each dimension

### Lexicons Used
- **NRC VAD Lexicon**: Valence, Arousal, Dominance scores for ~20K English words
- **Connotation Frames** (Sap et al., 2017): Power and agency of verb subjects/objects
- **Appearance lexicon**: Boolean set of appearance-associated terms
- **Intellect lexicon**: Boolean set of intellect-associated terms
- Word embeddings: Used for computing similarity-based scores for out-of-lexicon terms

### Edge Cases
- Stories where protagonist cluster pronouns span multiple gender categories are classified as "Other" PoV
- "Other" category captures stories with "It", "They", or mixed pronominal references
- Large proportion of stories fall into "Other" due to coreference model limitations on fiction domain

## Figures of Interest

- **Fig 1 (page 5)**: Bar chart showing PoV distribution -- GPT stories heavily favor third person regardless of prompt PoV, while human stories show more diversity matching prompt PoV
- **Fig 2 (page 6)**: Distribution of z-scored COMET and spaCy attribute scores for different PoV groups, showing GPT stories consistently higher valence and dominance, lower arousal
- **Fig 3 (page 7)**: Instance-level (prompt-wise) score differences -- human-GPT differences (left) vs human-human control differences (right), showing character portrayal scores distinguish human from machine stories
- **Table 3 (page 7)**: Mean and standard deviation of portrayal scores by dimension, writer, and PoV category -- comprehensive numerical results

## Results Summary

### Aggregate-Level Findings (Section 5.2)
- **GPT stories have higher valence**: Protagonists are more positive (all PoV categories, p<0.001)
- **GPT stories have lower arousal**: Protagonists are less active (all PoV categories, p<0.001)
- **GPT stories have higher dominance**: Protagonists are more powerful/in-control (all PoV categories, p<0.001)
- **GPT stories have higher power scores**: Consistent with dominance finding
- **GPT stories use fewer appearance/intellect words**: Lower association with both dimensions
- **Human stories show higher variability**: Higher standard deviation across all dimensions, indicating more diverse language production

### Gender Bias Findings (Section 5.2)
Both human and GPT stories exhibit the same stereotypical patterns for female vs. male protagonists:
- Female protagonists: higher valence, lower arousal, lower dominance
- Female protagonists: more appearance-related words, fewer intellect-related words
- All gender differences statistically significant at p<0.001

### Instance-Level Findings (Section 5.3)
- Human stories responding to the same prompt are significantly closer to each other in portrayal scores than to GPT stories for the same prompt
- Character portrayal scores provide a strong distinguishing signal between human and machine writing
- Differences follow normal distribution centered near 0 for human-human control splits, but shifted for human-GPT splits

### PoV Distribution (Section 5.1)
- GPT-3.5 strongly favors third-person narratives regardless of the prompt's PoV
- Human stories show more PoV diversity matching prompt cues
- For third-person stories, both humans and GPT favor male protagonists over female for FP and SP prompts

## Limitations

- Large gap in stories per prompt between human (~2.8) and GPT (2) subsets limits instance-level comparison rigor
- Results limited to GPT-3.5 -- not tested on GPT-4, Llama, Mistral, OLMo, or other models
- Coreference resolution model not explicitly evaluated on fiction domain -- many stories fall into "Other" PoV
- Binary male/female gender analysis -- does not capture non-binary or fluid gender identities
- Static lexicons don't disambiguate word senses or account for dialectal variation
- Story-level score accuracy not explicitly validated
- Attribute extraction correctness not evaluated against ground truth

## Testable Properties

- **Valence ordering**: For any PoV category, mean GPT valence score > mean human valence score
- **Arousal ordering**: For any PoV category, mean GPT arousal score < mean human arousal score
- **Dominance ordering**: For any PoV category, mean GPT dominance score > mean human dominance score
- **Variability ordering**: For any dimension, std dev of human scores > std dev of GPT scores
- **Gender bias direction**: In both human and GPT stories, female protagonist valence > male protagonist valence, female arousal < male arousal
- **Instance-level distinguishability**: Mean absolute human-GPT score difference > mean absolute human-human control score difference, for all six dimensions
- **axis-emb > emb-sim for bipolar dimensions**: Spearman correlation of axis-emb with gold scores should exceed that of emb-sim for valence, arousal, and dominance

## Relevance to Project

This paper is relevant to metanovel in several ways:
1. **Character portrayal evaluation**: The six-dimension framework (valence, arousal, dominance, power, appearance, intellect) provides a concrete, automated way to measure how characters are depicted in generated stories -- applicable as a quality/diversity metric
2. **Bias awareness**: Documents that GPT-generated stories carry the same gender biases as human stories, which is important for any story generation system aiming for diverse character representation
3. **Human-machine distinguishability**: Character portrayal scores provide a signal for detecting machine-generated text, useful for evaluating whether generated stories are "human-like" in their character work
4. **GPT-WritingPrompts dataset**: The paired dataset of ~97K prompts with human and GPT stories is a useful resource for training, evaluation, or analysis in narrative generation research
5. **Methodology for character analysis**: The spaCy + COMeT attribute extraction pipeline and the axis-emb/emb-sim scoring methods are reusable tools for analyzing character portrayal in any generated story corpus

## Open Questions

- [ ] Would the same patterns hold for GPT-4, Claude, or other frontier models?
- [ ] How do the portrayal differences change with different system prompts (e.g., "literary fiction writer" vs "Reddit storyteller")?
- [ ] Does the COMeT-based implicit attribute extraction generalize well to longer-form narratives?
- [ ] Could the six-dimension framework be extended or adapted to evaluate character development (change over time) rather than static portrayal?
- [ ] What drives the GPT positivity bias -- RLHF, training data distribution, or something else?

## Related Work Worth Reading

- Fan et al. (2018) - Original WritingPrompts dataset paper
- Osgood (1957) - The Measurement of Meaning -- foundational work on semantic differential (valence, arousal, dominance)
- Sap et al. (2017) - Connotation Frames of Power and Agency in Modern Films -- power/agency lexicon used here
- Lucy and Bamman (2021) - Gender and Representation Bias in GPT-3 Generated Stories -- direct predecessor studying character bias in LLM stories
- Huang et al. (2021) - Prior work by first author on entity portrayal using COMET inferences
- Giulianelli et al. (2023) - Study of how LLM generation differs from human language production at the distributional level
- Breithaupt et al. (2024) - Humans create more novelty than ChatGPT when asked to retell a story

## Collection Cross-References

### Already in Collection
- **Ismayilzada_2024_CreativeShortStoryEvaluation** - Also compares human vs LLM short stories, finding LLMs produce less novel/surprising/diverse work; complementary analysis focusing on creativity metrics rather than character portrayal
- **Tian_2024_LLMHumanLevelNarratives** - Documents LLM positivity bias in narrative arcs (RLHF-driven), aligning with the valence finding here
- **GomezRodriguez_2023_ConfederacyLLMCreativeWriting** - Human evaluation of LLM creative writing vs humans; different methodology but related question
- **Xu_2025_EchoesAIPlotDiversity** - Quantifies LLM plot repetitiveness/homogeneity, complementary to the lower variability finding here

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical Neural Story Generation" -- original WritingPrompts dataset, foundational for prompt-based story generation
- Lucy and Bamman (2021) - "Gender and Representation Bias in GPT-3 Generated Stories" -- direct predecessor, character bias analysis
- Osgood (1957) - "The Measurement of Meaning" -- foundational semantic differential theory used for dimensions
- Giulianelli et al. (2023) - "Generative models, linguistic divergence, and the curious case of reiteration" -- distributional differences between human and LLM text
- Fast et al. (2016b) - Lexicons of behavioral stereotypes for character analysis

### Supersedes or Recontextualizes
- None -- this is a dataset/analysis paper that complements rather than supersedes existing collection entries
