# Evaluation Synthesis for Metanovel

Scope: how to build an evaluation pipeline for novel-length generation (60k–120k words) that (a) drives iterative system improvement, (b) acts as in-loop critics, and (c) resists gaming. Synthesized from 26 papers on story evaluation, LLM-as-judge, non-LLM metrics, readability, style, and narrative structure.

The one-line thesis: **trust LLM judges for ranking systems, never for scoring a single passage in absolute terms; wrap every LLM judgment in decomposition + checklists + contamination controls; and build a spine of cheap, deterministic non-LLM metrics that cannot be talked into a good score.**

---

## 1. What evaluation signals are trustworthy, for what

### The system-level vs story-level split (the single most important finding)

Two independent papers converge hard on this. **Chhun 2022 (HANNA)** meta-evaluated 72 automatic metrics against 6 human criteria on 1,056 stories: metric–human correlation at *story level* is 30–59%, but at *system level* (mean scores per system) it is 40–95%. **Chhun 2024** repeated this with LLM judges: LLM system-level Kendall reaches 0.70 (Beluga-13B) ≈ human consensus 0.73, while non-LLM metrics sit at 0.13–0.57. But LLM *overall/story-level* correlation stays weak (0.16–0.25).

**Implication for metanovel:** use LLM judges to answer "is configuration A better than configuration B across a batch of runs?" (A/B testing generation strategies during development). Do **not** use an LLM score to answer "is this specific chapter good, 7.2/10?" — that number is noise at the individual level. Aggregate over many samples before believing a comparison.

### Objective vs subjective dimensions

**Chiang 2023** established the LLM-as-judge paradigm (give the LLM the exact human-eval instructions) and found LLM–human correlation ≈ human–human correlation — but agreement is much higher on *objective* attributes (grammaticality human–human τ=0.25, relevance τ=0.38) than *subjective* ones (likability τ=0.09, near zero). LLMs and humans both disagree on the holistic/subjective stuff.

**Trust ordering, most to least reliable via LLM judge:** grammaticality/fluency → relevance/coherence to plan → factual/state consistency → engagement → surprise/creativity → likability/psychological "personalness." **MirrorStories** confirms the tail: human–LLM correlation on "personalness" is ρ=0.08.

### Capability threshold and self-consistency

Chiang: weak models (T0, curie) fail as judges entirely; davinci-003/ChatGPT-class and above work. So metanovel's judge must be a frontier model. LLMs are *more self-consistent* than humans (Chhun 2024 ICC 0.63–0.93 vs human 0.28–0.56) — good for reproducibility, but self-consistency is not accuracy (a model can be reliably wrong).

### Where LLM judges actively fail

- **Can't self-evaluate creativity.** Chhun 2024: 40% of explanations are unsubstantiated (31% unsubstantiated claims) *even when the prompt demands evidence*. **Subbiah_2024** (referenced across the collection): LLM self-eval overestimates quality with weak/no correlation to expert-writer judgments.
- **Memorization masquerades as skill.** **PerSE (Wang 2023):** GPT-4 evaluation accuracy drops from **91% → 42.5%** when plots are anonymized + summarized. Much apparent judging ability is recall of known works.
- **Detailed guidelines don't help.** Chhun 2024: adding the full annotation protocol (EP3) did not improve correlation and sometimes hurt. Simple prompts work as well as elaborate ones.
- **Discourse-level incoherence is invisible to cheap metrics.** OpenMEVA (Guan 2021): all surveyed metrics fail at unrelatedness, conflicting logic, causal/temporal errors — exactly the errors that dominate long generation.

---

## 2. Non-LLM metrics worth computing (with mechanics)

These are the deterministic spine. Cheap, reproducible, un-gameable by persuasion. None is sufficient alone; each catches a failure class.

**DeltaScore (Xie 2023) — perturbation likelihood, reference-free.**
`DeltaScore(s) = log p(s|c) − log p(s'|c)` where `s'` is an aspect-degraded copy. A high-quality passage loses more likelihood when degraded. Two forward passes. Aspects: fluency (Typo), coherence (Jumble/SentReorder), relatedness (remove title-related words), logicality (Antonym), interestingness. **The "Jumble" perturbation (shuffle words within a span) is the single best generic perturbation across all aspects** — it acts as a length/frequency normalizer. Use as an inline reward signal: the perturbation type producing the smallest DeltaScore identifies the weakest dimension. Caveat: validated only ≤200-word texts; interestingness always weakest.

