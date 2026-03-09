# Implementation Notes: Gervas 2013 — Propp's Morphology as a Grammar for Generation

## Core Contribution

Implements Propp's morphology of the Russian folk tale as a formal computational story generation system using unification, treating the sequence of character functions as a rigid plot driver and story actions as operators with preconditions and postconditions on world state.

## Key Concepts

### Three-Stage Architecture

The system decomposes story generation into three sequential modules:

1. **Plot Driver Generator** — generates a valid sequence of Propp's character functions (the high-level plot skeleton)
2. **Fabula Generator** — instantiates each character function as specific story actions with preconditions/postconditions, building up world state incrementally
3. **Flow Generator** — given a fully-instantiated fabula, produces a final ordered sequence of all predicates (the "flow") for rendering

### Representation

- **Character functions**: Labels for types of acts (e.g., villainy, liquidation, pursuit, rescue) — Propp identified 31
- **Story actions**: Specific instantiations of character functions, represented as predicates with free variables over characters/objects
  - Each story action has: **preconditions** (predicates that must hold in current state), **action** (the event), **postconditions** (predicates added to state)
- **State (fabula)**: A set of predicates describing facts that hold in the world at a given point
- **Flow**: An ordered sequence of all predicates in the fabula, each appearing only once, grouped by the state in which they were first introduced

### Table 1: Example Story Actions

| Character Function | villainy | liquidation |
|---|---|---|
| Preconditions | married H Y, hero H, villain X | married H W, sundered H W, hero H |
| Action | makes_disappear X Y | resume_marriage H W |
| Postconditions | victim Y, sundered H Y | — |

### Unification as Core Mechanism

- Story action preconditions are **unified** with the current fabula state
- If preconditions unify: the action is valid; free variables in the action get bound to specific characters/entities from the context
- If preconditions don't unify: an alternative action is tried
- Variable binding propagates through the rest of the story action, ensuring **referential coherence** (e.g., the person kidnapped at the start is the one freed at the end)
- **Accommodation**: When strict unification is too restrictive, a relaxed version allows partial matching — the more preconditions that match, the better the fit

### Plot Driver Generators (Three Variants)

