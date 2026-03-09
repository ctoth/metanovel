# Are NLP Models Good at Tracing Thoughts: An Overview of Narrative Understanding

**Authors:** Lixing Zhu, Runcong Zhao, Lin Gui, Yulan He
**Year:** 2023
**Venue:** Findings of EMNLP 2023
**DOI/URL:** https://doi.org/10.18653/v1/2023.findings-emnlp.677

## One-Sentence Summary
A comprehensive survey that defines narrative understanding as "retrieval of the author's imaginative cues that outline narrative structure," taxonomizes tasks (reading comprehension, narrative summarization, narrative question answering) with their datasets, training approaches, and evaluation metrics, and proposes Bayesian prompt selection and modularized LLMs as future directions.

## Problem Addressed
Narrative understanding tasks are fragmented across diverse datasets, task definitions, and evaluation methods, making it difficult to see how they connect or to identify gaps. LLMs generate coherent text but their ability to truly comprehend an author's underlying thoughts, intentions, beliefs, and desires within narratives remains uncertain. This survey unifies the field under a single framework.

## Key Contributions
- Formal definition of narrative understanding as the retrieval of the author's imaginative cues (knowledge, intentions, beliefs, desires) that structure a narrative
- A comprehensive taxonomy of narrative understanding tasks organized into three branches: Reading Comprehension, Narrative Summarisation, and Narrative Question Answering
- Cataloguing of 50+ datasets with their domains, sizes, annotation types, evaluation metrics (Tables 1-3)
- Identification of Bayesian prompt selection as an alternative approach to narrative understanding
- Discussion of modularized LLMs as a path to novel narrative understanding tasks
- Comprehensive performance benchmarks across representative tasks (Table 4)

## Methodology
This is a survey paper. The methodology is literature review and taxonomic organization. The authors:
1. Define narrative understanding formally
2. Organize tasks into a taxonomy (Figure 1)
3. Catalogue datasets along three dimensions: task settings (Table 1), domain information (Table 2), and annotation information (Table 3)
4. Survey training objectives and evaluation metrics for each task category
5. Discuss limitations and future directions

## Key Equations

### Bayesian Prompt Selection (Section 6)

The paper proposes a Bayesian approach to prompt selection for narrative understanding:

$$P(\text{prompt} \mid \text{task}) \propto P(\text{output} \mid \text{prompt, input}) \cdot P(\text{prompt})$$

Where:
- $P(\text{prompt} \mid \text{task})$ = posterior probability of a prompt being effective for the task
- $P(\text{output} \mid \text{prompt, input})$ = likelihood of generating correct output given the prompt and input
- $P(\text{prompt})$ = prior over prompts

This is presented as a conceptual framework rather than a fully specified algorithm. The idea is to frame prompt optimization as Bayesian inference rather than exhaustive search.

### Narrative Consistency Check (CNLI Format)

The paper describes the Narrative Consistency Check task using a format analogous to Natural Language Inference (NLI):

Given premise $p$ (story context) and hypothesis $h$ (candidate continuation/fact):
- **Entailment**: $h$ is consistent with $p$
- **Contradiction**: $h$ contradicts $p$
- **Neutral**: $h$ is neither entailed nor contradicted by $p$

No novel equations are introduced; this is a survey.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| N/A - this is a survey paper with no novel model parameters | | | | | |

## Implementation Details

This paper does not propose a new model. Key implementation-relevant takeaways:

### Taxonomy of Narrative Understanding Tasks (Figure 1)

**1. Reading Comprehension**
- **Consistency Checking**
  - Event-Centric: Story Cloze (ROC), Plausible Alternatives (COPA), Counterfactual
  - Character-Centric: Coreference Identification, Personality
  - Other Elements: e.g., scenarios (Wanzare et al., 2019)
  - Multiple Elements: Kar et al. (2020), Mostafazadeh et al. (2020)
- **Structural Analysis**
  - Component Segmentation
  - Event-Relation Extraction

**2. Narrative Summarisation**
- Corpus-Level: Abstractive, Extractive
- Object-Specific: Event, Character, Multiple Elements

**3. Narrative Question Answering**
- Answer Generation: Generation-Based, Retrieval-Based
- Question Generation

### Dataset Catalogue (Key Datasets for Story Generation)

