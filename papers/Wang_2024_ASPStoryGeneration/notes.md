# Guiding and Diversifying LLM-Based Story Generation via Answer Set Programming

**Authors:** Phoebe J. Wang, Max Kreminski
**Year:** 2024
**Venue:** Wordplay Workshop @ ACL 2024
**DOI/URL:** https://arxiv.org/abs/2406.00554
**Code:** https://github.com/mkremins/spleenwort

## One-Sentence Summary

This paper provides a lightweight neurosymbolic architecture for diversifying LLM story output by using answer set programming (ASP) to pre-generate a large pool of structurally valid story outlines (401,990 outlines from ~15 constraints), then randomly selecting one to guide paragraph-by-paragraph LLM generation.

## Problem Addressed

LLM-generated stories tend toward semantic and syntactic homogeneity -- given the same premise, an LLM produces stories that are too similar to each other. Traditional symbolic planners can produce diverse outlines but require laborious hand-engineering of fine-grained character actions and preconditions, making them rigid and narrow in scope.

## Key Contributions

- A two-phase plan-and-write architecture where the "plan" phase uses ASP to enumerate all valid story outlines from a compact set of narrative functions and constraints, rather than using an LLM or a fine-grained planner
- Demonstration that ASP-based outline guidance consistently reduces semantic homogeneity of generated stories across six different premises, measured via sentence embedding similarity
- A dramatically more compact specification than traditional narrative planning: 9 narrative functions + 15 constraints (each 1-3 lines of ASP) produce 401,990 distinct outlines
- Open-source implementation (spleenwort) using the clingo ASP solver

## Methodology

### Phase 1: Plan (Outline Pre-Generation with ASP)

The system uses answer set programming to define a design space of valid story outlines:

1. **Timeline**: Divide story into K scenes (default K=7)
2. **Narrative functions**: Define atomic storytelling goals (intro_char, add_conflict, add_twist, etc.)
3. **Function parameters**: Add diversity to functions (e.g., personality types for character intros, obstacle types)
4. **Constraints**: Rule out invalid combinations (e.g., no same function twice in a row, no conflict before 2 characters introduced)
5. **Solve**: Use clingo to enumerate ALL valid outlines (stable models)
6. **Store**: Save all outlines to file for later random selection

### Phase 2: Write (Story Generation with LLM)

1. Take user premise (short text string, e.g., "cat pirate")
2. Randomly select one outline from the pre-generated pool
3. Map each narrative function to a detailed human-authored writing instruction via dictionary lookup
4. Generate story paragraph-by-paragraph with gpt-3.5-turbo:
   - First paragraph: "You're writing a story about: {premise}. Write the first paragraph of the story. In this paragraph, {instruction}."
   - Subsequent: "Write the next paragraph of the story. Remember the story is about: {premise}. In this paragraph, {instruction}."
5. Each paragraph appended to conversation history for context

## Key Equations

No formal equations. The core formalism is ASP code.

### ASP Specification Elements

Timeline definition:
```
#const num_scenes = 7.
scene(1..num_scenes).
```

One function per scene (choice rule):
```
{ scene_performs_func(S,F) : function(F) } = 1 :- scene(S).
```

Narrative function set:
```
function(intro_char; intro_rival_char; add_conflict; add_bonding;
         add_obstacle_towards_major_goal; add_obstacle; add_breakthrough;
         add_twist; level_up_obstacle).
```

No-repeat constraint (no same function in consecutive scenes):
```
:- scene_performs_func(S1,F), scene_performs_func(S2,F), S2 = S1 + 1.
```

Prerequisite constraint (conflict requires 2+ characters introduced):
```
:- scene_performs_func(S2,add_conflict),
   0 { scene_performs_func(S1,intro_char) : scene(S1), S1 < S2 } 1.
```

### Homogeneity Score Calculation

