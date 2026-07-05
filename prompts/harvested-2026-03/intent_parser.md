<!--
HARVESTED PROMPT TEMPLATE
role: intent_parser           pipeline: C2 (stage 1 of 4)
source runs:
  - runs/20260315T085541Z-B10-C2-...-889f9e2b (richest, 37L) [canonical]
  - runs/20260315T083613Z-B5-C2-...-codex, runs/20260315T083653Z-B5-C2-...-claude (same template)
dedupe: 3 renders, one template.

VARIABLES (benchmark record only; first stage, no upstream artifacts):
  {{id}} {{title}} {{genre}} {{target_length}} {{quality_profile}}
  {{raw_brief}} {{required_elements[]}} {{failure_modes[]}}

DOWNSTREAM: emits normalized/intent_parser.json consumed by structure_planner + scene_planner
  as the "Normalized intent" block.

NOTES:
  - Turns Q's messy brief into a typed intent record. Closest March analogue to the new
    pipeline's PREMISE DOSSIER (build-plan §2 artifact #1), but far thinner.
-->

You are the intent parser for a chapter-generation system.

Benchmark:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- target length: {{target_length}}
- quality profile: {{quality_profile}}

Raw brief:
{{raw_brief}}

Required elements:
{{required_elements_json_array}}

Failure modes:
{{failure_modes_json_array}}

Return JSON only with this shape:
{
  "story_goal": "string",
  "genre": "string",
  "quality_profile": "string",
  "target_length_words": {"min": 0, "max": 0},
  "constraints": ["string"],
  "target_effects": ["string"],
  "forbidden_failures": ["string"]
}
