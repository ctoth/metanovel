# Whose story is it? Personalizing story generation by inferring author styles

**Authors:** Nischal Ashok Kumar, Chau Minh Pham, Mohit Iyyer, Andrew Lan
**Year:** 2025
**Venue:** IJCNLP-AACL 2025 (Main conference track)
**DOI/URL:** https://arxiv.org/abs/2502.13028
**Code:** https://github.com/Nish-19/Persona-Story-Gen

## One-Sentence Summary

This paper provides a two-stage pipeline for personalizing LLM story generation to mimic individual author styles, using structured "Author Writing Sheets" that capture style as Claim-Evidence pairs across four narrative dimensions (Plot, Creativity, Development, Language Use), achieving 78% win-rate in faithfulness to author writing history and 59% in similarity to ground-truth author stories.

## Problem Addressed

Personalization in story generation is understudied despite its importance for interactive writing and educational applications. Existing methods lack resources for evaluating personalization and structured methods for capturing individual author writing preferences. The key challenge is generating stories that reflect a specific author's style rather than producing generic LLM output.

## Key Contributions

- **Mythos dataset**: 3.6k stories from 112 authors across five diverse story-writing sources (Reddit/WritingPrompts, AO3, Storium, Narrative Magazine, New Yorker), with an average of 16 stories per author (~1500 tokens each). Stories are linked by author ID and split chronologically (70% profiling / 30% generation).
- **Author Writing Sheet**: A structured method for capturing author writing characteristics as Claim-Evidence pairs organized into four narrative dimensions (Plot, Creativity, Development, Language Use), inspired by Common Core Standards in English Language Arts.
- **Personalization Evaluation**: Combined automated (LLM-as-a-judge win-rates) and human evaluation framework for measuring style faithfulness and similarity to ground-truth author stories.

## Methodology

### Two-Stage Pipeline (Figure 1)

