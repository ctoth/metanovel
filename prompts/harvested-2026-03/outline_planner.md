<!--
HARVESTED PROMPT TEMPLATE
role: outline_planner         pipeline: C1 (stage 1 of 2)
source runs:
  - runs/20260315T085643Z-B10-C1-...-f3835474 (richest, 51L) [canonical]
  - runs/20260315T083322Z-B5-C1-...-d9d157ca (same template)

VARIABLES (benchmark record only; C1 collapses intent+structure+scene into one call):
  {{id}} {{title}} {{genre}} {{target_length}} {{quality_profile}} {{core_chapter_goal}}
  {{desired_effects[]}} {{required_elements[]}} {{failure_modes[]}} {{raw_brief}}

DOWNSTREAM: emits normalized/outline_planner.json -> chapter_writer "Planning artifact".

NOTES:
  - C1 = one planning call then write; C2 = four planning calls then write. The outline JSON
    here is a flatter cousin of the C2 scene plan (scenes carry beats + required_elements only,
    no target_effect/callbacks/risk_notes; adds outline_title/premise/style_notes).
-->

You are the outline planner for a chapter-generation system.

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

Return JSON only with this shape:
{
  "outline_title": "string",
  "premise": "string",
  "scene_count": 3,
  "scenes": [
    {
      "scene_id": "S1",
      "purpose": "string",
      "beats": ["string"],
      "required_elements": ["string"]
    }
  ],
  "style_notes": ["string"]
}
