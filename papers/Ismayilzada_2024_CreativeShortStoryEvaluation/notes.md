# Evaluating Creative Short Story Generation in Humans and Large Language Models

**Authors:** Mete Ismayilzada, Claire Stevenson, Lonneke van der Plas
**Year:** 2024
**Venue:** ICCC 2025 (International Conference on Computational Creativity)
**DOI/URL:** https://arxiv.org/abs/2411.02316

## One-Sentence Summary
This paper provides a systematic multi-dimensional creativity evaluation framework comparing 60 LLMs and 60 humans on cue-word-based short story generation, with automated metrics for novelty, surprise, diversity, and complexity, plus human expert and non-expert ratings that reveal LLMs produce stylistically complex but less novel, surprising, and diverse stories than average humans.

## Problem Addressed
While LLMs can generate high-quality stories, their creative story-writing capabilities remain under-explored. Prior work either compared professional writers to single models, used only overall creativity ratings, or lacked comparison across multiple creativity dimensions with both automated metrics and multiple judge types (experts, non-experts, LLMs).

## Key Contributions
- Systematic comparison of 60 LLMs and 60 humans on a five-sentence cue-word creative story generation task across four creativity dimensions (novelty, surprise, diversity, complexity)
- Demonstration that automated metrics and expert judgments align, while non-experts and LLM judges are biased toward rating linguistically complex (LLM-generated) stories as more creative
- Identification that human stories exhibit higher novelty, surprise, and diversity while LLM stories are more lexically and syntactically complex
- Regression analysis showing which automated metrics predict creativity ratings for each judge type
- Turing test analysis: experts correctly identify human vs. AI stories 94% of the time; non-experts 81%; LLM judges only 71%
- Evidence that LLM stories follow repetitive templates (e.g., "in the heart of the" appearing 33 times across AI stories vs. max 2 repetitions in human stories)
- Evidence that LLMs default to third-person perspective while humans use first/second person

## Methodology

### Task Design
- Five-sentence creative short story generation task using three cue words
- Four item sets with varying semantic distance between cue words:
  - Low semantic distance: *stamp, letter, send* and *petrol, diesel, pump*
  - High semantic distance: *gloom, payment, exist* and *organ, empire, comply*
- Instructions explicitly request novel/unique stories and include a "boring storyline" to avoid
- Both humans and models given identical English instructions

### Data Collection
- **Humans:** 60 participants (43% female, M=38.8, SD=13.6 years) via Prolific; UK residents, fluent English, no language disorders; 59 after filtering
- **Models:** 60 diverse LLMs in zero-shot setting, temperature=0.7, top_p=0.95
- Total: 480 stories (60 per group per item set), filtered to 431 (removing <3 or >7 sentences)

### Automated Metrics

#### Diversity
- **Lexical diversity:** n-gram diversity for n=1..5 (ratio of unique n-grams to total n-grams)
- **Semantic diversity (inverse homogenization):** Average pairwise semantic distance of a story to all other stories on the same item set
  - $inv\_hom(s|t) = \frac{1}{|S_t|-1} \sum_{s' \in S_t \setminus s} semdis(s, s')$
  - Uses 1 - cosine_similarity with gte-large sentence embeddings

#### Novelty
- Average semantic distance between dominant terms (lemmatized content words) of a story vs. dominant terms of all stories in corpus
$$D(S_n) = \frac{\sum_{i,j=1}^{|T_n|} semdis(T_{ni}, T_{nj}), i \neq j}{|T_n|}$$
$$D(S_G) = \frac{\sum_{i,j=1}^{|T_G|} semdis(T_i, T_j), i \neq j}{|T_G|}$$
$$Nov(S_n) = 2|D(S_n) - D(S_G)|$$
- Normalized to [0, 2] space

#### Surprise
- Average semantic distance between consecutive fragments (sentences) of a story
$$Sur(S_n) = \frac{2}{|F|-1} \sum_{i=2}^{|F|} |D(F_i) - D(F_{i-1})|$$
- Normalized to [0, 2] space

#### Complexity
- **Lexical:** number of unique words, average word length, average sentence length, readability (Flesch reading ease)
- **Syntactic:** part-of-speech tag ratios (noun, adjective, pronoun, adverb), average dependency path length, average constituency tree depth

