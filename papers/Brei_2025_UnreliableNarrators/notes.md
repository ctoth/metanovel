# Classifying Unreliable Narrators with Large Language Models

**Authors:** Anneliese Brei, Katharine Henry, Abhisheik Sharma, Shashank Srivastava, Snigdha Chaturvedi
**Year:** 2025
**Venue:** ACL 2025 (63rd Annual Meeting of the Association for Computational Linguistics, Volume 1: Long Papers)
**DOI/URL:** 10.18653/v1/2025.acl-long.1013

## One-Sentence Summary
This paper introduces TUNa, a human-annotated dataset of 817 first-person narratives from four domains with three-level unreliable narrator classification tasks grounded in narratology, and benchmarks LLMs on detecting intra-narrational, inter-narrational, and inter-textual unreliability.

## Problem Addressed
No computational methods or datasets exist for identifying unreliable narrators -- narrators who unintentionally misrepresent information. Literary theory defines these patterns well, but NLP has not operationalized them into classification tasks.

## Key Contributions
- **TUNa dataset**: 817 expert-annotated first-person narratives from Fiction (Project Gutenberg), Blog posts (PersonaBank), Subreddit posts (r/AmItheAsshole via AITA dataset), and hotel Reviews (Deceptive Opinion corpus) with three-level unreliability annotations
- **Three-level taxonomy** of unreliable narration grounded in narratology:
  1. **Intra-narrational**: verbal tics within the text (admission of fault/bias, defensive tone, digressions, hedging language, inconsistencies, selective memory, statement of potential disbelief)
  2. **Inter-narrational**: unreliability from a secondary character's point of view (same unreliable character over time; other character contradiction)
  3. **Inter-textual**: narrator fits an archetypal unreliable character trope (naif, madman, picaro, clown)
- **Benchmark results** across 6 LLMs (Llama3.1-8B, Llama3.3-70B, Mistral-7B, Phi3-medium, GPT-4o mini, o3-mini) and 2 LM classifiers (BERT, ModernBERT)
- **Cross-domain transfer** approach: learn unreliability from Fiction, apply to real-world text domains
- **Curriculum learning (CL)** strategy: train on easy samples first, then hard samples

## Methodology

### Task Definitions
- **Intra-narrational**: binary classification -- A (verbal tics present) or R (reliable)
- **Inter-narrational**: three-class -- A (same unreliable character over time), B (other character contradiction), or R (reliable)
- **Inter-textual**: five-class -- A (naif), B (madman), C (picaro), D (clown), or R (reliable)

### Dataset Construction
- 817 narratives total across 4 domains
- Fiction: 499 samples (373 train/valid, 126 test), avg 194 tokens, range 24-924
- Blog posts: 106 samples, avg 315 tokens, range 114-1050
- Subreddit: 112 samples, avg 397 tokens, range 73-858
- Reviews: 100 samples, avg 157 tokens, range 53-460
- All first-person, hand-verified
- 10 expert annotators (undergrad/grad in English literature)
- ~5 min per sample annotation time
- 172 total annotation hours
- Inter-annotator agreement: kappa = 0.75 (intra-nar), 0.71 (inter-nar), 0.73 (inter-tex)
- Disagreements resolved via robust conversation between annotators

### Methods Evaluated
1. **Zero-shot**: LLM prompted with definitions and narrative
2. **Few-shot** (1-shot, 3-shot): examples included in prompt
3. **Fine-tuning**: LoRA adapters, 8-bit quantization, 3 epochs, PEFT
4. **Curriculum learning (CL)**: divide training into Subset-Easy and Subset-Difficult based on ambiguity of samples (number of candidate labels); fine-tune on easy first, then hard
5. **LM classifiers**: BERT-base and ModernBERT-base, 3 epochs

