<!--
HARVESTED PROMPT TEMPLATE
role: oneshot_writer          pipeline: C0 (single-call baseline)
source runs:
  - runs/20260315T085712Z-B10-C0-oneshot_writer-claude-83ce5c54 (richest, 37L)
  - runs/20260315T083038Z-B5-C0-oneshot_writer-claude-4f4f47db  (2939-word LitRPG baseline output)
  - runs/20260315T082723Z-B5-C0-oneshot_writer-codex (+ gemini variant) — same template
dedupe: all C0 runs share ONE template; only the benchmark block differs. B10 kept as canonical.

VARIABLES (all from the benchmark record; no upstream-artifact injection — C0 has no upstream):
  {{id}} {{title}} {{genre}} {{target_length}} {{quality_profile}} {{core_chapter_goal}}
  {{desired_effects[]}} {{required_elements[]}} {{failure_modes[]}} {{raw_brief}}

NOTES:
  - Pure benchmark->prose. No planning, no state. The C0 control arm of the experiment matrix.
  - Footer forbids title/markdown/commentary; output is graded raw.
-->

Write a single chapter that satisfies the benchmark brief below.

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

Raw brief:
{{raw_brief}}

Return only the chapter prose. No title. No markdown. No commentary.
