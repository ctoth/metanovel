"""Causal-graph validation over `control.CausalEventGraph`.

The causal graph's documented validation targets (control.CausalEventGraph docstring;
paper §5.3): an unbroken kernel chain from setup to resolution, no unmotivated actions,
no dead-end subplots. This module implements them as pure graph queries.

networkx decision: NOT used. The graphs are tiny (tens of events) and every query here is
a BFS/reachability over an adjacency dict — a dependency would add install/version surface
for no algorithmic gain. Plain dict/set adjacency is clearer and keeps `checks/` free of
third-party deps. Revisit only if graph algorithms grow (community detection, weighting).

WHAT v0 CAN CATCH
  - kernel_disconnected: a kernel event not on any setup->resolution path (not reachable
    from setup, or cannot reach resolution). Requires the caller to name setup/resolution.
  - dead_end_kernel: a kernel event with no outgoing edge that is not the resolution.
  - unmotivated action: an event no intentionality frame covers (error for kernels, info
    for satellites). Coverage = the event id appears in some frame's `actions`, OR one of
    the event's agents is the character of some frame (see caveat below).
  - orphan_subplot: a weakly-connected component not linked to the main chain.

WHAT v0 CANNOT CATCH
  - Coverage precision: `IntentionalityFrame.actions` is free text. The strong signal is
    the extraction convention of listing event ids there (the fixtures do this); the
    fallback "an agent of the event has any frame" is coarse and will under-report
    (a character with one frame appears to motivate all their actions). Documented, not
    inflated.
  - Semantic necessity: whether an edge's `counterfactual_necessity` flag is *true* is not
    verified — the checker trusts the authored graph topology.
  - Whether the named setup/resolution are the dramatically correct ones — they are inputs.
"""

from __future__ import annotations

from collections.abc import Iterable

from metanovel.artifacts.common import KernelSatellite
from metanovel.artifacts.control import CausalEvent, CausalEventGraph
from metanovel.checks.findings import CheckFinding, Severity

KERNEL_DISCONNECTED_CHECK_ID = "graph.kernel_disconnected"
DEAD_END_KERNEL_CHECK_ID = "graph.dead_end_kernel"
UNMOTIVATED_KERNEL_CHECK_ID = "graph.unmotivated_kernel"
UNMOTIVATED_SATELLITE_CHECK_ID = "graph.unmotivated_satellite"
ORPHAN_SUBPLOT_CHECK_ID = "graph.orphan_subplot"


def _reachable(adjacency: dict[str, set[str]], start: str) -> set[str]:
    """BFS reachable set (inclusive of `start`) over a directed adjacency dict."""
    seen: set[str] = set()
    frontier = [start]
    while frontier:
        node = frontier.pop()
        if node in seen:
            continue
        seen.add(node)
        frontier.extend(adjacency.get(node, set()) - seen)
    return seen


def _components(nodes: Iterable[str], undirected: dict[str, set[str]]) -> list[set[str]]:
    """Weakly-connected components over an undirected adjacency dict."""
    remaining = set(nodes)
    components: list[set[str]] = []
    while remaining:
        root = next(iter(remaining))
        comp = _reachable(undirected, root)
        components.append(comp)
        remaining -= comp
    return components


def validate_graph(
    graph: CausalEventGraph,
    *,
    setup_event_id: str | None = None,
    resolution_event_id: str | None = None,
) -> list[CheckFinding]:
    """Run all causal-graph checks. Connectivity runs only when both `setup_event_id`
    and `resolution_event_id` are supplied; the others run unconditionally.
    """
    events: dict[str, CausalEvent] = {e.id: e for e in graph.events}
    forward: dict[str, set[str]] = {e_id: set() for e_id in events}
    backward: dict[str, set[str]] = {e_id: set() for e_id in events}
    undirected: dict[str, set[str]] = {e_id: set() for e_id in events}
    for edge in graph.edges:
        if edge.source in forward:
            forward[edge.source].add(edge.target)
        if edge.target in backward:
            backward[edge.target].add(edge.source)
        if edge.source in undirected and edge.target in undirected:
            undirected[edge.source].add(edge.target)
            undirected[edge.target].add(edge.source)

    findings: list[CheckFinding] = []
    findings += _check_connectivity(
        events, forward, backward, setup_event_id, resolution_event_id
    )
    findings += _check_dead_ends(graph, forward, resolution_event_id)
    findings += _check_unmotivated(graph)
    findings += _check_orphans(
        events, undirected, setup_event_id, resolution_event_id
    )
    return findings


