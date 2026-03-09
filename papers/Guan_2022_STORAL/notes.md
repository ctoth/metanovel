# A Corpus for Understanding and Generating Moral Stories

**Authors:** Jian Guan, Ziqi Liu, Minlie Huang
**Year:** 2022
**Venue:** NAACL 2022 (North American Chapter of the Association for Computational Linguistics)
**DOI/URL:** https://arxiv.org/abs/2204.09438

## One-Sentence Summary
This paper introduces STORAL, a bilingual (Chinese/English) dataset of human-written moral stories paired with morals, along with four benchmark tasks (two understanding, two generation) and a retrieval-augmented algorithm for bridging narrative events with abstract moral concepts.

## Problem Addressed
Machines lack the ability to bridge abstract morals and concrete narrative events in stories. Three specific challenges are identified: (1) grasping knowledge about abstract moral concepts and their inter-relations, (2) capturing inter-event discourse relations in stories (e.g., contrast between united cows surviving vs. divided cows being killed), and (3) aligning value preferences of stories and morals (e.g., a story about "unity" implies support for "unity is strength", not opposition).

## Key Contributions
- **STORAL dataset**: 4,209 Chinese (STORAL-ZH) and 1,779 English (STORAL-EN) human-written moral stories paired with morals, plus ~15k Chinese and ~800 English unlabeled stories. Collected from web sources with professional human annotation.
- **Four benchmark tasks**: Two understanding (MOCPT, MOPREF) and two generation (ST2MO, MO2ST) tasks that test concept understanding, value preference alignment, moral generation, and story generation respectively.
- **Retrieval-augmented algorithm (RA-T5)**: Exploits related concepts or events from training sets as additional guidance, using BERT-based query encoding and story index retrieval to improve performance on all four tasks.
- **LDA-based topic analysis**: Derives 40/24 moral topics for Chinese/English datasets respectively, showing morals are more abstract than stories (62.65% abstract nouns in English morals vs. 26% in English stories).

## Methodology

### Dataset Construction
1. **Raw text collection**: 52,017 Chinese texts from 10 web sources; 2,630 English texts from 8 web sources (fable/moral story websites).
2. **Human annotation pipeline** (Figure 1):
   - Judge if raw text contains a story and moral
   - Separate story from moral by identifying narrative vs. argumentative sentences
   - Check against constraints (4 story constraints, 3 moral constraints)
   - Refine if needed; refuse if requires excessive creative writing
3. **Constraints for stories**: (1) clear beginning and ending, (2) nothing irrelevant to main plot, (3) no explicit arguments for the moral, (4) not in nested form
4. **Constraints for morals**: (1) main standpoint only, no sub-arguments, (2) nothing irrelevant to moral, (3) no specific characters from the story

### Task Definitions

| Task | Type | Input | Output | Ability Tested |
|------|------|-------|--------|----------------|
| **MOCPT** | Understanding | Story + 5 candidate morals | Correct moral | Concept understanding |
| **MOPREF** | Understanding | Story + 2 candidate morals | Correct moral | Value preference alignment |
| **ST2MO** | Generation | Story | Moral | Moral generation (character-independent, generally applicable) |
| **MO2ST** | Generation | Moral + first sentence + outline | Story | Story generation (coherent plot conveying the moral) |

### Task-Specific Dataset Construction
- **MOCPT**: Original moral = correct; 4 negatives from different LDA topics (ensures concept diversity)
- **MOPREF**: 2 candidates; incorrect one created by substituting a random token with its antonym (tests value preference)
- **ST2MO**: Story as input, original moral as target
- **MO2ST**: Moral + first sentence + RAKE-extracted outline (max 8 phrases, max 8 words each, filtered substrings) as input; story as target. Average 7.5/6.8 outline phrases for ZH/EN.

