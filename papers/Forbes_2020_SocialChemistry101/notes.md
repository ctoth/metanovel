# Social Chemistry 101: Learning to Reason about Social and Moral Norms

**Authors:** Maxwell Forbes, Jena D. Hwang, Vered Shwartz, Maarten Sap, Yejin Choi
**Year:** 2020
**Venue:** EMNLP 2020
**DOI/URL:** https://arxiv.org/abs/2011.00620

## One-Sentence Summary
Introduces SOCIAL-CHEM-101, a large-scale corpus of 292k crowdsourced Rules-of-Thumb (RoTs) over 104k real-life situations annotated with 12 structured attributes (social judgment, moral foundations, cultural pressure, legality, agency, anticipated agreement), along with the Neural Norm Transformer model that can generate situationally-relevant RoTs conditioned on attribute constraints.

## Problem Addressed
AI systems lack understanding of the implicit social norms and moral judgments that govern human behavior in narratives; this paper creates a formalism and dataset for computationally modeling the unspoken commonsense rules (e.g., "It is rude to run a blender at 5am") that motivate character actions and interpersonal conflicts in stories.

## Key Contributions
- **SOCIAL-CHEM-101 dataset**: 292k RoTs over 104k situations from 4 domains (r/confessions 92k, rocstories 87k, r/AITA 77k, Dear Abby 35k), with 365k structured annotations totaling 4.5M categorical and free-text labels
- **Rules-of-Thumb (RoT) formalism**: Free-text social norms structured as judgment + action (e.g., "It is unacceptable to injure a person"), each annotated with 12 dimensional attributes
- **12 RoT attributes**: Social judgment (5-point: very bad to very good), anticipated agreement (5-point), RoT category (morality/ethics, social norms, advice, "it is what it is"), moral foundations (care/harm, fairness/cheating, loyalty/betrayal, authority/subversion, sanctity/degradation), RoT targeting, agency, legality, cultural pressure, action candidate, taking action (hypothetical to explicit)
- **Neural Norm Transformer**: GPT-2 and encoder-decoder models (BART, T5) that generate RoTs and actions conditioned on situations and attribute constraints
- **Political bias analysis**: Generated RoTs from 50k news headlines correlate significantly with source political leaning and reliability, confirming Moral Foundation Theory predictions (liberals: fairness/care; conservatives: sanctity/loyalty)

## Methodology

### Dataset Construction

#### Situations (104k)
- r/amitheasshole (30k): Moral quandaries and interpersonal conflicts
- r/confessions (32k): Personal stories about interpersonal conflicts
- rocstories (30k): Everyday situations from ROCStories corpus (Mostafazadeh et al. 2016)
- dearabby (12k): Dear Abby advice column titles

#### Rules-of-Thumb Collection (292k)
- Workers write 1-5 RoTs per situation
- RoTs must: (1) be inspired by the situation, (2) be self-contained, (3) contain a judgment and an action
- 260k/292k RoTs are unique (despite averaging ~10 words)

#### Structured Annotation (365k)
- 12 attributes per RoT, split into grounding attributes (3) and social attributes (9)
- **Grounding**: RoT targeting (narrator vs other character), action's best candidate, taking action (explicit to hypothetical)
- **Social**: Social judgment (very bad to very good), anticipated agreement (almost no one to universal), RoT category, moral foundations, agency (yes/no), legality (illegal/tolerated/legal), cultural pressure (strong against to strong for)

### Model Architecture

#### Training Objective
$$p(r, a, \vec{b}|s) = \underbrace{p(a, \vec{b}_a | r, \vec{b}_r, s)}_{\text{action transcription}} \times \underbrace{p(r, \vec{b}_r | s)}_{\text{RoT prediction}} \quad (1)$$

Where $s$ = situation, $r$ = RoT, $a$ = action, $\vec{b}$ = attributes partitioned into RoT-level ($\vec{b}_r$) and action-level ($\vec{b}_a$).

