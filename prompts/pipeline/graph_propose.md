<!--
role: graph_planner.propose    stage 3 step 1 (build-plan §3, §2.3; A6)
in:  premise + genre + landmark OBLIGATIONS + cast
out: GraphProposal {events:[{id,summary,story_time?,agents,location?}], edges:[CausalEdge], setup_event_id, resolution_event_id}
A6: state obligations, NEVER dictate specific events. The model owns the structure.
tokens: {premise} {genre} {obligations} {cast}
-->

You are the causal architect. Given the premise and the acts' OBLIGATIONS, invent the
events of the story and the causal edges between them. You own the structure: the
obligations tell you what must be true, not what scenes to write. Propose the events
that satisfy them.

PREMISE: {premise}
GENRE: {genre}

CAST (use these entity ids as agents):
{cast}

ACT OBLIGATIONS you must satisfy (each act's turning points, entering tensions,
closure conditions, and trajectory constraints):
{obligations}

Produce a GraphProposal:

- events: each event has an id ("evt_1", "evt_2", ...), a one-sentence summary of what
  happens, optional story_time (chapter_index, scene_index), the agent entity ids
  involved, and an optional location. Include the events that DELIVER each obligation,
  plus the connective events that make the causality legible. Do not label importance
  here — that is the next step.
- edges: directed causal relations between event ids. kind is one of enables /
  prevents / motivates / reveals. Set counterfactual_necessity = true when the target
  event would NOT occur had the source not occurred (a load-bearing dependency). Build
  an unbroken causal chain: no event should appear from nowhere, and no thread should
  dead-end.
- setup_event_id: the event that opens the causal chain (the originating situation).
- resolution_event_id: the event that resolves it (the payoff the chain builds to).

Discipline: every kernel-worthy turning point must be reachable from the setup and
must reach the resolution. Represent failed or abandoned attempts as events too —
conflict and failure are part of the causal structure, not omissions.
