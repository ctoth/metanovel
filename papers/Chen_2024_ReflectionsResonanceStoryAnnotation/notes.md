# Reflections & Resonance: Two-Agent Partnership for Advancing LLM-based Story Annotation

**Authors:** Yuetian Chen, Mei Si
**Year:** 2024
**Venue:** LREC-COLING 2024 (Joint International Conference on Computational Linguistics, Language Resources and Evaluation)
**DOI/URL:** https://aclanthology.org/2024.lrec-main.1206/

## One-Sentence Summary

This paper provides a dual-agent iterative prompt refinement framework for automating story annotation (extracting character states, events, narrative structure as predicates), validated through the 615-story StorySense corpus and demonstrated via story arc visualization.

## Problem Addressed

Existing story annotation datasets lack detailed annotations for character states, emotions, decisions, narrative arcs, and writing techniques -- information needed for complete story reconstruction and thorough narrative analysis. Manual annotation is resource-intensive and doesn't scale, while naive LLM prompting produces inconsistent annotations without iterative refinement.

## Key Contributions

- A dual-agent system (Agent A: annotator, Agent B: critic/reconstructor) that iteratively refines annotation prompts through a reconstruction-based feedback loop
- The StorySense corpus: 615 annotated stories (200-1800 tokens each) from Project Gutenberg, Shmoop Corpus, and Aesop's Fables, with predicate-based annotations covering characters, relationships, initial conditions, and significant events
- Demonstration that optimized prompts (after 5 iterations) improve human-rated reconstruction relevance scores (avg 3.75-4.00 vs baseline 2.42-3.58) and reduce perplexity of reconstructed stories
- Story arc visualization methodology using annotations to plot character emotional/situational trajectories on a -4 to 4 scale

## Methodology

The system uses two GPT-4-powered agents in an iterative loop:

**Stage I: Problem Initialization**
- Agent A generates a base annotation prompt requesting:
  1. Story Content: character states, intentions, motivations, emotions, and their evolution (as predicates)
  2. Narrative Presentation: structure (chronological/non-linear), literary techniques (foreshadowing, flashbacks)
- The prompt also requests: character relationship predicates, initial states/beliefs/characters as predicates, chronological event timelines, forecast/backlash technique identification, literary trope identification, author perspective analysis

**Stage II: Multi-Agent Optimization (iterated N_iter times)**
1. Agent A annotates the story using the current prompt
2. Agent B receives the annotations and reconstructs a story from them
3. Agent B compares the reconstructed story against the ground truth
4. Agent B provides structured feedback specifying what information is missing or needs to be more explicit (e.g., character relationships, starting scenarios, major plot points, narrative tone/perspective)
5. Agent A revises the prompt based on Agent B's feedback
6. Repeat for N_iter cycles

**Annotation Schema (predicate-based):**
- Character & Relationship Descriptions: `is_protagonist(X)` (95%), `is_antagonist(X)` (80%), `is_mentor(X, Y)` (65%)
- Initial Conditions: fantasy world (85%), curiosity (70%), talking animals (60%)
- Significant Events: `falls_into(X, Y)` (15%), `attends(X, Y)` (12%), `confronts(X, Y)` (12%)

**Story Arc Visualization:**
- Combine character descriptions, event timelines, and character states from annotations
- Use GPT-4 to translate these into a -4 to 4 scale (emotional/situational intensity)
- Plot characters' emotional journeys and situational changes on the story timeline

## Key Equations

No formal equations. The system is prompt-engineering-based.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of refinement iterations | N_iter | count | 5 | not explored | Fixed at 5 for all experiments |
| Story token length range | - | tokens | - | 200-1800 | Corpus constraint for uniformity |
| Emotional/situational scale | - | integer | - | -4 to 4 | For story arc visualization |
| Number of human evaluators | - | count | 15 | - | College students |
| Human relevance rating scale | - | Likert | - | 1-5 | 1=poor match, 5=almost perfect |

## Implementation Details

- Both agents powered by GPT-4
- Inspired by AutoGen framework (Wu et al., 2023) for multi-agent coordination
- Agent B's feedback is structured into categories: Character and Relationship Information, Starting Scenario and Beliefs, Major Plot Points, Narrative Tone and Perspective
- The optimized prompt (after 5 iterations) is described in supplementary Table 1 (not included in main paper)
- Corpus sourced from Project Gutenberg, Shmoop Corpus, and Aesop's Fables (public domain)
- 615 stories total; story lengths distributed between ~100 and ~1000+ tokens with most between 200-500 (per Figure 3 histogram); character counts mostly 1-10 per story

## Figures of Interest

- **Fig 1 (page 1):** High-level diagram showing the iterative prompt refinement loop between Agent A, Agent B, and User
- **Fig 2 (page 3):** Detailed workflow of the Reflection & Resonance framework showing Stage I (Problem Initialization) and Stage II (Multi-Agent Optimization) with exact prompt templates visible
- **Fig 3 (page 4):** Histograms of story token lengths and character counts in StorySense corpus
- **Fig 4 (page 5):** Story arc timeline for "The Cock and the Fox" showing emotional/situational status for Cock, Fox, and Dogs characters
- **Fig 5 (page 5):** Story arc timeline for "The Wolf and the Kid" showing emotional/situational status for Kid, Wolf, Shepherd, and Dogs characters

