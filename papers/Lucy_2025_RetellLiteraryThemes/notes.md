# Tell, Don't Show: Leveraging Language Models' Abstractive Retellings to Model Literary Themes

**Authors:** Li Lucy, Camilla Griffiths, Sarah Levine, Jennifer L. Eberhardt, Dorottya Demszky, David Bamman
**Year:** 2025
**Venue:** Findings of ACL 2025
**DOI/URL:** https://arxiv.org/abs/2505.23166
**Code:** https://github.com/lucy3/tell_dont_show

## One-Sentence Summary
Proposes Retell, a topic modeling approach that runs LDA on LM-generated abstractive retellings of literary passages rather than on raw text, producing more precise and conceptual literary themes by leveraging LMs' ability to translate low-level sensory "showing" into high-level abstractive "telling."

## Problem Addressed
Literary text is fundamentally different from expository text: narrative writing follows the "show, don't tell" principle, using immersive sensory details rather than abstract exposition. This makes standard bag-of-words topic models (LDA) produce low-level, uninformative topics (e.g., *n't, got, say, man, know*) rather than the conceptual themes readers actually perceive. Existing approaches either apply LDA directly (poor results on literary text) or ask LLMs to generate topics directly (expensive, unstable, requires many prompting steps).

## Key Contributions
- **Retell method**: A simple pipeline that (1) prompts a resource-efficient LM to retell/summarize/describe a literary passage in one paragraph, then (2) runs standard LDA on the retellings instead of original text
- **Show-vs-Tell operationalization**: Formalizes the creative writing principle as a computational tool -- LMs translate "showing" (sensory detail) into "telling" (abstract exposition), making implicit themes explicit for topic modeling
- **Three retelling verbs compared**: *describe*, *summarize*, and *paraphrase* -- with *describe* and *summarize* consistently outperforming *paraphrase* (which retains too much surface-level "showing")
- **Resource-efficient design**: Works with small LMs (Llama 3.1 8B, Phi-3.5-mini 3.8B, Gemma 2 2B) using only one prompt per passage, no fine-tuning
- **Case study validation**: Applied to racial/cultural identity themes in high school English Language Arts (ELA) books, comparing against expert-guided annotations

## Methodology

### Pipeline
1. **Define passages**: A passage = sequence of paragraphs from a book, up to 250 white-spaced tokens total
2. **Retell**: Prompt an LM with one of three retelling verbs:
   ```
   In one paragraph, [VERB] the following book excerpt for a literary scholar
   analyzing narrative content. Do not include the book title or author's name in
   your response; [VERB] only the passage.

   Passage:
   [PASSAGE]
   ```
   Where VERB = {describe, summarize, paraphrase}
3. **Topic model**: Run LDA (via Mallet) on the retellings with default parameters, max_new_tokens = 1024
4. **Evaluate**: Compare topics against gold labels from external sources (Goodreads tags, LitCharts themes, SparkNotes themes)

### Baselines
- **Default LDA**: Standard LDA on original text (self-determines k)
- **TopicGPT-lite**: Adapted version of TopicGPT (Pham et al., 2024) -- asks LM to generate topic labels directly, simplified for resource-efficient LMs

### Models tested
- GPT-4o mini (k=89)
- Llama 3.1 8B (k=206)
- Phi-3.5-mini 3.8B (k=538)
- Gemma 2 2B (k=50)

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| max_new_tokens | 1024 | For all LMs |
| Passage max length | 250 white-spaced tokens | Sequence of paragraphs |
| Total passages for topic modeling | 23,332 | From book collection |
| Passages with gold topic labels | 11,666 | From Goodreads, LitCharts, SparkNotes |
| Books with gold-labeled passages | 732 | Across sources |
| Gold topics per labeled passage (avg) | 1.67 | Multi-label |
| Topic label count (final set) | 27 | After filtering from Goodreads/LitCharts/SparkNotes |
| LDA implementation | Mallet v202108 | McCallum, 2002 |
| Crowdsourcing IAA (weighted Cohen's kappa) | 0.66 | For topic relatedness ratings |

## Key Findings

### Retell produces more conceptual topics
- **Table 1**: For the gold label "SparkNotes gender," Retell-summarize (k=50) produces topics like *societal, women, expectations, norms, men* vs. Default LDA's *n't, got, say, man, know*
- For "Goodreads social class," Retell produces *financial, economic, labor, business, work* vs. LDA's *money, work, than, business, these*

### Retelling verb matters
- *describe* and *summarize* encourage more abstraction (more "telling")
- *paraphrase* retains too much surface-level detail (more "showing")
- Averaged across all models and k values: Retell-summarize (checkmark=0.59) and Retell-describe (checkmark=0.60) outperform Retell-paraphrase (checkmark=0.50)
- Jensen-Shannon divergence confirms: descriptions and summaries are more similar to each other than either is to paraphrases (M=0.012, SD=0.004 for desc-summ vs M=0.029, SD=0.021 for para-summ)

### Crowdsourced evaluation
- Crowdworkers rated topic-passage relatedness on 3-point scale (Very Related, Somewhat Related, Not Related)
- Retell's topics judged as semantically related to passages more often than baseline methods
- TopicGPT-lite has high recall but low precision (assigns overly broad topics like *human nature* to many passages)

### Case study: Racial/cultural identity in ELA books
- Retell surfaces more passages of interest related to racial/cultural identity than Default LDA
- Retell's topic distribution predictions correspond to human annotators' codes
- Retell identifies more relevant topics and passages than baselines when applied to a specific content analysis task

### Error analysis
- **False positives**: 8/20 most severe false positives discuss language use and cultural differences -- the LM retelling relates these to culture/heritage, which is adjacent but outside the annotation codebook
- **LM hallucination in retellings**: Sometimes adds book-level context not present in the passage (e.g., mentioning a character's Iranian background from broader book knowledge)
- **False negatives**: LM retellings sometimes fail to recap content related to race/culture, or insufficiently relate content to the topic
- **Content selection challenge**: LMs make subjective decisions about what to emphasize in retellings, varying across runs with non-zero temperature

### GPT-4o comparison (Appendix C.4)
- GPT-4o with Retell-describe produces k=152 topics
- TopicGPT-lite improves with GPT-4o (higher precision and recall, similar crowdsourced ratings to Retell)
- GPT-4o's topic distribution is less skewed (most common topic appears in only 10.5% of passages vs. higher for smaller LMs)
- Initial findings suggest outputting summaries/descriptions may be easier than directly outputting topic labels for smaller LMs

## Figures of Interest
- **Fig 1 (page 1):** Core concept diagram -- shows a "showing" passage from *Little Fires Everywhere* being retold by an LM into abstract "telling," then fed to LDA to produce thematic topics
- **Fig 2 (page 7):** Precision-recall plots comparing Retell vs Default LDA at various probability thresholds for identifying passages about racial/cultural identity
- **Table 1 (page 5):** Side-by-side comparison of top topics from each method for the same gold labels
- **Table 2 (page 5):** Crowdsourced relatedness ratings across all methods
- **Table 5 (page 8):** Example passages with top-3 topics from each method

## Limitations
- "Retellings" of passages can be reductive -- reading literature is subjective and interpretive
- LM retellings typically represent only one interpretation
- LM may hallucinate content from broader book knowledge into passage-level retellings
- Content selection in summarization is an understudied challenge -- what the LM chooses to emphasize affects downstream topics
- Some Retell topics may be hard to interpret for those unfamiliar with LDA-style outputs (e.g., *black, racial, white, community, individuals*)
- Evaluated primarily with resource-efficient LMs; stronger models may close the gap with TopicGPT-lite

## Testable Properties
- Retell-summarize and Retell-describe should produce higher crowdsourced relatedness ratings than Retell-paraphrase across different LMs
- Retell topics should contain more abstract/conceptual terms than Default LDA topics for the same passages
- JSD between describe and summarize retelling distributions should be lower than JSD between either and paraphrase
- Precision of topic-passage matching should be higher for Retell than Default LDA at equivalent recall levels

## Relevance to Project
The Retell approach is relevant to the metanovel project in two ways:

1. **Thematic analysis of generated fiction**: Retell provides a lightweight, automated method to verify whether generated stories actually embody their intended themes. By running Retell on generated passages and checking whether the resulting topics match the target themes, a story generation system could evaluate thematic coherence without expensive human annotation. This complements FACTTRACK's consistency checking and SCORE's item state tracking with a thematic layer.

2. **The show-vs-tell principle as a quality signal**: The paper operationalizes a fundamental creative writing principle. The gap between what raw text "shows" and what an LM retelling "tells" could serve as a diagnostic: if generated text's retelling matches the original text closely (low JSD), the text may be too expository ("telling" when it should be "showing"). Conversely, if the retelling surfaces themes far beyond the surface text, the writing may be effectively "showing." This could inform a revision agent that checks whether prose is sufficiently immersive vs. too on-the-nose.

3. **Resource-efficient LM usage**: Demonstrates that small LMs (2B-8B) can perform useful literary analysis tasks with a single prompt, relevant to designing cost-effective evaluation pipelines.

## Open Questions
- [ ] How well does Retell work for evaluating thematic coherence in *generated* (vs. human-written) fiction?
- [ ] Could the show-vs-tell gap (JSD between original text topics and retelling topics) serve as a quality metric for narrative prose?
- [ ] Does the method scale to novel-length works, or does passage-level analysis miss book-level thematic arcs?
- [ ] How does the retelling verb choice interact with genre (e.g., literary fiction vs. genre fiction)?

## Related Work Worth Reading
- Pham et al., 2024 -- TopicGPT: original topic modeling framework using LLMs
- Chang et al., 2023 -- Speak, Memory: archaeology of books known to ChatGPT/GPT-4 (memorization in LLMs)
- Hoyle et al., 2022 -- stability issues in topic modeling
- Bamman, 2021 -- BookNLP: NLP pipeline for processing books
- Lucy et al., 2025 -- the authors' high school ELA dataset (referenced in case study)

## Collection Cross-References

### Already in Collection
- (none -- no key citations match existing collection papers)

### New Leads (Not Yet in Collection)
- Pham et al. (2024) -- "TopicGPT" -- LLM-based topic modeling baseline; relevant for understanding direct LLM topic labeling vs. the retelling approach
- Chang et al. (2023) -- "Speak, Memory: An archaeology of books known to ChatGPT/GPT-4" -- demonstrates LLM memorization of published books, explains why Retell retellings sometimes include book-level context not in the passage

### Cited By (in Collection)
- (none found)

### Supersedes or Recontextualizes
- (none)

### Conceptual Links (not citation-based)
- **Guan_2022_STORAL** (Moderate) -- Both papers address the gap between abstract thematic concepts and concrete narrative text. STORAL's MO2ST task (generating a story from a moral) is the inverse of Retell's operation (extracting themes from a story). Retell's retelling step could serve as an evaluation mechanism for STORAL-style theme-to-story generation: run Retell on the generated story and check whether the surfaced topics match the input moral/theme.
- **Subbiah_2024_ReadingSubtext** (Strong) -- Both papers document LLM failures in interpreting narrative subtext. Subbiah finds LLMs struggle with specificity and interpretation of subtext (especially unreliable narrators), while Lucy et al. operationalize the show-vs-tell distinction and show that small LMs can translate "showing" into "telling" reasonably well via abstractive retelling. The tension is informative: LLMs can retell surface-level showing into telling but still miss deeper subtext layers that require interpretive reading.
- **Chakrabarty_2023_FalsePromiseCreativity** (Moderate) -- Chakrabarty identifies "over-explained emotions" and "lack of subtext" as key LLM creative writing failure modes. Retell's show-vs-tell gap metric (JSD between original text topics and retelling topics) could diagnose exactly this failure: if generated text's retelling closely matches the original (low JSD), the text is "telling" when it should be "showing," which is the over-explanation pattern Chakrabarty's experts flag.
- **Troiano_2024_CLAUSEATLAS** (Moderate) -- Both papers analyze narrative text at sub-chapter granularity to surface structural patterns. CLAUSE-ATLAS annotates clauses into event/subjective experience/contextual information types; Retell translates passages from sensory detail into abstract themes. The two approaches are complementary: CLAUSE-ATLAS classifies what type of narrative information is present, while Retell extracts what thematic content the narrative information conveys. Combined, they could provide both structural and thematic post-generation diagnostics.
- **Pethe_2023_STONYBOOK** (Moderate) -- Both are computational analysis pipelines for fiction at scale. STONYBOOK provides character-level and stylistic analysis (NER, POS, readability), while Retell provides thematic analysis. For a story generation evaluation pipeline, STONYBOOK's character/style layer and Retell's thematic layer would complement each other to give a more complete quality picture.
