# MLD-EA: Check and Complete Narrative Coherence by Introducing Emotions and Actions

**Authors:** Jinming Zhang, Yunfei Long
**Year:** 2024
**Venue:** arXiv preprint (cs.CL)
**DOI/URL:** https://arxiv.org/abs/2412.02897

## One-Sentence Summary
MLD-EA provides a four-module LLM pipeline for detecting logical gaps in short stories by extracting character actions and emotions, locating the missing sentence index, predicting what actions/emotions should fill the gap, and generating a coherent completion sentence.

## Problem Addressed
Existing story generation and understanding systems focus on plot endings or long narrative generation but neglect intra-story logical coherence -- specifically detecting where a sentence is missing and generating one that is both logically and emotionally consistent with surrounding context. There is a gap in detecting narrative logic holes using the interplay between characters' actions and emotions.

## Key Contributions
- A novel task of **narrative logic detection**: given a story with a missing sentence, identify *where* the gap is (sentence index prediction)
- Grounding the model in **cognitive-behavioral theory**: the James-Lange theory of emotion and action-emotion bidirectional influence (actions drive emotions, emotions drive actions)
- A four-module pipeline: (1) Action Abstraction, (2) Emotion Classification, (3) Narrative Logic Checker, (4) Action/Emotion Prediction + Sentence Generation
- Demonstrating that incorporating action and emotion features significantly improves both gap detection and gap-filling generation across multiple LLM baselines (Llama3-8B-Instruct, Gemma2-2B-it, Gemma2-9B-it)

## Methodology

### Problem Formulation
Given a story $S = s_1, \ldots, s_n$ with $m$ characters $C = c_1, \ldots, c_m$, MLD-EA:
1. Abstracts character actions $a(c, s)$ for each character $c$ in each sentence $s$
2. Classifies character emotions $e(c, s)$ for each character in each sentence
3. Uses the action-emotion sequences to find the missing sentence index $k$
4. Predicts what actions and emotions should fill the gap, then generates the missing sentence

### Four Modules

**Module 1: Action Abstraction**
- For each sentence $s$ and character $c$, extract structured action: `<c>Action(Target, Object)</c>`
  - `c` = character performing action
  - `Action` = the action performed
  - `Target` = who/what the action is directed toward
  - `Object` = any object associated with the action
- If character performs no action in sentence: `<c>None</c>`

**Module 2: Emotion Classification**
- Plutchik's 8 basic emotions: {joy, trust, fear, surprise, sadness, disgust, anger, anticipation} + "none"
- For each character $c$ in each sentence $s$, output:
  - Whether $c$ is "affected" by the sentence events (boolean)
  - The emotion classification $e(c, s) \in$ {joy, trust, fear, surprise, sadness, disgust, anger, anticipation, none}
- Uses VAD (Valence-Arousal-Dominance) model and AoA (Age of Acquisition) / Concreteness features

**Module 3: Narrative Logic Checker**
- Collects all $(e(c,s), a(c,s))$ pairs across sentences and characters
- Evaluates continuity and logical consistency of the action-emotion sequence
- Outputs index $k$ where the missing sentence should be inserted

**Module 4: Action/Emotion Prediction + Sentence Generation**
- Predicts actions $\hat{a}(c, s_k)$ and emotions $\hat{e}(c, s_k)$ for the missing position
- Generates sentence $s_k$ conditioned on the story, characters, predicted actions and emotions

## Key Equations

### Emotion-Action Pair Collection
$$
(E, A) = \sum_{s \in S, c \in C} [e(c, s), a(c, s)]
$$
Where: $E$ = all emotions, $A$ = all actions across all sentences and characters. (Eq. 2)

### Missing Sentence Index Prediction
$$
k = \text{Inf}_{Index}[(S \oplus (E, A)), C]
$$
Where: $\text{Inf}_{Index}$ = the LLM inference for missing sentence index, $S$ = story, $(E,A)$ = emotion-action pairs, $C$ = character list. (Eq. 3)

$$
k = \begin{cases} 1 < k < n & \text{if there is a missing sentence} \\ -1 & \text{otherwise} \end{cases}
$$
(Eq. 1)

### Action/Emotion Prediction for Missing Sentence
$$
[\hat{a}, \hat{e}] = \text{Inf}_{eap}[(a(c, s_{k-1}), e(c, s_{k-1})), (a(c, s_k), e(c, s_k))]
$$
Where: $\text{Inf}_{eap}$ = inference for emotion and action prediction, using preceding and succeeding context. (Eq. 4)

