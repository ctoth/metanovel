"""Score any text file against the Layer A harness + human reference bands.

Usage: uv run python scripts/score_text.py <path> [--band-group thrawn|public-domain|combined]
"""

import argparse
import json
from pathlib import Path

from metanovel.evals.runner import analyze

REPO = Path(__file__).resolve().parents[1]

KEY_METRICS = [
    "sentence_length_std",
    "sentence_length_cv",
    "emotion_word_density",
    "sensory_word_density",
    "distinct_2",
    "dialogue_ratio",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--band-group", default="thrawn", choices=["thrawn", "public-domain", "combined"])
    args = ap.parse_args()

    bands_doc = json.loads(
        (REPO / "reports" / "calibration" / "reference-bands.json").read_text(encoding="utf-8")
    )
    group = (
        bands_doc["combined"]
        if args.band_group == "combined"
        else bands_doc["groups"][args.band_group]
    )
    metric_bands = group.get("metric_bands", {})
    det_bands = group.get("detector_rate_bands", {})

    text = Path(args.path).read_text(encoding="utf-8", errors="replace")
    report = analyze(text)
    md = report.metrics.model_dump()

    print(f"== {args.path} vs '{args.band_group}' bands ==")
    for metric in KEY_METRICS:
        val, b = md.get(metric), metric_bands.get(metric)
        if val is None or b is None:
            continue
        flag = ""
        if b.get("p10") is not None and val < b["p10"]:
            flag = "  << below p10"
        elif b.get("p90") is not None and val > b["p90"]:
            flag = "  >> above p90"
        print(f"{metric:26s} {val:8.4f}  human p50 {b['p50']:.4f} [{b['p10']:.4f}-{b['p90']:.4f}]{flag}")

    per_kw = 1000.0 / max(md.get("word_count", 1), 1)
    rates: dict[str, float] = {}
    for f in report.findings:
        rates[f.detector_id] = rates.get(f.detector_id, 0.0) + per_kw
    print("-- detector rates /1000w --")
    for det_id, rate in sorted(rates.items()):
        b = det_bands.get(det_id)
        band = f"human p50 {b['p50']:.2f} [{b['p10']:.2f}-{b['p90']:.2f}]" if b else "(no band)"
        flag = "  >> above p90" if b and rate > b.get("p90", float("inf")) else ""
        print(f"{det_id:6s} {rate:6.2f}  {band}{flag}")


if __name__ == "__main__":
    main()