| Dataset | Task | Size | Domain | Evaluation |
|---------|------|------|--------|------------|
| ROCStories | Event-Centric Consistency | 98,159 stories (5 sentences each) | Commonsense Stories | Story Cloze Test |
| COPA | Plausible Alternatives | 1K questions | Choice of Plausible Alternatives | Accuracy |
| StoryCloze | Story Cloze | Mostafazadeh et al. 2016 | Commonsense Stories | Story Cloze Test |
| StoryCommonsense | Character-Centric Consistency | 15K stories (5 sentences) | Commonsense Stories (ROCStories) | F-score + Explanation score |
| BookSum | Corpus-Level Summarisation | 405 books | Plays, short stories, novels (Gutenberg) | ROUGE-n, BERTScore, SummaQA |
| NarrativeQA | Question Answering | 1572 docs + 46,765 questions | Books (Gutenberg), movie scripts | Similarity Metrics |
| PERSONET | Character-Centric | 33 books | Novel | Human (2 experts) |
| NovelChapter | Corpus-Level Summarisation | 4,383 chapters | Novel | Automatic alignment + Human inspection |

### Training Approaches Surveyed

**For Reading Comprehension:**
- Single supervised training (standard approach)
- Task decomposition of prompts (for LLMs)
- Few-shot examples with careful prompt engineering

**For Narrative Summarisation:**
- Extractive: identify key sentences/events
- Abstractive: generate new summary text
- Character-centric: focus on character arcs

**For Narrative QA:**
- Generative: produce free-form answers
- Retrieval-based: extract answer spans from text
- Hybrid: retrieve then generate

### Evaluation Metrics Surveyed

**Classification tasks:** Accuracy, F-score
**Generation tasks:** ROUGE (1, 2, L), BLEU, BERTScore, METEOR, MoverScore, SummaQA
**QA tasks:** Accuracy, Similarity Metrics, Rouge-L F1
**Human evaluation:** Likert scales, pairwise comparison

### Best Models per Task (Table 4)

