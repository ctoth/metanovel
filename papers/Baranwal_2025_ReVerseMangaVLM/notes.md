# Re:Verse -- Can Your VLM Read a Manga?

**Authors:** Aaditya Baranwal, Madhav Kataria, Naitik Agrawal, Yogesh Singh Rawat, Shruti Vyas
**Year:** 2025
**Venue:** ICCV 2025 (AISTORY Workshop, oral presentation)
**DOI/URL:** https://arxiv.org/abs/2508.08508
**Project Page:** https://re-verse.vercel.app
**GitHub:** https://github.com/eternal-f1ame/Re-Verse

## One-Sentence Summary

This paper introduces Re:Verse, a benchmark of 308 annotated manga panels from Re:Zero (11 chapters) for evaluating VLMs on chapter-length narrative understanding, demonstrating through systematic evaluation of 8 open-source VLMs that current models fail at temporal causality, cross-panel cohesion, and character consistency despite reasonable surface-level panel interpretation.

## Problem Addressed

Existing benchmarks for manga/comics understanding focus on isolated panels or short sequences (single panel, short-seq, 2-page) with multiple-choice or classification tasks, failing to evaluate whether VLMs can actually follow long-range narrative across entire chapters. There is no benchmark that tests chapter-length narrative intelligence -- story generation, dialogue grounding, and temporal reasoning -- with aligned textual ground truth from a light novel source.

## Key Contributions

- **Re:Verse benchmark**: 308 annotated panels from 11 chapters of Re:Zero manga (Arc 1), with fine-grained bounding boxes, semantic tags for dialogue (`<D>`) and thoughts (`<T>`), and manually aligned corresponding light novel text passages
- **Three evaluation axes**: Generative storytelling (story generation + cross-modal summarization), character grounding (dialogue extraction + character attribution), and temporal reasoning (next-page prediction + intermediate-page prediction + VQA)
- **Novel dual-framework evaluation system**: Proportional penalty system with severity-based multipliers (0.6x-0.9x) and minimum score thresholds, plus score-based state metric on a 0-100 scale across four narrative dimensions (Character Development, Plot Structure, Setting/Atmosphere, Thematic Coherence), building on SCORE and AIStorySimilarity
- **Systematic failure characterization**: Demonstrates that VLMs process manga pages as isolated units rather than temporal narrative elements, with architecture design mattering more than parameter count for sequential understanding

## Methodology

### Dataset Construction
- Source: Volume 1 of Re:Zero manga (Arc 1), chosen for complex non-linear time-loop narrative
- 308 panels across 11 chapters, each page containing:
  - Fine-grained bounding boxes for every text bubble, thought bubble, and scene element
  - Semantic tags: `<D></D>` for spoken dialogue, `<T></T>` for internal thoughts
  - Manual alignment with corresponding Re:Zero light novel passages
- Sequential page ordering preserved for temporal dependency evaluation

### Data Processing Pipeline
- All manga pages resized to 224 x width pixels maintaining aspect ratio
- Text annotations preserve dialogue tags (`<D></D>`) and thought tags (`<T></T>`)
- Character and entity names validated using spaCy NER with manual validation for Re:Zero-specific terminology

### Evaluation Tasks

**Generative Tasks (Story Synthesis):**
1. **Story Generation**: VLM generates detailed narrative from manga pages; compared against light novel text
2. **Cross-modal Summarization**: VLM summarizes both manga pages and their light novel text independently; gap between scores reveals visual processing penalty

**Character Grounding Tasks:**
3. **Dialogue Extraction**: Spatially locate text elements, classify as dialogue vs. thoughts
4. **Character Attribution (Dialogue Attribution)**: Correctly attribute extracted dialogue to characters using visual cues

**Temporal Reasoning Tasks:**
5. **Next Page Prediction (NPP)**: Given 5 and 10 consecutive prior pages, predict the 6th and 11th page (2-missing-2 page and 3-missing-3 page setups)
6. **Intermediate Page Prediction (IPP)**: Given surrounding pages, predict missing intermediate page
7. **Visual Question Answering**: 55 complex questions requiring information from multiple pages

### Evaluation Metrics

