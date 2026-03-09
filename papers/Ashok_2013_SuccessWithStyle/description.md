# Success with Style: Using Writing Style to Predict the Success of Novels

**Authors:** Vikas Ganjigunte Ashok, Song Feng, Yejin Choi
**Venue:** EMNLP 2013 (Conference on Empirical Methods in Natural Language Processing)
**Year:** 2013

## Summary

This paper demonstrates that statistical stylometry -- quantitative analysis of writing style features -- can predict the success of novels with up to 84% accuracy using SVM classifiers trained on Project Gutenberg books across eight genres. The study examines five categories of linguistic features (lexical choices, POS distributions, grammar rules, constituent structures, and sentiment/connotation) and identifies that more successful novels favor nouns, prepositions, adjectives, and cognitive verbs (thinking words) over verbs, adverbs, and explicit emotion words, use more syntactically complex sentence structures, and are actually slightly less readable than less successful novels. The work validates on known bestsellers beyond the training corpus and extends to movie scripts, establishing that surface-level writing style carries significant predictive signal about literary quality.

## Relevance to Metanovel

Moderate-to-high relevance as a **style evaluation and guidance tool** for generated prose. The specific POS and constituent distributions that characterize successful fiction can serve as quantitative targets for a style-checking evaluation agent, and the cognitive-verbs-over-emotion-verbs finding provides a concrete, actionable prose quality heuristic. However, the pre-1923 corpus limits direct applicability to contemporary fiction styles, and the surface-level features cannot capture deeper narrative qualities like plot structure or character development that other papers in the collection address.
