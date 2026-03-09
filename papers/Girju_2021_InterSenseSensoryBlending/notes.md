# Inter-Sense: An Investigation of Sensory Blending in Fiction

**Authors:** Roxana Girju, Charlotte Lambert
**Year:** 2021
**Venue:** CEUR-WS.org 2021
**DOI/URL:** https://arxiv.org/abs/2110.09710

## One-Sentence Summary
This paper provides a data-driven analysis of how the five basic senses (sight, hearing, touch, taste, smell) are represented and blended in fiction writing, using distributional-semantic word embeddings on 8,000+ Project Gutenberg books to identify sensory descriptor clusters and cross-modal blending patterns.

## Problem Addressed
Despite sensory language being critical to reader immersion and empathy in fiction, there has been no systematic large-scale computational analysis of how writers blend and combine different sensory modalities in their prose.

## Key Contributions
- Large-scale corpus analysis of sensory descriptors across all five senses in 8,763 fiction books from Project Gutenberg
- Distributional-semantic method (Word2Vec/fastText embeddings on sensory context windows) for automatically identifying and classifying sensory descriptors
- PCA-based visualization revealing 7 distinct sensory blending clusters showing how different senses intermingle in fiction
- Quantitative evidence for which sense pairs most commonly co-occur: smell-taste and smell-touch cluster most tightly; sight forms its own distinct clusters; hearing-smell and hearing-touch blend readily
- Identification of 14 cross-sensory descriptors (words appearing with 2+ senses) including "eyes", "seemed", "said", "n't", "never", "man", "little", "face", "time", "ever", "moment", "still", "hand", "words"

## Methodology

### Data Collection
- 8,763 fiction books from Project Gutenberg via the *Gutenberg, dammit* corpus (v0.0.2)
- Selected all English books with "Fiction" in subject category
- 4,495 unique authors; author birth years range 750 BCE to 1961
- Tokenized and POS-tagged using Penn Treebank style
- Removed stop words and light verbs (to be, have, go, come, make)

### Seed Word Lists
- 5 non-overlapping seed word lists, one per sense, 15-25 words each
- Selected from WordNet using hypernymy, hyponymy, and morphological relations
- Expanded to ~150-250 seeds per sense including all morphological variations with POS tags

| Sense | Sample Seeds |
|-------|-------------|
| Sight | see, look, visual, glance, stare, gaze, view, observe, notice, watch |
| Hearing | hear, listen, sound, loud, quiet, soft, audible, audio, voice, silence |
| Touch | touch, feel, sense, sensation, rub, perceive, grasp, press, gentle, light |
| Taste | taste, flavor, savor, savour, palate, bite, mouthful, morsel, eat, teeth |
| Smell | smell, scent, odor, odour, perfume, fragrance, essence, inhale, aroma, olfaction |

### Descriptor Extraction
- For each seed in each modality list, extracted content words (nouns, verbs, adjectives, adverbs) from context windows
- Tested 4 window sizes: +/- 4, +/- 10, +/- 15, +/- 25 words
- Context windows cut at sentence boundaries (punctuation marks)
- Applied frequency cutoffs to filter descriptors (varied by window size)
- Best window size: +/- 4 (explained most variance: 0.526 Word2Vec, 0.737 fastText)
- Best cutoff for +/- 4 window: 30 (word must appear in at least 30 context windows)

### Computational Model
- Trained Word2Vec (CBOW, gensim, 200-dim hidden layer, min freq 10, 20 iterations) and fastText (CBOW, 100-dim, min freq 5, 5 epochs) on all extracted context windows
- Distance between descriptors i and j calculated as:

## Key Equations

$$
D_{ij} = 0.5 * (1 - p_{ij})
$$
Where: $p_{ij}$ is the Pearson correlation between word vectors of descriptors $i$ and $j$. Distance ranges from 0 (semantic identity) to 1 (semantic opposition).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Context window size | - | words | +/- 4 | +/- 4 to +/- 25 | Best performance at +/- 4 |
| Descriptor cutoff | - | count | 30 | 30-8000 | Min context window appearances |
| Word2Vec hidden size | - | dims | 200 | - | CBOW architecture |
| Word2Vec min freq | - | count | 10 | - | - |
| Word2Vec iterations | - | count | 20 | - | - |
| fastText vector size | - | dims | 100 | - | CBOW architecture |
| fastText min freq | - | count | 5 | - | - |
| fastText epochs | - | count | 5 | - | - |
| PCA components | - | count | 2 | - | PC1 explains 34.5%, PC2 explains 19.65% |
| Focus point radius | - | distance | 30 | - | Based on average pairwise sense distances |

