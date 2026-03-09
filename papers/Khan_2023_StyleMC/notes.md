# Learning to Generate Text in Arbitrary Writing Styles

**Authors:** Aleem Khan, Andrew Wang, Sophia Hager, Nicholas Andrews
**Year:** 2023 (revised March 2024)
**Venue:** arXiv preprint (arXiv:2312.17242), Computation and Language
**DOI/URL:** https://arxiv.org/abs/2312.17242

## One-Sentence Summary
StyleMC provides a method for guiding pre-trained language models to generate text matching an arbitrary author's fine-grained writing style from just a few writing samples, using contrastively-trained style representations and energy-based sequence-level inference without fine-tuning the base LM.

## Problem Addressed
Instruction-tuned LMs can emulate well-known styles (formal, informal, literary) but struggle to reproduce the specific, fine-grained stylistic patterns of an arbitrary author given only a small writing sample. The tension between fluency (generating likely tokens) and style adherence (generating unlikely tokens characteristic of an author) makes direct prompting insufficient for author-specific style control.

## Key Contributions
- **StyleMC framework**: Combines an author-adapted LM with a contrastively-trained style representation and energy-based sequence-level inference (EBM) using MCMC to simultaneously satisfy style, fluency, and meaning constraints
- **Future regressor for style control**: A lightweight neural network that predicts whether a text prefix will converge to a target style vector, enabling token-level re-scoring during autoregressive generation
- **Product-of-experts EBM formulation**: Enables combining multiple soft constraints (style adherence, fluency, semantic similarity, edit distance) in a principled probabilistic framework
- **Style vector interpolation**: Demonstrates that interpolating between style embeddings produces interpretable intermediate outputs (e.g., gradual changes in capitalization or punctuation rates)
- **Anonymization application**: Style transfer can defeat authorship attribution systems, reducing detection accuracy
- **Outperforms GPT-3, GPT-3.5, and GPT-4** on style control metrics while using much smaller models (OPT-1.3B + 82M regressor)

## Methodology

### Overview
1. Extract a dense style vector $f(y)$ from a few writing samples $y = (y_1, y_2, \ldots)$ of the target author using a contrastively-trained representation model
2. Train a lightweight "future regressor" that predicts whether a text prefix will exhibit the target style
3. Use the future regressor to re-score the predictive distribution of a pre-trained LM at each token, yielding an author-specific LM
4. For sequence-level inference (style transfer), combine multiple experts in an EBM and sample via Metropolis-Hastings (MH) using T5 as the proposal distribution

### Two Settings
- **Style-controlled generation (Section 3.1 + 4)**: Unconditional generation in target style. Uses only the future regressor ($E_1$) and author-specific fluency ($E_2$)
- **Style transfer (Section 3.2 + 5)**: Revise existing text to match target style while preserving meaning. Uses $E_1$, $E_2$ plus semantic similarity ($E_3$) and edit distance ($E_4$) experts

## Key Equations

### Autoregressive LM with control attribute
$$p(x \mid c) = \prod_{i=1}^{n} p(x_i \mid x_1, \ldots, x_{i-1}, c)$$

Factored via Bayes' rule:
$$p(x_i \mid x_{1:i-1}, c) \propto \underbrace{p(c \mid x_{1:i})}_{Control} \underbrace{p(x_i \mid x_{1:i-1})}_{LM}$$

### Future Regressor
Control vectors are distributed as multivariate Normal:
$$\mu := \text{MLP}_\phi(\mathbf{z})$$
$$\Sigma := \text{diag}(\text{softplus}(\text{MLP}_\eta(\mathbf{z})))$$
Where $\mathbf{z} = g_\theta(x_{1:i})$ is a shared representation, and parameters $\Theta = (\theta, \phi, \eta)$ are optimized to maximize log-likelihood of observed control vectors.

### Product-of-Experts Energy-Based Model
$$p(x \mid y) \propto e^{-\sum_i \alpha_i E_i(x, y)} \tag{1}$$

Where experts $E_i$ correspond to soft constraints and weights $\alpha_i$ balance them.

### Expert Definitions

**$E_1$ (Author-specific fluency)**: Negative log-probability of $x$ under the author-adapted LM. Averages per-token log-probs to avoid length bias.

**$E_2$ (Style similarity)**: Negative angular similarity between the style vector of the generated text $f(x)$ and the target style vector $f(y)$. For short text, uses context from same-author samples: $E_2(x, y)$ computed on full writing sample $x = (x_1, x_2, \ldots)$ rather than individual $x_i$.

**$E_3$ (Semantic similarity)**: Measures meaning preservation for style transfer. Uses SBERT (all-MiniLM-L12-v2 Sentence Transformers).

