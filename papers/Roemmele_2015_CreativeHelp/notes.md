# Creative Help: A Story Writing Assistant

**Authors:** Melissa Roemmele, Andrew S. Gordon
**Year:** 2015
**Venue:** International Conference on Interactive Digital Storytelling (ICIDS 2015), Springer
**DOI/URL:** https://link.springer.com/chapter/10.1007/978-3-319-27036-4_8

## One-Sentence Summary
Creative Help is a web-based writing assistant that generates next-sentence suggestions via case-based reasoning over a 20-million-story corpus, with an edit-distance-based evaluation mechanism that measures suggestion quality by how much users modify them.

## Problem Addressed
Previous interactive storytelling systems either acted as fully autonomous story generators or required users to operate within highly constrained domain models. There was no system that served as an assistive tool giving writers control over the narrative while providing open-domain sentence suggestions, nor was there an objective evaluation methodology for measuring the helpfulness of such suggestions beyond questionnaire-based ratings.

## Key Contributions
- **Creative Help application**: A web-based story writing assistant where users type `\help\` to receive next-sentence suggestions, which they can freely edit, keep, or delete
- **Edit-distance evaluation paradigm**: Using normalized Levenshtein edit distance between original suggestions and user modifications as an objective measure of suggestion quality -- fewer edits = more helpful suggestion
- **Case-based reasoning generation model**: Retrieves the next sentence from the most similar story in a large corpus using tf-idf cosine similarity via Apache Lucene
- **Diegetic vs extradiegetic filtering**: Explores whether filtering corpus sentences by narrative level (story-world events vs narrator commentary) improves suggestion quality
- **Corpus scale**: 20,337,098 stories (~681 million sentences) extracted from weblog posts using a story classifier

## Methodology
1. User writes a story in a web text box
2. When user types `\help\`, the system takes the sentence immediately before the help request
3. System uses Apache Lucene to find the most similar sentence in the corpus via tf-idf cosine similarity
4. System returns the sentence that immediately follows the matched sentence in the source story
5. The suggestion appears in the text; the application tracks all keystrokes in the suggestion area
6. After 1 minute of no edits, or upon deletion (fewer than 10 characters remain), the suggestion is logged with its final modified form
7. Normalized Levenshtein edit distance is computed between original and modified suggestion

### Four Models Compared
| Model | Corpus | Constraint |
|-------|--------|-----------|
| **full** | ~20M stories (680M sentences) | None |
| **reduced** | ~1M stories (subset) | None |
| **diegetic** | ~20M stories | Only diegetic sentences matched and returned |
| **random** | Full corpus | Random sentence (no similarity matching) |

### Diegetic Classification
- Used Sagae et al.'s [17] tool to automatically label each sentence as "diegetic" (story-world events) or "extradiegetic" (narrator commentary)
- Hypothesis: diegetic sentences are more informative for story continuation
- Both the query match and the returned suggestion must be diegetic

## Key Equations

**Normalized Levenshtein Edit Distance:**
$$
d_{norm} = \frac{d_{lev}(s_{original}, s_{modified})}{\max(|s_{original}|, |s_{modified}|)}
$$
Where:
- $d_{lev}$ = Levenshtein edit distance (insertions, deletions, substitutions)
- $s_{original}$ = original suggestion text
- $s_{modified}$ = user's modified version
- Range: [0, 1] where 0 = no edits, 1 = completely replaced

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Corpus size (full) | ~20,337,098 stories | Weblog posts Jan 2010 - Aug 2014 |
| Corpus size (reduced) | ~1,000,000 stories | Subset matching SayAnything corpus size |
| Total sentences | 681,921,109 | Stanford CoreNLP tokenized |
| Participants | 24 | Employees at research organization |
| Writing time | 20 minutes | Suggested minimum |
| Suggestions per user (avg) | ~16 | 378 total across 24 users |
| Suggestions per model (avg) | ~4 per user | Random assignment per help request |
| Suggestion expiry timeout | 1 minute | No edits for 60 seconds = finalized |
| Deletion threshold | <10 characters remaining | Considered deleted |
| Starter sentences | 20 | Hand-written first-person prompts |

## Implementation Details
- **Web frontend**: Text box with `\help\` trigger command
- **Backend**: CherryPy server
- **Search engine**: Apache Lucene for tf-idf indexing and cosine similarity
- **Database**: SQLite for logging suggestions (original, modified, model, status)
- **Sentence segmentation**: Stanford CoreNLP sentence tokenizer
- **Story corpus source**: Public weblog posts classified as stories using Gordon & Swanson [4] classifier
- **Modification tracking**: JavaScript keystroke listener on the suggestion text area
- **Suggestion states**: modified (edits made), deleted (<10 chars remain), lost (text area tracking failed, e.g. cut-paste), expired (no edits for 1 min)
- **Statistical test**: Stratified shuffling (compute-intensive randomization test) [14]

## Figures of Interest
- **Fig 1 (page 3):** Screenshot of the Creative Help web interface showing the text box with a story being written and the `\help\` command at the end
- **Fig 2 (page 9):** Eight example suggestions from all four models showing the story context, the generated suggestion, and the user's modification (including deletions, no-change retentions, entity replacements, and complete rewrites)
- **Table 1 (page 5):** List of 20 starter sentences for story initialization
- **Table 2 (page 8):** Mean normalized edit distance and deletion rate by model

## Results Summary

| Model | Edit Distance | Deletion Rate |
|-------|--------------|---------------|
| random | 0.760 | 0.628 |
| reduced | 0.729 | 0.573 |
| **full** | **0.672** | **0.516** |
| diegetic | 0.718 | 0.556 |

- **Full model performed best** with lowest edit distance (0.672) and lowest deletion rate (51.6%)
- Marginally significant difference between full and random models (p=.072 for edit distance, p=.090 for deletion rate)
- No significant difference between full and reduced corpus sizes, suggesting corpus scale beyond 1M stories provides diminishing returns
- Diegetic filtering did **not** improve suggestions -- possibly because filtering reduces the matching pool, or because users' help requests didn't align with narrative level boundaries
- Even the best model had over 50% of suggestions deleted, indicating substantial room for improvement
- Users employed diverse modification strategies: entity name replacement, meaning-preserving rewrites, complete transformations retaining only a few phrases

## Limitations
- Small sample size (24 users, 378 total suggestions, ~4 per model per user) limits statistical power
- Only marginal significance achieved; the authors note a larger user base might reveal clearer differences
- Generation model only considers the single sentence immediately before the help request, ignoring broader story context
- Diegetic classifier may mislabel sentences, causing narrative-level mismatches between user's contribution and the suggestion
- No neural/learned generation models tested (pre-dates transformer era)
- Corpus is entirely first-person personal narratives from blogs, limiting domain diversity
- The edit-distance metric doesn't distinguish between types of edits (e.g., fixing a name vs. rewriting meaning)

## Testable Properties
- Normalized edit distance must be in [0, 1]
- Deleted suggestions should have modified text < 10 characters
- Context-aware models (full, reduced, diegetic) should produce lower mean edit distances than the random baseline
- Larger corpus should produce equal or better similarity matches (more candidates)
- Suggestions from the same source story as a highly-similar match should be more contextually appropriate than random sentences

## Relevance to Project
This paper is an early precursor to the human-AI collaborative writing paradigm. Its key contributions to the metanovel project are:

1. **Edit-distance as evaluation signal**: The idea that user edits to AI suggestions provide an objective quality metric is directly applicable to human-in-the-loop story generation evaluation, similar to the USER metric in Akoury_2020_STORIUM
2. **Case-based reasoning for narrative continuation**: The retrieval-based approach (find similar context in corpus, return what follows) is a precursor to RAG-based story generation approaches like GROVE (Wen_2023_GROVE)
3. **Diegetic/extradiegetic distinction**: The narrative level concept, though unsuccessful here, connects to narratological frameworks in the collection (Barthes_1966, Akimoto_2012) and could inform which parts of generated text to use as context for continuation
4. **Human-AI collaborative writing**: Establishes the paradigm where the writer maintains control and the AI provides suggestions, relevant to designing the human-in-the-loop capabilities of the metanovel framework

The paper is historically significant as an early interactive story writing assistant but its technical approach (tf-idf retrieval from blog stories) has been superseded by neural and LLM-based methods.

## Open Questions
- [ ] Would the edit-distance evaluation paradigm work for longer suggestions (paragraphs vs sentences)?
- [ ] Could the diegetic filtering work better with improved narrative-level classifiers?
- [ ] How does this retrieval approach compare to modern embedding-based retrieval for story suggestions?

## Related Work Worth Reading
- Swanson, R., Gordon, A.S.: Say Anything: Using Textual Case-Based Reasoning to Enable Open-Domain Interactive Storytelling. ACM TIIS 2(3), 1-35 (2012) -- the direct predecessor system
- Swanson, R., Gordon, A.S.: A Comparison of Retrieval Models for Open Domain Story Generation. AAAI Spring Symposium (2009) -- compares retrieval models for story generation
- Li, B., Lee-Urban, S., Johnston, G., Riedl, M.: Story Generation with Crowdsourced Plot Graphs. 27th AAAI (2013) -- alternative approach using plot graphs
- Pérez y Pérez, R., Sharples, M.: MEXICA: A computer model of a cognitive account of creative writing. JETAI 13(2), 119-139 (2001) -- cognitive model of creative writing

## Collection Cross-References

### Already in Collection
- (none of the cited papers are in the collection)

### New Leads (Not Yet in Collection)
- Swanson & Gordon (2012) — "Say Anything: Using Textual Case-Based Reasoning to Enable Open-Domain Interactive Storytelling" — direct predecessor to Creative Help; established case-based reasoning for open-domain storytelling
- Li et al. (2013) — "Story Generation with Crowdsourced Plot Graphs" — structured planning-based alternative to retrieval-based story generation

### Cited By (in Collection)
- [[Akoury_2020_STORIUM]] — cites as an example of machine-in-the-loop storytelling; their USER metric (measuring preserved text from author edits) is a direct evolution of the edit-distance evaluation concept introduced here

### Conceptual Links (not citation-based)
- [[Akoury_2020_STORIUM]] — Strong connection: STORIUM's USER metric generalizes Creative Help's edit-distance evaluation to a richer paradigm where the amount of text preserved from AI suggestions measures quality, both establishing that user edits to AI-generated text serve as an objective quality signal superior to disconnected questionnaire evaluation
- [[Li_2024_AIWritingAssistance]] — Moderate: studies the same human-AI collaborative writing paradigm, finding that AI editing assistance preserves writer ownership while AI content generation (closer to Creative Help's suggestion mode) reduces perceived ownership and writing diversity
- [[Wen_2023_GROVE]] — Moderate: modern retrieval-augmented story generation that retrieves relevant examples from a story corpus as few-shot prompts, representing the evolution of Creative Help's corpus-retrieval approach from tf-idf matching to semantic retrieval with evidence chain construction
- [[Paton_2008_DraftingDevelopingFiction]] — Moderate: empirical documentation of professional writers' iterative processes (idea generation, research, development, drafting, editing) provides the real-world process model that validates tools like Creative Help which support rather than replace the human writing process
