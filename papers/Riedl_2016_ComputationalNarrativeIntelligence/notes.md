# Computational Narrative Intelligence: A Human-Centered Goal for Artificial Intelligence

**Authors:** Mark O. Riedl
**Year:** 2016
**Venue:** CHI 2016 Workshop on Human-Centered Machine Learning
**DOI/URL:** https://arxiv.org/abs/1602.06484

## One-Sentence Summary
A position paper framing narrative intelligence (the ability to craft, tell, understand, and respond to stories) as a core goal for AI, identifying four machine learning challenges and arguing that fiction corpora can teach machines sociocultural values ("machine enculturation").

## Problem Addressed
Computers cannot reliably create, tell, or understand stories, which limits their ability to communicate naturally with humans, explain their own behavior, entertain, educate, or operate in accordance with human sociocultural values.

## Key Contributions
- Defines **computational narrative intelligence** as a human-centered AI goal encompassing crafting, telling, understanding, and affective response to stories
- Enumerates human-centered applications: entertainment, education/training, journalism, forensic investigation, AI explainability, virtual agent rapport
- Identifies four primary ML challenges for open-domain narrative intelligence
- Introduces **machine enculturation** concept: teaching sociocultural values to machines through fiction corpora
- Proposes **learning from stories (LfS)** as a concrete technique for machine enculturation

## Methodology
Position paper / vision paper. No experiments. Synthesizes prior work in symbolic AI story generation, computational creativity, commonsense reasoning, and narrative understanding to argue for a research agenda.

## Key Equations
None (position paper).

## Parameters
None (position paper).

## Implementation Details

### Four ML Challenges for Computational Narrative Intelligence

1. **Implicit common knowledge in corpora**: Human-written narratives leave out commonly shared knowledge. Stories are told to highlight the unexpected/newsworthy, making them outliers from each other. Pattern detection is hard because the most common aspects of a domain are never written down. Crowdsourcing can acquire "typical" stories at desired granularity levels.

2. **Commonsense reasoning**: Required for both understanding and generation. Humans learn it through lifetime experience. Declarative facts, procedures, and visual/physical knowledge (things fall down, people kick balls not bricks) all needed. Joint learning from stories + video/illustrations may help.

3. **Metaphor and metonymy**: Abundant in human-written stories. Three approaches to metaphor understanding (Hobbs): property transfer, inference-based mapping, analogical mapping. Analogical mapping has received most attention in computational narrative.

4. **Creativity as process**: Transcends pattern learning. Story space is vast. RNN sampling from narrative corpora has not fared well due to complexity and need for large training sets. Stories are **non-Markovian** (long-term causal connections). Conceptual blending (Fauconnier & Turner) -- invention of concepts that never existed in training data -- shares similarities with unsupervised transfer learning.

### Machine Enculturation Framework
- Fiction corpora serve as "collected works" encoding sociocultural rules
- Character actions = demonstrations of socioculturally appropriate behavior under hypothetical situations
- Unlike real-world demonstrations, narratives are more general but contain non-executable events, skip over events, use flashbacks/achrony
- Advantage: stories make explicit normally unobservable mental operations and thought processes
- Proof of concept: Harrison and Riedl's "learning from stories" (LfS) technique

### Applications Enumerated
1. **Entertainment**: On-demand generation of serial novels, TV scripts, game quests customized to individual preferences
2. **Plausible real-world story generation**: Training simulations, forensic investigation (hypothesizing unobserved event sequences)
3. **Virtual agent rapport**: Sharing fictional vignettes and gossip
4. **Journalism**: Determining how best to convey narrative to different audiences
5. **Affective response prediction**: Understanding how humans will interpret/respond to narrative situations; creating suspense
6. **AI explainability**: Any process can be told as narrative; counterfactual explanation; hypothesized to be more easily understood by non-expert operators

## Figures of Interest
None (no figures in paper).

## Results Summary
No experimental results. This is a position paper laying out a research agenda.

## Limitations
- No experiments or empirical validation of claims
- Written in 2016, predates the transformer/LLM era that has dramatically changed the landscape
- The four ML challenges identified are described at a high level without proposed solutions
- Machine enculturation concept is speculative with only proof-of-concept (LfS) mentioned

## Testable Properties
- Stories interesting enough to tell are outliers from each other (the "newsworthiness" property) -- implies corpus statistics will show high variance in event sequences
- Story creation is non-Markovian due to long-term causal dependencies
- Narrative explanation should be more easily understood by non-expert human operators than non-narrative explanation (testable via human evaluation)
- Character actions in fiction can serve as demonstrations of socioculturally appropriate behavior (testable via alignment between character behavior and human value judgments)

## Relevance to Project
This paper provides the foundational framing for WHY computational narrative intelligence matters, which contextualizes the entire metanovel project. Its four ML challenges (implicit knowledge, commonsense reasoning, metaphor, creativity) remain relevant constraints on story generation systems. The machine enculturation argument -- that fiction corpora encode sociocultural values learnable by machines -- is a philosophical foundation for using existing novels as training/reference material. However, being a 2016 position paper, it predates all the concrete architectures (DOC, DOME, Re3, multi-agent frameworks) that actually tackle these problems. Its value is as historical/motivational context rather than implementation guidance.

## Open Questions
- [ ] How much have LLMs addressed each of the four ML challenges identified here?
- [ ] Has the LfS (learning from stories) work progressed since 2016?
- [ ] Is machine enculturation now implicitly achieved through RLHF on large corpora?

## Collection Cross-References