### Missing Sentence Generation
$$
s_k = \text{Inf}_{gen}(S, C, k, (\hat{a}, \hat{e}))
$$
Where: $\text{Inf}_{gen}$ = zero-shot sentence generation conditioned on story, characters, index, and predicted actions/emotions. (Eq. 5)

### Chosen Missing Sentence (Appendix A)
Emotion change distance between characters at sentences:
$$
D(e_{s_i}, e_{s_j}, c) = \begin{cases} \frac{d(e^c_{s_i}, e^c_{s_j})}{|s_i - s_j|} & \text{if } e_{s_i,c} \text{ and } e_{s_j,c} \\ 0 & \text{otherwise} \end{cases}
$$
(Eq. 6)

Sentence with maximum aggregate emotion change (removed to create the task):
$$
s_{i_{max}} = \arg\max_{s_i} \sum_{c=c_1}^{c_m} \sum_{s_j=s_1}^{s_n} D(e_{s_i}, e_{s_j}, c)
$$
(Eq. 7)

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Emotion categories | - | categorical | 8+none | {joy, trust, fear, surprise, sadness, disgust, anger, anticipation, none} | Plutchik's model |
| LoRA rank | lora_rank | - | 8 | - | Fine-tuning hyperparameter |
| LoRA alpha | lora_alpha | - | 16 | - | Fine-tuning hyperparameter |
| LoRA dropout | lora_dropout | - | 0.1 | - | Fine-tuning hyperparameter |
| LoRA target | lora_target | - | all | - | All layers targeted |
| Learning rate | lr | - | 2e-5 | - | Fine-tuning |
| Epochs | - | - | 3 | - | Fine-tuning |
| torch_dtype | - | - | float16 | - | Generation |
| do_sample | - | - | True | - | Generation |
| Temperature | T | - | 0.1 | - | Generation |
| top_p | - | - | 0.4 | - | Generation |
| Story length | n | sentences | 5 | - | ROCStories dataset |

## Implementation Details

### Data
- **ROCStories dataset** (5-sentence stories)
- Sentence with maximum emotion change is removed to create the missing-sentence task
- BERTScore (Zhang et al., 2019) used to measure similarity of candidate and reference sentences
- VAD (Valence-Arousal-Dominance) model for measuring emotional deviation

### Action Abstraction Format
```
<Character>Action(Target, ActionObject)</Character>
```
Example: `<Gary>LookingFor(a new laptop) -> Needed(laptop) -> Decided(Purchase a Mac Air) -> NotPleased(laptop)</Gary>`

### Emotion Output Format
```
<c>(Affected, e(c, s))</c>
```
Where Affected is boolean and e(c,s) is the emotion label.

### Models Tested
- Llama3-8B-Instruct (fine-tuned with LoRA)
- Gemma2-2B-it
- Gemma2-9B-it
- Baselines: COINS (Paul and Frank, 2021), CHAE (Wang et al., 2022), COG-BART (Xie et al., 2022)

### Pipeline Steps
1. Extract actions from each sentence per character
2. Classify emotions per character per sentence (including "affected" flag)
3. Feed action-emotion sequences + story to narrative logic checker to predict missing index $k$
4. If $k \neq -1$: predict actions and emotions for the gap, then generate sentence
5. Evaluate with BLEU-1/2/4, ROUGE-1/2/L, BERTScore P/R/F1

## Figures of Interest
- **Fig 1 (page 2):** Task example showing a story about Gary buying a laptop, with character actions chain and emotion chain, logic gap identification, and missing sentence generation
- **Fig 2 (page 4):** Full MLD-EA architecture diagram showing the four modules: Emotion Classification, Action Abstraction, Narrative Logic Checker, Missing Emo & Act Prediction, and Missing Sentence Generation
- **Fig 3 (page 6):** Emotion classification accuracy by class -- joy has highest accuracy, disgust and trust lowest (data imbalance)

## Results Summary

### Action Abstraction (Table 1)
- T2Act2T (text-to-action-to-text roundtrip): BLEU-1=40.94, BLEU-2=34.82, ROUGE-L=53.67

### Emotion Classification (Table 2)
- Best model (Ours with "affected"): P=48.51, R=50.33, F1=49.03
- Significant improvement over NPN baseline and Llama3-8B-Instruct

