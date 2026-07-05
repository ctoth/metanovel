# Artifact → Propstore IR Projection Sketches

Required by plans/build-plan-2026-07-04.md §2 (propstore compatibility rule): every
artifact schema documents how it would project into propstore's reasoner-facing IR
(proposition / assertion / relation / rule) so the quire/propstore family-contract
work (notes-propstore-quire-family-contracts-2026-05-10.md) can adopt these later.
**No schema requires propstore**; these sketches are one-way design notes.

Conventions: `P(x)` = proposition, `A(src, ctx, P)` = assertion by a source in a
context, `R(kind, a, b)` = relation, story-time contexts are `ctx_t(<StoryTime>)`,
per-character epistemic contexts are `ctx_believes(<chr>, t)`.

| Artifact | Projection |
|---|---|
| **PremiseDossier** | Constraints/domain rules → strict rules; thematic questions → propositions asserted by `src_author` in `ctx_premise`. QualityProfile.forbidden_failure_modes → blocking-defeater rules over generation-step assertions. |
| **ActLandmark / TrajectoryConstraint** | Each obligation → a deontic proposition `must(P)` asserted in `ctx_plan`; `sometime_before(a,b)` → `R(temporal_before, P_a, P_b)` as a rule the reconcile pass checks; closure conditions → `at_end` rules. |
| **CausalEvent** | → proposition `occurs(evt, t)` + assertion by `src_planner`; kernel/satellite → weight metadata on the assertion (not a separate proposition). |
| **CausalEdge** | → `R(cause_kind, occurs(a), occurs(b))` with `counterfactual_necessity` mapping to strict vs defeasible rule strength (propstore/world SCM edge). |
| **PlotUnitLabel** | → named subgraph annotation: `R(instantiates, {evt…}, plot_unit_kind)` — a structural relation, no truth content. |
| **IntentionalityFrame** | → `A(src_planner, ctx_t, intends(chr, goal))` + `R(motivates, occurs(motivating_event), intends(...))`; status failed/abandoned → assertion status transitions (never deletion — mirrors non-commitment discipline). |
| **ChapterFrontier / ChapterPlan** | Obligations → deontic propositions scoped to `ctx_chapter(n)`; realized/contradicted resolution happens at reconcile (plan-realization rate = fraction of obligations with supporting assertions from `src_manuscript`). |
| **EntityRecord** | Entity → concept registration; typed attributes → parameter-claims in `ctx_t`; `item_state` transitions → assertions with validity intervals; monotonicity (active→lost/destroyed) → strict rule whose violation is a CONFLICT. |
| **AtomicFact** | The direct analogue of a propstore claim: statement → proposition; pre/post + validity interval → `ist(ctx_t_interval, P)` McCarthy qualification; contradiction check = interval-overlap conflict detection (FACTTRACK semantics ≈ propstore conflict classes). |
| **CharacterKnowledge / PrivateBelief** | → assertions in `ctx_believes(chr, t)`; `truth_status=false` beliefs are assertions whose embedding context differs from `ctx_fabula` — exactly McCarthy lifting; dramatic irony = reader-context assertion without character-context assertion. |
| **CharacterAffect** | → parameter-claims (valence score) per `ctx_believes(chr, t)`; goals/fears → `intends/fears` propositions. |
| **SalienceIndex** | → derived parameter-claims (5 scores) attached to `occurs(evt)`; retrieval prior, not asserted truth — projects as computed worldline targets rather than source assertions. |
| **ActiveThreat** | → `R(threatens, occurs/intends(antagonist…), intends(chr, goal))` — CPOCL threatened-link as a first-class relation; resolution retires the relation, never deletes it. |
| **Promise (F-T-P)** | Latent proposition → proposition asserted with status `open` by `src_author` in `ctx_promise`; trigger → defeasible rule `triggered(prm) :- <condition assertions>`; payoff → `R(pays_off, occurs(evt), P_latent)`; premature/missing payoff = rule violations detectable at reconcile. |
| **LayeredCanon** | Layers → context hierarchy with precedence lifting rules (fictional_actual ≻ source_canon ≻ genre_default ≻ actual_default = minimal-departure order); `ContradictionFlag(intentional)` → blocking defeater that suppresses the conflict-repair rule for that pair. |
| **PlanForNarrating** | Discourse-layer metadata, not world truth: projects as artifacts referenced by provenance, plus checkable conformance rules (e.g., internal focalization ⇒ every narrated P must be in `ctx_believes(focalizer)` — the leak check). |
| **TensionCurve** | Measured points → computed parameter series (worldline-trace-like), advisory; never asserted as truth. |
| **StyleBible / ClaimEvidencePair** | Claims about voice → assertions by `src_style_analyst` with `evidence` as provenance quote_fragment; feature cards → parameter-claims with target ranges (critics evaluate drafts against them). |
| **ScenePacket** | Obligations/citations are references to already-projected propositions; the packet itself is provenance (which facts were injected into which generation step) — semiring-provenance friendly. |
| **Critique / RevisionPair / CandidateSet** | Process provenance, not world content: project as PROV-O-style derivation records linking draft artifacts; critiques → assertions about defects with span provenance, retired (not deleted) when a revision addresses them. |

## Known impedance mismatches (carried from the 2026-05-09 adversarial review)

1. Retcon/unreliable narration needs assertion-status supersession in master, which
   propstore's monotonic promote lacks — the `ContradictionFlag(intentional)` +
   context-layer design here is the workaround that avoids requiring it in v0.
2. Character evolution: one concept per character + time-qualified contexts (not
   per-chapter concept versions) — chosen to avoid namespace explosion.
3. Story-time is ordinal (`StoryTime`), not propstore worldline time; a lifting
   convention is needed if worldline traces ever consume these.