| Task | Best Model | Result |
|------|-----------|--------|
| StoryCloze | FLAN 137B zero-shot (Wei et al., 2022) | 93.4 Accuracy |
| CounterfactualReasoning | GPT-4 (OpenAI, 2023) | 95.3 Accuracy |
| NarrativeSummarization | BART-LS (Xiong et al., 2022) | 38.5 Rouge-1 |
| NarrativeQA (NarrativeQA dataset) | Masque (Nishida et al., 2019) | 59.87 Rouge-L |
| NarrativeQA (Children's Book Test) | NSE (Dhingra et al., 2017) | 71.9 Accuracy |

## Figures of Interest
- **Fig 1 (page 3):** Typology of Narrative Understanding - comprehensive tree diagram organizing all narrative understanding tasks, subtasks, representative datasets, and key references. This is the central contribution of the paper.

## Results Summary
This is a survey; no novel experimental results. Key findings from the literature review:
- LLMs (GPT-4, FLAN 137B) achieve high accuracy on simpler narrative understanding tasks like story cloze (93-95%) but struggle with longer narrative summarization (ROUGE-1 ~38.5)
- Event-centric consistency checking is the most studied task, with the most datasets
- Character-centric understanding remains understudied relative to event-centric understanding
- Evaluation metrics for narrative understanding are fragmented and often task-specific
- Long-form narrative understanding (beyond 5-sentence stories) is a major open challenge

## Limitations
- Does not delve into broader concepts of cognitive computational theory, theory of mind, philosophy of reading, or pedagogics
- Primarily centered around tasks rather than methodological improvements
- Does not explore narrative generation tasks (only understanding)
- Survey is primarily English-focused, though mentions multilingual datasets (ELTeC covers 8 European languages)

## Testable Properties

- **Task categorization completeness**: Any narrative understanding task should map to one of the three branches (Reading Comprehension, Narrative Summarisation, Narrative QA) in the taxonomy
- **Consistency checking hierarchy**: Event-centric consistency should be solvable before character-centric consistency (more datasets and models exist for event-centric)
- **Evaluation metric appropriateness**: Classification tasks should use accuracy/F-score; generation tasks should use ROUGE/BLEU/BERTScore; QA tasks may use either depending on format
- **Dataset difficulty ordering**: 5-sentence commonsense stories (ROCStories) < full fiction chapters (NovelChapter) < complete novels (BookCorpusOpen) for narrative understanding difficulty
- **LLM scaling**: Larger LLMs should perform better on story cloze tasks (supported by FLAN 137B achieving 93.4% accuracy)

## Relevance to Project
This survey is directly relevant to the metanovel project in several ways:
1. **Evaluation framework**: The taxonomy of narrative understanding tasks provides a framework for evaluating whether generated stories are coherent and understandable. If a story generation system produces narratives, the understanding tasks (consistency checking, QA, summarization) can serve as automated quality checks.
2. **Dataset resources**: The comprehensive catalogue of 50+ datasets (Tables 1-3) identifies potential training/evaluation data for story generation components. NarrativeQA, BookSum, and NovelChapter are particularly relevant for long-form narrative work.
3. **Consistency checking**: The event-centric and character-centric consistency checking tasks map directly to quality dimensions in story generation (plot coherence, character consistency).
4. **Future direction alignment**: The paper's call for modularized LLMs for narrative understanding aligns with the multi-agent story generation approaches in the collection (Huot_2025, Bae_2024).
5. **Evaluation metrics guide**: Understanding which metrics work for narrative understanding (BERTScore > BLEU for narratives) informs evaluation metric selection for generated stories.

## Open Questions
- [ ] How well do the Bayesian prompt selection ideas transfer to narrative generation (not just understanding)?
- [ ] Can narrative understanding tasks be composed into an evaluation pipeline for story generation quality?
- [ ] Which of the 50+ catalogued datasets would be most useful for training/evaluating a story generation system specifically?
- [ ] The paper notes that narrative summarization lags behind other tasks (ROUGE-1 ~38.5) - does this limit the usefulness of summarization-based evaluation for generated stories?
- [ ] How to integrate the character-centric consistency tasks (coreference, personality) as quality checks during multi-agent story generation?

## Related Work Worth Reading
- Mostafazadeh et al. (2016) - ROCStories / Story Cloze Test: foundational benchmark for narrative consistency
- Rashkin et al. (2018) - StoryCommonsense: annotations of character motivations and emotional reactions
- Kocisk et al. (2018) - NarrativeQA: reading comprehension over full stories, key benchmark
- Kryscinski et al. (2022) - BookSum: novel-length summarization dataset
- Brahman et al. (2021) - Character Identification and Description tasks
- Kar et al. (2020) - Multiple-element narrative understanding
- Ouyang et al. (2022) - GPT with RLHF: relevant to the Bayesian prompt selection direction
- Wanzare et al. (2019) - Scenario detection in narratives

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - complements this survey from the evaluation side; Yang covers evaluation metrics in depth while Zhu covers understanding tasks and datasets. Together they provide comprehensive coverage of both what to evaluate and how to evaluate narrative quality.
- **Wang_2024_DOME** - DOME's Memory-Enhancement Module addresses the long-range consistency problem this survey identifies as a major open challenge
- **Huot_2025_AgentsRoomNarrativeGeneration** - the multi-agent decomposition approach directly implements the "modularized LLMs" future direction this survey proposes
- **Bae_2024_CollectiveCritics** - the CritiCS framework's coherence evaluation connects to the consistency checking tasks catalogued here

### New Leads (Not Yet in Collection)
- Mostafazadeh et al. (2016) - ROCStories/Story Cloze: foundational dataset for narrative consistency evaluation
- Kocisk et al. (2018) - NarrativeQA: key benchmark dataset for story comprehension evaluation
- Kryscinski et al. (2022) - BookSum: novel-length narrative summarization; directly relevant for evaluating long-form generation
- Rashkin et al. (2018) - StoryCommonsense: character motivation and emotion annotations
- Brahman et al. (2021) - Character Identification/Description: directly relevant for character-centric story generation evaluation

### Supersedes or Recontextualizes
- None directly. This is a survey that provides broader context for the understanding/evaluation side of the story generation pipeline covered by other papers in the collection.

---

**See also:** Piper_2023_ComputationalNarrativeUnderstanding - Piper's five-level theoretical framework (Elements, Modes, Shapes, Schemas, Social Behavior) provides the overarching research vision that Zhu's task-level survey operationalizes through concrete NLP benchmarks and datasets.