**Sui Generis / echo score + drop ratio (Xu 2025, in collection as plot-diversity work).** Measures plot uniqueness by how often narrative segments are "echoed" across regenerations from varying prefix lengths. LLM stories have 7–9× higher pacing "drop ratio" than human. Use to detect modal/repetitive plotting and to pick the most-unique of M candidate continuations.

**UNION (Guan 2020) — trainable reference-free coherence classifier.** BERT trained to distinguish human text from auto-corrupted negatives built from 4 empirical error types: repeated plots, poor coherence, conflicting logic, chaotic scenes. Reordering is the most important corruption (removing it drops correlation 38%). Ceiling ~0.37 Pearson — a gross-failure detector, not a fine grader. The **negative-sampling recipe is reusable** to train a custom long-form coherence checker.

**Novelty-n / Repetition-n / Distinct-n.** HANNA found the *simple* stats beat sophisticated metrics on their target: **Novelty-1 best predicts Surprise, Repetition-3 best predicts Coherence.** CS4's Dist-n diversity = product of dist-2·dist-3·dist-4 (unique/total n-grams). BooookScore tracks % novel vs % repeated 3-grams (LLaMA-2 hit 36% repeated trigrams — a catastrophic-repetition alarm). Compute these per chapter and book-wide; they're free.

**Entity / character metrics (STONYBOOK, Pethe 2023).** Pipeline over 49k novels gives reference distributions: character mention frequency follows **Zipf's/Benford's law**; top-1/top-2 mention ratio usually <10 (outliers = single dominating protagonist). Character interaction = co-occurrence within a **30-token window, >5 times**. Bag-of-Characters / Bag-of-Relations overlap (from SummScreen, in collection) measures character-set fidelity. Use to check a generated novel's character-frequency curve and interaction network against human norms.

**Readability — but the *right* readability (Pitler 2008).** For adult prose, surface metrics (words/sentence, chars/word, Flesch-Kincaid) are **not** significant predictors of perceived quality. The real predictors, in order: **discourse-relation log-likelihood (r=0.48) > vocabulary LM likelihood (r=0.45) > verb-phrase density (r=0.42, positive) > article length (r=−0.37)**. Entity-grid transitions are weak individually but strong as a class (79% ranking accuracy). Combined model = 88.9% pairwise ranking. **Do not report Flesch-Kincaid as a quality signal for fiction** — compute discourse-relation and VP-density features instead.

**Arousal/valence sentiment arcs + fractal quality (Bizzoni 2023, Reagan 2016).** Build a per-sentence VADER (or better, transformer sentiment) time series. Reagan's 6 canonical shapes (rise, fall, fall-rise "man in a hole", rise-fall "Icarus", rise-fall-rise "Cinderella", fall-rise-fall "Oedipus") give *which shape*. Bizzoni adds *how well executed*: **Hurst exponent >0.5 (persistent arc) correlates with higher quality; approximate entropy should be moderate (not flat, not chaotic); std-dev (emotional range) positive; a positive main→ending shift helps.** This is directly the diagnostic for LLM's known "homogeneously positive, flat" arcs (Tian 2024, in collection): expect low Hurst / low std-dev from unguided LLM output.

**Turning-point placement (Papalampidi 2019).** 5 turning points at expected positions: Opportunity ~10%, Change of Plans ~25%, Point of No Return ~50%, Major Setback ~75%, Climax ~94.5%. Constraints: one each, strictly ordered. Position alone is a surprisingly strong baseline — meaning a generated novel can be checked structurally by asking whether identifiable TPs land near these fractions.

**Clause-type distribution (CLAUSE-ATLAS, Troiano 2024).** Label every clause Event / Subjective-Experience / Contextual-Information (GPT-3.5 does this at κ=0.57 ≈ human agreement). Genre signatures: children's/action = more Events; literary/adult = more Subjective-Experience. **Entropy of this distribution spikes at narrative turning points** — a pacing diagnostic. Transition asymmetry: p(Subj.Ex.|Event) > p(Event|Subj.Ex.). Use to check whether generated prose has the right action/introspection/world-building balance for its target genre, and whether that balance *varies* across the book (flat distribution = monotonous pacing).

**Figurative-language quality (HAUSER, He 2023).** Component-level, knowledge-base-grounded. **Creativity = −log(corpus frequency of the vehicle)** — novelty as inverse frequency against a large reference corpus. Quality, creativity, and informativeness proved statistically independent. The transferable idea: measure novelty of *any* narrative element (metaphor, plot device, setting) as inverse frequency in a reference fiction corpus, and evaluate figurative language by decomposed components rather than surface similarity.

**Story Cloze / ROCStories (Mostafazadeh 2016).** Binary next-sentence commonsense coherence; humans 100%, foundational. Modern LLMs near-ceiling, so it's a sanity floor for a coherence checker, not a discriminating novel-level metric.

