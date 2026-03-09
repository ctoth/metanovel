# HoLLMwood: Unleashing the Creativity of Large Language Models in Screenwriting via Role Playing

**Authors:** Jing Chen, Xinyu Zhu, Cheng Yang, Chufan Shi, Yadong Xi, Yuxiang Zhang, Junjie Wang, Jiashu Pu, Rongsheng Zhang, Yujiu Yang, Tian Feng
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2406.11683), cs.CL
**DOI/URL:** https://arxiv.org/abs/2406.11683

## One-Sentence Summary

HoLLMwood provides a multi-agent screenwriting framework with three LLM roles (Writer, Editor, Actors) that uses iterative feedback-revision and character role-playing to generate higher-quality screenplays than plan-then-write or outline-based baselines.

## Problem Addressed

LLMs struggle to produce high-quality creative writing (specifically screenplays) with simple prompting guidelines. Generated dialogues and characters tend to be robotic and boring, lacking the vivid characterization and engaging interactions that human screenwriters achieve through iterative drafting, editorial feedback, and deep character empathy.

## Key Contributions

- Experimental evidence that LLMs fall short in producing literary works under simple guidelines, particularly struggling with vivid characters and engaging plots with natural dialogues
- A fully automated multi-agent screenwriting framework (HoLLMwood) with three roles: Writer, Editor, and Actors, mimicking the human creative process
- A novel role-playing mechanism where LLMs act as characters (Actors) to enrich dialogues and interactions from a first-person perspective
- Pairwise evaluation using GPT-4 showing HoLLMwood substantially outperforms Plan-then-Write and DOC-screen baselines on coherence, relevance, interestingness, and overall quality

## Methodology

### Three-Stage Pipeline

**Stage 1: Plot Planning (Sec 2.1)**
1. **Character Design**: Writer designs 3-6 characters from the preliminary storyline, each with a name and introduction (background, personality, goals, motivations, conflicts, relationships)
2. **Outline Formulation**: Writer creates a two-level hierarchical outline (top-level plots with subplots beneath). Each top-level plot/subplot has: Plot description, Scene, Characters. Uses HTML-style XML tags for structured output
3. **Feedback/Revision-based Polishing**: Editor provides iterative feedback on characters and outline. Maximum 2 feedback rounds. Editor can respond "None" to stop. Feedback evaluates:
   - Character alignment with storyline
   - Character engagement and audience resonance
   - Outline conflict with storyline/characters
   - Plot coherence and consistency
   - Whether plots form an interesting, engaging story
   - Whether outline has a clear ending

**Stage 2: Story Expansion (Sec 2.2)**
1. **Coherence Maintaining**: Each subplot is expanded into a full chapter. To maintain coherence, the nearest $n$ chapters preceding the current subplot are included as context (n=1 in experiments). Also includes unexpanded subplots as additional context
2. **Context includes**: plot, scene, character introductions for involved characters, previous plot points, the closest previous expanded chapter, whether current plot is last (for clear ending)

**Stage 3: Screenplay Generation (Sec 2.3)**
1. **Script Drafting**: Writer adapts each chapter into an episode script draft with standard screenplay format:
   - Scene Heading (location, time of day: INT./EXT., specific location, DAY/NIGHT)
   - Character Performance events (character name + performance as simple declarative sentences)
2. **Role-Playing**: LLMs are cast as Actors who play specific characters:
   - Each actor is initialized with character introduction + interaction history with other characters
   - Actors are immersed in the scene sandbox
   - Each event in the script draft becomes a "performance guide"
   - Actors transform performance guides into detailed performances with four components:
     - Character (character name)
     - Action (visual description, present tense)
     - Parenthetical (tone, expression, direction)
     - Dialogue (concise, powerful movie-style lines)
   - Role-playing is carried out sequentially, event by event
   - All episode scripts together form the complete screenplay

### Structured Output Format

All communication between agents uses XML-like tags:
- Characters: `<characters><character_1><full_name>...</full_name><character_introduction>...</character_introduction></character_1>...</characters>`
- Outline: `<outline><plot_1>...<plot_1a>...</plot_1a><plot_1b>...</plot_1b></plot_1></outline>`
- Editor feedback: `<advice>...</advice>` (or `<advice>None</advice>` to stop)
- Script draft: `<script_draft><scene_heading>...</scene_heading><character_performance><character>...</character><performance>...</performance></character_performance>...</script_draft>`
- Actor performance: `<detailed_performance><character>...</character><action>...</action><parenthetical>...</parenthetical><dialogue>...</dialogue></detailed_performance>`

## Key Equations

