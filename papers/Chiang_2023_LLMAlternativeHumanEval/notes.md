# Can Large Language Models Be an Alternative to Human Evaluations?

**Authors:** Cheng-Han Chiang, Hung-yi Lee
**Year:** 2023
**Venue:** ACL 2023 (Main Conference)
**DOI/URL:** https://arxiv.org/abs/2305.01937

## One-Sentence Summary
This paper empirically demonstrates that LLM evaluation (feeding LLMs the same instructions, samples, and questions used in human evaluation) produces ratings consistent with expert human evaluators on story generation and adversarial attack quality assessment, establishing the viability of LLM-as-judge for NLP text quality evaluation.

## Problem Addressed
Human evaluation of NLP system outputs is indispensable but difficult to reproduce, notoriously unstable across evaluator pools, and expensive to conduct. The paper asks whether LLMs can serve as an alternative to human evaluation by giving them the exact same evaluation task (instructions, samples, questions) that human experts receive.

## Key Contributions
- Introduces the **LLM evaluation** paradigm: presenting LLMs with the same instructions, samples, and questions used in human evaluation, then parsing the LLM's generated response to extract a rating
- Shows that stronger LLMs (text-davinci-003, ChatGPT) produce ratings consistent with expert human evaluators: texts rated higher by humans are also rated higher by LLMs
- Demonstrates that LLM evaluation results are stable across different instruction formatting and sampling temperatures
- Validates the approach on two distinct tasks: open-ended story generation and adversarial attack quality assessment
- Identifies that weaker LLMs (T0, text-curie-001) do NOT reliably agree with human evaluation, establishing a capability threshold

## Methodology

### LLM Evaluation Process
1. Take the exact task instructions, sample text, and evaluation question used in human evaluation
2. Present these to an LLM in the same format
3. Let the LLM freely generate a response
4. Parse the generated text to extract a numeric rating (using simple rules: remove "1-5", "on a scale of 1-5", "x out of 5", "/5", then extract the first number)
5. Sample three responses per story (for InstructGPT models) to simulate three annotators; ChatGPT queried once per question

### Task 1: Open-Ended Story Generation
- **Dataset:** WritingPrompts (Fan et al., 2018) - short prompts paired with human-written stories from Reddit
- **Story generation model:** GPT-2 medium fine-tuned on WritingPrompts training dataset (3 epochs, learning rate 5e-5, linear schedule, perplexity 20 on validation)
- **Stories evaluated:** 200 GPT-2-generated stories + 200 human-written stories (matched by prompt), truncated to <150 words ending at full sentence
- **Evaluation attributes:** 4 dimensions from Karpinska et al. (2021):
  1. **Grammaticality**: How grammatically correct is the text?
  2. **Cohesiveness**: How well do the sentences fit together?
  3. **Likability**: How enjoyable do you find the story?
  4. **Relevance**: How relevant is the story to the prompt?
- **Scale:** 5-point Likert (1=lowest, 5=highest)
- **Human evaluators:** 3 certified English teachers recruited from UpWork, paid US$140 for 400 stories (~$28/hr)
- **LLM evaluators:** T0 (T0pp, 13B params), text-curie-001 (InstructGPT, ~13B), text-davinci-003 (InstructGPT, ~175B), ChatGPT

### Task 2: Adversarial Attack Quality
- **Attack types:** Textfooler, PWWS, BAE (synonym substitution attacks on BERT-base-uncased fine-tuned on AG-News)
- **100 pairs** of benign + adversarial samples per attack
- **Evaluation attributes:** Fluency, Meaning preservation
- **Human evaluators:** 3 certified English teachers from UpWork, paid US$35 for 100 news titles

### Correlation Analysis
- **Kendall's tau** correlation between LLM evaluator ratings and human evaluator ratings
- For each story, average the 3 English teachers' ratings and average the 3 LLM-sampled ratings
- Construct a vector B of average ratings, compute tau between human B and LLM B

## Key Equations

No novel equations. The paper uses standard correlation metrics:

$$\tau = \frac{(\text{concordant pairs}) - (\text{discordant pairs})}{\binom{n}{2}}$$

Where $\tau$ is Kendall's rank correlation coefficient.

Inter-annotator agreement measured via:
- **Krippendorff's alpha** ($\alpha$) for ordinal scale agreement
- **Exact agreement percentage**: fraction of stories where all 3 evaluators give the same rating

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Nucleus sampling p | p | - | 0.9 | - | Used for story generation and LLM answer generation |
| Temperature | T | - | 1.0 | 0-1 | Tested at T=1.0, 0.7, 0.3, 0.0 for variance analysis |
| Likert scale | - | points | - | 1-5 | 1=lowest, 5=highest |
| Stories per condition | - | count | 200 | - | 200 GPT-2 + 200 human-written |
| Story length | - | words | <150 | - | Truncated to <150 words, ending at full sentence |
| LLM samples per story | - | count | 3 | - | For InstructGPT models; 1 for ChatGPT |
| GPT-2 fine-tuning epochs | - | count | 3 | - | On WritingPrompts training data |
| GPT-2 learning rate | - | - | 5e-5 | - | Linear schedule |
| GPT-2 validation perplexity | - | - | 20 | - | After fine-tuning |