### Difficulty Definition for CL
- For each sample, LLM generates counts of traits per label
- Labels with count > 0 are "candidates"
- More candidates = more difficult (ambiguous)
- Training set divided in half: fewer candidates = Subset-Easy, more = Subset-Difficult

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Temperature | 0.7 | For all models |
| Top-p | 0.9 | Chosen after experimentation |
| LoRA epochs | 3 | Fine-tuning and CL |
| LoRA quantization | 8-bit | PEFT configuration |
| Bootstrap runs | 5 | Per test set, 1000 samples per run |
| Annotation time per sample | ~5 min | Expert annotators |
| Total annotation hours | 172 | For 817 narratives |
| Annotator pay | $7.25/hr | State minimum wage |

## Results Summary

### Key Performance (F1 macro, best methods per task)

**Intra-narrational** (easiest):
- Best: CL on Fiction with Llama3.1-8B: 58.51 (in-domain), CL generalizes to Reviews: 67.17
- Zero-shot: 45-53 range
- LM classifiers: BERT 48.42, ModernBERT 49.48 (Fiction)

**Inter-narrational** (moderate):
- Best: CL on Fiction with Llama3.3-70B: 35.92, Fine-tuned: 34.63 (Blog post)
- Generally 20-36 F1 range
- Much harder than intra-narrational

**Inter-textual** (hardest):
- Best: CL on Fiction with Llama3.3-70B: 29.68 (Fiction), Fine-tuned: 28.59 (Fiction)
- Generally 10-28 F1 range
- Requires abstract inference about narrator's state of mind

### Six Key Takeaways
1. All methods perform better on intra-narrational than inter-narrational, and inter-narrational better than inter-textual
2. CL and fine-tuning outperform zero-shot; training data helps
3. CL outperforms fine-tuning in most cases
4. Out-of-domain performance is not better than in-domain (cross-domain transfer is possible but limited)
5. CL improves smaller models more than larger ones
6. LM classifiers (BERT/ModernBERT) do not outperform CL/fine-tuned LLMs

### Analysis (RQ findings)
- **RQ1 (Gender)**: Male narrators predicted more correctly than female; other/ambiguous even better for inter-narrational/inter-textual
- **RQ2 (Style)**: Conversational style slightly better for intra-nar; descriptive better for inter-nar and inter-tex
- **RQ3 (Sentiment)**: Negative tone easier for intra-nar; positive tone easier for inter-nar and inter-tex
- **RQ4 (Characters)**: More characters (>=2) makes inter-nar and inter-tex harder (not intra-nar)

## Figures of Interest
- **Fig 1 (page 0):** Overview figure showing a first-person narrative with the three classification tasks branching from it
- **Fig 2 (page 4):** Distribution of resolved labels across domains for all three unreliability types
- **Fig 3 (page 6):** Breakdown of correct vs incorrect predictions by gender, style, and sentiment
- **Fig 4 (page 8):** Number of characters vs prediction accuracy

## Limitations
- Short texts only (max 1050 tokens); does not address full-length short stories or books
- English only
- Gender analysis limited to female, male, other/ambiguous
- Dataset relatively small (817 samples) due to high cost of expert annotation
- Fiction samples are narrative snippets, not complete stories with beginnings/middles/endings

## Testable Properties
- Intra-narrational classification should always be easier (higher F1) than inter-narrational, which should be easier than inter-textual
- Curriculum learning should improve F1 over standard fine-tuning, especially for smaller models
- Narratives with more characters should be harder to classify for inter-narrational and inter-textual tasks
- Cross-domain transfer from Fiction should yield non-trivial performance on real-world domains (Blog, Subreddit, Review)

## Relevance to Project

This paper is relevant to the metanovel project in several ways:

1. **Unreliable narrators as a craft tool**: The taxonomy of unreliable narrator types (naif, madman, picaro, clown) provides a concrete vocabulary for configuring narrator voice in generated fiction. A story generation system could intentionally create unreliable narrators by selecting a type and generating text with the corresponding verbal tics.

2. **Verbal tic taxonomy for voice generation**: The seven intra-narrational verbal tics (admission of fault/bias, defensive tone, digressions, hedging language, inconsistencies, selective memory, statement of potential disbelief) are directly usable as style constraints or checklist items for generating narrator-specific voice.

3. **Evaluation of narrator consistency**: The classification tasks could serve as post-generation checks -- does the generated narrator consistently exhibit the intended unreliability type, or does it accidentally introduce unintended unreliability cues?