**Story Generation Metrics:**
- NER Density: ratio of named entity mentions to total word count (gold standard = 0.087)
- STTR: Surface-form Type-Token Ratio (sliding window size 50, step 10)
- Length: word count
- F1: BERTScore F1 (bert-base-uncased)
- ROUGE-1
- Lexical Density

**Character Grounding Metrics:**
- IoU for bubble detection
- Precision, Recall, F1 for dialogue extraction
- Character Accuracy for attribution

**Temporal Reasoning Metrics:**
- Top-1 accuracy for page prediction tasks
- MRR (Mean Reciprocal Rank) for page prediction
- 0-5 scale for VQA accuracy

**Evaluation Scoring System (novel contribution):**
- Proportional penalty with severity multipliers: Minor (0.9x), Moderate (0.8x), Major (0.7x), Critical (0.6x)
- Minimum score thresholds: Character Development 3/100, Plot Structure 2/100, Setting/Atmosphere 4/100, Thematic Coherence 1/100
- Composite scoring: $S_{final} = \sum_{i=1}^{4} w_i \times S_{base,i} \times M_i$
- Quality scale: 90-100 (Exceptional), 70-89 (Good), 50-69 (Acceptable), 30-49 (Poor), 10-29 (Severely Inadequate), 0-9 (Completely Inadequate)

**Cross-modal Analysis:**
- Four vision encoders: BLIP, CLIP, SIGLIP, ALIGN
- Semantic similarity heatmaps between manga pages and corresponding text

## Key Equations

$$S_{final} = \sum_{i=1}^{4} w_i \times S_{base,i} \times M_i$$

Where: $w_i$ = dimension weight, $S_{base,i}$ = base score for dimension $i$, $M_i$ = severity multiplier for dimension $i$ (0.6 to 0.9)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Severity Multiplier (Minor) | $M$ | dimensionless | 0.9 | - | Superficial issues |
| Severity Multiplier (Moderate) | $M$ | dimensionless | 0.8 | - | Noticeable problems |
| Severity Multiplier (Major) | $M$ | dimensionless | 0.7 | - | Significant structural issues |
| Severity Multiplier (Critical) | $M$ | dimensionless | 0.6 | - | Fundamental failures |
| Min Score: Character Dev | - | /100 | 3 | - | Ensures basic presence recognition |
| Min Score: Plot Structure | - | /100 | 2 | - | Acknowledges any narrative sequence |
| Min Score: Setting/Atmosphere | - | /100 | 4 | - | Recognizes environmental context |
| Min Score: Thematic Coherence | - | /100 | 1 | - | Credits any thematic element |
| STTR Window Size | - | tokens | 50 | - | Sliding window for lexical diversity |
| STTR Step Size | - | tokens | 10 | - | Step for sliding window |
| Image Resize | - | pixels | 224 x width | - | Maintaining aspect ratio |
| Bootstrap Iterations | - | count | 1000 | - | For confidence intervals |
| Panels in Benchmark | - | count | 308 | - | Across 11 chapters |
| VQA Questions | - | count | 55 | - | Complex multi-page questions |

## Implementation Details

### Models Evaluated (all open-source)
- InternVL3-2B, InternVL3-8B, InternVL3-14B
- Ovis2-2B, Ovis2-8B, Ovis2-16B
- Qwen2.5-VL-3B, Qwen2.5-VL-7B

### Model Selection Rationale
1. Data contamination prevention: Re:Zero is popular, proprietary models likely contaminated
2. Reproducibility: academic benchmarks need stable, accessible models
3. Evaluation scale and cost: 308 panels with multiple tasks would be prohibitively expensive with proprietary APIs
4. Democratization of comics understanding

### Cross-modal Retrieval Encoders
- BLIP, CLIP, SIGLIP, ALIGN
- Volume-wide retrieval performance consistently poor: 0.047-0.076 normalized similarity (CLIP best at 0.076, <8% of theoretical maximum)

