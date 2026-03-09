# Returning to the Start: Generating Narratives with Related Endpoints

**Authors:** Anneliese Brei, Chao Zhao, Snigdha Chaturvedi
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2404.00829)
**DOI/URL:** https://arxiv.org/abs/2404.00829
**Code:** https://github.com/adbrei/RENarGen

## One-Sentence Summary
RENarGen is a controllable story generation framework that produces narratives with related start and stop sentences (narrative closure via "bookending"), using endpoint generation followed by iterative middle-sentence infilling for LMs and multiple narratology-based prompting methods for LLMs.

## Problem Addressed
Current automatic story generation approaches struggle to produce satisfying narrative closure -- stories whose endings relate back to their beginnings. Human writers commonly use "bookending" (a.k.a. circular construction or ring composition) where ending sentences share thematic, character, action, or location elements with opening sentences. Existing autoregressive models generate left-to-right without any mechanism to ensure endpoint relatedness.

## Key Contributions
- First study of how related endpoints affect narrative generation quality, grounded in narratology theory of bookending
- RENarGen framework adaptable to both LMs (fine-tuned GPT-2) and LLMs (Llama2-7b, Llama2-70b)
- Novel Story Infiller component that iteratively fills middle sentences by considering both left and right context (not just left-to-right)
- Six different narratology-based endpoint generation methods for LLMs based on semantic relatedness, erotetic closure, matching endings, entailment, and character/action/location matching
- Automatic and human evaluations showing RENarGen outperforms baselines on closure, coherence, and overall quality

## Methodology

### Overall Architecture
RENarGen has two main components:
1. **Endpoint Generator** -- Given a start sentence $s_1$, generates a related stop sentence $s_n$
2. **Story Infiller** -- Fills in middle sentences $\{s_2, s_3, \ldots, s_{n-1}\}$ between the endpoints

### RENarGen for LMs (Fine-tuned GPT-2)

#### Endpoint Generator
- Has a **Phrase Generator** and a **Stop Generator**
- **Phrase Generator**: Autoregressively outputs a phrase list $l = [t^1, \ldots, t^r]$ where each $t^i$ is a token with potential to relate $s_1$ to a future $s_n$
- Uses GPT-2 fine-tuned on pairs of start sentences $s_1$ and their corresponding phrase lists $l$
- Phrase list extraction: Measure cosine similarity of each start token embedding with each stop token embedding via BERT (uncased) embeddings; extract stop tokens with similarity > threshold $\gamma$
- **Stop Generator**: Accepts concatenation of $s_1$ and $l$, outputs $s_n$; GPT-2 fine-tuned on triples of starts, phrase lists, and stops

#### Story Infiller
- Two sub-models: **Position Classifier** and **Infill Generator**
- **Position Classifier**: Decides infilling position $i \in \{2, 3, \ldots, n-1\}$; identifies which position in the incomplete story most needs content
  - Fine-tuned BERT (uncased) to predict if a sentence is missing at a given position
  - Positive examples: randomly mask 1-3 sentences per story
  - Negative examples: insert one mask token where story is complete
  - During inference: considers all possible positions, selects position with maximum probability of needing a sentence
- **Infill Generator**: Generates the missing sentence $s_i$; fine-tuned GPT-2 on samples $s_1, \ldots, s_{i-1} \langle mask \rangle \, s_{i+1}, \ldots, s_n \langle sep \rangle \, s_i$
- Process: Insert generated sentence, repeat until $n - 2$ sentences are infilled
- Flexible: $n$ (total number of sentences) is set by the user

### RENarGen for LLMs (Llama2)

