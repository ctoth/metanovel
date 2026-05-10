---
title: "Bringing Stories Alive: Generating Interactive Fiction Worlds"
authors: "Prithviraj Ammanabrolu, Wesley Cheung, Dan Tu, William Broniec, Mark O. Riedl"
year: 2020
venue: "AIIDE 2020"
doi_url: "https://doi.org/10.1609/aiide.v16i1.7400"
---

# Bringing Stories Alive: Generating Interactive Fiction Worlds

## One-Sentence Summary
Ammanabrolu et al. turn a linear story plot into a playable text-adventure world by extracting a partial entity-relation knowledge graph of locations, characters, and objects, completing it with thematic commonsense, and using it to guide location/entity description generation. *(p.1-p.6)*

## Problem Addressed
Interactive-fiction world generation needs worlds that are semantically consistent, genre/thematically plausible, coherent as traversable spaces, and expressible through natural language rather than graphics. Existing stories mention only some required world facts, so the system must infer missing relations and affordances such as what is in a location, what can be visited from it, and how objects/characters should be described. *(p.1-p.2)*

## Key Contributions
- A two-phase world-generation pipeline: first extract and complete a knowledge graph from a story plot, then use the graph as a skeleton for generating interactive-fiction room and entity descriptions. *(p.2)*
- AskBERT, a neural graph-construction method that uses ALBERT-QA with carefully phrased questions to extract locations, characters, objects, and relations from whole story plots without task-specific fine-tuning. *(p.3)*
- A comparison against OpenIE5 rule-based extraction and a random-edge ablation, plus human evaluations of graph coherence/genre resemblance and full playable games. *(p.4-p.6)*
- Evidence that thematic commonsense completion matters most when genre worlds diverge from everyday commonsense, especially fairy-tale settings. *(p.5-p.6)*

## Study Design
- **Type:** Human participant evaluations of graph quality and playable generated games. *(p.4-p.5)*
- **Population:** Knowledge-graph study used 130 Mechanical Turk participants; full-game study used 75 participants, 39 for mystery and 36 for fairy-tale. *(p.4-p.5)*
- **Interventions:** Neural AskBERT graph construction/description generation, OpenIE5/rule-based graph construction and TextWorld templates, random-edge ablation, and a human-authored game benchmark. *(p.3-p.5)*
- **Comparators:** Neural vs. rules vs. random for graph construction; neural vs. random/rules/human for full games. *(p.4-p.5)*
- **Primary endpoints:** Participant rankings for graph coherence and genre resemblance; full-game interestingness, coherence, and genre resemblance. *(p.4-p.5)*
- **Follow-up:** Single-session MTurk studies; no longitudinal follow-up. *(p.4-p.5)*

## Methodology
The input is an existing story plot, treated as a source of setting and entity information for an interactive-fiction world. The system extracts a partial knowledge graph whose vertices are primarily locations, characters, and objects. It represents location-location adjacency with `next to` edges and location-character/object containment with `has` edges. Stories rarely state all graph facts, so the system completes missing relations with thematic knowledge from similar-genre training stories before using the graph to generate room and entity text. *(p.1-p.3)*

AskBERT has two steps. Vertex extraction asks context-grounded ALBERT-QA questions such as "Who is a character in the story?" and masks previous answers, repeating until the model's no-answer token is most likely. Relation extraction starts from a random extracted location and asks questions such as "What location can I visit from x?" and "Who/What is in x?", then adds edges by matching answers to vertices with best word-token overlap. *(p.3)*

The OpenIE5 baseline extracts triples of the form `(entity, relation, entity)` with confidence scores, sometimes including location metadata. Because many sentences do not explicitly mark locations, the authors assume that if `locationA` occurs in sentence 1 and `locationB` in sentence 5, intervening events in sentences 1-4 occur in `locationA`; entities in those intervening events are attached to `locationA`. *(p.3-p.4)*

Description generation uses either a fine-tuned 355M GPT-2 model or TextWorld-style templates. The neural method locates the first mention of an entity, constructs a prompt from story context up to that sentence plus a direct question about the entity, and generates entity descriptions. The rule-based method uses room-intro and container-description templates with selectable terminal phrases, prefixes, suffixes, and adjectives. The authors report that direct question-answer prompts were more consistent than open-ended completion prompts. *(p.4)*

## Key Equations / Statistical Models

$$
P(x,u) = \frac{p(x,u) + p(u,x)}{2}
$$
Where `P(x,u)` is the symmetric relation probability between vertices `x` and `u`, computed by averaging directional QA-derived probabilities. *(p.3)*

$$
p(x,u) = \sum_{o \in QA\ outputs} p(o)\mathbf{1}\{u = \arg\max_v(v \cap o)\}
$$
Where `p(x,u)` sums output-token probabilities from QA answers whose best-overlap vertex match is `u`; `v cap o` denotes token overlap between vertex candidate `v` and QA output `o`. *(p.3)*

For statistical testing, graph rankings were interrelated ranked data, so the authors used Friedman's test and, where pairwise comparisons were needed, Mann-Whitney U tests. Significance was marked at `p < 0.05`. *(p.4-p.5)*

