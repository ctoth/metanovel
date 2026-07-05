<!--
role: oneshot          condition: C0 (single-call baseline)
Adapted from prompts/harvested-2026-03/oneshot_writer.md for the supervisor loop.
The C0 control arm: pure brief -> prose, no planning, no state, no revision.
tokens ({{...}}): {{brief}} {{genre}} {{target_length}} {{quality_profile}}
  {{forbidden_failure_modes}}
Footer forbids title/markdown/commentary; output is graded raw.
-->

Write a single chapter that satisfies the brief below.

- genre: {{genre}}
- target length: {{target_length}}
- quality profile: {{quality_profile}}

Failure modes to avoid:
{{forbidden_failure_modes}}

Brief:
{{brief}}

Return only the chapter prose. No title. No markdown. No commentary.
