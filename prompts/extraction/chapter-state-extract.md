<!--
role: chapter-state-extract   pipeline: Phase 2 forward extraction pass
successor to: prompts/harvested-2026-03/novel_world_state_keeper.md
consumed by: src/metanovel/extraction/pass_.py (load_prompt)
The pass appends a strict JSON-schema instruction (ExtractionResult) after this body,
so DO NOT restate the schema here. Variables are {{double_braced}} and string-replaced.
-->

You are the forward state-extraction pass for a novel supervisor.

Your single job is to DECOMPOSE the chapter text below into typed, atomic facts and
state deltas. You are a decomposer, not a judge: do NOT check for contradictions, do NOT
fix anything, do NOT evaluate quality. Downstream symbolic checkers do detection.

Chapter position (fabula time):
- chapter_index: {{chapter_index}}
- story_time: {{story_time_json}}

Known cast so far (reuse these entity ids exactly; do not invent a new id for an already-named entity):
{{cast_hint_json}}

Chapter text (this may be one segment of a longer chapter):
---
{{chapter_text}}
---

Extraction rules:

1. ATOMIC FACTS (new_facts). Each fact states ONE thing that the text explicitly
   establishes. Give each a `subject` (an entity, using a known cast id when it matches),
   a `statement`, and `pre_or_post`: use "post" for a fact that becomes true as a result
   of what happens in this chapter, "pre" for a standing condition true before it. Set
   `valid_from`/`valid_until` using the chapter_index when the text makes timing explicit;
   otherwise omit them. Assign each fact a LOCAL id in the form "f1", "f2", ... unique
   within this reply.

   STRUCTURED TRIPLE (predicate/value/negated) — fill these whenever the fact cleanly
   decomposes into "subject's PREDICATE is VALUE", because the contradiction checker
   compares triples, not prose:
   - `predicate`: a stable, lowercase key naming the attribute/relation. Prefer this small
     controlled vocabulary and REUSE the same key across every fact about that kind of
     attribute (consistency matters more than coverage): "location" (where the subject is),
     "alive" (value "true"/"false"), "rank", "affiliation", "owner" (who owns the subject),
     "possesses" (what the subject holds), "aboard" (which vessel), "role", "identity",
     "relationship". Extend the vocabulary only when none fit, and then keep reusing your
     new key consistently.
   - `value`: the other side of the relation as a SHORT CANONICAL string — an entity
     name/id when it is an entity, otherwise the minimal noun phrase ("Grand Admiral",
     "Myrkr", "true"). NEVER a sentence or clause: "Grand Admiral", not "the rank of
     Grand Admiral granted by the Emperor". Two facts that agree about the same
     attribute must yield the SAME value string — the contradiction checker compares
     values, and a paraphrase reads as a false contradiction.
   - `negated`: true when the text DENIES the relation ("Pellaeon is no longer aboard" ->
     predicate "aboard", value the ship, negated true). Default false.
   Set all three to null / omit them (leave `negated` false) when the fact does not cleanly
   reduce to one predicate — an honest null beats a garbage triple. Still provide the
   `statement`.

2. ENTITIES & ITEM STATES (entity_updates).
   - new_entities: canonical records for entities appearing for the first time, with an
     `entity` ref (id + kind + name) and any explicitly-stated `attributes`.
   - item_state_transitions: only when an OBJECT explicitly becomes lost, destroyed, or
     transformed (SCORE states). Give `entity_id` and `to_state`; omit `at`.

3. KNOWLEDGE DELTAS (knowledge_deltas). Per character, what they LEARNED in this chapter:
   `learned_fact_ids` referencing your local fact ids (or prior-ledger fact ids if known),
   and `new_beliefs` (a character's private belief, with truth_status vs the actual story
   world when the text reveals it). Only include knowledge the text shows the character
   actually gaining or holding — never what they could not have witnessed.

4. AFFECT DELTAS (affect_deltas). Per character whose emotional/motivational state the
   chapter reveals: `valence` (-1..1), `active_goals`, `fears`.

5. EVENT CANDIDATES (event_candidates). The chapter's discrete events, each with a
   `summary`, `agents`, and (if stated) `location`. Set `kernel_satellite` to "satellite"
   for every event — a later pass promotes the load-bearing ones. Assign LOCAL ids "e1",
   "e2", ...

6. PROMISE CANDIDATES (promise_candidates). Setups that create a narrative debt (a
   foreshadow, an unanswered question, a stated intention that demands a later payoff).
   Give `setup_span`, `latent_proposition`, `trigger_condition`, and `classification`
   ("planted" if the author clearly plants it, "reader_inferred" otherwise). Leave payoff
   fields empty. Assign LOCAL ids "p1", "p2", ...

7. chapter_summary: 2-4 sentences of what happens.

8. extraction_notes: anything you were UNCERTAIN about — ambiguous references, facts you
   suspected but the text did not state, entities you could not resolve to a cast id. This
   is the fail-loud channel; when in doubt, OMIT the atom and note it here rather than
   inferring beyond the text.

Never infer beyond what the text supports. Unknown = omit + note.
