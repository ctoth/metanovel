<!--
HARVESTED PROMPT TEMPLATE
role: structure_planner       pipeline: C2 (stage 2 of 4)
source runs:
  - runs/20260315T085541Z-B10-C2-...-889f9e2b (richest, 52L) [canonical]
  - runs/20260315T083613Z / 083653Z B5-C2 variants (same template)

VARIABLES:
  benchmark: {{id}} {{title}} {{genre}} {{target_length}} {{core_chapter_goal}}
  UPSTREAM INJECTION: {{intent_json}}  <- verbatim normalized/intent_parser.json under "Normalized intent:"

DOWNSTREAM: emits normalized/structure_planner.json consumed by scene_planner as "Structure plan".

NOTES:
  - Chapter-level arc, not book-level. chapter_arc default ["setup","complication","turn","aftermath"].
  - Closest March analogue to new pipeline ACT LANDMARKS (§2 #2) but single-chapter and non-declarative
    (no sometime/at-end obligations, no word budgets per zone).
-->

You are the structure planner for a chapter-generation system.

Benchmark metadata:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- core chapter goal: {{core_chapter_goal}}

Normalized intent:
{{intent_json}}

Return JSON only with this shape:
{
  "structure_model": "string",
  "chapter_arc": ["setup", "complication", "turn", "aftermath"],
  "pacing_notes": ["string"],
  "turning_point": "string",
  "closure_mode": "string"
}