---

## 3. A defensible multi-layer eval stack for a novel

Long-story evaluation (>10k words) is **explicitly unsolved** — Yang 2024's survey names it an open problem; every benchmark here caps at ROCStories (5 sentences), WritingPrompts (~500 words), or PDS/HANNA (400–1000 words). The only book-length work is **BooookScore**, and it evaluates *summaries*, not generated fiction, and only *coherence*, not faithfulness. So the honest posture is: **no validated book-level quality metric exists; we hedge by decomposing into levels where signals *are* validated, and treating book-level as advisory.**

### Layer A — Sentence/paragraph (inline, cheap, deterministic)
Run continuously during drafting. Repetition-n and Distinct-n (repetition alarm), DeltaScore-Jumble (local coherence/fluency), VP-density and discourse-connective density (Pitler prose-quality proxies). Gate: block a paragraph that trips the repetition alarm or scores near-zero DeltaScore before it enters the draft.

### Layer B — Chapter (in-loop critic, LLM + structured)
Per chapter (2k–5k words), the reliable tools:
- **BooookScore-style sentence-by-sentence coherence check** with the 8-error taxonomy (below), reported as % error-free sentences. Validated to human precision (78% vs 80%) and length-independent.
- **TIGERScore (Jiang 2023)** for *actionable* structured errors: each error = (location, aspect, explanation, severity, penalty ∈ [−5,−0.5]); final score = Σ penalties. On story-gen it beats GPT-4 zero-shot (Kendall 35.3 vs 25.7) and is ~89% hallucination-free. This is the natural feed to an Editor/reviser agent. Caveat: 1024-token context — must run per-chunk.
- **Aspect ratings via CoKe-style keyword-first scoring** on StoryER's 10 aspects (opening, middle/twist/flow, ending, character shaping, scene description + 5 genre types), *not* free-form CoT (see §4).
- **State/continuity check** via FACTTRACK / SCORE / DOME patterns already in the collection (world-state facts, item tracking, temporal KG) — this is where causal/temporal contradictions (the errors OpenMEVA showed cheap metrics miss) get caught.

### Layer C — Book (advisory, structural + distributional)
No trustworthy holistic score exists, so measure *shape and distribution* against human-corpus norms rather than emitting a grade:
- Sentiment arc: Hurst >0.5, moderate ApEn, adequate std-dev, arc matches one of Reagan's 6 shapes (Bizzoni + Reagan).
- Turning points land near 10/25/50/75/94.5% and are ordered (Papalampidi).
- Character-frequency curve ≈ Zipf; interaction network is non-degenerate (STONYBOOK).
- Clause-type distribution matches target genre and *varies* across the book with entropy spikes at TPs (CLAUSE-ATLAS).
- Plot echo/drop-ratio in human range (Xu 2025).
- Hierarchical-summary coherence: summarize the book (hierarchical merging is more coherent, incremental keeps more detail — BooookScore), then BooookScore the summary. A book whose own summary is incoherent has a structure problem.

### Layer D — System comparison (development-time, the only place LLM scores are trusted absolutely)
Aggregate LLM-judge ratings across many generated novels to rank configurations. Use HANNA/PDS criteria. Report system-level correlation, never individual scores. This is where iterative improvement actually happens.

**Hedge summary:** every book-level number is advisory and expressed as "distance from human-corpus distribution," not "quality = X." The load-bearing gates live at chapter level (BooookScore coherence, TIGERScore errors, state consistency). Keep a small human-in-the-loop expert panel for periodic calibration — Subbiah and Chhun both show LLM self-eval diverges from expert writers, so a human anchor is non-optional for a serious quality bar.

---

## 4. Anti-gaming and known judge biases

The literature catalogs four LLM-judge biases (Yang 2024 survey): **format bias, position bias, knowledge/memorization bias, likelihood bias.** Plus verbosity bias (Ismayilzada, in collection: non-expert and LLM judges rate verbose/complex AI text as more creative; experts detect AI 94% of the time, LLM judges only 71%). Fixes:

