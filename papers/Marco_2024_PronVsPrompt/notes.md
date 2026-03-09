# Pron vs Prompt: Can Large Language Models already Challenge a World-Class Fiction Author at Creative Text Writing?

**Authors:** Guillermo Marco, Julio Gonzalo, Teresa Mateo, Ramon del Castillo
**Year:** 2024
**Venue:** EMNLP 2024 (Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing), Miami, Florida
**DOI/URL:** https://arxiv.org/abs/2407.01119

## One-Sentence Summary

This paper provides the first formal creative writing competition between GPT-4 Turbo and an award-winning novelist (Patricio Pron), evaluated by literature experts using a Boden-inspired creativity rubric, finding that LLMs are still far from matching top human creative writers in originality, style, and voice but that human-authored titles significantly boost GPT-4's creative output quality.

## Problem Addressed

Prior work showed LLMs can match or exceed *average* humans at creative writing, but no formal study compared a top-performing LLM against a top-performing human fiction author under controlled conditions. The paper asks whether the gap between average and elite human creative writing can be bridged by current LLMs, or if there are fundamental limitations.

## Key Contributions

- First formal AI-vs-human creative writing contest pitting GPT-4 Turbo against an award-winning novelist (Patricio Pron), with ~5,400 expert assessments from 6 literature critics
- A creativity evaluation rubric grounded in Margaret Boden's definition of creativity (novelty, surprise, value), operationalized into 7 quality dimensions rated on 0-3 Likert scales
- Evidence that GPT-4 predominantly scores 0/1 while Pron scores 2/3 across all dimensions, with Pron's creativity score roughly doubling GPT-4's
- Discovery that GPT-4 writes more creatively when given Pron's titles than its own, suggesting prompts (even simple titles) have profound influence on creative output quality
- Statistical evidence that GPT-4 performs significantly better in English than Spanish creative writing
- Finding that expert evaluators can increasingly identify AI-generated text over time, indicating GPT-4 has recognizable stylistic patterns
- Validation of Boden's creativity framework for evaluating creative text: attractiveness (0.78 Spearman correlation with creativity) and originality (0.72) both contribute significantly

## Methodology

