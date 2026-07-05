# Prose Craft — Making LLM Fiction Feel Literary

Synthesis for the metanovel build plan. Sources: 17 collection papers with notes (Miall, Girju, Shen/HEART, Brahman, Khan/StyleMC, Tao/CAT-LLM, Kumar/AuthorSheet, Wang/Weaver, Han/Pastiche, Louis/D&D, Reagan, Wen, Shao/CMDAG, He/HAUSER, Bizzoni, Xie, Bissell), the Callaway 2002 STORYBOOK PDF, and two prior internal reports that already did much of this work: `reports/prose-craft-principles.md` (Le Guin/Wood/Gardner/Orwell/Chekhov distilled into checkable rules) and `reports/research-writing-craft.md` (12 formalization approaches). This report folds those in rather than repeating them; where a rule already exists there, I cite it and add only what the papers change.

This report is the craft counterpart to `01-failure-modes.md`. That report established the core pathology — **uniform salience**: the model regresses every local decision toward the conditional mode of its training distribution, which is smooth, positive, high-salience, and resolution-seeking (its Family A, F1–F6). Prose-craft failures are the sentence-and-scene surface of that same behavior. This report answers: what does empirical aesthetics say makes prose *feel* literary, which controls have been operationalized, and what the framework must ship as explicit directives and critics because the base model will not do them by default.

The one-line thesis, borrowed from the craft-principles report and confirmed by every paper here: **LLMs describe the *category* of a scene rather than rendering a specific scene. The corrective is always the same — be more specific, and trust the reader more.** Everything below is an attempt to make "specific" and "trust the reader" measurable.

---

## PART 1 — WHAT MAKES PROSE FEEL LITERARY, AND WHAT IS MEASURABLE

### 1.1 Foregrounding is the empirical backbone (Miall & Kuiken 1994)

This is the strongest empirical result we have on why prose feels literary. Foregrounding = deliberate stylistic *deviation*, and it comes in three measurable levels:

- **Phonetic:** alliteration, assonance, consonance, adjacent stresses (spondees).
- **Grammatical:** inversion, ellipsis, unusual word order, parallelism, marked subordination.
- **Semantic:** metaphor, irony, semantic opposition.

Across four studies, foregrounding density per text segment predicts three reader responses: **reading time** (r = .20–.58), **strikingness** (r = .22–.51), and **affect** (r = .23–.38) — and the effect holds regardless of the reader's literary training. Phonetic and semantic foregrounding drive affect more reliably than grammatical. The proposed mechanism is a three-phase loop: **defamiliarization → feeling → refamiliarization** (interpretive work). Two consequences load-bearing for us:

