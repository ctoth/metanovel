# Counterfactual Story Reasoning and Generation

**Authors:** Lianhui Qin, Antoine Bosselut, Ari Holtzman, Chandra Bhagavatula, Elizabeth Clark, Yejin Choi
**Year:** 2019
**Venue:** EMNLP 2019
**DOI/URL:** https://arxiv.org/abs/1909.04076

## One-Sentence Summary
Introduces the Counterfactual Story Rewriting task and TIMETRAVEL dataset (~30K counterfactual revisions of ROCStories) for evaluating whether models can minimally revise stories when a causal premise changes, revealing that GPT/GPT-2 models struggle with true causal reasoning despite surface-level generation competence.

## Problem Addressed
No existing benchmark explicitly evaluated counterfactual reasoning in narratives — the ability to predict how changing one event would cascade through a story's causal chain while preserving invariant elements.

## Key Contributions
- **Counterfactual Story Rewriting task**: Given a 5-sentence story and a counterfactual replacement for the second sentence, minimally rewrite the ending (sentences 3-5) to be consistent
- **TIMETRAVEL dataset**: 29,849 counterfactual rewritings with human-generated revisions, plus 80,115 additional counterfactual "branches" without rewritten endings
- **Causal invariance concept**: The key challenge is identifying which story elements are causally dependent on the changed event vs. which are invariant
- **Finding that models struggle**: Even fine-tuned GPT-2 models operate on pattern matching rather than genuine causal understanding

## Methodology

### Task Definition
- Story $S = (s_1, \ldots, s_5)$ where $s_1$ = premise, $s_2$ = initial context, $s_{3:5}$ = original ending
- Given counterfactual sentence $s'_2$ (contrary to $s_2$), rewrite $s'_{3:5}$ to be:
  1. Consistent with original premise $s_1$
  2. Consistent with counterfactual $s'_2$
  3. Minimally edited from original ending

