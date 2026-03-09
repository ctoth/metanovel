# Greimas's Actantial Model and the Cinderella Story - The Simplest Way for the Structural Analysis of Narratives

**Author:** ONODERA Susumu
**Venue:** Jinbun Shakai Ronso (Journal of Humanities and Social Sciences), J24, L13
**Type:** Theoretical/pedagogical article on structural narratology

## One-Sentence Summary

This article presents Greimas's six-actant model (Subject, Object, Sender, Receiver, Helper, Opponent) as the most efficient structural analysis tool for narratives, demonstrating through the Cinderella story that even simple narratives contain multiple interlocking actantial configurations representing competing character desires.

## Problem Addressed

Narratology offers several structural analysis frameworks (Propp, Bremond, Greimas, Genette) but practitioners need a simple, universally applicable model for decomposing narrative structure. The article argues Greimas's actantial model fills this role.

## Key Contributions

### 1. Genealogy of Structural Narratology

Three-stage evolution:
- **Propp** (syntagmatic): 31 sequential functions, 7 spheres of action (villain, donor, helper, sought-for person, dispatcher, hero, false hero). Fixed linear sequence. Works for Russian folktales but rigid.
- **Bremond** (branching): Replaced linear chain with branching possibilities. Each narrative situation opens a choice: actualize or not actualize, succeed or fail. Replaced Propp's "functions" with "roles."
- **Greimas** (paradigmatic): Replaced syntagmatic structure with paradigmatic actantial model. Six actants organized in three binary axes.

### 2. Greimas's Six Actants (The Core Model)

```
Destinateur -----> Objet -------> Destinataire
                     ^
                     |
Adjuvant --------> Sujet <------- Opposant
```

| Actant | English | Role |
|--------|---------|------|
| Sujet | Subject | The one who carries out the action; pursues the Object |
| Objet | Object | What is desired/sought by the Subject |
| Destinateur | Sender | The force/entity that sends the Subject on the quest |
| Destinataire | Receiver | The one who benefits when the Object is obtained |
| Adjuvant | Helper (+) | Aids the Subject |
| Opposant | Opponent (-) | Hinders the Subject |

### 3. Key Properties of the Model

- **Desire-centered**: The model is centered on the Object of desire pursued by the Subject. There are as many actantial models as there are plots of desire in a narrative.
- **Anti-sujet**: The Opponent is not merely an obstacle but an "anti-subject" -- a character with their own desire developing in the opposite direction. This means every narrative structurally contains at least two plots.
- **Thematic investment**: The same formal positions can be filled by different concrete entities depending on genre/domain. Greimas showed the classical philosopher's drama of knowledge maps onto the same structure (Sujet=Philosopher, Objet=World, Destinateur=God, Destinataire=Humanity, Opposant=Matter, Adjuvant=Spirit).
- **Role overlap**: A single character can fill multiple actant positions. In a love story, the Subject may also be the Destinataire, and the Object may also be the Destinateur.
- **Auxiliant revision**: In the more recent version of the model, Adjuvant and Opposant are reclassified as "auxiliants" rather than actants, representing "competence modale" -- the Subject's power-to-do or inability-to-do.

### 4. Cinderella Analysis (Applied Example)

The article demonstrates three distinct actantial models for Cinderella:

**Model 1: Cinderella's desire (to go to the ball/marry the prince)**
- Sujet: Cinderella
- Objet: The prince
- Destinateur: The fairy godmother, mice, etc.
- Destinataire: Cinderella
- Auxiliant (+): fairy godmother, mice, pigeon, etc.
- Auxiliant (-): stepmother and stepsisters

**Model 2: Stepsisters' desire (anti-sujet -- to marry the prince)**
- Sujet: Stepsisters
- Objet: The prince
- Destinateur: Stepmother
- Destinataire: Stepsisters
- Auxiliant (+): Stepmother
- Auxiliant (-): fairy godmother, mice, pigeon, etc.

**Model 3: The prince's desire (to find a suitable wife)**
- Sujet: The prince
- Objet: A suitable wife
- Destinateur: The king
- Destinataire: The prince
- Auxiliant (+): fairy godmother, pigeon, mice, etc.
- Auxiliant (-): none

Key insight: The prince's actantial model has no Opponent -- his goal is attained without opposition (like the wolf's desire in Little Red Riding Hood). The glass slipper test mechanism resolves the coincidence of Cinderella's desire with the prince's.

