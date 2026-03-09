# Large Language Models Fall Short: Understanding Complex Relationships in Detective Narratives

**Authors:** Runcong Zhao, Qinglin Zhu, Hainiu Xu, Jiazheng Li, Yuxiang Zhou, Yulan He, Lin Gui
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2402.11051)
**DOI/URL:** https://arxiv.org/abs/2402.11051

## One-Sentence Summary
This paper introduces the Conan benchmark for extracting and analyzing complex, role-oriented character relationship graphs from detective narratives, revealing that LLMs (GPT-3.5, GPT-4, Llama2) significantly underperform humans at inferencing multi-perspective, secret, and inferred relationships in long-form stories.

## Problem Addressed
Existing narrative understanding datasets fail to represent the complexity and uncertainty of character relationships in realistic social scenarios. Relationships in detective stories involve public knowledge known to most characters, secret relationships known to only a few, and inferred relationships that must be deduced by combining information across multiple characters' perspectives. No benchmark existed to test LLMs on this kind of multi-layered relational reasoning in narratives.

## Key Contributions
- **Conan benchmark dataset**: 100 high-quality murder mystery narratives (from a pool of 2,135) with manually annotated character relationship graphs from multiple character perspectives, totaling 7,951 relationships across 24 human-annotated narratives (average 27,695 tokens per narrative)
- **Hierarchical relationship taxonomy**: 5 top-level categories (Romantic, Family, Allies, Antagonistic, Business), 54 intermediate categories, and 163 detailed relationship types, plus special labels for identity conflicts (Same Person with Different Reference/Identity, Replaced Identity, Stranger)
- **Three relationship types by visibility**: Public Relations (known to most), Secret Relations (known to few, often conflicting with public ones), and Inferred Relations (not explicitly stated, deduced by synthesizing across characters)
- **Three evaluation strategies**: AllTogether (direct full-graph extraction), DirRelation (two-stage: extract characters then relationships), PairRelation (pairwise character relationship queries merged into full graph)
- **Empirical findings**: All LLMs significantly underperform humans, struggling particularly with complex/secret/inferred relationships and longer narratives

## Methodology

### Task Definition
The input narrative N consists of k background stories for k characters, where each story is crafted from that character's perspective. Three sub-tasks:
1. **Character Extraction**: Identify all characters appearing in the story (from individual character stories or the full narrative)
2. **Entity Linking**: Recognize character relationships from a specific character's perspective (R_C|N_{c_i})
3. **Relation Deduction**: Infer actual relationships by considering all character-centric narratives (R_C|N)

### Three Evaluation Strategies
1. **AllTogether**: Directly ask the model to output the complete relationship graph including characters and relationships in one pass
2. **DirRelation**: Two-stage approach -- extract characters first, then extract the relationship graph of given characters. Separates character extraction errors from relationship extraction errors
3. **PairRelation**: Extract characters, then query relationships for each character pair individually, then merge results. Targets LLMs' tendency to ignore relationships in long narratives. Increases recall but also amplifies hallucinations. Computational cost escalates from O(k) to O(k^3) where k = number of characters

### Dataset Construction Pipeline
1. Data Collection: Sourced murder mystery game narratives (originally Chinese), selected 100 high-quality ones from 2,135
2. Text Processing: Scanned, OCR'd, refined via GPT-3.5
3. Relationship Category Construction: Started from 53 social science relationships, expanded through trial annotation on 10 detective novels to 5/54/163 hierarchical categories
4. Annotation: 4 trained annotators performed Character Extraction, Entity Linking, and Conflict Detection/Relationship Refinement
5. Inter-annotator Agreement: F1-based IAA averaging 0.974 for characters, 0.817 for character pairs, 0.928 for relationship existence, 0.782 for full relationship triplets

### Segmentation for Long Narratives
Since narratives exceed LLM input limits, they segment the narrative and iteratively update the relationship graph: extract from first segment, then feed the pre-established graph with each subsequent segment to update/refine.

## Key Equations

**Corruption Rate:**
$$\frac{n_c}{n_{all}}$$
where $n_c$ = number of corrupted (malformatted) relationships, $n_{all}$ = total generated relationships.

**Precision (Relation Extraction):**
$$\frac{n_p}{n_g}$$
where $n_g$ = number of generated triples after removing corrupted ones, $n_p$ = number of correct relationship triples among generated ones.

**Recall (Relation Extraction):**
$$\frac{n_l}{n_t}$$
where $n_l$ = number of matched triples (labelled ones matched by generated), $n_t$ = total labelled triples.