No mathematical equations in this paper. The approach is entirely prompt-engineering based.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of characters | - | count | 3-6 | 3-6 | Per story; fewer leads to limited interactions |
| Outline hierarchy levels | - | count | 2 | fixed | Top-level plots + subplots (unlike DOC's 3 levels) |
| Max feedback rounds | - | count | 2 | 0-2 | For character/outline polishing; editor can stop early with "None" |
| Context window (n) | n | chapters | 1 | 1+ | Number of nearest preceding chapters for coherence |
| Temperature | - | - | 1 | fixed | For all generation |
| top_p | - | - | 0.999 | fixed | For all generation |
| Storyline length | - | words | ~120 | 67-203 | Preliminary storyline input |
| Output length | - | words | ~5000 | 4545-7228 | Full screenplay per storyline (varies by genre) |
| Cost per screenplay (gpt-4) | - | USD | ~5.6 | - | Cost estimate |
| Cost per screenplay (gpt-3.5-turbo-16k) | - | USD | ~1.2 | - | Cost estimate |
| Genres tested | - | - | 6 | fixed | Crime, Drama, Horror, Romance, Sci-Fi, Comedy |
| Examples per genre | - | count | 10 | fixed | 60 total for evaluation |

## Implementation Details

### Backbone Models
- Primary evaluation: gpt-3.5-turbo-16k-0613 and gpt-4-0613
- Judge model: gpt-4-32k-0613
- Open-weight models tested: Llama-2-7b-hf, Llama-2-13b-hf (high failure rates: 38-85% depending on stage)

### Role Separation
- Each LLM role (Writer, Editor, Actor) has its own system prompt and user prompt
- Writer has separate prompts for each stage: character design (Table 11), outline generation (Table 13), story expansion (Table 17), script drafting (Table 18)
- Editor has separate prompts for character feedback (Table 12) and outline feedback (Table 14)
- Actor has a single prompt that adapts based on the current event (Table 19)
- Continued feedback prompts for editor on revised content (Tables 15, 16)

### Prompt Engineering
- HTML-style XML tags for structured output parsing
- In-context examples provided (e.g., for script drafting in Table 18, for role-playing in Table 19)
- System prompts establish the Hollywood professional persona
- Strict format adherence instructions in all prompts

### Evaluation Methodology
- Pairwise comparison using GPT-4 as judge
- Screenplays segmented by top-level plots (~1500 words per comparison) to fit context
- Four evaluation dimensions with specific criteria (Table 21):
  1. **Coherence**: plot structure, character description, scene transitions, setup consistency
  2. **Relevance**: relationship between top-level plots and final screenplays
  3. **Interestingness**: originality, unexpectedness of plots, depth of characters, vividness of dialog
  4. **Overall Quality**: synthesis of coherence, relevance, and interestingness
- Position bias mitigation: results presented as Win/Lose/Tie percentages

### Open-Weight Model Limitations
- Llama-2-7b-hf: Stage 1 failure rate 45%, Stage 2: 58.3%, Stage 3: 85%
- Llama-2-13b-hf: Stage 1: 38.3%, Stage 2: 48.3%, Stage 3: 78.3%
- Main cause: models fail to follow output format instructions with very long context

## Figures of Interest

- **Fig 1 (page 0):** Overview diagram of HoLLMwood pipeline showing all three stages with data flow
- **Fig 2 (page 2):** Plot planning example showing character design, outline formulation, and editor feedback (highlighted in yellow/green)
- **Fig 3 (page 2):** Story expansion example showing how story chapters are expanded from outline with highlighted expansions from input
- **Fig 4 (page 3):** Screenplay generation example showing script draft (left), screenplay with role-playing (middle), and actor context (right)
- **Table 1 (page 5):** Main results - pairwise comparison between HoLLMwood and baselines
- **Table 2 (page 5):** Ablation on feedback rounds (R0, R1, R2) for characters and outline
- **Table 3 (page 5):** Impact of role-playing (with vs without)
- **Table 7 (page 7):** Qualitative comparison of character performances with and without role-playing

## Results Summary

### Main Results (Table 1)
- HoLLMwood wins overwhelmingly vs Plan-then-Write across all 4 dimensions with both gpt-3.5-turbo and gpt-4 backbones
- HoLLMwood wins vs DOC-screen on relevance, interestingness, and overall quality; near-tie on coherence
- Stronger backbone (gpt-4) yields higher win rates

### Ablation: Feedback-Revision (Table 2)
- R1 (1 round feedback) vastly outperforms R0 (no feedback) on all metrics
- R2 (2 rounds) further improves over R1 on characters; marginal gain on outlines
- Feedback improves not just coherence/relevance but also interestingness

### Ablation: Role-Playing (Table 3)
- Adding role-playing improves all four dimensions substantially
- Largest improvement is in interestingness (89.2 vs 89.2 wins with gpt-3.5; 77.6 vs 77.6 wins with gpt-4)
- Role-playing contributes most to interestingness

### Screenplay Length (Table 4)
- HoLLMwood generates ~5000 word screenplays (similar to baselines)
- Length varies by genre: Horror longest (7228 words gpt-3.5), Comedy shortest (3779 words gpt-3.5)

### Cost
- ~$5.6 per screenplay with gpt-4, ~$1.2 with gpt-3.5-turbo-16k

## Limitations

- Dependent on proprietary LLMs (GPT-3.5/GPT-4); open-weight models (Llama-2) have high failure rates (38-85%) due to format-following issues with long context
- Evaluation only uses LLM-based pairwise comparison (no human evaluation reported)
- Framework designed for English-language screenplays only
- Generated stories may not perform as well in other languages
- No explicit mechanism for controlling content safety beyond GPT's built-in guardrails
- Screenplay length (~5000 words) is relatively short for real-world production use
- The paper acknowledges concerns about generating harmful or misleading content

## Testable Properties

- Adding feedback rounds (R0 -> R1 -> R2) must monotonically increase or maintain win rates on all quality dimensions
- Role-playing must improve interestingness more than any other dimension
- The number of generated characters must be between 3 and 6
- Each subplot must reference only characters from the character list (character name consistency)
- Outline structure must be parseable as valid two-level hierarchy (plot -> subplot)
- Editor feedback must either be constructive advice or the stop signal "None"
- Actor performances must include only characters from the involved_characters list for that scene
- Script drafts must begin with exactly one Scene Heading before Character Performances
- Each detailed_performance must have the Character component; Action/Parenthetical/Dialogue can be empty but must be present

## Relevance to Project

This paper is directly relevant to the metanovel project's multi-agent narrative generation architecture. Key takeaways:

1. **Role decomposition**: The Writer/Editor/Actor separation maps well to multi-agent story generation. The Editor provides quality control through iterative feedback, while Actors provide character depth through first-person role-playing.

2. **Iterative feedback-revision**: The polishing loop with a maximum number of iterations and an explicit "None" stop signal is a practical pattern for implementing quality control in generation pipelines.

3. **Structured output with XML tags**: The use of HTML-style XML tags for inter-agent communication provides a practical format for structured data exchange between agents.

4. **Two-level outline hierarchy**: The paper finds that two levels (plots + subplots) works better than DOC's three levels for screenwriting. This informs outline granularity decisions for story generation.

5. **Role-playing for character enrichment**: Casting LLMs as characters who perform in first person produces notably more vivid dialogues and interactions than third-person generation. This is a transferable technique for any narrative generation system.

6. **Coherence through context windowing**: Including only the nearest n=1 preceding chapters plus unexpanded subplot summaries balances coherence with context length constraints.

## Open Questions

- [ ] Would the role-playing mechanism transfer to prose fiction (novels) or is it specific to screenplays/dialogue-heavy formats?
- [ ] What is the optimal number of feedback rounds for longer-form content? The paper caps at 2 but doesn't explore higher
- [ ] How does this framework scale to novel-length works (50k+ words)?
- [ ] Would fine-tuned open-weight models (not just base Llama-2) perform better at format following?
- [ ] Could the Editor role be replaced with a more structured quality-scoring mechanism (like the QA-based evaluation in EIPE-text)?
- [ ] How would human evaluation compare with the GPT-4 pairwise evaluation used?

## Related Work Worth Reading

- Yang et al. (2023) - DOC: Improving long story coherence with detailed outline control - the three-level outline system that HoLLMwood adapts
- Yao et al. (2019) - Plan-and-write: Towards better automatic storytelling - the plan-then-write baseline
- Mirowski et al. (2023) - Co-writing screenplays and theatre scripts with language models - human-in-the-loop screenwriting with LLMs
- Rashkin et al. (2020) - Plotmachines: Outline-conditioned generation with dynamic plot state tracking
- Park et al. (2023) - Generative agents: Interactive simulacra of human behavior - generative agents with memory and interaction, related to the role-playing concept
- Qian et al. (2023) - Communicative agents for software development - multi-agent collaboration framework (ChatDev)

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - HoLLMwood cites Yang et al.'s work on story evaluation; the survey's evaluation metrics taxonomy is relevant to understanding the pairwise evaluation approach used here
- **Wang_2024_DOME** - Both use hierarchical outlining for long-form generation; HoLLMwood uses 2-level, DOME uses dynamic hierarchical outlines
- **Wang_2023_EIPEText** - Both address iterative refinement of narrative plans; EIPE-text uses QA-based evaluation while HoLLMwood uses Editor feedback

### Now in Collection (previously listed as leads)
- [[Mirowski_2023_CoWritingScreenplays]] — human-in-the-loop screenwriting evaluation by industry professionals; Dramatron's hierarchical generation is a precursor to HoLLMwood's multi-agent approach, with professionals identifying the same gaps (character relationships, iterative revision) that HoLLMwood addresses
- [[Rashkin_2020_PlotMachines]] — dynamic plot state tracking during outline-conditioned generation; PlotMachines' memory matrix for tracking outline coverage is a precursor to HoLLMwood's outline-based generation
- [[Qian_2023_ChatDev]] — multi-agent communication patterns; ChatDev's dual-agent dialogue pattern influenced HoLLMwood's Writer/Editor interaction design

### Supersedes or Recontextualizes
- None. This paper complements existing collection entries rather than superseding them. It offers a distinct perspective (screenwriting with role-playing) compared to the general story generation approaches already covered.

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — HoLLMwood's Writer/Editor/Actor role decomposition directly maps to Paton's Csikszentmihalyi-based systems model: Writer = Individual creator, Editor = Field evaluator/gatekeeper, Actors = characters within the domain. The iterative feedback-revision loop between Writer and Editor implements the same dynamic Paton empirically documents between professional fiction writers and their publishing field, where editors actively shape creative output rather than passively judging finished work.