- **Contamination / memorization → anonymize + summarize (PerSE).** Replace character/place names with random new ones and summarize to strip distinctive surface detail before any LLM judgment of a known-adjacent work. This is the fix that recovered the 91%→42.5% collapse. For metanovel's *own* generated content contamination is less acute, but any evaluation that compares against or references known fiction must decontaminate. WritingPrompts itself showed low contamination (Chhun 2024), so building on obscure/novel prompts helps.
- **Verbosity bias → binary checklists + component decomposition.** Replace "rate creativity 1–10" (which rewards length) with TTCW-style yes/no tests (Chakrabarty, in collection: 14 binary tests across Fluency/Flexibility/Originality/Elaboration) or CheckEval-style binary sub-questions (Lee 2024, in collection). Binary decomposition removes the length dial. HANNA/HAUSER show decomposed component scoring beats holistic scoring.
- **CoT objective mismatch → keyword-first (CoKe, Joshi 2025).** Standard CoT makes the model optimize for a fluent rationale, not an accurate score — biasing scores positive. CoKe generates keywords *before* the rationale, then scores from keywords; reaches human-level Pearson (0.290 on StoryER) beating GPT-4-CoT 2×, at 58× fewer params. **Keywords matter more than the explanation for the actual score** (removing keywords collapses it; removing explanation barely moves it). Sample N≈100 keyword sequences and average to model annotator diversity.
- **Position bias → randomized order + anchor comparison (CS4).** In pairwise comparison, randomly swap which candidate is first; compare each candidate against a fixed middle-difficulty anchor rather than all-pairs (N−1 instead of N² calls, also reduces cost). CS4 also notes the LLM judge is systematically "too generous" — pairwise beats absolute scoring.
- **Panels / debate (Yang 2024) and Mixture-of-Personas (PDS).** Multi-agent debate (ChatEval, SCALEEVAL) and MoP both raise reliability. MoP: assign one persona per evaluation component, average — +20% LLM–human correlation; but **no single model wins all components** (GPT-4o best overall 0.51; Llama-3-70B best for empathy 0.68), so use a heterogeneous panel and let different judges own different dimensions.
- **Reference-free trained metrics resist prompt-gaming.** UNION, TIGERScore, DeltaScore aren't talked into scores; they're the anti-gaming backbone alongside the deterministic metrics.
- **Metric-improvement illusion (OpenMEVA).** An insignificant automatic-metric gain can coincide with a *significant human-judgment drop*. Never ship a config change on automatic-metric improvement alone; confirm with the periodic human panel.

---

## 5. Detecting "uniform salience / everything maximally important / no subtext"

This is the signature failure of LLM prose — flat emphasis, no foregrounding, over-explained emotion, everything narrated at the same intensity. Detectors:

- **Sentiment-arc flatness (Bizzoni).** Low std-dev and low Hurst on the VADER arc = flat emotional landscape. Tian (in collection) diagnosed LLM arcs as homogeneously positive/flat; Bizzoni gives the numbers to flag it. Compute per chapter and book-wide; near-zero variance = uniform emotional salience.
- **Clause-type entropy that *doesn't* vary (CLAUSE-ATLAS).** Human narratives spike in Event/Subj.Ex./Cont.Inf. entropy at turning points and shift the mix across the arc (e.g., Subj.Ex. front-loaded then declining in *Alice*). A generated book with a *constant* clause-type distribution across all chunks has no pacing modulation — the quantitative fingerprint of "everything equally important."
- **Sentence-level variance measures.** Variance of sentence length, of DeltaScore, of clause-type per paragraph. Uniform prose shows low variance everywhere. Ashok 2013's constituent/POS distributions give the target: successful fiction has *more* syntactic variety (SBAR/subordinate clauses, embedded phrases), not uniform simple sentences.
- **Foregrounding / novelty density (HAUSER inverse-frequency + Ashok).** Subtext and literary effect come from defamiliarization (foregrounding). Proxy: density of low-frequency word choices and figurative vehicles measured as −log(corpus frequency). Flat prose has uniformly high-frequency, on-the-nose word choices. Ashok's key finding: successful books use **cognitive "thinking" verbs (thought, remembered, recognized) over explicit emotion words (want, desire, feel)** and favor nouns/adjectives/prepositions over verbs/adverbs — "show don't tell" as a measurable POS ratio. Over-explained emotion (high emotion-word density) is a direct, countable "no subtext" signal.
- **Harvey 1953 emotional calibration.** Moderate-intensity emotion predicts success; *extreme* intensity does not (intense anger is negatively associated). Uniformly maxed-out intensity is a failure mode in both directions — flat *or* relentlessly extreme.
- **Readability-quality inversion (Ashok, Pitler).** Slightly *harder* prose (lower Flesch, more discourse relations, more subordinate clauses) correlates with literary success. Prose that is uniformly maximally simple/readable is a warning sign, not a win.

---

## 6. Concrete rubrics worth stealing + human reference values

