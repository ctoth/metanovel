<!--
HARVESTED PROMPT TEMPLATE
role: scene_planner           pipeline: C2 (stage 3 of 4)
source runs:
  - runs/20260315T085541Z-B10-C2-...-889f9e2b (richest, 95L) [canonical]
  - runs/20260315T083613Z / 083653Z B5-C2 variants (same template)

VARIABLES:
  benchmark: {{id}} {{title}} {{genre}} {{target_length}}
  UPSTREAM: {{intent_json}} ("Normalized intent"), {{structure_json}} ("Structure plan")
  {{required_elements[]}} {{failure_modes[]}}

DOWNSTREAM: emits normalized/scene_planner.json -> chapter_writer "Planning artifact".

NOTES:
  - Per-scene packet has purpose/target_effect/beats/callbacks/risk_notes. This is the March
    ancestor of the new pipeline SCENE PACKETS (§2 #11), but with no causal-graph obligations,
    no state citations, no discourse parameters.
-->

You are the scene planner for a chapter-generation system.

Benchmark metadata:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- target length: {{target_length}}

Normalized intent:
{{intent_json}}

Structure plan:
{{structure_json}}

Required elements:
{{required_elements_json_array}}

Failure modes:
{{failure_modes_json_array}}

Return JSON only with this shape:
{
  "scene_count": 3,
  "scenes": [
    {
      "scene_id": "S1",
      "purpose": "string",
      "target_effect": "string",
      "beats": ["string"],
      "callbacks": ["string"],
      "risk_notes": ["string"]
    }
  ]
}