### Already in Collection
- **Riedl_2010_NarrativePlanning** — cited [31] as Riedl's own foundational work on balancing plot and character in narrative planning
- **ONeill_2014_Dramatis** — cited [26] as Riedl's co-authored computational model of suspense

### Cited By (in Collection)
Many collection papers cite Riedl's body of work (including this paper and his other publications). The following reference Riedl in their notes.md, indicating substantive engagement:
- **Wang_2022_KnowledgeEnhancedStoryGen** — surveys knowledge-enhanced story generation, addresses Riedl's commonsense reasoning challenge
- **Wang_2024_ASPStoryGeneration** — cites Riedl's narrative planning work as context for symbolic approaches
- **Wang_2024_StoryVerse** — cites Riedl's planning work for interactive storytelling
- **Xie_2024_SuspensefulStoriesPlanning** — builds on suspense modeling that Riedl identified as an application
- **Tian_2024_LLMHumanLevelNarratives** — references Riedl in context of narrative discourse analysis
- **Gurung_2025_ReasonLongStory** — references Riedl's narrative planning in context of RL for story planning
- **Lima_2024_MultigenreStoryComposition** — cites Riedl's narrative planning for genre-pattern story generation
- **Ma_2024_MoPS** — cites Riedl in context of story premise generation
- **Yang_2022_Re3** — Riedl is co-author; Re3 is the modular pipeline that operationalizes many ideas from this position paper
- **Yang_2023_DOC** — cites Riedl's planning work; DOC extends the narrative planning paradigm

### New Leads (Not Yet in Collection)
- Winston 2011 — "The Strong Story Hypothesis and the Directed Perception Hypothesis" — foundational argument that narrative intelligence is uniquely human
- Riedl & Harrison 2016 — "Using Stories to Teach Human Values to Artificial Agents" — proof-of-concept for machine enculturation via LfS
- Chambers & Jurafsky 2008 — "Unsupervised learning of narrative event chains" — early data-driven narrative structure learning
### Now in Collection (previously listed as leads)
- **Meehan_1977_TALESPIN** — The first goal-driven story generator (IJCAI 1977), producing Aesop fables by simulating autonomous characters with goals, plans, relationships, personalities, and physical world knowledge. Foundational ancestor of all agent-based story generation. Its five knowledge domains (plans/planboxes, relationships, personality traits, hierarchical maps, goal structures) and the insight that narrative emerges from character goal pursuit directly prefigure Park_2023_GenerativeAgents and the entire narrative planning lineage documented in this paper.

### Conceptual Links (not citation-based)
**Commonsense and knowledge for narrative:**
- **Wang_2022_KnowledgeEnhancedStoryGen** — directly addresses Riedl's second challenge (commonsense reasoning) by surveying how ConceptNet, ATOMIC, and other knowledge graphs improve story coherence; the survey's taxonomy of knowledge integration strategies is the practical answer to Riedl's abstract challenge statement
- **Guan_2022_STORAL** — addresses machine enculturation from a different angle: teaching moral values through story generation/understanding tasks, directly paralleling Riedl's argument that fiction corpora encode sociocultural values

**Creativity in story generation:**
- **Atmakuru_2024_CS4** — empirically measures Riedl's fourth challenge (creativity beyond pattern learning) by showing LLM quality decay under increasing constraints as a creativity proxy
- **Chakrabarty_2023_FalsePromiseCreativity** — documents specific LLM creative writing failures (flat metaphors, disappearing characters, lack of subtext) that correspond to Riedl's identified challenges of metaphor comprehension and creativity
- **Ismayilzada_2024_CreativeShortStoryEvaluation** — quantifies that LLMs produce less novel, surprising, and diverse stories than humans, confirming Riedl's 2016 concern about the vastness of story space

**Suspense and affective response:**
- **Xie_2024_SuspensefulStoriesPlanning** — operationalizes Riedl's vision of computers intentionally inducing suspense, using cognitive psychology theories of suspense as declining likelihood of positive outcomes
- **ONeill_2014_Dramatis** — Riedl's own earlier computational model of suspense, foundational to Xie's later work

**Narrative planning (the paradigm Riedl helped establish):**
- **Yao_2019_PlanAndWrite** — establishes the plan-then-write paradigm that operationalizes Riedl's narrative planning vision at scale with neural models
- **Yang_2023_DOC** — the most-cited baseline, extending hierarchical narrative planning with detailed outline control
- **Yang_2022_Re3** — Riedl co-authored; the modular plan-draft-revise pipeline is the direct practical realization of computational narrative intelligence for long-form story generation

**Metaphor in narrative:**
- **Shao_2024_CMDAG** — addresses Riedl's third challenge (metaphor/metonymy) with structured decomposition of metaphors into tenor/vehicle/ground components and CoT-based generation
- **He_2023_HAUSER** — evaluates figurative language (simile) generation with component-aware analysis, relevant to Riedl's metaphor challenge

## Related Work Worth Reading
- Winston 2011 -- "The Strong Story Hypothesis" (narrative intelligence as uniquely human)
- Riedl & Young 2010 -- Narrative Planning: Balancing Plot and Character (JAIR) -- foundational planning-based story generation
- Chambers & Jurafsky 2008 -- Unsupervised learning of narrative event chains -- early data-driven narrative understanding
- Riedl & Harrison 2016 -- Using Stories to Teach Human Values to Artificial Agents -- the LfS proof of concept
- Fauconnier & Turner 1998 -- Conceptual Integration Networks -- creativity through conceptual blending

---

**See also:** Piper_2023_ComputationalNarrativeUnderstanding - Piper's understanding-focused five-level framework complements Riedl's generation-focused computational narrative intelligence agenda, together framing the full scope of computational narrative research.
