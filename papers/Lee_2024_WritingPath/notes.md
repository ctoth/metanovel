# Navigating the Path of Writing: Outline-guided Text Generation with Large Language Models

**Authors:** Yukyung Lee, Soonwon Ka, Bokyung Son, Pilsung Kang, Jaewook Kang
**Year:** 2024 (NAACL 2025 Industry Track)
**Venue:** NAACL 2025 (Industry Track)
**DOI/URL:** https://arxiv.org/abs/2404.13919

## One-Sentence Summary
WritingPath provides a five-step pipeline (metadata preparation, initial outline, information browsing, augmented outline, text writing) that uses explicit structured outlines to guide LLM text generation, with a comprehensive CheckEval evaluation framework decomposing writing quality into 7 aspects with binary sub-questions.

## Problem Addressed
LLMs struggle to generate high-quality, user-aligned text for real-world content creation. Existing approaches either generate text directly (low quality) or use iterative plan-edit-explain loops that don't maintain consistency with user intent. There is also a lack of systematic evaluation frameworks for free-form text that go beyond Likert scales.

## Key Contributions
- **WritingPath framework**: A five-step outline-guided writing process (metadata -> initial outline -> browsing -> augmented outline -> text) that progressively enriches the plan before generating text
- **CheckEval evaluation framework**: A multi-aspect evaluation using binary Yes/No sub-questions across 7 dimensions (linguistic fluency, logical fluency, coherence, consistency, complexity, specificity, interestingness) with detailed sub-aspects, suitable for both human and LLM evaluation
- **Blog post dataset**: 4,500 instances (1,500 per model) across 5 Korean domains (beauty, travel, gardening, cooking, IT) with human expert scores
- **Real-world deployment**: Tested in NAVER's commercial blogging platform (CLOVA for Writing) for 6 months (October 2023 - March 2024)

## Methodology

### WritingPath Pipeline (5 Steps)

**Step 1: Prepare Meta Data** - Establish writing direction and target reader using metadata $m$:
- i) purpose, ii) type, iii) style, iv) keywords
- In experimental setting, metadata was extracted from existing human-written texts

**Step 2: Generate Title and Initial Outline** - Generate title $t$ and initial outline $O_\text{init}$ from metadata $m$:
$$t, O_\text{init} = f_\text{llm}(\phi_2(m))$$
- $O_\text{init}$ consists of main headers $h_{i,0}$ where $i$ is the header sequence index
- This outline serves as scaffolding, organizing main ideas

**Step 3: Browse for Information** - Use search to find a similar document $D_\text{sim}$:
$$D_\text{sim} = f_\text{search}(t)$$
- Extract keywords $K$ from the similar document:
$$K = f_\text{llm}(\phi_3(D_\text{sim}))$$
- Keywords provide additional information from search results to enrich the writing plan

**Step 4: Generate Augmented Outline** - Refine the initial outline by adding sub-headings and specific details based on browsed keywords:
$$O_\text{aug} = f_\text{llm}(\phi_4(t, K, O_\text{init}))$$
$$= \{(h_{1,0}, \{h_{1,1}, h_{1,2}, \ldots\}), (h_{2,0}, \{h_{2,1}, h_{2,2}, \ldots\}), \ldots\}$$
- The augmented outline has headers $(h_{i,0})$ and their corresponding subheaders $(h_{i,j})$
- This creates a comprehensive writing plan

**Step 5: Write the Text** - Generate text for each section $d^i$ using the augmented outline:
$$d^i = f_\text{llm}(\phi_5(t, O^i_\text{aug}))$$
- Final document compiled by concatenating all sections:
$$D = \{d^1, d^2, \ldots, d^n\}$$

### CheckEval Evaluation Framework

7 evaluation aspects, each decomposed into binary (Yes/No) sub-questions:

| Aspect | Sub-aspects |
|--------|------------|
| Linguistic Fluency | Natural Expression, Text Length, Vocabulary, Syntax, Mechanic-Spelling-Punctuation |
| Logical Fluency | Organization (layout), Repetitive Content, Inter-sentence Cohesion, Inter-paragraph Cohesion |
| Coherence | Topic Consistency, Topic Sentence and Paragraph |
| Consistency | Tone, Stance/Posture, Style |
| Complexity | Vocabulary, Syntax |
| Specificity | Use of Examples and Review, Detailed Descriptions |
| Interestingness | Engagement, Kindness, Originality |

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Metadata | $m$ | structured text | - | - | Contains purpose, type, style, keywords |
| Initial outline | $O_\text{init}$ | structured text | - | - | Main headers only |
| Augmented outline | $O_\text{aug}$ | structured text | - | - | Headers + sub-headers enriched with keywords |
| Prompt config per step | $\phi_s$ | template | - | s=1..5 | Step-specific prompt templates |
| Search function | $f_\text{search}$ | API call | - | - | NAVER search API in paper; any search API works |
| LLM function | $f_\text{llm}$ | API call | - | - | GPT-3.5, GPT-4, HyperCLOVA X tested |

