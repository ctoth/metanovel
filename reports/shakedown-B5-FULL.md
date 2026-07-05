# Shakedown: first end-to-end FULL-condition run (B5, 2026-07-05)

Run: `runs/shakedown-B5-FULL/` (untracked; resumable). Command:
`uv run python -m metanovel.supervisor --benchmark B5 --condition FULL --out runs/shakedown-B5-FULL`

## Outcome

- 1 chapter, **2450 words**, 4 scenes, **0 gate failures**, exit 0.
- Complete artifact trail: dossier, landmarks, causal graph, per-scene candidate
  sets / critiques / revisions, chapter ledger + checks + promises snapshots,
  manifest + events. Every §2 artifact the run should produce, produced.
- Prose visibly honors the dossier's DomainRules (terse System notifications,
  explicit fight geography with tracked distances/elevation).

## Layer A score vs Thrawn register bands (scripts/score_text.py)

| Metric | Value | Human p50 [p10-p90] | Verdict |
|---|---|---|---|
| sentence_length_std | 15.36 | 7.86 [6.83-9.53] | above band (stat-block UI + fragment style) |
| sentence_length_cv | 0.94 | 0.71 [0.65-0.76] | above band (same cause) |
| emotion_word_density | 0.000 | 0.0014 [0.0007-0.0030] | below band (no over-telling; below human floor) |
| sensory_word_density | 0.037 | 0.011 [0.007-0.015] | **above band — craft directive over-applied** |
| distinct_2 | 0.823 | 0.817 [0.786-0.864] | in band |
| dialogue_ratio | 0.003 | 0.40 [0.19-0.55] | below band (solo-fight scene, partly legitimate) |

**Anti-pattern detector findings: NONE.** March 2026 baselines on comparable briefs
fired T1.6 LLM-signature diction at 11.47/1000w, cliché and attribution tags above
band. The assembled pipeline (craft directives → candidate rerank → located-defect
critique) produced zero findings across 2450 words. This is the headline shakedown
result: the signature-tell family is suppressed end-to-end.

## Follow-ups (craft calibration, not defects)

1. **Sensory density over-drive (3.4x human)**: the specificity directive conflates
   specificity with density. Revise the drafting directive: concrete detail chosen
   for double-duty, not saturation; consider a sensory-density band term in the
   rerank composite.
2. **Dialogue starvation**: add dialogue_ratio to the rerank composite conditioned
   on scene participant count (>1 participant and near-zero dialogue = penalty).
3. Sentence-variance band needs a register exception for System-UI text (strip
   stat blocks before metrics, as calibration strips front matter).
