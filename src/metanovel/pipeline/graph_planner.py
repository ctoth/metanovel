"""Graph planner — dossier + landmarks -> :class:`CausalEventGraph` (build-plan §3, §2.3).

Two model-owned steps under symbolic verification (A6/A4):

  1. **propose** — the model invents events and counterfactual-necessity edges that
     satisfy the landmark *obligations*. The prompt states obligations, never dictates
     specific events (A6). It also names the setup and resolution events so the
     connectivity check has anchors.
  2. **annotate** — the model self-annotates each event kernel/satellite, labels plot
     units over subgraphs, and attaches intentionality frames (including failed
     attempts, CPOCL).

The proposed events and the annotation are assembled deterministically in code, then
:func:`~metanovel.checks.graph.validate_graph` runs the symbolic checks (kernel
connectivity, dead-end / unmotivated kernels, orphan subplots). On any error-severity
finding, **one** bounded repair round runs (A7): the located defects are fed back and
the model returns a corrected graph. The result is chosen accept-best, not accept-last
— whichever of the pre- and post-repair graphs carries fewer error-severity findings
is kept (ties keep the pre-repair graph, since repair did not help).
"""

from __future__ import annotations

from pydantic import Field

from metanovel.artifacts.common import (
    ArtifactModel,
    EntityRef,
    KernelSatellite,
    StoryTime,
)
from metanovel.artifacts.control import (
    CausalEdge,
    CausalEvent,
    CausalEventGraph,
    IntentionalityFrame,
    PlotUnitLabel,
    PremiseDossier,
    ActLandmark,
)
from metanovel.checks.findings import CheckFinding, Severity
from metanovel.checks.graph import validate_graph

from ._stage import AdapterLike, PipelineError, provenance, run_schema
from .prompts import render_prompt

_STEP = "graph_planner"


# --------------------------------------------------------------------------- #
# Step-1 (propose) and step-2 (annotate) response models
# --------------------------------------------------------------------------- #


class ProposedEvent(ArtifactModel):
    """An event before importance typing — kernel/satellite is a step-2 decision."""

    id: str  # evt_*
    summary: str
    story_time: StoryTime | None = None
    agents: list[EntityRef] = Field(default_factory=list)
    location: EntityRef | None = None


class GraphProposal(ArtifactModel):
    """Step-1 output: events, edges, and the named setup/resolution anchors."""

    events: list[ProposedEvent] = Field(default_factory=list)
    edges: list[CausalEdge] = Field(default_factory=list)
    setup_event_id: str
    resolution_event_id: str


class EventTyping(ArtifactModel):
    """One event's kernel/satellite label (step 2)."""

    event_id: str
    kernel_satellite: KernelSatellite


class GraphAnnotation(ArtifactModel):
    """Step-2 output: importance typing, plot units, intentionality frames."""

    typings: list[EventTyping] = Field(default_factory=list)
    plot_units: list[PlotUnitLabel] = Field(default_factory=list)
    intentionality_frames: list[IntentionalityFrame] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
# Assembly + validation
# --------------------------------------------------------------------------- #


def build_graph(
    proposal: GraphProposal,
    annotation: GraphAnnotation,
    *,
    provenance_note: str | None = None,
    adapter: AdapterLike | None = None,
    model: str | None = None,
    timestamp: str | None = None,
) -> CausalEventGraph:
    """Combine a proposal and its annotation into a typed causal graph.

    Every proposed event becomes a :class:`CausalEvent`; events the annotation left
    untyped default to ``satellite`` (the conservative choice — an un-typed event is
    not assumed load-bearing) and the omission is recorded in provenance.
    """
    typing = {t.event_id: t.kernel_satellite for t in annotation.typings}
    untyped = [pe.id for pe in proposal.events if pe.id not in typing]
    events = [
        CausalEvent(
            id=pe.id,
            summary=pe.summary,
            kernel_satellite=typing.get(pe.id, KernelSatellite.satellite),
            story_time=pe.story_time,
            agents=pe.agents,
            location=pe.location,
        )
        for pe in proposal.events
    ]
    note = provenance_note
    if untyped:
        untyped_note = f"defaulted to satellite (annotation missing typing): {untyped}"
        note = f"{note}; {untyped_note}" if note else untyped_note
    return CausalEventGraph(
        events=events,
        edges=proposal.edges,
        plot_units=annotation.plot_units,
        intentionality_frames=annotation.intentionality_frames,
        provenance=provenance(_STEP, adapter, model=model, timestamp=timestamp, note=note),
    )


def _error_count(findings: list[CheckFinding]) -> int:
    return sum(1 for f in findings if f.severity is Severity.error)


def _format_findings(findings: list[CheckFinding]) -> str:
    """Render located defects for the repair prompt (A7: name a location and a defect)."""
    return "\n".join(
        f"- [{f.severity.value}] {f.check_id} on {f.subjects}: {f.note}" for f in findings
    )


