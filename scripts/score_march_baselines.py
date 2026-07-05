"""Phase 1 gate check: score the March 2026 LLM baseline chapters against the
human-corpus reference bands (plans/build-plan-2026-07-04.md §8 Phase 1 gate:
detectors must reproduce documented human-vs-LLM gaps).

Writes reports/calibration/march-baselines.md.
"""

import json
from pathlib import Path

from metanovel.evals.runner import analyze

REPO = Path(__file__).resolve().parents[1]

BASELINES = {
    "B5-C0 claude LitRPG (2939w)": REPO
    / "runs"
    / "20260315T083038Z-B5-C0-oneshot_writer-claude-4f4f47db"
    / "final"
    / "chapter.txt",
    "N1 'Margin of Error' ch1 (3292w)": REPO
    / "runs"
    / "20260315T092929Z-N1-NOVEL-novel_planner-claude__novel_chapter_writer-claude__novel_world_state_keeper-gemini__novel_critic_consistency-gemini__novel_revision_writer-claude-5d7ac7fc"
    / "raw"
    / "chapter-01-novel_chapter_writer.output.txt",
}

KEY_METRICS = [
    "sentence_length_std",
    "sentence_length_cv",
    "emotion_word_density",
    "sensory_word_density",
    "distinct_2",
    "dialogue_ratio",
]

bands = json.loads((REPO / "reports" / "calibration" / "reference-bands.json").read_text(encoding="utf-8"))


def band_for(metric: str):
    return bands.get("combined", {}).get("metric_bands", {}).get(metric)


def detector_band_for(detector_id: str):
    return bands.get("combined", {}).get("detector_rate_bands", {}).get(detector_id)


lines = [
    "# March 2026 LLM baselines vs human reference bands",
    "",
    "Phase 1 gate evidence. `[p10-p90]` = human band (combined corpus).",
    "OUT = outside the human band in the direction the failure-mode literature predicts.",
    "",
]

for label, path in BASELINES.items():
    text = path.read_text(encoding="utf-8", errors="replace")
    report = analyze(text)
    md = report.metrics.model_dump()
    lines.append(f"## {label}")
    lines.append("")
    lines.append("| Metric | LLM value | Human p50 [p10-p90] | Verdict |")
    lines.append("|---|---|---|---|")
    for metric in KEY_METRICS:
        val = md.get(metric)
        b = band_for(metric)
        if val is None or b is None:
            continue
        p10, p50, p90 = b.get("p10"), b.get("p50"), b.get("p90")
        verdict = "in band"
        if p10 is not None and val < p10:
            verdict = "OUT (below p10)"
        elif p90 is not None and val > p90:
            verdict = "OUT (above p90)"
        lines.append(f"| {metric} | {val:.4f} | {p50:.4f} [{p10:.4f}-{p90:.4f}] | {verdict} |")
    per_kw = 1000.0 / max(md.get("word_count", 1), 1)
    rates: dict[str, float] = {}
    for f in report.findings:
        rates[f.detector_id] = rates.get(f.detector_id, 0.0) + per_kw
    lines.append("")
    lines.append("| Detector | LLM rate /1000w | Human p50 [p10-p90] | Verdict |")
    lines.append("|---|---|---|---|")
    for det_id, rate in sorted(rates.items()):
        b = detector_band_for(det_id)
        if b is None:
            lines.append(f"| {det_id} | {rate:.2f} | (no band) | - |")
            continue
        p10, p50, p90 = b.get("p10", 0.0), b.get("p50", 0.0), b.get("p90", 0.0)
        verdict = "OUT (above p90)" if rate > p90 else "in band"
        lines.append(f"| {det_id} | {rate:.2f} | {p50:.2f} [{p10:.2f}-{p90:.2f}] | {verdict} |")
    lines.append("")

out = REPO / "reports" / "calibration" / "march-baselines.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
