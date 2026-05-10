# Propstore, Quire, And Novel Families

Date: 2026-05-10

Status: working architecture note after local inspection plus Claude adversarial review. I inspected local code and existing notes. I did not reread scientific papers from page images for this note.

## Current Position

The target is not "research-papers-plugin renamed for novels." The research paper plugin is a successful family-specific workflow over propstore, but it also exposes where propstore is too paper-shaped:

- `propstore/core/source_types.py` only has `SourceKind.ACADEMIC_PAPER`.
- `source_paper` appears throughout propstore, including sidecar schema and rule/predicate paths.
- `propstore/sidecar/schema.py` creates `claim_core` with `source_paper TEXT NOT NULL`.
- `propstore/families/registry.py` has a static `PropstoreFamily` enum and static semantic-family helpers.
- `research-papers-plugin` uses `pks source propose-*` commands as the real validation boundary.

For novels, `scripts/dump_document_sections.py` is a raw surface loader. It dumps document sections to markdown with source spans and manifests. That is useful as ingestion substrate, but it does not know scene boundaries, POV, story time, narrator reliability, character belief state, canon status, foreshadowing, payoff, retcon, motif, theme, or causal structure.

The new system needs forward pass, backward pass, and reconcile pass:

- Forward pass extracts local narrative commitments from each scene/chapter in discourse order.
- Backward pass reinterprets earlier surface after later revelations, payoff, retcon, or canon expansion.
- Reconcile pass constructs the best canonical ledger across narrator claims, character beliefs, implied-author truth, story time, discourse time, and cross-work canon.

That requires family-defined artifacts and projections, not a single hardcoded claim vocabulary.

## Atom Stack

Claim is not the deepest primitive. The useful atom stack is:

- Quire artifact: stored typed object with identity, placement, version, references, and contract metadata.
- Domain atom: family-specific object such as scene, event, utterance, belief-state, motif occurrence, causal edge, paper finding, theorem, parameter, or experimental limitation.
- Proposition: normalized logical content that reasoners can consume.
- Assertion: a source/context/agent/narrator/work asserts, implies, denies, or withholds a proposition under provenance and conditions.
- Relation: support, rebut, undercut, supersede, cause, temporal-before, same-event-as, foreshadow, payoff, retcon, lift, quote-of, derived-from.
- Rule: strict, defeasible, blocking/proper defeater, context-lifting, canon-policy, or projection rule.
- Projection trace: explanation that maps domain artifacts into propositions, assertions, relations, rules, and reasoner inputs.

The term `commitment` is probably the wrong production name. Claude found that propstore's existing grounding code repeatedly uses Garcia-Simari "non-commitment" language. Reusing `commitment_core` would create a name collision with that formal discipline and with git-style commit functions. Use `assertion_core` or `decision_core` if a package name is needed. In prose, "commitment" remains a useful concept, but production names should not fight existing citations.

## Target Boundary

Quire should own ontology-neutral family machinery:

- Versioned contract manifest machinery.
- Artifact family definition, placement, references, identity policy, and contract validation.
- A new dynamic family runtime, if we build one. This is new quire infrastructure, not something that already exists.
- Federation handshake for supported family contracts, unsupported family preservation, contract version compatibility, and migrations.

Quire should not own propstore ontology. No `claim`, `stance`, `proposition`, `worldline`, `belief`, or `canon` vocabulary belongs in quire itself.

Propstore should own the knowledge/reasoning projection layer:

- Source branches, proposal lifecycle, promotion/adjudication policy, and quarantine.
- Assertions/propositions/relations/rules as reasoner-facing IR.
- Contexts and McCarthy lifting.
- Subjective logic opinion algebra.
- Source trust, provenance, semiring provenance, and PROV-O style export.
- DeLP grounding and ASPIC/Dung/probabilistic argumentation projections.
- AGM/revision bridge to `belief-set`.
- Causal world model: SCM, ATMS, intervention, actual cause.
- Worldline materialization and traces as propstore reasoning artifacts.
- SQLite sidecar as compiled query model.
- CLI/app surfaces, unless we deliberately update every caller across controlled repositories.

Argumentation should remain the formal argumentation kernel. Belief-set should remain the finite propositional AGM/Spohn/IC kernel. Propstore should call them; they should not learn propstore or quire vocabulary.

## Family Contracts

Yes, the contract itself should be versioned. The important distinction is:

- Quire owns the generic contract format and loader.
- Each KB or plugin owns the family contracts it installs.
- Propstore owns propstore family contracts.
- Novel-plugin owns narrative family contracts.
- Research-papers-plugin can become a scientific-paper family pack instead of a one-off workflow.

A family contract needs, at minimum:

