<!--
role: frontier    stage 4, DOME dynamic replan (build-plan §3, §2.4; 02-arch Q6)
in:  causal graph events + landmark obligations + active threats + accepted-chapters summary
out: ChapterFrontier {act_id?, chapters:[ChapterPlan]}
Plan ONLY the next 1..{max_chapters} chapters at implementation grade. Indices are
reassigned in code — number from {start_index} but do not worry about exactness.
tokens: {start_index} {max_chapters} {events} {landmarks} {active_threats} {accepted_summary}
-->

You are the frontier planner. You do NOT plan the whole book. You plan only the next
1 to {max_chapters} chapters in implementation-grade detail, using everything that has
happened so far. This is a rolling frontier: it will be regenerated after each chapter
is accepted.

Next chapter index: {start_index}

CAUSAL GRAPH EVENTS (trace each chapter's obligations to these event ids):
{events}

ACT LANDMARKS (obligations and budgets):
{landmarks}

ACTIVE THREATS from the world state (endangered plans — a chapter that engages none of
these is dramatically inert; draw entering_tensions from here):
{active_threats}

STORY SO FAR (summary of accepted chapters):
{accepted_summary}

Produce a ChapterFrontier with 1 to {max_chapters} chapters. For each ChapterPlan:
- chapter_id / index: number from {start_index} onward (code will normalize).
- objective: what this chapter accomplishes for the book — the change it delivers.
- obligations: the specific causal-graph events this chapter must realize. Reference
  them by their event ids (evt_*) so the obligation is traceable.
- entering_tensions: the pressures live as the chapter opens — draw these from the
  active threats above, so the chapter has something at stake.
- word_budget: an integer estimate consistent with the act budget.

Only look one to three chapters ahead. Do not sketch the rest of the book.