# --------------------------------------------------------------------------- #
# Stage entry points
# --------------------------------------------------------------------------- #


def propose_graph(
    adapter: AdapterLike,
    dossier: PremiseDossier,
    landmarks: list[ActLandmark],
    *,
    timeout_s: float = 300,
) -> GraphProposal:
    """Step 1: propose events + edges satisfying the landmark obligations (A6)."""
    prompt = render_prompt(
        "graph_propose",
        premise=dossier.premise,
        genre=dossier.genre or "(unspecified)",
        obligations=_landmark_obligations_text(landmarks),
        cast=_cast_text(dossier),
    )
    return run_schema(adapter, prompt, GraphProposal, step=f"{_STEP}.propose", timeout_s=timeout_s)


def annotate_graph(
    adapter: AdapterLike,
    proposal: GraphProposal,
    *,
    timeout_s: float = 300,
) -> GraphAnnotation:
    """Step 2: self-annotate kernel/satellite, plot units, intentionality frames."""
    events_text = "\n".join(f"- {e.id}: {e.summary}" for e in proposal.events)
    edges_text = "\n".join(
        f"- {e.source} --{e.kind.value}--> {e.target}"
        f"{' (necessary)' if e.counterfactual_necessity else ''}"
        for e in proposal.edges
    )
    prompt = render_prompt(
        "graph_annotate",
        events=events_text or "(none)",
        edges=edges_text or "(none)",
        setup_event_id=proposal.setup_event_id,
        resolution_event_id=proposal.resolution_event_id,
    )
    return run_schema(
        adapter, prompt, GraphAnnotation, step=f"{_STEP}.annotate", timeout_s=timeout_s
    )


def repair_graph(
    adapter: AdapterLike,
    graph: CausalEventGraph,
    findings: list[CheckFinding],
    *,
    timeout_s: float = 300,
) -> CausalEventGraph:
    """One bounded repair round (A7): return a corrected full graph given located defects."""
    prompt = render_prompt(
        "graph_repair",
        graph_json=graph.model_dump_json(indent=2),
        findings=_format_findings(findings),
    )
    return run_schema(adapter, prompt, CausalEventGraph, step=f"{_STEP}.repair", timeout_s=timeout_s)


def plan_graph(
    adapter: AdapterLike,
    dossier: PremiseDossier,
    landmarks: list[ActLandmark],
    *,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> CausalEventGraph:
    """Full stage: propose -> annotate -> validate -> one repair round (accept-best).

    Returns the causal graph with the fewest error-severity findings between the
    pre- and post-repair versions. Raises
    :class:`~metanovel.pipeline._stage.PipelineError` on adapter failure at any step.
    """
    proposal = propose_graph(adapter, dossier, landmarks, timeout_s=timeout_s)
    if not proposal.events:
        raise PipelineError(f"{_STEP}: proposal contained no events")
    annotation = annotate_graph(adapter, proposal, timeout_s=timeout_s)

    graph = build_graph(
        proposal, annotation, adapter=adapter, model=model, timestamp=timestamp
    )
    findings = validate_graph(
        graph,
        setup_event_id=proposal.setup_event_id,
        resolution_event_id=proposal.resolution_event_id,
    )
    if _error_count(findings) == 0:
        return graph

    repaired = repair_graph(adapter, graph, findings, timeout_s=timeout_s)
    repaired = repaired.model_copy(
        update={
            "provenance": provenance(
                _STEP, adapter, model=model, timestamp=timestamp, note="post-repair"
            )
        }
    )
    repaired_findings = validate_graph(
        repaired,
        setup_event_id=proposal.setup_event_id,
        resolution_event_id=proposal.resolution_event_id,
    )
    # Accept-best, not accept-last (A7): keep the pre-repair graph on a tie.
    if _error_count(repaired_findings) < _error_count(findings):
        return repaired
    return graph


# --------------------------------------------------------------------------- #
# Prompt input helpers
# --------------------------------------------------------------------------- #


def _landmark_obligations_text(landmarks: list[ActLandmark]) -> str:
    lines: list[str] = []
    for act in landmarks:
        lines.append(f"Act {act.index} ({act.dramatic_function or 'act'}):")
        for ob in act.turning_point_obligations:
            lines.append(f"  - turning point: {ob}")
        for tension in act.entering_tensions:
            lines.append(f"  - entering tension: {tension}")
        for cc in act.closure_conditions:
            lines.append(f"  - closure: {cc}")
        for tc in act.trajectory_constraints:
            ref = f" (before {tc.reference})" if tc.reference else ""
            lines.append(f"  - {tc.kind.value}: {tc.proposition}{ref}")
    return "\n".join(lines) or "(no obligations)"


def _cast_text(dossier: PremiseDossier) -> str:
    lines = [
        f"- {cs.entity.id} ({cs.role or 'role?'}): {cs.entity.name or ''} — {cs.sketch}"
        for cs in dossier.cast_sketches
    ]
    return "\n".join(lines) or "(no cast sketched yet)"