| Variant | Conformance Score (avg over 100 runs) |
|---|---|
| Random (random character functions) | 59.2 |
| Sequence (follows Propp's canonical order) | 100 |
| Grammar (CFG extracted from Propp's schemes) | 83.48 |

- The grammar is built from Propp's Appendix III schemes — subgroupings of character functions that recur frequently
- Grammar approach scores below Sequence because it captures real variation patterns from actual tales, which include exceptions to strict ordering

### Table 2: The Grammar (Key Productions)

```
FOLKTALE = COMPLICATION DONOR COURSE_OF_ACTION CLOSURE
COMPLICATION = TRIGGER | TRIGGER MEDIATION | TRIGGER MEDIATION ↑ | TRIGGER M MEDIATION
TRIGGER = A | a
MEDIATION = C | B C
DONOR = F | F G | D E | D E F | D E F G | D E G F
COURSE_OF_ACTION = TASK | ↓ PURSUIT | K ↓ PURSUIT | ↓ PURSUIT o | o DONOR K T PURSUIT | CONFRONTATION K ↓ | CONFRONTATION K ↓ PURSUIT | K ↓ | CONFRONTATION | CONFRONTATION K
PURSUIT = Pr Rs | Pr DONOR Rs
CONFRONTATION = H I | I
TASK = M N
CLOSURE = W | Q W | Q Ex U W | T W | X U W ↓ X
```

(Letters are Propp's abbreviations for his 31 character functions)

### Fabula Generator Evaluation Metrics

- **FL**: Flow length (total predicates)
- **%MLRC**: Maximum length of referential chain (longest sequence of predicates involving the same character), as % of flow length
- **%mLRC**: Minimum length of referential chain
- **%avLRC**: Average length of referential chain

| Generator | FL | %MLRC | %mLRC | %avLRC |
|---|---|---|---|---|
| Pure Random (PR) | 35.52 | 11.98 | 2.6 | 4.39 |
| Unification + Accommodation (UA) | 37.38 | 47.58 | 2.57 | 7.64 |

Unification dramatically improves character continuity (%MLRC from 12% to 48%).

### Dramatis Personae (Propp's Roles)

- **hero** — sets out on journey
- **villain** — opposes the hero
- **donor** — provides magical agent
- **helper** — magical agent that assists hero
- **dispatcher** — sends hero on mission
- **false hero** — usurps hero's role
- **princess** — linked loosely to character functions

Roles are assigned to characters via predicates in story actions; the sphere of action predicates link each story action to which narrative role participates.

### Knowledge Engineering

- 280 story actions were manually engineered corresponding to 24 of Propp's character functions (from Appendix III schemes)
- Functions of the preparatory section were excluded
- Knowledge engineering was the dominant effort — Java code was simple, but crafting the story action resources from Propp's descriptions was laborious
- All resources are stored as plain text files, making the system **modular and declarative** — swapping in a different grammar, different story actions, or different character sets is possible without changing code

## Limitations

- No linguistic rendering — output is predicate-level, not natural language
- Long-range dependencies between character functions (e.g., villain and false hero should be punished) are not fully captured by the plot driver; the unification mechanism handles some but not all
- Heavy knowledge engineering requirement for each new domain
- Single-move tales only (Propp's "moves" = narrative threads; multi-move/multi-villain stories left to future work)
- Trebling (repeating events three times) not yet implemented

## Relevance to Story Generation Systems

**Directly applicable patterns:**
- The precondition/postcondition formalism for story actions is the same pattern used by FACTTRACK (Lyu 2024) and STORY2GAME (Zhou 2025) — this is an early, pure implementation
- The grammar-based plot driver is a predecessor to the ASP-based approach in Wang_2024_ASPStoryGeneration — both use symbolic methods to generate structurally diverse plot skeletons
- The unification mechanism for ensuring referential coherence across a story is a formal version of what modern systems do with entity tracking (SCORE, DOME)
- The modular architecture (plot skeleton -> action instantiation -> rendering) maps directly to the plan-then-write paradigm (Yao 2019, DOC, DOME)

**As a configurable component:**
- The grammar could be swapped for different narrative theories (Campbell's monomyth, three-act structure, genre patterns from Lima 2024)
- The story action library could be generated by LLMs rather than hand-engineered
- The unification-based coherence mechanism could serve as a symbolic consistency checker alongside LLM generation

## Collection Cross-References

### Already in Collection
- [[Gervas_2025_ProppianMorphologyNarrativeStructures]] — same author's later work extending Proppian morphology to broader narrative structures
- [[Riedl_2010_NarrativePlanning]] — cited; IPOCL planning system representing a different formal approach to narrative generation (plan-based vs grammar-based)
- [[Wang_2024_ASPStoryGeneration]] — ASP-based story outline generation is a modern successor to this grammar-based approach, both using symbolic methods for structural diversity
- [[Meehan_1977_TALESPIN]] — foundational story generation system in the same tradition

### New Leads (Not Yet in Collection)
- Lang (1997) — *A Formal Model for Simple Narratives* — Joseph system, related formal story grammar approach
- Turner (1993) — MINSTREL — case-based reasoning story generation, classic AI system
- Bringsjord and Ferrucci (1999) — BRUTUS — story grammar-based generation producing high quality stories
- Lakoff (1972) — "Structural complexity in fairy tales" — alternative structural analysis

### Cited By (in Collection)
- [[Akimoto_2012_NarratologicalNarrativeDiscourse]] — references Gervas's Propp formalization work
- [[Damiano_2022_NarrativeStructureSurvey]] — surveys this as computational narrative structure approach
- [[Liu_2026_NarrativeTheoryLLMSurvey]] — references in survey of narrative theory applications
- [[Piper_2021_NarrativeTheoryComputational]] — cites as example of computational narratology

### Conceptual Links (not citation-based)
- [[Barthes_1966_StructuralAnalysisNarratives]] — Barthes's structural analysis of narratives provides the broader structuralist framework that Propp's morphology exemplifies; Gervas computationally implements one branch of this tradition
- [[Lima_2024_MultigenreStoryComposition]] — Lima's genre-specific narrative patterns (comedy, tragedy, romance, etc.) are structurally analogous to Gervas's Proppian grammar — both provide stage-sequence templates that could be swapped as the structural backbone
- [[Lyu_2024_FACTTRACK]] — FACTTRACK's pre-fact/post-fact decomposition is functionally the same precondition/postcondition formalism Gervas uses for story actions
- [[Zhou_2025_STORY2GAME]] — STORY2GAME's precondition/effect formalism for grounding story events in executable game state is a direct descendant of this same pattern
