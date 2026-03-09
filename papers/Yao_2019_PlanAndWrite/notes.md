# Plan-And-Write: Towards Better Automatic Storytelling

**Authors:** Lili Yao, Nanyun Peng, Ralph Weischedel, Kevin Knight, Dongyan Zhao, Rui Yan
**Year:** 2019
**Venue:** AAAI 2019
**URL:** https://arxiv.org/abs/1811.05701

## One-Sentence Summary
Introduces the plan-then-write paradigm for story generation, where a storyline (sequence of keywords) is planned first from a title, then a story is generated conditioned on both the title and storyline, establishing the foundational two-stage hierarchical generation framework that all subsequent work (DOC, DOME, Re3, etc.) builds upon.

## Problem Addressed
Prior story generation either lacked explicit plot planning (generating sentence-by-sentence without global structure) or was restricted to narrow domains. Open-domain story generation from a title produced repetitive, incoherent, off-topic stories because models had no intermediate planning representation to guide generation.

## Key Contributions
- The **plan-and-write framework**: a two-stage hierarchical approach that first generates a storyline (sequence of keywords, one per sentence), then generates a full story conditioned on the storyline
- Two planning strategies: **dynamic schema** (interleaves planning and writing, generating one keyword then one sentence alternately) and **static schema** (plans the entire storyline upfront before generating any story text)
- A method for **automatically extracting storylines from existing stories** using RAKE keyword extraction, enabling training without manual storyline annotations
- Novel **repetition-based evaluation metrics** (inter-story and intra-story repetition) that measure diversity of generated stories
- Demonstration that explicit storyline planning significantly improves coherence, diversity, interestingness, and on-topic generation over non-planning baselines

## Methodology

### Problem Formulation
- **Input:** A title (sequence of words) `t = {t_1, ..., t_m}`
- **Output:** A story `s = {s_1, ..., s_n}` where each `s_i` is a sentence
- **Storyline:** An intermediate representation `L = {l_1, ..., l_n}` where each `l_i` is a keyword (one per sentence)

### Storyline Preparation (Training Data Construction)
To obtain storyline training data, they extract keywords from existing story corpora:
1. Use **RAKE** algorithm (Rose et al., 2010) to extract word-frequency and graph-based metrics
2. Extract the most important word from each sentence as its storyline keyword
3. A storyline is represented as an ordered list of keywords, one per sentence

### Two Planning Schemas

#### Dynamic Schema
- Interleaves planning and writing: generates one storyline keyword, then one sentence, alternately
- **Storyline Planning:** Uses a content-introduction method (Yao et al., 2017): encodes title into a vector using bidirectional GRU (biGRU), then decodes each keyword using an attention-based LSTM
- **Story Generation:** Generated incrementally by alternating planning and writing; each sentence is conditioned on the title, previously generated storyline keywords, and previously generated sentences
- Advantage: flexible, can adjust plan as story develops
- Disadvantage: more repetitive final sentences

#### Static Schema
- Plans the entire storyline before writing any story text
- **Storyline Planning:** Based on the title and context (title + previously planned keywords), generates each keyword conditioned on what came before; uses biLSTM encoder and attention-based LSTM decoder
- **Story Generation:** After full storyline is planned, generates the story sentence-by-sentence conditioned on the title and the complete pre-planned storyline
- Advantage: "look ahead" provides better global coherence; generates more coherent and on-topic stories
- Disadvantage: less flexible if early planning choices are poor

### Model Architecture Details
- **Encoder:** Bidirectional LSTM (biLSTM) for encoding title
- **Decoder:** LSTM with attention mechanism (Bahdanau, Cho, and Bengio 2015)
- Hidden vector for title: `h = Encode(t) = [h_f; h_b]` (forward and backward concatenation)
- Conditional probability for storyline word:

$$
p(l_t | l_{<t}, t) = g(\text{LSTM}(h, l_{<t}, h_t^{attn}))
$$

