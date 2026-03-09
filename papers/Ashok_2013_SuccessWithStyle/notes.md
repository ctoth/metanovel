# Implementation Notes: Success with Style (Ashok, Feng & Choi, 2013)

## What This Paper Does

Uses statistical stylometry to predict the success of novels (measured by Project Gutenberg download counts) from writing style features alone, achieving up to 84% accuracy with SVM classifiers across 8 genres. Identifies specific linguistic patterns that distinguish more successful from less successful literature.

## Key Findings for Story Generation

### 1. Successful Books Use More "Thinking" Verbs, Not "Feeling" Verbs

**The single most actionable finding:** More successful novels rely heavily on verbs describing thought processes (cognitive verbs) rather than explicit emotion words.

**Discriminative unigrams for MORE successful books (ADVENTURE genre, Table 4):**
- **Report/Quote:** said, words, says
- **Self-Reference:** I, me, my
- **Thinking Verbs:** and, which, thought, think, as, after, but, where, when, since, whenever
- **Prepositions:** (higher proportion overall)
- **Thinking Verbs category:** recognized, remembered

**Discriminative unigrams for LESS successful books:**
- **Negative words:** never, risk, worse, slaves, hard, murdered, bruised, heavy, prison
- **Body Parts:** face, arm, body, skin
- **Location:** room, beach, boy, hills
- **Emotional/Active Verbs:** want, went, took, promise
- **Extreme Words:** never, very, breathless, sacred, elephant, absolutely, perfectly
- **Love-Related:** desires, affairs

**Implication for generation:** Guide LLM prose toward showing characters *thinking* rather than *feeling*. Successful fiction externalizes cognition, not emotion.

### 2. POS Distribution Patterns

**More successful books have higher proportions of:**
- Prepositions (general)
- Determiners (general)
- Nouns (plural, proper singular)
- Coordinating conjunctions
- Numbers
- Pronouns (possessive, general WH, possessive WH)
- Adjectives (general, superlative)

**Less successful books have higher proportions of:**
- Adverbs (general, general WH)
- Verbs (base form, non-3rd singular present, past tense, past participle, 3rd person singular present, modal)
- Foreign words
- Symbols
- Interjections

**Key insight:** More successful = more nouns, prepositions, adjectives. Less successful = more verbs, adverbs. This maps to "show don't tell" -- successful fiction describes concrete things (nouns) and their properties (adjectives) in spatial/temporal relation (prepositions) rather than narrating actions (verbs) modified by manner (adverbs).

### 3. Syntactic Complexity Correlates with Success

**Phrasal tags (more successful):**
- PP (prepositional phrases), NP (noun phrases), WHNP (wh-noun phrases) -- higher
- VP (verb phrases), ADVP (adverb phrases), INTJ (interjections), FRAG (fragments) -- lower

**Clausal tags (more successful):**
- SBAR, SBARQ, SQ (complex/inverted sentence structures) -- higher
- S (simple sentence structure) -- lower

**Implication:** Successful fiction uses more syntactically complex sentences with subordinate clauses and embedded phrases, not simple subject-verb-object constructions.

### 4. Readability Inversely Correlates with Success

| Metric | More Successful | Less Successful |
|--------|----------------|-----------------|
| FOG index | 9.88 | **9.80** |
| Flesch index | 87.48 | **87.64** |

Lower FOG and higher Flesch = easier to read = LESS successful.

**This is counter-intuitive:** More successful novels are slightly HARDER to read, not easier. The conceptual complexity of good literary work may require syntactic complexity that works against readability.

### 5. Sentiment/Connotation Distribution

- Sentiment distribution alone is NOT strongly discriminative (Table 5 top)
- But connotation among discriminative unigrams IS informative (Table 5 bottom)
- The pattern varies significantly by genre

### 6. Genre-Specific Classification Performance

Best accuracy with unigram features (Table 2):

| Genre | # Books | Accuracy |
|-------|---------|----------|
| Adventure | 397 | 74.0% |
| Detective/Mystery | 374 | 72.0% |
| Fiction | 1148 | 73.0% |
| Historical Fiction | 374 | 82.0% |
| Love Stories | 342 | 69.0% |
| Poetry | 580 | 83.0% |
| Science Fiction | 902 | 77.0% |
| Short Stories | 1117 | 72.0% |

Best overall: PHR+CLS+Unigram features achieve up to **84%** in some genres.

### 7. Validation on Known Bestsellers (Table 9)

Classifier correctly predicts success for:
- Don Quixote (Cervantes)
- Other Voices, Other Rooms (Capote)
- The Fixer (Malamud)
- Robinson Crusoe (Defoe)
- A Tale of Two Cities (Dickens)
- Independence Day (Ford)
- Rabbit At Rest (Updike)
- American Pastoral (Roth)
- Dr Jekyll and Mr. Hyde (Stevenson)

