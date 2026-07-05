<!--
role: chapter_from_outline    condition: C1 (simple outline baseline)
The C1 arm: prompt for outline first (act landmarks), then prompt for each chapter
FROM that outline. No scene plan, no state tracking, no revision loop.
tokens ({{...}}): {{brief}} {{genre}} {{outline}} {{chapter_objective}}
  {{word_budget}} {{story_so_far}} {{forbidden_failure_modes}}
Footer forbids title/markdown/commentary; output is graded raw.
-->

Write one chapter of this novel, following the outline.

- genre: {{genre}}
- target length for this chapter: {{word_budget}} words

Novel brief:
{{brief}}

Full outline (the acts of the book — write only the chapter asked for, but keep it
consistent with the whole shape):
{{outline}}

Story so far (chapters already written):
{{story_so_far}}

This chapter's objective:
{{chapter_objective}}

Failure modes to avoid:
{{forbidden_failure_modes}}

Return only the chapter prose. No title. No markdown. No commentary.
