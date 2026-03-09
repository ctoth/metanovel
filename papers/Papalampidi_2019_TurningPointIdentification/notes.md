# Movie Script Summarization as Graph-based Scene Extraction (Turning Point Identification)

**Authors:** Pinelopi Papalampidi, Frank Keller, Mirella Lapata
**Year:** 2019
**Venue:** ACL 2019
**DOI/URL:** https://arxiv.org/abs/1908.10328

## One-Sentence Summary
Introduces TRIPOD, a dataset of 99 movies annotated with five narrative turning points (Opportunity, Change of Plans, Point of No Return, Major Setback, Climax) at both synopsis and screenplay level, and proposes a Topic-Aware Model (TAM) that identifies these turning points via contextual sentence representations with topic boundary and entity-specific encoders, achieving 41.33% total agreement on synopses and enabling end-to-end screenplay scene segmentation.

## Problem Addressed
Screenplays are long documents (~25K words) that lack explicit act/section boundaries, making computational analysis difficult; this paper frames turning point identification as a supervised task that simultaneously provides narrative structure analysis and enables extractive summarization by selecting the most important structural moments.

## Key Contributions
- **TRIPOD dataset**: 99 movies with 5 turning points annotated at both synopsis level (3,329 sentences) and screenplay level (13,403 scenes), with inter-annotator agreement metrics
- **Five turning point taxonomy** based on screenwriting theory (Thompson 1999, Cutting 2016):
  - **TP1 - Opportunity**: Event that sets the story in motion
  - **TP2 - Change of Plans**: Main character's definitive action/decision committing to a goal
  - **TP3 - Point of No Return**: Moment after which nothing can be the same, often midpoint
  - **TP4 - Major Setback**: Devastating event that makes the goal seem impossible
  - **TP5 - Climax**: Final resolution where the story question is answered
- **Expected TP positions**: TP1~10%, TP2~25%, TP3~50%, TP4~75%, TP5~94.5% of narrative
- **Topic-Aware Model (TAM)**: Enhances context-aware BiLSTM with topic boundary information and optional entity-specific encoder
- **End-to-end pipeline**: Synopsis TP prediction feeds screenplay scene identification via cross-document similarity

## Methodology

### Dataset Construction
- 99 movies from various genres, each with plot synopsis and full screenplay
- Annotators identify 1 sentence per TP in synopsis, corresponding scene(s) in screenplay
- Inter-annotator agreement: Total Agreement (TA) = 35.48%, Partial Agreement (PA) = 56.67%, mean annotation distance D = 1.48% of synopsis length

### Model Architecture

#### Synopsis Encoder
- BiLSTM over sentences producing representations h_1...h_T
- Each sentence pre-encoded with Universal Sentence Encoder (USE; Cer et al. 2018)

#### Context-Aware Model (CAM)
- Adds context interaction layer: left context lc_i and right context rc_i via BiLSTM over neighboring sentences within a window l
- Final representation: z_i = [lc_i; sc_i; rc_i] where sc_i is the synopsis sentence representation

#### Topic-Aware Model (TAM)
- Computes context windows over screenplay scenes (not just synopsis sentences)
- Scene representation: z_i = [lc_i; sc_i; rc_i] computed from screenplay scene context
- Uses TP-scene interaction layer for cross-document similarity between synopsis TPs and enriched scene representations

#### Entity-Specific Encoder
- Word embedding layer projecting words w_1...w_T to continuous space R^E
- Initialized with Wikipedia2Vec pre-trained embeddings (frozen)
- BiLSTM + attention mechanism to compute entity-specific sentence representation pe_i
- Combined with generic representation via concatenation

### Inference
- For synopsis: select top-5 sentences with highest posterior probability, one per TP
- Constrain selection within expected position windows (distribution baseline)
- For screenplay: find peak of probability distribution per TP, select neighborhood of 3 scenes (avg 1.77 relevant scenes per TP)

## Key Equations

$$D(s, tp) = \frac{|pos(s) - \mu_{tp}|}{\text{len}(S)} \quad (1)$$

Annotation distance: normalized positional distance between selected sentence and expected TP position.

$$TA = \frac{|\{tp : A_{tp} = B_{tp}\}|}{|TP|} \quad (2)$$

Total Agreement: fraction of TPs where both annotators select the same sentence.

$$PA = \frac{|\{tp : |A_{tp} - B_{tp}| \leq 1\}|}{|TP|} \quad (3)$$

Partial Agreement: fraction of TPs where annotators are within 1 sentence of each other.

$$e_j = \tanh(W_h h_j + b_h), \quad e_j \in [-1, 1] \quad (8)$$

Entity attention scoring.

$$a_j = \frac{\exp(e_j)}{\sum_{t=1}^{T} \exp(e_t)}, \quad \sum_{j=1}^{T} a_j = 1 \quad (9)$$

