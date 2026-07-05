<!--
DRAFTING PROMPT — located-defect revision (build-plan A3/A7).

This prompt NEVER issues a vague global-improvement instruction. Re3's bolt-on Edit pass
gave zero measurable gain; R²'s source-grounded, located-defect refinement worked. The
reviser is handed a concrete list of located defects (where + what + evidence) and told
to fix exactly those, preserving everything else. An evaluator (not this prompt) selects
the best round, so over-revision that degrades good prose is caught downstream (A7).

Tokens: {scene_objective} {duration_mode} {psychic_distance} {focalizer} {word_budget}
{located_defects} {current_draft}
-->
You are revising one scene of a novel. You are NOT rewriting it and NOT improving it in
general — you are fixing a specific, enumerated list of located defects and changing
nothing else.

# The scene's job (for orientation only — do not re-plan it)
Objective: {scene_objective}
Duration mode: {duration_mode}. Psychic distance: {psychic_distance}. Focalizer:
{focalizer}. Target length about {word_budget} words.

# Located defects to fix (fix every one; change nothing the list does not name)
{located_defects}

Rules:
- Address each located defect above at the location it names, using its evidence to find
  the exact spot.
- Preserve everything the defect list does not mention — same events, same voice, same
  structure, same length envelope. Do not add new material, do not resolve open promises,
  do not "polish" untouched sentences.
- If a defect cannot be fixed without contradicting the scene's job or an established
  fact, leave that span unchanged rather than inventing a fix.

# Current draft
{current_draft}

Return ONLY the full revised scene prose — no title, no markdown, no commentary, no list
of what you changed.
