# MoPS: Modular Story Premise Synthesis for Open-Ended Automatic Story Generation

**Authors:** Yan Ma, Yu Qiao, Pengfei Liu
**Year:** 2024
**Venue:** ACL 2024 (Association for Computational Linguistics)
**DOI/URL:** https://arxiv.org/abs/2406.05690
**Code:** https://github.com/GAIR-NLP/MoPS

## One-Sentence Summary

MoPS provides a modular decomposition framework for automatically synthesizing diverse, high-quality story premises by breaking them into sequentially dependent modules (theme, background, persona, plot) and combinatorially assembling candidates from a nested dictionary structure.

## Problem Addressed

Existing methods for obtaining story premises suffer from three limitations: (1) **Dataset Premise Extraction** from public corpora yields inconsistent quality with nonsensical premises; (2) **LLM Premise Induction** via direct prompting produces repetitive, less diverse content due to over-reliance on model knowledge; (3) **Human-Curated Premises** are labor-intensive and don't scale. MoPS addresses the need for automated generation of diverse, fascinating, complete, and original story premises at scale.

## Key Contributions

- Introduces modular decomposition of story premises into four ordered modules: **theme, background, persona, plot** (with submodules)
- Proposes a nested dictionary data structure for storing module candidates with sequential dependencies
- Demonstrates that combinatorial sampling from the nested dictionary produces premises with significantly higher diversity (breadth and density) than direct LLM generation or dataset extraction
- Provides three dataset versions: complete (7,600 premises), moderate (1,000 premise-story pairs), curated (100 premise-story pairs)
- Validates that stories generated from MoPS premises outperform baselines in fascination, completeness, and originality

## Methodology

### Three-Phase Pipeline

**Phase 1: Pre-collect Module Candidates**
- Manually define 14 narrative themes: Historical, Game, Time-travel, Immortal Heroes, Contemporary, Suspense, Sports, Fantastic, Science Fiction, Martial Arts, Military, Urban, Romance, Fantasy
- For each theme, use LLM (gpt-3.5-turbo) to generate candidates for each module sequentially, with preceding modules as context:
  - 30 background candidates per theme (subdivided into time, place, time+place)
  - 9 persona candidates per background (3 growth, 3 conflict, 3 cooperation)
  - 2 main events per persona
  - 1 ending per event
  - 1 twist per event-ending pair
- Apply embedding-based deduplication (cosine similarity threshold epsilon) using all-MiniLM-L6-v2 sentence-transformers

**Phase 2: Extract Premise Design**
- All candidates form a **nested dictionary** D
- A key path through the dictionary (theme -> background -> persona -> event -> ending -> twist) constitutes a **premise design**
- Pre-order traversal of the nested dictionary yields all possible designs
- Combinatorial creativity: each component may be common, but combinations are novel

**Phase 3: Synthesize and Verify**
- LLM synthesizes the design into a coherent premise sentence
- Self-verification step: LLM checks for (1) obvious inconsistencies and (2) factual errors
- Corrupt premises are discarded; valid ones retained
- 7,599 of 7,600 designs passed verification

### Module Dependency Structure

```
Theme -> Background -> Persona -> Plot
                                   |
                            Event -> Ending -> Twist
```

Background depends on Theme. Persona depends on Theme + Background. Plot modules depend on all preceding modules. Each induction prompt incorporates all preceding module candidates as preconditions.

## Key Equations

**Breadth Score** (Eq. 1):

$$
\text{Breadth Score} = f(\{(x_i, y_i) \mid i \in [0, N)\})
$$

Where $(x_i, y_i) \in \text{t-SNE}(\text{Embedding}(\text{Premises}))$

$f$ calculates the area of the polygon formed by $N$ semantic vectors projected to 2D via t-SNE. Larger area = greater semantic breadth. Implemented using the shapely library.

**Density Score** (Eq. 2):

$$
\text{Density Score} = \sigma(\{c_{ij} \mid i, j \in [0, M)\})
$$

$$
c_{ij} = \text{Count}(b_{ij}) \text{ where } b_{ij} \in B
$$

