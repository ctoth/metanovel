# Multigenre AI-powered Story Composition

**Authors:** Edirlei Soares de Lima, Margot M. E. Neggers, Antonio L. Furtado
**Year:** 2024 (submitted May 2024, revised January 2025)
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2405.06685v2

## One-Sentence Summary
This paper provides a method for constructing genre-specific narrative patterns (for comedy, romance, tragedy, satire, and mystery) from literary examples via most-specific generalization, and a PatternTeller prototype that uses these patterns to guide interactive, genre-consistent story composition with AI agents.

## Problem Addressed
When generating stories with LLMs, there is no structural mechanism to enforce thematic consistency aligned with a chosen literary genre. Stories may drift tonally or structurally, and existing approaches focus on plot coherence or character consistency without addressing genre-level structural discipline.

## Key Contributions
- Identification and characterization of five fundamental narrative genres (comedy, romance/epic, tragedy, satire, mystery) grounded in literary theory (Northrop Frye's archetypal analysis + Marie-Laure Ryan's plot types)
- A two-phase process for constructing genre patterns: (1) retrieve exemplar narratives matching genre definitions, (2) apply most-specific generalization to extract shared stage structures
- Five concrete genre patterns (numbered stage sequences) usable as structural templates for story generation
- The PatternTeller prototype: an AI-agent-based interactive story composition system that generates stories from user premises following selected genre patterns, with user feedback integration
- Demonstration that the same neutral premise produces meaningfully different stories when guided by different genre patterns

## Methodology

### Genre Characterization
The authors combine Northrop Frye's seasonal archetypal analysis with Marie-Laure Ryan's plot type taxonomy to define five fundamental genres:

| Season | World | Protagonist | Genre |
|--------|-------|-------------|-------|
| Spring | just | conforms | comedy |
| Summer | challenging | wins | romance |
| Autumn | unforgiving | succumbs | tragedy |
| Winter | dystopian | is helpless | satire |
| Return | enigmatic | discovers | mystery |

Each genre is characterized by: (a) the nature of the story world, (b) the protagonist's relationship to that world.

### Pattern Construction (Two Phases)

**Phase 1: Characterizing by Examples**
- ChatGPT 3.5 (gpt-3.5-turbo-0125) prompted to suggest three titles of books/films for each genre
- Prompt includes detailed genre definitions and constraints (e.g., "romance" means epic plots, not love stories)
- Choices had to be justified against genre characterizations
- Required iterative refinement to eliminate incorrect classifications

**Phase 2: Constructing Patterns via Most-Specific Generalization**
- The PatternTeller prototype [18] extracts patterns from the three examples per genre
- Uses gpt-4-turbo as the AI agent
- Applies *most specific generalization* [22] to identify shared stage structures across examples
- Output: numbered list of stage name + stage description pairs
- The generalization process was noted to independently rediscover Campbell's Monomyth for the romance genre

### PatternTeller Story Composition Process
- User provides a premise (free text)
- User selects a genre pattern
- System generates a narrative guided by the pattern stages
- User can provide feedback at each stage
- Generates storyboard-style scene illustrations (via Stable Diffusion)
- Stories are generated in chapters following the pattern stages
- Available at: https://narrativelab.org/patternteller/

## Key Equations

No formal equations in this paper. The methodology is procedural rather than mathematical.

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| LLM for example retrieval | ChatGPT 3.5 (gpt-3.5-turbo-0125) | Phase 1 |
| LLM for pattern construction | gpt-4-turbo | Phase 2, via PatternTeller |
| LLM for story generation | ChatGPT 3.5 | Story composition |
| Number of examples per genre | 3 | Input to generalization |
| Number of genres | 5 | comedy, romance, tragedy, satire, mystery |
| Image generation | Stable Diffusion | Storyboard illustrations |

## Implementation Details

### The Five Genre Patterns

**Pattern 1: Comedy** (7 stages)
1. Set Up - Characters and social environment introduced
2. Catalyst or Trigger - Unexpected event disrupts routine
3. Rising Action - Misunderstandings, witty exchanges, plotting
4. Climax or Turning Point - Truth revealed, confronting assumptions
5. Falling Action - Dealing with consequences
6. Resolution - Conflicts cleared, new equilibrium
7. Denouement - Wrap up, glimpse of future

**Pattern 2: Romance/Epic** (10 stages)
1. The Call to Adventure
2. The Meeting with the Mentor
3. The Departure
4. The Trials and Challenges
5. The Approach to the Inmost Cave
6. The Ordeal
7. The Reward
8. The Return
9. The Resurrection
10. The Return With the Elixir