1. Embed each story paragraph with all-MiniLM-L6-v2
2. Compute central embedding (average of all embeddings in set)
3. Compute cosine similarity between each embedding and central embedding
4. Average similarities = homogeneity score (0 = maximally diverse, 1 = identical)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of scenes | num_scenes | count | 7 | any positive int | Found to be long enough for interesting narrative |
| Number of narrative functions | - | count | 9 | extensible | Minimal set for testing |
| Number of constraints | - | count | 15 | extensible | Each 1-3 lines of ASP |
| Total valid outlines | - | count | 401,990 | depends on functions/constraints | Pre-generated and saved to file |
| Stories per evaluation set | - | count | 10 | - | Per premise per approach |
| Number of premise prompts tested | - | count | 6 | - | "cat pirate", "Cold Emu War", "tower of eyeballs", "dwarven courtroom drama", "noir restaurant duel", "starships shaped like organs" |
| Embedding model | - | - | all-MiniLM-L6-v2 | - | SentenceTransformers library |
| LLM | - | - | gpt-3.5-turbo | - | Via OpenAI API |

## Implementation Details

- **ASP solver**: clingo library (Potassco)
- **Outline pre-generation**: Run solver once, save all 401,990 outlines to file. Selection is random at generation time.
- **Function-to-instruction mapping**: Hand-authored dictionary. Each narrative function maps to a detailed writing instruction paragraph (example given for `introduce_character:sunny` -- a ~100-word instruction about introducing an optimistic, brave character organically).
- **Paragraph generation**: Sequential, each paragraph appended to conversation history. System prompt instructs LLM to act as fiction writer.
- **Baseline**: Identical pipeline but paragraph prompts omit the narrative function instruction, relying solely on premise.
- **Each scene = 1 paragraph** in current implementation (but could be other spans of text, comic panels, video clips, etc.)

### Edge Cases / Design Decisions

- Constraints are intentionally minimal: only prevent problems the LLM cannot "write around"
- Function parameters (personality, obstacle type) introduced specifically when LLM tends to always satisfy a function the same way
- The ontology of narrative functions is explicitly NOT treated as canonical -- meant to be revised or extended

## Figures of Interest

- **Fig 1 (page 3):** Pipeline diagram showing narrative functions + constraints fed to ASP solver producing all possible outlines
- **Fig 2 (page 5):** Full pipeline: premise + randomly selected outline -> translate functions to instructions -> sequential LLM paragraph generation
- **Fig 3 (page 5):** Six subplots showing paragraph-by-paragraph homogeneity scores for guided (blue) vs unguided (red) across six premises. Guided consistently lower (more diverse).

## Results Summary

- ASP-guided stories are consistently more semantically diverse than unguided stories across all six premises and nearly all paragraph positions
- Some premises benefit more than others: "Cold Emu War" shows large diversity improvement; "cat pirate" shows least improvement (possibly because LLM has stronger priors for cat pirate stories from pretraining data)
- Earlier paragraphs tend to be slightly more homogenous than later ones regardless of guidance (minor differences compound over paragraphs)
- Homogeneity scores for guided stories are generally 0.6-0.8 range vs 0.7-0.95 for unguided

## Limitations

- **No human evaluation**: Only embedding-based diversity measured; no assessment of story quality, coherence, or reader experience
- **Embedding limitations**: all-MiniLM-L6-v2 over-prioritizes nouns vs other sentence aspects (Nikolaev and Pado, 2023)
- **Closed LLM**: Used gpt-3.5-turbo (closed-source), limiting replicability
- **Controllability trade-off**: ASP adds constrained randomness which improves diversity but actually *reduces* user intent contribution -- "dearth of the author" effect (Kreminski, 2024)
- **Narrative function ontology is ad-hoc**: Not grounded in narrative theory; authors acknowledge it needs revision
- **No quality evaluation**: Authors believe guided stories are "at least no worse" but haven't verified

## Testable Properties

- **Outline validity**: Every outline generated by the ASP solver must satisfy all defined constraints (no consecutive duplicate functions, character introduction prerequisites, etc.)
- **Outline count**: For the given 9 functions + 15 constraints + 7 scenes, solver should produce exactly 401,990 outlines
- **Diversity improvement**: Homogeneity score of guided story sets should be <= homogeneity score of unguided story sets for same premise (observed across all 6 tested premises)
- **One function per scene**: Every generated outline must assign exactly one narrative function to each of 7 scenes
- **Homogeneity score bounds**: Score must be in [0, 1] with 1 = identical texts

