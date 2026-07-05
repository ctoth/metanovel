"""The `Finding` contract every craft detector emits.

A Finding is a located defect: which detector fired, where (char offsets +
excerpt), how bad, and a human-readable note. This is deliberately the same shape
as a TIGERScore structured error (location, aspect, explanation, severity) so
findings can later feed a located-defect revision loop (build-plan A3).
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class Severity(str, Enum):
    """How confidently the detector believes this is a real craft defect.

    low = heuristic / high false-positive risk (e.g. best-effort exposition dump);
    medium = solid parse-or-lexicon match; high = near-certain anti-pattern.
    """

    low = "low"
    medium = "medium"
    high = "high"


class FindingSpan(BaseModel):
    """Char offsets into the analyzed text plus the matched excerpt."""

    start: int
    end: int
    excerpt: str


class Finding(BaseModel):
    """One located craft defect emitted by a detector."""

    detector_id: str
    span: FindingSpan
    severity: Severity
    note: str


def make_finding(
    detector_id: str,
    text: str,
    start: int,
    end: int,
    severity: Severity,
    note: str,
    *,
    excerpt_pad: int = 0,
) -> Finding:
    """Build a Finding, slicing the excerpt (optionally padded) from `text`."""
    ex_start = max(0, start - excerpt_pad)
    ex_end = min(len(text), end + excerpt_pad)
    return Finding(
        detector_id=detector_id,
        span=FindingSpan(start=start, end=end, excerpt=text[ex_start:ex_end]),
        severity=severity,
        note=note,
    )