### Narrative Logic Checker (Table 3)
- MLD-EA achieves best average F1=76.04 across all insertion positions
- At k=-1 (story is complete): P=93.44, R=100.00, F1=96.61
- Adding EA (emotions and actions) dramatically improves all baselines

### Missing Sentence Generation (Table 4)
- MLD-EA with action-emotion prediction: BLEU-1=43.92, ROUGE-1=35.51, ROUGE-2=14.48
- Outperforms all baselines on BLEU-1, BLEU-2, and ROUGE metrics
- Pre-training models (COINS, CHAE, COG-BART) are competitive on some metrics but lack BERTScore comparison

### VAD Deviation (Table 5)
- MLD-EA shows lowest deviation on Valence (0.142) and Arousal (0.092), suggesting generated sentences match emotional tone of originals

### Ablation Study (Table 6)
- Full model (actions + emotions): P=81.09, R=81.19, F1=80.89
- Without actions + emotions: F1 drops ~14 points (66.64)
- Without actions only: F1=77.12 (drop of ~3)
- Without emotions only: F1=69.23 (drop of ~11)
- **Emotions contribute more than actions to logic checking**

## Limitations
- Only tested on 5-sentence stories (ROCStories); generalizability to longer narratives unknown
- Relies heavily on quality of emotion labels and action abstractions -- errors propagate
- Action abstraction uses a fixed format that may miss nuanced actions
- Emotion classification suffers from data imbalance (rare emotions like disgust and trust have low accuracy)
- No evaluation on stories with more than one missing sentence

## Testable Properties

- Including action-emotion features must improve narrative logic checker F1 over the baseline without them (observed: +14 F1 points average)
- Emotion features contribute more than action features to logic gap detection (emotion ablation drops F1 more than action ablation)
- At $k=-1$ (complete story), precision should be highest (model correctly identifies no gap)
- Generated sentence VAD values should be closer to original sentence than baseline generations
- Classes with more training instances should have higher emotion classification accuracy (monotonic relationship with data volume)

## Relevance to Project
This paper provides a concrete pattern for **narrative coherence checking** in story generation: extract character actions and emotions per sentence, then use the action-emotion sequence to detect logical gaps. This is directly applicable as a **post-generation quality checker** in a multi-agent story generation pipeline -- an agent could run MLD-EA-style checking on generated chapters to detect incoherent transitions and flag them for revision. The emotion-action interplay framework (Plutchik's 8 emotions + structured action representation) could serve as the vocabulary for a narrative logic checking module. However, the current evaluation is limited to 5-sentence stories, so applicability to long-form narrative remains unproven.

## Open Questions
- [ ] How does this scale beyond 5-sentence stories to paragraph or chapter-level gaps?
- [ ] Could the action-emotion extraction be done with a single prompt rather than separate modules?
- [ ] How would this interact with hierarchical outline-based generation (detect gaps at outline level)?
- [ ] Would fine-tuning on longer narratives improve generalization?
- [ ] Is Plutchik's 8-emotion model sufficient for nuanced literary fiction, or would a dimensional (VAD) approach be better for generation guidance?

## Related Work Worth Reading
- Xie and Riedl (2024) - Iterative planning for suspenseful stories (already in collection as Xie_2024_SuspensefulStoriesPlanning)
- Wang et al. (2022) - CHAE: Fine-grained controllable story generation with characters, actions, and emotions
- Xie et al. (2022) - COMMA: Modeling relationship among motivations, emotions, and actions
- Paul and Frank (2021) - COINS: Narrative completion using conditional training
- Farrell and Ware (2024) - Planning stories neurally

## Collection Cross-References

### Already in Collection
- **Xie_2024_SuspensefulStoriesPlanning** - cited for iterative prompting-based planning for suspenseful story generation

### New Leads (Not Yet in Collection)
- Wang et al. (2022) CHAE - "Fine-grained controllable story generation with characters, actions, and emotions" - directly relevant for emotion-action controlled generation
- Xie et al. (2022) COMMA - "Modeling relationship among motivations, emotions and actions in language-based human activities" - relevant for action-emotion modeling in narratives
- Paul and Frank (2021) COINS - contextual narrative completion - relevant for narrative gap filling
- Guan et al. (2021) - Long text generation by modeling sentence-level and discourse-level coherence - relevant for coherence maintenance

### Supersedes or Recontextualizes
- None. This paper introduces a new task (narrative gap detection via action-emotion analysis) rather than extending existing collection papers.
