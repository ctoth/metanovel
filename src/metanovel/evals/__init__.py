"""Layer A evaluation harness: deterministic, inline craft/prose detectors.

Phase 1 of plans/build-plan-2026-07-04.md (§4 "Layer A", §5 salience budget).
Public surface:

    analyze(text) -> EvalReport            # findings + metrics + arc
    analyze_file(path) -> EvalReport
    calibrate(texts) -> CalibrationBands   # p10/p50/p90 reference bands

    Finding, Severity                      # located craft defects
    MetricsReport, compute_metrics         # scalar prose metrics
    ArcSummary, analyze_arc                # advisory sentiment-arc dynamics
    segment, Segmentation                  # text segmentation

Tier 3 (LLM-judge) checks are intentionally out of this package.
"""

from __future__ import annotations

from metanovel.evals.arc import ArcSummary, analyze_arc
from metanovel.evals.detectors import tier1, tier2
from metanovel.evals.findings import Finding, FindingSpan, Severity
from metanovel.evals.metrics import MetricsReport, compute_metrics
from metanovel.evals.runner import (
    Band,
    CalibrationBands,
    EvalReport,
    analyze,
    analyze_file,
    calibrate,
)
from metanovel.evals.text_units import Paragraph, Segmentation, Sentence, Span, segment

__all__ = [
    "analyze",
    "analyze_file",
    "calibrate",
    "EvalReport",
    "CalibrationBands",
    "Band",
    "Finding",
    "FindingSpan",
    "Severity",
    "MetricsReport",
    "compute_metrics",
    "ArcSummary",
    "analyze_arc",
    "segment",
    "Segmentation",
    "Sentence",
    "Paragraph",
    "Span",
    "tier1",
    "tier2",
]