## Figures of Interest
- **Fig 1 (page 0):** Multimodal annotation examples showing original manga paired with aligned narrative text, with cyan dialogue tags and red thought tags
- **Fig 2 (page 2):** Curation and annotation pipeline showing bounding box annotation, text classification, and semantic grounding workflow
- **Fig 3 (page 3):** Overview of all experimental setups -- story generation, summary generation, next-page prediction, intermediate-page prediction, VQA
- **Fig 4 (page 3):** Grounding setup for text-box detection, classification, and character association
- **Fig 5 (page 5):** MRR across chapters showing highly variable semantic similarity patterns -- poor overall with sporadic spikes
- **Fig 6 (page 6):** Chapter 7 similarity heatmap demonstrating semantic discontinuity between manga pages and text using SIGLIP encoder
- **Fig 7 (page 13):** VQA score distribution WITHOUT RAG -- heavily concentrated at scores 0-2
- **Fig 8 (page 13):** VQA score distribution WITH RAG -- reduced failures but high-quality responses (4-5) still extremely rare

## Results Summary

### Story Generation (Table 2)
- All VLMs show systematic character consistency failures: NER density ranges 0.009-0.027 vs gold standard 0.087 (3-10x gap)
- Generated content systematically shorter: 89-102 words vs 156 words (gold)
- STTR values 0.71-0.81 vs 0.82 (gold): reduced lexical diversity
- Best F1 (BERTScore): Ovis2-16B at 0.831, Qwen2.5-VL-7B at 0.823
- Content is formulaic and repetitive rather than nuanced

### Character Grounding (Table 3)
- Dialogue extraction F1: 9.84%-23.08% (best: InternVL-14B)
- Character attribution accuracy: near-zero (0.00%-1.11%)
- InternVL-14B achieves highest extraction F1 (23.08%) but 0.00% attribution accuracy
- Qwen2.5-VL-3B: 22.25% extraction F1, only 1.11% attribution accuracy
- Catastrophic disconnect between text detection and character understanding

### Temporal Reasoning -- Page Prediction (Table 4)
- Next-page prediction: InternVL3-8B best at 43.2% top-1 (5-page context), 50.0% (10-page context)
- Intermediate-page prediction: InternVL3-8B best at 36.4% (2-page gap), 43.2% (3-page gap)
- Architecture matters more than scale: InternVL3-8B outperforms larger models from other families
- Counterintuitive finding: models perform better on 3-missing-3 than 2-missing-2 scenarios (the "narrative constraint paradox")

### VQA (Table 5)
- Overall accuracy: 1.43/5.0 (28.5%) averaged across all models and chapters
- 7/9 models show performance degradation from early to late chapters (0.20-0.65 point drops)
- Chapter 11 (climax) most challenging: 8/9 models achieve lowest scores (0.80-1.20/5.0)
- High chapter-wise variance (std dev 0.207-0.616) indicates models process pages independently

### Narrative Coherence (Table 6, SCORE framework on Ovis2-16B)
- Average overall score: 28.47/100
- Character Development: 31.76, Plot Structure: 27.76, Setting Development: 20.46, Best: 31.25, Worst: 24.00
- Confirms VLMs process manga as isolated frames, not unified narrative

### RAG Enhancement
- RAG reduces complete failures (score 0) from 70% to 40% for some models
- But high-quality responses (scores 4-5) remain extremely rare
- Core limitations stem from architectural inability to process discrete temporal structures, not knowledge gaps

### Cross-modal Embedding Analysis
- CLIP: best overall retrieval at 0.076, excels on action-oriented chapters (8-11)
- SIGLIP: consistent 0.063 across chapter types
- BLIP: worst at 0.047, optimized for single-image not sequential
- ALIGN: 0.058, strength in character interaction chapters (4-7)
- All encoders show negative similarity scores between some consecutive pages (SIGLIP: -0.088 to 0.230)

## Limitations
- **Scale**: Limited to Re:Zero Arc 1 (one manga series, 308 panels from 11 chapters)
- **Labor intensity**: High manual annotation effort limits scalability
- **Genre specificity**: Re:Zero's time-loop narrative may not generalize to all manga genres
- **Open-source only**: No proprietary model evaluation due to contamination concerns (though this is also a deliberate design choice)
- **Single language**: Japanese manga with English translation only
- **Computational cost**: >2000 GPU hours for full evaluation; largest models need 80GB GPU (A100)

