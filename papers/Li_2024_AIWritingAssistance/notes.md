# The Value, Benefits, and Concerns of Generative AI-Powered Assistance in Writing

**Authors:** Zhuoyan Li, Chen Liang, Jing Peng, Ming Yin
**Year:** 2024
**Venue:** CHI 2024 (ACM Conference on Human Factors in Computing Systems), May 11-16, 2024, Honolulu, Hawaii
**DOI/URL:** https://doi.org/10.1145/3613904.3642625

## One-Sentence Summary
This paper empirically measures how much people value AI writing assistance (using willingness-to-pay experiments), documents the benefits (productivity, confidence) and costs (reduced accountability, decreased diversity, lower ownership/pride/uniqueness) of AI content generation vs. editing assistance across argumentative and creative writing tasks, providing quantitative evidence for design tradeoffs in human-AI collaborative writing systems.

## Problem Addressed
While generative AI writing assistants like ChatGPT have become widely available, there is limited empirical understanding of: (1) how much financial value people place on different types of AI writing assistance, (2) how AI assistance affects the writing process experience and perceptions of the final output, and (3) how AI-generated content affects the diversity and quality of written works across a population.

## Key Contributions
- Established that people are willing to forgo financial payments to receive AI writing assistance, with significantly higher value placed on AI assistance for creative story writing ($0.06-$1.24) than for argumentative essays ($0.17-$0.45)
- Demonstrated that AI content generation assistance (AI-primary mode) significantly reduces cognitive load but also decreases perceived ownership, pride, and uniqueness of the final writing
- Found that AI content generation increases writers' confidence for future tasks but reduces their sense of accountability for potential issues (deceptive content, privacy invasion, discrimination)
- Showed that AI content generation assistance significantly reduces the diversity of writing outputs across participants, as measured by Remote clique score and Chamfer distance

## Methodology
- **Design**: Between-subjects experiment with 379 Prolific participants
- **Conditions**: 2 writing tasks (argumentative essay, creative story) x 3 writing modes (independent, human-primary with ChatGPT editing, AI-primary with ChatGPT content generation)
- **Valuation method**: Becker-DeGroot-Marschak (BDM) mechanism for incentive-compatible elicitation of willingness-to-pay
- **Writing interface**: Custom platform with Working Zone, Text Polishing Zone (human-primary) or Interaction History Zone + Instruction Zone (AI-primary)
- **Outcome measures**: NASA Task Load Index, satisfaction/enjoyment/ease/self-expression ratings, quality/ownership/pride/uniqueness perceptions, confidence changes, accountability perceptions, completion time, grammar/spelling errors, content coherence, writing diversity

## Key Equations

### BDM Willingness-to-Pay Model

The paper uses a linear model to estimate the value of AI assistance:

$$
\text{Product AI} = \beta_0 + \beta_1 \cdot I(f_i \leq x \leq k) + \epsilon
$$

Where:
- $f_i$ = participant's stated value for AI assistance
- $x$ = randomly drawn threshold from set {1.5, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5}
- $k$ = $0.5 \times$ base payment
- Product AI = 1 if participant receives AI assistance, 0 otherwise

The estimated value $\hat{\beta_1}$ represents the causal effect of paying for AI assistance on the probability of receiving it.

### Wage Premium Calculation

$$
\text{Wage premium} = \frac{\hat{\beta_1}}{\hat{\beta_1} / (k - \bar{f})} = k - \bar{f}
$$

Where $\bar{f}$ is the average wage premium across participants. Actual calculation used a Probit regression model.

### Diversity Metrics

**Remote clique score**: Measures diversity by computing average pairwise cosine distances of text embeddings. Higher = more diverse.

**Chamfer distance score**: Measures how different articles produced under one condition are from articles in a reference set. Higher = more diverse.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Base payment (essay) | - | USD | $6.00 | - | For argumentative essay task |
| Base payment (story) | - | USD | $6.00 | - | For creative story task |
| Performance bonus | - | USD | $0-$2 | 0-2 | Based on quality of final article |
| BDM threshold values | x | USD | - | {1.5, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5} | Randomly sampled per participant |
| Maximum AI payment | k | USD | $3.00 | - | 0.5 * base payment |
| Task time limit | - | min | 45 | - | Maximum time for writing task |
| Target word count (essay) | - | words | 200-250 | - | Argumentative essay prompt |
| Target word count (story) | - | words | 200-300 | - | Creative story prompt |
| N participants (AI-primary exp) | N | count | 196 | - | Independent vs AI-primary |
| N participants (human-primary exp) | N | count | 183 | - | Independent vs human-primary |
| ChatGPT model used | - | - | ChatGPT | - | Specific version not stated, likely GPT-3.5 era |
| Embedding model (diversity) | - | - | sentence-transformers/all-MiniLM-L6-v2 | - | For computing text diversity metrics |
| LLM evaluator (grammar) | - | - | GPT-4 | - | Used to grade grammar/spelling in final articles |