**Deep structure**: At the ideological level, the story presents two readings depending on which actantial model is foregrounded:
- Cinderella's model foregrounded: a girl's success story (American Dream / Pretty Woman)
- Stepsisters' model foregrounded: a moral lesson about social mobility (vanity/evil expelled, humbleness/goodness rewarded)

### 5. Propp's 31 Functions (Appendix)

Complete list provided with designations (Greek letters and abbreviations):
I (absentation/beta), II (interdiction/gamma), III (violation/delta), IV (reconnaissance/epsilon), V (delivery/zeta), VI (trickery/eta), VII (complicity/theta), VIII (villainy/A), VIIIa (lack/a), IX (mediation/B), X (beginning counteraction/C), XI (departure/up-arrow), XII (first function of donor/D), XIII (hero's reaction/E), XIV (magical agent/F), XV (spatial transference/G), XVI (struggle/H), XVII (branding/J), XVIII (victory/I), XIX (liquidation/K), XX (return/down-arrow), XXI (pursuit/Pr), XXII (rescue/Rs), XXIII (unrecognized arrival/o), XXIV (unfounded claims/L), XXV (difficult task/M), XXVI (solution/N), XXVII (recognition/Q), XXVIII (exposure/Ex), XXIX (transfiguration/T), XXX (punishment/U), XXXI (wedding/W).

Cinderella maps to: {a, C-up, J-down, Pr, N, Q, W} -- a subset showing the tale's formal pattern at the surface level.

## Applicability to Story Generation Systems

### Direct Applications

1. **Character role planning**: The six-actant schema can serve as a structured template for defining character roles during story planning. Each character should fill at least one actant position, and the model provides a completeness check (are all six positions filled?).

2. **Multi-plot generation**: The insight that each character's desire constitutes a separate actantial model provides a principled method for generating multi-threaded narratives. For N characters with independent desires, there are N actantial models that must be tracked and eventually resolved.

3. **Conflict generation**: The anti-sujet concept means genuine conflict arises when two Subjects pursue incompatible Objects, not merely when obstacles appear. This distinguishes structural conflict from surface-level difficulty.

4. **Thematic control**: The same actantial structure can produce different thematic readings depending on which Subject's model is foregrounded. A story generation system could manipulate theme by controlling narrative focus across different actantial models.

### Limitations for Implementation

- The model is analytical (decomposition), not generative (composition). It tells you what roles exist in a finished story but does not specify how to sequence events.
- No temporal/sequential structure -- purely paradigmatic. Must be combined with syntagmatic models (like Propp's functions or Campbell's monomyth) for actual plot sequencing.
- The article acknowledges the model has not yet been demonstrated on long, complex novels with multiple plots (e.g., Victorian novels). Extension to novel-length narrative is an open problem.
- Actant positions are filled by analysis/interpretation, not by algorithm. Automating actant assignment would require additional formalization.

## Connections to Other Papers in Collection

- **Lima_2024_MultigenreStoryComposition**: Genre patterns provide the syntagmatic structure that complements Greimas's paradigmatic actantial model
- **Reagan_2016_EmotionalArcsStories**: Emotional arcs provide another structural dimension orthogonal to actantial structure
- **Park_2023_GenerativeAgents**: Agent architecture could implement actants as autonomous agents with desire-driven goals
- **Xie_2024_SuspensefulStoriesPlanning**: Suspense arises from the tension between Subject and Opponent actantial models
- **Wang_2024_ASPStoryGeneration**: ASP-based narrative planning could encode actantial constraints as logic rules
- **Paton_2008_DraftingDevelopingFiction**: Professional writers' implicit use of character role structures maps to actantial planning

## Key References

- Greimas, A. J. *Semantique structurale: recherche de methode*. Paris: Librairie Larousse, 1966. (The foundational work introducing the actantial model)
- Propp, Vladimir. *Morphology of the Folktale*. 2nd ed. Trans. Laurence Scott. Austin: University of Texas Press, 1968/1990.
- Bremond, Claude. "Le message narratif." *Logique du recit*. Paris: Librairie Larousse, 1966.
- Souriau, Etienne. *Les deux cent mille situations dramatiques*. Paris: Flammarion, 1950.
- Prince, Gerald. *Dictionary of Narratology*. Lincoln & London: University of Nebraska Press, 1987.
- Barthes, Roland. "An Introduction to the Structural Analysis of Narrative." Trans. Lionel Duisit. *New Literary History* 6 (1975): 237-272.
