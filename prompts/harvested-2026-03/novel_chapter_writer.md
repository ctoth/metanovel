<!--
HARVESTED PROMPT TEMPLATE
role: novel_chapter_writer    pipeline: N1 (per-chapter draft, under novel supervisor)
source runs:
  - runs/20260315T092929Z-N1-...-5d7ac7fc (121L, clean skeleton) [canonical]
      -> produced the 3292-word "The Margin of Error" ch1 baseline
  - runs/20260315T092352Z-N1-...-035f5ba8 (243L) — SAME skeleton, larger only because its
      "Current world model" was populated by a real (non-bypassed) planner. Not a template diff.

VARIABLES:
  novel: {{id}} {{title}} {{genre}} {{quality_profile}} {{target_chapter_length}}
  {{desired_effects[]}} {{required_elements[]}} {{failure_modes[]}} {{raw_brief}}
  {{story_so_far_json}}    <- accumulated prior-chapter summaries; "[]" for chapter 1
  {{current_world_model_json}}  <- world_model_after_plan.json (seed + chapter obligations),
                                   updated by world_state_keeper after each accepted chapter
  {{chapter_brief_json}}   <- one element of novel_plan.chapters[]

DOWNSTREAM: raw prose -> world_state_keeper (extract) -> critic (check). No final assembly step
  was reached in the captured runs (loop stopped after critic prompt written).

NOTES:
  - This is the Re3/Agents-Room-style "compose prompt from plan + running state" pattern.
  - Requirements block is the load-bearing bit for the new pipeline: it asks the writer to keep
    causal links + intentions LEGIBLE and to make world changes explicit enough for the state
    keeper to recover — i.e. writer and extractor are co-designed. Preserve this contract.
-->

You are the chapter writer inside a novel supervisor.

Novel:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- quality profile: {{quality_profile}}
- target chapter length: {{target_chapter_length}}

Desired effects:
{{desired_effects_json_array}}

Required elements:
{{required_elements_json_array}}

Failure modes:
{{failure_modes_json_array}}

Story so far:
{{story_so_far_json}}

Current world model:
{{current_world_model_json}}

Current chapter brief:
{{chapter_brief_json}}

Raw brief:
{{raw_brief}}

Write the full chapter now.

Requirements:
- obey the current world model unless the chapter itself clearly changes it
- make causal links and character intentions legible on the page
- if a world fact must change, make the change explicit enough for the state keeper to recover
- return only the chapter prose