## Implementation Details

### Prompt Templates (from Appendix, Figures 12-13)

**Step 1 (Metadata):** Categorize blog post into: purpose, type, style, keywords (composed of words). Uses few-shot examples.

**Step 2 (Title + Initial Outline):** "Based on the metadata, I plan to create the title and a simple table of contents for the article." Constraints: numbered sequence, not paragraph form, not excessively long.

**Step 3 (Browsing):** Uses search API with generated title as query. Extracts keywords from top-1 similar document.

**Step 4 (Augmented Outline):** "Incorporate new information as subheadings under the existing headings, ensuring that each heading and its subheadings are themed consistently."

**Step 5 (Text Writing):** Generates section by section (the i+1th paragraph). "Writing should naturally follow the flow of the post information and the augmented outline. Write in a friendly and attractive tone like bloggers."

### Production System Architecture (Figure 7)
- Gateway with rate limiting
- Emergency filter + Safety classifier
- Prompt pipeline -> WritingPath (LLM)
- Token event filter + Token event monitor
- Kafka for logging, metrics, alerting
- ETL to elastic search (aida)
- Search API -> Keyword extractor -> Blog corpora

### Dataset Construction
- 20 blog posts per domain x 5 domains = 100 seed data points
- Metadata extracted: purpose, topic, keywords, expected reader, title, content
- 1,500 posts per model (GPT-3.5, GPT-4, HyperCLOVA X) = 4,500 total
- 10% randomly sampled for human evaluation
- Korean language

### Models Tested
- GPT-3.5-turbo (gpt-3.5-turbo)
- GPT-4 (gpt-4-0125)
- HyperCLOVA X (HCX-003)
- Open-source models attempted but excluded for quality (Llama2, Orion, KoAlpaca)

## Figures of Interest
- **Fig 1 (page 1):** Comparative overview of three writing approaches: (A) direct generation, (B) iterative plan-edit-explain, (C) WritingPath with consistency-focused plan + browsing -> augmented outline
- **Fig 2 (page 3):** Main architecture showing all 5 steps from metadata to final text with example (Orange Jasmine blog post)
- **Fig 3 (page 4):** Breakdown of 7 CheckEval aspects with their sub-aspects in a color-coded table
- **Fig 4 (page 5):** Analysis pipeline comparing meta-only vs initial outline vs augmented outline
- **Fig 5 (page 6):** Bar charts showing progressive improvement across meta -> init -> aug for both LLM and human evaluation
- **Fig 7 (page 7):** Real-world deployment architecture at NAVER
- **Fig 8 (page 11):** Per-aspect human evaluation bar charts showing improvement across all 7 CheckEval aspects
- **Fig 9 (page 11):** Kendall tau correlations between writing aspects and overall text quality (Linguistic Fluency 0.7433, Logical Fluency 0.7727, Coherence 0.6519, Consistency 0.4333, Complexity 0.5230, Specificity 0.6578, Interestingness 0.6101)
- **Table 7 (page 14):** Full evaluation principles with aspect/sub-aspect definitions and bilingual questions (English/Korean)

## Results Summary

### Outline Quality (Table 1)
Augmented outlines consistently outperform initial outlines across all models:
- **Logical Alignment (NLI)**: 0.61-0.67 for augmented (initial has no header-subheader pairs to evaluate)
- **Coherence (UCI/NPMI)**: Augmented outperforms initial (e.g., GPT-4: 1.61/0.52 vs 0.80/0.49)
- **Diversity (Topic Diversity)**: Augmented >= initial across all models
- **Repetition (Self-BLEU)**: Lower for augmented = less redundancy

### Writing Quality (Table 2, Human Evaluation)
HyperCLOVA X achieves best overall score (87.13), followed by GPT-4 (70.20), GPT-3.5 (48.56).
Using augmented outline consistently improves quality over initial outline and metadata-only generation.

### Progressive Improvement (Figure 5)
Both LLM and human evaluations show consistent improvement: metadata < initial outline < augmented outline.

