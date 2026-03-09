# STONYBOOK: A System and Resource for Large-Scale Analysis of Novels

**Authors:** Charuta Pethe, Allen Kim, Rajesh Prabhakar, Tanzir Pial, Steven Skiena
**Year:** 2023
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2311.03614

## One-Sentence Summary

STONYBOOK provides an open-source end-to-end NLP pipeline for annotating novels into standardized XML format, a corpus of 49,207 deduplicated annotated novels from Project Gutenberg and HathiTrust, and a web interface for large-scale aggregate literary analysis including character identification, interaction networks, book similarity, vocabulary, POS statistics, and readability metrics.

## Problem Addressed

The analysis of longform texts (novels) has been understudied in NLP due to model capacity limitations for full-length texts. There is a lack of standard annotation systems and exploratory interfaces for large-scale computational analysis of books, hindering both computational linguistics and digital humanities research.

## Key Contributions

- An open-source Python library for end-to-end NLP annotation of novels into a standard XML format, supporting Project Gutenberg and HathiTrust input formats with extensive text cleaning
- A deduplicated data resource of 49,207 annotated novels (17,289 from Project Gutenberg, 31,918 from HathiTrust) with metadata including authorship year and publication status
- An exploratory web interface (stonybook.org) providing per-book analysis including character occurrence visualization, character interaction networks, book similarity, representative vocabulary, POS statistics, and readability metrics
- Corpus-level aggregate analyses revealing that character mention frequency follows Zipf's/Benford's law distributions, and that POS tags form two inversely correlated groups (action-oriented vs. description-oriented books)

## Methodology

The system pipeline processes novels through the following stages:

1. **Preprocessing:** Gutenberg header/footer cleanup (improved version of the Gutenberg Python package); HathiTrust page-wise header/footer cleanup and front/back matter annotation using a neural classification model (McConnaughey et al., 2017)

2. **Section Header Identification:** Exhaustive rule-based search for section headers containing keywords like "Chapter", "Book", etc., with chapter numbering consistency checks (Pethe et al., 2020)

3. **Syntax Parsing** (via CoreNLP/Stanza or spaCy/neuralcoref):
   - Tokenization
   - Sentence splitting
   - Part-of-speech tagging
   - Lemmatization
   - Named Entity Recognition
   - Dependency parsing
   - Coreference resolution
   - Quote extraction and attribution

4. **Character Identification:**
   - Candidate augmentation: expand NER PERSON tags to include prefixed honorifics, tag all occurrences
   - Gender inference: dictionary lookup of honorific, pronoun coreference majority vote, external data source (Gender Guesser package)
   - Name mention clustering: map single-name mentions to closest full-name occurrence matching first or last name; find unique first/last/gender combinations; sort by frequency; filter to >2 total mentions

5. **Output:** Standardized XML format with POS, NER, dependency, character counts, coreference information

## Parameters

| Parameter | Value | Context |
|-----------|-------|---------|
| Character interaction window | 30 tokens | Two characters considered interacting if co-occurring within this window |
| Interaction threshold | >5 times | Minimum co-occurrences to count as "frequently interacting" |
| Character mention threshold | >2 mentions | Minimum to be included in final character list |
| doc2vec dimensions | 100 | Book embedding vectors |
| doc2vec epochs | 10 | Training epochs |
| doc2vec window size | 5 | Context window |
| Vocabulary size | 200,000 | Top words retained for doc2vec |
| Min word count | 100 | Minimum count to include in vocabulary |
| Representative vocab filter | 10,000 | Most common words in corpus used for representative vocabulary computation |

## Implementation Details

- **Annotation format:** XML with tags added/removed after each pipeline phase; utility functions built with lxml (Behnel et al., 2005)
- **Deduplication:** Following Kim et al. (2021) based on title, author, and content similarity across both corpora
- **NLP backends:** Either CoreNLP through Stanza (Qi et al., 2020) or spaCy with neuralcoref (Honnibal and Montani, 2017) -- user-selectable
- **Book similarity:** doc2vec (Le and Mikolov, 2014) trained on combined corpus, stop words stripped, tokens lemmatized; top 10 most similar books listed per corpus
- **Representative vocabulary:** Ratio of per-book normalized word frequency to global normalized frequency, sorted; also lists words common in corpus but absent from book
- **Readability metrics computed:** Flesch Reading Ease, Dale-Chall, ARI, Coleman-Liau, Gunning Fog, SMOG, Spache, Linsear Write
- **Code:** https://github.com/sbu-dsl/stonybook
- **Web interface:** https://www.stonybook.org

## Results Summary

### Corpus-Level Findings

