# CMDAG: A Chinese Metaphor Dataset with Annotated Grounds as CoT for Boosting Metaphor Generation

**Authors:** Yujie Shao, Xinrong Yao, Xingwei Qu, Chenghua Lin, Shi Wang, Stephen W. Huang, Ge Zhang, Jie Fu
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2402.13145)
**DOI/URL:** https://arxiv.org/abs/2402.13145

## One-Sentence Summary

This paper provides a large-scale annotated Chinese metaphor corpus (~28K sentences) with tenor/vehicle/ground annotations and demonstrates that using "ground" as a Chain-of-Thought input improves LLM metaphor generation quality across clarity, creativity, and authentic expression.

## Problem Addressed

Existing Chinese metaphor/simile datasets either lack ground annotations entirely, lack both tenor and vehicle word-level annotations, or do not provide contextual sentences alongside annotations. CMDAG fills this gap by providing a comprehensive corpus with all three components (tenor, vehicle, ground) annotated at the word level, drawn from diverse Chinese literary sources, and released as open-source.

## Key Contributions

- A large-scale annotated Chinese metaphor corpus of ~28K sentences from 113,154 literary works spanning prose/poems, song lyrics, contemporary poems, and hip-hop/rap lyrics
- Comprehensive annotation guidelines for Chinese metaphor that handle similes, personifications, juxtapositions, and hyperboles, with a two-stage annotation process (preliminary + refined)
- A novel ground annotation structure combining an Adjective + Noun format that delineates the shared characteristic (noun) between tenor and vehicle while the adjective highlights the dimension
- Demonstration that integrating "ground" as Chain-of-Thought (CoT) input enables LLMs to generate metaphors with higher percentage of reasonable outputs, though with a slight decline in creativity and authentic expression scores
- Two metaphor generation tasks: Task 1 (Ground Identification: given tenor+vehicle, generate ground then metaphor) and Task 2 (Vehicle Identification: given tenor+ground, generate vehicle then metaphor)

## Methodology

### Dataset Construction

1. **Raw Collection**: ~153K probable metaphorical sentences collected from Chinese literary sources online (prose, poems, song lyrics, rap/hip-hop lyrics)
2. **Heuristic Filtering**: Sentences filtered using two rules:
   - Contains Chinese simile comparators ("like/similar to/as if": "像", "好似", "如同", etc.)
   - Metaphor identification via dependency parsing: sentence classified as metaphorical if subject and object are not highly related (following Su et al. 2017)
3. **Cosine Similarity Threshold**: Subject-object pairs with cosine similarity $\leq 0.575$ (from Su et al. 2017) are kept as likely metaphors
4. **Two-Stage Annotation**:
   - **Preliminary Annotation**: 20 Chinese college students identify genuine metaphors, highlight potential tenors and vehicles; each sample annotated by 2 annotators
   - **Refined Annotation**: Second cohort of annotators with Master's/Doctor's degrees in Chinese Literature refine annotations, adding ground labels with adjective+noun structure; each piece assessed by at least 3 annotators
5. **Ground Label Structure**: Adjective + Noun (形容词 + 名词), where noun delineates the shared characteristic between tenor and vehicle, and adjective highlights the dimension

### Metaphor Generation Pipeline

1. **In-Context Learning (ICL)**: Provide few-shot examples from annotated corpus
2. **Chain-of-Thought (CoT) Prompting**: After ICL, ask model to generate ground from tenor-vehicle or tenor-ground pairs, then use that CoT output to generate the metaphor
3. **Example Clustering**: Two methods to select diverse few-shot examples:
   - Sentence-level embeddings clustering (K-means on [CLS] token embeddings)
   - Word-level embeddings clustering (K-means on per-token embeddings)

### Experimental Settings (6 total)

**Task 1 (Ground Identification):**
- Setting 0: Tenor+Vehicle pairs only, generate metaphor (no annotation, no CoT)
- Setting 1: Tenor+Vehicle pairs + annotated examples (sentence-level clustering), generate ground then metaphor (CoT)
- Setting 2: Same as Setting 1 but with word-level clustering

**Task 2 (Vehicle Identification):**
- Settings 0/1/2: Same structure as Task 1 but input is Tenor+Ground, model generates Vehicle then metaphor

## Key Equations

$$
\cos(\mathbf{w}, \mathbf{v}) = \frac{\sum_{i=1}^{n} w_i v_i}{\sqrt{\sum_{i=1}^{n} w_i^2} \sqrt{\sum_{i=1}^{n} v_i^2}}
$$

Where: **w** and **v** are n-dimensional word embedding vectors for the subject and object of a sentence. Used to filter non-metaphorical sentences (threshold $\leq 0.575$).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Cosine similarity threshold | cos(w,v) | - | 0.575 | - | From Su et al. (2017); sentences with subject-object similarity below this are kept as likely metaphors |
| Evaluation score range | - | points | - | 1-3 | 1=minimum, 3=maximum for each criterion |
| Test set size | - | sentences | 250 | - | Selected from CMDAG for experiments |
| Number of preliminary annotators | - | people | 20 | - | Chinese college students |
| Refined annotators per sample | - | people | 3+ | - | Master's/Doctor's in Chinese Literature |

## Implementation Details

- **Models tested**: GPT-3.5, GPT-4, Belle (Chinese LLM), Baichuan (13B Chinese LLM), Chinese-alpaca-33B, ERNIE (Baidu)
- **Clustering for ICL**: K-means on sentence-level or word-level embeddings to select diverse few-shot examples
- **Ground structure**: Always Adjective + Noun (形容词 + 名词); a curated noun list excludes generic terms like "样子" (appearance), "特征" (feature), "感受" (feeling), "感觉" (sensation)
- **Code**: https://github.com/JasonShao55/Chinese_Metaphor_Explanation