### Correlation Analysis (Figure 9)
Logical fluency (0.77) and linguistic fluency (0.74) have the highest Kendall tau correlation with overall text quality. Specificity (0.66) and interestingness (0.61) are also strong indicators.

### Key Finding
The outline augmentation step is the primary driver of quality improvement. It improves coherence and reduces repetition while maintaining diversity.

## Limitations
- Dataset is Korean-only (NAVER blog posts); cross-lingual generalization not tested
- Only tested on blog-post-style content; applicability to long-form narrative fiction is unvalidated
- Open-source models (Llama2, Orion, KoAlpaca) failed to meet quality standards, limiting accessibility
- Evaluation relies on the same LLM (GPT-4-turbo) as evaluator, introducing potential self-enhancement bias (discussed in footnote 6)
- The browsing step relies on access to a search API with relevant corpora, which may not be available in all domains
- Human evaluation involved only Korean-speaking experts; cultural bias possible

## Testable Properties

- **Augmented outlines should have higher coherence (UCI/NPMI) than initial outlines**: Verified across all 3 models in Table 1
- **Augmented outlines should have lower self-BLEU (less repetition) than initial outlines**: Verified in Table 1
- **Writing quality should monotonically improve: metadata-only < initial outline < augmented outline**: Verified in Figure 5 for both LLM and human evaluation
- **Logical alignment (NLI) between headers and subheaders should be > 0.5 for augmented outlines**: All models achieve 0.61-0.77
- **CheckEval binary questions should correlate with overall writing quality**: Kendall tau > 0.4 for all 7 aspects (Figure 9)
- **Each section of text should be independently generable from its outline section + title**: Architecture supports section-by-section generation (Eq. 5)

## Relevance to Project

This paper is directly relevant to the metanovel project in several ways:

1. **Outline-guided generation pipeline**: The 5-step WritingPath maps naturally to story generation: metadata (genre, themes, tone) -> initial outline (plot structure) -> browsing (world-building research) -> augmented outline (detailed chapter plan) -> text writing (section-by-section generation). This is a concrete, tested architecture for plan-then-write.

2. **CheckEval evaluation framework**: The 7-aspect evaluation with binary sub-questions is immediately applicable to evaluating story generation quality. The aspect decomposition (especially coherence, consistency, specificity, interestingness) maps well to narrative quality dimensions. The binary Q&A format enables both LLM and human evaluation.

3. **Progressive outline enrichment**: The finding that augmented outlines (enriched with external information) produce better text than initial outlines supports the value of world-building and research phases in story planning.

4. **Section-by-section generation**: Generating text per outline section, rather than all at once, is directly applicable to chapter-by-chapter story generation.

## Open Questions
- [ ] Does the progressive improvement (meta -> init -> aug) hold for fiction/narrative as well as blog posts?
- [ ] Can the CheckEval framework be adapted for story-specific aspects (character development, plot tension, pacing)?
- [ ] What happens when the browsing step returns irrelevant or misleading information?
- [ ] How does the approach scale to much longer texts (novel-length)?
- [ ] Could the augmented outline step be iterative (multiple rounds of enrichment)?

## Related Work Worth Reading
- Schick et al. (2023) - Toolformer: teaching LMs to use tools (basis for the browsing integration)
- Yang et al. (2022, 2023) - Structured writing plan and quality assessment for LLM text
- Sun et al. (2022) - Structured outline impact on text quality
- Wang et al. (2024) - Maintaining consistent quality in production content creation
- Wei et al. (2022) - Chain-of-thought reasoning (basis for the reasoning path inspiration)
- Lee et al. (2024) - CheckEval: checklist-based evaluation framework (0.65 Spearman correlation with human judgments)

## Collection Cross-References

### Already in Collection
- **Yang_2024_StoryEvaluationSurvey** - cited for outline/evaluation in writing, discusses many of the same evaluation dimensions (coherence, relevance, quality)
- **Wang_2024_DOME** - both use hierarchical outline-based generation approaches; DOME uses dynamic outlines while WritingPath uses augmented outlines

### New Leads (Not Yet in Collection)
- Sun et al. (2022) - "Structured outline impact on text quality" - relevant for understanding why outlines help
- Schick et al. (2023) - Toolformer - relevant for tool-integrated writing agents
- Wei et al. (2022) - Chain-of-thought - foundational for reasoning-based writing approaches
- Chen and Eger (2023) - NLI-based logical alignment evaluation for outlines

### Supersedes or Recontextualizes
- None. This paper addresses blog-post-style content creation, which is complementary to but distinct from the narrative generation focus of existing collection papers.
