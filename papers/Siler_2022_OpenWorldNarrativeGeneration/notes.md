# Open-World Narrative Generation to Answer Players' Questions

**Authors:** Cory Siler
**Year:** 2022
**Venue:** Proceedings of the Eighteenth AAAI Conference on Artificial Intelligence and Interactive Digital Entertainment (AIIDE 2022), pp. 307-310
**DOI/URL:** https://doi.org/10.1609/aiide.v18i1.21981

## One-Sentence Summary
Proposes using question-answering as a coherence mechanism for open-world narrative generation, where an experience manager models the player's beliefs, infers their implicit questions, and generates story-world content that answers those questions while tolerating contrivance in details the player won't notice.

## Problem Addressed
Planning-based narrative generation produces logically sound stories but requires domain authors to fully predefine all objects, initial states, and character goals; relaxing these constraints to allow arbitrary world extensions improves variety but risks jarringly contrived plots. The paper asks: how can a system generate open-world narrative content that feels coherent to the audience without fully constraining the story world in advance?

## Key Contributions
- **Question-answering as anti-contrivance mechanism**: The core proposal — model what the player/reader is wondering about, answer those questions coherently, and accept contrivance in details they'll overlook
- **Plausibility over possibility**: Distinguishes between logically-possible worlds (traditional) and plausible worlds (nonmonotonic reasoning where the set of considered worlds can grow as well as shrink based on new information)
- **Two-layer knowledge representation**: Immutable commitments (what the player has directly observed) vs. plausible worlds (what the player might imagine exists beyond their observations)
- **Sabre narrative planner**: Co-developed system supporting nested character beliefs to arbitrary depth, with forward-chaining state-space planning that validates character intentionality
- **Solution density analysis**: Prior work analyzing the intersection of goal-achieving plans and character-constraint-satisfying plans as a tool for choosing narrative planning architectures

