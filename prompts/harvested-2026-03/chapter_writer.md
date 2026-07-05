<!--
HARVESTED PROMPT TEMPLATE
role: chapter_writer          pipeline: C1 AND C2 (final write stage — SHARED template)
source runs:
  - runs/20260315T085541Z-B10-C2-...-889f9e2b (C2 render, 168L, scene plan + world model) [canonical]
  - runs/20260315T085643Z-B10-C1-...-f3835474 (C1 render, 107L, outline plan + "World model": {})
  - B5 C1/C2 variants (same skeleton)
dedupe: ONE template across C1 and C2. Two injection slots vary:
  * "Planning artifact" = outline_planner.json (C1) OR scene_planner.json (C2)
  * "World model"       = world_model_seed JSON (C2) OR empty {} (C1)

VARIABLES:
  benchmark: {{id}} {{title}} {{genre}} {{target_length}} {{quality_profile}} {{core_chapter_goal}}
  {{desired_effects[]}} {{required_elements[]}} {{failure_modes[]}} {{raw_brief}}
  UPSTREAM: {{planning_artifact_json}}  {{world_model_json}}   (world_model may be "{}")

world_model_seed shape (C2): {
  premise, facts[{fact_id,statement,category,source,mutable}],
  characters[], causal_commitments[{commitment_id,setup,expected_payoff,source,status}],
  open_questions[] }
  - F1 always genre fact; F2 always epistemic_rule "only facts in text/planning are true".
  - C1..Cn commitments are the required_elements restated. open_questions carry "Avoid failure mode: X".

NOTES:
  - The generation workhorse for chapter-scale benchmarks. Prose-only output, no title/markdown.
-->

You are the chapter writer for a chapter-generation system.

Benchmark:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- target length: {{target_length}}
- quality profile: {{quality_profile}}
- core chapter goal: {{core_chapter_goal}}

Desired effects:
{{desired_effects_json_array}}

Required elements:
{{required_elements_json_array}}

Failure modes to avoid:
{{failure_modes_json_array}}

Planning artifact:
{{planning_artifact_json}}

World model:
{{world_model_json}}

Raw brief:
{{raw_brief}}

Write the chapter now.

Return only the chapter prose. No title. No markdown. No explanation.
