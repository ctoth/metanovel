# Implementation Notes: Wilson 2023 - Exploring Fiction Writer's Approaches to Plot Outlining

## Key Concepts for Story Generation Systems

### The Four Stages of the Writing Process
The thesis identifies four distinct stages that all professional fiction writers engage, regardless of approach:
1. **Planning** - Character creation, plot development, setting choice, point of view
2. **Research** - Discovery/confirmation of details; "a specialized kind of back story" that should contribute to story, not dominate it (King, *On Writing* 229-230)
3. **Writing** - The drafting stage; fiction writer's purpose is to trigger emotion (not impart information like nonfiction)
4. **Revision** - "Excising words, sentences, paragraphs, and chapters that do not work and improving those that do" (Stein 77)

**Critical finding:** Professional writers do NOT follow these stages linearly. They "cycle" through them -- the stages are "performed in parts" where the writer "plans, researches, writes, revises, then overlaps and repeats those same tasks again" (Syrewicz 214). This recursive approach continues incrementally throughout the project.

### The Plotter-Pantser Spectrum
Three approaches to plot outlining during the planning stage:

1. **Outline Writers (Plotters)** - Begin with the planning stage including a plot outline before writing. Follow traditional sequential approach. Example: Jeffrey Deaver spends 6-8 months planning a novel and finishes the outline before writing "a single word of prose" (Child 154).

2. **No Outline Writers (Pantsers)** - Start with a character and an idea, begin writing without a plot outline. Stephen King: "I distrust plot for two reasons: first, because our lives are largely plotless...second, because I believe plotting and the spontaneity of real creation aren't compatible" (*On Writing* 159). Pantsers argue that pre-outlining makes stories "feel artificial and labored" (*On Writing* 160).

3. **Middle Ground** - Most professional writers inhabit this space. They are familiar with conventional outlining but adapt fluidly. Lawrence Sanders (25M+ books sold): outlined his first 15 books with "a blocked-in outline," then "figured the hell with it, I'll wing it" for the last five novels.

**Key insight for generation systems:** "Professed Plotters fly by the seat of their pants from time to time, and professed Pantsers plot when needed." All professional writers are familiar with conventional plot structure regardless of their outlining preference. The approach varies by project, not just by writer.

### Creative Voice vs. Critical Voice
The thesis distinguishes two complementary modes of the writer's mind:

- **Creative Voice** (subconscious): Writes freely without constraint, like jazz improvisation. "Ignores the intrusion of the critical voice and is as close to spoken thought in the writer's mind as possible" (Krueger 105). Can work on an indefinite number of tasks simultaneously.
- **Critical Voice** (conscious): Plans outlines, conducts research, bookmarks revisions. "Spends time and energy outlining and working...making sure [everything] is perfect before ever writing word one" (Smith 6). Can focus on only one task at a time.

**Implication for multi-agent systems:** This maps directly to separating planning/editing agents (critical voice) from generation/drafting agents (creative voice). The writer needs both, but they should not operate simultaneously on the same text.

### Three-Act Story Structure
The enduring paradigm from Aristotle's *Poetics*:
- **Act One (Beginning)**: ~25% of story. Reader's attention captured, premise introduced, situation for conflict established.
- **Act Two (Middle)**: ~50% of story. Stakes raised, matters complicated, building to inescapable crisis for main character.
- **Act Three (End)**: ~25% of story. Story concludes, main character resolves conflict.

