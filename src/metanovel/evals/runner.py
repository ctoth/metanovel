"""Top-level Layer A entry points: analyze one text, calibrate a corpus.

`analyze(text)` runs every detector + the scalar metrics + the advisory arc and
returns one `EvalReport`. `calibrate(paths)` runs `analyze` across a corpus and
reduces the per-metric distribution to p10/p50/p90 reference bands (build-plan §4:
"establish human reference bands" from the Thrawn trilogy + public-domain novels).
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from metanovel.evals.arc import ArcSummary, analyze_arc
from metanovel.evals.detectors import tier1, tier2
from metanovel.evals.findings import Finding
from metanovel.evals.metrics import MetricsReport, compute_metrics
from metanovel.evals.spacy_util import spacy_available
from metanovel.evals.text_units import segment

# Metrics reduced to reference bands during calibration (numeric, always present).
_BAND_METRICS: tuple[str, ...] = (
    "sentence_length_mean",
    "sentence_length_std",
    "sentence_length_cv",
    "paragraph_length_mean",
    "paragraph_length_std",
    "distinct_1",
    "distinct_2",
    "distinct_3",
    "repetition_1",
    "repetition_2",
    "repetition_3",
    "type_token_ratio",
    "dialogue_ratio",
    "adverb_density",
    "emotion_word_density",
    "sensory_word_density",
)
# Detector ids counted per-1000-words during calibration.
_DETECTOR_IDS: tuple[str, ...] = (
    "T1.1", "T1.2", "T1.3", "T1.4", "T1.5", "T1.6", "T1.7",
    "T2.1", "T2.2", "T2.5", "T2.6", "T2.8",
)


class EvalReport(BaseModel):
    """Everything Layer A knows about one text chunk."""

    findings: list[Finding]
    metrics: MetricsReport
    arc: ArcSummary
    spacy_available: bool
    # Detector/metric names skipped or degraded because spaCy was unavailable.
    requires_spacy: list[str]

    def findings_by_detector(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for f in self.findings:
            counts[f.detector_id] = counts.get(f.detector_id, 0) + 1
        return counts

    def findings_per_1000_words(self) -> dict[str, float]:
        wc = self.metrics.word_count or 1
        return {k: v * 1000.0 / wc for k, v in self.findings_by_detector().items()}


class Band(BaseModel):
    """p10/p50/p90 reference band for one metric across a corpus."""

    p10: float
    p50: float
    p90: float
    mean: float
    n: int


class CalibrationBands(BaseModel):
    """Reference bands from a corpus: per-metric percentiles + detector rates.

    `metric_bands` are computed over per-document metric values;
    `detector_rate_bands` are findings-per-1000-words for each detector id.
    """

    n_documents: int
    total_words: int
    sources: list[str]
    metric_bands: dict[str, Band]
    detector_rate_bands: dict[str, Band]
    spacy_available: bool


def analyze(text: str, *, window_size: int = 200, step: int = 100) -> EvalReport:
    """Run all Layer A detectors + metrics + arc over `text`."""
    seg = segment(text)
    findings = tier1.run_all(text) + tier2.run_all(text)
    findings.sort(key=lambda f: (f.span.start, f.detector_id))
    metrics = compute_metrics(text, seg=seg)
    arc = analyze_arc(text, window_size=window_size, step=step)
    has_spacy = spacy_available()
    requires_spacy = list(metrics.requires_spacy_fields)
    if not has_spacy:
        requires_spacy.append("T1.7:parse-refinement")
    return EvalReport(
        findings=findings,
        metrics=metrics,
        arc=arc,
        spacy_available=has_spacy,
        requires_spacy=requires_spacy,
    )


def analyze_file(path: str | Path, **kwargs: object) -> EvalReport:
    """Read a UTF-8 text file and analyze it."""
    text = Path(path).read_text(encoding="utf-8")
    return analyze(text, **kwargs)  # type: ignore[arg-type]


def _percentile(sorted_values: list[float], q: float) -> float:
    """Linear-interpolation percentile (q in [0, 1]) of a pre-sorted list."""
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]
    pos = q * (len(sorted_values) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    frac = pos - lo
    return sorted_values[lo] * (1 - frac) + sorted_values[hi] * frac


def _band(values: list[float]) -> Band:
    s = sorted(values)
    return Band(
        p10=_percentile(s, 0.10),
        p50=_percentile(s, 0.50),
        p90=_percentile(s, 0.90),
        mean=sum(s) / len(s) if s else 0.0,
        n=len(s),
    )


def calibrate(
    texts: list[tuple[str, str]], *, window_size: int = 200, step: int = 100
) -> CalibrationBands:
    """Compute reference bands over a corpus.

    `texts` is a list of (source_label, text). Each text is analyzed once; metric
    values and per-1000-word detector rates are collected across documents and
    reduced to p10/p50/p90 bands.
    """
    metric_values: dict[str, list[float]] = {k: [] for k in _BAND_METRICS}
    detector_values: dict[str, list[float]] = {k: [] for k in _DETECTOR_IDS}
    sources: list[str] = []
    total_words = 0

    for label, text in texts:
        report = analyze(text, window_size=window_size, step=step)
        sources.append(label)
        total_words += report.metrics.word_count
        for m in _BAND_METRICS:
            metric_values[m].append(float(getattr(report.metrics, m)))
        rates = report.findings_per_1000_words()
        for d in _DETECTOR_IDS:
            detector_values[d].append(rates.get(d, 0.0))

    return CalibrationBands(
        n_documents=len(sources),
        total_words=total_words,
        sources=sources,
        metric_bands={k: _band(v) for k, v in metric_values.items() if v},
        detector_rate_bands={k: _band(v) for k, v in detector_values.items() if v},
        spacy_available=spacy_available(),
    )