def _check_connectivity(
    events: dict[str, CausalEvent],
    forward: dict[str, set[str]],
    backward: dict[str, set[str]],
    setup_event_id: str | None,
    resolution_event_id: str | None,
) -> list[CheckFinding]:
    if setup_event_id is None or resolution_event_id is None:
        return []
    if setup_event_id not in events or resolution_event_id not in events:
        return []
    from_setup = _reachable(forward, setup_event_id)
    to_resolution = _reachable(backward, resolution_event_id)
    on_spine = from_setup & to_resolution
    findings: list[CheckFinding] = []
    for event in events.values():
        if event.kernel_satellite is not KernelSatellite.kernel:
            continue
        if event.id not in on_spine:
            findings.append(
                CheckFinding(
                    check_id=KERNEL_DISCONNECTED_CHECK_ID,
                    severity=Severity.error,
                    subjects=[event.id],
                    note=(
                        f"Kernel event {event.id} does not lie on any path from setup "
                        f"{setup_event_id} to resolution {resolution_event_id}."
                    ),
                    story_time=event.story_time,
                )
            )
    return findings


def _check_dead_ends(
    graph: CausalEventGraph,
    forward: dict[str, set[str]],
    resolution_event_id: str | None,
) -> list[CheckFinding]:
    findings: list[CheckFinding] = []
    for event in graph.events:
        if event.kernel_satellite is not KernelSatellite.kernel:
            continue
        if event.id == resolution_event_id:
            continue
        if not forward.get(event.id):
            findings.append(
                CheckFinding(
                    check_id=DEAD_END_KERNEL_CHECK_ID,
                    severity=Severity.error,
                    subjects=[event.id],
                    note=(
                        f"Kernel event {event.id} has no outgoing causal edge and is not "
                        "the resolution (dead-end kernel)."
                    ),
                    story_time=event.story_time,
                )
            )
    return findings


def _check_unmotivated(graph: CausalEventGraph) -> list[CheckFinding]:
    frame_chars = {f.character.id for f in graph.intentionality_frames}
    listed_event_ids: set[str] = set()
    for frame in graph.intentionality_frames:
        listed_event_ids.update(frame.actions)
    findings: list[CheckFinding] = []
    for event in graph.events:
        covered = event.id in listed_event_ids or any(
            agent.id in frame_chars for agent in event.agents
        )
        if covered:
            continue
        is_kernel = event.kernel_satellite is KernelSatellite.kernel
        findings.append(
            CheckFinding(
                check_id=(
                    UNMOTIVATED_KERNEL_CHECK_ID
                    if is_kernel
                    else UNMOTIVATED_SATELLITE_CHECK_ID
                ),
                severity=Severity.error if is_kernel else Severity.info,
                subjects=[event.id],
                note=(
                    f"{'Kernel' if is_kernel else 'Satellite'} event {event.id} is "
                    "covered by no intentionality frame (no listed action, no agent with "
                    "a frame)."
                ),
                story_time=event.story_time,
            )
        )
    return findings


def _check_orphans(
    events: dict[str, CausalEvent],
    undirected: dict[str, set[str]],
    setup_event_id: str | None,
    resolution_event_id: str | None,
) -> list[CheckFinding]:
    if len(events) <= 1:
        return []
    components = _components(events.keys(), undirected)
    if len(components) <= 1:
        return []
    anchors = {a for a in (setup_event_id, resolution_event_id) if a in events}
    if anchors:
        main = next((c for c in components if c & anchors), max(components, key=len))
    else:
        main = max(components, key=len)
    findings: list[CheckFinding] = []
    for comp in components:
        if comp is main:
            continue
        findings.append(
            CheckFinding(
                check_id=ORPHAN_SUBPLOT_CHECK_ID,
                severity=Severity.warning,
                subjects=sorted(comp),
                note=(
                    "Subplot events "
                    f"{sorted(comp)} form a component disconnected from the main causal "
                    "chain (orphan subplot)."
                ),
            )
        )
    return findings