where `LSTM_m` denotes a cell of the LSTM with attention, `h_t^{attn}` stands for the decoding hidden state, `g` means a MLP

- For story generation, context vector computed as:

$$
h_k = \text{Encode}(l_{<k}) \oplus \text{Enc}(s_{<k})
$$

$$
h_k = [\text{GRU}(\text{BOS}, \text{Cont}_k); \text{GRU}(l_k)]
$$

### Storyline Optimization
- Repetition is a common problem for neural generation models (observed in both Seq2Seq and others)
- Repetition appears in both the generated storyline (repeated words) and story (repeated phrases and sentences)
- The storyline layer provides a compact and interpretable representation; they apply heuristics to reduce repetition: **forbid any word to appear twice when generating a storyline**

### Training
- Storyline planner and story generator are trained separately (end-to-end not used; described as a pipeline fashion)
- Both models trained to minimize negative log-probability of training data
- Use Seq2Seq with attention for both modules

## Key Equations

### Storyline Generation (Dynamic)
$$
h_k = E(l_{<k}, s_{<k}) \oplus \text{Enc}(\text{title}, \text{context})
$$
Encodes content vector from title and previous storyline/story context using biGRU, then decodes keywords using attention LSTM.

### Story Generation
$$
p(s_t | s_{<t}, l, t) = g(\text{LSTM}(h, s_{<t}, h_t^{attn}))
$$
Story sentence generated conditioned on the title, storyline, and previously generated sentences. Context is a combination of the title encoding and storyline encoding.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Embedding dim | E-Dim | - | 500 | - | All models |
| Hidden dim (storyline) | H-Dim-l | - | 500-1000 | - | 500 for dynamic, 1000 for static |
| Hidden dim (story) | H-Dim-s | - | 500-1000 | - | 500 for dynamic, 1000 for static |
| Embedding dropout | E-Drop | - | 0.0-0.4 | - | Varies by model |
| Hidden dropout | H-Drop | - | 0.1-0.5 | - | Varies by model |
| Learning rate | - | - | grid searched | - | SGD |
| Vocab size | - | tokens | 33,215 | - | ROCStories corpus |

Best hyperparameters (from Table 7):
- **Dynamic-l** (storyline): E-Dim=500, H-Dim=500, E-Drop=0.0, H-Drop=0.5
- **Dynamic-s** (story): E-Dim=500, H-Dim=500, E-Drop=0.0, H-Drop=0.5
- **Static-l** (storyline): E-Dim=500, H-Dim=1000, E-Drop=0.4, H-Drop=0.1
- **Static-s** (story): E-Dim=500, H-Dim=1000, E-Drop=0.2, H-Drop=0.1

## Implementation Details
- **Dataset:** ROCStories corpus (Mostafazadeh et al., 2016a) -- 98,162 five-sentence commonsense stories
- Split: 98,101 stories for development/training and test; training data split into 8:1 for training/validation/testing, plus 1,817 commonsense stories as training data for test
- Average story length: ~50 words (5 sentences)
- Keyword extraction: RAKE algorithm applied to each sentence to extract most important word
- Storyline optimization: forbid repeated words in storyline generation
- Training: models implemented using Seq2Seq with attention (Bahdanau et al., 2015)
- Word embeddings and hidden vector dimensions grid searched in range {100, 200, 300, 500, 1000}
- Dropout rates searched from 0 to 0.5, step 0.1
- All baselines and proposed models tuned on BLEU scores (Papineni et al., 2002)
- Pre-trained GloVe embedding used to measure storyline-story correlation

### Baselines
- **Inc-S2S**: Incremental sentence-to-sentence generation baseline; generates first sentence from title, then generates i-th sentence from title + previous (i-1) sentences. Uses Seq2Seq with attention. This is the dynamic schema without planning.
- **Cond-LM**: Conditional language model baseline; generates whole story word-by-word from title using Seq2Seq with attention for context representation. This is the static schema without planning.