## Implementation Details

### LLM Output Parsing Rules
1. Remove the string "1-5" from output
2. Remove "on a scale of 1-5 ..." phrases
3. Remove "out of 5" phrases
4. Remove "/5" patterns
5. Extract the first number from remaining text
6. Rare case: LLM gives 0.5-incremental scores (e.g., 4.5) -- kept as-is since instructions don't explicitly require integers

### ChatGPT Specifics
- Queried via OpenAI GUI (not API) since API was not available at the time
- All 4 attributes queried in one conversation per story (matching the teacher Google Form experience)
- ChatGPT sometimes refuses to rate stories containing discrimination, sexual/violent content -- those samples excluded from results
- 2 stories and 3 news titles refused by ChatGPT

### Instruction Variants Tested (Section 3.3.2)
1. **Original**: Exact human evaluation instructions
2. **(1) + persona**: Prepend "You are an English teacher who is an expert in rating the quality of stories"
3. **(2) + explain**: Append "Explain why you give this rating"

## Figures of Interest
- **Fig 1 (page 2):** Core illustration of LLM evaluation paradigm -- left side shows task instruction/sample/question, upper right shows human evaluation process, lower right shows LLM evaluation process
- **Table 1 (page 4):** Main results table with Mean, STD, and IAA for all evaluators (Human, T0, curie, davinci, ChatGPT) on both human-written and GPT-2-generated stories across all 4 attributes
- **Table 2 (page 5):** Kendall's tau correlation between each LLM and the 3 English teachers
- **Table 3 (page 6):** Variance analysis showing effect of different instructions and temperatures on text-davinci-003 ratings
- **Table 4 (page 7):** Adversarial attack evaluation results comparing human and ChatGPT ratings
- **Table 6 (page 15):** Kendall's tau correlation between pairs of English teachers (human-human agreement baseline)
- **Tables 7-10 (pages 17-20):** Qualitative examples of ChatGPT ratings with teacher agree/disagree responses

## Results Summary

### Story Generation (Task 1)
- **Expert humans clearly prefer human-written stories** over GPT-2-generated across all 4 attributes (ground truth)
- **text-davinci-003 and ChatGPT** show clear preference for human-written stories, consistent with experts
- **T0 and text-curie-001** do NOT show clear preference for human-written stories -- they fail as evaluators
- **ChatGPT** shows highest agreement with experts on grammaticality and relevance
- **text-davinci-003** gives the **highest absolute ratings** across the board (tends to be a generous rater)
- **IAA among LLM samples** is generally higher than among human evaluators (LLMs more self-consistent)
- **Lower agreement on subjective attributes**: Both humans and LLMs show lower agreement on likability vs grammaticality

### Correlation with Human Evaluators
- **text-davinci-003**: Kendall's tau = 0.14 (Grammaticality), 0.19 (Cohesiveness), 0.11 (Likability), 0.41 (Relevance) for GPT-2 stories
- **ChatGPT**: tau = 0.52 (Relevance for GPT-2 stories) -- highest individual correlation
- **Human-human correlation** (Table 6): tau = 0.25 (Grammaticality), 0.26 (Cohesiveness), 0.09 (Likability), 0.38 (Relevance)
- Key finding: **LLM-human correlation is comparable to human-human correlation** for most attributes

### Stability Analysis
- Changing instructions: adding persona or explain prefix changes absolute ratings slightly but **does not change** the LLM's preference for human-written stories
- Changing temperature: lower T = higher IAA among samples (less diversity), absolute ratings change slightly, but preference for human-written stories is preserved
- T=0 (argmax) tends to give lower scores than higher temperatures

### Adversarial Attack (Task 2)
- ChatGPT rates adversarial samples **higher** than human teachers (less harsh on unnatural/artificial text)
- But ChatGPT still rates adversarial samples **significantly lower** than benign samples
- ChatGPT agrees with humans that BAE attacks produce higher-quality adversarial text than Textfooler/PWWS
- ChatGPT's sanity check passes perfectly (rates meaning-identical pairs as 5.0)

### Qualitative Teacher Feedback on ChatGPT
- Teachers find ChatGPT ratings and explanations "reasonable"
- Primary disagreements on **Likability** and **Cohesiveness** (more subjective)
- Teachers note these attributes are "more holistic" and subjective
- Rating stories is "highly subjective" and disagreements are normal

## Limitations
- **LLMs can confabulate**: ChatGPT generates plausible-sounding but sometimes fabricated evaluation rationales
- **LLMs lack emotions**: ChatGPT sometimes refuses to rate likability, stating "I am an AI system and I do not have emotions like a human"
- **No visual processing**: LLMs cannot process formatting, fonts, or visual cues that human evaluators use
- **Prompt sensitivity**: While overall results are stable, cannot guarantee stability for ALL possible instruction modifications
- **Only tested on two tasks**: Story generation and adversarial attacks -- generalization to other tasks not verified
- **Weaker LLMs fail**: T0 and text-curie-001 produce unreliable evaluations, so LLM evaluation requires sufficiently capable models
- **Ethical concern**: Replacing human evaluators with LLMs raises ethical questions about job displacement

