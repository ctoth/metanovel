# STATE.md

**Checkpoint**: 3
**Paper**: `paper/metanovel.md` now contains full prose Sections 1-6. Checkpoint 1 remains complete. Checkpoint 2 is now complete: Section 5 specifies a research-grounded architecture in implementation-grade prose, including symbolic narrative control, dynamic chapter planning, causal graphs, plot units, intentionality frames, explicit world-state tracking, character simulation, discourse planning, and artifact-grounded revision, with each major component motivated by `papers/`. Checkpoint 3 is now complete: Section 6 defines baselines, preserved artifacts, metrics, and falsification criteria mapped back to H1-H7, including continuity, creativity, psychological depth, and prose-craft evaluation.
**Implementation**: Not started (prior `src/metanovel` orchestrator is archived reference only — see build plan §0).
**Runs**: 21 legacy runs from 2026-03-15 (baselines for Phase 1 scoring).
**Build plan (2026-07-04)**: `plans/build-plan-2026-07-04.md` now governs implementation
order. It was synthesized from the full 185-paper corpus via six cluster reports in
`reports/build-synthesis/01-06` (failure modes, architectures, memory/world-state,
evaluation, theory representations, prose craft). Key inversions vs. the previous
instruction: (1) evaluation harness + craft critics are built FIRST (Phase 1), calibrated
on the Thrawn corpus; (2) state spine + a scale de-risk experiment (planted-error recall
at full-novel length) come second (Phase 2); (3) the generation loop comes third (Phase
3, chapter-scale under novel scaffold, C0-C4 ablations); (4) novel scale + the paper's
H1-H7 program is Phase 4. Twelve design axioms (plan §1) bind implementation to the
failure-mode evidence; the "uniform salience" counter-design is plan §5. Substrate:
Python + direct provider APIs + typed artifacts on disk — no CLI-subprocess adapters.
**Next session should**: Execute Phase 0 of the build plan — write the artifact schemas
(plan §2) as typed documents with fixtures, harvest prompt templates and the
world_state_keeper JSON shape from `runs/`, and commit as you go. Then Phase 1 (eval
harness). Do not write pipeline code before the Phase 1 gate passes.