### The Hero's Journey Mapped to Three Acts
- **Act One**: Hero in Ordinary World, receives Call to Adventure (catalyst), reluctant at first, ultimately accepts and leaves Ordinary World.
- **Act Two**: Hero enters Extraordinary World, receives aid/mentor, faces increasing tests and trials (first Antagonist's Helpers, then Antagonist). End of Act Two = worst circumstances, low point.
- **Act Three**: Most serious crisis, failure/death seems likely. Showdown with Antagonist. Hero defeats Antagonist, seizes treasure, returns to Ordinary World. Symbolic/literal resurrection or distinct honor.

### Plot Types Taxonomy
The thesis catalogs 15 basic plot patterns (from Bell, Booker):
1. Overcoming the Monster
2. Rags to Riches
3. The Quest
4. Voyage and Return
5. Comedy/Love
6. Tragedy/Power
7. Rebirth
8. Revenge
9. Adventure
10. Chase
11. One-Against
12. One-Apart
13. Rebellion Against "The One"
14. Mystery
15. Allegory

Each can be further subdivided into genre variations. E.g., "Overcoming the Monster" includes: Western, Melodrama, Thrillers, War Stories, Science Fiction, Sympathetic Monster.

**Key insight:** "A story is all about the protagonist's thwarted goal" (Weiland 25). Combining plot types creates fresh plots.

### Character-Plot Interdependence
"Character drives the plot, and the plot molds the character's arc...they cannot work independently" (Weiland 16). "Fully developed, humanized characters with structured arcs tend to result in structured plots because major plot points all revolve around the characters actions and reactions" (Weiland 16).

This means both Pantser-style (character-first) and Plotter-style (plot-first) approaches produce structurally sound narratives when executed by skilled writers, because character and plot are co-dependent.

### Plot Structure Analysis Results
Wilson analyzed three novels by authors with different outlining approaches:
- **Gilead** (Marilynne Robinson) - Pantser; Literary/Epistolary; 215pp
- **Misery** (Stephen King) - Pantser; Thriller/Psychological Horror; 338pp
- **McNally's Secret** (Lawrence Sanders) - Plotter/Middle Ground; Mystery/Thriller/Suspense; 341pp

**Finding:** All three novels conform to the Three-Act Structure with identifiable:
- Catalyst/Inciting Incident
- 1st Plot Point (Act Two entry)
- Pinch (Antagonist Flexes)
- Midpoint/2nd Plot Point
- 2nd Pinch (Crisis Foreshadowing)
- 3rd Plot Point (Crisis)
- Showdown/Realization

This confirms that regardless of outlining approach, professional novels exhibit conventional plot structure. The "Magnificent 7 Plot Points" appear naturally in well-crafted fiction.

### Genre Affects Planning Depth
"Science-fiction writers engage in extensive world-building exercises before writing while a literary writer may 'do less planning and more reconceptualizing at the start of a project'" (Syrewicz 215-216).

## Applicability to Story Generation

### Direct Design Implications
1. **Configurable planning depth**: A generation system should support both detailed upfront outlining (Plotter mode) and incremental discovery (Pantser mode with structural guardrails), since both produce valid novels.
2. **Structural templates**: The Three-Act Structure with the "Magnificent 7 Plot Points" provides a universal structural scaffold that works across genres and outlining approaches.
3. **Character-plot co-development**: Planning agents should develop character and plot simultaneously, not sequentially, since they are interdependent.
4. **Recursive process model**: The system should support cycling through plan-research-write-revise rather than a strict linear pipeline.
5. **Dual-mode agents**: Separate "creative" agents (free generation, exploration) from "critical" agents (structure checking, revision, outline enforcement) mirrors how human writers actually work.
6. **Genre-aware planning**: Different genres require different planning depths -- mystery/thriller benefits from more upfront structure; literary fiction can work with less.

### Plot Type as Configuration
The 15 plot types provide a concrete taxonomy for configuring story generation. A user could specify "Quest + Mystery" as a combined plot type, and the system would enforce the structural requirements of both.

---

**See also:** Damiano_2022_NarrativeStructureSurvey - Comprehensive survey providing the theoretical genealogy (Aristotle -> Propp -> Freytag -> Todorov -> Hauge) behind the Three-Act and Five-Act structures that Wilson's thesis validates as universally present in professional fiction.

## Collection Cross-References

### Already in Collection
- [[Damiano_2022_NarrativeStructureSurvey]] — provides the theoretical genealogy behind the narrative structures Wilson validates empirically
- [[Paton_2008_DraftingDevelopingFiction]] — complementary empirical study of professional writers' processes; Paton interviews 40 Australian fiction writers while Wilson studies the plotter/pantser distinction specifically

### New Leads (Not Yet in Collection)
- Bell, James Scott — *Plot and Structure* — comprehensive plot type taxonomy with 15 plot types and variations
- Booker, Christopher — *The Seven Basic Plots* — foundational plot archetype work
- Weiland, K.M. — *Structuring Your Novel* — character-plot interdependence framework
- King, Stephen — *On Writing* — pantser methodology from a master practitioner

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)
- [[Mirowski_2023_CoWritingScreenplays]] — professional screenwriters' critique of Dramatron's strictly top-down hierarchy validates Wilson's finding that even plotters revise iteratively; the plotter/pantser spectrum maps to the rigid-outline vs emergent-generation design choice
- [[Lima_2024_MultigenreStoryComposition]] — Lima's genre-specific stage-sequence templates are formal versions of the three-act/five-act structures Wilson documents professional writers using
- [[Wang_2024_DOME]] — DOME's dynamic hierarchical outline vs DOC's fixed outline maps precisely to Wilson's plotter (fixed plan) vs pantser (emergent discovery) spectrum, with DOME occupying the middle ground Wilson identifies as most common among professionals
- [[Yao_2019_PlanAndWrite]] — Plan-and-Write's static vs dynamic planning schema maps to Wilson's plotter vs pantser distinction at the algorithmic level
- [[Reagan_2016_EmotionalArcsStories]] — Wilson's plot types (Overcoming the Monster, Rags to Riches, etc. from Booker) map to Reagan's six emotional arc shapes — both provide structural templates for narrative planning