(This pattern closely mirrors Campbell's Monomyth / Vogler's Writer's Journey)

**Pattern 3: Tragedy** (7 stages)
1. The Stage of Normalcy
2. The Catalyst
3. The Awakening
4. The Confrontation
5. The Crisis
6. The Downfall
7. The Final Act

**Pattern 4: Satire** (8 stages)
1. Establishment of Setting and Characters
2. Revelation of the System
3. Protagonist's Awakening
4. Development of Resistance
5. Crisis and Struggle
6. Consequence of Resistance
7. Final Revelation
8. Closure

**Pattern 5: Mystery** (9 stages)
1. Introduction of Characters and Setting
2. Presentation of Mystery
3. Initial Investigation
4. Uncovering Secrets and Clues
5. Confrontation of Suspects
6. Red Herrings and False Leads
7. Realization or Insight
8. Final Confrontation
9. Resolution and Aftermath

### Story Composition Experiment
- Premise used: "Eira, a young and untested sorceress, is chosen as Merlin's apprentice and thrust into a hidden war between magical factions. She must master her chaotic powers under Merlin's cryptic guidance while battling a malevolent force seeking to exploit her potential."
- Same premise composed into 5 different stories, one per genre pattern
- Stories generated with storyboard illustrations
- Full stories available online at narrativelab.org

## Figures of Interest
- **Fig 1 (page 6):** PatternTeller UI showing pattern extraction for mystery genre from three example stories
- **Fig 2 (page 9):** Storyboard rendition of generated story showing chapter-by-chapter visual scenes

## Results Summary
- The same neutral premise produced five thematically distinct stories when guided by different genre patterns
- Each story maintained genre-appropriate tone, structure, and resolution
- The romance pattern independently converged on Campbell's Monomyth stages
- The AI agent (gpt-4-turbo) recognized IMDB film classifications and could suggest additional genre-specific examples (Appendix B)
- No formal quantitative evaluation; results are demonstrated through example stories

## Limitations
- No formal evaluation (human study or automated metrics) comparing genre-patterned stories to baselines
- Only three examples per genre used for pattern construction; more examples might over-generalize
- Pattern construction relies on well-known canonical examples; novel or hybrid genres not addressed
- Stable Diffusion scene illustrations noted as "occasionally still faulty"
- Character consistency across storyboard images is a known issue
- The paper does not evaluate whether readers can correctly identify the intended genre from generated stories
- Genre definitions are arguable (the authors' definition of "romance" as epic/adventure rather than love story is non-standard)

## Testable Properties
- **Genre pattern coverage:** Each of the 5 patterns should produce stories with all listed stages present in the output
- **Genre distinctiveness:** Stories generated from the same premise with different genre patterns should be measurably different (e.g., different sentiment trajectories, different ending valence)
- **Pattern completeness:** Comedy stories should end with resolution/equilibrium; tragedy stories should end with downfall/death; mystery stories should end with revelation
- **Stage ordering:** Stages should appear in the prescribed order (monotonic progression through numbered stages)
- **Thematic consistency:** A story generated under a comedy pattern should not contain predominantly tragic sentiment in its resolution

## Relevance to Project
This paper provides concrete, reusable narrative structure templates for five major genres that can be directly used as planning scaffolds in a multi-agent story generation system. The genre patterns (especially their numbered stage sequences) could serve as the structural backbone for outline planning, where each stage becomes a planning node. The approach of using most-specific generalization to extract patterns from examples is also applicable for deriving new genre or sub-genre templates from corpus data.

## Open Questions
- [ ] How stable are the patterns if different example sets are used? (robustness of generalization)
- [ ] Can patterns be combined for hybrid genres (e.g., comedy-mystery, romantic-tragedy)?
- [ ] How does pattern-guided generation compare to unconstrained generation in human evaluation?
- [ ] What is the interaction between genre patterns and different premise types?
- [ ] Can the stage descriptions be made more specific/actionable for LLM prompting?

## Related Work Worth Reading
- Lima et al. [18] - PatternTeller: pattern-oriented AI-powered story composition (the underlying system)
- Xie and Riedl [36] - Creating suspenseful stories with iterative planning (suspense-specific pattern)
- Vogler [32] - The Writer's Journey (source for Hero's Journey / romance pattern)
- Frye [21] - Anatomy of Criticism (theoretical foundation for genre classification)
- Ryan [27] - Interactive narrative, plot types (epic/dramatic/epistemic classification)
- Campbell [4] - The Hero with a Thousand Faces (Monomyth)
- Alvarez and Font [2] - TropeTwist: trope-based narrative structure generation

## Collection Cross-References

### Already in Collection
- **Xie_2024_SuspensefulStoriesPlanning** - cited as [36]; their iterative prompting for suspenseful stories is a genre-specific approach that this paper's framework generalizes across multiple genres
- **Wang_2024_DOME** - uses Joseph Campbell's five-stage novel writing theory for outline structuring; this paper's romance pattern independently rediscovers Campbell's Monomyth, suggesting convergent structural approaches

### New Leads (Not Yet in Collection)
- Lima et al. [18] (2025) - "A pattern-oriented AI-powered approach to story composition" - the core PatternTeller system paper, describes the pattern extraction and composition process in detail
- Furtado [22] (1992) - "Analogy by generalization" - the most-specific generalization technique used for pattern construction
- Lima et al. [17] (2024) - "Chatgeppetto - an AI-powered storyteller" - another AI storytelling system from the same group
- Lima et al. [19] (2025) - "An AI-powered approach to the semiotic reconstruction of narratives" - semiotic relations for narrative generation

### Supersedes or Recontextualizes
- None. This paper occupies a distinct niche (genre-level structural templates) not directly covered by other papers in the collection.
