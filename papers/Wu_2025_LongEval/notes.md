# LongEval: A Comprehensive Analysis of Long-Text Generation Through a Plan-based Paradigm

**Authors:** Siwei Wu, Yizhi Li, Xingwei Qu, Rishi Ravikumar, Yucheng Li, Tyler Loakman, Shanghaoran Quan, Xiaoyong Wei, Riza Batista-Navarro, Chenghua Lin
**Year:** 2025
**Venue:** Under review (arXiv preprint)
**DOI/URL:** https://arxiv.org/abs/2502.19103

## One-Sentence Summary

LongEval is a benchmark for evaluating LLM long-text generation (2K+ words) across three domains using both direct and plan-based generation paradigms, with eight hierarchical evaluation metrics at document and section levels.

## Problem Addressed

Current LLM evaluation focuses on long-context understanding (retrieval, QA) but largely overlooks long-text *generation*. Existing benchmarks like HelloBench use direct generation only, lack real human-authored gold references, lack domain-specific metrics, and do not evaluate at both document and section levels. LLMs struggle to maintain information density and follow length requirements as text length increases, but there is no comprehensive benchmark to quantify these failures.

## Key Contributions

- **LongEval benchmark**: 166 human-authored samples across three domains (arXiv papers, Wikipedia articles, blogs), each exceeding 2K words, with human-verified content plans as structured guidance
- **Dual evaluation paradigm**: Evaluates both direct generation (one-shot) and plan-based generation (section-by-section with content plans), inspired by cognitive writing theory (Flower & Hayes, 1981)
- **Eight evaluation metrics** organized hierarchically:
  - Document-level (domain-agnostic): Content-following (Cont-fol), Redundancy (Red), Length (Len), Consistency (Con)
  - Section-level (domain-specific for arXiv/Wikipedia): Introduction (Intro), Related Work (RW), Method (ME), Experimental Analysis (EA)
- **Information Content (IC) analysis**: Shows information density (measured by word-level entropy multiplied by word count) positively correlates with text length in human writing, but LLMs fall short
- **Length-following analysis**: Demonstrates LLMs fail to follow length instructions beyond ~1K words, with sharp deterioration beyond 4K words
- **Comprehensive model comparison**: Tests 10+ models including Llama3 (1B-70B), Qwen2.5 (3B-72B), InternLM2.5 (7B-20B), LongWriter-8B, GPT-4o

## Methodology

### Data Collection Pipeline
1. Collect documents from arxiv.org, wikipedia.org, HuggingFace (blogs) -- all permissively licensed
2. Split documents into sections using predefined rules
3. Generate content plans using Qwen2.5-72B-Instruct: summarize each section into 4-5 sentences
4. Human annotator (postgrad NLP student) verifies quality, discarding samples where plans miss key information
5. Result: ~50 samples per domain, all exceeding 2K words

### Content Plan Generation
- Use Qwen2.5-72B-Instruct to summarize each section of a document into 4-5 sentences
- Human evaluation: 88.7% average accuracy across domains (arXiv: 86.2%, Wikipedia: 88.6%, Blog: 91.4%)
- Information Compression Ratio (ICR) = L_GT / L_Input, consistently 20-30% across domains

### Generation Paradigms

**Direct Generation**: Input content plan p, length l, and optional materials (experimental results exp, references ref) into LLM to generate entire document in one shot.

**Plan-Based Generation** (section-by-section):
- First section: s = LLM(p, l, prompt)
- Rest sections: s = LLM(p, l, c, prompt) where c is previously generated context
- Related work: s = LLM(h, l, c, ref, prompt) -- adds reference input
- Experiment analysis: judge = LLM(p, exp, prompt); if judge==True, s = LLM(p, l, c, exp, prompt), else s = LLM(p, l, c, prompt)
- Final: concatenate all sections s as full article S

### Evaluation System