**$E_4$ (Edit distance)**: Hamming distance between $x$ and $x^{(0)}$ (initial text) to enforce minimal revisions.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Style samples per author | $N$ | count | 16 | 5-30 | More samples improve style representation quality (Fig 2) |
| Style vector model (UAR) | - | - | LUAR | - | Trained on 1M Reddit users, contrastive objective |
| Style vector model (CISR) | - | - | AnnaWegmann/Style-Embedding | - | Content-independent style representations |
| Forward regressor architecture | $g_\theta$ | - | OPT-1.3B | - | Applied to OPT-1.3B to capture author-specific fluencies |
| Forward regressor training batch | - | count | 64 | - | - |
| Forward regressor learning rate | - | - | $1 \times 10^{-6}$ | - | For 100k steps |
| Forward regressor GPU | - | - | Single V100 | - | - |
| Expert weight (language model) | - | - | 0.001 | - | On weighted sum selection criteria |
| Expert weight (style model) | - | - | 0.999 | - | On weighted sum selection criteria |
| Style expert threshold | - | - | -5 | - | For style similarity threshold |
| Max generation length | - | tokens | 32 | - | For style-controlled generation |
| Max generation length (transfer) | - | tokens | 64 | - | For style transfer |
| Temperature | - | - | 1.0 | - | For all GPT baseline models |
| Frequency penalty | - | - | 2 | - | For all GPT baseline models |
| Proposal model (MH sampler) | - | - | T5-3B | - | Encoder-decoder, in-filling objective |
| MH steps per sequence | - | count | 80x seq length | - | Fixed number of steps |
| MH epochs (style transfer) | - | count | 5 | - | Iterates over tokens in batch |
| Tokens masked per step | - | count | 2 | - | Best results with masking 2 at a time |
| POS constraint | - | - | No noun edits | - | Part-of-speech tagger prevents editing nouns during style transfer |
| Semantic similarity model | - | - | all-MiniLM-L12-v2 | - | Sentence Transformers for meaning preservation |
| Style eval models | - | - | all-mpnet-base-v2, GTR (Ni et al. 2021) | - | SBERT and GTR for semantic similarity metrics |
| Fluency evaluator | - | - | Mistral-7B | - | Used to measure perplexity of generated text |

## Implementation Details

### Data
- Training: Reddit data via Pushshift API (Baumgartner et al., 2020)
- 1M Reddit users, each contributing at least 100 comments
- Test split: 800 authors across 4 subreddits: `/r/wsb`, `/r/AskHistorians`, `/r/news`, `/r/australia`
- Validation: additional split from `/r/wsb`
- Average writing sample: 68 words each

### Future Regressor Training
- For each training instance $(\mathbf{c}, x)$, create augmented set of all prefixes: $(\mathbf{c}, x_{1:1}), (\mathbf{c}, x_{1:2}), \ldots, (\mathbf{c}, x_{1:n})$
- Target $\mathbf{c}$ is same for all prefixes (regressor predicts whether style will hold for full text based on prefix)
- Initialize $g_\theta$ using the same model that extracted reference control vectors (1.4% improvement over random init)
- Diagonal covariance assumption: each component of control vector treated as independent

### MCMC Inference (Style Transfer)
1. Start from initial text $x^{(0)}$
2. At each step: sample a document $i$ uniformly at random from the batch
3. Make proposals according to T5: mask a fixed number of tokens, T5 in-fills
4. Evaluate $E_2(x, y)$ on entire sampler state (all documents), not just the edited document -- captures sequence-level style consistency
5. Run sampler for 80x sequence length steps
6. Record intermediate states, compute energy for each, select argmax as final output

### POS-Based Noun Constraints (Style Transfer)
- Hypothesis: nouns characterize content, not style
- Part-of-speech tagger (Sajjad et al., 2022) tags each token
- During sampling, model cannot edit tokens tagged as any noun form
- Improves meaning preservation (Table 2: removing noun constraints increases fluency degradation to 807.43% and drops style similarity)

### Language Models Used
- Base LMs: OPT variants (1.3B, 2.7B, 6.7B) and MPT-7B
- EBMs use T5-3B as proposal distribution
- No fine-tuning of base LMs -- the future regressor is the only trained component
- Single NVIDIA V100 GPU sufficient for most experiments (two V100s for 7B parameter experiments)

## Figures of Interest
- **Fig 1 (page 0):** Overview of StyleMC for style transfer -- shows MCMC loop with style vector, EBM, content vector, and accepted/rejected proposals
- **Fig 2 (page 6):** Style similarity vs. number of in-context examples -- StyleMC significantly outperforms GPT-3/3.5/4 prompting, and more examples improve quality
- **Fig 3 (page 8):** Style vector interpolation -- shows monotonic change in capitalization % and punctuation % as interpolation weight moves between nocaps/nopunct and normal style vectors

## Results Summary

### Style-Controlled Generation (Table 1)
- StyleMC (Revise Future Regressor): UAR=0.849, CISR=0.762 -- best style metrics, approaching human reference (0.852/0.864)
- StyleMC (Revise GPT-4): UAR=0.838, CISR=0.736 -- significant improvement from revising GPT-4 outputs
- Future Regressor alone with OPT-1.3B: UAR=0.791, already competitive
- Larger OPT models (2.7B, 6.7B) show diminishing returns for style metrics
- All results statistically significant vs GPT-4 at $p < 10^{-7}$