#### Endpoint Generator
Uses one of six prompting methods based on narratology theory:
1. **Phrase list prompt** -- Prompt for a phrase list from start, generate corresponding stop (parallels LM approach)
2. **Related stop prompt** -- Prompt for a "related" stop given the start, relying on LLM's pre-trained knowledge of sentence relatedness
3. **Erotetic closure prompt** -- Prompt for salient narrative question introduced by start, generate stop that answers it (based on Carroll 2007's erotetic definition of narrative closure)
4. **Matching ending prompt** -- Generate stop with same character, related action, and/or location as start (Novakovich 2008's "matching ending" technique)
5. **Entailment prompt** -- Generate stop that is entailed by start (truth of stop logically follows from truth of start)
6. **Reverse entailment prompt** -- Generate stop that entails start (truth of start logically follows from truth of stop)

#### Story Infiller
- Generates all infill sentences simultaneously (not iteratively like LM version)
- Single prompt: "Here is the first sentence... and here is the last sentence... What happens between these sentences? Please give me [N] consecutive intermediate sentences."

## Key Equations

Phrase list extraction similarity threshold:
$$\gamma = 0.7$$

For cosine similarity between BERT embeddings of start token $t_s$ and stop token $t_e$:
$$\text{sim}(t_s, t_e) = \frac{t_s \cdot t_e}{\|t_s\| \|t_e\|}$$
Tokens with $\text{sim} > \gamma$ are included in the phrase list.

Story representation:
$$S = \{s_1, s_2, \ldots, s_n\}$$
where $n$ is total number of sentences, $s_1$ is start, $s_n$ is stop.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Phrase similarity threshold | $\gamma$ | - | 0.7 | - | High threshold to ensure only most relevant tokens |
| Story length | $n$ | sentences | 5 | {5, 8, 10, 15, 20, 25} | User-specified, flexible |
| Max token length | - | tokens | 512 | - | Per story for GPT-2 |
| Training set size | - | stories | 98,161 | - | ROCStories, 80:20 split |
| Evaluation set size | - | stories | 3,742 | - | Cloze Spring 2016 |
| Human eval story pairs | - | - | 100 | - | Per comparison |
| AMT approval rate | - | - | 98% | - | Master workers |

## Implementation Details
- **Language**: Python
- **Libraries**: datasets, numpy, ollama, pandas, random, re, sentence_transformers, sklearn.model_selection, torch, tqdm, transformers
- **LM models**: GPT-2 (1.5B parameters) for generation, BERT (110M parameters, uncased) for phrase extraction and position classification
- **LLM models**: Llama2-7b-chat, Llama2-70b-chat (Llama2 license)
- **Training data**: ROCStories corpus (Mostafazadeh et al., 2016) -- 5-sentence human-written stories, Spring 2016 + Winter 2017 combined
- **Experiments**: Linux and macOS
- **GPU**: Varying number of hours depending on story length; each story < 1 minute at 512 tokens max
- **BLEU**: sacreBLEU (Post, 2018)
- **Evaluation metrics for endpoint relatedness**:
  - Lexical Overlap (Dice Coefficient)
  - Cosine Similarity (Sentence-BERT embeddings, Reimers and Gurevych 2019)
  - Syntax Similarity (FastKASSIM, Chen et al. 2023)
  - Distinct n-grams ($n = \{1 \ldots 5\}$) for diversity
  - BLEU against reference stories for overall quality

## Figures of Interest
- **Fig 1 (page 1):** Comparison of RENarGen story (related endpoints) vs GPT-2 baseline (unrelated endpoints) -- demonstrates narrative closure concept
- **Fig 2 (page 2):** Full RENarGen framework diagram showing both LM pipeline (Box 1: Phrase Generator -> Stop Generator -> Position Classifier -> Infill Generator) and LLM pipeline (Box 2: Phrase Generator -> Question Generator -> Choose Method -> Stop Generator -> Story Infiller)
- **Table 1 (page 4):** Automatic evaluation results -- RENarGen-LM achieves 0.329 Lexical Overlap, 0.653 Cosine Sim, 0.594 Syntax Sim, 0.524 Distinct n-grams, 3.35 BLEU vs GPT-2 baseline (0.183, 0.458, 0.533, 0.420, 3.14)
- **Table 2 (page 4):** Human evaluation -- RENarGen preferred over baselines on all criteria (Relatedness, Closure, Coherence, Preference) with statistical significance

## Results Summary

### Automatic Evaluation (Table 1)
- **RENarGen-LM** outperforms GPT-2 baseline on all endpoint relatedness metrics (Lexical Overlap, Cosine Sim, Syntax Sim) and overall quality (Distinct n-grams, BLEU)
- **RENarGen-LLM** with method (4) achieves best Lexical Overlap (0.589) among LLM variants; method (3) achieves best Cosine Sim (0.870)
- LLM methods (1)-(6) represent different narratology-based bookending techniques; no single method dominates all metrics
- Ablation: Removing Phrase Generator ("w/out PG") or Position Classifier ("w/out PC") degrades performance, confirming both components are important

### Human Evaluation (Table 2)
- **RENarGen-LM** preferred over GPT-2 on Relatedness (0.63 vs 0.20), Closure (0.47 vs 0.18), Coherence (0.62 vs 0.21), and overall Preference (0.66 vs 0.21)
- **RENarGen-LLM-7b** preferred over Llama-7b baseline on all criteria with statistical significance
- **RENarGen-LLM-70b** preferred over Llama-70b baseline on all criteria with statistical significance

### Interactivity Evaluation
- 80% of users found phrase list editing enabled better stories via interactivity
- Users rated interactivity usefulness as 4 on 0-5 scale (5 = most useful)
- Average 3 unique phrase lists tried per start sentence
- 62.5% of users ranked RENarGen stories above automatically generated ones

## Limitations
- Fine-tuned solely on English ROCStories corpus -- only generates English story narratives
- Limited to story narrative domain (not general text)
- ROCStories has known gender bias (Huang et al., 2021) -- system may replicate/amplify biases
- LLMs produce less consistent output with more noise; quality varies across generations
- Llama2-7b sometimes refuses to complete stories with negative-sentiment starts due to safety filtering

## Testable Properties
- **Endpoint relatedness**: Cosine similarity between BERT embeddings of start and stop sentences should be higher for RENarGen stories than for baseline autoregressive stories
- **Phrase list relevance**: Each token in the generated phrase list should have cosine similarity > 0.7 with at least one start token (by construction)
- **Story length flexibility**: System must generate exactly $n$ sentences when $n$ is specified by the user
- **Infilling bidirectionality**: The Position Classifier should consider all positions $\{2, \ldots, n-1\}$, not just append to the end
- **Closure monotonicity**: More related endpoints (higher cosine sim) should correlate with higher human-perceived closure scores

## Relevance to Project
This paper is relevant to narrative generation systems that aim for satisfying story structure. The key insight is that **narrative closure through bookending** -- ensuring endings relate back to beginnings -- is a concrete, implementable quality dimension that meaningfully improves reader satisfaction. The framework's two-stage approach (generate endpoints, then infill middles) offers a different paradigm from typical left-to-right or outline-based generation. For a multi-agent story generation system, the concept of generating related endpoints before filling in the middle could be applied at the chapter or act level -- generating the beginning and ending of each structural unit first, then filling in the middle content. The six narratology-based endpoint generation methods provide a taxonomy of closure types that could be used as controllable parameters in story planning.

## Open Questions
- [ ] How does bookending quality scale to longer narratives (novel-length chapters vs 5-25 sentence stories)?
- [ ] Could the endpoint generation approach be combined with hierarchical outline methods (generate chapter start/end pairs within an outline)?
- [ ] How do the six LLM endpoint methods compare for different genres?
- [ ] Could the Position Classifier approach be adapted for paragraph-level or scene-level infilling in longer narratives?

## Related Work Worth Reading
- Carroll (2007) -- "Narrative closure" -- foundational definition of erotetic narrative closure
- Novakovich (2008) -- "Fiction writer's workshop" -- practical bookending/matching ending techniques
- Katz (2023) -- "Here we go'Round in circles: The definition of Circular Narrative as a new narrative typology" -- PhD thesis on circular narrative theory
- Zemliansky (2020) -- "Writing is a non-linear and recursive process" -- theoretical grounding for infilling approach
- Fan et al. (2018, 2019) -- Hierarchical neural story generation; strategies for structuring story generation
- Yao et al. (2019) -- Plan-and-write: towards better automatic storytelling

## Collection Cross-References

### Already in Collection
- **Huang_2024_Ex3** -- cited approach to novel-length generation; RENarGen addresses a complementary problem (endpoint closure vs length/coherence)
- **Yang_2024_StoryEvaluationSurvey** -- relevant for evaluating narrative closure as a quality dimension not well covered by standard metrics

### New Leads (Not Yet in Collection)
- Mostafazadeh et al. (2016) -- ROCStories corpus -- standard benchmark for short story generation
- Abdalla et al. (2023) -- "What makes sentences semantically related" -- textual relatedness dataset (STR-2022)
- Donahue et al. (2020) -- "Enabling language models to fill in the blanks" -- infilling methodology
- Ippolito et al. (2019) -- "Unsupervised hierarchical story infilling" -- related infilling approach

### Supersedes or Recontextualizes
- None identified -- this paper addresses a largely orthogonal concern (endpoint closure) compared to the planning/coherence/evaluation papers in the collection.
