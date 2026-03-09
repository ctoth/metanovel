# Finding Flawed Fictions: Evaluating Complex Reasoning in Language Models via Plot Hole Detection

**Authors:** Kabir Ahuja, Melanie Sclar, Yulia Tsvetkov
**Year:** 2025
**Venue:** CoLM 2025
**DOI/URL:** https://arxiv.org/abs/2504.11900
**Code:** https://github.com/kabirahuja2431/FlawedFictions

## One-Sentence Summary

This paper introduces FlawedFictionsMaker, an algorithm for controllably injecting plot holes (continuity errors) into human-written stories, and uses it to create a benchmark (FlawedFictions) that reveals frontier LLMs struggle significantly at detecting narrative inconsistencies, especially as story length increases.

## Problem Addressed

Existing language understanding benchmarks focus on surface-level comprehension and fail to capture the nuanced reasoning abilities required for deep narrative understanding--specifically state tracking, commonsense and pragmatic reasoning, and theory of mind. There was no high-quality, contamination-resistant benchmark for evaluating LLMs on plot hole detection in realistic narrative contexts.

## Key Contributions

- **FlawedFictionsMaker algorithm**: A 5-stage pipeline for automatically generating controlled continuity errors in existing stories (three-act extraction, proposition extraction/scoring, counterfactual story generation, story patching, filtering with human verification)
- **FlawedFictions benchmark**: 414 examples (207 positive with plot holes, 207 negative originals) of short stories averaging 731 words, from Project Gutenberg classical fairy tales/myths/legends/historical fiction
- **FlawedFictionsLong benchmark**: 200 examples of longer stories (1,200-4,000 words, avg 2,703 words) from FairyTaleQA
- **Two evaluation tasks**: Binary classification (is there a plot hole?) and two-way localization (identify error sentences and contradicted sentences)
- **CEEval-Full metric**: A combined metric for localization that first checks classification correctness, then checks if predicted sentence sets overlap with ground truth
- **Key finding**: Even best models barely match human performance on short stories; on longer stories all models approach random-level on classification
- **LLM generation analysis**: LLM-based story summarization and contemporary adaptation produce 50-100%+ more detectable plot holes than human-written originals

## Methodology

### FlawedFictionsMaker Pipeline (5 Stages)

1. **Three Act Structure Extraction**: Divide story $f$ into Act One ($A_1$, setup), Act Two ($A_2$, conflict), Act Three ($A_3$, climax/resolution) using LLM prompting: $\{A_1, A_2, A_3\} \leftarrow \text{ThreeActExtract}(f)$

2. **Proposition Extraction and Scoring**: Extract propositions from Act 1 about characters (foreground) and setting (background): $\{\phi_1, \phi_2, \ldots\} \leftarrow \text{PropExtract}(A_1)$. Score each proposition's relevance to Acts 2 and 3 on a 4-point Likert scale: $s_\phi \leftarrow \text{PropScore}(\phi; A_1, A_2, A_3)$. Retain only moderately important propositions ($s_\phi \in \{2, 3\}$).

3. **Counterfactual Story Generation**: Rewrite the story while negating an original proposition $\phi$: $A_1^{\neg\phi} \cdot A_2^{\neg\phi} \cdot A_3^{\neg\phi} \leftarrow \text{Counterfact}(\phi, A_1, A_2, A_3)$

4. **Re-building Story ("Patching")**: Create a patched story with a potential continuity error by concatenating original Act 1 with counterfactual Acts 2 and 3: $f^{\text{patch}} := A_1 \cdot A_2^{\neg\phi} \cdot A_3^{\neg\phi}$

5. **Filtering**: Remove cases where $A_2 = A_2^{\neg\phi}$ or $A_3 = A_3^{\neg\phi}$ (no actual change), or where too many edits (>5 changes). Run an LLM quality filter using self-consistency (retain if model predicts error in 4+ of 5 completions). Human verification as final step (70% acceptance rate).