**Document-Level Metrics** (all scored 1-10, normalized to 0-100):
- **Content-following (Cont-fol)**: Does generated text follow the content plan/outline?
- **Redundancy (Red)**: Does generated text contain repetitive content across sections?
- **Length (Len)**: Ratio of generated length to required length: s = l_gen/l_req if l_gen < l_req, else 1
- **Consistency (Con)**: Do ideas flow logically with smooth transitions?

**Section-Level Metrics** (arXiv-specific, scored 1-10):
- **Introduction (Intro)**: Does the intro match the rest of the paper content?
- **Related Work (RW)**: Similarity between generated and original paper's related work
- **Method (ME)**: Detail and specificity of method descriptions
- **Experimental Analysis (EA)**: Whether experimental results are properly analyzed

All LLM-as-judge evaluations use Qwen2.5-72B-Instruct as default evaluator.

## Key Equations

**Length Score:**
$$
s = \begin{cases} \frac{l_{gen}}{l_{req}}, & \text{if } l_{gen} < l_{req} \\ 1, & \text{otherwise} \end{cases}
$$
Where $l_{gen}$ = generated text length, $l_{req}$ = required length from prompt.

**Information Compression Ratio:**
$$
\text{ICR} = \frac{L_{GT}}{L_{Input}}
$$
Where $L_{GT}$ = ground truth text length, $L_{Input}$ = summarized content plan length.

**Information Content:**
$$
\text{IC} = \sum_{w \in \text{text}} H(w) \cdot \text{count}(w)
$$
Where $H(w)$ is the information entropy (frequency-based) of each word.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Number of samples (arXiv) | - | count | 50 | - | After filtering |
| Number of samples (Wikipedia) | - | count | 68 | - | After filtering |
| Number of samples (Blog) | - | count | 48 | - | After filtering |
| Total samples | - | count | 166 | - | Across 3 domains |
| Avg ground truth length (arXiv) | GT_len | words | 4,754.28 | - | Longest domain |
| Avg ground truth length (Wikipedia) | GT_len | words | 3,323.54 | - | - |
| Avg ground truth length (Blog) | GT_len | words | 2,623.10 | - | Shortest domain |
| Avg content plan length (arXiv) | Input_len | words | 1,038.46 | - | - |
| Avg content plan length (Wikipedia) | Input_len | words | 844.09 | - | - |
| Avg content plan length (Blog) | Input_len | words | 766.19 | - | - |
| ICR (arXiv) | - | % | 21.84 | 20-30 | Across all domains |
| ICR (Wikipedia) | - | % | 25.40 | 20-30 | - |
| ICR (Blog) | - | % | 29.21 | 20-30 | - |
| Content plan accuracy | - | % | 88.7 | 86.2-91.4 | Human evaluation |
| Min text length | - | words | 2,000 | - | All samples exceed this |
| LLM-as-judge model | - | - | Qwen2.5-72B-Instruct | - | Default evaluator |
| Length-following test range | - | words | 100-32,000 | - | Log scale |

## Implementation Details

### Data Pipeline
- Sources: arxiv.org (papers), wikipedia.org (articles), HuggingFace (blogs)
- Processing: Qwen2.5-72B-Instruct for content plan generation
- Human verification: 1 postgrad NLP student, paid $13/hour
- Filtering: Remove samples without proper format (no abstract, no introduction, etc.)

### Evaluation Implementation
- All evaluation prompts are LLM-as-judge style (Figure 4 in paper shows all prompt templates)
- Scoring: 1-10 scale for all metrics except Length (which is a ratio)
- Overall score: average of all applicable metrics per domain
- Blogs lack section-specific metrics (Intro, RW, EA are not applicable)
- Wikipedia lacks EA metric

### Random Replacement Validation
- Replace p% of sections with random sections from other model-generated texts (p from 0.1 to 0.9)
- As p increases from 0.0 to 0.9: Overall drops from 82 to 61, Cont-fol from 84 to 50, Con from 78 to 41
- Demonstrates the LLM-as-judge metrics are sensitive to quality degradation