### Retrieval-Augmented Algorithm (RA-T5)
- For understanding tasks (MOCPT, MOPREF): encode story and candidates using input encoder, predict via dot-product scores normalized with cross-entropy loss. Retrieve related concepts from training set using BERT + mean-pooling query encoder and BERT story index (frozen). Extract nouns, verbs, adjectives, adverbs from top-m morals, lemmatize, feed as additional tokens to input encoder.
- For generation tasks (ST2MO): feed retrieved concepts with input story to T5 encoder, generate moral via decoder
- For MO2ST: use input moral as query to retrieve top-m stories, use their outlines as additional retrieved information to guide story generation
- Special tokens [S] and [C] mark story and candidate boundaries

## Key Equations

### LDA Topic Number Selection
$$s_b = \frac{\sum_{v \in \mathcal{V}_b^{(k)}} \beta_{bv}}{\sum_{v=1}^{V} \beta_{bv}} \geq h$$

$$\mathcal{V}_b^{(k)} = \text{argmax}_{\mathcal{V}_b^{*(k)}} \sum_{v \in \mathcal{V}_b^{*(k)}} \beta_{bv}$$

Where:
- $\beta_{bv}$ is the element at the $b$-th row and $v$-th column of the variational parameter for topic-word distribution $\beta \in \mathbb{R}^{B \times V}$
- $B$ is the number of topics, $V$ is vocabulary size
- $\mathcal{V}_b^{(k)}$ is the top-$k$ vocabulary for topic $b$
- $h \in [0, 1]$ is the specificity threshold
- $s_b$ measures specificity of topic $b$; larger $s_b$ = more specific topic
- $k$ set to range [20, ...], $h$ set to range [0, 0.5]
- Final result: 40 topics for STORAL-ZH, 24 topics for STORAL-EN

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| LDA topics (ZH) | 40 | Derived via specificity formula |
| LDA topics (EN) | 24 | Derived via specificity formula |
| $k$ range for LDA | 20 | Top-k vocabulary words per topic |
| $h$ range for LDA | 0 to 0.5 | Specificity threshold |
| Min topic proportion | 1.6% (ZH), 3.2% (EN) | Minimum examples per topic |
| Batch size | 16 | For all models |
| Max sequence length | 1,024 | For all models |
| Learning rate | 3e-5 | For retrieval-augmented model |
| $m$ (retrieval count) | 10 | Top-m retrieved stories/morals |
| Top-$k$ sampling | $k = 40$ | For generation decoding |
| Softmax temperature | 0.7 | For generation decoding |
| RAKE max phrases | 8 | Per story outline |
| RAKE max words/phrase | 8 | Per outline phrase |
| Avg outline phrases (ZH) | 7.5 | Per story |
| Avg outline phrases (EN) | 6.8 | Per story |
| Avg words/phrase (ZH) | 2.87 | Per outline phrase |
| Avg words/phrase (EN) | 2.44 | Per outline phrase |
| Hardware | 1x NVIDIA Tesla V100 16GB | Single GPU |
| Fine-tuning time | <5 hours per model | On STORAL |

## Implementation Details

### Data Splits
- STORAL-ZH: 3,276-3,368 train / 410-420 val / 411-421 test (varies slightly by task)
- STORAL-EN: 988-1,068 train / 344-355 val / 339-356 test
- Unlabeled data: 14,988 ZH examples, 819 EN examples (for semi-supervised learning)

### Models Evaluated
**Understanding tasks:**
- BERT (bert-base-chinese / bert-base-uncased)
- RoBERTa (chinese-roberta / roberta-base)
- RoBERTa-Post (domain-adapted on unlabeled STORAL)
- T5 (t5-base)
- T5-Post (domain-adapted on unlabeled STORAL)
- RA-RoBERTa and RA-T5 (retrieval-augmented versions)

**Generation tasks:**
- ConvS2S (Gehring et al., 2017)
- Fusion (Fan et al., 2018)
- GPT2 (Radford et al., 2019)
- PlotMachines (PM) (Rashkin et al., 2020) - GPT2-based, outline-conditioned
- T5 (Raffel et al., 2020)
- T5-Post (domain-adapted)
- RA-T5 (retrieval-augmented)