## Testable Properties

- **Capability threshold**: LLM evaluators need to be above a certain capability level to produce human-aligned ratings (T0 and curie fail; davinci-003 and ChatGPT succeed)
- **Preference preservation**: Changing instructions or temperature should NOT change the directional preference (human-written > GPT-2-generated) even if absolute scores shift
- **Self-consistency**: LLM evaluation IAA should be >= human evaluation IAA for the same task
- **Objectivity gradient**: Agreement between LLM and human evaluators should be higher for more "objective" attributes (grammaticality, relevance) than for more "subjective" ones (likability)
- **Sanity check**: When rating two identical texts, LLM should give maximum agreement score (ChatGPT gives 5.0 for identical benign pairs)

## Relevance to Project
This paper is directly relevant to the metanovel project's evaluation pipeline. It validates the LLM-as-judge approach for evaluating generated stories on four quality dimensions (grammaticality, cohesiveness, likability, relevance), demonstrating that sufficiently capable LLMs (ChatGPT-class and above) can serve as a cost-effective, reproducible alternative to human evaluation for story quality assessment. The findings inform which evaluation dimensions are reliable via LLM evaluation (grammaticality, relevance) versus which require more caution (likability, cohesiveness). The paper also provides the exact prompt formats and evaluation methodology that can be adopted directly.

## Open Questions
- [ ] How do newer models (GPT-4, Claude 3.5+) perform as evaluators compared to the ChatGPT tested here?
- [ ] Does the approach scale to longer stories (>150 words) or novel-length text?
- [ ] How reliable is LLM evaluation for more nuanced creative writing dimensions (originality, voice, psychological depth)?
- [ ] What is the minimum model capability threshold for reliable LLM evaluation?

## Related Work Worth Reading
- Karpinska et al. (2021) - "The perils of using Mechanical Turk to evaluate open-ended text generation" - establishes that AMT workers cannot reliably evaluate stories, motivating expert evaluation
- Clark et al. (2021) - "All that's 'human' is not gold: Evaluating human evaluation of generated text" - problems with human evaluation quality
- Gilardi et al. (2023) - "ChatGPT outperforms crowd-workers for text-annotation tasks" - concurrent work validating ChatGPT as annotator
- Wang et al. (2023) - "Is ChatGPT a good NLG evaluator?" - concurrent work on ChatGPT as NLG evaluator
- Huang et al. (2023) - "Is ChatGPT better than human annotators?" - concurrent work on ChatGPT evaluation quality

## Collection Cross-References

### Already in Collection
- **Chhun_2024_LLMStoryEvaluation** - extends this work with more LLMs (Beluga-13B, Llama-13B, Mistral-7B, ChatGPT), more prompt designs, and the HANNA benchmark; finds LLMs achieve high self-consistency but weak individual-story correlation with humans, and 40% of LLM explanations contain unsubstantiated claims
- **Ismayilzada_2024_CreativeShortStoryEvaluation** - finds that non-expert and LLM judges are biased toward verbose/complex AI-generated stories, while experts can identify AI authorship 94% of the time
- **Yang_2024_StoryEvaluationSurvey** - comprehensive survey placing LLM-based evaluation in context with traditional metrics; recommends trained metrics (UniEval, COMET22) and LLM-based generative methods as best correlating with human judgment
- **HarelCanada_2024_PsychologicalDepthScale** - extends LLM-as-judge with Mixture-of-Personas prompting, finding no single LLM judge excels at all evaluation components
- **Joshi_2025_CoKe** - addresses the objective mismatch problem in LLM evaluation by using Chain-of-Keyword to improve evaluation accuracy at lower cost
- **Subbiah_2024_ReadingSubtext** - demonstrates that LLM self-evaluation systematically overestimates quality with no/weak correlation to expert judgments for narrative summarization
- **GomezRodriguez_2023_ConfederacyLLMCreativeWriting** - provides human evaluation rubric showing LLMs match students on most dimensions except creativity/originality

### New Leads (Not Yet in Collection)
- Karpinska et al. (2021) - "The perils of using Mechanical Turk to evaluate open-ended text generation" - foundational work on expert vs crowdworker evaluation for stories
- Clark et al. (2021) - "All that's human is not gold" - systematic analysis of human evaluation failures
- Fan et al. (2018) - "Hierarchical neural story generation" - introduces the WritingPrompts dataset used for story generation evaluation

### Supersedes or Recontextualizes
- **Chhun_2024_LLMStoryEvaluation** extends and deepens the findings here with more models and the HANNA benchmark, confirming the system-level correlation finding while showing weak individual-story correlation persists