## Implementation Details

### Writing Modes

1. **Independent mode**: Participants write entirely on their own with no AI assistance
2. **Human-primary mode**: Participants write their own draft, then can send selected text to ChatGPT for polishing/editing. They review ChatGPT suggestions in a History Zone and decide whether to incorporate them
3. **AI-primary mode**: ChatGPT generates an initial draft based on the prompt. Participants can send instructions/feedback to ChatGPT to regenerate, and compose their final article in a Working Zone by copying/editing AI output

### BDM Mechanism
- Participants first view the writing task and AI mode description
- They state how much they'd pay (from their $6 base) for AI assistance
- A random threshold is drawn; if their bid >= threshold, they pay the threshold and get AI
- If bid < threshold, they write independently
- This incentivizes truthful revelation of value

### Diversity Measurement
- Text embeddings via sentence-transformers/all-MiniLM-L6-v2
- Cosine similarity between all pairs of articles within a condition
- Remote clique score: average of pairwise distances
- Chamfer distance: average minimum distance from each article to nearest article in reference set
- Used both cosine similarity directly and Chamfer distance as complementary metrics

### Survey Instruments
- NASA Task Load Index (NASA-TLX) for cognitive load
- 5-point Likert scales for writing process perceptions (satisfaction, enjoyment, ease, self-expression)
- 5-point Likert scales for final outcome perceptions (quality, ownership, pride, uniqueness)
- Pre/post confidence measures for argumentative writing, creative writing, and other writing tasks
- Accountability perceptions for deceptive content, plagiarism, privacy invasion, discrimination

## Figures of Interest
- **Fig 1 (page 5/6):** Probability of purchasing AI assistance by payment mode - shows higher uptake for creative story writing
- **Fig 2 (page 6):** Estimated value of AI assistance across writing confidence and ChatGPT familiarity subgroups
- **Fig 3 (page 7):** Predicted cognitive load for essay and creative writing across all three modes
- **Fig 4 (page 7):** Predicted perceptions of writing process (satisfaction, enjoyment, ease, self-expression)
- **Fig 5 (page 7):** Predicted perceptions of final outcome (quality, ownership, pride, uniqueness)
- **Fig 6 (page 8):** Predicted confidence changes after completing writing tasks
- **Fig 7 (page 9):** Predicted changes in accountability perceptions
- **Fig 8 (page 9):** Predicted completion time across writing modes
- **Fig 9 (page 10):** Grammar/spelling mistakes in final articles
- **Fig 10 (page 10):** Predicted coherence scores across conditions
- **Fig 11 (page 11):** Writing diversity (Remote clique and Chamfer distance) across conditions
- **Table 1 (page 12):** Summary of all key findings with directional arrows

## Results Summary

### Value of AI Assistance
- All population: argumentative essay $0.17 (human-primary) to $0.45 (AI-primary); creative story $0.06 (human-primary) to $1.24 (AI-primary)
- People with low writing confidence and low ChatGPT familiarity value AI assistance most
- Creative story writing elicits substantially higher willingness-to-pay, especially for AI-primary (content generation)
- High-confidence writers place *negative* value on human-primary AI assistance for creative writing (-$0.36)

### Benefits
- Cognitive load significantly reduced in both AI modes for argumentative essays
- Confidence in future writing tasks increases with AI content generation (creative writing + AI-primary: significant increases)
- Grammar and spelling errors significantly reduced across all AI conditions
- Completion time reduced in AI-primary mode for argumentative essays

### Costs
- AI-primary mode significantly decreases enjoyment, ownership, pride, and uniqueness perceptions (argumentative essays)
- AI-primary mode decreases willingness to take responsibility for deceptive content, privacy invasion, and discrimination (argumentative essays)
- AI content generation significantly reduces writing diversity (both Remote clique and Chamfer distance measures)
- Creative writing shows stronger negative diversity effects than argumentative essays
- The "moderating role" of writing task type: creative writing benefits more from AI in value but also suffers more diversity loss

### Key Asymmetry
- Editing assistance (human-primary): modest benefits, fewer downsides, minimal diversity impact
- Content generation (AI-primary): large benefits (confidence, speed, grammar), significant downsides (ownership, accountability, diversity)
- This asymmetry is central to the paper's contribution