## Figures of Interest
- **Fig 1 (page 3):** Overview of the system showing Dynamic (interleaved Planning-Writing) vs Static (Planning then Writing) schemas
- **Fig 2 (page 3):** Detailed architecture of dynamic and static plan-and-write workflows showing data flow between storyline and story generation
- **Fig 3 (page 5):** Inter- and intra-story repetition rates -- plan-and-write methods significantly reduce repetition compared to baselines
- **Fig 4 (page 5):** Regression coefficients showing coherence (41.4%) and interestingness (38.9%) are most important in human evaluation, fidelity (19.7%) least important
- **Table 3 (page 5):** Human evaluation results: Static schema wins on fidelity (38.5), coherence (39.4), interestingness (39.5), and overall (40.9) against Cond-LM; Dynamic beats Inc-S2S on all metrics
- **Table 4 (page 6):** Case studies showing generated storylines and stories for titles "Computer" and "The Virus"
- **Table 5 (page 6):** Examples showing typical problems: "Cut/repetitive", "Eight glasses/inconsistent" -- demonstrates that planning doesn't eliminate all issues
- **Table 6 (page 6):** Storyline BLEU scores and storyline-story correlation; static schema has higher storyline BLEU (0.53 vs 0.93 I-s correlation) and higher correlation with generated stories

## Results Summary

### Automatic Evaluation
- Plan-and-write methods achieve higher BLEU scores than non-planning baselines (Table 8: Static 28.20/12.80/6.36/3.44 for B1-B4 vs Cond-LM 28.07/11.62/5.11/2.55)
- **Repetition reduction:** Plan-and-write significantly reduces both inter-story and intra-story repetition (Fig 3)
- Static schema generates more diverse stories overall but dynamic schema generates more diverse individual sentences

### Human Evaluation (233 Turkers, 300 titles)
- Both dynamic and static significantly outperform their non-planning counterparts on all four aspects: fidelity, coherence, interestingness, overall popularity
- **Static schema performs best overall** (50.07% overall preference vs 30.07% for dynamic)
- Static wins on coherence (49.47 vs 28.27) and interestingness (42.60 vs 34.40)
- **Regression analysis:** Coherence (41.4%) and interestingness (38.9%) drive human preference most; fidelity (19.7%) matters least