## Methodology
This is a doctoral consortium abstract (proposal paper), not an empirical study. It outlines:
1. A three-phase loop: **Model** (story world + player beliefs) -> **Infer** (player's implicit questions) -> **Answer** (generate content responding to those questions)
2. Builds on prior work with the Sabre planner (Ware and Siler 2021), which handles nested character beliefs but is too slow for real-time interactive use
3. Draws on QUEST cognitive model (Graesser et al. 1992) for question-answering about stories, and Ram (1991)'s knowledge goals concept

## Key Equations
None (proposal paper).

## Parameters
None (proposal paper).

## Implementation Details
- **Sabre planner** (prior work): Forward-chaining state-space narrative planner. Characters have beliefs about other characters' beliefs, nested to arbitrary depth. Each character action must be a nonredundant part of a hypothetical plan starting from the character's believed state and achieving one of their goals. Fast enough for offline story graph generation but not real-time interactive use.
- **Two-layer knowledge model** (proposed):
  - Layer 1: Immutable commitments — observations given directly to the player, which all future story extensions must respect
  - Layer 2: Plausible worlds — what the player might imagine exists based on prior knowledge and genre conventions; uses nonmonotonic reasoning (set can grow or shrink)
- **Inference mechanism** (proposed): Determine player's knowledge goals from action histories and other goals; use narrative event salience to identify likely foci of player questions
- **Answer generation** (proposed): Generate story content that answers inferred questions; answers may need to be shown indirectly (e.g., revealing enough of a character's plan that the player can infer goals, rather than directly stating them)
- **Key challenge**: Avoiding "writing into a corner" — after answering a chain of questions, the experience manager may find the story has drifted far from authorial goals

## Figures of Interest
None (text-only proposal).

## Results Summary
No experimental results (doctoral consortium proposal). Prior empirical findings referenced:
- Sabre's nested-belief model produces stories that agree with human readers' expectations more than shallow-belief or no-belief models (Shirvani, Ware, and Farrell 2017)
- Psychology literature shows humans don't consistently use theory-of-mind to full capacity (Keysar, Lin, and Barr 2003), suggesting that deeply nested belief validation may be wasted effort from the player's perspective

## Limitations
- **No implementation or evaluation** — this is a proposal, not a completed system
- **Interactive narrative focus** — designed for game-like contexts with player agency, not passive reading
- **Symbolic reasoning only** — explicitly contrasts with neural approaches (e.g., Castricato et al. 2021), proposing formal representations for game interfaces rather than natural language text
- **Sabre performance** — the underlying planner is too slow for real-time use, limiting practical applicability

## Testable Properties
- **Plausibility constraint**: Any generated story extension must be logically consistent with immutable commitments (player observations)
- **Question coverage**: Generated content should address inferred player questions — measurable as proportion of questions answered
- **Contrivance tolerance**: Contrivance in unquestioned details should not reduce perceived story quality (testable via ablation — add/remove justification for unquestioned elements and measure impact on reader satisfaction)
- **Belief nesting depth**: Beyond some depth, additional nesting of character beliefs should not improve human reader satisfaction (diminishing returns from Keysar et al. 2003)

## Relevance to Project
**Moderate-High relevance, primarily conceptual.** The core insight — that coherence effort should be allocated based on what the reader is likely to wonder about, not uniformly across all story details — is directly applicable to novel generation. In a multi-agent story generation system:

1. **Selective consistency checking**: Rather than enforcing perfect logical consistency everywhere (expensive), prioritize consistency in details that are salient to the reader. This maps to the SCORE/FACTTRACK consistency-checking approaches but adds a salience filter.
2. **Reader model as generation guide**: The idea of modeling what a reader will question vs. take for granted could inform which parts of an outline need deep elaboration vs. can be sketched lightly.
3. **Plausible worlds over possible worlds**: For maintaining story world state, nonmonotonic reasoning (where beliefs can be revised, not just narrowed) better matches how readers actually process fiction — they update expectations based on genre conventions and new information.
4. **Contrivance budget**: The explicit acknowledgment that some contrivance is acceptable (and even expected) in fiction provides a useful framing for story generation systems that might over-constrain themselves pursuing logical perfection.

The symbolic/planning approach is less directly applicable than the LLM-based methods in most of the collection, but the theoretical framework for deciding *where* to invest coherence effort is valuable.

## Open Questions
- [ ] How would the "implicit question inference" mechanism work in a non-interactive (passive reading) context? Could it be adapted using a reader model that predicts what a reader would wonder at each story point?
- [ ] What is the practical relationship between narrative event salience and contrivance tolerance? Are highly salient events the only ones that need justification?
- [ ] How does this framework interact with genre expectations? (The paper mentions rationalist fiction as demanding zero contrivance, but most genres have different tolerance levels)

## Related Work Worth Reading
- **Castricato et al. 2021** — "Tell me a story like I'm five: story generation via question answering" — neural QA-based story generation, the closest related system
- **Klassen, Levesque, and McIlraith 2017** — "Towards representing what readers of fiction believe" — literary logic / plausibility modeling for fiction
- **Ram 1991** — "A theory of questions and question asking" — knowledge goals framework
- **Ryan 2009** — "Cheap plot tricks, plot holes, and narrative design" — analysis of contrivance and audience tolerance
- **Ware and Siler 2021** — "Sabre: a narrative planner supporting intention and deep theory of mind" — the planner underlying this work

## Collection Cross-References

### Already in Collection
- (none — the cited papers are primarily from the symbolic planning / interactive narrative tradition, which is underrepresented in this collection)

### New Leads (Not Yet in Collection)
- Castricato et al. (2021) — "Tell me a story like I'm five: story generation via question answering" — neural QA-based iterative story building, closest system to this proposal
- Ryan (2009) — "Cheap plot tricks, plot holes, and narrative design" — theoretical framework for contrivance tolerance in narrative
- Klassen, Levesque, and McIlraith (2017) — "Towards representing what readers of fiction believe" — literary logic / nonmonotonic plausibility reasoning for fiction

### Cited By (in Collection)
- **Wang_2024_ASPStoryGeneration** — cites Siler 2022 directly; both address symbolic planning for narrative generation
- **Wang_2024_StoryVerse** — cites Ware and Siler 2021 (Sabre planner); shares the concern of mediating between authorial intent and emergent narrative behavior

### Conceptual Links (not citation-based)
**Consistency checking and where to invest effort:**
- **Lyu_2024_FACTTRACK** — FACTTRACK uniformly checks all facts for contradictions; Siler's framework suggests this effort should be weighted by reader salience (some contradictions matter more than others). The combination — FACTTRACK for detection, salience weighting for prioritization — is a natural synthesis.
- **Yi_2025_SCORE** — SCORE tracks item states across episodes for consistency; Siler's "contrivance budget" concept suggests tracked items could be prioritized by narrative salience rather than treated uniformly.
- **Ahuja_2025_FlawedFictions** — empirically demonstrates that LLMs and humans both fail to detect plot holes in longer stories, providing indirect evidence for Siler's claim that audiences overlook many inconsistencies and only question salient ones.

**Character belief modeling:**
- **Park_2023_GenerativeAgents** — generative agents maintain belief models, memory, and theory-of-mind through reflection; Siler proposes nested character beliefs (via Sabre) but argues that modeling beyond what the audience notices is wasted effort. Park's agents model deep beliefs for emergent behavior; Siler would ask whether all that depth is perceptible.
- **Han_2024_IBSEN** — IBSEN's director-actor framework with player interaction shares Siler's concern about balancing authorial control with responsive generation, though IBSEN uses objective-driven control rather than question-answering.

**QA-based evaluation and generation:**
- **Wang_2023_EIPEText** — uses QA-based evaluation to iteratively refine narrative plans; Siler proposes QA as a generation mechanism. Both treat question-answering as a coherence signal for narrative quality.
