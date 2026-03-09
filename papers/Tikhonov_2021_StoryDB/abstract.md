# Abstract

## Original Text (Verbatim)

This paper presents StoryDB -- a broad multi-language dataset of narratives. StoryDB is a corpus of texts that includes stories in 42 different languages. Every language includes 500+ stories. Some of the languages include more than 20 000 stories. Every story is indexed across languages and labeled with tags such as a genre or a topic. The corpus shows rich topical and language variation and can serve as a resource for the study of the role of narrative in natural language processing across various languages including low resource ones. We also demonstrate how the dataset could be used to benchmark three modern multilanguage models, namely, mDistillBERT, mBERT, and XLM-RoBERTa.

---

## Our Interpretation

The paper addresses the lack of multilingual narrative datasets by extracting plot summaries from Wikipedia across 42 languages, cross-linking them by story ID, and tagging them with genres. The key contribution is making narrative data available beyond English, enabling cross-lingual experiments on narrative structure. For story generation research, StoryDB provides a large pool of genre-tagged plot outlines that could serve as training data for outline-level planning or as a benchmark for evaluating genre classification of generated narratives, though the data consists of plot summaries rather than full stories.