## Relevance to Project

This paper is directly relevant to the metanovel project's narrative planning architecture. The key insight is that you do not need a complex narrative planner to get structural diversity -- a lightweight ASP specification of storytelling *goals* (not fine-grained actions) combined with an LLM for text realization provides both diversity and open-domain capability. The approach could be adapted for chapter-level planning in long-form generation: define narrative functions at the chapter level (introduce subplot, escalate tension, resolve arc, etc.), use ASP to enumerate valid chapter sequences, and let the LLM expand each chapter. The constraint-based design space approach also naturally supports user preferences (enable/disable constraints to shape the story space).

## Open Questions

- [ ] How does this scale to longer narratives (e.g., 20+ chapters)? Does the outline pool become unmanageably large or collapse to too few options?
- [ ] What happens with more sophisticated narrative function ontologies grounded in actual narrative theory (e.g., Propp's functions, Campbell's hero's journey)?
- [ ] Does the diversity benefit hold with stronger LLMs (GPT-4, Claude) that may have better built-in diversity?
- [ ] Can the function-to-instruction dictionary be generated by an LLM instead of hand-authored?
- [ ] How to handle the controllability trade-off -- user-facing constraint interfaces?
- [ ] Would hierarchical ASP (act-level then scene-level) improve coherence for longer stories?

## Related Work Worth Reading

- Kelly et al. (2023) - "There and back again: extracting formal domains for controllable neurosymbolic story authoring" - Uses LLM to generate narrative planning domains from natural language
- Suh et al. (2024) - "Luminate" - LLM-based design space exploration for diverse story generation (no constraints though)
- Bradley et al. (2024) - "Quality-diversity through AI feedback (QDAIF)" - Quality-diversity optimization for LLM outputs
- Dabral and Martens (2020) - "Generating explorable narrative spaces with ASP" - Prior ASP story generation (more complex, action-level)
- Anderson et al. (2024) - "Homogenization effects of LLMs on human creative ideation" - Quantifies the diversity problem this paper addresses

## Collection Cross-References

### Already in Collection
- **Wang_2024_DOME** - Different Wang et al. 2024; DOME uses dynamic hierarchical outlining. This ASP paper provides a complementary approach: symbolic outline generation vs DOME's LLM-based dynamic outlining
- **Huot_2025_AgentsRoomNarrativeGeneration** - Agents' Room decomposes narrative into specialized agents. ASP could be used to generate the high-level plot structure that Agents' Room's orchestrator coordinates
- **Wang_2023_EIPEText** - EIPE-text extracts plan structures from corpora; this ASP paper hand-engineers them. Different approaches to the same plan-then-write paradigm
- **Bae_2024_CollectiveCritics** - CritiCS iteratively refines plans; ASP pre-generates the entire plan space. These are complementary -- ASP for initial diversity, critics for quality refinement
- **Yang_2024_StoryEvaluationSurvey** - The homogeneity metric used here (embedding similarity) is one of many evaluation approaches surveyed; the survey's discussion of diversity metrics is relevant

### Now in Collection (previously listed as leads)
- [[Yao_2019_PlanAndWrite]] — seminal plan-and-write approach; ASP-based outline generation is a symbolic alternative to Yao's neural planning
- [[Riedl_2010_NarrativePlanning]] — foundational narrative planning with IPOCL; formal planning tradition that ASP story generation extends with symbolic methods

### New Leads (Not Yet in Collection)
- Fan et al. (2018) - "Hierarchical neural story generation" - Foundational plan-and-write paper
- Suh et al. (2024) - "Luminate" - LLM-based design space exploration, complementary diversity approach
- Kreminski (2024) - "The dearth of the author in AI-supported writing" - Controllability/authorship concerns

### Supersedes or Recontextualizes
- None. This paper occupies a distinct niche (ASP-based lightweight symbolic guidance) that complements rather than supersedes existing papers in the collection.
