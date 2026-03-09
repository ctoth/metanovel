# A Corpus and Cloze Evaluation for Deeper Understanding of Commonsense Stories

**Authors:** Nasrin Mostafazadeh, Nathanael Chambers, Xiaodong He, Devi Parikh, Dhruv Batra, Lucy Vanderwende, Pushmeet Kohli, James Allen
**Year:** 2016
**Venue:** NAACL-HLT 2016
**DOI/URL:** https://arxiv.org/abs/1604.01696

## One-Sentence Summary

This paper introduces the ROCStories corpus (~50k five-sentence commonsense stories) and the Story Cloze Test (a binary-choice ending selection task with 3,742 validated instances) as a benchmark for evaluating narrative understanding of causal and temporal commonsense relations between everyday events.

## Problem Addressed

Prior work on script/narrative learning lacked a proper evaluation framework -- the existing Narrative Cloze Test (predicting a held-out event verb) was being gamed by shallow techniques (e.g., corpus frequency ranking) without actually learning commonsense knowledge. There was also no large corpus of high-quality short commonsense stories suitable for both training story generation models and evaluating story understanding.

## Key Contributions

- **ROCStories Corpus**: ~49,255 approved five-sentence stories crowdsourced from Amazon Mechanical Turk, capturing stereotypical causal and temporal commonsense relations between daily events
- **Story Cloze Test**: A new evaluation framework where a system is given a four-sentence story context and must choose the correct fifth sentence from two alternatives (a "right ending" and a "wrong ending"), with 3,742 doubly-verified test instances
- **Baseline evaluation**: Nine models tested on the Story Cloze Test, with the best (DSSM) achieving only 58.5% on the test set versus 100% human performance, demonstrating that shallow techniques cannot solve this task
- **Corpus analysis**: Temporal ordering experiments showing stories have strong causal/temporal structure (sentences can be correctly reordered by humans with ~95-100% accuracy for good stories)

## Methodology

### Corpus Collection (ROCStories)
1. Crowdsourced via Amazon Mechanical Turk (AMT)
2. Workers wrote novel five-sentence stories capturing everyday commonsense events
3. Key constraints enforced:
   - Story must read as coherent with specific beginning and ending
   - "Something happens" in between (causal/temporal links)
   - 70-character limit per sentence (prevents multi-part sentences)
   - No quotations, slang, or informal language
   - Workers provide a title for each story
4. Three-person quality control team iterated on prompt design
5. Qualification test: workers judged whether five-story sets were acceptable
6. Qualitative browsing and feedback to workers throughout

### Story Cloze Test Collection
1. Randomly sampled 13,500 stories from ROCStories
2. Presented only the first four sentences to AMT workers
3. Each worker wrote a "right ending" and a "wrong ending"
4. Constraints on wrong endings: (1) shares at least one character with story, (2) is entirely realistic and sensible when read in isolation
5. **Two-step quality control**:
   - Qualification test for workers on the task
   - Human verification: each cloze test case compiled into 2 x 13,500 = 27,000 full five-sentence stories, three crowd workers rated each as {-1, 0, 1} for coherence, filtered to keep only cases with unanimous 1 for right and 0 for wrong
6. Final validated set: **3,742 instances** (split into validation and test)
7. Original stories used for cloze test cases removed from the training corpus

### Story Cloze Test Models Evaluated
1. **Frequency**: Choose the more probable ending based on unigram frequency
2. **N-gram Overlap**: Choose ending sharing more n-grams with context (Smoothed BLEU up to 4-grams)
3. **GenSim (Average Word2Vec)**: Choose ending with closer average word2vec embedding to context
4. **Sentiment-Full**: Choose ending matching overall sentiment of context (Stanford CoreNLP, 1-5 scale)
5. **Sentiment-Last**: Choose ending matching sentiment of last context sentence
6. **Skip-thoughts Model**: Use Sentence2Vec (Kiros et al., 2015) embeddings from BookCorpus, same cosine similarity selection as GenSim
7. **Narrative Chains-AP**: PMI-based narrative event chains from Associated Press Gigaword, with coreference for entity selection
8. **Narrative Chains-Stories**: Same as above but trained on ROCStories
9. **Deep Structured Semantic Model (DSSM)**: Two separate deep neural networks jointly learning embeddings of four-sentence context and fifth sentence, cosine similarity selection; trained on ROCStories; hidden layer dim=1000, embedding dim=300

### Temporal Analysis
- Shuffling experiment: 50 "good stories" and 50 "random stories" shuffled, 5 AMT workers each rearranged
- Good stories reordered with ~100% majority accuracy vs 86% for random stories
- TimeML annotation of 20 stories: 62% "before" temporal links, 10% "simultaneous", sentence order matches TimeML temporal order 55% of time

## Key Equations