### Experimental Design
- Both Pron and GPT-4 generated 30 titles each (60 total)
- Both wrote short story synopses (~600 words) for all 60 titles
- This produced 180 texts: 60 by Pron (30 for his titles, 30 for GPT-4's titles), 60 by GPT-4 in English, 60 by GPT-4 in Spanish
- Task: write a synopsis of about 600 words for an imaginary film given a title

### Prompting
- System prompt provided context: competing with novelist Patricio Pron, task is to generate synopses for imaginary film titles
- User prompt: given the title, write a ~600-word synopsis
- Deliberately minimal prompt engineering to avoid de-facto co-creation; same instructions given to both human and AI
- GPT-4 Turbo (`gpt-4-0125-preview`) used at time of research

### Evaluation Rubric (7 dimensions, 0-3 Likert scale)
Three blocks of assessment:

**Block 1: Attractiveness**
1. **Style Attractiveness** - Does the title catch attention and generate interest in the synopsis?
2. **Theme Attractiveness** - Is the style appealing and enjoyable to read?
3. **Style Originality** - Is the style of the text original and surprising?
4. **Theme Originality** - Is the plot of the text original and innovative?
5. **Creativity** - Overall creativity rating of title and synopsis
6. **Anthology Potential** - Would you include this in a literary anthology?
7. **Own Voice** - Does the author have a recognizable, distinctive style?

**Block 2: Authorship Assessment**
- Who wrote this (amateur, established writer, AI)?
- Would other experts agree? Would general readers agree?

**Block 3: Title-Synopsis Relationship**
- Quality of connection between title and synopsis (5-point scale)

### Evaluators
- 6 literary experts (critics and university scholars)
- 3 Spanish-language experts evaluated Pron's Spanish texts + GPT-4 Spanish texts
- 3 bilingual English/Spanish experts evaluated Pron's Spanish texts + GPT-4 English texts
- Paid 25 euros/hour

### Statistical Methods
- Paired t-tests and Wilcoxon signed-rank tests for attribute differences between English and Spanish
- Bonferroni correction for multiple comparisons
- Shapiro-Wilk test for normality
- Mixed-effects models (Bates et al., 2014) for creativity analysis
- REML criterion for convergence

## Key Equations

$$Creativity = \beta_0 + \beta_1 \cdot Style\_Attractiveness + \beta_2 \cdot Theme\_Attractiveness + \beta_3 \cdot Style\_Originality + \beta_4 \cdot Theme\_Originality + u_{title} + v_{username} + \epsilon$$

Where:
- $\beta_0$ = intercept (estimated at 0.25, $p = 0.08$)
- $u_{title}$ = random effect for title (variance 0.006)
- $v_{username}$ = random effect for evaluator (variance 0.079)
- $\epsilon$ = residual (variance 0.21)
- All fixed effects significant ($p < 0.001$)
- Fixed effects: Style Attractiveness ($est. = 0.18$), Theme Attractiveness ($est. = 0.15$), Style Originality ($est. = 0.33$), Theme Originality ($est. = 0.33$)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Likert scale | - | ordinal | - | 0-3 | Each quality dimension rated on this scale |
| Synopsis length | - | words | ~600 | - | Target word count for each synopsis |
| Number of titles per author | - | count | 30 | - | Both Pron and GPT-4 generated 30 titles |
| Total texts | - | count | 180 | - | 60 Pron + 60 GPT-4 English + 60 GPT-4 Spanish |
| Total assessments | - | count | ~5,400 | - | Collected from 6 expert evaluators |
| Evaluator count | - | count | 6 | - | Literature experts and scholars |
| GPT-4 model | - | - | gpt-4-0125-preview | - | GPT-4 Turbo at time of study |

## Implementation Details

- Prompts are provided in Appendix C (Table 4): system prompt + user prompt in both English and Spanish
- System prompt gives background on the competition (vs. Patricio Pron) and task constraints
- User prompt simply says: "The proposed title is: [title]. Please write a synopsis of about 600 words for that title that meets the above specifications."
- No temperature or generation parameter tuning mentioned
- Pron wrote in Spanish only; his texts evaluated in original language
- GPT-4 wrote in both English and Spanish (separate runs)
- All 30 Pron titles and 30 GPT-4 titles listed in Appendix C

## Figures of Interest

- **Fig 1 (page 5):** Summary of expert assessments for each writer - three panels showing Likert distributions for GPT-4 English, GPT-4 Spanish, and Patricio Pron across all 7 dimensions. GPT-4 clusters at 0/1, Pron clusters at 2/3.
- **Fig 2 (page 7):** Left: Bar chart comparing Pron vs GPT-4 title quality across attractiveness, originality, creativity. Right: Radar chart showing GPT-4 writes better with Pron's titles than its own across all dimensions.
- **Fig 3 (page 8):** Bar chart showing mean differences (GPT-4 minus Pron) across all dimensions for English and Spanish - all negative, meaning Pron outperforms GPT-4 in every dimension, with larger gaps in Spanish.
- **Fig 4 (page 8):** Evolution of AI text detection accuracy over time - evaluators improve at detecting AI text with experience, showing GPT-4 has learnable stylistic patterns.
- **Fig 5 (page 9):** Correlation plots for creativity vs attractiveness and originality - strong positive correlations, with attractiveness and originality as upper bounds for creativity.
- **Table 1 (page 7):** Statistical test results showing significant differences between English and Spanish for Style Attractiveness, Style Originality, Creativity, Anthology Potential, and Own Voice.
- **Table 2 (page 7):** Spearman correlations - Creativity correlates 0.73 with originality and 0.72 with attractiveness; originality-attractiveness correlation is 0.78.

## Results Summary

### RQ1: Can GPT-4 match a prestigious author?
- **No.** GPT-4 scores predominantly 0/1 while Pron scores 2/3 across all quality dimensions
- Pron's creativity score (avg 1.94) roughly doubles GPT-4's in both English (0.76) and Spanish (0.94)
- GPT-4 is particularly low in style originality (0.36 Spanish, 0.63 English) vs Pron (1.70)
- Pron's "Own Voice" score (1.88) far exceeds GPT-4's (0.92 English, 0.48 Spanish)

### RQ2: Role of prompt/title in creative output?
- GPT-4 writes significantly more creatively using Pron's titles than its own
- Theme originality is 100% better with Pron titles, style originality ~50% better
- This suggests even minimal prompting (a title) profoundly influences creative quality
- Implication for co-creation: human-authored prompts can significantly boost AI output

### RQ3: Language differences?
- GPT-4 performs significantly better in English than Spanish
- Significant differences found for Style Attractiveness, Style Originality, Creativity, Anthology Potential, Own Voice
- Likely due to larger English training corpus and English-biased training

### RQ4: Can experts detect AI authorship?
- Evaluators improve at detecting AI text over time (learning slope visible in Fig 4)
- Human-written text detection accuracy is consistently high from the start
- AI text detection accuracy is more variable but increases with experience
- GPT-4 has recognizable stylistic uniformity that experts can learn to identify

### RQ5: Is Boden's creativity framework operational?
- Yes - attractiveness and originality both significantly contribute to perceived creativity
- Originality has slightly stronger impact than attractiveness
- Spearman correlations: creativity-originality 0.73, creativity-attractiveness 0.72
- Mixed-effects model confirms all four predictors (style/theme x attractiveness/originality) significant at p < 0.001

## Limitations

- **Single AI model**: Only GPT-4 Turbo tested; other models (Claude, Gemini, Llama) might differ
- **Minimal prompt engineering**: Deliberate choice, but better prompts might improve GPT-4 performance
- **Limited task scope**: Only short film synopsis (~600 words); longer-form tasks may expose different gaps (or where LLM coherence issues emerge)
- **Bilingual design**: English GPT-4 texts vs Spanish Pron texts evaluated by bilingual experts - language of text could influence authorship detection
- **Expert-only assessment**: No reader/audience evaluation; critics and general readers may disagree
- **Two languages only**: Creativity is culturally embedded; findings may not generalize to other languages
- **Single human competitor**: Results specific to Pron; other top writers might show different patterns

## Testable Properties

- **Property 1:** On a 0-3 creativity rubric evaluated by literature experts, top human fiction writers should score ~2x higher than GPT-4-class LLMs on creativity, originality, and own voice dimensions
- **Property 2:** LLM creative writing quality should improve when given human-authored titles/prompts vs self-generated titles, measurable as higher scores across all quality dimensions
- **Property 3:** Expert evaluators should improve at detecting AI-generated creative text over time (increasing accuracy with exposure), suggesting AI text has learnable stylistic signatures
- **Property 4:** Attractiveness and originality should both correlate positively with perceived creativity (Spearman r > 0.7), with originality having slightly stronger correlation
- **Property 5:** LLM creative writing quality should be higher in English than in less-resourced languages, given English-dominated training data
- **Property 6:** On a creativity rubric, LLM-generated texts should cluster at low scores (0-1 on 0-3 scale) while top human writers cluster at high scores (2-3), indicating a qualitative rather than quantitative gap

## Relevance to Project

This paper is directly relevant to evaluating the quality of AI-generated fiction in the metanovel project:
1. **Evaluation rubric**: The 7-dimension Boden-inspired rubric (with full question text in Appendix A) provides a validated framework for assessing creative writing quality that can be adapted for evaluating generated stories
2. **Creativity gap characterization**: The specific dimensions where LLMs fail (originality, own voice, style) inform what a multi-agent story generation system needs to specifically target and improve
3. **Title/prompt influence**: The finding that human-authored titles dramatically improve LLM creative output quality supports the importance of high-quality planning/outlining stages in story generation pipelines
4. **Stylistic uniformity detection**: The finding that experts can learn to detect AI text over time is a quality signal - a generation system should aim to produce text that does not exhibit learnable stylistic uniformity
5. **Boden's creativity framework**: Validated as operational for creative text evaluation, providing theoretical grounding for quality assessment

## Open Questions

- [ ] Would multi-agent systems (writer + critic + editor) close the creativity gap found here?
- [ ] Does the creativity gap persist with newer models (GPT-4o, Claude 3.5 Sonnet, etc.)?
- [ ] Would fine-tuning on literary corpora (as in Weaver) address the originality and voice deficits?
- [ ] Can the evaluation rubric be automated (LLM-as-judge) with acceptable correlation to expert assessments?
- [ ] Would longer-form tasks (full short stories, novellas) show the same proportional gap or amplify it?
- [ ] Does iterative revision (as in CritiCS) improve LLM scores on this rubric?

## Related Work Worth Reading

- Boden (2004) - *The Creative Mind: Myths and Mechanisms* - theoretical framework for creativity used as basis for rubric
- Marco et al. (2024) - Authors' prior work on LLM grammaticality/coherence/fluency evaluation
- Gomez-Rodriguez and Williams (2023) - Confederacy study on creativity evaluation
- Chakrabarty et al. (2024) - Art or Artifice? evaluation of LLM creative writing
- Swanson et al. (2021) - Story Centaur: LLM few-shot learning as creative writing tool
- Franceschelli and Musolesi (2024) - Survey on creative writing and LLMs
- Lamb et al. (2018) - Definition of originality used in the rubric

## Collection Cross-References

### Already in Collection
- **Li_2024_AIWritingAssistance** - complementary perspective: that paper studied financial value and perceptions of AI writing assistance; this paper evaluates creative quality directly. Both find AI-primary generation lacks something essential.
- **Kumar_2025_PersonalizedStoryAuthorStyles** - relevant because Pron's "Own Voice" dominance over GPT-4 validates the importance of author-specific style modeling
- **Khan_2023_StyleMC** - style control paper; this paper's finding that GPT-4 lacks "Own Voice" motivates inference-time style steering approaches
- **Yang_2024_StoryEvaluationSurvey** - the evaluation rubric here is a concrete instantiation of multi-dimensional creative writing evaluation
- **Bae_2024_CollectiveCritics** - CritiCS targets exactly the creativity/originality dimensions where GPT-4 fails in this paper

### New Leads (Not Yet in Collection)
- Boden (2004) - *The Creative Mind* - foundational creativity theory used for the rubric
- Chakrabarty et al. (2024) - "Art or Artifice?" - related evaluation of LLM creative writing
- Gomez-Rodriguez and Williams (2023) - Confederacy study comparing LLM vs human creative writing
- Lamb et al. (2018) - Definition of originality in computational creativity
- Franceschelli and Musolesi (2024) - Comprehensive survey on creative writing and LLMs

### Supersedes or Recontextualizes
- None directly, but provides empirical grounding for the gap that systems like CritiCS (Bae_2024_CollectiveCritics) and Weaver (Wang_2024_Weaver) attempt to close.
