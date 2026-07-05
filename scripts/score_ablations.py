"""Score all ablation manuscripts: Layer A findings + key metrics per condition.

Writes reports/ablation-2026-07-05.md.
"""

import json
from pathlib import Path

from metanovel.evals.runner import analyze

REPO = Path(__file__).resolve().parents[1]

bands_doc = json.loads(
    (REPO / "reports" / "calibration" / "reference-bands.json").read_text(encoding="utf-8")
)
BANDS = bands_doc["groups"]["thrawn"]["metric_bands"]

rows = []
for item in ("B5", "B10"):
    for cond in ("C0", "C1", "C2", "C3", "C4"):
        path = REPO / "runs" / f"ablation-{item}-{cond}" / "final" / "manuscript.md"
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rep = analyze(text)
        md = rep.metrics.model_dump()
        words = md.get("word_count", 0)
        per_kw = 1000.0 / max(words, 1)
        finding_rate = len(rep.findings) * per_kw
        sig = sum(1 for f in rep.findings if f.detector_id == "T1.6") * per_kw
        cliche = sum(1 for f in rep.findings if f.detector_id == "T1.5") * per_kw
        rows.append(
            {
                "item": item,
                "cond": cond,
                "words": words,
                "findings_per_kw": round(finding_rate, 2),
                "T1.6_sig": round(sig, 2),
                "T1.5_cliche": round(cliche, 2),
                "sent_std": round(md.get("sentence_length_std", 0), 1),
                "emotion_dens": round(md.get("emotion_word_density", 0), 4),
                "sensory_dens": round(md.get("sensory_word_density", 0), 4),
                "dialogue": round(md.get("dialogue_ratio", 0), 2),
            }
        )

lines = [
    "# C0-C4 ablation scores (Layer A) — 2026-07-05",
    "",
    "FULL-condition shakedown reference: 2450 words, 0 findings. Thrawn-register human",
    "bands: sensory p50 0.011 [0.007-0.015]; emotion p50 0.0014; dialogue p50 0.40.",
    "",
    "| item | cond | words | findings/kw | T1.6 sig | T1.5 cliche | sent_std | emotion | sensory | dialogue |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
for r in rows:
    lines.append(
        f"| {r['item']} | {r['cond']} | {r['words']} | {r['findings_per_kw']} | "
        f"{r['T1.6_sig']} | {r['T1.5_cliche']} | {r['sent_std']} | {r['emotion_dens']} | "
        f"{r['sensory_dens']} | {r['dialogue']} |"
    )

out = REPO / "reports" / "ablation-2026-07-05.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