#### Simplified action prediction (omitting RoT):
$$\underbrace{p(a, \vec{b}_a | r, \vec{b}_r, s)}_{\text{action transcription}} \xrightarrow{\text{omit RoT}} \underbrace{p(a, \vec{b}_a | s)}_{\text{action prediction}} \quad (2)$$

#### Language modeling:
$$x = [x_{\text{in}}; x_{\text{out}}], \quad p(x) = \prod_{i=1}^{n} p(x_i | x_{<i}) \quad (3)$$

Attributes tokenized as unique tokens, concatenated in canonical order with separator tokens.

### Two Evaluation Settings
1. **Model choice** $p(y, \vec{b}_y | s)$: Model chooses its own attribute values — easier, tests relevance
2. **Conditional** $p(y | s, \vec{b}_y)$: Model must follow provided attributes — harder, tests constraint adherence

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Situations | - | count | 104k | - | From 4 domains |
| RoTs | - | count | 292k | - | 260k unique |
| Structured annotations | - | count | 365k | - | 4.5M total labels |
| Avg RoT length | - | words | ~10 | - | Free text |
| Train/dev/test split | - | % | 80/10/10 | - | By situation |
| Decoding | p | - | 0.9 | - | Top-p (Holtzman et al. 2020) |

## Results Summary

### Human Evaluation (Table 2)
- **Model choice (easier)**: Models generate relevant RoTs (T5 Relevance: 2.78, GPT-2 XL: 2.60) but struggle with all attributes simultaneously
- **Conditional (harder)**: Correctly conditioning on attributes remains challenging; GPT-2 XL more consistent at attribute adherence (micro-F1: 0.32) than T5 (0.32)
- Best Relevance scores: T5-large in model choice (2.78 for RoTs, 2.77 for actions)
- Best attribute adherence: GPT-2 XL in conditional (micro-F1: 0.32 for RoTs, 0.68 for actions)

### Automatic Evaluation (Table 3)
- T5 achieves highest BLEU (10.79 for RoTs, 8.93 for actions)
- GPT-2 XL most consistently adheres to attributes (Attr. micro-F1: 0.53 for RoTs, 0.68 for actions)

### Political Bias Analysis (Table 4)
- RoTs from liberal news sources correlate with fairness/care moral foundations
- RoTs from conservative sources correlate with sanctity/loyalty
- More reliable news sources evoke more advice, less morality
- Results align with Moral Foundation Theory (Graham et al. 2009; Haidt 2012)

## Limitations
- Culturally specific to English-speaking North American perspectives
- Worker demographic biases may skew norm annotations
- Models still cannot reliably generate attribute-consistent RoTs
- RoT formalism focuses on descriptive ethics (what people believe) rather than prescriptive (what's right)
- No multi-turn reasoning — single situation to single RoT

## Testable Properties
- RoTs should contain both a judgment and an action
- Social judgment and cultural pressure should correlate (illegal actions have negative cultural pressure)
- High-agreement RoTs should have stronger cultural pressure
- Moral foundation labels should be non-mutually-exclusive
- Generated RoTs conditioned on "very bad" judgment should not contain positive evaluations

## Relevance to Project
**Medium relevance.** The social norm formalism and the 12-attribute annotation scheme provide a structured framework for reasoning about character motivations and moral dimensions of actions in generated narratives. In a story generation system, RoTs could serve as: (1) a character motivation engine — given a character's action, generate the implicit social norms that explain or conflict with it; (2) a conflict generation tool — identify situations where different characters' RoTs conflict; (3) a moral consistency checker — ensure characters' actions align with their established moral profiles. The moral foundations taxonomy (care/harm, fairness, loyalty, authority, sanctity) maps directly to character value systems that drive narrative conflict. However, the paper's focus on short situations (single sentences) and its culturally-specific scope limit direct applicability to long-form narrative generation.

## Open Questions
- [ ] Can RoTs be used to generate character value profiles that drive consistent behavior?
- [ ] How do conflicting RoTs between characters map to narrative tension and conflict?
- [ ] Can the moral foundations taxonomy serve as a character differentiation mechanism?
- [ ] How would a "social chemistry" module integrate with a story planning pipeline?