### Outline Extraction for MO2ST
- Extract first sentence and outline from target story
- Follow Rashkin et al. (2020): use RAKE (Rose et al., 2010) for keyword extraction
- Max 8 phrases, max 8 words per phrase
- Filter phrases that are substrings of others

### Automatic Evaluation Metrics
- **Understanding tasks**: Accuracy
- **Generation tasks (ST2MO)**: BLEU-1, BLEU-2, Distinct-4 (D-4), Coverage (Cov), Order (Ord), Length (Len)
  - B-1/B-2: n-gram overlap with reference
  - BS (BERTScore): semantic similarity
  - R-2 (ROUGE-2): recall of bigrams
  - D-4: ratio of distinct 4-grams to total 4-grams
  - Cov: percentage of provided outline phrases in generated story
  - Ord: percentage of pairs in correct order among covered phrases
  - Len: average generated word count
- **Generation tasks (MO2ST)**: B-1, B-2, BS, R-2, D-4, Cov, Ord, Len

### Manual Evaluation Metrics (Generation Tasks)
Three aspects rated on Likert scale via binary scoring:
1. **Linguistic fluency (Flu)**: correctness in grammaticality
2. **Coherence (Cohe)**: reasonable relations between sentences regarding relatedness, causality, and temporal orders
3. **Moral faithfulness (Faith)**: exhibition of a faithful moral to the input
- Inter-annotator agreement measured by Fleiss' kappa

### Moral Faithfulness Classifier
- Fine-tune RoBERTa-BASE as binary classifier to distinguish if story matches moral
- Positive: matched story-moral pairs; Negative: replace story or moral with random one
- Accuracy: 77.32% (ZH), 79.21% (EN) on test set
- Used to compute faithfulness score of generated texts

## Figures of Interest
- **Fig 1 (page 2):** Annotation pipeline flowchart showing decision process for accepting/refining raw texts
- **Fig 2 (page 5):** Model architecture for MOPREF retrieval-augmented task, showing input encoder, query encoder, story index, and retrieved concept integration
- **Fig 3 (page 12):** Top 50 most frequent nouns in stories vs. morals for both ZH and EN, showing morals are significantly more abstract (62.65% abstract nouns in EN morals vs. 26% in EN stories)
- **Fig 4 (page 14):** Manual annotation interface for evaluation

## Results Summary

### Understanding Tasks
- RA-T5 achieves best performance: 88.54% on MOCPT (ZH), 86.63% (EN); significantly outperforms baselines
- RA-T5 on MOPREF: 80.73% (ZH), 80.23% (EN)
- Domain-adapted post-training (T5-Post) helps but RA-T5 adds further significant gains
- Truth (human) performance on MOCPT: ~77-80% (note: lower than models due to task design with challenging distractors)

### Generation Tasks (Automatic)
- RA-T5 achieves best automatic scores on ST2MO and MO2ST overall
- On ST2MO: RA-T5 gets BLEU-1 23.36/12.98, significantly outperforming T5 and T5-Post
- On MO2ST: models still far below human truth on coverage (60-70% vs 100%) and order metrics
- Key finding: retrieval augmentation significantly helps, especially on D-4 (diversity) metric

### Generation Tasks (Manual)
- T5 achieves substantial improvement over Fusion (p < 0.01) on ST2MO
- RA-T5 further outperforms T5, becoming significant for MO2ST
- Big gap between models and human ground truth on all three dimensions, particularly moral faithfulness
- Moral faithfulness is the hardest dimension: even RA-T5 scores only 0.34/0.57 (Flu/Cohe/Faith kappa) on MO2ST-EN vs. Truth 0.98/0.98

### Error Analysis (Generation Tasks)
Three main error types for moral faithfulness:
1. **NAM (Not a Moral)**: not stating what is right/wrong (27% for Fusion on ST2MO-ZH)
2. **UNREL (Unrelated concepts)**: containing concepts unrelated to the input (23% for Fusion)
3. **CONF (Conflicting value preference)**: conveying a value preference conflicting with the input (7% for Fusion)
- Models struggle to distinguish synonymous vs. antonymous morals (Table 18: BERT w/o Story only 52%/54% on True vs. Syn)