### Storyline Quality Analysis
- Static schema storylines have higher BLEU (closer to extracted gold storylines)
- Higher storyline-story correlation (I-s score: 0.93 for static vs 1.59 for dynamic -- lower is better correlation since it's a distance metric? Actually the paper says "higher BLEU I-s score" means higher correlation)
- Storylines with higher BLEU scores generate more relevant and coherent stories

### Error Analysis (manual review of 50 titles)
Three major problems identified:
1. **Off-topic** -- story diverges from title
2. **Repetitive** -- repeated content despite optimization
3. **Logically inconsistent** -- contradictions within story

## Limitations
- Stories are very short (5 sentences, ~50 words) -- only tested on ROCStories
- Storyline representation is simplistic (single keyword per sentence) -- limited expressiveness
- Pipeline architecture: storyline planner and story generator trained separately, no end-to-end optimization
- Keyword extraction via RAKE is noisy and not always meaningful
- Cannot handle complex narratives, character development, or long-form generation
- No character tracking or world state management
- Error analysis shows off-topic, repetitive, and logically inconsistent stories still occur
- Human evaluation uses only 5 judgments per comparison (high variance)
- Only evaluated on ROCStories (commonsense short stories) -- unclear generalization to other domains

## Testable Properties
- Planning should reduce inter-story repetition rate compared to non-planning baselines
- Planning should reduce intra-story repetition rate compared to non-planning baselines
- Static schema should produce higher storyline-story keyword correlation than dynamic schema
- Generated storylines should contain no repeated words (due to optimization constraint)
- Each storyline should have exactly one keyword per sentence in the generated story
- BLEU scores for plan-and-write should be >= baselines without planning

## Relevance to Project

This is THE foundational paper for the plan-then-write paradigm that underpins virtually all subsequent hierarchical story generation work. Key takeaways for the metanovel project:

1. **The core insight is validated:** Separating planning from writing produces better stories than direct generation, even with very simple planning representations (keywords)
2. **Static > Dynamic for coherence:** Planning the full outline before writing produces more coherent stories than interleaving planning and writing. This directly supports the approach used by DOC, DOME, and other descendants.
3. **Storyline as keyword sequence** is the simplest possible planning representation -- subsequent work (DOC uses detailed outlines, DOME uses knowledge graphs, CONCOCT uses hierarchical outlines) can be seen as enriching this representation
4. **Pipeline training** (separate planner and generator) works but leaves room for end-to-end optimization -- this gap is what later work like Gurung_2025 (RL on plans) addresses
5. **Repetition control at the planning level** is effective -- controlling the intermediate representation is easier than controlling surface text
6. **Evaluation methodology:** The repetition metrics (inter-story, intra-story) and human evaluation protocol (fidelity, coherence, interestingness, overall) became standard in subsequent work

## Open Questions
- [ ] How does this scale beyond 5-sentence stories? (Not tested in this paper; DOC addresses this)
- [ ] What happens with richer planning representations? (Keywords are minimal; DOC uses multi-level outlines)
- [ ] Can the planner and generator be trained jointly? (Pipeline only in this paper)
- [ ] How to handle character consistency across sentences? (Not addressed)
- [ ] Would modern LLMs with in-context planning match or exceed this? (Paper predates GPT-3)

## Related Work Worth Reading
- **Martin et al. 2018** -- Event representations for story generation (event2event approach, closest prior work to planning)
- **Fan et al. 2018** -- Hierarchical neural story generation (WritingPrompts dataset, hierarchical approach)
- **Xu et al. 2018** -- Skeleton-based model for coherence in narrative story generation (related planning idea)
- **Mostafazadeh et al. 2016** -- ROCStories corpus (the dataset used)
- **Rashkin et al. 2020** -- Plot machines (subsequent work building on this paradigm)

## Collection Cross-References

### Already in Collection
- **Mostafazadeh_2016_StoryClozeROCStories** -- the ROCStories corpus used for all experiments in this paper

### Cited By (in Collection)
This paper is the most-cited ancestor in the collection. The following papers directly cite it:

**Direct descendants (build on the plan-then-write paradigm):**
- **Wang_2024_DOME** -- extends plan-then-write with dynamic hierarchical outlining and temporal knowledge graph memory
- **Zhou_2023_RecurrentGPT** -- extends plan-then-write with recurrent natural-language memory for arbitrarily long generation
- **Huang_2024_Ex3** -- extends plan-then-write by extracting hierarchical structure from existing novels to train planners
- **Wang_2023_CONCOCT** -- extends plan-then-write with concreteness-controlled hierarchical outline expansion
- **Wang_2023_EIPEText** -- extends plan-then-write by learning planning from existing narrative corpora via QA-based refinement
- **Zhu_2023_E2EStoryPlotGenerator** -- distills DOC (a direct descendant of plan-and-write) into single-call models via SFT+RLHF
- **Wang_2024_ASPStoryGeneration** -- uses answer set programming for symbolic storyline generation, then LLM for writing
- **Yang_2022_Re3** -- iterative plan-then-write with recursive reprompting and revision
- **Gurung_2025_ReasonLongStory** -- uses RL to optimize the planning stage (chapter plans) that this paper introduced

**Use plan-then-write as baseline or context:**
- **Chen_2024_HoLLMwood** -- cites as foundational plan-then-write baseline for screenwriting
- **Chen_2025_HAMLET** -- cites as foundational; HAMLET's offline planning stage follows this paradigm
- **Bae_2024_CollectiveCritics** -- cites as foundational plan-then-write approach
- **Han_2024_IBSEN** -- adopts hierarchical planning method from this lineage
- **Han_2025_PasticheNovelGeneration** -- builds upon this framework's lineage
- **Brei_2024_RENarGen** -- cites in context of narrative planning approaches
- **Guan_2022_LOT** -- cites as foundational plan-based generation; uses as OutGen baseline
- **Guan_2020_UNION** -- cites in evaluation context
- **Guan_2021_OpenMEVA** -- cites in evaluation context
- **Guan_2022_STORAL** -- cites in story generation context
- **Chhun_2022_HANNA** -- cites in ASG systems context
- **Du_2023_StoryWars** -- cites in collaborative story generation context
- **Tian_2024_LLMHumanLevelNarratives** -- cites in narrative discourse context

### New Leads (Not Yet in Collection)
- Fan, Lewis, and Dauphin (2018) -- "Hierarchical neural story generation" (ACL) -- introduced WritingPrompts dataset and hierarchical generation; parallel foundational approach
- Martin et al. (2018) -- "Event representations for automated story generation" (AAAI) -- event-based planning, closest prior work
- Xu et al. (2018) -- "A skeleton-based model for promoting coherence among sentences" (EMNLP) -- related planning approach

### Conceptual Links (not citation-based)

**Planning representation evolution:**
- **Wang_2023_CONCOCT** -- directly addresses the problem of *uneven concreteness* in hierarchical outlines, which this paper's flat keyword sequence avoids but also cannot control; CONCOCT's vaguest-first expansion is the solution to a problem that emerges when scaling Yao's keyword-per-sentence approach to hierarchical outlines
- **Wang_2024_DOME** -- the static vs dynamic schema comparison in this paper directly foreshadows DOME's "dynamic hierarchical outline" design; DOME essentially resolves the static-vs-dynamic trade-off by making the outline dynamic at expansion time while keeping it fixed at each writing step
- **Lyu_2024_FACTTRACK** -- addresses the logical inconsistency problem that this paper identifies in error analysis (Section "Error Analysis") but cannot solve; FACTTRACK's pre-fact/post-fact decomposition provides a consistency mechanism for the planning stage

**Evaluation methodology lineage:**
- **Chhun_2022_HANNA** -- the four human evaluation criteria in this paper (fidelity, coherence, interestingness, overall) evolved into HANNA's six-criterion framework; HANNA's finding that coherence and interestingness are the most important dimensions confirms this paper's regression analysis (Fig 4)
- **Xie_2023_DeltaScore** -- provides automated reference-free metrics for exactly the quality dimensions this paper measures manually (coherence, interestingness); DeltaScore's perturbation approach could replace the human evaluation protocol used here

**Repetition as diagnostic:**
- **Xu_2025_EchoesAIPlotDiversity** -- this paper's finding that planning reduces inter-story repetition connects to the Sui Generis score's measurement of plot-level repetition across LLM generations; both papers identify repetition/homogeneity as a fundamental LLM generation problem, but at different scales (sentence-level vs plot-level)

**Planning with RL:**
- **Gurung_2025_ReasonLongStory** -- directly optimizes the planning stage via RL, closing the gap this paper identifies between pipeline training (separate planner/generator) and end-to-end optimization; the VR-CLI reward signal is essentially an automated version of the human preference signal that showed static planning wins
- **Pei_2024_SWAG** -- the action discriminator steering story generation paragraph-by-paragraph is conceptually similar to this paper's dynamic schema, but with learned action selection replacing keyword planning

## Collection Cross-References

### Conceptual Links (not citation-based)
- **Paton_2008_DraftingDevelopingFiction** — Yao's comparison of static (plan-all-then-write) vs dynamic (interleaved planning-writing) schemas directly maps to Paton's empirical finding that 24/40 professional writers use outlines while 16/40 prefer discovery writing. Yao's finding that static planning outperforms dynamic on human evaluation creates an interesting tension with Paton's observation that 40% of successful professional writers prefer the discovery approach — suggesting either that current computational discovery-writing implementations are immature, or that the evaluation criteria favor outline-style coherence over the emergent qualities discovery writers value.