## Implementation Details
- PCA with 2 principal components on per-sense distance matrices
- Word2Vec produced more coherent clusters than fastText despite fastText explaining more variance
- Top 200 most frequent descriptors per sense used for analysis
- POS distribution of top 200 descriptors: nouns (~80), verbs (~65), adverbs (~22), adjectives (~20)

## Figures of Interest
- **Fig 3 (page 9):** Average pairwise distance between sense pairs - smell-smell is tightest cluster, followed by hearing-smell, sight-smell, smell-taste; smell-touch also close; sight-hearing/sight-touch/sight-taste are most distant
- **Fig 4 (page 10):** Focus point analysis (radius 30) - smell-smell has ~400 pairs within radius, hearing-smell ~300, confirming smell as the most clustered sense
- **Fig 5 (page 11):** The 14 cross-sensory descriptors with their sense distributions - "eyes" dominates across all senses but mostly sight; "words" appears in both hearing and taste contexts
- **Fig 6 (page 13):** PCA score plot showing 7 labeled clusters of sensory blending - the key visualization showing how senses blend in embedding space

## Results Summary

### Seven Sensory Blending Clusters (from PCA, Fig 6):
1. **Cluster #1** (Sight verbs): *see, notice, appear, observe, look, watch* - high PC2, low PC1
2. **Cluster #2** (Sight nouns): *look, appearance, view, gaze* - mid PC2
3. **Cluster #3** (Body parts - Touch/Taste blend): *finger, fingers, light, softly* (touch, left side) transitioning to *skin, tongue, teeth, mouth* (taste, right side), with verb *eating* at boundary
4. **Cluster #4** (Taste/Touch/Hearing blend): *taste, teeth, drink, eating, drinking, swallowing, biting* (taste) + *lightly, gently, feeling* (touch) + *quietly, softly, loudly, silently, silence, shattering* (hearing)
5. **Cluster #5** (Touch/Sound blend): *gentle, soft, sensible* transitioning to *sound, sounded, heard*
6. **Cluster #6** (Smell/Touch/Hearing blend): *eyes, nostrils* (receptors) -> *fumes, odors, incense, smell, scent, bouquet* (smell) surrounded by *touch, feeling, sense, pressure, sensation* (touch), partitioned by *sounds, voices, noise, volume, hearing, breathing, silence* (sound) -> *breathing, smell, sniffing, wafted* (smell)
7. **Cluster #7** (Touch/Taste/Smell blend): *face, hand, hands* (touch) + *smile, hand, water, words* (taste) + *flower, smoke* (smell)

### Key Findings on Sensory Relationships:
- **Smell** forms the tightest within-sense clusters and most readily blends with other senses
- **Taste** clusters closely with smell (connected sensory receptors)
- **Sight** tends to form its own distinct clusters, least blended with other senses
- **Hearing** blends readily with smell and touch but not with sight
- Body-part words (face, hand, tongue, teeth) are natural cross-sensory bridges
- The word "words" exhibits both literal hearing context ("hear her words") and metaphoric taste context ("taste of her bitter, loud words")

## Limitations
- Results depend on seed word selection; sensitivity to different seed lists not tested
- Word2Vec/fastText embeddings conflate literal and metaphorical uses of sensory words (e.g., "look nice" vs "look at the painting")
- Corpus limited to English fiction written or translated into English
- Method is fully unsupervised; no distinction between literal and figurative sensory language
- No comparison with existing normative sensory word lists (e.g., Lancaster Sensorimotor Norms)
- Authors note transformer-based models (BERT) might produce different/better results

## Testable Properties
- Smell descriptors should cluster more tightly than descriptors of any other sense in embedding space
- Smell-taste descriptor pairs should have lower average distance than sight-taste or sight-touch pairs
- Cross-sensory descriptors (appearing with 2+ senses) should be a small subset (~14 out of top 200)
- Sight descriptors should form the most distinct, least-blended clusters
- Context window of +/- 4 words should capture more variance than larger windows for sensory co-occurrence