**Inter-annotator Agreement (F1):**
$$F1 = \frac{|C_1 \cap C_2|^2}{|C_1| \cdot |C_2|}$$

## Parameters

| Parameter | Value |
|-----------|-------|
| Total narratives collected | 2,135 |
| High-quality narratives selected | 100 |
| Human-annotated narratives | 24 |
| GPT-4 auto-annotated narratives | 100 |
| Total relationships (human-annotated) | 7,951 |
| Total relationships (all, incl. auto) | 27,444 |
| Avg. characters per narrative | 18.72 (all) / 18.84 (human) |
| Avg. tokens per narrative | 27,695 (all) / 28,182 (human) |
| Avg. tokens per character story | 4,327 (all) / 4,539 (human) |
| Relationship hierarchy | 5 top / 54 intermediate / 163 detailed |
| LLMs tested | GPT-3.5-turbo-16k, GPT-4-turbo-1106-Preview, Llama-2-70b-chat-hf |
| Annotators | 4 (fans of detective narratives) |
| Annotation cost | $31.92/hour, ~10 hours per narrative |
| Human expert annotations | 25 narratives, 8,254 total annotations |
| LLM experiment cost | ~$400 (GPT-3.5), ~$2000 (GPT-4), 490 GPU hours (Llama2 on 2x 80G A100) |

## Implementation Details

- **Models**: GPT-3.5 (gpt-35-turbo-16k 0613), GPT-4 (gpt-4-turbo 1106-Preview), Llama-2-70b-chat-hf (greedy decoding, temp=0)
- **Output format**: JSON with structured character-relationship triples (c_i, c_j, r_{i,j})
- **Self-correction step**: After initial extraction, a post-processing step remaps non-standard relationship labels to the defined categories. An additional self-correction step asks the model to fix its own output -- beneficial for Llama2 and GPT-3.5 but counterproductive for GPT-4
- **Segmentation**: Narratives exceeding input limits are split; relationship graph is iteratively refined across segments
- **Prompts**: Detailed prompts provided in Appendix B for each strategy (Character Extraction, Entity Linking via AllTogether/DirRelation/PairRelation)

## Results Summary

### Corruption Rate (Table 3)
- High corruption before self-correction: Llama2 (44.5%), GPT-3.5 (31.0-33.6%), GPT-4 (0.6-18.0%)
- Self-correction reduces corruption for Llama2 and GPT-3.5 but is counterproductive for GPT-4

### Character Extraction (Table 4)
- GPT-4 best at single-character perspective extraction (F1=0.687-0.772)
- All models degrade significantly when extracting from all characters' perspectives
- GPT-4 extracts most details (avg 31.92 characters/narrative vs 25.54 for Llama2 and 26.08 for GPT-3.5)

### Relation Extraction (Table 5)
- Extremely low F1 scores across the board:
  - Single character perspective: best is GPT-4 AllTogether at F1=0.276
  - All characters' perspectives: best is GPT-4 AllTogether at F1=0.125
- Performance degrades substantially from single to all-character perspectives
- GPT-4 consistently outperforms GPT-3.5 and Llama2

### Complex Relationships (Table 6)
- Secret and inferred relationships are even harder: F1 drops further for "complex" subset
- Best complex-relationship F1: GPT-4 PairRelation at 0.193 (all relationships) and 0.193 (complex only)

### Narrative Length Effect (Figure 4)
- Clear inverse correlation between narrative length and F1 score
- "Lost in the middle" phenomenon: LLMs attend to beginning and end, ignoring middle content
- Shorter narratives with complex relationships can still yield low F1

### Strategy Comparison
- **AllTogether**: Best for GPT-4 (higher recall), worst for Llama2/GPT-3.5
- **DirRelation**: Consistent improvement across all models, especially at higher-level categorization; best balance of precision/recall
- **PairRelation**: Increases recall but dramatically amplifies hallucinations, resulting in low precision and lowest overall F1; O(k^3) cost makes it impractical for 10+ character narratives

### Ablation: Character Extraction Quality (Table 7)
- Gold-standard character lists significantly improve relationship extraction F1 for Llama2 and GPT-3.5
- For GPT-4, character extraction quality sets a ceiling: good extraction enables good DirRelation/PairRelation, but GPT-4's AllTogether strategy suffers less from extraction quality

