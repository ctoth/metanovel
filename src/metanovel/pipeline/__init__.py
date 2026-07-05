"""Planning pipeline — brief -> dossier -> landmarks -> causal graph -> frontier ->
scene packets, plus the deterministic state seed (build-plan §3 loop top half; §8
Phase 3).

Each stage is a pure function over a dependency-injected
:class:`~metanovel.adapters.base.Adapter`, emits a frozen artifact model with
provenance filled in code, validates its own output with the symbolic ``checks``
where applicable (A6/A7), and fails loud via :class:`PipelineError` (A9).
"""

from ._stage import PipelineError, provenance, run_schema
from .frontier import plan_frontier
from .graph_planner import (
    GraphAnnotation,
    GraphProposal,
    annotate_graph,
    build_graph,
    plan_graph,
    propose_graph,
    repair_graph,
)
from .interpreter import interpret_brief
from .landmarks import plan_landmarks, salience_warnings
from .scene_packets import (
    ScenePacketPlan,
    plan_scene_packets,
    salience_budget_warnings,
)
from .seeds import SeedBundle, seed_state, shape_for_genre

__all__ = [
    "PipelineError",
    "provenance",
    "run_schema",
    # stages
    "interpret_brief",
    "plan_landmarks",
    "salience_warnings",
    "plan_graph",
    "propose_graph",
    "annotate_graph",
    "build_graph",
    "repair_graph",
    "GraphProposal",
    "GraphAnnotation",
    "plan_frontier",
    "plan_scene_packets",
    "salience_budget_warnings",
    "ScenePacketPlan",
    "seed_state",
    "shape_for_genre",
    "SeedBundle",
]
