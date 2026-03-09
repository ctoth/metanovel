# Open-world Story Generation with Structured Knowledge Enhancement: A Comprehensive Survey

**Authors:** Yuxin Wang, Jieru Lin, Zhiwei Yu, Wei Hu, Borje F. Karlsson
**Year:** 2022 (accepted 2023)
**Venue:** Neurocomputing (journal), preprint arXiv:2212.04634v3
**DOI/URL:** https://arxiv.org/abs/2212.04634

## One-Sentence Summary
This survey provides a systematic taxonomy of methods for integrating structured knowledge (commonsense KGs, event graphs, etc.) into neural story generation, covering knowledge-as-text vs. knowledge-as-encoding strategies, 12+ story corpora, 6+ knowledge datasets, and 15+ evaluation metrics -- serving as a comprehensive reference for designing knowledge-enhanced story generation systems.

## Problem Addressed
Open-world story generation using PLMs suffers from lack of global coherence, repetition, poor knowledge grounding, over-generalization, and limited controllability. The paper surveys how injecting structured knowledge addresses these problems and identifies remaining gaps.

## Key Contributions
- A methodological taxonomy dividing knowledge integration into two main strategies: **Structured Knowledge as Text** (finetuning PLMs, building knowledge reasoners) and **Structured Knowledge as Encoding** (infusing embeddings, infusing distributions)
- Comprehensive catalog of 12 story corpora with statistics (Table 3) and 6 structured knowledge datasets with statistics (Table 4)
- Summary of 15+ evaluation metrics categorized as statistical, neural network-based, and manual (Table 5)
- Discussion of 7 specific challenges with proposed solutions: PLM limitations, knowledge source limitations, information loss in knowledge operations, controllability, commonsense inference, automatic evaluation limitations, and long story generation
- Future directions: non-text storytelling, different narrative techniques, collaborative storytelling, generating long stories

## Methodology
The paper organizes the field around three conceptual layers of story (from narratology):
1. **Fabula** - the space of possible events and their logical order (causal network)
2. **Plot** - a specific chain of events selected from the fabula
3. **Discourse** - how the story is presented to readers (the actual text)

### Taxonomy of Knowledge Integration (Figure 2)

**Category 1: Structured Knowledge as Text** (Section 3.1)
- **3.1.1 Finetuning PLMs**: Convert knowledge triples to natural language via templates, finetune PLMs on the result
  - KEG [37]: Post-trains GPT-2 with ConceptNet+ATOMIC triples converted to text
  - MEGATRON-CNTRL [53]: Feeds knowledge-transformed text into PLMs, generates story and knowledge simultaneously
  - COEP [42]: Inference module (BART+ATOMIC) reasons about commonsense explanations, generation module produces future events
  - Martin et al. [22, 54, 55]: Finetune with WordNet+VerbNet knowledge
- **3.1.2 Building Knowledge Reasoners**: Build explicit reasoning components instead of finetuning end-to-end
  - C2PO [57]: Uses COMET to generate event pairs, selects via BERT+NSP, clusters for story planning
  - CAST [58]: Uses COMET for character-centric narrative, maintains character state
  - Methods generally use: extract events -> retrieve knowledge -> reason over knowledge -> generate

**Category 2: Structured Knowledge as Encoding** (Section 3.2)
- **3.2.1 Infusing Embeddings**: Encode knowledge subgraphs via GNNs, feed embeddings into generative models
  - IE [59]: GNN encodes ConceptNet subgraphs, embeddings fed to LSTM
  - MRG [60]: Content planning via knowledge graph reasoning, multi-hop walks
  - SHGN [61]: Heterogeneous graph network captures story context + knowledge
  - CONPER [26]: Persona-aware knowledge with emotional tendency modeling
- **3.2.2 Infusing Distributions**: Modify word probability distributions at generation time using knowledge scores
  - GRF [62]: Multi-hop reasoning on ConceptNet subgraphs, softmax probability over concepts
  - MKR [41]: Multi-level knowledge graph (event-level + word-level), GNN embeddings shape probability
  - KID [63]: Dynamically retrieves Wikipedia word chunks, reshapes decoding distribution via reward maximization

## Key Equations

### Eq. 1: Language Model Objective
$$
\mathcal{L}_S = -\sum_{t=1}^{m} \log P(y_t | y_{<t}, X, \boldsymbol{\theta})
$$
Where: $y_t$ = word at step $t$, $y_{<t}$ = preceding words, $X$ = input sequence, $\boldsymbol{\theta}$ = trainable parameters, $m$ = target sequence length.

### Eq. 2: Knowledge-Enhanced GPT-2 (KEG) Objective
$$
\mathcal{L}_{KG} = -\sum_{t=1}^{r} \log P(y_t^k | y_{<t}^k, X^k, \boldsymbol{\theta})
$$
Where: $X^k$ = knowledge context sequence, $Y^k$ = target knowledge sequence, $r$ = knowledge sequence length.

