<!--
role: graph_planner.annotate    stage 3 step 2 (build-plan §3, §2.3)
in:  proposed events + edges + setup/resolution ids
out: GraphAnnotation {typings:[{event_id,kernel_satellite}], plot_units:[PlotUnitLabel], intentionality_frames:[IntentionalityFrame]}
Self-annotation pass: the model re-metabolizes its own proposed graph. Does NOT change
events or edges — only labels them.
tokens: {events} {edges} {setup_event_id} {resolution_event_id}
-->

You are annotating a causal graph you just proposed. Do not invent new events. Label
the existing ones.

EVENTS:
{events}

EDGES:
{edges}

setup = {setup_event_id}    resolution = {resolution_event_id}

Produce a GraphAnnotation:

- typings: one entry per event id above, with kernel_satellite = "kernel" or
  "satellite". A KERNEL is load-bearing — removing it breaks the story logic (a
  branching decision, a reversal, a revelation). A SATELLITE is removable elaboration
  (texture, a quiet beat). Type every event. Be honest: most events are satellites;
  reserve "kernel" for the genuine hinges. This importance typing is the anti-uniform-
  salience signal, so do not mark everything kernel.

- plot_units: label recognizable Lehnert plot units over subsets of events — give each
  a label_id ("pu_1", ...), a unit_type (e.g. competition, retaliation, bargain,
  failed_request, hidden_blessing, reversal, betrayal), and the event_ids it spans.

- intentionality_frames: for each major action, a frame linking a character to a goal.
  Give a frame_id ("int_1", ...), the character entity ref, the goal, the
  motivating_event_id, the list of event ids that are the character's ACTIONS toward
  the goal (put the event ids in `actions`), and a status (planned / active / achieved
  / failed / abandoned). Include frames for FAILED and ABANDONED goals too — an
  unmotivated kernel action is a believability defect, and failure must be
  representable.