4. **Character perspective modeling**: The inter-narrational task (detecting when a secondary character contradicts the narrator) connects to character relationship tracking and multi-perspective narrative consistency.

5. **Connection to Subbiah_2024_ReadingSubtext**: That paper specifically noted LLMs struggle with unreliable narrators in summarization -- this paper provides the formal framework and dataset for that problem.

## Open Questions
- [ ] How would this taxonomy extend to novel-length texts where unreliability develops over thousands of words?
- [ ] Could the verbal tic categories be used as generation constraints (i.e., prompt a model to write WITH specific verbal tics)?
- [ ] How does intentional unreliability interact with consistency checking systems like FACTTRACK or SCORE?

## Collection Cross-References

### Already in Collection
- (None of the cited papers are currently in the collection)

### New Leads (Not Yet in Collection)
- Riggan Jr (1978) -- "Picaros, Madmen, Naifs, and Clowns: The Unreliable First-Person Narrator" -- foundational taxonomy of unreliable narrator character tropes; defines the four inter-textual categories used by this paper
- Booth (1961) -- "The Rhetoric of Fiction" -- origin of the unreliable narrator concept in literary theory
- Lukin et al. (2016) -- "PersonaBank" -- corpus of personal narratives with story intention graphs; source of the Blog post domain data in TUNa
- Brahman et al. (2021) -- "Let your characters tell their story" -- character-centric narrative understanding dataset; same research group (Chaturvedi)

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)
- **Subbiah_2024_ReadingSubtext** -- Strong. Subbiah et al. explicitly identify that LLMs struggle with unreliable narrators in story summarization (listing it as a specific failure mode). This paper provides the formal taxonomy and classification framework for exactly that problem. Together they establish both the detection challenge and the evaluation framework for narrator reliability in generated/analyzed text.
- **Zhao_2024_DetectiveNarrativeRelationships** -- Moderate. The inter-narrational unreliability task (detecting when a secondary character contradicts the narrator) is closely related to tracking character perspective and knowledge boundaries. Zhao's hierarchical relationship taxonomy with public/secret/inferred distinction maps onto the same challenge of understanding what different characters know and believe.
- **Papoudakis_2024_BookWorm** -- Moderate. BookWorm's character fact taxonomy (Role, Relationship, Personality, Event, Mental State) overlaps with the information an unreliable narrator distorts -- particularly Mental State and Event facts, which are the hardest for models to verify.
- **Troiano_2024_CLAUSEATLAS** -- Moderate. CLAUSE-ATLAS's three-category narrative information schema (event, subjective experience, contextual information) maps onto the distinction between what happens in the story vs. how the narrator perceives/reports it, which is exactly what unreliable narration disrupts.
- **Livytska_2021_NarrativeDiscourseEmergent** -- Moderate. Livytska's Umwelt concept (bounded character perception) provides theoretical grounding for why narrators are unreliable -- each character's perceptual world is limited, and unreliable narrators are those whose Umwelt diverges most from the story's actual events.
- **Stone_2023_EvilTwins** -- Strong. Stone's analysis of Nabokov's "educative deceit" through unreliable narration, narrative trapdoors, and the Architect-to-Trickster spectrum of authorial control directly complements this paper's computational taxonomy. Stone provides the literary theory of WHY authors deploy unreliable narration (reader-author power dynamics), while Brei provides the computational framework for DETECTING it. Together they span design intent to detection.

## Related Work Worth Reading
- Riggan Jr (1978) - Picaros, Madmen, Naifs, and Clowns: The Unreliable First-Person Narrator (foundational taxonomy)
- Booth (1961) - The Rhetoric of Fiction (origin of unreliable narrator concept)
- Hansen (2007) - Reconsidering the unreliable narrator (narratological theory)
- Wall (1994) - Challenges to theories of unreliable narration
- Cannings (2023) - Reading unreliable narration (contemporary literary theory)
- Brahman et al. (2021) - "Let your characters tell their story" (character-centric narrative understanding)
- Lukin et al. (2016) - PersonaBank corpus (source of Blog post data)
