# March 2026 LLM baselines vs human reference bands

Phase 1 gate evidence. `[p10-p90]` = human band (combined corpus).
OUT = outside the human band in the direction the failure-mode literature predicts.

## B5-C0 claude LitRPG (2939w)

| Metric | LLM value | Human p50 [p10-p90] | Verdict |
|---|---|---|---|
| sentence_length_std | 9.6602 | 9.0959 [6.9309-16.5970] | in band |
| sentence_length_cv | 0.9170 | 0.7315 [0.6537-0.8328] | OUT (above p90) |
| emotion_word_density | 0.0004 | 0.0023 [0.0008-0.0071] | OUT (below p10) |
| sensory_word_density | 0.0273 | 0.0091 [0.0023-0.0153] | OUT (above p90) |
| distinct_2 | 0.8483 | 0.8243 [0.7924-0.8524] | in band |
| dialogue_ratio | 0.0224 | 0.4289 [0.1595-0.6278] | OUT (below p10) |

| Detector | LLM rate /1000w | Human p50 [p10-p90] | Verdict |
|---|---|---|---|
| T1.3 | 0.35 | 0.00 [0.00-0.58] | in band |
| T1.7 | 5.25 | 4.38 [2.41-9.99] | in band |
| T2.2 | 1.75 | 0.67 [0.00-1.57] | OUT (above p90) |

## N1 'Margin of Error' ch1 (3292w)

| Metric | LLM value | Human p50 [p10-p90] | Verdict |
|---|---|---|---|
| sentence_length_std | 8.6774 | 9.0959 [6.9309-16.5970] | in band |
| sentence_length_cv | 0.7965 | 0.7315 [0.6537-0.8328] | in band |
| emotion_word_density | 0.0000 | 0.0023 [0.0008-0.0071] | OUT (below p10) |
| sensory_word_density | 0.0097 | 0.0091 [0.0023-0.0153] | in band |
| distinct_2 | 0.8281 | 0.8243 [0.7924-0.8524] | in band |
| dialogue_ratio | 0.5121 | 0.4289 [0.1595-0.6278] | in band |

| Detector | LLM rate /1000w | Human p50 [p10-p90] | Verdict |
|---|---|---|---|
| T1.1 | 1.21 | 1.00 [0.00-2.80] | in band |
| T1.3 | 0.60 | 0.00 [0.00-0.58] | OUT (above p90) |
| T1.6 | 11.47 | 0.00 [0.00-0.33] | OUT (above p90) |
| T1.7 | 5.13 | 4.38 [2.41-9.99] | in band |
| T2.2 | 0.30 | 0.67 [0.00-1.57] | in band |
| T2.8 | 0.30 | 0.00 [0.00-0.37] | in band |

## Interpretation (Phase 1 gate assessment)

The detectors separate LLM from human text on the dimensions the failure-mode
literature predicts:

- **T1.6 LLM-signature diction: 11.47/1000w vs human band [0.00-0.33]** on the N1
  chapter — a ~35x-over-band separation, the strongest single signal.
- **T1.3 cliché/dead-metaphor** above band on N1; **T2.2 thought-attribution tags**
  above band on the LitRPG chapter (the free-indirect-style failure, Wood W1).
- **dialogue_ratio 0.02 vs [0.16-0.63]** on the one-shot LitRPG chapter — dialogue
  starvation in one-shot generation.

Two metrics do NOT separate in the naive direction, and the reason matters:

- **emotion_word_density is BELOW the human band on both LLM chapters.** The combined
  band is dominated by 19th-century register (Austen/Doyle name emotions freely:
  pd p50 0.004 vs Thrawn 0.001). LLM chapters sit near the modern-commercial register.
  Lesson (already flagged in calibration README): compare within register; the
  over-telling signal lives in T2.2/T2.6 attribution and editorializing patterns,
  not raw emotion-lexicon counts.
- **sentence_length_cv above band on the LitRPG chapter** is an artifact of game-UI
  stat blocks in the text, not prose rhythm variety.

Gate verdict: **Layer A reproduces the documented gaps** (signature diction, cliché,
attribution tags, dialogue starvation) and the calibration correctly exposes which
metrics are register-sensitive. Layer B (chapter gates) and Layer D (judge protocol)
remain to complete Phase 1.