**LLM used**: GPT-4o for all steps except counterfactual story generation (GPT-4-turbo performed better there).

## Key Equations

### Definition 2.1 (Continuity Error)

$$
\text{isTrue}(f, \mathcal{F} \setminus \{\phi_e\}) \implies \text{isTrue}(f, \neg\phi_e)
$$

Where: $\mathcal{F} = \{\phi_1, \ldots, \phi_n\}$ is the set of propositions true in story $f$, and $\phi_e$ is a proposition associated with a continuity error if using all other propositions except $\phi_e$ we can conclude $\neg\phi_e$.

### Definition A.1 (Extended, incorporating reader beliefs)

$$
\text{isTrue}(f, \mathcal{F} \setminus \{\phi_e\}) \wedge \text{isTrue}(f, \text{TF}(\mathcal{F} \setminus \{\phi_e\})) \implies \text{isTrue}(f, \neg\phi_e)
$$

Where: $\text{TF}(\mathcal{F})$ is the set of propositions from the reader's belief world that are non-vacuously true given $\mathcal{F}$ in the story.

### CEEval-Full (Continuity Error Evaluation Full)

A two-step metric: (1) Check if model correctly classifies error exists, (2) if yes, check if predicted $S_\text{Error}$ and $S_\text{Contr}$ sentence sets each contain at least one sentence from ground truth. Score is 0 if classification is wrong.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| FlawedFictions dataset size | - | examples | 414 | - | 207 positive + 207 negative |
| FlawedFictions avg story length | - | words | 731.81 | 132-1236 | StdDev: 225.51 |
| FlawedFictionsLong dataset size | - | examples | 200 | - | 97 positive + 103 negative |
| FlawedFictionsLong avg story length | - | words | 2703 | 1200-4000 | - |
| Proposition relevance threshold | $s_\phi$ | Likert | - | {2, 3} | Filter out 1 (irrelevant) and 4 (too central) |
| Max counterfactual edits | - | changes | - | <=5 | More edits = more errors in generation |
| Self-consistency threshold | - | count | 4/5 | - | Must predict error in 4 of 5 completions |
| FlawedFictionsMaker acceptance rate | - | % | 70% | - | Post human verification |
| Evaluation temperature | - | - | 0.5 | - | For all non-reasoning models |
| Max tokens (standard) | - | tokens | 4096 | - | For non-reasoning models |
| Max tokens (reasoning) | - | tokens | 8192 | - | For o1, o3-mini, Claude 3.7 w/ thinking |
| Verifier max samples | - | count | 5 | - | Generator-verifier loop cap |
| Human annotators (verification) | - | people | 19 | - | Prolific platform, $12/hr + bonuses |
| Human annotators (benchmarking) | - | people | 9 | - | UW undergrad English majors |

## Implementation Details

- **Story source for FlawedFictions**: Project Gutenberg, keywords "fairytales" and "short stories", retained only stories <1200 words
- **Story source for FlawedFictionsLong**: FairyTaleQA dataset (Xu et al., 2022), stories 1200-4000 words
- **Proposition extraction**: Only from Act 1 (setup) to control where the established fact appears and where it gets contradicted
- **Negative examples**: Original unmodified stories (1:1 ratio with positives)
- **Plot hole types covered**: Continuity errors (most general form--subsumes out of character behavior and impossible events as they break established character traits/settings)
- **Plot hole types NOT covered**: Factual errors, unresolved storylines (different taxonomy items)
- **Entailment baseline**: DeBERTa-v3-large fine-tuned on MNLI (91% MNLI dev accuracy), examines all ordered sentence pairs for contradictions

### Prompting strategies evaluated:
- Vanilla: Task description + output format
- Few-shot: Vanilla + 2 examples (1 positive, 1 negative)
- Chain-of-thought (CoT): Vanilla + scratchpad analysis first
- Best performer: CoT for classification, vanilla/few-shot varies by model

## Figures of Interest