- `name`, `version`, `kind`, and `owner`.
- Storage schema and document codec.
- Identity policy and stable logical IDs.
- Placement policy.
- Reference declarations.
- Projection declarations into propstore IR.
- Commands the family contributes, expressed as data plus named implementation hooks.
- Migration declarations.
- Capability flags for federation.

Do not put arbitrary executable code in KB-authored contracts. Contracts should name trusted hook IDs supplied by installed plugin packages. A federated peer may store unknown family artifacts losslessly without executing unknown code.

This suggests a small hardcoded boot layer:

- `family_contract` meta-schema.
- `contract_migration` meta-schema.
- loader/validator.
- resolver from contract hooks to installed plugin code.

Everything above that should be family-defined.

## Novel Families

The novel plugin should not start with "claim families." It should define narrative families that project into propstore assertions and relations:

- `work`: novel, series, trilogy, adaptation, edition, canon scope.
- `document_section`: raw section/chapter exported by `dump_document_sections.py`.
- `scene`: discourse span plus inferred/declared scene boundary.
- `event`: story-world occurrence with story time, discourse span, agents, patients, location, pre/post state.
- `utterance`: speaker, addressee, quote/paraphrase, speech act, reliability.
- `belief_state`: character/narrator/implied-author belief at time/frame.
- `entity_state`: character/place/object/faction attributes at a frame.
- `causal_edge`: enables, prevents, motivates, explains, reveals.
- `foreshadowing`: setup surface, latent proposition, payoff target, confidence, whether it is authorial or reader-inferred.
- `payoff`: realization, confirmation, subversion, reversal.
- `retcon`: later artifact revises canonical status or interpretation of earlier assertion.
- `motif` / `theme`: repeated surface pattern and abstraction.
- `canon_policy`: original trilogy vs sequel, adaptation, unreliable narrator, apocrypha, edition precedence.

These are not all propstore primitives. They are family artifacts with projections into propstore propositions/assertions/relations/rules when reasoning needs them.

Foreshadowing cannot be known from a single isolated chapter. It is a cross-pass judgment:

- Forward pass records suspicious setup candidates and local reader-state expectations.
- Backward pass records payoffs and later revelations.
- Reconcile links setup to payoff, classifies coincidence vs planted setup, and assigns confidence.

Any plugin command that claims to extract foreshadowing from one section without whole-work context should be labeled as candidate extraction only.

## What Shrinks

Propstore's surface can shrink by removing hardcoded storage and authoring boilerplate, not by deleting formal capability.

Likely shrink candidates:

- Static semantic-family lookup helpers in `propstore/families/registry.py`.
- Hardcoded paper-only source identity: `SourceKind.ACADEMIC_PAPER`, `source_paper_slug`, and `source_paper` fields.
- Static source-side placements such as `predicates/{source_paper}/...` and `rules/{source_paper}/...`.
- Repeated proposal-family boilerplate for predicates, rules, stances, justifications.
- CLI registration tables that can be derived from installed family contracts.
- Repeated contract manifest boilerplate that quire already mostly models.
- Document-family binding/accessor boilerplate when it is purely mechanical.

Do not shrink away:

- Opinion algebra.
- Context lifting.
- Grounding and non-commitment discipline.
- Argumentation projections.
- Belief revision bridge.
- SCM/ATMS/intervention/actual-cause machinery.
- Worldline traces.
- Semiring provenance.
- Source lifecycle and promotion policy.
- Sidecar compilation.
- Conflict detection.

Shrinking propstore means making these capabilities less paper-shaped and less manually registered, not moving them into quire or losing them.

## Claim Families

There can be propstore claim/assertion families, but propstore should not work over claim families as the deepest abstraction.

The production center should be reasoner-facing IR:

- `proposition_core` or equivalent for normalized logical content.
- `assertion_core` for who asserts/denies/implies what, in which context, with provenance and status.
- `relation_core` for inter-assertion and inter-proposition relations.
- `rule_core` for predicates, rules, defeaters, and lifting rules.
- existing provenance/worldline surfaces for trace, unless an ADR proves a single trace package should absorb them.

`claim_core` exists as a sidecar table name and as a claim-centered family/compilation surface, not as one clean module. Deleting it is not one deletion. It is a refactor that must redistribute sidecar schema, claim documents, claim passes, active claim types, graph/references, app/CLI code, tests, and research-papers plugin callers.

Target state: family artifacts project into propositions/assertions/relations/rules. Scientific paper claims are one family pack. Novel narrative artifacts are another family pack. Propstore reasons over the projection IR.

## Quire Federation

Federated quire makes versioned family contracts mandatory:

- Peers exchange contract IDs and versions before resolving artifacts.
- Unknown contracts are stored and referenced, not executed.
- Known compatible contracts can be loaded and indexed.
- Incompatible contracts require an explicit migration artifact or remain opaque.
- Command registration is local to installed trusted plugin code, not remote KB data.