### Eq. 3: GNN Message Passing (for knowledge graph encoding)
$$
\boldsymbol{h}_i = \sigma\left(\sum_{j \in \mathcal{N}(i)} \frac{1}{c_{ij}} \boldsymbol{W}_l \boldsymbol{h}_j\right)
$$
Where: $\boldsymbol{h}_i$ = node embedding, $\mathcal{N}(i)$ = neighbors, $c_{ij}$ = normalization, $\boldsymbol{W}_l$ = learnable weight matrix, $\sigma$ = activation function.

### Eq. 4-5: Perplexity (PPL)
$$
\text{PPL}(Y) = \frac{1}{\sqrt[m]{p(y_1)p(y_2)\cdots p(y_m)}}
$$
$$
p(y_i) = \frac{\text{count}(y_i)}{\sum_{y_j \in Y} \text{count}(y_j)}
$$

### Eq. 6-7: BLEU-n
$$
\text{BLEU} = BP \times \exp\left(\sum_{i=1}^{n} w_i \log p_i(\hat{Y}, Y)\right)
$$
$$
BP = \begin{cases} 1, & \text{if } l_c > l_r \\ e^{1 - l_r/l_c}, & \text{if } l_c \leq l_r \end{cases}
$$
Where: $\hat{Y}$ = generated story, $Y$ = target, $l_c$ and $l_r$ = generated and target lengths, $p_i$ = $i$-gram precision.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| ConceptNet v.5 triples | - | count | 34,074,917 | - | 28.3M entities, 50 relations, general commonsense |
| ATOMIC triples | - | count | 877,108 | - | 309K events, 9 relations, inferential |
| ATOMIC-2020 triples | - | count | 1,331,113 | - | 638K entities, 23 relations, extends ATOMIC |
| GLUCOSE triples | - | count | 304,099 | - | 306K entities, 10 dimensions, causal from ROCStories |
| TransOMCS triples | - | count | 18,481,607 | - | 100K entities, 20 relations, linguistic |
| TupleKB triples | - | count | 282,594 | - | 6,465 entities, 1,605 relations, scientific domain |

## Implementation Details

### Knowledge Integration Pipeline (common pattern)
1. **Extract** keywords/events from story context
2. **Retrieve** relevant knowledge subgraph from KG (ConceptNet, ATOMIC, etc.)
3. **Transform** knowledge: either convert to text (Category 1) or encode as embeddings (Category 2)
4. **Integrate** transformed knowledge into generation process (finetuning, concatenation, or distribution modification)
5. **Generate** story continuation

### Two Strategies for Knowledge as Text (Figure 3)
- **Finetuning PLMs**: Retrieve triples -> convert to text via templates -> finetune PLM on story+knowledge
- **Building Knowledge Reasoner**: Story context -> Reasoner produces guidance -> PLM generates with guidance

### Two Strategies for Knowledge as Encoding (Figure 4)
- **Infusing Embeddings**: Retrieve subgraph -> GNN encodes -> embeddings fed to seq2seq model
- **Infusing Distributions**: Retrieve subgraph -> compute relevance scores -> modify word probability distribution

### Key Design Decisions
- Knowledge-as-text is simpler but can lose information during triple-to-text conversion
- Knowledge-as-encoding preserves structural information but requires training custom models (not just PLMs)
- Template-based triple-to-text conversion limits linguistic diversity
- GNN-based encoding captures relational structure but adds architectural complexity

## Figures of Interest
- **Fig 1 (page 3):** Three conceptual layers of story: fabula, plot, discourse -- with examples using Propp's story structure
- **Fig 2 (page 4):** Full taxonomy of knowledge integration methods with specific papers mapped to categories and knowledge sources used
- **Fig 3 (page 5):** Architecture diagrams for knowledge-as-text: finetuning PLMs vs. building knowledge reasoners
- **Fig 4 (page 7):** Architecture diagrams for knowledge-as-encoding: infusing embeddings vs. infusing distributions
- **Table 1 (page 3):** Four story generation scenarios with examples: starting sentence-prompted, story ending, keyword-prompted, plot infilling
- **Table 2 (page 8):** Chronological summary of all surveyed methods with integration strategy, task scenario, task focus, generative model, and generation level
- **Table 3 (page 10):** 12 story corpora with statistics (story count, sentences/story, words/story, genre, drive, causality)
- **Table 4 (page 11):** 6 structured knowledge datasets with triple counts, entity counts, relations, genre, and examples
- **Table 5 (page 13):** 15 evaluation metrics categorized as statistical, NN-based, and manual, with performance direction and descriptions

## Results Summary

### What Works
- Structured knowledge significantly improves story coherence, knowledge grounding, and reduces repetition
- PLMs (GPT-2, BART, COMET) are the dominant generative backbone across all methods
- Knowledge-as-text methods are more flexible with large PLMs; knowledge-as-encoding methods provide finer-grained control
- Later works shift from sentence-level generation to plot-level planning with knowledge

