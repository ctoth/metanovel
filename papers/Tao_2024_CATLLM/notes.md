# CAT-LLM: Style-enhanced Large Language Models with Text Style Definition for Chinese Article-style Transfer

**Authors:** Zhen Tao, Dinghao Xi, Zhiyu Li, Liumin Tang, Wei Xu
**Year:** 2024
**Venue:** J. ACM, Vol. 37, No. 4, Article 111 (August 2025); arXiv:2401.05707
**DOI/URL:** https://arxiv.org/abs/2401.05707

## One-Sentence Summary
This paper provides a pluggable Text Style Definition (TSD) module that extracts multi-level stylistic features (word-level and sentence-level) from Chinese texts and uses them as structured prompts to guide LLMs in performing article-style transfer with high style accuracy and content preservation.

## Problem Addressed
Existing text style transfer methods struggle with long Chinese texts because they cannot handle the complexity of Chinese rhetoric, structure, and cultural nuance. LLMs reading articles directly produce hallucinations and lack understanding of overall style. There were no parallel datasets for Chinese article-style transfer evaluation, and no systematic way to define and quantify Chinese writing style for LLM consumption.

## Key Contributions
- CAT-LLM framework: A Chinese Article-style Transfer framework based on LLMs with a pluggable TSD module
- Text Style Definition (TSD) module: A machine-learning-based module that extracts style features at both word and sentence levels, producing structured style definitions that serve as prompts
- Ten parallel datasets: Created using ChatGPT to generate styleless versions of ten distinct Chinese text types (5 literary + 5 non-literary), enabling systematic evaluation
- State-of-the-art results: CAT+GPT-3.5-Turbo achieves transfer accuracy F1 of ~80% and content preservation F1 of ~95% across most datasets

## Methodology

The CAT-LLM framework operates in 8 stages:

1. **Data Collection and Preprocessing**: Split corpus D_i into style definition part D_i1 and style transfer part D_i2
2. **Text Style Definition Module (TSD)**: Extract style features from D_i1 at word and sentence levels
3. **Text Style Definition**: Generate structured textual description F of the style
4. **Text Style Removal**: Transform D_i2 into styleless text D'_i2 using ChatGPT (for dataset creation)
5. **Style-enhanced Prompt Construction**: Combine task description, original text, style definition, and output indication
6. **CAT-LLM Generated Text**: LLM generates style-transferred text D''_i2
7. **Automatic Evaluation**: BLEU-1, BLEU-2, BERTScore (Precision, Recall, F1)
8. **Human Rating**: Transfer accuracy, content preservation, fluency (0-100 scale)

### TSD Module Details

**Word Level Features** ($f_W$):
- Part of Speech ($f_{ps}$): POS distribution via jieba tokenizer
- Word Length ($f_l$): Top $K_l$ word length categories
- Monosyllabic/Polysyllabic words ($f_{mo}$, $f_{po}$): Top $K_{sy}$ frequent words in each group
- Modal particles ($f_{modal}$): Top $K_{modal}$ via regex matching against databases
- Idioms ($f_{idiom}$): Top $K_{idiom}$ via regex matching against idiom database

**Sentence Level Features** ($f_S$):
- Sentence length ($f_{len}$): Average sentence length as len(C)/len(S)
- Long-short sentences ($f_{ls}$): Classification with threshold theta=20 words
- Emotion ($f_{em}$): ERNIE model fine-tuned on OCEMOTION (7 categories)
- Sentence structure ($f_{st}$): MacBERT fine-tuned for integrated vs scattered classification
- Rhetoric ($f_{rhe}$): MacBERT fine-tuned for 9 rhetorical devices + none

## Key Equations

### POS Style (Eq. 1-2)
$$f_{ps} = \underset{i \in \{1,2,...,n_w\}}{\text{argmax}} \{I_{ps}(w_i, t_i)\}$$

$$I_{ps}(w_i, t_i) = \sum_{j=1}^{n_w} \delta(t_j - t_i) \cdot \mathbb{1}(w_j = w_i)$$

Where $\delta(t_j - t_i)$ is the Kronecker delta (1 if POS tags match), $\mathbb{1}(\cdot)$ is an indicator function.

### Word Length (Eq. 3)
$$f_l = \underset{i \in \{1,2,...,n_w\}}{\text{argTop}} K_l\{I_l(len(w_i))\}$$

### Monosyllabic/Polysyllabic Words (Eq. 4)
$$f_{mo}, f_{po} = \text{argTop}K_{sy}\{freq(W_{mo}, W_{po})\}$$

### Modal Particles and Idioms (Eq. 5-6)
$$f_{modal} = \underset{i \in \{1,2,...,n_w\}}{\text{argTop}} K_{modal}\{freq(Re(w_i, D_{modal}))\}$$
$$f_{idiom} = \underset{i \in \{1,2,...,n_w\}}{\text{argTop}} K_{idiom}\{freq(Re(w_i, D_{idiom}))\}$$