1. Foregrounding in literature is **systematic and hierarchical** — one level dominates and features cluster — whereas in ordinary language it is sporadic. LLM prose most likely fails not by having zero foregrounding but by lacking **density variation**: uniform mid-level texture with no peaks and valleys. (This is the sentence-level twin of the flat-arousal / uniform-salience finding in `01-failure-modes.md` F2.)
2. It directly explains two TTCW failure modes: a **flat metaphor** is low semantic foregrounding (no defamiliarization); an **over-explained emotion** removes phase 3 (the reader's refamiliarizing work), which is exactly where affect is supposed to live.

**Measurable:** foregrounding *counts* are countable (alliteration, syntactic inversion, metaphor density via a tagger); the z-scored composite index is reproducible. **Vibes:** whether a given instance of deviation is *earned* vs. mannerism (Gardner's third fault) — Miall gives density, not taste.

### 1.2 Sensory grounding and cross-modal blending (Girju & Lambert 2021)

On 8,700+ fiction books: **smell** clusters tightest and blends most readily with other senses; **taste** clusters with smell; **sight** is the most isolated sense; hearing blends with smell and touch; body-part words (hand, tongue, teeth) act as cross-sensory bridges. Synesthetic/cross-modal figures ("the taste of her bitter, loud words") are a primary blending mechanism — and they are literally instances of Miall's semantic foregrounding.

The load-bearing point for us: **LLMs default to the visual.** Sight is the isolated, safe, camera-eye sense. Human fiction, and especially interior-focalized fiction (Hicke's finding, cited in the notes: internal focalization correlates with taste r=.70 and interoception r=.54), leans on the non-visual and cross-modal senses. So a concrete generation rule falls out: **when writing from inside a character, raise taste/touch/smell/interoceptive density; reserve pure visual description for external/distant narration.**

**Measurable:** sensory-word density per modality and cross-modal co-occurrence, scored against the Lancaster Sensorimotor Norms (a validated 40k-word lexicon). Ratio of visual to non-visual sensory tokens is a cheap, real signal. **Vibes:** whether a sensory detail is the *right* one for this character (Wood's "thisness", §3.3).

### 1.3 Narrative style drives empathy, and the drivers are named (Shen et al. 2024, HEART)

HEART is a 12-feature taxonomy (4 categories: Character Identification, Plot, Point of View, Setting) validated against N=2,624 reader empathy ratings. The empirically significant drivers:

- **Vividness of emotions** — the single strongest mediator of *narrative transportation* (β = .419, p < .001).
- **Character development** and **plot volume** (frequency/significance of events) — strongest direct empathy associations (p = .03 each).
- **Vividness of setting** (β = .186), **character vulnerability** (β = .175) — secondary.
- **Narrative transportation → state empathy** is β = .93. Transportation is the lever; the style features feed it.

Two operational gifts: (a) these features are the *targets* to plan and verify for; (b) **GPT-4 annotates most HEART features at human-level agreement**, so they are usable as automated critic dimensions — with a documented caveat that GPT-4 over-rates "cognition" and "evaluations," and inter-annotator agreement is near-zero for "bodily sensations" (so trust that one least). Empathy is also strongly *personalized* (per-reader variance is significant), which is the empirical case for a Mixture-of-Personas evaluator rather than a single judge.

**Measurable:** all 12 HEART features via LLM annotation; "vividness of emotions" and "plot volume" are the two to instrument first. **Vibes:** transportation itself (we can proxy it via the feature bundle, not measure it directly without readers).

### 1.4 The sentence-level craft decomposition predates LLMs (Callaway & Lester 2002, STORYBOOK)

STORYBOOK's AUTHOR architecture is a pre-neural narrative-prose generator, and its value is that it *named the sub-problems of prose realization* that plot-planners ignore, then showed via ablation (ANOVA over human judges, 10 story versions) that each module significantly affects perceived quality. The modules: **discourse history** (pronominalization — don't repeat full names; track what's been mentioned), **lexical choice**, **revision/aggregation** (combine short choppy clauses into varied sentences — the explicit fix for monotonous rhythm), and **discourse markers** (connectives that signal relations). The fabula/suzjet (deep facts vs. presented order) split is its organizing frame.

This matters because it says the craft layer is *decomposable into distinct, separately-verifiable concerns* — pronoun management, sentence aggregation, connective choice, lexical register — rather than one undifferentiated "make it good" step. Modern relevance: these become distinct critic checks, not a monolithic style pass.

---

## PART 2 — SENTENCE- AND SCENE-LEVEL CONTROLS, AND WHAT TRANSFERS TO PROMPTING-FIRST

The lead's constraint: **no fine-tuning initially.** So each style-control technique gets graded on whether it transfers to a prompting/critic architecture.

### 2.1 Style features as explicit prompt content — CAT-LLM (Tao 2024). TRANSFERS DIRECTLY.
CAT-LLM's TSD module quantifies style at two levels and injects it as a natural-language "style definition" in the prompt:
- **Word level:** POS distribution, word-length profile, mono/polysyllabic preference, characteristic function words / particles, idioms.
- **Sentence level:** average length, long/short ratio (threshold ~20 words), emotional tone, sentence structure (integrated vs. scattered), and **rhetorical device mix** (metaphor, personification, exaggeration, parallelism, irony, rhetorical question, etc.).

Ablation: word+sentence combined beats either alone, and **word features should precede sentence features in the prompt.** The single most important finding for us: **GPT-4 *underperformed* GPT-3.5 on style transfer because GPT-4's "creative freedom overrides style constraints."** Stronger models drift from explicit style specs. Design implication: the style card must be *enforced by a critic*, not trusted to the generator.

### 2.2 Style profile inferred from examples — Author Writing Sheet (Kumar 2025). TRANSFERS DIRECTLY.
A structured style profile as **Claim–Evidence pairs** across four dimensions (Plot, Creativity, Development, Language Use), built iteratively by **contrasting the author's story against an "average LLM" story** and keeping what's distinctive (≤10 claims/category), then converted to second-person imperative "Story Rules" + a persona prompt + one retrieved exemplar. Results: 78% faithfulness, 59% similarity win-rate; **Creativity and Language Use are the most personalizable**, Plot and Development the least; **k=1 exemplar is optimal** (more dilutes). The reusable trick: **"contrast against the average LLM output" to surface non-default voice** — this is a direct, cheap weapon against the homogeneous-voice problem, and it pairs with CAT-LLM (CAT = quantitative surface features; Kumar = qualitative narrative-dimension claims). Ship both in one "style bible."

### 2.3 Inference-time style vectors — StyleMC (Khan 2023). PARTIALLY transfers.
Contrastive style embedding (LUAR) + FUDGE-style future regressor + energy-based MCMC revision, product-of-experts over {style, fluency, semantics, edit-distance}. Beats GPT-3/3.5/4 on style-similarity metrics with small models, and style-vector interpolation gives monotonic control of surface features (caps%, punctuation%). But the machinery is training-adjacent and Reddit-trained (untested on literary prose). **What transfers to us: (a) the LUAR-style embedding as a style-*consistency metric* to detect voice drift across chapters (measurable), and (b) the product-of-experts framing — a critic should score several soft constraints simultaneously rather than one "quality."** The generation method itself does not transfer to a prompting-first build.

### 2.4 Curriculum / LoRA style mastery — Pastiche/WriterAgent (Han 2025) and Weaver (Wang 2024). DEFERRED (fine-tune).
Both are fine-tuning routes. WriterAgent's curriculum (style → world → plot → stylish-writing, with a frozen shared LoRA A-matrix to avoid catastrophic forgetting) and Weaver's **Constitutional DPO** (professional editors write style *principles* with pos/neg examples + rationales; GPT-4 generates principled violations as negatives) are the phase-2 answer once we fine-tune. **What we can steal immediately, no training required: Weaver's principle-with-rationale + counterexample format is exactly the shape of a good critic rubric,** and WriterAgent's six aspect metrics (Language Style, Expression, Sentence Complexity, Story Mainline, Character Behavior, Emotions) are ready-made LLM-judge dimensions. Note both confirm the core problem: Weaver's whole premise is that generalist RLHF training makes backbones "fluent but uncreative."

### 2.5 Character-conditioned description — Louis & Sutton 2018. Confirms a rule.
Old (LSTM) but the finding stands: conditioning generation on character description measurably lowers perplexity on that character's actions and vice-versa — character and action are mutually predictive. Modern translation: **what a character notices and how they act should be conditioned on their profile** (Wood's W4, §3.3), and voice/behaviour consistency is a trackable property. Superseded mechanically by Park's Generative Agents memory stream, but the principle grounds the "detail as character" critic.

---

## PART 3 — GETTING EMOTION ONTO THE PAGE WITHOUT STATING IT

This is the highest-frequency craft failure. `prose-craft-principles.md` already states the rule five ways (Chekhov's broken glass C1, Gardner's concrete detail G3, Wood's thisness W2, the CC1/CC3 syntheses). The papers add measurement and a generation loop.

### 3.1 Emotion arc as a plannable, verifiable constraint (Brahman 2020)
Represent the protagonist's emotional trajectory as a sequence of target emotions per story segment (Brahman used begin/body/end × 5 emotions). Track realized emotion two ways: **COMET commonsense inference** (xReact/oReact of the character to events) or a **BERT emotion classifier**. Brahman used these as RL rewards; **for a prompting-first build the same pieces become (a) an emotion-arc spec in the plan and (b) a classifier/LLM critic that verifies the drafted scene actually lands the target emotion — without the scene ever naming it.** Key warning that recurs everywhere: training data is joy-dominated (one arc = 34%), so models default happy and struggle with transitions — the same RLHF positivity bias documented in `01-failure-modes.md` F3.

### 3.2 The show-don't-tell detector (Lucy 2025 "Retell", from the craft report)
Operationalization of show-vs-tell: have an LLM "retell" (abstractively summarize) a passage. If the retelling is nearly identical to the original (low divergence), the passage was already *telling*; if the retelling adds a lot of interpretation the original withheld, it was *showing*. This is a cheap, runnable critic signal: **high original-vs-retell similarity flags over-explained prose.** Pairs with the emotion-lexicon check below.

### 3.3 The concrete "emotion on the page" critic bundle (measurable)
- **Named-emotion-without-grounding:** flag any sentence naming an emotion ("she felt sad", "a wave of grief", "tension filled the air") that lacks a concrete sensory/physical detail in the surrounding window. (Anti-pattern catalog T2.1 in the craft report.)
- **Abstract noun as subject:** flag "Silence descended / Dread filled her / Hope flickered" — abstract subject + physical verb (T2.5).
- **Adverb on dialogue tag / weak-verb+adverb:** "said softly", "walked slowly" → strong verb (Le Guin L4, Chekhov C2; T1.1).
- **Editorializing / trust-the-reader violations:** "Little did she know", "a gesture that spoke volumes", "it was a moment she'd never forget" (Chekhov C5, CC2; T2.6).

All four are regex-or-parse detectable (Tier 1–2). What remains **vibes**: whether a *specific* rendered detail actually evokes the target emotion in a reader — proxied, not measured, by (a) the emotion classifier landing the intended label and (b) the retell-gap being high.

---

## PART 4 — EMOTIONAL ARCS AND PACING AT BOOK SCALE (the fix for "everything maximally important")

This is the direct answer to "plan and verify variation in intensity." Two papers combine into a plan-then-verify pipeline; a third and fourth add tension and surprise.

### 4.1 Plan the shape — Reagan 2016 (six arcs) + Wen 2025 (arc as scaffold)
Six canonical emotional arcs recovered by SVD/clustering/SOM over 1,327 novels: Rags-to-riches (rise), Tragedy (fall), Man-in-a-hole (fall-rise), Icarus (rise-fall), Cinderella (rise-fall-rise), Oedipus (fall-rise-fall). Method: sliding-window (10k words) sentiment → time series → decompose. **Complex, multi-turn arcs (Icarus, Oedipus, Cinderella) correlate with higher download popularity than simple monotonic rise/fall.** Arc ≠ plot (same arc, many plots); real novels are **compositions of nested sub-arcs**. Wen 2025 operationalizes this as a generation scaffold: label each node Rise or Fall, inject tone per label ("mind_reset" prompts), generate sequentially with state carryover — and found (a) it measurably raised enjoyment and was perceptible to readers 81% of the time, and (b) **monotonic arcs fail without explicit valence supervision, and there's a systemic positive bias** (again F3). So: pick a book-level arc, decompose into per-chapter/scene Rise/Fall sub-arcs, and *supervise valence explicitly* — do not trust the model to descend on its own.

### 4.2 Verify the execution — Bizzoni 2023 (the measurable pacing metrics)
Shape is necessary but not sufficient; Bizzoni measures *how well-executed* an arc is, on 9,089 novels vs. GoodReads:
- **Hurst exponent** of the sentiment arc: **H > 0.5 (persistent, coherent direction) predicts higher quality** — the single strongest sentiment predictor in the filtered corpus. Noisy/anti-persistent arcs score worse.
- **Standard deviation of sentiment** — a **wider emotional range predicts higher quality.** Flat arcs are bad. This *is* the "everything maximally important / flat" problem stated as a number.
- **Approximate entropy** — moderate is best; chaotic *or* repetitive both hurt.
- Positive shift from body to ending (main-to-ending difference) correlates with higher rating.

The summary interpretation — "quality is an equilibrium between simplicity and diversity, at both stylistic and sentiment levels" — is the same balance Miall implies at the sentence level (foregrounding peaks against a plain ground). **The pacing verifier is therefore: compute the draft's sentiment time series (VADER or, better, an LLM sentiment pass), then check (1) H > 0.5, (2) sufficient std-dev / dynamic range, (3) moderate ApEn, (4) the realized shape matches the intended arc.** LLM prose is predicted to fail primarily on flatness (low std-dev) and possibly low Hurst.

Caveat, stated plainly: Bizzoni's R² is modest (.07–.24) and VADER is coarse. These are **real but weak signals** — use them as one voice in an ensemble, and as *relative* checks (is chapter 12 flatter than chapter 3?) rather than absolute pass/fail gates.

### 4.3 Tension and surprise as scene-level controls (Xie 2024, Bissell 2025)
- **Suspense (Xie):** operationalize as *declining likelihood the protagonist avoids the bad outcome.* Iterative plan: generate candidate actions → adversarially generate a failure reason for each → after P failures, a success. Plus **clue-planting** (foreshadow the failure) and **foreperiod information revelation** (reveal the reason for failure late, after the action). Human eval: clues raised suspense dramatically (57.9% vs 10.9%). Transfers as a *planning pattern* for downbeat scenes.
- **Surprise (Bissell):** six-criterion framework for endings; four are validated predictors — **initiatoriness** (the ending introduces a *prior cause* that retro-explains the surprise; OR 1.42) and **post-dictability** (retrospective coherence, no loose ends; OR 1.33) are positive; **predictability** (OR 0.61) and **positive valence** (OR 0.77) are negative. GPT-4's *worst* dimension vs. humans is post-dictability — it fabricates new detail at the end instead of paying off planted causes (this is exactly F6, premature-payoff / no-setup-holding, in `01-failure-modes.md`). Implication: a **foreshadowing/setup ledger** carried across the book is required so payoffs draw on planted causes, and endings should be critiqued on these four criteria with valence and predictability *minimized*, against the model's positivity instinct.

---

## PART 5 — FIGURATIVE LANGUAGE QUALITY CONTROL

The "flat metaphor" failure has a concrete generate-and-filter fix.

### 5.1 Generation via structured decomposition (Shao 2024, CMDAG)
Decompose a figure into **tenor + vehicle + ground** (the shared attribute; CMDAG uses an Adjective+Noun ground and *excludes generic ground nouns* like "appearance/feeling" to force specificity). Ground-as-CoT (generate the ground first) **raises the share of *reasonable* metaphors but slightly *lowers* creativity** — because pinning the ground constrains vehicle exploration. The tradeoff is the whole lesson: **structure buys sense at the cost of surprise.** So don't over-constrain generation; the better lever for freshness is filtering, not tighter CoT.

### 5.2 Filtering via component scoring (He 2023, HAUSER)
HAUSER scores a figure on three *independent* perspectives (confirmed statistically independent), each with a cheap metric:
- **Quality** = relevance (do tenor/vehicle share properties, via a knowledge base) + logical consistency (NLI: the figure doesn't *contradict* the literal meaning) + sentiment consistency. Weights (3/6, 2/6, 1/6), relevance dominant.
- **Creativity** = **−log(vehicle frequency in a reference corpus)** — a novel/rare vehicle scores high, a clichéd one scores low. This is a direct, measurable **cliché detector** (Pearson .59 with human creativity ratings).
- **Informativeness** = average vehicle word length (Pearson .80 — trivially cheap, surprisingly strong).

**The operational recipe:** generate N candidate figures (decomposed per CMDAG so they're coherent), then rank/filter by HAUSER — reject high-frequency (clichéd) vehicles, reject NLI-contradictory ones, keep the creative-but-relevant survivors. This directly attacks Orwell's R1 (never use a metaphor you've seen in print; craft report §1) with a number: **inverse vehicle frequency operationalizes "dead metaphor."** A cliché blocklist (the craft report's T1.5) is the cheap first pass; inverse-frequency scoring is the principled version.

**Measurable:** relevance, cliché (inverse frequency), NLI consistency, informativeness. **Vibes:** whether a fresh metaphor is *apt* for this moment vs. merely novel (the creativity metric can be gamed by rare-but-nonsensical vehicles — hence keep relevance as a co-gate).

---

## PART 6 — THE SHIP LIST: EXPLICIT DIRECTIVES AND CRITIC CHECKS

The framework must encode craft as explicit instructions and critics because **the base model will not do it by default, and — per CAT-LLM — the more capable the model, the more it overrides soft style guidance with its own defaults.** The bulk of the directive/anti-pattern catalog already exists in `reports/prose-craft-principles.md` (Orwell's 6 rules; Chekhov C1–C6; Le Guin L1–L7; Gardner G1–G5; Wood W1–W4; the cross-cutting CC1–CC5; and the three-tier machine-checkable anti-pattern catalog T1.1–T3.8). **Do not re-derive it — ship it.** Below is the consolidated, prioritized version with the paper-backed additions folded in and each item tagged Measurable / Semantic-LLM-check / Vibes.

### 6.1 Generation directives (put in the prose-writing prompt, and in the style bible)
1. **Every narrative paragraph carries ≥1 concrete sensory detail; do not name an emotion without rendering its physical cause.** (Chekhov C1, Gardner G3, Shen "vividness of emotions".) *Measurable.*
2. **Interior/close scenes: lead with non-visual senses (touch/taste/smell/interoception); reserve pure visual for distant narration.** (Girju; Hicke focalization link.) *Measurable (modality ratio).*
3. **Vary sentence length deliberately — include fragments and long sentences; aggregate choppy clauses.** (Le Guin L1/L2, Callaway revision module.) *Measurable (length std-dev).*
4. **Put the action in the verb; strike adverbs on dialogue tags; cut redundant modifiers and Orwell's pretentious/LLM-signature diction.** (Le Guin L4/L5, Chekhov C2, Orwell R2/R3.) *Measurable.*
5. **Close third person: use free indirect style; minimize thought-attribution tags ("she realized/felt/knew").** (Wood W1.) *Measurable (tag frequency).*
6. **Do not editorialize or explain significance; trust the reader to infer.** (Chekhov C5, CC2.) *Measurable (phrase patterns).*
7. **Details must be character-specific ("thisness") and must later do work (Chekhov's gun); what the POV character notices must fit their psychology.** (Wood W2/W4, Chekhov C3.) *Semantic-LLM-check.*
8. **Generate figurative language by tenor/vehicle/ground; prefer non-obvious vehicles; never reuse a metaphor you'd see in print.** (Shao, Orwell R1.) *Measurable filter downstream.*
9. **Hold the planned emotion for the scene without naming it; realize the arc's Rise/Fall label through event and detail.** (Brahman, Wen.) *Semantic + classifier check.*
10. **Plant causes early for later payoffs; downbeat/failure scenes get foreshadowing clues; reveal failure reasons late.** (Xie, Bissell initiatoriness/post-dictability.) *Ledger-tracked.*
11. **Override rule (ship it explicitly): all mechanical rules yield to character voice, genre, and intent** — a character who speaks in clichés uses clichés; a Victorian narrator uses Latinate diction. (Orwell R6.) *Prevents the critics from sanding off intentional style.*

### 6.2 Critic checks (post-generation, revision loop) — grouped by cost

**Tier 1 — cheap, deterministic (regex/parse), run on every scene:**
- Sentence-length std-dev per paragraph/scene (flag monotony). [Le Guin]
- Adverb-on-dialogue-tag; weak-verb+adverb; redundant modifiers. [Chekhov/Le Guin]
- Pretentious-diction + LLM-signature-word frequency ("delve, tapestry, testament, myriad, resonate…"). [Orwell]
- Passive-without-agent rate. [Orwell R4]
- Cliché/dead-metaphor blocklist match. [Orwell R1]
- Named-emotion-without-nearby-sensory-detail; abstract-noun-as-subject. [Chekhov/Gardner]
- Editorializing phrase patterns ("little did she know…"). [Chekhov C5]
- Thought-attribution-tag density in close third. [Wood]

**Tier 2 — model/NLP-assisted, run per scene or chapter:**
- **HEART feature scoring** via LLM judge (esp. vividness-of-emotions, plot volume, character development); trust "cognition/evaluations" and "bodily sensations" least. [Shen]
- **Foregrounding density + variation** across the chapter — flag uniformly flat texture (no peaks). [Miall]
- **Sensory modality ratio** (visual vs. non-visual) via Lancaster Sensorimotor Norms. [Girju]
- **Show-vs-tell retell gap** — low original-vs-retell divergence flags over-explanation. [Lucy]
- **Figurative-language filter** — HAUSER relevance + inverse-frequency creativity + NLI consistency on each figure; reject clichéd/contradictory. [He]
- **POV / head-hopping check** — interiority accessed per paragraph in limited third. [Le Guin L7]
- **Voice-drift metric** — LUAR-style embedding distance between the chapter and the style bible / earlier chapters. [Khan]
- **Emotion-target check** — classifier/LLM confirms the scene lands its planned emotion. [Brahman]

**Tier 3 — book-scale, run on the draft:**
- **Sentiment-arc verification** — realized shape vs. intended Reagan arc; **Hurst > 0.5**, adequate **std-dev / dynamic range**, moderate **ApEn**. Treat as relative/ensemble signals, not hard gates. [Reagan/Bizzoni]
- **Ending critique** — Bissell's four: maximize initiatoriness + post-dictability, minimize predictability + positive valence (fight the positivity default). [Bissell]
- **Setup/payoff ledger audit** — every planted "gun" fires; every payoff has a planted cause. [Chekhov C3, Bissell, Xie]
- **Character roundness / contradiction** — does any character ever act against type? [Wood W3, Gardner frigidity]

### 6.3 Architecture notes for the build
- **Style bible = CAT-LLM quantitative feature card + Kumar Claim–Evidence sheet, both built by contrasting target voice against average-LLM output.** Inject word-features before sentence-features. Rebuild/enrich incrementally (Kumar's linear-cost iteration).
- **Critics are a product-of-experts, not one "quality" score** (Khan framing): each check is a separate soft constraint; the reviser addresses the worst offenders. Weaver's principle+rationale+counterexample is the rubric shape.
- **Diversity cannot be bought by swapping models per agent** — the modal narrative and modal voice are cross-model (established in `01-failure-modes.md` F5). Freshness must be injected structurally: contrast-against-average voice extraction (Kumar), inverse-frequency figure filtering (He), explicit arc/valence supervision (Wen), and candidate-and-filter (generate N, keep best — He's ranking, Xu's S-100).
- **Two-phase build.** Phase 1 (prompting-first, now): directives §6.1 + critic tiers §6.2 in a critique-and-revise loop; no training. Phase 2 (later): fine-tune via Weaver-style Constitutional DPO on the same principles, and/or WriterAgent curriculum — the critics you built in Phase 1 become the preference/reward signal.

---

## MEASURABLE vs. VIBES — the honest ledger

**Solidly measurable (ship as automated critics):** sentence-length variance; adverb/passive/modifier/diction anti-patterns; cliché match; named-emotion-without-grounding; abstract-noun-as-subject; thought-tag density; head-hopping; sensory modality ratio (Lancaster norms); figurative-language relevance + inverse-frequency cliché score + NLI consistency (HAUSER); foregrounding counts (Miall); show-vs-tell retell gap (Lucy); HEART features via LLM (Shen, with named caveats); sentiment-arc shape + Hurst + std-dev + ApEn (Reagan/Bizzoni, weak R² — relative signals only); ending surprise criteria (Bissell); voice-drift embedding distance (Khan/LUAR); emotion-target landing (Brahman classifier).

**Proxy-only (measure the correlates, not the thing):** narrative transportation and empathy (proxy via HEART bundle); "earned" emotion (proxy via retell-gap + classifier + buildup ratio); psychological depth.

**Genuine vibes (need human judgment or an LLM judge accepting it's imperfect):** whether a specific detail has *thisness* and is the right one for this character; whether a fresh metaphor is *apt* vs. merely rare; whether stylistic deviation is earned vs. mannerism/purple prose; character roundness and surprise; whether the prose serves the story rather than performing. The best available handle on these is an LLM-as-judge, ideally Mixture-of-Personas (Shen's personalization finding), used comparatively (A vs. B) rather than absolutely — consistent with the broader collection finding that LLM judges are far more reliable at *system-level ranking* than absolute single-story scoring.

**The through-line:** every measurable metric above is a proxy for one of two unmeasurable virtues — **specificity** (concrete, character-true, non-modal detail) and **restraint** (withholding, trusting the reader, varying intensity so not everything is maximal). The framework's job is to push those two, relentlessly, against a base model whose training makes it generic, explicit, positive, and flat.
