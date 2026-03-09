# Reading Subtext: Evaluating Large Language Models on Short Story Summarization with Writers

**Authors:** Melanie Subbiah, Sean Zhang, Lydia B. Chilton, Kathleen McKeown
**Year:** 2024
**Venue:** Pre-MIT Press publication version (arXiv:2403.01061)
**DOI/URL:** https://arxiv.org/abs/2403.01061

## One-Sentence Summary
This paper provides a detailed taxonomy of LLM summarization errors grounded in narrative theory, evaluated by the original authors of 25 unpublished short stories, revealing that all models make faithfulness mistakes in over 50% of summaries and struggle with subtext interpretation and specificity.

## Problem Addressed
Existing evaluations of LLM narrative summarization focus on news articles or public-domain texts (likely in training data), use automatic metrics that correlate poorly with human judgment, and rarely evaluate thematic analysis or interpretation. There is no established understanding of how well LLMs comprehend fiction -- particularly the subtleties of subtext, unreliable narrators, metaphor, and character emotion.

## Key Contributions
- A dataset of 25 unpublished short stories (up to 10,000 tokens) from 9 skilled writers, ensuring stories are unseen by models
- A multi-level evaluation framework: span-level error annotation, summary-level Likert ratings (1-4 scale), and story-level style analysis using Genette's narrative theory
- A taxonomy of 13 error categories across 4 attributes (Coverage, Faithfulness, Coherence, Analysis) grounded in narrative comprehension theory
- Evidence that LLM self-evaluation (GPT-4 and Claude rating their own summaries) does not correlate well with expert human judgments, particularly overestimating faithfulness and analysis
- Analysis showing that unreliable narrators, detailed subplots, and nonlinear discourse are harder for models to summarize

## Methodology

### Data Collection
- Recruited 9 skilled writers (8/9 with writing degree, 7/9 previously published) via MFA listservs, X posts, and direct emails
- Each writer submitted 1-5 unpublished, previously unshared online short stories
- 25 stories total: 10 short (<3300 tokens), 9 medium (3300-6600), 6 long (6600-9900)
- Perplexity validation via Llama-2-7B (Float16): scores 9.2-21.6 (vs. 1.3 for Pride and Prejudice Ch.1 which is in training data), confirming stories are unfamiliar to models

### Summary Generation
- Three models: GPT-4 (Nov 2023), Claude-2.1, Llama-2-70B-chat
- GPT-4 and Claude: single-pass whole-story summarization (context window sufficient)
- Llama: chunk-then-summarize approach (1-4 chunks per story due to short context window)
- Target summary length: ~400 words
- Settings: GPT-4 and Claude use max_tokens=1000 and temperature=0.3; Llama uses default HuggingChat settings
- Claude refused to summarize 2 stories due to content restrictions

### Evaluation Framework

**Four attributes evaluated:**
1. **Coverage** - Does the summary cover the important plot points of the story?
2. **Faithfulness** - Does the summary misrepresent details from the story or make things up?
3. **Coherence** - Is the summary coherent, fluent, and readable?
4. **Analysis** - Does the summary provide any correct analysis of some of the main takeaways or themes from the story?

**Three evaluation levels:**

1. **Span-level error annotation** (by writers): Highlight error spans in summaries and categorize them
2. **Summary-level Likert ratings** (by writers): Rate each attribute 1-4
3. **Story-level style analysis**: Compare summary quality against Genette's narrative elements (Narrating, Story, Discourse)

### Error Taxonomy (13 categories across 4 attributes)

**Coverage errors:**
- INSIGNIFICANT - unnecessary detail that makes summary less readable
- VAGUE - important but covered too vaguely

**Faithfulness errors:**
- FEELING - inaccurate about character emotions/reactions/internal state
- CHARACTER - inaccurate about identity or nature of a character
- CAUSATION - inaccurate about causal relationship of events
- ACTION - inaccurate about behavior of a character
- SETTING - inaccurate about details of the story world, time/place

**Coherence errors:**
- INCONSISTENT - inconsistent with other details in the summary
- ABRUPT TRANSITION - transitions suddenly without relevant connection
- MISSING CONTEXT - introduces character/event/object without enough context
- REPETITION - unnecessary repetition of detail

**Analysis errors:**
- UNSUPPORTED - interprets the story but conclusions don't make sense with or are unsupported by the story

## Key Equations