- **Fig 1 (page 2):** FlawedFictionsMaker pipeline diagram showing the 5-stage process from original story to patched story with plot hole, plus the binary and localization evaluation tasks
- **Fig 2 (page 8):** Continuity error detection rates for LLM-generated stories (summarization and contemporary adaptation tasks)--shows 50-100%+ increase over human-written originals
- **Table 1 (page 7):** Performance of all models on FlawedFictions (1a) and FlawedFictionsLong (1b)--Claude 3.5 Sonnet is best at 0.76 accuracy / 0.67 CEEval-Full on short, while o1 is best at 0.61/0.53 on long
- **Table 2 (pages 17-18):** Plot hole type taxonomy with real-world examples (Sherlock Holmes, Citizen Kane, Little Red Riding Hood, Titanic, Dark Knight Rises, Game of Thrones)

## Results Summary

### FlawedFictions (short stories, avg 731 words)
- **Best model**: Claude 3.5 Sonnet: 0.76 accuracy, 0.67 CEEval-Full (with verifier: 0.74 acc, 0.68 CEEval-Full)
- **Human performance**: 0.76 accuracy, 0.68 CEEval-Full
- Most open-weight models (Llama-3.3-70B, Llama-3.1-8B, DeepSeek-R1-Qwen-32B, Qwen2.5-32B) perform near random baseline (0.50 accuracy)
- GPT-4o: 0.64 accuracy, 0.58 CEEval-Full
- o1 (Low): 0.71 accuracy, 0.65 CEEval-Full

### FlawedFictionsLong (longer stories, avg 2703 words)
- **Best model**: o1 (Medium): 0.61 accuracy, 0.53 CEEval-Full
- **Almost all models near random level** on classification
- Sharp performance degradation from FlawedFictions to FlawedFictionsLong across all models

### Reasoning models finding
- Extra test-time compute provides **minimal gains** and sometimes **hurts** performance
- Increasing reasoning effort from low to high *drops* CEEval-Full for both o1 and o3-mini
- Reasoning models tend to persist on wrong hypotheses

### LLM Generation Consistency (Section 6)
- **Summarization**: 50%+ increase in plot holes vs originals (best: GPT-4o at 0.45 vs 0.31 baseline)
- **Contemporary adaptation**: 100%+ increase (best: Claude 3.5 Haiku at 0.27 vs 0.14 baseline; worst: GPT-4o-mini at 0.59 vs 0.14 baseline)

### Common LLM mistakes on plot hole detection
1. Misinterpreting character motivations/behavior (e.g., deceptive behavior seen as inconsistency)
2. Wrongly tracking entity states (miscounting characters, misreading timeline)
3. Failing to understand genre conventions (fantastical elements in fairy tales flagged as logical inconsistencies)
4. Misinterpreting/overinterpreting established rules or plot points

## Limitations

- Focus on continuity errors only; does not cover all plot hole types (factual errors, unresolved storylines)
- Stories are relatively short (max ~4000 words); real novels/films have much longer narratives
- 4 of 5 pipeline stages use LLMs, which can introduce errors (mitigated by human verification)
- Counterfactual reasoning (Step 3) is known to be difficult for LLMs
- Only classical/fairy tale genre stories; unclear how findings generalize to other genres
- FlawedFictionsLong consists entirely of fairy tales

## Testable Properties

- **Accuracy lower bound**: Any model performing at or below 0.50 accuracy on the balanced FlawedFictions dataset is no better than random guessing
- **Length degradation**: For any model, accuracy on FlawedFictionsLong should be <= accuracy on FlawedFictions (established empirically for all tested models)
- **Proposition relevance filtering**: Retaining only $s_\phi \in \{2, 3\}$ should produce more natural and non-trivial plot holes than $s_\phi = 1$ (trivial, no impact) or $s_\phi = 4$ (too central, makes story nonsensical)
- **Self-consistency threshold**: Higher threshold (e.g., 5/5 vs 4/5) should increase precision but decrease recall of valid plot holes
- **LLM generation consistency**: Stories generated by LLMs (summarization, adaptation) should have higher plot hole detection rates than the original human-written source stories
- **Entailment baseline should fail**: Sentence-pair entailment models should perform near-zero on CEEval-Full because contradictions require full story context, not isolated sentence pairs

