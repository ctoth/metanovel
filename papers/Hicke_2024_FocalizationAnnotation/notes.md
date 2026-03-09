# Says Who? Effective Zero-Shot Annotation of Focalization

**Authors:** Rebecca M. M. Hicke, Yuri Bizzoni, Pascale Feldkamp, Ross Deans Kristensen-McLachlan
**Year:** 2024
**Venue:** CHR 2025 (Anthology of Computers and the Humanities, Vol. 1)
**DOI/URL:** https://arxiv.org/abs/2409.11390

## One-Sentence Summary
Demonstrates that GPT-4o can reliably annotate literary text excerpts for Genette's three focalization modes (internal, external, zero) at human-annotator-level accuracy (F1=84.79%) using zero-shot prompting, with log-probability confidence scores reflecting annotation difficulty.

## Problem Addressed
Focalization -- how access to narrative information is restricted based on the narrator's knowledge -- is a central narratological concept that affects reader immersion, empathy, and character identification, but computational annotation has been blocked by the difficulty of the task (even trained human annotators show only moderate agreement, alpha=0.55-0.65) and lack of annotated datasets.

## Key Contributions
- First systematic evaluation of LLMs on focalization annotation, testing 5 model families (DistilBERT, RoBERTa, Flan-T5, Llama 3, GPT) + 2 baselines (Naive Bayes, Logistic Regression) across 17 model variants
- GPT-4o achieves F1=84.79%, comparable to human consensus labels, with high consistency across multiple runs (alpha=0.94) and resilience to prompt perturbations (alpha=0.74 across 6 variants)
- Log-probability confidence values from GPT models correlate with annotation difficulty (ANOVA p < 0.001)
- Case study on 16 Stephen King novels demonstrating practical utility for computational literary analysis at scale
- Link between focalization mode and sensory language: internal focalization correlates with taste (r=0.70) and interoception (r=0.54); external focalization is negatively correlated with all senses except sound and sight

## Methodology

### Genette's Three Focalization Modes (the annotation taxonomy)
1. **Internal focalization**: Narration restricted to what a particular character knows, sees, thinks, feels. Describes thoughts, emotions, subjective perceptions.
2. **External focalization**: Narration from an outside observer's perspective. Describes only physically observable actions, behaviors, settings. No access to characters' inner states.
3. **Zero focalization**: Omniscient narrator with access to all characters' thoughts, emotions, and actions simultaneously. Can describe any character's inner state.