Where $M$ is the number of bins per row and column (set to 10), $\sigma$ is standard deviation, $B$ is the set of bins within the embedding polygon, and $c_{ij}$ is the count for bin $b_{ij}$. Lower density score = more uniform coverage across semantic space.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Themes (manually defined) | - | count | 14 | - | Historical, Game, Time-travel, Immortal Heroes, Contemporary, Suspense, Sports, Fantastic, Science Fiction, Martial Arts, Military, Urban, Romance, Fantasy |
| Backgrounds per theme | - | count | 30 | - | 10 time, 10 place, 10 time+place |
| Personas per background | - | count | 9 | - | 3 growth, 3 conflict, 3 cooperation |
| Events per persona | - | count | 2 | - | Main events |
| Endings per event | - | count | 1 | - | Final ending |
| Twists per event-ending pair | - | count | 1 | - | Plot twist |
| Deduplication threshold | epsilon | - | 0.85 | - | Cosine similarity; retain only one of any pair above threshold |
| Embedding model | - | - | all-MiniLM-L6-v2 | - | sentence-transformers |
| t-SNE bin count | M | - | 10 | - | Per row and column in density calculation |
| LLM for candidate generation | - | - | gpt-3.5-turbo | - | Also used for synthesis and verification |
| Quality evaluation LLM | - | - | gpt-4-turbo | - | Temperature=0 for scoring |
| Quality scoring range | - | - | [0, 100] | - | For fascination, completeness, originality |
| VIL temperature | - | - | 0.6 | - | Vanilla baseline premise generation |
| Total premise designs | - | count | 7,600 | - | From complete nested dictionary |
| Valid premises after verification | - | count | 7,599 | - | 99.99% pass rate |
| Moderate dataset size | - | count | 1,000 | - | Premise-story pairs (novels + scripts) |
| Curated dataset size | - | count | 100 | - | High-quality subset via Map-Elites selection |
| RecurrentGPT iteration number | - | count | 10 | - | For novel generation |
| Script tokens (average) | - | count | ~5,000 | - | Via Dramatron |
| Novel tokens (average) | - | count | ~2,200 | - | Via RecurrentGPT |

## Implementation Details

### Nested Dictionary Structure
```python
{
  "Fantasy": {
    "A medieval kingdom in the land of Eldoria.": {
      "conflict": {
        "Protagonist: A young, skilled knight...; Antagonist: A power-hungry sorcerer...": {
          "Event": "The protagonist embarks on a quest...",
          "Ending": "The protagonist, after facing numerous challenges...",
          "Twist": "The powerful artifact turns out to have a mind of its own..."
        }
      }
    }
  }
}
```

### Candidate Induction Prompts (from Appendix G)
- **Background** (Tab. 11): "Tell me 10 backgrounds in {theme} themed novels and scripts. Each background should only include {component} behind literary works and no any other extra narratives."
- **Persona** (Tab. 12): Three variants for growth/conflict/cooperation, each generating 3 candidates given theme + background
- **Events** (Tab. 13): Given theme + background + persona, "conceive two independent events that could run through the entire narrative context"
- **Endings** (Tab. 14): Given all preceding, "conceive a concretized ending"
- **Twists** (Tab. 15): Given all preceding + ending, "conceive a twist as an unique hook to connect the main event and ending"
- **Synthesis** (Tab. 16): "Please combine the aforementioned elements of a novel or script into one compact, concise, and coherent sentence as a story premise"
- **Verification** (Tab. 17): Checks for (1) inconsistencies between background/plot/characters and (2) factual/historical errors. Returns "Yes" (discard) or "No" (keep).

### Flexible Module Masking
During synthesis, certain modules can be excluded by setting the corresponding key path to an empty string. This enables partial premises (e.g., omitting twist or ending).

### Curated Dataset Selection (Map-Elites inspired)
From the 2D semantic histogram of MoPS (74 bins with count > 0), select the premise with highest total quality score (fascination + completeness + originality) from each bin. Then rank remaining 926 premises by total quality and pick top 26. Total: 100 curated premise-story pairs.

## Figures of Interest

- **Fig. 1 (page 4):** Overview of MoPS architecture showing the four ordered modules (theme, background, persona, plot) with submodules and dependency arrows, the sampling path, and the synthesis/verification pipeline
- **Fig. 2 (page 5):** Case study of premise synthesis showing how modules are assembled from the nested dictionary into a final premise
- **Fig. 3 (page 6):** Diversity metrics visualization - breadth (polygon area in t-SNE space) and density (histogram standard deviation)
- **Fig. 4 (page 16):** Breadth score polygons for all methods showing MoPS's superior semantic coverage
- **Fig. 5 (page 16):** Density score heatmaps for all methods showing MoPS's more uniform distribution

## Results Summary

### Premise Quality (Table 2, gpt-4-turbo evaluation)
| Method | Breadth | Density | Fascination | Completeness | Originality | Average |
|--------|---------|---------|-------------|--------------|-------------|---------|
| MoPS | **3545.78** | **7.52** | 75.66 | **74.78** | 60.01 | **70.15** |
| CPX | 2618.18 | 14.63 | 73.96 | 70.88 | 26.60 | 57.15 |
| VIL | 3050.72 | 11.08 | 71.50 | 53.66 | 20.82 | 48.66 |
| DOC | 1901.04 | 14.22 | 74.33 | 69.87 | 50.65 | 64.95 |
| WP | 1918.67 | 8.53 | 74.49 | 43.57 | **71.05** | 63.04 |
| STM | 1918.67 | 13.82 | **75.83** | 66.45 | 61.51 | 67.93 |

MoPS achieves highest breadth, lowest density (most uniform), and highest average quality.

### Ablation Results (Table 3)
- Removing any single module (twist, ending, event, persona) decreases quality
- Removing sequential dependencies increases originality but decreases fascination and completeness (inconsistent but novel premises)
- All modules and dependencies are needed for optimal results