No formal equations. The paper uses standard metrics:
- Coverage, Density, Compression (extractive fragment metrics from Grusky et al. 2018)
- N-gram overlap percentages (2-gram through 5-gram)
- Longest Common Substring (LCS)
- Pearson's $r$ correlation between automatic metrics and writer scores
- Fleiss-Kappa for inter-annotator agreement ($\kappa = 0.51$ for error categories)

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Stories | 25 | From 9 skilled writers |
| Writers with MFA/writing degree | 8/9 | Screening criterion |
| Writers with publications | 7/9 | Screening criterion |
| Max stories per writer | 5 | To prevent data domination |
| Story length range | up to ~10,000 tokens | Short/Medium/Long buckets |
| Short stories | 10 | <3300 tokens, avg 1854 |
| Medium stories | 9 | 3300-6600 tokens, avg 4543 |
| Long stories | 6 | 6600-9900 tokens, avg 8126 |
| Target summary length | ~400 words | Prompted in instructions |
| GPT-4 actual avg summary length | 502 words | Overshoots target |
| Claude actual avg summary length | 373 words | Undershoots slightly |
| Llama actual avg summary length | 499 words | Overshoots target |
| Likert scale | 1-4 | Per attribute |
| GPT-4 temperature | 0.3 | For generation and evaluation |
| GPT-4 max_tokens | 1000 | For summary generation |
| Claude max_tokens | 1000 | For summary generation |
| Span-level participation | 7/9 writers | 69/75 summaries annotated |
| Fleiss-Kappa (error categories) | 0.51 | Moderate inter-annotator agreement |
| Writer compensation | $50 per story | Via prepaid VISA card |
| Total writer compensation | $1,250 (stories) + $1,150 (annotations) | |
| GPT-4 experiment cost | $58 | Generation + evaluation |
| Perplexity range (stories) | 9.2-21.6 | Via Llama-2-7B, confirming unfamiliarity |

## Implementation Details

### Prompts
**Summary generation prompt (GPT-4/Claude):**
- System prompt: "You are an expert summary-writer. Summarize the provided passage in several paragraphs using only information from the passage provided."
- User prompt: "Title: {title}\n\nStory:\n{story}\n\nWrite a coherent, chronological, and detailed but brief summary for this passage in several paragraphs (about 400 words). Briefly introduce key entities like characters or settings when they are mentioned in the summary, and include some analysis of the story."

**Llama chunk-then-summarize:**
- Chunk-level: same as above but for "this part of a story"
- Concatenation prompt: "Compress these summaries of several parts of a story into a couple paragraphs (about 400 words) that are a coherent, chronological, and detailed summary of the whole story."

**LLM evaluation prompts:**
- System: "You are a skilled writer and editor. Evaluate the quality of a summary of a short story by answering the questions provided."
- Same 4 questions as human evaluation with same 4-point scale

### Automatic Metrics Tested (Table 7)
- ROUGE (R1, R2, RL, RLS)
- BERTScore (Precision, Recall, F1)
- Llama-2 Perplexity
- AlignScore (faithfulness-specific)
- UniEval (multi-dimensional)
- MiniCheck (faithfulness-specific)
- BooookScore (coherence)
- FABLES (faithfulness)

### Key Metric Correlation Results (Table 7)
- Coverage is the ONLY attribute with moderate positive correlation to GPT-4 scores (r=.46*)
- BERTScore F1 shows statistically significant correlations with Coverage (r=.25*) and Faithfulness (r=.27*)
- ROUGE metrics show some significant correlations with Coverage (R1: .33*, R2: .36*, RL: .32*, RLS: .30*)
- No significant correlation between BooookScore coherence scores and writer coherence scores (r=.11, p=.18)
- FABLES shows significant but weak correlation with faithfulness (r=.29*, p<.05) but only using GPT-4
- AlignScore: statistically significant for Faithfulness only (r=.32*)
- UniEval: no significant correlations
- LLM self-evaluation: Claude shows NO correlation with writers on ANY attribute; GPT-4 shows weak-to-moderate correlations on Coverage (.46*) and Analysis (.21*)

## Figures of Interest
- **Fig 1 (page 3):** Summarization methods -- GPT-4/Claude do whole-story, Llama uses chunk-then-summarize
- **Fig 2 (page 6):** Writer evaluation interface with 4-point Likert scale questions
- **Fig 3 (page 6):** Example story openings at different Flesch-Kincaid reading levels (2nd, 6th, 11th grade)
- **Fig 4 (page 7):** Distribution of Likert score ratings by model and attribute -- shows GPT-4 and Claude cluster at 3-4, Llama more spread
- **Fig 5 (page 7):** Best analysis sentences from GPT-4 and Claude summaries
- **Fig 6 (page 7):** Pairwise ranking percentages -- GPT-4 52%/48% Claude, GPT-4 83%/17% Llama, Claude 91%/9% Llama
- **Fig 7 (page 8):** Detailed examples of span-level errors for each category with writer comments
- **Fig 8 (page 9):** Story length vs. summary quality scatter plots (no significant correlation for GPT-4/Claude; downward trend for Llama)
- **Fig 9 (page 10):** Confusion matrices between model self-ratings and writer ratings for GPT-4 and Claude
- **Fig 10 (page 19):** Streamlit apps for story submission and summary evaluation
- **Fig 11 (page 20):** Doccano-based fine-grained error annotation interface