## Parameters

| Name | Symbol | Units | Default | Range | Page | Notes |
|------|--------|-------|---------|-------|------|-------|
| ALBERT-QA model | - | model | ALBERT-QA | - | 3 | Used for entity and relation extraction. |
| Description generator | - | parameters | 355M GPT-2 | - | 4 | Fine-tuned on plot summaries tailored to target genre. |
| Knowledge graph genres | - | genres | mystery, fairy-tale | 2 genres | 4 | Evaluations span mundane mystery and less everyday fairy-tale settings. |
| Story source count, fairy-tale | - | stories | 695 | - | 4 | Wikipedia-recursive crawl of story summaries. |
| Story source count, mystery | - | stories | 536 | - | 4 | Wikipedia-recursive crawl of story summaries. |
| Graph-evaluation stories | - | stories per genre | 10 | 20 total | 4 | Random subset from each genre. |
| Knowledge-graph participants | - | participants | 130 | - | 4 | MTurk graph ranking study. |
| Full-game participants | - | participants | 75 | 39 mystery, 36 fairy-tale | 5 | MTurk playable game study. |
| Full-game completion threshold | - | score fraction | 0.5 | half rooms and half entities | 5 | Players finish after exploring/examining half of possible content. |
| Significance threshold | p | probability | 0.05 | p < 0.05 | 4-5 | Used in graph and game evaluation tables. |

## Effect Sizes / Key Quantitative Results

| Outcome | Measure | Value | CI | p | Population/Context | Page |
|---------|---------|-------|----|---|--------------------|------|
| Mystery vertex count, locations | avg count | neural 7.2, rules 3.5 | - | - | Table 1 | 5 |
| Mystery vertex count, characters | avg count | neural 4.8, rules 4.1 | - | - | Table 1 | 5 |
| Mystery vertex count, objects | avg count | neural 3.2, rules 12.2 | - | - | Table 1 | 5 |
| Fairy-tale vertex count, locations | avg count | neural 4.0, rules 1.8 | - | - | Table 1 | 5 |
| Fairy-tale vertex count, characters | avg count | neural 3.3, rules 1.2 | - | - | Table 1 | 5 |
| Fairy-tale vertex count, objects | avg count | neural 4.1, rules 8.7 | - | - | Table 1 | 5 |
| Mystery graph edges | avg count | neural 10.7, rules 22.3, random 10.7 | - | - | Table 2 | 5 |
| Mystery graph degree | avg degree | neural 1.63, rules 2.15, random 1.63 | neural SD 1.77, rules SD 0.38, random SD 1.63 | - | Table 2 | 5 |
| Fairy-tale graph edges | avg count | neural 16.7, rules 12, random 16.7 | - | - | Table 2 | 5 |
| Fairy-tale graph degree | avg degree | neural 1.73, rules 1.98, random 1.73 | neural SD 2.04, rules SD 0.29, random SD 1.64 | - | Table 2 | 5 |
| Knowledge graph ranking, mystery genre resemblance | median rank | neural 2, rules 1, random 3 | - | 0.35 | Table 3 | 5 |
| Knowledge graph ranking, mystery coherence | median rank | neural 1, rules 2, random 3 | - | 0.049 | Table 3 | 5 |
| Knowledge graph ranking, fairy-tale genre resemblance | median rank | neural 1, rules 3, random 2 | - | 0.014 | Table 3 | 5 |
| Knowledge graph ranking, fairy-tale coherence | median rank | neural 1, rules 3, random 2 | - | 0.013 | Table 3 | 5 |
| Full game, mystery interestingness | participant preference % | random 45, rules 72, human 69 | - | p < 0.05 for rules/human | Table 4 | 6 |
| Full game, mystery coherence | participant preference % | random 36, rules 45, human 69 | - | p < 0.05 for random/human | Table 4 | 6 |
| Full game, mystery genre resemblance | participant preference % | random 45, rules 38, human 75 | - | p < 0.05 for human | Table 4 | 6 |
| Full game, fairy-tale interestingness | participant preference % | random 42, rules 37, human 64 | - | p < 0.05 for human | Table 4 | 6 |
| Full game, fairy-tale coherence | participant preference % | random 25, rules 25, human 45 | - | p < 0.05 for random/rules | Table 4 | 6 |
| Full game, fairy-tale genre resemblance | participant preference % | random 25, rules 37, human 69 | - | p < 0.05 for all listed | Table 4 | 6 |

## Methods & Implementation Details
- Represent the world graph with typed vertices for locations, characters, and objects; use edges for adjacency and containment. *(p.2-p.3)*
- Ask entity extraction questions that expect one answer and repeat them with prior answers masked until no-answer is most likely. *(p.3)*
- Ask relation questions conditioned on the entire story plot and a current vertex; match QA outputs to known vertices by token overlap before adding relation edges. *(p.3)*
- Use story context up to the entity's first mention and a direct question to condition neural entity-description generation. *(p.4-p.5)*
- Use TextWorld templates as a consistency-biased rule baseline, acknowledging that templates maintain graph consistency but cannot produce detailed, flavorful descriptions. *(p.4)*
- Assemble playable games in Evennia, translating generated layouts, flavor text, and rules into builder commands. *(p.5)*