$$\text{Accuracy} = \frac{\#\text{correct}}{\#\text{test cases}}$$

The evaluation metric is simple binary accuracy on the Story Cloze Test.

For DSSM, the model learns:
$$\text{score}(c, s) = \cos(\mathbf{v}_c, \mathbf{v}_s)$$
Where $\mathbf{v}_c$ is the learned embedding of the four-sentence context and $\mathbf{v}_s$ is the learned embedding of the candidate fifth sentence. Each embedding is produced by a two-layer deep neural network operating on letter-trigram input features.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Stories in corpus | - | count | ~49,255 | - | Approved stories (49,895 submitted) |
| Sentences per story | - | count | 5 | 5 | Fixed |
| Sentence length limit | - | chars | 70 | - | Prevents complex multi-clause sentences |
| Workers participated (stories) | - | count | 932 | - | AMT workers |
| Avg stories per worker | - | count | 52.84 | - | |
| Max stories by one worker | - | count | 3,057 | - | |
| Avg work time per story | - | min | 4.80 | - | Median 2.16 min |
| Payment per story | - | cents | 26 | - | |
| Cloze test cases collected | - | count | 13,500 | - | Before validation |
| Cloze test workers | - | count | 282 | - | |
| Final validated cloze test size | - | count | 3,742 | - | After doubly-verified filtering |
| Payment per cloze test case | - | cents | 10 | - | |
| DSSM hidden layer dim | - | units | 1000 | - | |
| DSSM embedding dim | - | units | 300 | - | |
| Word2Vec model | - | - | word2vec | - | Mikolov et al. 2013 |
| Sentence2Vec model | - | - | Skip-thoughts | - | Kiros et al. 2015, BookCorpus |

## Implementation Details

### ROCStories Corpus Structure
- Each story has: title + 5 sentences
- Sentences are simple (mean ~8-9 tokens per sentence based on Figure 2)
- First sentence tends to be shorter (introduces characters/scene)
- Fifth sentence tends to be longer (provides conclusion)
- Corpus is rich in variety: top two events ("go" and "get") each comprise less than 2% of all events (Figure 3, 50 most frequent events)
- "Event" defined as any hyponym of "event" or "process" in WordNet (Miller, 1995)

### Story Cloze Test Structure
- Input: four-sentence context + two candidate fifth sentences
- Output: binary choice (right ending vs wrong ending)
- The "right ending" entails the context; the "wrong ending" contradicts it
- Can be framed as a Recognizing Textual Entailment (RTE) problem
- Human performance: 100% (the sets were doubly verified to have no boundary cases)
- Random baseline: 50% (constant-choose-first: ~51%)

### Semantic Parsing
- TRIPS parser (Allen et al., 2008) used for producing logical forms
- Customized search parameters and added lexical entries for informal verbs ("vape", "vlog")
- Provides sense-disambiguated, ontology-typed logical forms with semantic roles and coreference chains

## Figures of Interest

- **Fig 1 (page 4):** Example narrative chain with characters X and Y: "X challenge Y -- Y agree -- play -- Y practice -- Y beat X"
- **Fig 2 (page 4):** Token count distribution per sentence position -- sentence 1 shortest (~7 tokens), sentence 5 longest (~9-10 tokens)
- **Fig 3 (page 5):** Top 50 events in corpus -- very diverse, most frequent ("go", "get") each <2%
- **Fig 4 (page 5):** N-gram distribution of story titles showing topical diversity
- **Table 1 (page 4):** Good vs bad story examples with quality criteria
- **Table 3 (page 6):** Shuffling experiment results (100% vs 86% reordering accuracy)
- **Table 4 (page 8):** Three Story Cloze Test examples with context, right ending, wrong ending
- **Table 5 (page 8):** Cloze test crowdsourcing statistics
- **Table 6 (page 9):** Model accuracy results -- best is DSSM at 58.5% test, human at 100%

## Results Summary

| Model | Validation | Test |
|-------|-----------|------|
| Constant-choose-first | 0.514 | 0.513 |
| Frequency | 0.506 | 0.520 |
| N-gram Overlap | 0.477 | 0.494 |
| GenSim (avg word2vec) | 0.545 | 0.539 |
| Sentiment-Full | 0.489 | 0.492 |
| Sentiment-Last | 0.514 | 0.522 |
| Skip-thoughts | 0.536 | 0.552 |
| Narrative Chains-AP | 0.472 | 0.478 |
| Narrative Chains-Stories | 0.510 | 0.494 |
| DSSM | 0.604 | **0.585** |
| Human | 1.0 | 1.0 |

- DSSM achieves highest accuracy but only 7.2 points above constant-choose-first on test
- Narrative chains models perform near or below random -- the final sentences contain complex events beyond the main verb, which event-level models cannot capture
- Error analysis: stories contain sentences like "Bill was highly unprepared" or "He had to go to a homeless shelter" where the key information is not in the verb but in the object/complement
- N-gram overlap actually performs below random on validation, suggesting surface overlap is misleading

## Limitations

- Corpus is limited to short (5-sentence), simple, everyday commonsense stories -- no complex plot structures
- Stories are non-fictional daily life events, not creative fiction
- 70-character sentence limit constrains linguistic complexity
- The Story Cloze Test is binary choice, which may not capture all aspects of story understanding
- Only 3,742 validated test instances -- relatively small
- Authors note that story text order matches TimeML temporal order only 55% of the time, suggesting temporal reasoning goes beyond sentence ordering
- All baselines are circa 2015-2016 -- no neural language models like GPT were tested

## Testable Properties

- **Random baseline accuracy**: Any Story Cloze Test system must score above 50% to demonstrate non-trivial understanding
- **Constant-choose-first baseline**: ~51.3% on test set -- any valid model should exceed this
- **Human ceiling**: 100% accuracy (doubly verified, no boundary cases)
- **Temporal ordering**: Good stories from the corpus should be reorderable by humans with very high accuracy (>95%)
- **Event diversity**: No single event type should dominate the corpus -- top events each <2% of total
- **Story length uniformity**: All stories are exactly 5 sentences
- **Sentence length**: Mean ~8-10 tokens per sentence, with first sentence shorter and fifth longer
- **Wrong endings must**: (1) share at least one character with the story, (2) be realistic/sensible in isolation

## Relevance to Project

The ROCStories corpus and Story Cloze Test are foundational benchmarks for narrative understanding that remain widely used. For the metanovel project:

1. **Evaluation framework**: The Story Cloze Test provides a straightforward evaluation of whether a model understands causal/temporal narrative coherence -- useful for validating that story generation systems produce causally coherent sequences
2. **Training data**: The ROCStories corpus of ~50k five-sentence stories can serve as training data for models that need to learn commonsense narrative structure, though the stories are far simpler than novel-length fiction
3. **Narrative chain analysis**: The paper's analysis of event chains, temporal ordering, and causal relations provides grounding for what "commonsense coherence" means at the sentence level
4. **Baseline reference**: Multiple papers in the collection (Brei_2024_RENarGen, Guan_2020_UNION, Guan_2021_OpenMEVA, Zhang_2024_MLD-EA, Sharma_2024_NarrativeClosuresSSMMamba) use ROCStories as an evaluation corpus -- this is the origin paper

## Open Questions

- [ ] How well do modern LLMs (GPT-4, Claude) perform on the Story Cloze Test? (Likely near-ceiling given advances since 2016)
- [ ] Can the corpus collection methodology scale to longer, more complex stories?
- [ ] Is the 70-character sentence limit too restrictive for stories with richer linguistic structure?
- [ ] How do the causal/temporal patterns in ROCStories compare to those in longer fiction?

## Related Work Worth Reading

- Chambers and Jurafsky (2008) - Narrative chains: the original narrative cloze test this paper replaces
- Schank and Abelson (1977) - Scripts, Plans, Goals: foundational work on structured knowledge about stereotypical events
- Kiros et al. (2015) - Skip-thought vectors: the sentence embedding model used as a baseline
- Huang et al. (2013) - DSSM: the deep structured semantic model that achieved the best baseline results
- Mostafazadeh et al. (2016) - Semantic annotation of event structures in commonsense stories (companion paper on semantic parsing of ROCStories)

## Collection Cross-References

### Already in Collection
- **Brei_2024_RENarGen** - uses ROCStories corpus for evaluation of narrative closure generation
- **Guan_2020_UNION** - evaluates on ROCStories; this paper provides the origin corpus
- **Guan_2021_OpenMEVA** - uses ROCStories as one of two evaluation domains
- **Guan_2022_LOT** - Cloze Test task inspired by this paper's Story Cloze Test
- **Zhang_2024_MLD-EA** - evaluates narrative gap detection on ROCStories
- **Sharma_2024_NarrativeClosuresSSMMamba** - fine-tunes on ROCStories for story ending generation
- **Wang_2022_KnowledgeEnhancedStoryGen** - survey cataloguing ROCStories as a key story corpus
- **Zhu_2023_NarrativeUnderstandingSurvey** - surveys narrative understanding tasks including story cloze (93-95% accuracy by LLMs)
- **Xie_2023_DeltaScore** - evaluates perturbation-based metrics on ROCStories

### New Leads (Not Yet in Collection)
- Chambers and Jurafsky (2008) - "Unsupervised learning of narrative event chains" - foundational work on narrative chains/scripts
- Pichotta and Mooney (2014a,b) - "Statistical script learning with multi-argument events" - extends narrative chains
- Kiros et al. (2015) - "Skip-thought vectors" - key sentence embedding method used in many story evaluation papers
- Weston et al. (2015) - "Towards ai-complete question answering" - bAbI tasks, prerequisite QA framework

### Supersedes or Recontextualizes
- This paper explicitly supersedes the Narrative Cloze Test (Chambers and Jurafsky, 2008) as the standard evaluation for narrative/script understanding, arguing that the original test was being gamed by shallow frequency-based techniques
