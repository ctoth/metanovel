# Phase 4 Stress Run: "Edge of Charted Space" novella (2026-07-05)

Run: `runs/novella-edge-FULL/` — FULL condition, 15K-word target, subscription
backends, resumed once. Brief: `experiments/novella-brief-edge-of-charted-space.md`.

## Outcome

**5 chapters, 15,198 words (target 15,000), 0 gate failures, complete artifact
trail, resume exercised live** (run 1 stalled at ch1 by the chapter-budget bug;
run 2 resumed from the accepted chapter and completed). The ending resolves the
anomaly with earned ambiguity, lands the political consequences, and closes on a
negative-valence beat (two crew dead, the year-delayed casualty report as the
final image) — the anti-positivity machinery visibly working.

## Scores vs Thrawn register bands

- **Sensory density 0.0152 — IN BAND** (the "specificity is not saturation"
  directive works at scale; shakedown was 3.4x over).
- All firing detectors at or below human p50 (passive 1.40 vs 3.32; attribution
  tags 0.40 vs 0.80). No signature diction, clichés, or editorializing in 15K words.
- **distinct_2 = 0.622 vs human [0.786-0.864] — the new scale failure.**
  Cross-chapter phrase repetition (the echo family) emerges between chapter scale
  (ablations: in band) and novella scale. This is now the top craft target.
- Dialogue 0.10 (starved — matches the ablation finding; rerank term queued).
- Emotion words below the human floor; sentence variance above band (fragment style).

## What the stress run caught (and what that proves)

1. **Silent under-delivery** — exit 0 at 20% of target (chapter_budget=1 default).
   Fixed + regression-tested (289c11b). Exactly the "partial draft recorded as
   success" failure paper §6.1 forbids.
2. **State-is-decorative on the promise channel** — extraction's promise
   candidates were dropped by the loop; the pool stayed seeded-empty for five
   chapters while the fact ledger grew to 193 facts. Fixed + regression-tested
   (3605858). The N0 spec's failure criterion, caught by artifact inspection.
3. **Cross-chapter echo** — invisible at chapter scale, decisive at novella scale.
   Queued: anti-echo gate term (draft n-grams vs accumulated prior-chapter n-grams,
   domain-term whitelist) + avoid-list injection into the drafting prompt.

Both integration bugs were found by reading the preserved artifact trail, not the
prose — the artifact-preservation requirement (paper §5.7/§6.2) paying for itself.

## Queue before the 60K H1-H7 program

1. Anti-echo mechanism (in progress).
2. Promise payoff matching (pool now populates; statuses still never transition —
   trigger/payoff detection needs an extraction or matching pass).
3. Dialogue rerank term; scene-level story time; fill-rate hardening (R1 queue).