## Limitations
- **Limited annotation scope**: Only 100 narratives total, 24 with full human annotation due to high cost (~$31.92/hr, ~10 hrs each)
- **Subjectivity**: Relationship annotations can be ambiguous despite hierarchical categories (e.g., "father's friend" vs "acquaintance")
- **Chinese-only source material**: Original narratives in Chinese; English-translated experiments show similar patterns but with confounding factors (content filters, translation quality, name consistency)
- **LLM API restrictions**: OpenAI content filters trigger on detective narrative themes (murder), especially in English, causing degraded performance
- **Static evaluation**: Does not test iterative or interactive relationship extraction over multiple turns

## Relevance to Metanovel

This paper is highly relevant to story generation systems in several ways:

1. **Character Relationship Modeling**: The hierarchical relationship taxonomy (5/54/163 categories) provides a comprehensive vocabulary for representing character relationships in generated narratives. Story generation systems could use this as a schema for planning and tracking character relationships.

2. **Multi-Perspective Narrative Understanding**: The distinction between public, secret, and inferred relationships maps directly onto the challenge of maintaining character knowledge boundaries in multi-agent story generation. Characters should only act on what they know, not on omniscient information.

3. **Consistency Checking**: The Conan benchmark's approach to extracting relationship graphs could serve as a post-generation consistency checker -- extract the relationship graph from a generated story and verify it matches the planned relationships.

4. **LLM Limitations for Long Narratives**: The "lost in the middle" finding and severe degradation on longer narratives (Figure 4) directly informs context management strategies for story generation. Systems generating long-form fiction must account for LLMs' inability to reliably track relationships across extended text.

5. **Evaluation Framework**: The three evaluation strategies (AllTogether, DirRelation, PairRelation) and the precision/recall/F1 metrics on relationship triples provide a reusable evaluation methodology for assessing whether generated stories maintain intended character relationships.

6. **Narrative Complexity as Benchmark**: Detective stories with their layered secrets, false identities, and conflicting perspectives represent a high-complexity target for story generation. If a system can generate coherent detective narratives with proper relationship tracking, simpler genres should be tractable.

## Open Questions
- [ ] Could the hierarchical relationship taxonomy be used as a planning ontology for character relationship graphs in story generation?
- [ ] How do newer models (GPT-4o, Claude 3.5, etc.) perform on this benchmark compared to GPT-4-turbo?
- [ ] Could iterative/interactive extraction (multi-turn dialogue with the LLM) substantially improve relationship graph accuracy?
- [ ] Would RAG-based approaches (retrieving relevant character backstory segments) help with the "lost in the middle" problem for relationship extraction?
- [ ] Can the self-correction finding (harmful for stronger models, helpful for weaker ones) inform when to apply revision loops in multi-agent generation?

## Related Work Worth Reading
- Park et al., 2023 - Multi-agent interaction (generative agents / simulation agents)
- Xu et al., 2023; Wang et al., 2023 - Character-centric narrative understanding
- Zhu et al., 2023 - "Are NLP models good at tracing thoughts: An overview of narrative understanding" (EMNLP 2023 Findings)
- Bubeck et al., 2023 - Sparks of AGI (assessing LLM reasoning capabilities)
- Berglund et al., 2023 - Reversal curse (LLMs struggle with bidirectional inference)
- Liu et al., 2023 - "Lost in the middle" phenomenon in long-context LLMs

---

## Collection Cross-References

### Already in Collection
- **Chen_2022_StoryER**
- **Chen_2022_SummScreen**
- **Chen_2023_AutoAgents**
- **Du_2023_StoryWars**
- **He_2023_HAUSER**
- **Jiang_2023_TIGERScore**
- **Wang_2022_KnowledgeEnhancedStoryGen**
- **Wang_2023_CONCOCT**
- **Wang_2023_EIPEText**
- **Wang_2023_PerSE**
- **Wen_2023_GROVE**
- **Yang_2023_RLCD**
- **Zhou_2023_RecurrentGPT**
- **Zhu_2023_E2EStoryPlotGenerator**
- **Zhu_2023_NarrativeUnderstandingSurvey**

### New Leads (Not Yet in Collection)
- **Park et al., 2023** - "Generative agents: Interactive simulacra of human behavior" - Directly relevant to multi-agent story generation as it demonstrates LLM-based agents with memory systems interacting in simulated social scenarios with complex relationships.
- **Li et al., 2023** - "Identification of speakers in novels" (ACL 2023) - Related character-centric NLP task that complements relationship extraction and is relevant to maintaining character consistency in generated narratives.