### Story Quality (Tables 4, 5)
- MoPS premises integrated with both RecurrentGPT (novels) and Dramatron (scripts) produce stories that outperform baselines
- Stories from MoPS premises score best on 5 of 6 metrics across both generation frameworks
- Longer stories show higher fascination, completeness, and originality (both MoPS and reference)

## Limitations

- **Ending and Twist Module Bias**: LLM tends to generate positive outcomes; tragic or morally ambiguous endings are underrepresented. Future work: manually adding diverse ending/twist templates.
- **Evaluation Mechanisms**: Crowdsourcing reliability concerns for open-ended text assessment. Human evaluation is expensive (100,000+ words across 20 samples).
- **Balance Module Candidates**: Some modules (especially endings/twists) may be less diverse than others due to LLM tendencies toward positive resolution.

## Testable Properties

- **Deduplication threshold**: For any pair of retained candidates within the same module level, their cosine similarity (using all-MiniLM-L6-v2) must be < epsilon (0.85)
- **Sequential dependency**: Removing a module from the induction prompt chain must change the distribution of downstream candidates (ablation confirms this)
- **Premise validity**: Self-verification should reject premises with factual errors or internal inconsistencies (99.99% pass rate observed)
- **Breadth monotonicity**: Adding more combinatorial paths through the nested dictionary should not decrease the breadth score (more combinations = wider semantic coverage)
- **Quality vs. completeness trade-off**: Premises from designs lacking sequential dependencies should show increased originality but decreased fascination and completeness
- **Module masking**: Setting a module's key path to empty string must produce a valid (but less complete) premise sentence

## Relevance to Project

This paper is directly relevant to narrative planning and story generation systems in several ways:

1. **Premise Generation Pipeline**: The modular decomposition (theme -> background -> persona -> plot) provides a structured approach to generating story starting points that could feed into downstream story generation pipelines (like those in Wang_2024_DOME or Huot_2025_AgentsRoomNarrativeGeneration)

2. **Combinatorial Creativity**: The nested dictionary + combinatorial sampling approach is a practical method for generating diverse narrative seeds without requiring novel LLM capabilities

3. **Quality Metrics**: The breadth/density diversity metrics and fascination/completeness/originality quality metrics provide concrete evaluation criteria for premise quality

4. **Integration Pattern**: The paper demonstrates premise -> story pipeline integration with both Dramatron (scripts with scenes) and RecurrentGPT (iterative novel generation), showing how premises connect to longer-form generation

5. **Dataset**: The publicly released 7,600 premises and 1,000 premise-story pairs could serve as training data or evaluation benchmarks

## Open Questions

- [ ] How well does the modular approach extend beyond the 14 predefined themes? Can themes be generated automatically?
- [ ] Could the nested dictionary approach be applied at finer granularity (e.g., chapter-level planning within a story)?
- [ ] What is the interaction between premise quality and the downstream story generator's capabilities? Do better premises help weaker generators more?
- [ ] How would this approach work with more recent models than gpt-3.5-turbo for candidate generation?
- [ ] Could the deduplication threshold epsilon be learned rather than fixed?

## Related Work Worth Reading

- Mirowski et al., 2023 - Dramatron: co-writing scripts with hierarchical generation
- Zhou et al., 2023 - RecurrentGPT: interactive generation of arbitrarily long text
- Yang et al., 2022, 2023 - DOC and Re3: improving long story coherence with outline control and recursive reprompting
- Zhu et al., 2023 - End-to-end story plot generator
- Fan et al., 2018 - WritingPrompts dataset (300k premise-story pairs from Reddit)
- Suchanek et al., 2016; Guzdial and Riedl, 2018 - Combinatorial creativity theory

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - MoPS uses fascination/completeness/originality metrics that align with the evaluation taxonomy in this survey
- **Wang_2024_DOME** - DOME's dynamic hierarchical outline approach could use MoPS premises as input seeds
- **Huot_2025_AgentsRoomNarrativeGeneration** - Agents' Room decomposes narrative into similar structural elements (conflict, character, setting, plot) that map to MoPS modules
- **Wang_2023_EIPEText** - EIPE-text extracts plans from corpora; MoPS constructs premises from modular components -- complementary approaches to the plan-then-write pipeline
- **Wang_2024_Weaver** - Weaver's multi-agent collaborative writing platform could integrate MoPS for premise generation

### Now in Collection (previously listed as leads)
- [[Mirowski_2023_CoWritingScreenplays]] — Dramatron for structured script generation from premises; MoPS premises were tested with Dramatron's pipeline, demonstrating integration
- [[Zhou_2023_RecurrentGPT]] — iterative long-form generation; MoPS premises were tested with RecurrentGPT, demonstrating premise-to-novel pipeline
- [[Akoury_2020_STORIUM]] — STORIUM dataset with turn-based collaborative storytelling; related premise-constrained generation paradigm

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - WritingPrompts dataset and hierarchical story generation - foundational dataset for premise-based story generation
- Suchanek et al. (2016) - Combinatorial creativity theory underlying MoPS's design philosophy

### Supersedes or Recontextualizes
- None directly. MoPS addresses the upstream premise generation problem rather than the downstream story generation problem that most collection papers focus on.
