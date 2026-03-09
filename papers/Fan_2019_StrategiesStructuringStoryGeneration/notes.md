# Strategies for Structuring Story Generation

**Authors:** Angela Fan, Mike Lewis, Yann Dauphin
**Year:** 2019
**Venue:** ACL 2019
**DOI/URL:** https://arxiv.org/abs/1902.01109

## One-Sentence Summary
Decomposes story generation into a coarse-to-fine pipeline (SRL action plans with entity anonymization, then surface realization with entity reference generation), demonstrating that structured intermediate representations produce more diverse, coherent stories than direct text generation, with SRL+Coref decomposition preferred 60% over the prior Fusion baseline.

## Problem Addressed
Language models generating stories word-by-word struggle with coherent plots and consistent characters because they can't model high-level narrative structure; this paper investigates which decomposition strategies (summaries, keywords, compressed sentences, SRL predicates) best serve as intermediate planning representations.

## Key Contributions
- **Systematic comparison of decomposition strategies**: Summary, keyword extraction, sentence compression, SRL action plans — SRL produces most structured/easiest-to-model intermediate representation
- **SRL-based action planning**: Uses Semantic Role Labeling to extract predicate-argument structures as story plans, with verb-attention mechanism to increase action diversity
- **Entity anonymization + reference generation**: Replaces entity mentions with placeholder tokens (via NER or coreference), then trains a separate model to fill them with context-appropriate names/references
- **Pointer mechanism for entity consistency**: Copy mechanism allows model to reuse previously generated entity tokens
- **Finding**: SRL decomposition produces 59.7% human preference over Fusion baseline; coreference-based entity anonymization outperforms NER-based

## Methodology

### Three-Stage Pipeline
1. **Action Plan Generation**: Given prompt, generate SRL predicate-argument sequence (predicates + core arguments with delimiters)
2. **Entity-Anonymized Story**: Generate full story text with placeholder tokens (ent0, ent1...) from the action plan
3. **Entity Reference Generation**: Replace placeholders with context-appropriate surface forms (names, pronouns, references)

### Verb-Attention Mechanism
One head of the decoder's multi-head self-attention is designated as a "verb-attention" head — it can only attend to previously generated verbs, encouraging diverse action sequences.

### Entity Anonymization Strategies
- **NER-based**: Replace named entities with placeholders (simple but misses pronominal coreference)
- **Coreference-based**: Use coreference resolution to cluster all mentions of same entity, replace all with same placeholder

### Entity Reference Generation
- Uses bag-of-words context, previously generated references for same entity, and full story text
- Pointer-copy mechanism: can either generate new token or copy from previously decoded entity references
- Evaluated with word-based, BPE, and character-level models

## Key Equations

$$\mathcal{L} = -\log \sum_z p(x|z)p(z) \quad (1)$$

Decomposed loss where $z$ is the intermediate representation and $x$ is the story.

$$z^* = \arg\max_z p(z|x) \quad (2)$$

Optimal intermediate representation.

$$\mathcal{L} \leq -\log p(x|z^*) - \log p(z^*) \quad (3)$$

Variational upper bound with deterministic posterior.

## Results Summary
- **Human preference over Fusion baseline**: Summary 52.1%, Keyword 45.7%, Compression 47.3%, SRL Only 54.0%, SRL+NER 57.3%, SRL+Coref **59.7%**
- **Action diversity**: SRL decomposition produces 1.35x more unique verbs and 10% more diverse verbs than Fusion baseline
- **Entity reference accuracy (n=10)**: NER entities 88.3%, Coref entities 82.5% (harder because of varied surface forms)
- **Average LCS with training set**: SRL+Coref copies less from training data (~7 tokens) than seq2seq baseline (~19 tokens)
- SRL plan generation has lowest Stage 1 negative log-likelihood (2.72) — most learnable intermediate representation

## Limitations
- Still limited to ~200 word stories for evaluation
- Entity reference generation accuracy drops for coreference-based entities (more ambiguous)
- Generated prompts from language model remain generic
- Verb diversity still far below human-written stories

## Relevance to Project
**Medium-High relevance.** The three-stage decomposition (plan actions -> anonymized story -> entity references) is a clean architectural pattern applicable to story generation pipelines. The finding that SRL-based action plans are the most effective intermediate representation informs the choice of planning granularity. The entity anonymization approach is a practical solution to the entity consistency problem — generating with placeholders then resolving them is directly applicable to character name/pronoun management in longer narratives. The verb-attention mechanism for action diversity is a targeted technique for the template repetition problem identified in the notes.md framework analysis.

## Open Questions
- [ ] How does SRL decomposition scale to chapter-length or novel-length narratives?
- [ ] Can the entity placeholder approach work with dozens of characters across 80K words?
- [ ] Is verb-attention still beneficial with modern transformer architectures?
