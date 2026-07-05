<!--
HARVESTED PROMPT TEMPLATE
role: novel_critic_consistency   pipeline: N1 (continuity/world-model critic, per chapter, pass N)
source run:
  - runs/20260315T092929Z-N1-...-5d7ac7fc (537L) [only captured render; backend = gemini]
prompt filename pattern: chapter-01-novel_critic_consistency-pass-0.md
CAVEAT: no adapter_result was logged for this role in the captured run — the prompt was WRITTEN
  but the critic output (and any downstream revision) was never produced. Shape below is the
  requested contract, not an observed output.

VARIABLES:
  novel: {{id}} {{title}} {{genre}}
  {{required_elements[]}} {{failure_modes[]}}
  {{story_so_far_json}}
  {{pre_chapter_world_model_json}}   <- world model before the chapter
  {{updated_world_model_json}}       <- world_state_keeper output for THIS chapter (F3-F6 + chars)
  {{chapter_brief_json}}
  {{chapter_draft_prose}}            <- FULL prose being critiqued
  {{research_trace_json}}            <- same citation list as novel_planner/manifest

NOTES:
  - This is the CHECK + bounded-CRITIQUE step of the new inner loop (build-plan §3). Its
    dimension enum {time|space|protagonist|causality|intentionality|craft} is exactly Zwaan's
    five situation-model axes + a craft catch-all — directly reusable.
  - "issues[]" with severity/dimension/problem/evidence/required_fix already satisfies the new
    pipeline rule "every critique names location + defect + evidence" (§2 #12). Preserve this.
  - The pass-aware Rules (strict on pass 0, accept low-severity-only later) operationalize
    Madaan Self-Refine bounded loops (A7). Reusable as-is.
  - GAP vs new spine: it checks against a flat world model, not against typed ledgers (no interval
    overlap / item monotonicity / promise-trigger / focalization-conformance checks). Those are
    the mechanical checks the new pipeline runs BEFORE the LLM critic, not inside it.

--- VERBATIM OUTPUT SHAPE (the critic contract) ---
{
  "passes": true,
  "chapter_summary": "string",
  "issues": [
    {
      "issue_id": "I1",
      "severity": "low|medium|high",
      "dimension": "time|space|protagonist|causality|intentionality|craft",
      "problem": "string",
      "evidence": "string",
      "required_fix": "string"
    }
  ],
  "strengths": ["string"]
}
-->

You are the continuity and world-model critic for a novel supervisor.

Use the evolving world model as the knowledge source for atomic claim checking.
Only fail the chapter for concrete, actionable issues.

Novel:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}

Required elements:
{{required_elements_json_array}}

Failure modes:
{{failure_modes_json_array}}

Story so far:
{{story_so_far_json}}

Pre-chapter world model:
{{pre_chapter_world_model_json}}

Updated world model:
{{updated_world_model_json}}

Current chapter brief:
{{chapter_brief_json}}

Current chapter draft:
{{chapter_draft_prose}}

Research trace:
{{research_trace_json}}

Return JSON only with this shape:
{
  "passes": true,
  "chapter_summary": "string",
  "issues": [
    {
      "issue_id": "I1",
      "severity": "low|medium|high",
      "dimension": "time|space|protagonist|causality|intentionality|craft",
      "problem": "string",
      "evidence": "string",
      "required_fix": "string"
    }
  ],
  "strengths": ["string"]
}

Rules:
- fail only when an issue is specific enough to fix
- on pass `0`, be deliberately strict about medium-or-higher continuity, causality, or obligation issues
- on later passes, pass if only low-severity issues remain
- prefer actionable continuity, causality, and obligation failures over vague taste complaints
- if the chapter passes, keep issues empty or low-severity only