- **Character frequency follows Zipf's/Benford's law:** Across 45,939 books with at least 9 characters, the distribution of character mention percentage by rank closely matches both Zipf's law and Benford's law distributions
- **Top 2 character ratio:** For most books, the ratio of the most frequent character's mentions to the second most frequent is <10; outliers (e.g., Robinson Crusoe at 67.75) feature a dominating protagonist
- **Protagonist gender over time:** In HathiTrust data with publication year metadata, the period 1851-1886 shows a sharp decline in percentage of male protagonists, coinciding with prominent female authors (Margaret Oliphant, Martha Finley, May Agnes Fleming)
- **POS correlations:** Eight POS categories form two distinct inversely correlated groups -- books lean either action-oriented (pronoun, adverb, verb, interjection) or description-oriented (conjunction, adjective, preposition, noun)

## Limitations

- Cannot directly distribute annotated HathiTrust texts due to copyright restrictions (only unique IDs and analysis artifacts are public)
- Character identification relies on NER PERSON tags plus heuristic clustering -- no evaluation of accuracy against ground truth is presented
- The pipeline uses existing NLP tools (CoreNLP/spaCy) whose accuracy on literary texts (archaic language, unusual names) is not assessed
- No evaluation of quote attribution accuracy
- Aggregate analyses are presented as "explorations and demonstrations more than definitive treatments"
- The corpus is limited to English-language fiction

## Relevance to Metanovel

- **Corpus resource for training/evaluation:** The 49,207 annotated novels provide a massive resource for studying narrative structure, character patterns, and writing style at scale -- potentially useful for training data extraction or establishing ground-truth patterns for generated narrative evaluation
- **Character analysis patterns:** The character mention frequency distribution (Zipf's law), interaction network extraction, and gender analysis methodologies provide quantitative benchmarks for evaluating whether generated novels produce realistic character distributions and interaction patterns
- **POS action/description dichotomy:** The finding that books cluster into action-oriented vs. description-oriented POS profiles is directly relevant to controlling narrative style in generation -- a generated novel's POS distribution could be measured against these corpus-level norms
- **XML annotation format:** The standardized annotation format could serve as an intermediate representation for analyzing generated narratives through the same pipeline, enabling direct comparison of generated vs. human-authored fiction
- **Book similarity via doc2vec:** The embedding approach provides a method for measuring whether generated stories fall within the distribution of real novels or are stylistic outliers

## Open Questions

- [ ] How accurate is the character identification pipeline on novels with unusual names, non-Western names, or characters referred to primarily by description rather than name?
- [ ] What is the quote attribution accuracy? The paper does not evaluate this.
- [ ] Could the XML annotation format be adapted for annotating generated stories in a multi-agent pipeline?
- [ ] Are the doc2vec embeddings available for download, or would they need to be retrained?
- [ ] How does the character interaction network extraction compare to more sophisticated approaches (e.g., dialogue-based, event-based)?

## Related Work Worth Reading

- Bamman et al. (2014) - "A Bayesian mixed effects model of literary character" -- BookNLP pipeline for NLP-driven book analysis
- Pethe et al. (2020) - "Chapter Captor: Text Segmentation in Novels" -- chapter/section boundary detection in novels
- Kim et al. (2021) - "Cleaning dirty books: Post-OCR processing for previously scanned texts" -- deduplication and OCR cleanup methodology used by STONYBOOK
- Elson et al. (2010) - "Extracting social networks from literary fiction" -- character social network extraction
- Dekker et al. (2019) - "Evaluating named entity recognition tools for extracting social networks from novels" -- comparison of character identification approaches

---

## Collection Cross-References

### Already in Collection
- (none found)

### New Leads (Not Yet in Collection)
- **Bamman et al. (2014)** - "A Bayesian mixed effects model of literary character" -- The BookNLP pipeline is the closest prior work and primary comparison point; provides NLP-driven book analysis with character identification and quote attribution. Relevant for understanding the state of the art in novel annotation before STONYBOOK.
- **Elson et al. (2010)** - "Extracting social networks from literary fiction" -- Foundational work on extracting character interaction networks from novels, which STONYBOOK builds upon. Directly relevant to understanding character relationship dynamics in fiction.
- **Pethe et al. (2020)** - "Chapter Captor: Text Segmentation in Novels" -- The chapter/section detection method used by STONYBOOK. Relevant for any system that needs to understand novel structure at the chapter level.
- **Kim et al. (2021)** - "Cleaning dirty books: Post-OCR processing for previously scanned texts" -- The deduplication and OCR cleanup methodology underlying STONYBOOK's corpus quality. Relevant for building clean training corpora from digitized book collections.
- **Dekker et al. (2019)** - "Evaluating named entity recognition tools for extracting social networks from novels" -- Comparative evaluation of character identification approaches that contextualizes STONYBOOK's character identification choices.
