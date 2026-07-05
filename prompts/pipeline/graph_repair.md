<!--
role: graph_planner.repair    stage 3, one bounded repair round (build-plan §3, A7)
in:  current CausalEventGraph JSON + located symbolic-check findings
out: corrected CausalEventGraph (full graph, schema appended by adapter)
A7: located defects fed back; the model returns a corrected graph. Exactly one round.
tokens: {graph_json} {findings}
-->

You proposed and annotated a causal graph. The symbolic checker found the located
defects below. Return a CORRECTED full causal graph that fixes them while preserving
everything that was working.

CURRENT GRAPH:
{graph_json}

LOCATED DEFECTS (each names a check, the implicated event ids, and the problem):
{findings}

How to fix the common defects:
- kernel_disconnected: the kernel event is not on any path from setup to resolution.
  Either add the causal edges that connect it into the spine, or (if it is truly not
  load-bearing) retype it as a satellite.
- dead_end_kernel: a kernel event has no outgoing causal edge and is not the
  resolution. Add the edge to whatever it enables/motivates/reveals, or retype it.
- unmotivated_kernel: a kernel action is covered by no intentionality frame. Add a
  frame whose `actions` list includes that event id and whose character is one of the
  event's agents.
- orphan_subplot: a group of events is disconnected from the main chain. Connect it
  with a causal edge, or remove it if it earns nothing.

Return the entire graph (events, edges, plot_units, intentionality_frames), corrected.
Keep event ids stable. Do not introduce new, unrelated plot.