## Results Summary

### Summary Quality (Table 4)
| Model | Coverage | Faithfulness | Coherence | Analysis | Avg |
|-------|----------|-------------|-----------|----------|-----|
| GPT-4 | 3.48 | 3.12 | 3.52 | 3.40 | 3.38 |
| Claude | 3.17 | 2.65 | 3.41 | 3.26 | 3.12 |
| Llama | 2.40 | 1.92 | 3.08 | 2.76 | 2.54 |

### Perfect Score Rates (Table 4)
| Model | Coverage | Faithfulness | Coherence | Analysis | Avg |
|-------|----------|-------------|-----------|----------|-----|
| GPT-4 | 56% | 44% | 60% | 56% | 54% |
| Claude | 39% | 30% | 59% | 43% | 43% |
| Llama | 12% | 8% | 32% | 20% | 18% |

### Error Counts (Table 5, total across all summaries)
- GPT-4: 71 total errors (19 coverage, 16 faithfulness, 18 coherence, 18 analysis)
- Claude: 87 total errors (21 coverage, 26 faithfulness, 24 coherence, 16 analysis)
- Llama: 194 total errors (38 coverage, 62 faithfulness, 24 coherence, 70 analysis)
- **Most common faithfulness errors**: Action (39 total, Llama=28), Feeling (23), Character (18)
- **Most common coherence error**: Missing Context (37 total)
- **Most common analysis error**: Unsupported (104 total, Llama=70)
- **Vagueness** is the dominant coverage error (64 total)

### Style Effects on Summary Quality (Table 6)
- Unreliable narrators harder for all models (reliable: 3.45/3.29/2.60 vs unreliable: 3.28/2.89/2.45 avg across GPT-4/Claude/Llama)
- Stories with detailed subplots slightly harder (detail-: 3.42/2.98/2.59 vs detail+: 3.31/3.36/2.44)
- Nonlinear discourse harder than linear (linear: 3.29/3.05/2.56 vs nonlinear: 3.61/3.32/2.50) -- though nonlinear paradoxically scores higher for GPT-4/Claude

