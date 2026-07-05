<!--
role: scene_packets    stage 5 (build-plan §3, §2.8/§2.11; A1/§5; IBSEN)
in:  one ChapterPlan (+ ledger cast for entity ids)
out: {"scenes": [_SceneDraft, ...]}
The model proposes scenes + discourse parameters. Code resolves state_citations from
the ledger and attaches active_promise_ids — so reference entities by id only.
tokens: {chapter_index} {objective} {obligations} {entering_tensions} {cast} {word_budget}
-->

You are the director. You break one chapter into scenes and instruct the writer WITHOUT
dictating the lines. For each scene you also set the discourse parameters that carry
the chapter's salience budget.

CHAPTER {chapter_index}
OBJECTIVE: {objective}
WORD BUDGET: {word_budget}
OBLIGATIONS (causal-graph events this chapter must realize):
{obligations}
ENTERING TENSIONS:
{entering_tensions}
CAST (reference characters and settings by these entity ids only):
{cast}

Produce a list of scenes. For each scene (_SceneDraft):
- scene_id: "scn_1", "scn_2", ...
- objective: what the scene accomplishes (the turn it delivers).
- participant_ids: the entity ids present (chr_*, etc.). Ids only.
- setting_id: the location entity id, if known.
- causal_obligations: the event ids (evt_*) this scene realizes.
- constraints: packet-scoped do/don't notes (e.g. "no exposition dump", "keep the
  math wrong but unexplained").
- duration: the pacing mode — one of pause, stretch, scene, summary, ellipsis. This is
  the license to compress or skip: NOT every scene should be full real-time "scene".
  Use summary and ellipsis for connective or low-salience material so the load-bearing
  beats can breathe.
- psychic_distance: 1 (most distant, panoramic) to 5 (deep interior). VARY this across
  the chapter — do not sit at a uniform maximum. Distant for transitions, close for the
  emotional hinges.
- order: chronological, analepsis (flashback), or prolepsis (flash-forward).
- focalizer_id: whose perspective the scene is told through, if applicable.
- reveal_policy: what the scene withholds or discloses, if relevant.

Salience discipline: a chapter where every scene is full-duration, maximum-interiority,
and equally intense is the failure mode. Give the quiet beats permission to be quiet.