### Human Evaluation
- **Expert judges:** 2 trained research assistants (graduate psychology students with creative writing experience); ICC=0.62-0.90; scored all 431 stories on creativity, originality, surprise, effectiveness (1-5 scale); also did Turing test
- **Non-expert judges:** 96 non-expert raters via Prolific (49% female, M=39.8, SD=12.4); 5 per story; median rating used; n=273 subset
- **LLM judges:** Claude, Gemini, GPT-4; ICC=0.86-0.94 among themselves; 0.43 for human vs AI agreement
- All judges blind to human vs. AI authorship

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Temperature | temperature | - | 0.7 | - | Decoding parameter for all models |
| Top-p | top_p | - | 0.95 | - | Nucleus sampling threshold |
| Story length | - | sentences | 5 | 3-7 | Stories outside range filtered out |
| Cue words per item set | - | words | 3 | - | Fixed across all conditions |
| Item sets | - | - | 4 | - | 2 low + 2 high semantic distance |
| Human participants | - | - | 60 | - | 59 after filtering |
| LLMs evaluated | - | - | 60 | - | See Tables 6-7 for full list |
| Expert judges | - | - | 2 | - | Graduate psych students |
| Non-expert judges per story | - | - | 5 | - | Median used |
| LLM judges | - | - | 3 | - | Claude, Gemini, GPT-4 |
| Clustering threshold | - | - | 0.6 | - | Ward variance minimization for theme analysis |
| Semantic distance function | semdis | - | - | - | 1 - cosine_similarity |
| Embedding model | - | - | gte-large | - | Li et al. 2023 |

## Implementation Details
- All 60 models prompted in zero-shot with identical English instructions
- Sentence embeddings computed via gte-large model
- Semantic distance = 1 - cosine_similarity of embeddings
- Theme clustering: agglomerative clustering with Ward variance minimization, threshold 0.6
- Theme summarization: GPT-4 asked to summarize combined stories per group per item set in one sentence
- Regression model for predicting creativity: creativity ~ semantic_diversity + lexical_diversity + novelty + surprise + syntactic_complexity + lexical_complexity
- Code and data publicly available: https://github.com/mismayil/creative-story-gen

## Figures of Interest
- **Fig 1 (page 1):** Study setup overview -- cue words, story generation, evaluation dimensions
- **Fig 2 (page 3):** n-gram diversity and inverse homogenization violin plots -- humans consistently more diverse (p < 0.0001)
- **Fig 3 (page 4):** Novelty scores -- humans more novel across all item sets
- **Fig 4 (page 4):** Surprise scores -- humans significantly more surprising (p < 0.001)
- **Fig 5 (page 5):** Lexical complexity (unique words) -- AI consistently longer/more complex
- **Fig 6 (page 6):** Syntactic complexity (dependency path length) -- AI more syntactically complex
- **Fig 7 (page 7):** Surprise profiles across sentence positions -- humans show variation, AI stories monotonous
- **Fig 8 (page 8):** Number of themes -- humans generate significantly more diverse themes
- **Table 1 (page 6):** Most frequent 5-grams: AI repeats "in the heart of the" (33x), "in the heart of a" (20x); human max repetition = 2
- **Table 2 (page 7):** Mean ratings by judge type: experts rate humans 1.25 points higher; non-experts rate AI 1.19 higher; LLMs rate AI 1.85 higher
- **Table 3 (page 8):** Regression coefficients -- expert creativity predicted by semantic_diversity (+0.56***), surprise (+0.09*); non-expert/LLM creativity predicted by lexical_complexity (+0.37***/+0.42***)
- **Table 4 (page 12):** Non-expert attributed qualities to human vs AI stories (emotional depth, verbosity, enjoyability, plausibility)
- **Tables 6-7 (pages 13-14):** Complete list of 60 evaluated models

## Results Summary

### Automated Metrics
- **Diversity:** Humans significantly more lexically and semantically diverse (p < 0.0001)
- **Novelty:** Human stories more novel across all item sets (p < 0.01 to p < 0.05)
- **Surprise:** Human stories more surprising (p < 0.001); human surprise profiles vary across sentences while AI profiles are monotonous
- **Complexity:** AI models produce longer, more lexically and syntactically complex stories (p < 0.001); AI uses more nouns/adjectives, humans use more pronouns/adverbs
- **Semantic distance effect:** Humans more lexically/semantically diverse on high semantic distance items (p < 0.001); no significant difference for AI across categories
- **Theme analysis:** Humans produce significantly more themes; AI focuses on magical transformations/mysterious transactions; humans on human nature/everyday experience

### Human/LLM Judge Ratings
- **Experts:** Human stories rated 1.25 points higher on creativity (5-point scale), t = -19.34, p < .001
- **Non-experts:** AI stories rated 1.19 points higher, t = 12.76, p < .001
- **LLM judges:** AI stories rated 1.85 points higher, t = 28.75, p < .001
- **Turing test:** Experts 94% accuracy, non-experts 81%, LLM judges 71%

### Regression Analysis (What Predicts Creativity Ratings)
- **Expert ratings:** Best predicted by semantic diversity (beta=0.56, p<.001), surprise (beta=0.09, p<.05), and lexical diversity (beta=0.09, p<.05); novelty negatively associated
- **Non-expert ratings:** Best predicted by lexical complexity (beta=0.37, p<.001); semantic diversity, novelty, and surprise negatively associated
- **LLM judge ratings:** Best predicted by lexical complexity (beta=0.42, p<.001); semantic diversity and novelty negatively associated