## Relevance to Project

This paper is directly relevant to the metanovel project in two ways:

1. **Consistency evaluation for generated narratives**: The FlawedFictions benchmark and the FlawedFictionsMaker pipeline provide a practical framework for evaluating whether LLM-generated stories contain continuity errors. The continuity error detection rate metric (Section 6) is directly applicable for quality-checking story generation output.

2. **Understanding LLM narrative reasoning limitations**: The finding that all frontier LLMs struggle with plot hole detection in stories >1200 words, and that reasoning tokens don't help, provides important constraints for designing multi-agent story generation systems. Systems need explicit state tracking and consistency checking mechanisms rather than relying on LLM reasoning alone.

3. **Plot hole injection as adversarial testing**: The FlawedFictionsMaker algorithm could be adapted to test story generation systems' consistency checking pipelines.

## Open Questions

- [ ] Would the FlawedFictionsMaker pipeline work on novel-length texts? Current max is ~4000 words.
- [ ] How do the findings change with more recent models (GPT-4.5, Claude 4, etc.)?
- [ ] Could FlawedFictionsMaker-style synthetic data be used to train better consistency-checking models?
- [ ] How does genre affect plot hole detection? Only fairy tales/classical fiction tested.
- [ ] What is the relationship between story planning quality and plot hole frequency in LLM-generated stories?

## Related Work Worth Reading

- Ryan (2009) - "Cheap plot tricks, plot holes, and narrative design" - foundational taxonomy of plot hole types in narratives
- Lewis (1978) - "Truth in fiction" - possible worlds theory for reasoning about fictional propositions
- Mirowski et al. (2023) - "Co-writing screenplays and theatre scripts with language models" - LLM narrative consistency issues identified by industry professionals
- Sprague et al. (2024) - MuSR: Testing chain-of-thought with multistep soft reasoning, including murder mystery narratives
- Davids (2022) - Symbolic approach to identifying plot holes via event simulation
- Tian et al. (2024) - "Are large language models capable of generating human-level narratives?" - narrative quality evaluation including structural diversity

## Collection Cross-References

### Already in Collection
- **Xie_2024_SuspensefulStoriesPlanning** - Xie et al. (2023) cited as evidence that LLM stories score competitively with humans on fluency/coherence but lack structural diversity
- **Yang_2024_StoryEvaluationSurvey** - Relevant as the comprehensive evaluation survey; FlawedFictions adds plot hole detection as a new evaluation dimension not covered in that survey
- **Yi_2025_SCORE** - SCORE addresses narrative consistency detection/resolution via state tracking and RAG; FlawedFictions provides a benchmark to evaluate such consistency-checking systems

### Now in Collection (previously listed as leads)
- [[Mirowski_2023_CoWritingScreenplays]] — LLM co-writing evaluated by industry professionals; professionals identified consistency issues that FlawedFictions now quantifies systematically

### New Leads (Not Yet in Collection)
- Ryan (2009) - "Cheap plot tricks, plot holes, and narrative design" - foundational plot hole taxonomy
- Lewis (1978) - "Truth in fiction" - possible worlds theory for fictional truth
- Sprague et al. (2024) - MuSR benchmark: multistep soft reasoning over narratives
- Qin et al. (2019) - Counterfactual story reasoning and generation

### Supersedes or Recontextualizes
- **Yi_2025_SCORE**: FlawedFictions provides quantitative evidence for the problem SCORE tries to solve -- LLMs produce 50-100%+ more plot holes than humans. SCORE's state tracking approach is validated as necessary by FlawedFictions' finding that LLMs cannot self-detect inconsistencies.