## Figures of Interest

- **Fig 1 (page 0):** Sketch map of the metaphorical language writing process showing tenor/vehicle/ground relationship
- **Fig 2 (page 4):** Word clouds of tenors, vehicles, ground adjectives, and ground nouns -- shows the vocabulary distribution of annotated components
- **Fig 3 (page 5):** Flowchart illustrating Task 1 with and without CoT, and with CoT + embedding clustering -- demonstrates how ground-based CoT produces more contextually appropriate metaphors

## Results Summary

### Task 1 (Ground Identification) - Table 5
- **Baichuan** achieves highest Final Scores across all settings (2.4-2.49), outperforming GPT-4 and GPT-3.5
- Setting 1 (sentence-level clustering + CoT) generally produces best results
- GPT-4 gets highest clarity (2.92-2.98) but lower creativity (1.6-1.66)

### Task 2 (Vehicle Identification) - Table 6
- Similar pattern: Baichuan leads, ERNIE lags
- Generally lower scores than Task 1 across the board

### Reasonable Metaphor Percentage (Table 7)
- Grounds-based CoT improves percentage of reasonable metaphors generated
- GPT-4 with CoT: 44.8-54.8% reasonable (Task 1), compared to 38% without
- Belle generates fewest reasonable metaphors (~11-14%)

### Criteria Relationships (Table 8)
- Task 1: Creativity has highest Pearson correlation with Final Score (0.71), followed by Authentic Expression (0.68), then Clarity (0.28)
- Task 2: Clarity has highest correlation (0.85), then Creativity (0.72), then Authentic Expression (0.41)

### Key Finding on CoT
- Grounds-based CoT generates fewer total reasonable metaphors but with comparable or slightly better quality scores
- CoT limits LLMs' tendency to explore novel vehicles and grounds, constraining creativity
- LLMs without CoT generate more sentences overall but more are unreasonable

## Limitations

- Chinese metaphor generation is still an under-explored task with significant room for improvement
- Grounds-based CoT can limit creativity by constraining vehicle/ground exploration
- Belle generates much fewer reasonable metaphors than GPT-series, suggesting Chinese-specific pretraining helps but model quality matters
- GPT-4 and GPT-3.5 cannot always generate reasonable Chinese metaphors
- Evaluation is labor-intensive: expert annotators with Master's/PhD in Chinese Literature required
- Dataset is Chinese-only; cross-lingual applicability not tested

## Testable Properties

- **Cosine similarity filter**: Metaphorical sentences should have subject-object cosine similarity <= 0.575
- **Ground structure**: All ground annotations must follow Adjective + Noun format
- **Annotation agreement**: Each sample in refined annotation assessed by >= 3 annotators
- **Evaluation score bounds**: All scores (Clarity, Creativity, Authentic Expression, Final Score) must be in [1, 3]
- **CoT effect on reasonableness**: Adding CoT should increase or maintain percentage of reasonable metaphors compared to no-annotation baseline

## Relevance to Project

This paper is relevant to the metanovel project in two specific ways:

1. **Figurative language generation**: The ground-based CoT approach demonstrates a structured method for generating metaphors that could be integrated into a story generation pipeline's prose enrichment stage. The decomposition of metaphor into tenor/vehicle/ground provides a controllable interface for generating figurative language with specific semantic targets.

2. **Evaluation criteria for figurative language**: The four-aspect rating system (Clarity, Creativity, Authentic Expression, Final Score) with defined scales provides a reusable evaluation framework for assessing the quality of figurative language in generated narratives.

The paper's focus on Chinese makes it particularly relevant if the project targets multilingual fiction. However, the methodology (CoT for figurative language, structured annotation of metaphor components) is language-agnostic in principle.

## Open Questions

- [ ] Would the ground-based CoT approach transfer to English metaphor generation?
- [ ] Can the Adjective+Noun ground structure be extended to more complex figurative devices (allegory, extended metaphor)?
- [ ] Would integrating ground annotations into a story generation pipeline's prose-writing stage measurably improve narrative quality?
- [ ] How does the cosine similarity threshold of 0.575 generalize across different embedding models?

## Related Work Worth Reading

- Chakrabarty et al. (2020, 2021) - Simile generation and metaphor generation with conceptual mappings
- Li et al. (2022a, 2022b, 2023) - Nominal metaphor generation with multitask learning; metaphor detection via explicit basic meanings
- Stowe et al. (2021) - Metaphor generation with conceptual mappings (ACL-IJCNLP)
- Yang et al. (2023) - "Fantastic expressions and where to find them": Chinese simile generation with multiple constraints (ACL)
- Zhang et al. (2021) - Writing polishment with simile: Task, dataset and a neural approach (AAAI)
- Zheng et al. (2020) - "Love is as complex as math": Metaphor generation system for social chatbot

## Collection Cross-References

### Already in Collection
- **Chakrabarty_2023_FalsePromiseCreativity** - Related work on creative writing evaluation; CMDAG cites Chakrabarty's simile/metaphor generation work
- **He_2023_HAUSER** - Directly related: holistic evaluation system for simile generation with component-level analysis (topic, vehicle, property) paralleling CMDAG's tenor/vehicle/ground

### New Leads (Not Yet in Collection)
- Stowe et al. (2021) - "Metaphor generation with conceptual mappings" - relevant for understanding metaphor as structured mapping
- Yang et al. (2023) - "Fantastic expressions and where to find them" - Chinese simile generation with constraints, directly extends this line of work
- Li et al. (2023) - "Metaphor detection via explicit basic meanings" - could inform metaphor-aware evaluation

### Supersedes or Recontextualizes
- None -- this is a dataset/resource paper that complements rather than supersedes existing work in the collection