## Relevance to Project
This paper provides empirical data on how professional fiction writers use sensory language and blend different senses for reader immersion, which is directly applicable to story generation in several ways:
1. **Sensory richness as a quality dimension**: The identified blending patterns could inform a "sensory language checker" that evaluates whether generated prose includes appropriate multi-sensory descriptions
2. **Sensory descriptor vocabulary**: The seed word lists and extracted descriptors provide concrete vocabulary for prompting LLMs to write with specific sensory modalities
3. **Blending patterns as writing guidance**: The 7 cluster patterns show which senses naturally combine in fiction (e.g., touch-taste through body parts, hearing-smell through breathing/atmosphere), useful for prompting cross-sensory descriptions
4. **Evaluation metric potential**: Generated fiction could be scored on sensory diversity and blending richness using the distributional approach
5. **Connection to empathy**: The paper argues sensory blending is a key mechanism for reader empathy, connecting to the Psychological Depth Scale (HarelCanada_2024) and HANNA's Empathy criterion (Chhun_2022)

## Open Questions
- [ ] How do the sensory blending patterns differ across genres (the corpus is mixed fiction)?
- [ ] Can the sensory descriptor lists be used directly as prompting constraints for LLMs?
- [ ] Would modern contextual embeddings (BERT, LLM-based) reveal different blending patterns?
- [ ] How does sensory language density correlate with story quality or reader engagement?

## Related Work Worth Reading
- Winter 2019 [1] - "Sensory Linguistics: Language, Perception and Metaphor" - comprehensive treatment of sensory language
- Zunshine 2006 [2] - "Why We Read Fiction" - theory of fiction reading and empathy
- Scarry 1999 [9] - "Dreaming by the Book" - how writing triggers sensory imagination
- Lynott et al. 2020 [23] - Lancaster Sensorimotor Norms for 40,000 English words - validated sensory word norms
- Lakoff & Johnson 1981 [14] - "Metaphors We Live By" - foundational work on conceptual metaphor

## Collection Cross-References

### Already in Collection
- (none -- cited references are books and cognitive science papers, not computational narrative papers)

### New Leads (Not Yet in Collection)
- Winter 2019 [1] - "Sensory Linguistics: Language, Perception and Metaphor" - comprehensive treatment of sensory language in linguistics, could provide more systematic frameworks for sensory evaluation
- Lynott et al. 2020 [23] - Lancaster Sensorimotor Norms for 40,000 English words - validated sensory strength norms that could serve as a more principled basis for evaluating sensory language in generated fiction

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)
- **Hicke_2024_FocalizationAnnotation** — (Strong) Hicke uses the Lancaster Sensorimotor Lexicon to correlate focalization modes with sensory language, finding that internal focalization strongly correlates with taste (r=0.70) and interoception (r=0.54). This provides the narrative-structural explanation for WHY sensory blending varies: internally focalized passages use more multi-sensory language because they simulate character perception. Girju's blending clusters (especially the smell-taste-touch blends) are exactly the sensory combinations Hicke finds enriched in internally focalized text. Together they suggest a concrete generation rule: when writing from inside a character's perspective, increase multi-sensory (especially taste/touch/smell) descriptor density.
- **Shao_2024_CMDAG** — (Moderate) Shao's structured decomposition of metaphor into tenor/vehicle/ground is directly relevant to Girju's finding that cross-sensory metaphors (e.g., "taste of her bitter, loud words") are a key mechanism of sensory blending in fiction. The CMDAG annotation framework could be extended to specifically analyze cross-modal sensory metaphors.
- **HarelCanada_2024_PsychologicalDepthScale** — (Moderate) Girju explicitly argues that sensory blending is a key mechanism for reader empathy and immersion. PDS's empathy component could be evaluated against sensory language density to test whether multi-sensory prose indeed produces higher psychological depth scores.
- **Miall_1994_ForegroundingDefamiliarizationAffect** — (Moderate) Miall demonstrates that stylistic foregrounding (including semantic deviations like unexpected sensory combinations) increases reader affect. Girju's cross-sensory blends (e.g., synesthetic descriptions like "bitter smell", "loud colors") are instances of semantic foregrounding that Miall's framework predicts would increase emotional engagement.
- **Chakrabarty_2023_FalsePromiseCreativity** — (Moderate) Chakrabarty identifies "flat metaphors" as a key LLM failure mode. Girju's sensory blending patterns provide specific empirical data on what non-flat, multi-sensory metaphors look like in professional fiction, potentially informing targeted evaluation criteria for figurative language quality.