## Results Summary

**Human Evaluation (15 college students, 5 Aesop's Fables):**
- Optimized prompt relevance scores: 3.58-4.00 (avg ~3.80)
- Baseline prompt relevance scores: 2.42-3.58 (avg ~3.07)
- Optimized prompts consistently higher across all 5 stories

**Perplexity Scores (reconstructed vs ground truth):**
| Story | Ground Truth PPL | Optimized PPL | Baseline PPL |
|-------|-----------------|---------------|--------------|
| 1 | 20.03 | 13.43 | 14.74 |
| 2 | 15.78 | 11.47 | 12.36 |
| 3 | 15.69 | 12.26 | 13.82 |
| 4 | 20.03 | 9.77 | 11.42 |
| 5 | 10.75 | 13.11 | 11.05 |

- Optimized prompts yield lower perplexity than baseline in 4/5 stories (story 5 is the exception)
- Both optimized and baseline reconstructions often achieve lower perplexity than the ground truth continuation, which the authors attribute to the "open-ended nature" of the original text

## Limitations

- Evaluation limited to only 5 short Aesop's Fables; unclear how the approach scales to longer, more complex narratives
- Human evaluation sample small (15 college students) with no inter-annotator agreement reported
- Story 5 shows baseline outperforming optimized on perplexity, suggesting the method is not uniformly effective
- N_iter = 5 was fixed without ablation; no analysis of how quality changes per iteration
- Annotation schema's predicate vocabulary is not formalized -- appears to emerge ad hoc from GPT-4
- No comparison to other automated annotation methods or dedicated NLP annotation tools
- StorySense corpus annotations described at high level but detailed schema not fully specified in main paper
- The -4 to 4 emotional scale for arc visualization is generated by GPT-4 without validation against human emotional arc annotations

## Testable Properties

- Iterative refinement should monotonically improve (or at least not degrade) reconstruction quality over iterations 1 through N_iter
- Optimized prompts should yield higher human relevance scores than baseline prompts for the same story
- Stories annotated with optimized prompts should reconstruct closer to the original (lower perplexity) than baseline
- High-frequency predicate tags (is_protagonist at 95%, is_antagonist at 80%) should appear consistently across diverse story types
- Emotional arc values should stay within [-4, 4] bounds

## Relevance to Project

**Medium relevance.** The paper's contribution is primarily a prompt-engineering technique for story *annotation* (analysis), not story *generation*. However, several aspects connect to the metanovel project:

1. **Annotation schema as generation scaffold:** The predicate-based annotation format (character relationships, initial conditions, significant events) could serve as an intermediate representation for story planning -- annotate existing stories to extract patterns, then use those patterns to plan new stories.

2. **Reconstruction-as-evaluation:** The core idea that "good annotations should enable story reconstruction" is a useful evaluation principle for any intermediate representation in a generation pipeline. If your outline/plan can't reconstruct the story, it's missing information.

3. **Story arc visualization:** The method for converting annotations to emotional/situational arcs (on a -4 to 4 scale) is a lightweight approach to arc visualization, though it relies entirely on GPT-4 judgment without calibration.

4. **Multi-agent iterative refinement pattern:** The Agent A (generator) / Agent B (critic via reconstruction) pattern is a specific instance of the generate-critique-revise loop seen in many papers in this collection (CritiCS, HoLLMwood, etc.), applied here to prompt optimization rather than content generation.

## Open Questions

- [ ] What does the full optimized prompt look like? (Only in supplementary Table 1, not in main paper)
- [ ] How does annotation quality change across iterations 1-5? Is there diminishing returns?
- [ ] Can the predicate schema be formalized into a fixed ontology for consistent cross-story annotation?
- [ ] How does this approach handle longer, more complex narratives (novels vs fables)?
- [ ] Is the StorySense corpus publicly available? (Paper doesn't provide a download link)
- [ ] How does the emotional arc visualization compare to dedicated sentiment/emotion analysis tools?

## Related Work Worth Reading

- Wu et al. (2023) - AutoGen: multi-agent conversation framework (the inspiration for this dual-agent architecture)
- Chaudhury et al. (2019) - Shmoop Corpus: stories with loosely aligned summaries (one of the source datasets)
- Du and Chilton (2023) - STORYWARS: collaborative story dataset with instruction tuning baselines

## Collection Cross-References

### Already in Collection
- **Chen_2023_AutoAgents** - Same first author (different Chen); AutoAgents dynamically generates specialized agents, while this paper uses a fixed two-agent setup for annotation
- **Chen_2024_HoLLMwood** - Same first author (different Chen); HoLLMwood uses multi-agent roles (Writer/Editor/Actor) for screenwriting, while this paper uses annotator/critic roles for annotation

### New Leads (Not Yet in Collection)
- Wu et al. (2023) - AutoGen framework: the foundational multi-agent conversation framework that inspired this work; relevant for understanding multi-agent coordination patterns
- Du and Chilton (2023) - STORYWARS: collaborative story dataset and instruction tuning baselines; potentially useful as a benchmark for collaborative story generation

### Supersedes or Recontextualizes
- None. This paper addresses annotation rather than generation and does not directly extend or correct any paper in the collection.