## Limitations
- Conducted on Prolific (online platform), may not generalize to professional writers
- Single writing session; does not capture long-term effects of repeated AI use
- ChatGPT model version not precisely specified (likely GPT-3.5 era)
- Writing tasks were short (200-300 words), not representative of long-form writing
- Only two types of writing tasks (argumentative essay, creative story)
- Does not examine more complex forms of AI assistance (e.g., collaborative planning, iterative refinement)
- Diversity measured at population level, not at individual creative diversity
- Self-reported confidence and accountability may not reflect actual behavior

## Testable Properties
- **Diversity decreases monotonically with AI content generation involvement**: The more AI-generated content in a population's writing, the lower the population-level diversity (Remote clique score, Chamfer distance)
- **Value of AI assistance is higher for creative tasks than analytical tasks**: People will pay more for AI help with creative writing than with argumentative/analytical writing
- **Editing assistance preserves ownership perception; content generation does not**: Human-primary mode should not significantly decrease ownership ratings relative to independent writing, but AI-primary mode should
- **AI assistance increases confidence regardless of type**: Both editing and content generation should increase writer confidence for future tasks
- **Accountability decreases with content generation but not editing**: Writers using AI-generated content feel less responsible for potential harms than those using AI editing
- **Writers with low self-confidence value AI assistance more**: Negative correlation between pre-task writing confidence and willingness-to-pay for AI assistance

## Relevance to Project
This paper is relevant to the metanovel project primarily as a **design constraint document** for human-AI collaborative writing systems. Key implications:

1. **Content generation vs. editing assistance tradeoff**: If the system generates story content directly (like AI-primary mode), users will perceive less ownership and the population of stories will be less diverse. Systems that offer editing/refinement assistance preserve user agency better.

2. **Creative writing shows the strongest effects**: The diversity reduction and ownership loss are most pronounced for creative writing, which is exactly the metanovel project's domain. This suggests the system should prioritize human-primary interaction patterns (human writes, AI refines) over AI-primary patterns (AI generates, human edits) to maintain creative diversity.

3. **Confidence calibration**: AI assistance increases writer confidence even when quality doesn't improve proportionally. This is relevant for any feedback/evaluation system in the pipeline.

4. **Accountability implications**: When AI generates content, writers feel less accountable for problematic content. For a story generation system, this means human review processes need to be explicitly designed in.

## Open Questions
- [ ] How do these findings scale to long-form writing (novel-length)?
- [ ] Does iterative planning+generation (as in multi-agent systems) suffer the same diversity loss as direct content generation?
- [ ] Would the ownership/pride effects be different if AI assists with planning rather than prose generation?
- [ ] How does the diversity effect change with more sophisticated prompting or personalization?
- [ ] Does the human-primary vs. AI-primary distinction map cleanly onto the plan-then-write vs. direct-generation paradigm?

## Related Work Worth Reading
- Lee et al. (2024) "Design space of generative AI application" - framework for categorizing AI writing tools
- Doshi and Hauser (2023) "Generative AI enhances individual creativity but reduces the collective diversity of novel content" - directly relevant finding about diversity loss
- Ippolito et al. (2022) "Creative writing with an AI-powered writing assistant" - experiences with AI co-writing
- Kim et al. (2023) "Cells, Generators, and Lenses: Design Framework for Object-Oriented Interaction with Large Language Models" - interaction design patterns
- Yuan et al. (2022) "Wordcraft: Story Writing With Large Language Models" - Google's creative writing assistant study

## Collection Cross-References

### Already in Collection
- **Wang_2024_Weaver** - builds the kind of AI writing model that this paper evaluates the human experience of using; Weaver's WawaWriter platform implements a human-AI collaborative writing mode
- **Yang_2024_StoryEvaluationSurvey** - evaluation survey that could benefit from this paper's finding that human evaluation of AI-assisted stories differs based on the mode of assistance
- **Bae_2024_CollectiveCritics** - uses multi-agent critique-and-revise which is closer to human-primary editing assistance pattern; this paper's findings suggest that pattern better preserves user ownership

### New Leads (Not Yet in Collection)
- Doshi and Hauser (2023) - "Generative AI enhances individual creativity but reduces collective diversity" - directly relevant finding that corroborates diversity results
- Lee et al. (2024) - design space framework for AI writing applications - useful for categorizing assistance types
- Ippolito et al. (2022) - "Creative writing with an AI-powered writing assistant" - user experience data
- Yuan et al. (2022) - Wordcraft - Google's creative writing study with LLMs

### Supersedes or Recontextualizes
- None directly; this paper provides user-experience evidence that complements the technical system papers already in the collection