**Key distinction from "point of view"**: Focalization is about *information access* (what can be narrated), not just *who* is narrating. A third-person narrator can use internal focalization (restricted to one character's knowledge). Speech in quotation marks counts as external focalization.

### Data
- 16 Stephen King novels from Chicago Corpus (1975-1999)
- Split into paragraphs, retained only those with >=50 words
- 430-3,295 excerpts per novel (Table 1)
- Evaluation dataset: 256 paragraphs (16 per novel) annotated by 3 human annotators
- Training dataset: 300 paragraphs from 6 novels for fine-tuning smaller models
- Human inter-annotator reliability: alpha = 0.55 (round 1), 0.65 (round 2)

### Prompt Design (Figure 1, page 4)
The zero-shot prompt provides:
- Definition of focalization
- Short descriptions of each mode
- Rule: "Speech in quotation marks counts as external focalization"
- Instruction: "Only respond with one word representing the mode of focalization"
- The excerpt is inserted after "EXCERPT: ---"

### Model Evaluation Setup
- All models annotated 256 evaluation excerpts against consensus labels
- Non-baseline models annotated same texts 3 times; performance averaged
- GPT-4o additionally tested with 5 alternate prompt variants (Appendix C)
- GPT models used: nuclear sampling (top_p), log-probabilities enabled (logprob=True), top_p=0.1

### Confidence Metric
- Log-probability of first token of each GPT annotation converted to probability: $p = e^l$ where $l$ is the log-probability
- Since annotation is always one of {internal, external, zero}, first token is unique to each label
- Confidence interpreted as model certainty about the annotation

## Parameters

| Name | Value | Notes |
|------|-------|-------|
| Human IAA (round 1) | alpha = 0.55 | Krippendorff's alpha |
| Human IAA (round 2) | alpha = 0.65 | After discussion |
| GPT-4o F1 (overall) | 84.79% | Best model, weighted by class |
| GPT-4o F1 (internal) | 88.73% | Easiest mode to detect |
| GPT-4o F1 (external) | 84.78% | Second easiest |
| GPT-4o F1 (zero) | 36.16% | Hardest mode; most models score 0 |
| GPT-4o inter-run alpha | 0.94 | Consistency across 3 runs |
| GPT-4o cross-prompt alpha | 0.74 | Across 6 prompt variants |
| GPT-4o prompt variant F1 range | 79.8%-84.5% | Variant #3 to #5 |
| GPT-4-turbo F1 | 80.82% | Second best |
| GPT-3.5-turbo F1 | 69.63% | Notably worse |
| Llama 3.3 70b F1 | 78.97% | Best open-source |
| Flan-T5 Large (fine-tuned) F1 | 76.58% | Best fine-tuned small model |
| Logistic Regression F1 | 71.84% | Best baseline (count 1-2 ngrams) |
| Excerpt min words | 50 | Paragraph filter threshold |
| Fine-tuning LR | 2e-5 | For BERT/Flan models |
| Fine-tuning epochs | 5 | |
| Fine-tuning weight decay | 0.01 | |
| Training samples | 300 | For fine-tuned models |

## Implementation Details

### Reproducing the Annotation Pipeline
1. Split novel text into paragraphs
2. Filter paragraphs to >=50 words
3. For each paragraph, send zero-shot prompt (Figure 1) to GPT-4o with:
   - `top_p = 0.1` (nuclear sampling)
   - `logprob = True` (enable log-probabilities)
4. Parse response: expect single word {internal, external, zero}
5. Extract log-probability of first token as confidence score
6. Convert to probability: $p = e^l$

### Key Implementation Notes
- Speech in quotation marks is labeled as external focalization (important rule)
- Paragraphs with shifting focalization within them may be falsely labeled as zero
- 9 of 17 models never labeled any excerpt as zero focalization, suggesting this mode is particularly difficult
- Fine-tuned models trained on only 300 samples with 8 external, 10 internal, and remaining labeled as zero in training set

### Using Annotations for Novel Analysis
- Compare distribution of internal/external/zero across novels to identify structural outliers
- Correlate focalization with sensory language using Lancaster Sensorimotor Lexicon (6 axes: touch, hearing, smell, taste, vision, interoception)
- Calculate sensorimotor strength per axis by summing lexicon values and normalizing by total word count

## Figures of Interest
- **Fig 1 (page 4):** The zero-shot prompt template for focalization annotation
- **Table 2 (page 7):** Complete model performance comparison (17 models, per-class and overall F1)
- **Table 3 (page 8):** Confidence values when humans agree vs disagree
- **Table 4 (page 8):** Per-novel focalization distribution across 16 King novels
- **Table 5 (page 9):** Pearson correlations between sensory descriptors and focalization modes

## Results Summary

### Model Performance (Table 2)
- GPT-4o: best overall F1=84.79% (internal=88.73%, external=84.78%, zero=36.16%)
- GPT-4-turbo: F1=80.82%
- Llama 3.3 70b: F1=78.97% (best open-source)
- RoBERTa Large (fine-tuned): F1=77.47%
- All models achieve highest F1 on internal focalization
- Zero focalization is hardest: only 8 of 17 models ever predict it

### Confidence Analysis (Table 3)
- When humans agree: GPT-4o confidence = 0.96 (agree) vs 0.91 (disagree)
- Differences are small but statistically significant (p < 0.01) except GPT-3.5/4o confidence-on-disagree
- GPT-4o confidence variance across runs and prompt variants is not statistically significant (p ~= 0.90)

### King Novel Analysis (Table 4)
- Typical King novel: ~60% internal, ~30% external, ~5% zero
- Outliers: *The Girl Who Loved Tom Gordon* (84.3% internal), *Dolores Claiborne* (81.4% internal) -- both stream-of-consciousness narratives
- *The Eyes of the Dragon*: 27.7% zero focalization (fairy-tale omniscient narrator)
- *Salem's Lot*: only 45.7% internal (lowest), 49.6% external (highest)

### Sensory-Focalization Correlations (Table 5)
- Internal focalization positively correlates with taste (r=0.70*), interoception (r=0.54*), touch (r=0.56*)
- External focalization negatively correlates with all senses except sound (r=0.20) and sight (r=0.34)
- Zero focalization has no strong positive correlations
- Suggests internally focalized text is more "immersive" (uses more sensory language)

## Limitations
- Evaluation limited to one author (Stephen King) -- unclear if findings generalize across authors, genres, periods
- Paragraph-level annotation misses within-paragraph focalization shifts
- Zero focalization is poorly detected by all models (possibly class imbalance)
- Only English texts evaluated
- Human annotation task is genuinely difficult (alpha ~0.65 even after discussion)
- 300-sample training set is very small for fine-tuned models

## Testable Properties
- GPT-4o focalization annotations should achieve F1 >= 80% against human consensus on literary fiction paragraphs of >=50 words
- Internal focalization should be easiest to detect (highest per-class F1 across models)
- Zero focalization should be hardest (lowest per-class F1, many models score 0)
- Log-probability confidence should be lower for excerpts where human annotators disagree
- Internally focalized paragraphs should contain more sensory language (especially taste, touch, interoception) than externally focalized ones
- Prompt variations should not dramatically alter GPT-4o performance (F1 range within ~5 points)

## Relevance to Project
This paper provides a practical, validated method for automatically annotating narrative perspective (focalization) in generated fiction. For the metanovel project, this enables:

1. **Perspective verification in generated text**: After a story generation system writes a chapter intended to be internally focalized through Character X, GPT-4o can verify that the text actually maintains internal focalization (no omniscient slips, no external-only descriptions where character thoughts should appear)
2. **Focalization consistency checking**: Detect unintended focalization shifts within passages, which readers experience as jarring perspective breaks
3. **Style control feedback**: The correlation between focalization mode and sensory language provides concrete guidance -- if generating internally focalized text, ensure sufficient sensory descriptors; if external, restrict to observable facts
4. **Structural analysis of generated novels**: Map focalization distribution across chapters to verify intended narrative structure (e.g., alternating character perspectives, omniscient framing chapters)
5. **The prompt template** (Figure 1) is directly reusable as an evaluation tool in a story generation pipeline

## Open Questions
- [ ] Does GPT-4o perform as well on non-King, non-horror fiction? Different genres/periods may have different focalization patterns
- [ ] Can the method detect *shifts* within a single paragraph, not just paragraph-level labels?
- [ ] How does focalization annotation interact with unreliable narrators?
- [ ] Would a more balanced training set (more zero examples) improve zero focalization detection in fine-tuned models?
- [ ] Can confidence scores be used to flag passages needing human review in a generation pipeline?

## Collection Cross-References

### Already in Collection
- (none of the cited papers are in the collection)

### New Leads (Not Yet in Collection)
- Genette (1990) -- *Narrative Discourse: An Essay in Method* -- foundational focalization taxonomy; theoretical basis for this entire paper
- Lijuan Chen and Lv (2023) -- "How literary text reading is influenced by narrative voice and focalization" -- eye-tracking evidence linking focalization to reading behavior
- Lynott et al. (2020) -- Lancaster Sensorimotor Norms -- the lexicon used for sensory language measurement; directly reusable

### Cited By (in Collection)
- (none found)

### Conceptual Links (not citation-based)
- **Akimoto_2012_NarratologicalNarrativeDiscourse** — (Strong) Computationally formalizes Genette's tense and partial mood categories as 13 tree-transformation discourse techniques, but does not implement focalization. This paper (Hicke) provides a modern LLM-based treatment of exactly the Genette category Akimoto leaves incomplete, demonstrating that GPT-4o can classify focalization modes at human-level accuracy.
- **Girju_2021_InterSenseSensoryBlending** — (Strong) Girju's corpus analysis of sensory descriptor blending across 8,000+ fiction books provides the lexical evidence base for Hicke's finding that internal focalization correlates with taste/touch/smell language. Girju identifies specific sensory blending clusters (smell-taste-touch form tight clusters; sight is isolated) that map directly onto the sense modalities Hicke finds enriched in internally focalized text, providing a complementary bottom-up (distributional semantics) perspective on the same phenomenon Hicke measures top-down (focalization classification + sensory lexicon correlation).
- **Troiano_2024_CLAUSEATLAS** — (Strong) Both papers use LLMs to annotate literary text at the paragraph/clause level for narratological categories derived from narrative theory. CLAUSE-ATLAS annotates for information type (event, subjective experience, contextual information); Hicke annotates for focalization mode (internal, external, zero). The "subjective experience" category in CLAUSE-ATLAS partially overlaps with internal focalization, and together these provide complementary annotation layers: what kind of information is conveyed vs. through whose perspective.
- **Wu_2025_ImmersionAgencyInteractiveDrama** — (Moderate) Wu operationalizes immersion as a measurable dimension of interactive drama quality. Hicke provides evidence that focalization mode directly relates to immersion via sensory language density. Focalization annotation could serve as a concrete mechanism for evaluating and controlling Wu's immersion dimension.
- **Brei_2025_UnreliableNarrators** — (Moderate) Both papers computationally operationalize narratological concepts for LLM annotation. Brei classifies unreliable narrators; Hicke classifies focalization modes. Unreliable narration is often conveyed through internal focalization, making these complementary diagnostic tools for narrative perspective analysis.
- **Livytska_2021_NarrativeDiscourseEmergent** — (Moderate) Livytska theorizes narrative as emergent with the Umwelt concept bounding character perception. Hicke's focalization taxonomy operationalizes exactly this: internal focalization = bounded Umwelt of one character, external = observer Umwelt, zero = unbounded access.
- **Liu_2026_NarrativeTheoryLLMSurvey** — (Strong) Liu's survey identifies narration-level work (including focalization) as understudied in LLM narrative research. Hicke's focalization annotation directly fills this gap, providing a concrete example of operationalizing Genette's categories at the narration level that Liu calls for.

## Related Work Worth Reading
- Genette 1990 [19] -- *Narrative Discourse: An Essay in Method* -- the original focalization taxonomy
- Bal and Boheemen 2009 [7] -- *Narratology: Introduction to the Theory of Narrative* -- revised approach to focalization
- Niederhoff 2014 [34] -- "Focalization" in *The Living Handbook of Narratology* -- discusses the external/zero distinction
- Lijuan Chen and Lv 2023 [29] -- "How literary text reading is influenced by narrative voice and focalization" -- eye-tracking evidence linking focalization to reading behavior
- Bruhns and Koppe 2024 [10] -- "Internal Focalization and Seeing through a Character's Eyes" -- philosophical analysis of internal focalization and immersion
