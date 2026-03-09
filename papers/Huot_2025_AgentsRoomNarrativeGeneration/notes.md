# Agents' Room: Narrative Generation through Multi-step Collaboration

**Authors:** Fantine Huot, Reinald Kim Amplayo, Jennimaria Palomaki, Alice Shoshana Jakobovits, Elizabeth Clark, Mirella Lapata
**Year:** 2025
**Venue:** ICLR 2025
**DOI/URL:** https://arxiv.org/abs/2410.02603

## One-Sentence Summary
Proposes a multi-agent framework (Agents' Room) that decomposes fiction writing into planning and writing subtasks handled by specialized LLM agents communicating through a shared scratchpad, along with a new dataset (Tell Me A Story) and evaluation framework for long narratives.

## Problem Addressed
LLMs show promise for story writing but rely heavily on intricate prompting and struggle with maintaining consistent narrative, tone, and factual accuracy over long texts. Existing methods treat story generation as a monolithic task or use complex prompt chains. There is also a lack of high-quality datasets with complex writing prompts paired with human-written stories, and no evaluation frameworks designed specifically for assessing long narrative quality.

## Key Contributions
- **Agents' Room framework:** A multi-agent generation framework inspired by narrative theory that decomposes writing into planning agents (Conflict, Character, Setting, Plot) and writing agents (Exposition, Rising Action, Climax, Falling Action, Resolution) coordinated by a central orchestrator through a shared scratchpad
- **Tell Me A Story dataset:** A high-quality dataset of 230 complex writing prompts with human-written long-form stories (avg 1,498 target tokens, 113 input tokens), collected through writing workshops with 28 writers over 3-4 week cycles
- **Evaluation framework:** Both human evaluation (pairwise preferences across Plot, Creativity, Development, Language Use) and an LLM-based evaluator that correlates significantly with human judgments (Spearman rho=0.62 by system, rho=0.41 by item)
- **Synthetic data generation via distilled backtranslation:** Method to generate training data for specialized agents by reverse-engineering agent outputs from existing stories

## Methodology

### Framework Architecture
The framework has three core components:

1. **Agents:** Each agent `a` is a specialized model mapping `f: V* -> V*` (text in, text out). Can be an LLM (zero-shot prompted or fine-tuned), a deterministic function, or a human.

2. **Scratchpad:** A shared memory `s` initialized with the writing prompt `x`. Updated after each agent call: `s_{t+1} = (s_t; (l_t, y_t))` where `l_t` is the agent's label and `y_t` its output. Agents can reference and parse specific portions by label.

3. **Orchestrator:** A central controller `o: V* x A* -> A` that determines which agent to call next based on the current scratchpad state. Modeled as a Markov process. Can be deterministic, learned, or arbitrarily complex.

### Agent Types
- **Planning agents:** Generate intermediate content written to the scratchpad but NOT included in final output. For fiction: CONFLICT, CHARACTER, SETTING, PLOT.
- **Writing agents:** Generate sections of the final output AND write to scratchpad. For fiction: EXPOSITION, RISING ACTION, CLIMAX, FALLING ACTION, RESOLUTION. Final output is the concatenation of all writing agent outputs.

### Orchestrator Order (Deterministic)
Planning: [CONFLICT] -> [CHARACTER] -> [SETTING] -> [PLOT]
Writing: [EXPOSITION] -> [RISING ACTION] -> [CLIMAX] -> [FALLING ACTION] -> [RESOLUTION]

### Agent Training
- Zero-shot prompting (ZS): Each agent gets a specific prompt template formatting the scratchpad
- Fine-tuning (FT): LoRA fine-tuning (rank 4, lr=1e-6, 250 steps, batch 16) on synthetically generated data
- Synthetic data: Generated via "distilled backtranslation" -- a teacher model (Gemini Ultra) reverse-engineers agent outputs from existing prompt+story pairs

### Implementation
- Backbone: Gemini 1.5 Flash for all agents
- Input lengths: {1024, 2048, 4096, 8192} tokens depending on scratchpad size
- Target token length: 4,096

## Key Equations

**Scratchpad update:**
$$s_{t+1} \leftarrow (s_t; (l_t, y_t))$$

**Orchestrator:**
$$o: \mathcal{V}^* \times \mathcal{A}^* \rightarrow \mathcal{A}$$

**Final output (writing agents only):**
$$y \leftarrow (y; y_t) \text{ if } \text{type}(a_t) = \text{writing}$$

## Parameters
| Parameter | Value |
|---|---|
| Backbone model | Gemini 1.5 Flash |
| Teacher model (synthetic data) | Gemini Ultra |
| LLM evaluator | Gemini 1.5 Pro |
| LoRA rank | 4 |
| LoRA learning rate | 1e-6 |
| Fine-tuning steps | 250 |
| Batch size | 16 |
| Checkpoint interval | 20 steps |
| Target output tokens | 4,096 |
| Planning agents | 4 (Conflict, Character, Setting, Plot) |
| Writing agents | 5 (Exposition, Rising Action, Climax, Falling Action, Resolution) |
| Dataset size | 123 train / 52 val / 55 test |

## Implementation Details
- Each agent modeled as an LLM with a specific prompt template that formats the scratchpad into an appropriate input
- Scratchpad formatting and prompt templates provided in Appendix B and C
- Agents are called independently (no inter-agent dependencies beyond scratchpad), allowing mix-and-match of zero-shot and fine-tuned agents
- Writing agents generate the story section-by-section, naturally producing longer outputs than single-call baselines
- The deterministic orchestrator was chosen for simplicity given strong narrative theory priors; future work could explore learned orchestrators

## Results Summary

### Surface Metrics (Table 2)
- AR (Agents' Room) with writing agents produces substantially longer stories (~3,000+ words) than E2E baselines (~1,200 words) and humans (~1,400 words)
- AR stories have more dialogue (more paragraphs)
- Human stories have higher unique word ratio and less trigram repetition
- AR systems have lowest prompt overlap, deviating most creatively from the prompt

### Human Evaluation (Figure 3a)
- Human-written stories strongly preferred over all machine systems across all dimensions
- AR plan+write (especially AR_FT) preferred over E2E baselines across all dimensions
- AR write-only variants also perform well
- AR plan-only variants underperform (the single FINALIZER agent is too simplistic)

### LLM Evaluation (Figure 3b)
- LLM evaluator rankings correlate significantly with human rankings (Spearman rho=0.62 by system)
- Highest agreement on Development (rho=0.83) and Creativity (rho=0.85)
- LLM evaluator is 90.2% self-consistent

### Key Findings
- Fine-tuned agents outperform zero-shot agents, validating the synthetic data approach
- Collaboration (planning + writing) outperforms specialization alone (writing only)
- The performance gap between machine and human writing remains significant, especially in language use
- Writing agents help produce longer stories by generating section-by-section

## Limitations
- Stories generated are still notably inferior to human-written ones across all quality dimensions
- The deterministic orchestrator is a simplification; learned orchestrators could improve quality
- Dataset is small (230 examples) and skewed toward science fiction and fantasy genres
- Output length is constrained by the backbone model's training data distribution (mostly shorter outputs)
- Generative models may perpetuate biases and produce stereotypical content
- Evaluation is inherently subjective; inter-annotator agreement (kappa=0.46) is moderate
- The framework was only tested with Gemini models

## Relevance to Metanovel
This paper is directly relevant to Metanovel's multi-agent narrative generation architecture:

1. **Planning/Writing agent decomposition:** The separation of planning agents (conflict, character, setting, plot) from writing agents (exposition through resolution) maps naturally to a narrative pipeline. Metanovel could adopt or extend this agent taxonomy.

2. **Scratchpad as shared memory:** The scratchpad mechanism for inter-agent communication is a clean, simple approach that avoids complex message-passing. It could serve as a model for Metanovel's context management between generation stages.

3. **Narrative theory grounding:** The use of Freytag's dramatic structure (exposition, rising action, climax, falling action, resolution) as a basis for writing agent specialization provides a principled decomposition. Metanovel could explore alternative narrative structures (e.g., Kishōtenketsu, in medias res).

4. **Evaluation framework:** The four-dimension evaluation rubric (Plot, Creativity, Development, Language Use) and the LLM-based evaluator design could be directly adopted for Metanovel's quality assessment.

5. **Synthetic data generation:** The distilled backtranslation approach for training specialized agents is a practical technique if Metanovel needs to fine-tune component models.

6. **Tell Me A Story dataset:** Available at https://github.com/google-deepmind/tell_me_a_story - could serve as a benchmark or training source.

## Open Questions
- [ ] How does the framework scale to much longer narratives (novel-length)? The paper only tests 1,000-2,000 token stories.
- [ ] Could a learned orchestrator (e.g., RL-trained) significantly improve over the deterministic ordering?
- [ ] How would different narrative structures (beyond Freytag's pyramid) affect output quality?
- [ ] Can the planning agents be made interactive (human-in-the-loop editing of scratchpad between stages)?
- [ ] What is the quality ceiling if using a more capable backbone model (e.g., GPT-4, Claude)?
- [ ] How does the framework handle genre-specific requirements beyond sci-fi/fantasy?

## Related Work Worth Reading
- Chakrabarty et al. (2024a) - "Art or artifice? Large language models and the false promise of creativity" (CHI '24) - human study on LLM creativity limitations
- Chakrabarty et al. (2024b) - Creativity support with LLMs for professional writers
- Chhun et al. (2022) - "Of human criteria and automatic metrics: A benchmark of the evaluation of story generation" (COLING) - evaluation benchmark
- Chhun et al. (2024) - "Do language models enjoy their own stories?" - LLM-based story evaluation
- Bai et al. (2024) - "Longwriter: Unleashing 10,000+ word generation from long context LLMs"
- Yang et al. (2022, 2023) - Planning strategies for story generation
- Bohnet et al. (2024) - Side-by-side LLM evaluation methodology

## Collection Cross-References

### Already in Collection
- **Yang_2022_Re3** -- cited as a key iterative long-form generation baseline. Re3's monolithic Plan module is what Agents' Room decomposes into multiple specialized planning agents.

### Now in Collection (previously listed as leads)
- **Yang_2022_Re3** -- Re3: Generating longer stories with recursive reprompting and revision (EMNLP 2022). Modular pipeline (Plan, Draft, Rewrite, Edit) for 2000-2500 word stories. 14% coherence and 20% relevance improvement over baselines. Agents' Room evolves Re3's architecture by decomposing planning into specialized agents and writing into narrative-theory-grounded stages.

### Now in Collection (previously listed as leads)
- **Yang_2023_DOC** — DOC: hierarchical outline control for story coherence (ACL 2023). THE most-cited baseline; Agents' Room's multi-agent decomposition can be seen as distributing DOC's single outliner across specialized planning agents.
- **Park_2023_GenerativeAgents** — Generative agents: foundational LLM agent architecture with memory stream, reflection, and planning. Provides the character-agent blueprint that Agents' Room's writing agents could adopt for character-driven narrative generation.
- **Chhun_2022_HANNA** — HANNA benchmark: 6-criteria evaluation framework for story generation. The evaluation dimensions map to what Agents' Room's LLM-based evaluator measures.
- **Zhou_2023_RecurrentGPT** — RecurrentGPT: LSTM-like recurrence via natural language for arbitrarily long text. Alternative to Agents' Room's multi-agent approach for long-form generation.

### Now in Collection (previously listed as leads)
- [[Hong_2024_MetaGPT]] — MetaGPT: multi-agent LLM framework with SOP-based role specialization (ICLR 2024); MetaGPT's structured communication via artifacts parallels Agents' Room's shared scratchpad, but MetaGPT uses publish-subscribe filtering while Agents' Room uses a shared workspace

### Supersedes or Recontextualizes
- None identified. This paper complements existing collection entries rather than superseding them.

### Conceptual Links (not citation-based)
- **Liu_2026_NarrativeTheoryLLMSurvey** — (Strong) Liu's survey identifies multi-agent narrative generation as the emerging paradigm and maps systems to Genette's fabula/discourse/narration levels. Agents' Room is the most theory-grounded example in the collection, with planning agents operating at the fabula level and writing agents at the discourse level, directly exemplifying the decomposition Liu's taxonomy prescribes.
