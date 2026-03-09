# Adapting Proppian Morphology for Generating Narrative Structures

**Authors:** Pablo Gervas
**Year:** 2025
**Venue:** ICCC 2025 (16th International Conference on Computational Creativity)
**DOI/URL:** https://computationalcreativity.net/iccc25/wp-content/uploads/papers/iccc25-gervas2025adapting.pdf
**Code:** None provided

## One-Sentence Summary

This paper extends Propp's Morphology of the Folk Tale into a computational framework (ProppOSER) that represents narrative structure as role combos (plot elements with character function assignments), introduces dependency tracking between character functions across moves, and generates complete folk tale narratives by interleaving character function sequences from multiple moves with fabula-to-discourse reordering.

## Problem Addressed

Propp's Morphology provides a canonical sequence of 31 character functions for Russian folk tales, but direct computational use is limited because: (1) each "move" in a tale involves specific characters in specific roles, and the same character can play different roles across moves; (2) dependencies exist between character functions across different moves (e.g., a character inactivated in one move cannot act in another until reactivated); (3) generating a complete narrative requires going beyond just selecting functions -- it requires assigning characters to roles, tracking cross-move dependencies, and converting from fabula (chronological) to discourse (narrated) order.

## Key Contributions

- **Role combo data structure**: A plot element paired with a character function that explicitly includes a set of roles and the characters assigned to them, enabling tracking of who does what across the entire narrative
- **Multi-move construction**: A procedure for building multi-move tales by combining the character function sequences of different moves, selecting shared characters via "attraction" (same character in related roles across moves) or "repulsion" (different characters for the same role)
- **Cross-move dependency tracking**: Identification of three types of ordering constraints: (1) character functions that should appear together in the tale, (2) character functions intended for larger story segments, (3) character functions that inactivate a character
- **Fabula-to-discourse conversion**: Baseline events interleaved with events from different moves using a greedy algorithm, with support for embedded stories (characters telling stories to other characters)

## Methodology

### Core Data Structures

**Plot element**: A data structure with a character function and a set of roles needed to enact it.

**Role combo**: A plot element plus the assignment of specific characters to each role. Example:
```
ABSENTATION = {
  character: CharacterXAbsentation,
  roles: {
    absentee: CharacterXAbsentation.MagicalAgent
  }
}
```

**Axes of interest** (Table 1 in paper): Each role combo defines which characters fill roles like:
- hero, villain, victim, authority figure, dispatcher, donor, false hero

### The Canonical Sequence

Propp's 31 character functions form the backbone. The paper preserves the canonical ordering but notes that:
- Not all functions appear in every tale
- A tale analyzed by Propp has "more than one such sequence" (moves)
- Each move involves a complication (villainy or lack) that is eventually resolved

### Multi-Move Construction

1. **Single move**: Pick character functions from canonical sequence, assign characters to roles via role combos
2. **Multi-move via attraction**: Characters that play one role in one move play a different role in another (e.g., hero in move 1 becomes victim in move 2)
3. **Multi-move via repulsion**: Same role in different moves filled by different characters

**Table 2** provides pairs of character functions considered for:
- (a) **Attracted pairs**: Functions where sharing characters across moves creates interesting connections (e.g., Character/Absentation paired with PersonalObligation, Character/Absentation paired with Transference)
- (b) **Repulsed pairs**: Functions where different characters should fill the same role across moves

### Character Fusion Across Moves

When combining moves, characters from different moves can be fused:
- Heroes of two moves may be merged (single hero, multiple storylines)
- Or kept separate (multiple heroes, each with own arc)
- Combinations of supporting cast (villain, victim, magical agent, etc.) can be shared or distinct

### Cross-Move Dependencies (Table 3)

Three types of character functions that create inter-move constraints:

| Function | Type | Effect |
|----------|------|--------|
| Deceit | Reactivation | Villain reactivated |
| Reconnaissance | Reactivation | Villain reactivated |
| Donor | Reactivation | - |
| Rescue | Reactivation | - |

Key insight: Some character functions (like being captured) **inactivate** a character. That character's actions in another move cannot be inserted while they are inactive. This creates ordering constraints that must be respected when interleaving moves.

### Fabula-to-Discourse Ordering