Correctly predicts less successful:
- The Lost Symbol (Dan Brown) -- popular but stylistically less successful

Hemingway is a notable exception -- minimalist style resembles less successful books structurally, despite literary success. Suggests the classifier captures "typical" successful style, not universal.

### 8. Movie Script Domain (Section 7)

Applied to IMDB movie scripts with fantasy genre:
- Up to **89.3%** accuracy in FANTASY genre
- Only 15 instances per class, so limited statistical power
- But suggests the style-success connection transfers across domains

## Feature Categories (Section 3)

Five feature types used:
1. **Lexical choices** -- unigrams and bigrams
2. **Distribution of word categories** -- POS tag distributions
3. **Distribution of grammar rules** -- CFG production rules (4 encodings: lexicalized/unlexicalized, with/without grandparent)
4. **Distribution of constituents** -- phrasal and clausal tag distributions
5. **Distribution of sentiment and connotation** -- using MPQA subjectivity lexicon and connotation lexicon

## Dataset

- Source: Project Gutenberg
- Success metric: download counts (upper/lower thresholds per genre)
- 100 novels per genre (50 per class), balanced
- No single author has >2 books; same author never in both train and test
- 5-fold cross-validation with L2-regularized Linear SVM

## Applicability to Story Generation

**Direct uses:**
1. **Style evaluation metric:** POS distribution, constituent distribution, and readability can serve as post-generation quality signals. Compute these on generated text and compare to "successful" distributions.
2. **Prose guidance:** Prompt LLMs to favor nouns/adjectives over verbs/adverbs, cognitive verbs over emotion verbs, complex sentence structures over simple ones.
3. **Genre-specific tuning:** Different genres have different style profiles (Figure 1). Genre-conditioned generation should adjust style targets accordingly.

**Limitations:**
- Corpus is pre-1923 public domain literature (Gutenberg) -- style norms may differ from contemporary fiction
- Download counts conflate literary quality with popularity/accessibility
- 100 novels per genre is a small sample
- Hemingway exception shows the model captures dominant patterns, not all successful styles
- Features are surface-level; deeper narrative qualities (plot, character development) are not captured

## Key Quote

"More successful books favor the use of discourse connectives and prepositions to join and describe concepts compared to less successful books that use more verbs, adverbs, and rely more on explicit descriptions of actions and emotions."

## Collection Cross-References

### Already in Collection
- [[Pethe_2023_STONYBOOK]] — large-scale computational analysis of novels using similar stylistic features (POS distributions, readability metrics) on Project Gutenberg corpus
- [[Tao_2024_CATLLM]] — decomposes writing style into quantifiable word-level and sentence-level features as prompts for LLMs, closely related style-as-measurable-features approach
- [[Han_2025_PasticheNovelGeneration]] — style mastery as part of curriculum learning for novel generation, uses aspect-based style metrics
- [[Kumar_2025_PersonalizedStoryAuthorStyles]] — author writing style profiling using structured Claim-Evidence pairs across narrative dimensions
- [[Reagan_2016_EmotionalArcsStories]] — complementary computational analysis of fiction using Project Gutenberg, focuses on emotional arcs rather than style

### New Leads (Not Yet in Collection)
- [[Harvey_1953_BestSellingNovels]] — NOW IN COLLECTION — early systematic content analysis of best sellers; complements Ashok's style approach with content variables (emotion, readability, themes)
- Hall (2012) — *Hit Lit: Cracking the Code of the Twentieth Century's Biggest Bestsellers* — popular analysis of bestseller patterns
- Pitler and Nenkova (2008) — "Revisiting readability" — unified framework for predicting text quality, relevant to generation evaluation

### Cited By (in Collection)
- [[Bizzoni_2023_SentimentalMatters]] — cites this as prior work on computational literary quality prediction
- [[Kumar_2025_PersonalizedStoryAuthorStyles]] — references style feature extraction methodology
- [[Song_2017_DiscourseModeIdentification]] — related work on computational text style analysis

### Conceptual Links (not citation-based)
- [[Miall_1994_ForegroundingDefamiliarizationAffect]] — both study what makes literary text effective, but from opposite angles: Ashok finds surface-level POS patterns correlating with success, while Miall finds foregrounding (defamiliarization) drives reader affect — suggests successful fiction may work at both surface and deep levels simultaneously
- [[Ismayilzada_2024_CreativeShortStoryEvaluation]] — complementary finding that LLMs produce stylistically complex but less creative text, connecting to Ashok's observation that syntactic complexity correlates with literary success
- [[Wang_2024_Weaver]] — Weaver's Constitutional DPO with expert-annotated writing principles operationalizes some of the same style insights Ashok identifies statistically
