# Abstract

## Original Text (Verbatim)

Conventional bag-of-words approaches for topic modeling, like latent Dirichlet allocation (LDA), struggle with literary text. Literature challenges lexical methods because narrative language focuses on immersive sensory details instead of abstractive description or exposition: writers are advised to *show, don't tell*. We propose Retell, a simple, accessible topic modeling approach for literature. Here, we prompt resource-efficient, generative language models (LMs) to *tell* what passages *show*, thereby translating narratives' surface forms into higher-level concepts and themes. By running LDA on LMs' retellings of passages, we can obtain more precise and informative topics than by running LDA alone or by directly asking LMs to list topics. To investigate the potential of our method for cultural analytics, we compare our method's outputs to expert-guided annotations in a case study on racial/cultural identity in high school English language arts books.

---

## Our Interpretation

The paper addresses the fundamental mismatch between how literary fiction conveys meaning (through concrete sensory detail, i.e., "showing") and how topic models work (by finding patterns in word frequencies, which favor abstract/expository vocabulary). By inserting an LM "translation" step that converts showing into telling before running LDA, the method bridges this gap cheaply with small models. For the metanovel project, this is relevant both as a thematic evaluation tool for generated fiction and as a formalization of the show-vs-tell creative writing principle that could inform prose quality assessment.