## Limitations
- All models used a single decoding setup (temperature=0.7, top_p=0.95); alternative decoding/prompting strategies not explored
- Novelty metric is reference-based, dependent on the chosen reference corpus
- Minimum recommended number of raters used (2 experts, 5 non-experts per story)
- Creativity metrics cannot fully capture broader cultural/social dimensions or depth of truly original language use
- Task limited to very short stories (5 sentences); findings may not generalize to longer forms

## Testable Properties
- **Diversity monotonicity:** Given a set of stories from one model, the n-gram diversity score should decrease as n increases (1-grams more diverse than 5-grams)
- **Inverse homogenization bounds:** inv_hom scores should be in [0, 1] range (based on cosine distance)
- **Novelty bounds:** Nov(S_n) is normalized to [0, 2]
- **Surprise bounds:** Sur(S_n) is normalized to [0, 2]
- **Expert-metric correlation:** Expert creativity ratings should correlate positively with semantic diversity and surprise metrics
- **Non-expert/LLM-metric correlation:** Non-expert and LLM creativity ratings should correlate positively with lexical complexity (number of unique words)
- **Template detection:** AI story corpora should exhibit higher 5-gram repetition counts than human story corpora
- **Perspective tendency:** AI-generated stories should predominantly use third person; human stories should show more first/second person usage

## Relevance to Project
This paper is directly relevant to evaluating the creative quality of generated stories in the metanovel project. The automated creativity metrics (novelty, surprise, diversity, complexity) provide concrete, implementable evaluation tools for assessing story generation output. The finding that non-expert and LLM judges are biased toward verbose/complex text is critical for designing evaluation pipelines -- it suggests that relying on LLM-as-judge for creativity assessment will systematically overrate generated text. The specific bias patterns (LLMs favor their own style, non-experts equate length with quality) inform how to weight different evaluation signals. The template repetition analysis (Table 1) provides a concrete anti-pattern to test for in generated stories.

## Open Questions
- [ ] Do the creativity gaps persist with more sophisticated prompting (e.g., chain-of-thought, persona-based)?
- [ ] How do these metrics scale to longer stories (paragraphs, chapters)?
- [ ] Would the surprise profile flatness of AI stories be addressable through explicit narrative arc planning?
- [ ] Does the semantic diversity metric correlate with human perception of thematic richness in longer narratives?

## Related Work Worth Reading
- Karampiperis et al. (2014) - novelty and surprise metrics for computational creativity evaluation
- Beaty and Johnson (2020) - automating creativity assessment with semantic distance (semdis platform)
- Tian et al. (2024a) - "Are large language models capable of generating human-level narratives?" (EMNLP)
- Marco et al. (2024) - "Can large language models already challenge a world-class fiction author?" (EMNLP)
- Chakrabarty et al. (2023) - "Art or artifice? Large language models and the false promise of creativity" (CHI)
- Orwig et al. (2024) - "The language of creativity: Evidence from humans and large language models"
- Padmakumar and He (2023) - "Does writing with language models reduce content diversity?"

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; this paper provides specific creativity metrics not covered in that survey's taxonomy
- **Li_2024_AIWritingAssistance** - finds AI-primary generation reduces writing diversity; this paper confirms with automated metrics that LLM stories are less diverse
- **Yunusov_2024_MirrorStories** - also finds low correlation between human and LLM evaluators on creative quality; this paper provides the mechanistic explanation (complexity bias)

### New Leads (Not Yet in Collection)
- Orwig et al. (2024) - "The language of creativity" - closest prior work, comparing humans to GPT-3/4 on same task
- Tian et al. (2024a) - "Are LLMs capable of human-level narratives?" - evaluation of LLMs vs professional writers (EMNLP)
- Chakrabarty et al. (2023) - "Art or artifice?" - expert evaluation of LLM creative writing (CHI)
- Marco et al. (2024) - "Can LLMs challenge a world-class fiction author?" - pron vs prompt comparison (EMNLP)
- Padmakumar and He (2023) - "Does writing with LMs reduce content diversity?" - directly relevant diversity analysis

### Supersedes or Recontextualizes
- Recontextualizes **Li_2024_AIWritingAssistance**: that paper found AI-primary generation reduces diversity qualitatively; this paper provides quantitative metrics (n-gram diversity, inverse homogenization) that could be applied to measure the diversity reduction precisely
- Recontextualizes **Yunusov_2024_MirrorStories**: that paper found low Spearman's rho (0.08-0.47) between human and LLM evaluators; this paper explains the mechanism -- LLM judges rate based on lexical complexity while human experts rate based on semantic diversity and surprise
