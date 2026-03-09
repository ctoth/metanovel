# Truth in Fiction

**Authors:** David Lewis
**Year:** 1978
**Venue:** American Philosophical Quarterly, Vol. 15, No. 1, pp. 37-46
**DOI/URL:** https://www.andrewmbailey.com/dkl/Truth_in_Fiction.pdf

## One-Sentence Summary
Provides a formal possible-worlds semantics for truth in fiction using the intensional operator "In fiction f, phi" analyzed via similarity of possible worlds, establishing the foundational framework for reasoning about what is true within a fictional world versus what is merely stated.

## Problem Addressed
How can we formally analyze statements about fictional characters (e.g., "Sherlock Holmes lived in Baker Street") without committing to the existence of fictional entities? Lewis rejects the Meinongian approach (treating fictional characters as real objects in a separate ontological domain) and instead proposes treating fiction-prefixed sentences as claims about possible worlds where the fiction is told as known fact.

## Key Contributions
- The "In fiction f" intensional operator analyzed via possible-worlds semantics
- Two progressively refined analyses of truth in fiction (Analysis 0, 1, and 2) that handle the relationship between explicit fictional content, background facts, and community beliefs
- Framework for understanding inter-fictional and intra-fictional carry-over (how facts transfer between fictional worlds)
- Treatment of impossible fictions via "vacuous truth" (everything is vacuously true in an impossible fiction)
- Resolution of the "forgetful author" problem (internal contradictions in fiction corpora)

## Methodology
Analytic philosophy using possible-worlds semantics, with extensive use of the Sherlock Holmes stories as illustrative examples.

## Key Formulations

### Analysis 0 (Naive)
"In fiction f, phi" is true iff phi is true at every possible world where f is told as known fact rather than fiction.

**Problem**: Ignores background -- brings in too many bizarre possible worlds (e.g., worlds with purple gnomes that happen to match the story's plot).

### Analysis 1 (Similarity-based)
"In fiction f, phi" is non-vacuously true iff some world where f is told as known fact and phi is true differs less from our actual world, on balance, than does any world where f is told as known fact and phi is not true. It is vacuously true iff there are no possible worlds where f is told as known fact.

**Key insight**: Truth in fiction depends on similarity to the actual world. The background is "the way things are" -- facts carry over from actuality unless the fiction explicitly contradicts them.

### Analysis 2 (Community belief-based)
"In fiction f, phi" is non-vacuously true iff, whenever w is one of the collective belief worlds of the community of origin of f, then some world where f is told as known fact and phi is true differs less from the world w, on balance, than does any world where f is told as known fact and phi is not true.

**Key insight**: The background against which fiction is read is not the actual world but the collective beliefs of the community where the fiction originated. This handles cases where the community's beliefs about the world (e.g., the geography of London) fill in details the fiction leaves unspecified.

## Parameters

| Name | Description | Values | Notes |
|------|-------------|--------|-------|
| Explicit content | What the fiction directly states | Set of sentences | The "first source" of truth in fiction |
| Background | Facts that carry over from reality/beliefs into fiction | Community belief worlds (Analysis 2) or actual world (Analysis 1) | The "second source" |
| Similarity metric | How to measure closeness of possible worlds | Not fully specified | Lewis references his Counterfactuals (1973) |
| Collective belief worlds | Possible worlds where overt community beliefs are all true | Set of possible worlds | Used in Analysis 2 |

## Implementation Details

### Two Sources of Truth in Fiction
1. **Explicit content**: What the text directly states
2. **Background**: What carries over from actuality/community beliefs because the fiction doesn't contradict it

### Types of Carry-Over
- **Intra-fictional**: Facts that are true across all stories in a corpus by the same author (e.g., all Holmes stories share facts established in any single one)
- **Inter-fictional**: Facts that carry over from one fiction to another (e.g., conventions of the genre, like "in fantasy, dragons breathe fire")
- These provide a third potential source of truth in fiction

### Handling Contradictions / Impossible Fictions
- If a fiction is impossible (no possible world where it's told as known fact), everything is vacuously true in it
- For "venially impossible" fictions (contradictions due to authorial forgetfulness, e.g., Watson's wound location changing between stories): consider minimally revised versions closest to the original, and what's true is what's true in all of them
- Nothing definite will be true in contradictory details (e.g., no specific wound location is true in the Holmes stories)

### The Storytelling Act
- Fiction is pretense: the storyteller pretends to be telling truth about known matters
- Different acts of storytelling produce different fictions even with the same words (Lewis references Borges' "Pierre Menard")
- Trans-world identity relates acts of storytelling across possible worlds

## Figures of Interest
- No figures; pure text philosophical argument

## Results Summary
Lewis establishes that truth in fiction can be analyzed as a species of counterfactual reasoning: "what would be true if these stories were told as known fact." The key refinement across analyses is what counts as "background" -- moving from the actual world (Analysis 1) to the collective beliefs of the community of origin (Analysis 2), which better captures how fiction imports implicit assumptions.

## Limitations
- The similarity metric between possible worlds is not fully specified (Lewis defers to his Counterfactuals work)
- Treatment of impossible fictions is acknowledged as unsatisfying (vacuous truth is uninformative)
- Lewis does not resolve the psychoanalysis debate (whether "little-known facts" count as background)
- The analyses are presented as approximations; Lewis explicitly does not claim to have a complete theory

## Testable Properties
- Explicit fictional content should always be true "in the fiction" (by all analyses)
- Background facts should be true in the fiction unless contradicted by explicit content
- Contradictions within a fiction corpus should produce indeterminate truth values for the contradicted facts
- Inter-fictional carry-over should be proportional to genre similarity
- Community beliefs at time of origin should determine background (not current beliefs)

## Relevance to Project
This paper provides the philosophical foundation for world-state consistency in story generation:
1. The two-source model (explicit content + background) maps directly to how a story generation system must manage world state: explicitly stated facts plus inherited defaults
2. The similarity-based approach to "what else is true" in a fiction provides theoretical grounding for how a consistency checker should fill in unstated details -- prefer the interpretation closest to "normal" unless the story explicitly departs from it
3. The treatment of contradictions via "minimally revised versions" is directly applicable to how a system should handle inconsistencies: not by choosing one contradictory fact, but by acknowledging indeterminacy
4. The community belief concept maps to genre expectations and reader model -- what a reader assumes to be true unless told otherwise
5. Referenced by Ahuja_2025_FlawedFictions as foundational to the possible-worlds theory underlying their continuity error detection work

## Open Questions
- [ ] How to operationalize the "similarity of possible worlds" metric for a story generation system
- [ ] How to formally distinguish explicit content from background in a generated story's world state
- [ ] How to implement the "minimally revised versions" approach for handling detected contradictions

## Related Work Worth Reading
- Lewis, David (1973). *Counterfactuals* -- the similarity-of-worlds framework referenced throughout
- Kripke, Saul -- "Naming and Necessity" -- referenced on fictional names and reference
- Parsons, Terence -- Meinongian approach to fictional entities (the alternative Lewis rejects)
- Stalnaker, Robert -- "Assertion" (unpublished) -- alternative treatment of fictional names
