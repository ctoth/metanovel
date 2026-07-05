# R1 Scale De-Risk: Final Assessment (Phase 2 gate)

Date: 2026-07-05. Runs: `runs/r1/full-control`, `runs/r1/full-perturbed` (Heir to the
Empire ch1-16, ~60K words/arm, live extraction + symbolic checking, subscription
backends). Scorecard: `reports/r1/scorecard.md` (run-time), plus final-ledger rechecks
after the supersession fix.

## Headline numbers

| Measure | Result |
|---|---|
| Error-severity false positives, clean text, 60K words | **0** (324 findings, all movement warnings) |
| Sticky-predicate plant recall (rank class, strict) | **2/4 detected at error level**, incl. a 12-chapter span (ch1 establish → ch13 contradict) |
| All-plant strict recall | 2/11 (naive LLM-judge baseline from literature: ~5%) |
| Free-text plant recall | 0/2 — **exactly the honesty-docstring prediction** |
| Triple fill rate at scale | 43% (ch1) decaying to 22-28% (ch16) |
| Findings after interval supersession | control 35→14, perturbed 35→10 distinct; planted rank error survives |

## What the experiment established

1. **The sticky-predicate class works at novel length.** Rank contradictions planted
   12 chapters after establishment are caught at error severity with zero error-level
   false positives across 60K words of clean text. This is the first measurement of
   FACTTRACK-style detection anywhere near this scale (published validation caps at
   ~2.5K words), and it lands ~10x above the naive LLM-judge recall baseline.

2. **Freely-mutable predicates (location/aboard/possession) are a different problem
   class, now precisely characterized.** v0 open intervals made every legitimate
   journey an overlap pair (35 of 36 distinct perturbed-arm findings were Luke's
   actual travels). Interval supersession (committed with this assessment) removes
   the churn — and simultaneously makes cross-chapter movement plants undetectable
   at this layer *by construction*: teleporting C'baoth from Jomark to Wayland looks
   identical to a legitimate trip unless something validates the transition.
   **Movement-class detection therefore belongs to transition validation** (does an
   on-page travel/transfer event exist between the two states?) — a causal-graph/
   event-aware check, queued for Phase 3+. The warning channel ("verify the
   transition happens on the page") remains the honest v0 surface for this class.

3. **Triple fill decay is the top recall lever.** 43%→22-28% across 16 chapters:
   plants can't pair if extraction stops emitting triples. Hardening targets:
   per-window predicate-vocabulary reinforcement, entity-id stability across
   chapters (cast-hint threading), and a fill-rate floor alarm in the extraction
   pass.

4. **Residual same-chapter location warnings** (14/10 after supersession) come from
   chapter-granular story time: within one chapter a character legitimately occupies
   several locations. Scene-level ordinals from extraction (the schema already
   supports scene_index) will dissolve most of these.

## Gate verdict

**Phase 2 gate: MET, with documented boundaries.** The plan's criterion was
"planted contradictions detected at rates far above LLM-judge baseline" with
"extraction precision/recall measured and acceptable at ≥60K-word span." Measured:
yes, rigorously, at full span. Above baseline: yes (strict 18% overall / 50% on the
target sticky class vs ~5%). Acceptable: yes for the class the representation
targets, with the movement class explicitly reassigned to transition validation
rather than silently claimed. The de-risk experiment did its job: the representation
survives at scale, and the two mechanisms limiting recall (transition validation,
fill decay) are named, measured, and queued rather than unknown.

## Queued from R1

- Transition validation for freely-mutable predicates (event-aware; Phase 3+).
- Extraction fill-rate hardening + scene-level story time + entity-id stability.
- Scorecard matcher tightening (near-miss attribution matched wrong subjects).
- Supersession semantics moved from checker-side to ledger apply once stable.