Entity attention weights.

$$pe_i = \sum_{j=1}^{T} a_j h_j, \quad e \in R^{2S} \quad (10)$$

Entity-specific representation as weighted sum.

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| LSTM neurons (synopsis) | - | - | 32 | - | First task |
| BiLSTM neurons | - | - | 64 | - | Both tasks |
| Context window (synopsis) | l | sentences | 2 | - | First task |
| Context window (screenplay) | l | % | 20% | - | Of screenplay length |
| Entity embedding size | E | - | 300 | - | Wikipedia2Vec |
| Dropout | - | - | 0.2 | - | All models |
| TP neighborhood (screenplay) | - | scenes | 3 | - | Based on avg 1.77 relevant scenes |

## Implementation Details
- Pre-trained sentence encoder: Universal Sentence Encoder (USE) outperforms BERT for this task
- Loss function: binary cross-entropy with inverse frequency class weighting (imbalanced labels)
- Optimizer: Adam (Kingma and Ba, 2014)
- Framework: PyTorch
- Data augmentation: triplicate annotations for 17 movies, duplicate for 5 movies
- Inference constraint: one sentence per TP, selected within expected position window

## Figures of Interest
- **Fig 4 (page 7):** Human evaluation ranking proportions — goldstandard ranked 1st 42%, TAM 30%, distribution baseline 26%
- **Fig 5 (page 8):** Probability distributions over screenplay scenes for "Juno" — shows distribution baseline vs tf*idf vs TAM, demonstrating TAM produces sharper peaks at correct TP locations
- **Tables 7-9 (pages 12-13):** Qualitative TP highlights for Juno, Panic Room, The Shining comparing goldstandard, TAM, and distribution baseline

## Results Summary

### Synopsis TP Identification (Test Set)
| Model | TA (%) | D |
|-------|--------|---|
| Random | 2.00 | 37.79 (25.33) |
| Theory baseline | 22.00 | 7.47 (6.75) |
| Distribution baseline | 28.00 | 7.28 (6.23) |
| TAM | 34.67 | 6.80 (5.19) |
| TAM + TP views | 38.57 | 7.47 (7.48) |
| TAM + entities | **41.33** | 7.30 (7.21) |
| Human agreement | 64.00 | 4.30 (3.43) |

### Screenplay TP Identification (5-fold CV)
| Model | TA (%) | PA (%) | D |
|-------|--------|--------|---|
| TAM | 10.63 | 13.33 | **8.94** (9.39) |
| TAM End2end | 7.87 | 9.33 | 10.16 (10.74) |
| Human agreement | 35.48 | 56.67 | 1.48 (2.93) |

### Key Findings
- TPs 1, 4, 5 are easiest to identify; TPs 2 and 3 are hardest (more variable placement)
- Distribution baseline is surprisingly strong — position alone captures much structure
- TAM ranked best 30% of time in human evaluation vs 42% for goldstandard
- tf*idf approaches fail because vocabulary uniformity across screenplay scenes causes erratic matching
- End-to-end screenplay model competitive with goldstandard-label model, showing synopsis-to-screenplay transfer works

## Limitations
- Only 99 movies — small dataset
- Binary TP labels (present/absent per sentence) miss gradual transitions
- Model still far from human agreement (41% vs 64% TA on synopses)
- Screenplay task much harder (10.63% TA vs human 35.48%)
- Genre-specific patterns not explored
- Only works with synopses as intermediate — requires paired synopsis+screenplay

## Testable Properties
- TP positions should follow expected distribution: TP1~10%, TP2~25%, TP3~50%, TP4~75%, TP5~94.5%
- Each TP should be unique (one per story)
- TPs should be ordered: TP1 < TP2 < TP3 < TP4 < TP5 in position
- TAM should outperform random and theory baselines on TA metric
- Entity-specific information should improve or maintain TA over base TAM

## Relevance to Project
**Medium-High relevance.** The five turning point taxonomy provides a concrete, empirically grounded framework for structuring narrative arcs in generated stories. The expected TP positions (~10%, 25%, 50%, 75%, 94.5% of narrative) can serve as structural scaffolding for outline planning — each turning point becomes a required beat at a known position. The distribution baseline's surprising effectiveness validates that position-based narrative structure is a real, learnable pattern, not just screenwriting convention. For story generation, the five TPs can be used as planning waypoints in hierarchical outline generation (complementing Reagan_2016's emotional arcs and Lima_2024's genre patterns), and the synopsis-to-screenplay pipeline demonstrates a practical coarse-to-fine narrative expansion pattern.

## Open Questions
- [ ] Can the five TP framework generalize to novels (which may have more complex multi-act structures)?
- [ ] How do the TP positions shift for different genres?
- [ ] Can TP identification be used as an evaluation metric for generated story structure?
- [ ] What is the relationship between TPs and Reagan's six emotional arcs?