### What Doesn't Work Well
- Existing automatic metrics (BLEU, ROUGE, Perplexity) correlate poorly with human judgments for story quality
- Most methods handle only short stories (< 100 sentences); long story generation remains challenging
- Fine-grained knowledge (biographical details, specific facts) is hard to integrate from commonsense KGs
- Template-based triple-to-text conversion is monotonous and loses nuance

## Limitations
- Survey covers literature mainly up to 2022; does not cover LLM-era (GPT-3.5/4, LLaMA) approaches to knowledge-enhanced generation
- Focus is primarily on English-language story generation
- Does not deeply compare knowledge-enhanced approaches against recent zero-shot LLM generation (which may have internalized much commonsense knowledge)
- Knowledge datasets covered are primarily commonsense (ConceptNet, ATOMIC); domain-specific knowledge integration is underexplored

## Testable Properties
- Integration of structured knowledge (any method) should reduce repetition-n scores in generated stories compared to knowledge-free baselines
- Knowledge-as-text methods should increase Coverage metric (proportion of retrieved triples appearing in generated text)
- Adding commonsense knowledge from ATOMIC should improve Logicality (causal coherence) scores in human evaluation
- Multi-level knowledge graphs (event + word level) should outperform single-level on both coherence and informativeness
- Story generation with knowledge grounding should produce higher Distinct-n (diversity) scores than ungrounded generation

## Relevance to Project
This survey is directly relevant to metanovel as a reference guide for:
1. **Knowledge source selection**: Which KGs (ConceptNet, ATOMIC, ATOMIC-2020) to use for what purpose (commonsense vs. inferential vs. causal)
2. **Integration architecture**: How to feed knowledge into multi-agent story generation (text templates for prompt-based, embeddings for fine-tuned models)
3. **Story corpora**: Where to find training/evaluation data (ROCStories for short, STORIUM for longer collaborative fiction, HIPPOCORPUS for realistic)
4. **Evaluation metrics**: Which metrics to use and their limitations (UNION and BERTScore outperform BLEU/ROUGE; manual evaluation remains necessary)
5. **Challenges to anticipate**: Information loss during knowledge operations, controllability trade-offs, long-form generation difficulties

## Open Questions
- [ ] How do LLM-era models (GPT-4, Claude) compare to the knowledge-enhanced methods surveyed? Have large-scale pretraining internalized sufficient commonsense to make explicit KG integration unnecessary?
- [ ] Can dynamic knowledge retrieval (as in KID) be scaled to novel-length generation without prohibitive latency?
- [ ] What is the optimal knowledge granularity for long-form narrative (event-level vs. entity-level vs. both)?
- [ ] How to integrate domain-specific knowledge (e.g., historical facts, scientific knowledge) beyond commonsense for genre-specific story generation?

## Related Work Worth Reading
- Guan et al. (2020) KEG [37] - Knowledge-Enhanced GPT-2 for commonsense story generation
- Xu et al. (2020) MEGATRON-CNTRL [53] - Controllable story generation via knowledge integration
- Ji et al. (2022) COEP [42] - Commonsense-enhanced event prediction for story generation
- Liu et al. (2022) KID [63] - Knowledge infused decoding for generative PLMs
- Wang et al. (2022) SHGN [61] - Story Heterogeneous Graph Network
- Guan et al. (2022) OpenMEVA [162] - Benchmark for automatic story generation metrics

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - the evaluation metrics section (Table 5) of this survey overlaps significantly with Yang et al.'s more detailed treatment of story evaluation; Yang et al. provides a more current and comprehensive evaluation metrics reference
- **Wang_2024_DOME** - DOME's Dynamic Hierarchical Outline addresses the long story generation challenge identified in Section 8.4 of this survey
- **Wang_2023_EIPEText** - EIPE-text's plan extraction approach relates to the knowledge reasoner category (Section 3.1.2) where intermediate planning structures guide generation
- **Wang_2024_Weaver** - Weaver's domain-specific PLM training pipeline relates to the "Finetuning PLMs" strategy (Section 3.1.1) but at a much larger scale
- **Huot_2025_AgentsRoomNarrativeGeneration** - Agents' Room's multi-agent decomposition addresses the collaborative storytelling future direction (Section 8.3)

### New Leads (Not Yet in Collection)
- Guan et al. (2020) KEG [37] - foundational work on knowledge-enhanced GPT-2 for commonsense story generation
- Xu et al. (2020) MEGATRON-CNTRL [53] - large-scale controllable story generation with knowledge integration
- Goldberg et al. (2022) C2PO [57] - commonsense-based plot ordering, relevant for story planning
- Ammanabrolu & Riedl (2021) CAST [58] - character-centric narrative with commonsense reasoning
- Guan et al. (2022) OpenMEVA [162] - benchmark for evaluating automatic story generation metrics
- Xie et al. DeltaScore [163] - perturbation-based evaluation for fine-grained story aspects

### Supersedes or Recontextualizes
- Provides broader context for **Yang_2024_StoryEvaluationSurvey**: this survey's evaluation section (Table 5) covers metrics from a knowledge-grounding perspective (Coverage, Informativeness) that complement Yang et al.'s more generation-focused metric taxonomy