### Style Transfer (Table 2)
- StyleMC: UAR=0.768, CISR=0.618, SBERT=0.968, GTR=0.978 -- best style with excellent meaning preservation
- StyleMC with GPT-4 initialization: UAR=0.791, CISR=0.802 -- best overall
- Ablations show style expert removal causes largest degradation; fluency expert removal causes most meaning loss
- Trade-off between style accuracy and content preservation controlled via hyperparameters

### Anonymization (Table 4)
- Style transfer increases EER from 0.116 to 0.363 (higher = more anonymization)
- Levenshtein distance only 14.71 (vs 62-72 for GPT baselines) -- more efficient edits

### Detection of Generated Text (Table 5)
- Zero-shot: StyleMC text detected at 0.547 accuracy vs GPT-3 at 0.676 -- closer to human
- With in-domain training: StyleMC at 0.831 vs GPT-3 at 0.972

## Limitations
- Relies entirely on automatic evaluation metrics (no human evaluation of style quality)
- Style representations trained on Reddit (social media); may not generalize to literary prose
- Diagonal covariance assumption treats style dimensions as independent
- Social media biases: prevalence of English, demographic skew in Reddit data
- Authorship attribution evaluation declined due to need for forensic linguists
- Style and content cannot be fully disentangled -- optimizing one affects the other

## Testable Properties
- **Style similarity monotonicity**: Increasing the number of in-context examples $N$ must monotonically increase style similarity scores (Fig 2 demonstrates this)
- **Interpolation linearity**: Interpolating style vectors between two known styles (e.g., nocaps and normal) should produce monotonic change in the interpolated stylistic feature (capitalization rate, punctuation rate)
- **Expert ablation ordering**: Full EBM must outperform any single-expert ablation on the combined style+meaning metric
- **Edit distance bound**: StyleMC style transfer Levenshtein distance must be less than GPT baseline Levenshtein distance for equivalent or better style metrics (Table 2/4 confirm this)
- **EER increase**: Applying style transfer to text must increase Equal Error Rate of authorship attribution system compared to the original text

## Relevance to Project
This paper is relevant to story generation systems that need to produce text in specific authorial voices or character-specific writing styles. The key applicable patterns are:
1. **Style representation as a control vector**: Using contrastively-trained embeddings to capture and transfer fine-grained stylistic features (dialect, punctuation, capitalization patterns) that go beyond coarse categories like "formal/informal"
2. **Product-of-experts framework**: The EBM formulation for combining multiple soft constraints (style, fluency, meaning) is a general pattern applicable to any constrained text generation task
3. **MCMC-based text revision**: The Metropolis-Hastings sampling approach for iteratively revising text to satisfy constraints could be applied to narrative style consistency
4. **No fine-tuning required**: The approach works by re-scoring an existing LM's outputs, making it applicable as a post-processing layer on any generation system

## Open Questions
- [ ] How well do Reddit-trained style representations transfer to literary/narrative prose?
- [ ] Can the approach handle longer text (>64 tokens) -- novel chapters are thousands of tokens
- [ ] What is the computational cost of MCMC inference for longer sequences?
- [ ] Could hierarchical style vectors capture both sentence-level and paragraph-level style?
- [ ] How does this compare to more recent style transfer approaches using instruction-tuned models?

## Related Work Worth Reading
- Rivera-Soto et al. (2021) - "Learning universal authorship representations" (LUAR) - the style representation model used
- Wegmann et al. (2022) - "Same author or just same topic?" - content-independent style representations (CISR)
- Yang and Klein (2021) - "Fudge: Controlled text generation with future discriminators" - the future regressor concept this paper extends
- Mireshghallah et al. (2022) - "Mix and match: Learning-free controllable text generation using energy language models" - EBM for text generation
- Riley et al. (2021) - "Textsettr: Few-shot text style extraction and tunable targeted restyling" - alternative few-shot style transfer

## Collection Cross-References

### Already in Collection
- **Wang_2024_Weaver** - Weaver addresses writing style through continual pre-training and preference alignment; StyleMC provides a complementary inference-time approach that doesn't require fine-tuning

### New Leads (Not Yet in Collection)
- Yang and Klein (2021) - "Fudge" - future discriminators for controlled generation, foundational to StyleMC's approach
- Riley et al. (2021) - "Textsettr" - few-shot style extraction/restyling, alternative approach
- Hallinan et al. (2023) - "Steer: Unified style transfer with expert reinforcement" - more recent style transfer with RL
- Rivera-Soto et al. (2021) - "Learning universal authorship representations" (LUAR) - the core style representation model

### Supersedes or Recontextualizes
- None identified -- this paper addresses a distinct problem (inference-time style control) from the narrative planning/generation papers in the collection