## Limitations
- Authors acknowledge existing models still have a big gap with humans, particularly in moral faithfulness
- Automatic evaluation for open-ended generation (MO2ST) is unreliable due to one-to-many mapping (multiple valid stories for one moral)
- The moral faithfulness classifier achieves only ~77-79% accuracy, limiting its reliability as an automatic metric
- Resource limitations meant only 4,209 ZH and 1,779 EN labeled examples could be created
- Focus is on social/ethical morals about good/bad behavior -- not religious or culturally specific moral systems
- Stories are relatively short (avg ~300 words for ZH, ~302 words for EN)

## Testable Properties
- MOCPT negative candidates must come from different LDA topics than the correct moral (ensures concept diversity)
- MOPREF incorrect candidates differ from correct by exactly one antonym substitution
- Outline phrases extracted by RAKE should have at most 8 phrases and 8 words per phrase
- Generated morals should not contain specific character names from the story (per moral constraint 3)
- The specificity score $s_b$ for each LDA topic must satisfy $s_b \geq h$ with the chosen threshold
- Moral faithfulness classifier accuracy should be above random (50%) on balanced positive/negative test sets
- Retrieval-augmented models should outperform or match non-retrieval baselines on all four tasks

## Relevance to Project
This paper provides a concrete dataset and benchmark for evaluating whether story generation systems can produce narratives that embody specific morals or themes. The four tasks (especially MO2ST -- generating a story from a moral, first sentence, and outline) are directly relevant to the metanovel project's goal of generating coherent, structured narratives with intentional thematic content. The retrieval-augmented approach for bridging abstract themes with concrete narrative events is a transferable pattern for any system that needs to ground high-level narrative goals (themes, morals, messages) in specific story content. The error taxonomy (NAM/UNREL/CONF) for moral faithfulness provides a reusable diagnostic framework for evaluating whether generated stories actually convey their intended themes.

## Open Questions
- [ ] How well do modern LLMs (GPT-4, Claude) perform on these tasks compared to the T5/BERT baselines reported?
- [ ] Can the retrieval-augmented approach scale to longer stories beyond the ~300-word fables in STORAL?
- [ ] Is the RAKE-based outline extraction sufficient for complex narratives, or does it lose critical structural information?
- [ ] How would the moral faithfulness classifier perform if trained on LLM-generated stories rather than just human-written ones?

## Related Work Worth Reading
- Rashkin et al. (2020) - PlotMachines: outline-conditioned generation with dynamic plot state tracking
- Guan and Huang (2020) - UNION: unreferenced metric for evaluating open-ended story generation (already in collection)
- Jiang et al. (2021) - Delphi: Towards machine ethics and norms (moral reasoning in LLMs)
- Forbes et al. (2020) - Social chemistry 101: Learning to reason about social and moral norms
- Lourie et al. (2021) - Scruples: A corpus of community ethical judgments on real-life anecdotes

## Collection Cross-References

### Already in Collection
- **Guan_2020_UNION** - Same first author; cited for unreferenced story evaluation metric. STORAL uses UNION-style evaluation principles.
- **Guan_2022_LOT** - Same first author; cited for LongLM pretraining model used as T5 backbone in STORAL-ZH experiments.

### New Leads (Not Yet in Collection)
- Rashkin et al. (2020) - PlotMachines: outline-conditioned generation with dynamic plot states -- relevant for outline-based story generation
- Forbes et al. (2020) - Social Chemistry 101: learning social/moral norms -- relevant for moral/ethical grounding in stories
- Jiang et al. (2021) - Delphi: machine ethics and norms -- relevant for moral reasoning capabilities
- Fan et al. (2018) - Hierarchical neural story generation -- foundational story generation work

### Supersedes or Recontextualizes
- Complements **Guan_2020_UNION** by providing a moral-story dataset where UNION's evaluation approach could be applied
- Complements **Guan_2022_LOT** by using LongLM as a backbone, demonstrating its applicability to moral story tasks