## Figures of Interest
- **Figure 1 (p.2):** Example generated mystery interaction showing room description, exits, visible characters, and entity descriptions.
- **Figure 2 (p.3):** Example knowledge graph with location, character, and object vertices, including `has` and `next to` edges.
- **Figure 3 (p.3):** AskBERT pipeline from story plot to vertex extraction, relation extraction questions, ALBERT-QA, and final text-game knowledge graph.
- **Figure 4 (p.5):** Neural description generation prompt built from story plot context, target entity, and a question, producing a target entity description.

## Results Summary
AskBERT produced graphs judged more coherent than rules/random for mysteries and both more coherent and more genre-resembling for fairy tales. Rule-based graph construction sometimes looked competitive in mystery because mundane detective settings overlap heavily with everyday commonsense and OpenIE-style extraction, but fairy tales exposed the need for thematic commonsense completion. In full games, human-authored games remained strongest, but neural generation was generally preferred over rule/random approaches in fairy tales for coherence and overall genre resemblance; the rule baseline was competitive for mystery interestingness. *(p.5-p.6)*

## Limitations
- The paper focuses on text-adventure/interactive-fiction worlds, not novel-length prose generation. *(p.1-p.2)*
- Only two genres are evaluated, mystery and fairy-tale, so the genre-dependent conclusions may not generalize to science fiction, epic fantasy, romance, or literary realism. *(p.4-p.6)*
- Graph construction models only a small relation inventory: mainly location adjacency and containment of objects/characters. *(p.2-p.3)*
- Description generation is entity/room-local and does not address long-range plot causality or character development arcs. *(p.4-p.6)*
- Human-authored games still outperform generated games on many full-game metrics. *(p.6)*

## Arguments Against Prior Work
- Prior work on agents playing text games represents game state for players, while this paper targets generation of the game/world itself. *(p.2)*
- Plot-graph systems such as Scheherazade learn story event graphs but generate choose-your-own-adventure style stories rather than parser-based interactive-fiction worlds with typed commands and locations. *(p.2)*
- Location-chain approaches create narratives around mapped real-world GPS locations; this paper instead builds parser-based worlds where the player types textual commands. *(p.2)*

## Design Rationale
- The graph is a skeleton because it constrains the combinatorial space of possible generated worlds while leaving room for unique descriptions and content. *(p.1-p.2)*
- Question-answering is used for extraction because careful question phrasing can force single-answer extraction and no-answer termination without task-specific relation-extraction training. *(p.3)*
- Thematic commonsense is separated from everyday commonsense because a plausible fairy-tale world may violate mundane assumptions that work for detective fiction. *(p.1, p.5-p.6)*
- Direct question prompts are preferred over open-ended prompts for entity descriptions because they produce descriptions more faithful to already-present story information. *(p.4)*

## Testable Properties
- A generated story-world graph should type vertices at least into locations, characters, and objects before generating descriptions from it. *(p.2-p.3)*
- Relation extraction should distinguish spatial adjacency (`next to`) from containment/presence (`has`) because these relations drive different interactive affordances. *(p.2-p.3)*
- For genres whose thematic commonsense diverges from everyday commonsense, a thematic completion model should improve coherence and genre resemblance over generic rule extraction. *(p.5-p.6)*
- Direct QA-style prompts for entity descriptions should produce more source-faithful descriptions than open-ended completions. *(p.4)*
- Human evaluation of generated worlds should separately measure coherence, interestingness, and genre resemblance rather than a single quality score. *(p.4-p.6)*

## Relevance to Project
For metanovel, this paper backs a concrete "story-world fact extraction" contract: generated chapters should update a typed world graph of locations, characters, and objects, then use that graph to constrain future descriptions and avoid ungrounded world changes. It complements FACTTRACK's temporal atomic facts and BookWorld's worldview extraction: FACTTRACK tracks contradiction over time, BookWorld extracts rich source-world settings for simulation, and Ammanabrolu et al. show a lightweight, implementable KG extraction/completion pattern where thematic commonsense is explicitly separate from everyday commonsense.

## Open Questions
- [ ] How should the relation inventory expand for novels: ownership, kinship, allegiance, social role, affordance, geography, legal/political status, and magical/scientific constraints?
- [ ] Can a modern LLM replace AskBERT while preserving the no-answer termination discipline and explicit confidence scores?
- [ ] How should a novel generator reconcile graph facts extracted from draft prose with the intended outline and canon ledger?
- [ ] What human evaluation setup best maps interactive-world coherence metrics to long-form novel continuity?

## Related Work Worth Reading
- Ammanabrolu and Riedl 2019a/2019b on KG-constrained RL for text games.
- Li et al. 2012 Scheherazade for crowdsourced plot graphs.
- Urbanek et al. 2019 Light for grounded fantasy text-adventure dialogue.
- Cote et al. 2018 TextWorld for text-game generation templates and environments.
- Ribeiro et al. 2019 on QA consistency, used as rationale for question phrasing.
