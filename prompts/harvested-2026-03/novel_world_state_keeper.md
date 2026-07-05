<!--
HARVESTED PROMPT TEMPLATE
role: novel_world_state_keeper   pipeline: N1 (state extraction, per chapter, pass N)
source run:
  - runs/20260315T092929Z-N1-...-5d7ac7fc (338L) [only captured render; backend = gemini]
prompt filename pattern: chapter-01-novel_world_state_keeper-pass-0.md
output normalized to: normalized/chapter_01_world_state_pass_0.json

VARIABLES:
  novel: {{id}} {{title}} {{genre}}
  {{story_so_far_json}}          <- prior chapter summaries; "[]" for chapter 1
  {{pre_chapter_world_model_json}}  <- world model BEFORE this chapter (same seed shape)
  {{chapter_brief_json}}         <- the plan entry for this chapter
  {{chapter_draft_prose}}        <- FULL prose of the just-written chapter (raw text, may include a # title)

NOTES:
  - The single highest-value March artifact. This is the EXTRACT step of the new pipeline's
    inner loop (build-plan §3: "extract facts/events/knowledge-deltas/emotion — LLM decomposes").
  - Empirically it worked WELL: from the 3292-word draft it recovered rich, specific state
    (facts F3-F6 with why_it_matters, 3 characters w/ goals/beliefs/constraints, commitments
    C4-C6, state_conflicts) even though the upstream planner had been bypassed/degenerate.
    Extraction-from-draft outperformed upfront planning in this run.
  - Output shape maps cleanly onto new WORLD-STATE LEDGER (#5) sublayers:
      stable_facts        -> (a) canonical facts  / (b) atomic facts  [no validity intervals yet]
      characters.beliefs  -> (c) epistemic layer   (no per-char perception/private-world split yet)
      characters.goals    -> (d) emotional/motivational state (goals/fears)
      causal_commitments  -> PROMISE LEDGER (#6) setup->payoff  [no trigger conditions/distance yet]
      state_conflicts     -> ACTIVE-THREATS table (#5f)
    Gaps vs new spine: no validity intervals (FACTTRACK), no item monotonicity (SCORE),
    no salience index (Zwaan/Indexter), no fact-id continuity guarantee across chapters.

--- VERBATIM OUTPUT SHAPE (the world_state_keeper contract) ---
{
  "chapter_summary": "string",
  "stable_facts": [
    {"fact_id": "F20", "statement": "string", "why_it_matters": "string"}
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
    {"commitment_id": "C20", "setup": "string", "payoff_requirement": "string"}
  ],
  "open_questions": ["string"],
  "state_conflicts": ["string"]
}
-->

You are the world-state keeper for a novel supervisor.

Your job is to extract the minimum explicit state needed to keep the novel coherent.
Track state in the spirit of time, space, protagonist, causality, and intentionality.

Novel:
- id: {{id}}
- title: {{title}}
- genre: {{genre}}

Story so far:
{{story_so_far_json}}

Pre-chapter world model:
{{pre_chapter_world_model_json}}

Current chapter brief:
{{chapter_brief_json}}

Current chapter draft:
{{chapter_draft_prose}}

Return JSON only with this shape:
{
  "chapter_summary": "string",
  "stable_facts": [
    {"fact_id": "F20", "statement": "string", "why_it_matters": "string"}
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
      "commitment_id": "C20",
      "setup": "string",
      "payoff_requirement": "string"
    }
  ],
  "open_questions": ["string"],
  "state_conflicts": ["string"]
}