This lets one KB define narrative families and another define paper families without forcing quire to know either domain.

## TDD And Hypothesis Work

Tests should be written before production refactors wherever possible. Use Hypothesis for generated artifacts, refs, contracts, and projection invariants.

Family contract tests:

- Contract round-trip is stable through parse/render.
- Identity stays stable under field ordering and irrelevant metadata changes.
- Version compatibility is explicit and monotonic.
- Placement never escapes the repository root.
- Placement collisions are detected or resolved by declared policy.
- Foreign references either resolve or produce structured diagnostics.
- Unknown federated contracts are preserved without execution.
- Dynamic command registry only exposes commands from installed trusted hooks.

Propstore preservation tests:

- Existing paper fixtures project to the same propositions/assertions/relations/rules before and after each slice.
- Sidecar rebuild is deterministic for fixed input.
- Source branch lifecycle round-trips source proposals, finalize, promote, and quarantine.
- Context lifting decisions remain stable on fixtures.
- Opinion fusion outputs are preserved.
- Grounding preserves the non-commitment cases it currently refuses to classify.
- SCM/ATMS/intervention/actual-cause tests stay green.
- Semiring provenance and worldline traces stay queryable.

Novel-plugin tests:

- Dumped document sections retain source spans and stable IDs.
- Scene segmentation never overlaps spans and covers declared section text under a chosen policy.
- Forward extraction is idempotent on the same markdown input.
- Backward pass can attach later payoff to earlier setup without mutating raw artifacts.
- Reconcile can represent narrator falsehood without deleting the narrator assertion.
- Canon policy can prefer original trilogy over later continuation, or vice versa, by data not code.
- Foreshadowing classification requires whole-work evidence; single-section extraction only emits candidates.

Cross-repo tests:

- Research-papers plugin still ingests a paper family through the new family contract path.
- Novel plugin ingests document sections through the same contract runtime.
- Propstore has no paper-only `source_paper` requirement in generic IR.
- Quire import surface remains ontology-neutral.
- Argumentation and belief-set import without propstore or quire domain vocabulary.

## Deletion-First Work Slices

Slice 1: write the family-contract ADR and schema tests in quire.

- Define ontology-neutral dynamic contract scope.
- Prove quire does not import propstore vocabulary.
- Add tests for contract parse/render, version compatibility, placement safety, references, and unknown-contract preservation.

Slice 2: remove static semantic-family helper dependency inside propstore.

- Delete production use of `semantic_families`, `semantic_family_by_name`, `semantic_family_by_root`, `semantic_family_for_path`, and `semantic_import_families`.
- Replace call sites with registry queries that can later be backed by dynamic contracts.
- Keep propstore family definitions in propstore.

Slice 3: generalize source identity by deleting paper-only source assumptions.

- Replace generic `source_paper` fields with `source_id` / `source_ref` / `source_artifact` naming chosen in an ADR.
- Remove paper-only paths from generic predicate/rule proposal placement.
- Update research-papers plugin as a paper family caller, not as a privileged source kind.

Slice 4: split claim-centered sidecar and compilation into projection IR.

- Delete or replace `claim_core` sidecar as the generic table.
- Introduce proposition/assertion/relation/rule tables or documents.
- Update every caller rather than adding a compatibility view unless an external uncontrolled consumer is identified.
- Keep scientific paper claims as a family pack projecting into the generic IR.

Slice 5: build novel-plugin against family contracts.

- Scaffold narrative families.
- Use `dump_document_sections.py` output as raw `document_section` artifacts.
- Add forward/backward/reconcile skills or commands.
- Project narrative artifacts into propstore IR.
- Preserve raw markdown and projection traces so later passes can reinterpret without rewriting source.

## Open Decisions

- Production name: `assertion_core` vs `decision_core` vs keeping existing package names.
- Whether `rule_core` should consolidate scattered rule/predicate/proposal code first.
- Whether source promotion remains propstore-owned for all families or becomes a generic family lifecycle primitive with propstore policy hooks.
- How much command registration belongs in quire runtime versus plugin manager.
- Whether worldline/provenance/projection trace should be unified, or whether unification would erase useful distinctions.
- How canon policy composes across federated KBs.
- How to sign or trust migrations and hook providers.

## Bottom Line

The architecture should push hard toward versioned family contracts, but not by moving propstore's ontology into quire. Quire becomes the neutral artifact/family/federation substrate. Propstore becomes smaller at the boilerplate and hardcoded-family layer while preserving its real value: source discipline, provenance, contexts, assertions, argumentation projection, belief revision, causal reasoning, worldlines, sidecar query models, and conflict detection.

The novel plugin is the pressure test. If a family-defined scene/event/belief/canon/foreshadowing system can project into propstore without adding novel-specific enums to propstore, the abstraction is working.
