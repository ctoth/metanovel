# H-program ablation arms (paper §6.1, novella scale)

One shared premise (`experiments/novella-brief-edge-of-charted-space.md`), 15K words,
FULL condition minus one architectural layer per arm. Approximations stated honestly:

| Arm | Hypothesis | Config delta vs FULL | Honest caveats |
|---|---|---|---|
| FULL | baseline | none | — |
| H1-fixed | H1 dynamic vs fixed planning | `dynamic_frontier: false` (frontier planned once for all chapters; gate-failure single-chapter replan retained, as DOC/Re3 also reranked locally) | flag added 2026-07-05 |
| H2-nograph | H2 causal graph vs linear | `use_graph: false` | frontier falls back to landmark-sequence planning |
| H3-nostate | H3 ledger vs none | `use_state: false` | also disables extraction + symbolic checks (retrieval-only comparison arm deferred — no retrieval-only memory built) |
| H5-nodiscourse | H5 fabula/discourse separation | `use_discourse: false` | discourse PLANS off; full fabula-simulation arm not built (H4/H5 partial) |
| H6-norevision | H6 artifact-grounded refinement | `use_critique: false` (craft gate retained) | |

**H4 (character agents vs sheets): NOT RUN** — persistent character-agent simulation
is not built (plan Phase 5); sheets-only IS the current FULL condition. Recorded as
untested, not as a result.

**H7 (hybrid vs holistic eval)** is computed over the completed arms: a single
holistic judge score per manuscript vs the hybrid stack (Layer A/B/C + checks),
compared on how they rank the arms.

Seeds: 1 per arm in this first pass (cost); the paper's protocol wants more seeds
before strong claims — this pass is directional.