### Combined Word Feature (Eq. 7)
$$f_W = \text{Concat}(f_{ps} \oplus f_l \oplus f_{mo} \oplus f_{po} \oplus f_{modal} \oplus f_{idiom})$$

### Sentence Length (Eq. 8)
$$f_{len} = len(C)/len(S)$$

### Long-Short Sentence Classification (Eq. 9-10)
$$f_{ls} = \underset{i \in \{1,2,...,n_s\}}{\text{argmax}} \{I_{ls}(s_i)\}$$
$$I_{ls}(s_i) = \sum_{j=1}^{n_s} \delta(len(s_j) - \theta)$$

Where $\theta = 20$ words is the threshold for long vs short sentences.

### Emotion (Eq. 11)
$$f_{em} = \underset{j \in \{1,2,...,7\}}{\text{argmax}} \left\{\sum_{i=1}^{n_s} I_{em}(\text{Emotion}_M(s_i, e_j))\right\}$$

Seven emotion categories: sadness, happiness, disgust, anger, like, surprise, fear.

### Sentence Structure (Eq. 12)
$$f_{st} = \underset{i \in \{1,2,...,n_s\}}{\text{argmax}} \{I_{st}(BERT_{st}(s_i))\}$$

### Rhetoric (Eq. 13)
$$f_{rhe} = \underset{i \in \{1,2,...,n_s\}}{\text{argTop}} K_{rhe}\{I_{rhe}(BERT_{rhe}(s_i))\}$$

Nine rhetorical devices: metaphor, personification, exaggeration, citation, parallelism, irony, rhetorical questioning, statement, duality.

### Combined Sentence Feature (Eq. 14)
$$f_S = \text{Concat}(f_{len} \oplus f_{ls} \oplus f_{em} \oplus f_{st} \oplus f_{rhe})$$

### Final Style Definition (Eq. 15)
$$F = \text{Concat}(f_W \oplus f_S)$$

### BLEU (Eq. 16)
$$\text{BLEU} = BP \cdot \exp\left(\sum_{n=1}^{N} w_n \log p_n\right)$$

### BERTScore (Eq. 17)
$$\text{BERTScore} = \frac{1}{|T|} \sum_{t \in T} \max_{r \in R} \{\text{Sim}(\text{BERT}(t), \text{BERT}(r))\}$$

### Cosine Similarity (Eq. 18)
$$\text{Sim}(a, b) = \frac{a \cdot b}{\|a\| \|b\|}$$

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Word length categories | $K_l$ | count | 4 | - | Top K word length categories |
| Syllabic word count | $K_{sy}$ | count | 2 | - | Top K monosyllabic/polysyllabic words |
| Modal particle count | $K_{modal}$ | count | 6 | - | Top K modal particles |
| Idiom count | $K_{idiom}$ | count | 8 | - | Top K idioms |
| Rhetorical device count | $K_{rhe}$ | count | 2 | - | Top K rhetorical devices per sentence |
| Long/short threshold | $\theta$ | words | 20 | - | Sentence classified as long if > theta |
| LLM temperature | - | - | 0.5 | - | For LLM generation |
| LLM seed | - | - | 42 | - | Fixed for reproducibility |
| Emotion categories | - | count | 7 | - | sadness, happiness, disgust, anger, like, surprise, fear |
| Sentence structure classes | - | count | 2 | - | Integrated vs scattered |
| Rhetorical device classes | - | count | 10 | - | 9 devices + none |
| Integrated/scattered dataset | - | instances/class | 600 | - | Binary classification training |
| Rhetoric dataset | - | instances/class | 600 | - | Ten-class classification training |
| Test samples per book | - | count | ~400 | - | 120-140 words each |
| Transfer runs per sample | - | count | 10 | - | Averaged for final metrics |

## Implementation Details
- **Tokenization**: jieba library for Chinese word segmentation and POS tagging
- **Modal particle database**: Baidu Baike (baike.baidu.com)
- **Idiom database**: github.com/crazywhalecc/idiom-database
- **Emotion model**: ERNIE (PaddlePaddle) fine-tuned on OCEMOTION dataset
- **Sentence structure model**: MacBERT fine-tuned for integrated/scattered binary classification (600 instances/class, generated by ChatGPT)
- **Rhetoric model**: MacBERT fine-tuned for 10-class rhetorical device classification (600 instances/class, generated by ChatGPT)
- **Hardware**: Four RTX 3090 GPUs
- **Style definition ordering**: Word level $f_W$ placed before sentence level $f_S$ in the prompt (ablation shows this ordering matters)
- **Style prompt structure**: Task description + Original text + Style definition + Output indication
- **LLMs tested**: Baichuan2-13B-Chat, ChatGLM3-6B-Chat, GPT-3.5-Turbo, GPT-4-1106-preview
- **Source code**: github.com/TaoZhen1110/CAT-LLM