**Stage 1: Author Writing Sheet Construction (Algorithm 1)**
1. **Input**: Profiling set $P = \{(wp_t, s_{at}) \mid t = 1, \ldots, |P|\}$ where $wp_t$ is the writing prompt and $s_{at}$ is the author's story at time-step $t$.
2. Initialize $A_0 \leftarrow \emptyset$
3. For each time step $t = 1$ to $|P|$:
   - Generate average story: $s_{bt} \leftarrow \text{LLM}_{\text{avg}}(wp_t)$ (baseline story for contrast)
   - Generate intermediate Author Writing Sheet: $A'_t \leftarrow \text{LLM}_{\text{sheet}}(wp_t, s_{bt}, s_{at})$ (analyzes how author's story differs from average)
   - Combine with previous: $A_t \leftarrow \text{LLM}_{\text{combine}}(A'_t, A_{t-1})$
     - Group equivalent Claims in $A'_t \cup A_{t-1}$ and select best Evidence for each group
     - Include ungrouped Claims from $A'_t$ and $A_{t-1}$ with their Evidence as-is
4. Return final Author Writing Sheet $A_{|P|}$

**Stage 2: Personalized Story Generation**
- Use the Author Writing Sheet to derive:
  - **Story Rules**: Actionable instructions in direct second-person form, categorized into four narrative categories (e.g., "Frame story as meta-satirical news articles on heroism")
  - **Persona Prompt**: Description summarizing the author's general writing style as a second-person narrative
- Combine story rules + persona prompt + writing prompt + one-shot demonstration (via RAG) to generate the personalized story

### Methods Compared
1. **Average Author** (non-personalized baseline): Source-specific average author description
2. **RAG**: Retrieves most similar writing prompt + author story from profiling set using BM25, used as one-shot demonstration
3. **Delta**: Generates personalized story rules by contrasting Average Author with ground-truth author story
4. **Sheet** (proposed): Uses Author Writing Sheet + persona description + story rules + one-shot demo
5. **Summary (Summ)**: Variant that packs all profiling stories into one prompt to generate an Author Writing Summary directly (leverages LLM long-context)
6. **Oracle** (upper bound): Story rules derived from ground-truth author story for each writing prompt

### Author Writing Sheet Structure
Four narrative categories, each containing Claim-Evidence pairs:
- **Plot**: Story structure, conflict introduction, resolution patterns
- **Creativity**: Genre blending, unconventional prompt interpretation, unique elements
- **Development** (Character and Setting): Character depth, setting details, relationship dynamics
- **Language Use**: Diction, style, rhetorical devices, dialogue patterns

Each Claim is a general statement about the author's writing tendencies. Each Evidence is a specific excerpt from one of the author's stories supporting the claim, tagged with a story reference identifier [k].

## Key Equations

### Cost of Author Writing Sheet
$$\text{Cost}_{\text{Sheet}} = 0.06 \times |P|$$
Where $|P|$ is the profiling set size. Each new story submission incurs a fixed cost of $0.06 by running one iteration of Algorithm 1.

### Cost of Author Writing Summary
$$\text{Cost}_{\text{Summary}} = 0.0015|P|^2 + 0.019|P|$$
Scales quadratically because the entire author history must be reprocessed at each time step.

At $|P| = 30$: both methods cost ~$1.16. At $|P| = 100$: Summary costs $17 vs Sheet costs $6. At $|P| = 1000$: Summary costs $1520 vs Sheet costs $60.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Profiling set size | $\|P\|$ | stories | varies | 2-100+ | 70% of author's stories used for profiling |
| Generation set size | - | stories | varies | 30% | Remaining stories for evaluation |
| Story length | - | tokens | ~1500 | 500-1500 words | Constrained during dataset collection |
| Temperature | - | - | 0 | - | For story generation (GPT-4o) |
| Top_p | - | - | 0.95 | - | For story generation |
| Max token limit | - | tokens | 4096 | - | For all methods |
| Claims per category | - | count | ≤10 | - | Max claims in Author Writing Sheet per narrative dimension |
| Number of few-shot demos | $k$ | count | 1 | 1-5 | k=1 performs best for Sheet method |
| Stories per Reddit author (gen) | - | count | 5 | - | Due to API cost constraints |
| LLM for generation | LLM_story | - | GPT-4o | - | Also tested Llama 3.1 8B, 70B |
| LLM for evaluation | - | - | o4-mini | - | LLM-as-a-judge |
| Human evaluation cost | - | USD | $639 | - | Total annotation cost |

## Implementation Details

### Data Sources and Preprocessing
- **Reddit** (r/WritingPrompts): 3,262 stories, 60 authors, avg 54 stories/author, 1210 tokens avg
- **AO3** (Archive of Our Own): 239 stories, 17 authors, fanfiction
- **Storium**: 111 stories, 15 authors, collaborative platform
- **Narrative Magazine (N.Mag)**: 32 stories, 10 authors, professional
- **New Yorker (N.York)**: 38 stories, 10 authors, expert-level

### Prompt Architecture
- **Intermediate Author Writing Sheet prompt** (Figure 10): System prompt instructs LLM to contrast author-written story with base (average) story, using `<thinking>` and `<writing_style>` XML tags, analyzing across four narrative categories
- **Combined Author Writing Sheet prompt** (Figure 11): Merges multiple intermediate sheets using `<thinking>` and `<combined_author_sheet>` XML tags, with merge algorithm (group equivalent claims, select best evidence, retain unique claims, limit to 10 per category)
- **Source-specific Average Author prompts** (Figures 5-9): Detailed system prompts for AO3, Reddit, Storium, N.Mag, N.York with context-appropriate stylistic and semantic constraints

### Generation Pipeline
1. Generate persona description from Author Writing Sheet (summarizes style as second-person narrative)
2. Generate personalized story rules from Author Writing Sheet tailored to the specific writing prompt
3. Include one-shot demonstration (retrieved via RAG/BM25)
4. Generate story with all components in prompt

### Evaluation Methods
- **LLM-as-a-judge**: o4-mini scores 1-5 on Plot, Creativity, Development, Language Use via chain-of-thought; win-rate calculated against Average Author baseline
- **Faithfulness to Writing History**: Win-rate using Author Writing Summary as reference
- **Similarity to Author Story**: Win-rate using ground-truth author story as reference
- **Traditional metrics**: Lexical overlap, story diversity, stylistic similarity (LUAR)
- **Human evaluation**: 3 Upwork annotators, 135 annotated story pairs, Fleiss' Kappa 0.2-0.4

## Figures of Interest

- **Fig 1 (page 1)**: Two-stage pipeline overview showing Author Writing Sheet construction and personalized story generation
- **Fig 2 (page 6)**: Win-rate proportions across narrative categories for Reddit showing Sheet consistently dominates
- **Fig 12 (page 16)**: Cost analysis - Author Writing Sheet scales linearly ($0.06*|P|) vs Author Writing Summary scales quadratically
- **Table 2 (page 4)**: Faithfulness to Writing History - Sheet achieves 78% overall win-rate
- **Table 3 (page 5)**: Similarity to Author Story - Sheet achieves 59% overall win-rate
- **Table 4 (page 5)**: Per-category win-rates - Creativity (74) and Language Use (62) most personalizable
- **Table 5 (page 6)**: Effect of few-shot demonstrations - k=1 is optimal for Sheet (70%)
- **Table 6 (page 6)**: Ablation of narrative categories - all four contribute, Development removal causes largest drop (31%)
- **Table 7 (page 7)**: Human evaluation - Sheet achieves 56-27 overall win-rate vs Average Author
- **Table 9 (page 24)**: Sample Author Writing Sheet with Claim-Evidence pairs per category
- **Algorithm 1 (page 16)**: Formal procedure for constructing Author Writing Sheet iteratively

## Results Summary

### Faithfulness to Writing History (Table 2, GPT-4o)
- Sheet: 78% overall win-rate (best among non-oracle methods)
- Summ: 90% (near oracle, but uses Author Writing Summary as reference)
- RAG: 39%, Delta: 57%

### Similarity to Author Story (Table 3, GPT-4o)
- Sheet: 59% overall win-rate (best method)
- Summ: 45%, Delta: 45%, RAG: 43%
- Oracle upper bound: 83%

### Key Findings
- Creativity and Language Use are easier to personalize than Plot and Development
- Reddit and New Yorker stories are easier to personalize than AO3 or Storium
- Persona descriptions benefit amateur sources (Reddit, AO3, Storium) but hurt expert sources (N.Mag, N.York) for Summ method
- Persona descriptions benefit Sheet method overall (+14% on Reddit)
- k=1 few-shot demonstration is optimal; performance drops at k=5 due to context dilution
- All four narrative categories contribute; removing Development has largest impact (-31% gap)
- Human annotators prefer personalized stories for Creativity and Language Use; note "deeper symbolism, layered narratives, and expressive language"
- Sheet achieves best stylistic similarity (LUAR metric) to both Author History and Author Story

## Limitations

- Author Writing Sheet limited to 10 characteristics per narrative category due to context length constraints (4096 tokens)
- Sheet does not rank characteristics by relevance to a new writing prompt, limiting adaptive emphasis
- 24% gap between Sheet and Oracle method highlights the challenging nature of personalization
- Persona descriptions can introduce inaccurate elements for expert authors (subtle characteristics not captured well)
- Reddit limited to 5 stories per author for generation due to API cost
- Human evaluation scale constrained by annotation costs ($639 total)
- Recall of Author Writing Sheet not validated (only precision - whether claims are inferrable)
- Llama models underperform GPT-4o significantly (see Appendix F)

## Testable Properties

- **Scalability**: Author Writing Sheet cost must be linear in profiling set size: $\text{Cost} \approx 0.06 \times |P|$
- **Claim-Evidence structure**: Every Claim in an Author Writing Sheet must be supported by at least one Evidence excerpt traceable to a specific story [k]
- **Category coverage**: Author Writing Sheet must have entries across all four narrative categories (Plot, Creativity, Development, Language Use)
- **Claims per category limit**: Each category must have at most 10 Claim-Evidence pairs
- **Iterative construction**: $A_t$ must be a superset of relevant claims from $A_{t-1}$ (monotonically enriching)
- **Faithfulness direction**: Sheet method win-rate should exceed RAG and Delta baselines on Faithfulness to Writing History
- **Similarity direction**: Sheet method win-rate should exceed RAG and Delta baselines on Similarity to Author Story
- **Category difficulty ordering**: Creativity and Language Use should have higher personalization win-rates than Plot and Development

## Relevance to Project

This paper is directly relevant to the metanovel/story generation project in several ways:

1. **Author style as structured profiles**: The Author Writing Sheet provides a concrete, reproducible method for extracting and representing an author's writing style as structured Claim-Evidence pairs. This could be adapted to define target writing styles for generated stories.

2. **Personalization pipeline**: The two-stage approach (profiling then generation) offers a template for building personalized story generation systems where the target style must be inferred from examples.

3. **Narrative dimension taxonomy**: The four-category breakdown (Plot, Creativity, Development, Language Use) provides a useful analytical framework for evaluating and controlling different aspects of generated stories.

4. **Evaluation methodology**: The combination of LLM-as-a-judge, traditional metrics, and human evaluation provides a comprehensive evaluation framework applicable to any story generation system.

5. **Source-specific Average Author prompts**: The detailed system prompts for each source (Figures 5-9) contain useful patterns for constraining LLM generation to specific story-writing styles and contexts.

6. **Cost-efficient style modeling**: The Author Writing Sheet's linear cost scaling makes it practical for production systems where authors continuously produce new content.

## Open Questions

- [ ] How does the Author Writing Sheet approach extend to longer-form narratives (novels, multi-chapter stories)?
- [ ] Can the iterative merging algorithm (Algorithm 1) be improved to better prioritize the most distinctive characteristics?
- [ ] How to rank/weight characteristics based on relevance to a specific writing prompt?
- [ ] Would fine-tuning on the Author Writing Sheet data produce even better personalization?
- [ ] How many profiling stories are needed for reliable style extraction? (Paper uses variable sizes but doesn't establish a minimum)
- [ ] Can the narrative category taxonomy (Plot, Creativity, Development, Language Use) be extended or refined for specific genres?

## Related Work Worth Reading

- Salemi et al., 2024 - "LaMP: When large language models meet personalization" - Personalization benchmark and RAG baseline
- Ramos et al., 2024 - Ghostwriter: Human-AI collaborative writing with personalization
- Wang et al., 2024 - Crafting Personalized Agents for LLMs - Average Author descriptions
- Shashidhar et al., 2024 - Personalized story evaluation
- Huot et al., 2024 - "Agents' Room" - Multi-agent story generation (already in collection)
- Rivera-Soto et al., 2021 - LUAR: Authorship verification metric
- Zhu et al., 2023 - StoryTrans: Non-parallel story author-style transfer

## Collection Cross-References

### Already in Collection
- **Huot_2025_AgentsRoomNarrativeGeneration** - cited as multi-agent framework baseline; could be enhanced with Author Writing Sheet for personalized agent generation
- **Yang_2024_StoryEvaluationSurvey** - overlaps on evaluation methodology discussion; this paper adds personalization-specific evaluation

### New Leads (Not Yet in Collection)
- Salemi et al., 2024 - "LaMP: When large language models meet personalization" - relevant for personalization benchmarks
- Ramos et al., 2024 - "Ghostwriter: Augmenting collaborative human-AI writing experiences" - relevant for human-AI co-writing with personalization
- Rivera-Soto et al., 2021 - "LUAR" - relevant stylistic similarity metric for author verification
- Zhu et al., 2023 - "StoryTrans: Non-parallel story author-style transfer" - relevant for style transfer in story generation
- Xu et al., 2025 - "Echoes in AI: Quantifying lack of plot diversity in LLM outputs" - relevant for understanding LLM story generation limitations

### Supersedes or Recontextualizes
- None directly. This is a novel contribution to personalized story generation that complements existing planning-focused work in the collection.