The paper uses a greedy algorithm:
1. Start with baseline events from all moves
2. At each point, select the next event from the canonical sequence
3. Interleave events from different moves respecting:
   - Character activity constraints (can't act while inactivated)
   - Dependency ordering between attracted character functions
   - The canonical sequence within each move

### Low-Level Story Generation

The computational steps for building a tale:
1. Choose "of these functions for which he omits, or conversely, which he uses" (p. 112 of Propp)
2. Choose "of the means (forms) through which a function is realized" (p. 112) -- corresponds to selecting character functions with specific parameters
3. Select character functions defined at a very abstract level (villainy = instantiations of a specific type)
4. Assign characters to roles with specific villainry-related attributes
5. Combine with corresponding realization choices (rescue, donor, etc.)
6. Fill text templates for each function

### ProppOSER Framework

The full system (Propp Order Sanction Entrusted Rewriter):
- Explores how the complete set of concepts proposed by Propp might be used to generate complex stories
- Constructs instances of Propp's plot element data structures by compiling a set of Acts that match a given configuration
- Each Act corresponds to a narrative function
- Acts share common role combos, creating inter-Act dependencies
- The interweaving is done by following the canonical sequence, at each point selecting the plot element from the compiled Acts that appears next

### Generated Example (Table 4)

The paper presents a generated fairy tale example with labeled paragraphs showing:
- **(move-0)** An apothecary tries to discover from a seamstress where valuables are hidden
- **(move-1)** Katuma attempts to deceive the apothecary; apothecary is taken in by deception
- Peter always wanted diamond; Peter recovers the apothecary who had been eaten by Katuma
- Peter acquires diamond; Peter fights with Katuma; Peter achieves victory over Katuma
- **(move-0)** The seamstress is captured by the apothecary
- A duchess discovers the seamstress is captured; Petter calls to assist Katuma
- Katuma decides to react to the seamstress; seamstress is captured by the apothecary
- Katuma erases the seamstress from the apothecary; Katuma fights the apothecary
- Katuma achieves victory over the apothecary; Katuma is rewarded

This demonstrates multi-move interleaving with character reuse across moves.

## Key Equations

No formal equations. The core formalism is structural (data structures and algorithms for combining Proppian functions).

## Experimental Results

No quantitative evaluation. The paper is a system description with a generated example. The author notes this is work in progress toward a template-based story generator.

## Limitations

- No quantitative evaluation or human study
- Limited to Russian folk tale structure (Propp's 31 functions)
- Text generation uses template filling, not LLM generation
- The attraction/repulsion tables are manually constructed
- Generated example shows basic but somewhat stilted prose
- Cross-move dependency tracking described but not fully formalized

## Relevance to Metanovel Project

**Medium-High relevance.** The paper provides:

1. **Formal dependency tracking between plot elements**: The cross-move dependency mechanism (character inactivation, reactivation, attraction/repulsion) is directly applicable to any outline planning system that needs to track which characters are available/active at each story point

2. **Role combo as a reusable abstraction**: The idea of pairing each plot event with its required character roles and assignments is a clean data structure pattern for story planning -- every event needs specific actors in specific roles, and making this explicit enables consistency checking

3. **Multi-plot interleaving algorithm**: The greedy algorithm for interleaving events from multiple plot threads while respecting character availability constraints is a concrete, implementable pattern for managing parallel storylines

4. **Propp-as-grammar for structural diversity**: Similar to Wang_2024_ASPStoryGeneration's use of ASP for outline diversity, this provides another formal mechanism for generating structurally valid story skeletons, but with richer character-role tracking

5. **Fabula vs discourse distinction**: The explicit separation of chronological event order from narrative presentation order is relevant to any system that wants to support non-linear storytelling

**Key limitation for metanovel**: The system is locked to Propp's folk tale functions. The architectural patterns (role combos, dependency tracking, multi-thread interleaving) are transferable, but the specific content vocabulary would need replacement for modern fiction genres.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — (Strong) Formalizes Genette's discourse theory as 13 tree-transformation techniques, complementing this paper's Propp-based story generation with a systematic discourse transformation layer. Both papers address the fabula-to-discourse gap: Gervas via greedy interleaving of character function sequences, Akimoto via Genette-derived structural transformations (analepsis, prolepsis, ellipsis, etc.). Akimoto's system also uses a Propp-based story grammar (Ogata & Terano 1991) as its story-phase input, making these papers directly composable.