## Figures of Interest
- **Fig 1 (page 1)**: Example of Chinese article-style transfer (ordinary text vs Lu Xun style)
- **Fig 2 (page 6)**: Complete CAT-LLM framework illustration showing all 8 stages
- **Fig 3 (page 11)**: Style-enhanced article-style transfer prompt template
- **Fig 4 (page 16)**: Stacked bar charts comparing model performance on Social Media and Legal Document datasets
- **Fig 5 (page 20)**: Case study on Fortress Besieged dataset showing output from multiple models
- **Fig 6 (page 21)**: t-SNE visualization of stylistic features showing CAT+GPT-3.5-Turbo generated text most closely resembles ground truth

## Results Summary

### Automatic Evaluation (Table 3 - Fortress Besieged, News, Wikipedia)
- **Best overall**: CAT+GPT-3.5-Turbo achieves highest transfer accuracy F1 (~80%) and high content preservation F1 (~96%)
- **CAT+GPT-3.5-Turbo on Fortress Besieged**: Transfer BLEU-1=47.63, BLEU-2=27.05, F1=79.36; Content BLEU-1=88.96, F1=96.47
- **GPT-4 underperforms GPT-3.5-Turbo** on style transfer due to its "creative freedom" overriding style constraints
- **Baseline models** (Style Transformer, RALoCN, StyleLM, SDR, DRAG, StoryTrans) achieve lower transfer accuracy but higher content preservation (they tend to merely copy input)
- **Role-play approach** works for familiar styles but weakens for unfamiliar ones

### Ablation Study (Table 5)
- **Word+Sentence** combined definition yields best results
- Word-level prompts contribute more to transfer accuracy than sentence-level
- Ordering matters: word before sentence works better than reverse

### Human Evaluation (Table 4)
- CAT-based models consistently score highest across transfer accuracy, content preservation, and fluency
- CAT+GPT-3.5-Turbo achieves human transfer accuracy scores of 93-96, content preservation 90-97, fluency 85-95

## Limitations
- Optimized only for Chinese text; applicability to other languages is restricted
- Challenges remain in minimizing hallucinated content during style transfer
- More complex stylistic features (emotional tones, domain-specific attributes) not fully captured
- Evaluation metrics (BLEU, BERTScore) have limitations for nuanced style assessment - future work should include readability and creativity metrics
- The TSD module relies on pre-trained Chinese-specific models (ERNIE, MacBERT, jieba) that would need replacement for other languages

## Testable Properties
- Combined word+sentence style features must always produce better transfer F1 than either alone (ablation invariant)
- Content preservation F1 should remain above 90% when style transfer is applied (the framework's design constraint)
- Word-level features placed before sentence-level features in prompt should yield higher transfer accuracy than reverse order
- Transfer accuracy with TSD module should exceed role-playing-only approach for unfamiliar/complex styles
- Generated text's t-SNE stylistic feature distribution should cluster closer to ground truth than baseline approaches

## Relevance to Project
The TSD module's approach to systematically decomposing and quantifying writing style at multiple linguistic levels (POS distribution, word length, modal particles, idioms, sentence length, emotion, sentence structure, rhetoric) is directly applicable to defining and controlling authorial style in story generation systems. The style-enhanced prompting pattern -- where extracted stylistic features are converted to natural language descriptions and included in generation prompts -- could be adapted for guiding LLMs to write in specific narrative voices or match target author styles. The parallel dataset creation methodology (using LLMs to create styleless versions) provides a reusable pattern for evaluating style consistency in generated narratives.

## Open Questions
- [ ] How well does the TSD approach generalize to English and other languages with different linguistic structures?
- [ ] Could the word/sentence-level style features be used to evaluate style consistency across chapters in long-form narrative generation?
- [ ] Would the TSD module work for detecting and maintaining character voice consistency in multi-character dialogues?
- [ ] The emotion classification uses only 7 categories -- is this granularity sufficient for nuanced narrative tone management?
- [ ] GPT-4 underperformed GPT-3.5-Turbo -- does this pattern hold for newer models, and what does it imply about style-constrained generation?

## Related Work Worth Reading
- StoryTrans [39, 40]: Non-parallel story author-style transfer with discourse representations and content enhancing
- SC2 [37]: Content preservation and style consistency in long text style transfer (ACL 2024)
- DRAG [26]: Director-generator framework for non-parallel author stylized rewriting
- Lai et al. [14]: Multidimensional evaluation for text style transfer using ChatGPT
- Lyu et al. [19]: Fine-grained text style transfer with diffusion-based language models

## Collection Cross-References

### Already in Collection
- None of the cited papers appear to be in the current collection.

### New Leads (Not Yet in Collection)
- Zhao et al. (2024) SC2 [37] - "Content Preservation and Style Consistency in Long Text Style Transfer" - directly relevant for maintaining style in long-form story generation
- Zhu et al. (2023) StoryTrans [39, 40] - "Non-Parallel Story Author-Style Transfer" - relevant for adapting author voice in narrative generation
- Singh et al. (2021) DRAG [26] - "Director-Generator Language Modelling Framework for Non-Parallel Author Stylized Rewriting" - relevant for controllable style in story writing

### Supersedes or Recontextualizes
- None identified in the current collection.