**HANNA — 6 criteria (Chhun 2022), 1–5 Likert.** Relevance, Coherence, Empathy, Surprise, Engagement, Complexity. Non-redundant at story level (16–62% inter-criterion Kendall). Reference: human stories scored avg 3.76 across all 6; best model (GPT-2 era) 2.73. Human ICC 29–56% (RE 0.48, SU 0.28 — surprise is genuinely hard for humans too).

**PDS — Psychological Depth Scale (HarelCanada 2024), 1–5.** Authenticity, Empathy, Engagement, Emotion Provocation, Narrative Complexity. Distilled from 95 papers; human K-alpha 0.72. Reference: GPT-4 matched/exceeded human Reddit stories on 4/5 (AUTH 3.89, EMP 3.68, ENG 3.94, PROV 3.65, NCOM 3.80; Human-Advanced AUTH 3.60, EMP 2.95, NCOM 2.95). Automate via MoP (one persona per component). GPT-4 authorship detected only 27% — depth ≠ detectability.

**StoryER — 10 aspects (Chen 2022).** Structure: opening/beginning, middle/twist/flow, ending. Style: character shaping, scene description. Type: heartwarming, sad/tragedy, horror, funny, novelty. Preference-based (upvote-grounded). Human self-agreement Pearson ρ≈0.290 (the human ceiling CoKe matches). Note: preference and coherence are *distinct* dimensions — high coherence ≠ high preference.

**PerSE — 5 pairwise aspects (Wang 2023).** Interestingness, Adaptability, Surprise, Character Development, Ending. Pairwise, personalized to a reviewer profile. GPT-4 win-prediction ≈0.53; PerSE-13b 0.60.

**BooookScore 8-error coherence taxonomy (Chang 2024)** — the book-length coherence checklist. Entity omission (most common), Event omission, Causal omission, Discontinuity, Salience (trivial-detail inclusion), Language, Inconsistency, Duplication. Metric = % of sentences with no error; human precision 79.7% vs LLM 78.2%; length-independent. Omissions dominate; hierarchical merging beats incremental on coherence but loses detail.

**TIGERScore aspect sets** (per task, GPT-4-derived, mutually exclusive/collectively exhaustive) + structured error output (location, aspect, explanation, severity Major/Minor, penalty [−5,−0.5]).

**TTCW (Chakrabarty, collection) / CheckEval (Lee 2024)** — binary-test rubrics; the anti-verbosity format.

**Craft/commercial reference values:**
- Ashok 2013: style alone predicts Gutenberg success at 74–84% by genre. Successful = more nouns/prepositions/adjectives, cognitive verbs, subordinate clauses (SBAR↑), *slightly harder* readability (FOG 9.88 vs 9.80). Less successful = more verbs/adverbs, emotion/body-part words, simple sentences.
- Harvey 1953: bestseller classification 82% from **readability + sentimental theme + character affection**; 77% content-only (readability + sentimental theme + affection + total emotion). Emotion is the dominant group (10 of 16 surviving variables); action and romanticization contributed *zero* discriminating variables. Moderate > extreme emotional intensity.
- Pitler 2008 readability predictors (adult prose): discourse relations r=0.48 > vocabulary r=0.45 > VP density r=0.42; surface metrics not significant; combined 88.9% pairwise ranking.
- Papalampidi TP positions: 10/25/50/75/94.5%.
- STONYBOOK: character mentions ~Zipf/Benford; top-1:top-2 ratio typically <10.
- Bizzoni: quality ↔ Hurst>0.5, moderate ApEn, higher sentiment std-dev, positive ending shift.

---

## Reading state / provenance
All 26 target papers read via notes.md (Chhun_2022_HANNA, Chhun_2024_LLMStoryEvaluation, Chiang_2023, Guan_2020_UNION, Guan_2021_OpenMEVA, Guan_2022_LOT, Xie_2023_DeltaScore, Jiang_2023_TIGERScore, Joshi_2025_CoKe, Chen_2022_StoryER, Yang_2024_StoryEvaluationSurvey, HarelCanada_2024_PDS, Wang_2023_PerSE, Chang_2024_BooookScore, Atmakuru_2024_CS4, Yunusov_2024_MirrorStories, He_2023_HAUSER, Pethe_2023_STONYBOOK, Ashok_2013, Harvey_1953, Pitler_2008, Bizzoni_2023, Papalampidi_2019, Troiano_2024_CLAUSEATLAS, Mostafazadeh_2016_ROCStories). Cross-referenced in-collection: Tian_2024, Xu_2025, Ismayilzada_2024, Subbiah_2024, Chakrabarty_2023, Lee_2024_WritingPath, Reagan_2016, FACTTRACK/SCORE/DOME (state tracking).
