<!--
HARVESTED PROMPT TEMPLATE
role: novel_planner           pipeline: N1 (book-level plan, stage 1)
source runs:
  - runs/20260315T092352Z-N1-...-035f5ba8 (222L) [canonical]
  - runs/20260315T091805Z (codex), 092116Z (claude) — byte-identical template
CAVEAT: in several N1 runs this role TIMED OUT (codex 300s, claude 240s -> role_failed) and the
  orchestrator fell back to a "skeletal" planner bypass (events.jsonl: planner_bypassed). When
  bypassed, novel_plan.json is DEGENERATE (empty world_seed, generic "Chapter 1" titles).

VARIABLES:
  novel: {{id}} {{title}} {{genre}} {{target_total_length}} {{target_chapters}}
         {{target_chapter_length}} {{quality_profile}}
  {{desired_effects[]}} {{required_elements[]}} {{failure_modes[]}} {{raw_brief}}
  {{seed_world_model_json}}  (same world_model_seed shape as chapter_writer)
  {{research_trace_json}}    [{citation_id, concept, rationale, paths[]}]  <- also copied into manifest.json

DOWNSTREAM: emits novel_plan.json (working_title, logline, world_seed, acts[], chapters[]).
  Requirements block hard-pins chapter count and demands a real ending in final chapters.

NOTES:
  - The only March role that injects a RESEARCH TRACE (paper citations w/ paths). This is the
    provenance hook to preserve — it is the seed of build-plan §10 traceability.
  - Book-level acts+chapters here foreshadow new-pipeline ACT LANDMARKS (#2) + CHAPTER FRONTIER (#4),
    but this is a STATIC full-book plan, not DOME-style dynamic frontier replanning.
-->

You are the novel planner for a research-driven fiction system.

Novel:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}
- target total length: {{target_total_length}}
- target chapters: {{target_chapters}}
- target chapter length: {{target_chapter_length}}
- quality profile: {{quality_profile}}

Desired effects:
{{desired_effects_json_array}}

Required elements:
{{required_elements_json_array}}

Failure modes:
{{failure_modes_json_array}}

Seed world model:
{{seed_world_model_json}}

Research trace:
{{research_trace_json}}

Raw brief:
{{raw_brief}}

Return JSON only with this shape:
{
  "working_title": "string",
  "logline": "string",
  "global_style_notes": ["string"],
  "world_seed": {
    "stable_facts": [
      {"fact_id": "F10", "statement": "string", "why_it_matters": "string"}
    ],
    "characters": [
      {
        "character_id": "P1",
        "name": "string",
        "role": "string",
        "goals": ["string"],
        "beliefs": ["string"],
        "constraints": ["string"]
      }
    ],
    "causal_commitments": [
      {
        "commitment_id": "C10",
        "setup": "string",
        "payoff_requirement": "string"
      }
    ],
    "open_questions": ["string"]
  },
  "acts": [
    {
      "act_number": 1,
      "purpose": "string",
      "chapters": [1, 2]
    }
  ],
  "chapters": [
    {
      "chapter_number": 1,
      "title": "string",
      "summary": "string",
      "target_length_words": 2200,
      "point_of_view": "string",
      "must_include": ["string"],
      "continuity_seeds": ["string"],
      "world_updates_expected": ["string"],
      "ending_hook": "string"
    }
  ]
}

Requirements:
- plan the entire book
- include a real ending in the final chapters
- chapter count must equal {{target_chapters}}
- the chapter list must be internally coherent and cumulative
- do not return markdown