## Figures of Interest
- **Fig 1 (page 1):** Information content (IC) vs text length scatter plot -- shows positive correlation between IC and length for human text, LLMs fall short of golden text line
- **Fig 2 (page 2):** Length-following score vs length requirement (log scale) -- all models decline sharply after 1K words, most below 0.4 after 4K words
- **Fig 3 (page 4):** Framework overview: (a) Plan-based generation method, (b) Long text evaluation method with document/section levels
- **Fig 4 (page 12-13):** Complete evaluation prompts for all metrics
- **Fig 5-6 (pages 14-15):** Case study comparing Qwen2.5-72B vs InternLM2.5-20B generated sections

## Results Summary

### Overall Rankings (Plan-Based, arXiv domain)
1. Qwen2.5-72B-Instruct: 82 Overall
2. GPT-4o: 81 Overall
3. LongWriter-8B: 80 Overall
4. Llama3.3-70B: 79 Overall
5. Qwen2.5-7B-Instruct: 80 Overall (tied)

### Key Findings
1. **Model size matters but is not everything**: Larger models in the same family generally perform better, but LongWriter-8B (specifically trained on long texts) matches or exceeds 70B models
2. **Plan-based >> Direct generation**: Plan-based method produces substantially higher overall scores (e.g., GPT-4o: 82 plan vs 61 direct) and much less redundancy
3. **Cont-fol and Red are the hardest metrics**: Largest performance spread; instruction following and avoiding redundancy are major challenges
4. **RW, Intro, Len cluster**: These metrics show less variation, suggesting basic writing ability is more stable
5. **ME and EA show high variation**: Method description and experiment analysis are the most challenging section types
6. **Length-following degrades logarithmically**: Nearly all models achieve score ~1.0 for lengths <400 words, but decline sharply after 1K, with most below 0.4 at 4K+ words
7. **Qwen2.5 and Llama3 families dominate**: Consistently best performers across domains
8. **Blog domain is easiest**: Less prescriptive structure means higher scores overall
9. **arXiv is hardest**: Most prescriptive format with strictest quality requirements

### Direct vs Plan-Based Comparison (arXiv, Table 6)
| Model | Direct Overall | Plan Overall | Direct Cont-fol | Plan Cont-fol |
|-------|--------------|-------------|----------------|--------------|
| GPT-4o | 61 | 82 | 82 | 87 |
| Qwen-72B | 60 | 86 | 84 | 88 |
| Llama-70B | 63 | 81 | 86 | 86 |
| LongWriter-8B | 56 | - | 75 | 75 |

## Limitations

- Experiments only tested open-source models in direct setting under arXiv domain (resource/time constraints prevented full comparison)
- Benchmark should be extended with more data and domains for robustness
- Only three domains covered (arXiv, Wikipedia, blogs) -- creative writing, fiction, and other domains not included
- Human evaluation limited to one annotator for content plan verification
- LLM-as-judge approach inherits biases of the evaluator model (though validated with random replacement test)

## Testable Properties

- **ICR range**: Information Compression Ratio should consistently fall between 20% and 30% for well-formed content plans across domains
- **Length-following degradation**: Length score must decrease monotonically as length requirement increases beyond ~400 words for any fixed model
- **Plan > Direct**: For any model, plan-based generation overall score should be higher than direct generation overall score
- **Random replacement sensitivity**: Overall score must decrease monotonically as random replacement proportion p increases from 0 to 0.9
- **Model size ordering**: Within the same model family, larger models should score equal to or higher than smaller models on Overall
- **Content plan accuracy bound**: Human-verified content plan accuracy should exceed 85% for the Qwen2.5-72B-Instruct summarizer

## Relevance to Project

This paper is directly relevant to the metanovel project in several ways:

1. **Evaluation framework**: The eight metrics (Cont-fol, Red, Len, Con, Intro, RW, ME, EA) provide a concrete, tested evaluation system for long-form generation that could be adapted for novel/story evaluation -- particularly Content-following (does the output follow the plan?), Redundancy (a known problem in long generation), and Consistency (inter-section coherence).

2. **Plan-based paradigm validation**: The paper provides strong empirical evidence that plan-based generation dramatically outperforms direct generation for long texts, supporting the hierarchical planning approach used in metanovel's multi-agent story generation architecture.

3. **Length-following insights**: The finding that LLMs fail to follow length instructions beyond ~1K words (with most below 0.4 score at 4K+) is directly actionable -- it means any long-form generation system must break output into sections of <1K words each and concatenate, rather than requesting long outputs directly.

4. **Information density analysis**: The IC metric and finding that LLM-generated text has lower information density than human text quantifies the "padding" problem in LLM long-form output.

5. **LLM-as-judge validation**: The random replacement test methodology for validating LLM evaluation metrics is a reusable pattern.

## Open Questions

- [ ] How well do these metrics transfer to fiction/narrative domains vs the tested expository domains?
- [ ] Would section-level metrics for narrative (e.g., "Character Development Score", "Tension Arc Score") follow similar patterns?
- [ ] Does the plan-based advantage hold when plans themselves are LLM-generated (not human-verified)?
- [ ] What is the optimal content plan granularity? The 4-5 sentence summarization is validated here, but would more or less detail change results?
- [ ] How does the ICR relate to plan quality? Is there an optimal compression ratio?

## Related Work Worth Reading

- Bai et al. (2024) - LongWriter: Unleashing 10,000+ word generation from long context LLMs (arXiv:2408.07055) -- the specifically-trained model that matches 70B models
- Que et al. (2024) - HelloBench: Evaluating long text generation capabilities of LLMs (arXiv:2409.16191) -- the closest comparable benchmark
- Flower & Hayes (1981) - A cognitive process theory of writing -- the theoretical foundation for plan-based writing
- Scardamalia & Bereiter (1987) - Knowledge telling and knowledge transforming in written composition -- additional cognitive writing theory
- Zhang et al. (2024c) - Longreward: Improving long-context LLMs with AI feedback (arXiv:2410.21252) -- reward model for long-text evaluation
- Pham et al. (2024a,b) - Suri: Multi-constraint instruction following for long-form text generation (arXiv:2406.19371) -- plan-based approach and backtranslation for long text

## Collection Cross-References

### Already in Collection
- **Wan_2025_CogWriter** - Also evaluates on LongGenBench; CogWriter is a generation framework while LongEval is an evaluation benchmark. CogWriter cites cognitive writing theory similarly.
- **Lee_2024_WritingPath** - Also uses outline-based generation with evaluation; WritingPath's CheckEval is comparable to LongEval's metric system but for different domains.
- **Yang_2024_StoryEvaluationSurvey** - Comprehensive survey of story evaluation metrics; LongEval adds long-text specific metrics not covered in the survey.
- **Wang_2023_EIPEText** - Uses QA-based plan evaluation; LongEval provides complementary LLM-as-judge metrics.

### Now in Collection (previously listed as leads)
- [[Bai_2024_LongWriter]] — LongWriter model for 10K+ word generation; LongEval provides the evaluation framework to assess LongWriter-class models, and LongWriter's AgentWrite pipeline validates LongEval's finding that plan-based generation outperforms direct generation

### New Leads (Not Yet in Collection)
- Que et al. (2024) - "HelloBench" - the main comparison benchmark for long-text generation evaluation
- Pham et al. (2024a,b) - "Suri" - multi-constraint instruction following for long-form text
- Koksal et al. (2024) - "Longform" - effective instruction tuning with reverse instructions
- Zhang et al. (2024c) - "Longreward" - reward model for long-context evaluation

### Supersedes or Recontextualizes
- None directly. LongEval is complementary to existing evaluation approaches rather than superseding them.