## Testable Properties

- NER density in gold standard narratives is approximately 0.087; any VLM generating narrative from manga should be evaluated against this baseline
- Character attribution accuracy should be significantly above 0 for any model claiming manga understanding (current SOTA is 1.11%)
- Increasing context length (5 pages -> 10 pages) should improve next-page prediction accuracy if a model has genuine temporal understanding
- Models performing better on 3-missing-3 than 2-missing-2 page prediction exhibit the "narrative constraint paradox" -- suggests they exploit structural priors rather than temporal reasoning
- Cross-modal retrieval similarity should exceed 0.076 (current CLIP ceiling) for any model claiming manga-text alignment
- VQA performance should not degrade from early to late chapters if a model has consistent temporal reasoning ability (currently 7/9 models degrade)
- The severity multiplier system should produce non-zero scores for any model that does at least basic recognition (minimum thresholds prevent total collapse)

## Relevance to Project

This paper is primarily about evaluating VLMs on visual narrative understanding in manga, which is tangential to the metanovel project's focus on text-based narrative generation. However, several aspects have indirect relevance:

1. **Narrative evaluation methodology**: The dual-framework evaluation system (proportional penalty + score-based state metric) with four narrative quality dimensions (Character Development, Plot Structure, Setting/Atmosphere, Thematic Coherence) could be adapted for evaluating generated text narratives
2. **Character consistency measurement**: The NER density metric and character attribution evaluation methodology quantify character consistency failures that are also common in text-only story generation
3. **Temporal reasoning degradation**: The finding that performance degrades as narrative complexity increases (early vs late chapters) mirrors challenges in long-form text story generation
4. **The "inferent gap" concept**: The idea that narrative meaning emerges from discontinuous visual sequences (requiring inference of missing elements between panels) parallels challenges in chapter-to-chapter coherence in generated novels
5. **RAG limitations**: The demonstration that retrieval augmentation cannot compensate for architectural limitations in temporal reasoning is relevant to RAG-enhanced story generation systems

## Open Questions

- [ ] Would proprietary VLMs (GPT-4V, Claude, Gemini) show the same fundamental limitations, or is this specific to the tested open-source models?
- [ ] Can the dual-framework evaluation (proportional penalty + SCORE) be adapted for pure text narrative evaluation?
- [ ] Does the "narrative constraint paradox" (better performance with larger gaps) hold for text-based narrative prediction tasks?
- [ ] How much of the temporal reasoning failure is due to visual processing vs. narrative reasoning per se?

## Related Work Worth Reading
- Yi et al. (2025) SCORE [37] -- Story coherence and retrieval enhancement framework (already in collection)
- Chun (2024) AIStorySimilarity [7] -- Quantifying story similarity metrics
- Cohn (2013) [8] -- The visual language of comics: foundational theory on sequential image cognition
- Sachdeva & Zisserman (2025) [24] -- From panels to prose: generating literary narratives from comics
- Zhao et al. (2025) TOMATO [25] -- Assessing visual temporal reasoning in multimodal foundation models

## Collection Cross-References

### Already in Collection
- **Yi_2025_SCORE** -- cited as [37], the SCORE framework is used as a basis for the narrative coherence evaluation. Our notes cover this framework.
- **Yang_2024_StoryEvaluationSurvey** -- cited as [34], survey of story evaluation metrics. Relevant for the evaluation methodology context.

### New Leads (Not Yet in Collection)
- Chun (2024) AIStorySimilarity -- story similarity quantification, used alongside SCORE in the evaluation framework
- Sachdeva & Zisserman (2025) "From panels to prose" -- generating literary narratives from comics pages, most ambitious attempt at manga-to-text generation
- Zhao et al. (2025) TOMATO -- temporal reasoning benchmark for multimodal models, related evaluation framework
- Cohn (2013) "The visual language of comics" -- foundational cognitive science theory on sequential visual narrative

### Supersedes or Recontextualizes
- None. This paper evaluates VLMs rather than proposing generation methods, so it does not supersede existing generation papers in the collection.