### Data Collection (Two-step AMT pipeline)
1. **Step 1**: Workers write counterfactual $s'_2$ based on $s_2$ — must be topically related, relevant to premise, influential to subsequent storyline
2. **Step 2**: Different workers rewrite ending given $(s_1, s'_2)$ and original story — minimal edits to make coherent again

### Training Approaches
- **Zero-shot (ZS)**: Pretrained GPT/GPT-2 generate from $(s_1, s'_2)$
- **Fine-tuning (FT)**: Maximize $\mathcal{L}^{ft}(\theta) = \log p_\theta(S)$ on ROCStories
- **Fine-tuning + Counterfactual (FT+CF)**: Add $\mathcal{L}^{cf}(\theta) = \log p_\theta(s'_2|s_1)$ to learn counterfactual distributions
- **Reconstruction + Counterfactual (RC+CF)**: Add reconstruction objective $\mathcal{L}^{rc}(\theta) = \log p_\theta(s_{3:5}|S, [s], s_1, [mask])$ to encourage preserving original ending
- **Supervised (Sup)**: Train directly on human-annotated counterfactual rewrites

## Key Equations

$$\mathcal{L}^{ft}(\theta) = \log p_\theta(S)$$

Fine-tuning on original story distribution.

$$\mathcal{L}^{cf}(\theta) = \log p_\theta(s'_2|s_1)$$

Counterfactual objective: learn to generate counterfactual given premise.

$$\mathcal{L}^{ft+cf}(\theta) = \mathcal{L}^{ft} + \mathcal{L}^{cf}$$

Combined fine-tuning + counterfactual loss.

$$\mathcal{L}^{rc}(\theta) = \log p_\theta(s_{3:5}|S, [s], s_1, [mask])$$

Reconstruction objective encouraging models to preserve original endings where possible.

$$\mathcal{L}^{s}(\theta) = \log p_\theta(s'_{3:5}|S, [s], s_1, s'_2)$$

Supervised objective on human-written counterfactual rewrites.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Max sequence length | - | tokens | 128 | - | Sufficient for 5-sentence stories |
| Learning rate (GPT2) | - | - | 10^-5 | - | Adam optimizer |
| Learning rate (GPT) | - | - | 6.25x10^-5 | - | Adam optimizer |
| Minibatch size | - | - | 2 | - | GPT2 |
| Training iterations | - | - | 10K | - | Early stopping |
| Temperature | - | - | 0.7 | - | top-k sampling |
| k (top-k) | - | - | 40 | - | At inference |

## Implementation Details
- Built on ROCStories corpus (98,159 five-sentence stories)
- TIMETRAVEL: 96,867 counterfactual contexts, 16,752 edited endings for training
- Dev/Test: 5,613/7,484 counterfactual contexts, 5,613/7,484 edited endings (3 endings per dev, 4 per test)
- Code/data: https://github.com/qkaren/Counterfactual-StoryRW
- Models: GPT (12-layer decoder, BPE 40K vocab), GPT-2 Small/Medium (BPE 50,257 vocab)

## Figures of Interest
- **Fig 1 (page 1):** Illustrative example of counterfactual story rewriting — Halloween costume story showing how changing "vampire" to "werewolf" cascades through subsequent events
- **Table 1 (page 4):** Example TIMETRAVEL instances showing premise/initial/original ending/counterfactual/edited ending
- **Table 3 (page 5):** Model output comparison showing qualitative differences between approaches
- **Table 4 (page 6):** Likert scores across all 14 model variants — human baseline at 2.83/2.55/2.52

## Results Summary
- **Human scores** (3-point Likert): Premise consistency 2.83, Plot relevance 2.55, Counterfactual adherence 2.52
- **Best model** (GPT2-M + Sup): 2.75/2.62/1.82 — good at premise and plot, poor at counterfactual reasoning
- **Key finding**: Supervised models adhere to plot better but DON'T actually reason about counterfactuals — they learn to paraphrase original endings
- **Unsupervised RC+CF** actually better at counterfactual adherence than supervised, but worse at plot
- **Automatic metrics** (BLEU, ROUGE, BERTScore) correlate with premise/plot questions but NEGATIVELY correlate with counterfactual question — making them misleading
- Inter-annotator agreement: Krippendorff's alpha = 0.42 (moderate)

## Limitations
- Limited to 5-sentence ROCStories (very short narratives)
- Counterfactual always at sentence 2 position (no flexibility in intervention point)
- Models can exploit surface patterns without genuine causal reasoning
- Automatic metrics fail to capture counterfactual reasoning quality
- Supervised training may encourage copying rather than reasoning

## Testable Properties
- Rewritten ending must be consistent with both original premise and counterfactual event
- Rewritten ending should be minimally different from original ending (causal invariance)
- Elements causally independent of the changed event should remain unchanged
- Standard text overlap metrics (BLEU, ROUGE) should NOT be used alone — they anti-correlate with counterfactual quality

## Relevance to Project
**Medium relevance.** The paper's core contribution — the concept of causal invariance in story revision — is directly relevant to consistency checking in story generation systems. When a revision loop changes one story element, the system needs to identify what must change downstream (causal dependents) vs. what should be preserved (causal invariants). The TIMETRAVEL dataset could serve as a test bed for evaluating whether a consistency checker correctly identifies causal chains. The finding that automatic metrics anti-correlate with counterfactual quality is an important warning for evaluation pipeline design. However, the paper operates on 5-sentence stories, far from novel-scale generation.

## Open Questions
- [ ] How does causal invariance detection scale to longer narratives?
- [ ] Can the reconstruction + counterfactual objective be adapted for consistency checking?
- [ ] What does the negative metric correlation imply for using BLEU/ROUGE in story revision evaluation?

## Related Work Worth Reading
- Pearl (2000) — *Causality: models, reasoning, and inference* — formal counterfactual framework
- Sap et al. (2019) — ATOMIC: commonsense knowledge atlas for if-then reasoning
- Bottou (2019) — Learning representations using causal invariance (ICLR)