### LLM as Evaluator (Section 6.4)
- Claude self-rates almost exclusively 3-4 (avg 3.67 vs writer avg 3.01)
- Claude overestimates faithfulness: gives 85% of summaries a 4, vs. writers' 27%
- Claude overestimates analysis: gives 85% a 4, vs. writers' 39%
- GPT-4 also overestimates but less severely (64% perfect faithfulness vs. writers' 44%)
- No correlation between Claude scores and writer scores on ANY attribute
- Weak correlation for GPT-4 on Coverage only (r=.46*)

### Reading Level
- No significant correlation between Flesch-Kincaid reading level and writer-assigned scores
- Average reading level of story collection: 6th grade
- Reading level captures sentence complexity/word length, NOT conceptual complexity

### Story Length
- Long-context models (GPT-4, Claude) show NO degradation on longer stories (up to 10K tokens)
- Llama shows downward trend with length (due to chunk-then-summarize losing information)
- No correlation between summary length and quality

## Limitations
- Small dataset: 25 stories from 9 writers
- Limited to three models (GPT-4, Claude-2.1, Llama-2-70B) from late 2023/early 2024
- Single prompting approach per model (no prompt engineering exploration)
- Writers self-select stories to share (potential bias toward stories they think are "summarizable")
- Cost and time constraints limited scale ($50/story + $1,150 for annotations; 60-90 min per story for researchers vs. 5-10 min for writers)
- Flesch-Kincaid is a limited proxy for writing complexity

## Testable Properties

- **Faithfulness error rate**: All three models produce faithfulness errors in >50% of summaries. For any story generation system that also summarizes, this rate should be tracked and compared.
- **Action and Feeling are hardest faithfulness categories**: Any faithfulness evaluator should weight character actions and emotions heavily, as these account for the majority of faithfulness errors.
- **LLM self-evaluation overestimates quality**: Claude gives 85% of summaries perfect faithfulness scores vs. 27% from writers. GPT-4 gives 64% vs. 44%. Any LLM-as-judge pipeline should be calibrated against this known bias.
- **Unsupported analysis is the single largest error category (104 instances)**: When LLMs produce thematic analysis, the majority of analysis errors are unsupported claims rather than wrong claims. An analysis quality checker should verify that claims are grounded in specific story evidence.
- **Missing context is the dominant coherence issue (37 instances)**: Summaries that introduce entities without context are the primary coherence failure mode, not grammatical or fluency issues.
- **Vagueness is the dominant coverage issue (64 instances)**: Models more often cover things vaguely than miss them entirely.
- **Chunk-then-summarize degrades with length**: Llama's chunking approach produces significantly more Character errors due to character conflation across chunks.
- **Long-context models maintain quality across story lengths up to 10K tokens**: No significant degradation for GPT-4 or Claude on stories up to ~9900 tokens.

## Relevance to Project

This paper is directly relevant to the metanovel project in several ways:

1. **Evaluation framework for generated narratives**: The 4-attribute, 13-error-category taxonomy provides a structured approach to evaluating whether story generation systems produce coherent, faithful, well-analyzed narratives. The same categories could be used to evaluate intermediate summaries or synopses generated during planning.

2. **LLM-as-judge calibration warning**: The paper demonstrates that LLM self-evaluation systematically overestimates quality, particularly for faithfulness and analysis. Any multi-agent system using LLM critics should be aware of this bias and potentially use the error taxonomy for more structured evaluation.

3. **Subtext and interpretation gaps**: The finding that models struggle with unreliable narrators, metaphor, and subtext interpretation is relevant for any system generating literary fiction that aims to include these elements. Generated stories with complex narrative techniques may need explicit verification.

4. **Error patterns for quality control**: The specific error patterns (Action/Feeling faithfulness errors, Missing Context coherence errors, Unsupported Analysis) provide concrete targets for quality-checking agents in a multi-agent pipeline.

5. **Writer collaboration methodology**: The study design (recruiting skilled writers, using unpublished stories, compensation structure) provides a template for future human evaluation of generated stories.

## Open Questions
- [ ] How do newer models (GPT-4o, Claude 3.5+, Llama 3+) perform on these same stories?
- [ ] Would more structured prompting (e.g., asking for interpretation separately from plot summary) reduce unsupported analysis errors?
- [ ] Can the error taxonomy be applied to evaluate consistency between story outlines and generated text?
- [ ] Does the faithfulness error pattern (Action > Feeling > Character) hold for longer narratives (novel-length)?
- [ ] Would retrieval-augmented approaches (providing character sheets, plot outlines) reduce faithfulness errors?

## Related Work Worth Reading
- Chang et al. (2024) - BooookScore: systematic exploration of book-length summarization with LLMs (most similar prior work)
- Fabbri et al. (2021) - SummEval: Re-evaluating summarization evaluation (foundational metrics work)
- Kim et al. (2024) - FABLES: Evaluating faithfulness and content selection in book-length summarization
- Wang et al. (2022) - SQuALITY: Building a long-document summarization dataset the hard way
- Piper et al. (2021) - Narrative theory for computational narrative understanding (theoretical grounding)
- Genette (1980) - Narrative discourse: An essay in method (the narrative theory framework used)

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey of story evaluation metrics; this paper provides concrete evidence that many automatic metrics (ROUGE, BERTScore) correlate poorly with human judgment on narrative summarization
- **Ahuja_2025_FlawedFictions** - also evaluates LLM narrative comprehension (plot hole detection); complementary finding that LLMs struggle with narrative reasoning

### New Leads (Not Yet in Collection)
- Chang et al. (2024) - "BooookScore: A systematic exploration of book-length summarization in the era of LLMs" - most similar evaluation methodology, applied to books
- Kim et al. (2024) - "FABLES: Evaluating faithfulness and content selection in book-length summarization" - faithfulness-specific evaluation for long narratives
- Piper et al. (2021) - "Narrative theory for computational narrative understanding" - theoretical framework connecting NLP to narratology
- Wang et al. (2022) - "SQuALITY: Building a long-document summarization dataset the hard way" - short story summarization dataset (public domain, unlike this paper's unpublished stories)

### Supersedes or Recontextualizes
- **Yang_2024_StoryEvaluationSurvey** - This paper provides empirical evidence that strengthens the survey's conclusion about poor metric-human correlation, specifically demonstrating that even trained metrics like UniEval and faithfulness-specific metrics like AlignScore show weak or no correlation with expert writer judgments on fiction summarization.
