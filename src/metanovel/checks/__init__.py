"""Symbolic consistency checkers — the primary error detectors (build-plan axiom A4).

Pure functions over the committed artifact schemas (`metanovel.artifacts`). The LLM
decomposes prose into atoms; these checks do the detecting — interval overlap, item-state
monotonicity, graph connectivity, epistemic boundaries, promise lifecycle, and dramatic
pressure. Every checker documents what it CAN and CANNOT catch in v0; none infers
contradiction from free text, and recall is measured later, not asserted (R1, plan §6).
"""

from metanovel.checks.facts import FactTriple, check_fact_contradictions
from metanovel.checks.findings import CheckFinding, Severity
from metanovel.checks.graph import validate_graph
from metanovel.checks.items import check_item_monotonicity
from metanovel.checks.knowledge import (
    check_acting_on_unknown,
    check_focalization_leak,
)
from metanovel.checks.promises import check_promises
from metanovel.checks.runner import CheckConfig, check_all
from metanovel.checks.threats import check_inert_chapters

__all__ = [
    "CheckFinding",
    "Severity",
    "FactTriple",
    "check_fact_contradictions",
    "check_item_monotonicity",
    "check_focalization_leak",
    "check_acting_on_unknown",
    "validate_graph",
    "check_promises",
    "check_inert_chapters",
    "CheckConfig",
    "check_all",
]
