"""Score the H-program ablation arms and emit the scorecard (paper §6.1, H1-H7).

Per arm: run outcome, Layer A metrics vs Thrawn bands, anti-pattern findings,
final-ledger check severities, promise payoff statistics, echo score of the last
chapter against the earlier ones. H7: a single holistic judge score per manuscript
(one live LLM call each) vs the hybrid stack — compared on how each ranks the arms.

Usage: uv run python scripts/score_h_program.py [--skip-holistic]
Writes reports/h-program-scorecard.md.
"""

import argparse
import json
import re
from pathlib import Path

from metanovel.evals.runner import analyze
from metanovel.evals.echo import EchoIndex

REPO = Path(__file__).resolve().parents[1]
ARMS = ["FULL", "H1-fixed", "H2-nograph", "H3-nostate", "H5-nodiscourse", "H6-norevision"]
RUNS = REPO / "runs" / "h-program"

HOLISTIC_PROMPT = """Rate the following novella excerpt-set as a work of fiction on a
single 1-10 scale (10 = publishable-quality). Reply with ONLY a JSON object:
{"score": <number>, "one_line_reason": "<short>"}

<novella>
%s
</novella>"""


def arm_stats(arm: str) -> dict | None:
    rd = RUNS / arm
    ms = rd / "final" / "manuscript.md"
    if not ms.exists():
        return None
    text = ms.read_text(encoding="utf-8", errors="replace")
    rep = analyze(text)
    md = rep.metrics.model_dump()
    words = md.get("word_count", 0)

    # Chapter files for echo trajectory (last chapter vs the rest).
    chapters = sorted((rd / "final").glob("ch_*.txt"))
    echo_last = None
    if len(chapters) >= 2:
        idx = EchoIndex()
        for ch in chapters[:-1]:
            idx.add_text(ch.read_text(encoding="utf-8", errors="replace"))
        from metanovel.evals.echo import echo_score

        echo_last = round(
            echo_score(chapters[-1].read_text(encoding="utf-8", errors="replace"), idx), 4
        )

    # Final ledger check severities (if the arm ran state).
    errors = warnings = None
    checks = sorted((rd / "artifacts").glob("ch_*.checks.json"))
    if checks:
        data = json.loads(checks[-1].read_text(encoding="utf-8"))
        errors = sum(1 for f in data if f.get("severity") == "error")
        warnings = sum(1 for f in data if f.get("severity") == "warning")

    # Promise payoff stats.
    paid = open_ = triggered = None
    pfiles = sorted((rd / "artifacts").glob("ch_*.promises.json"))
    if pfiles:
        pool = json.loads(pfiles[-1].read_text(encoding="utf-8")).get("promises", [])
        paid = sum(1 for p in pool if p.get("status") == "paid")
        triggered = sum(1 for p in pool if p.get("status") == "triggered")
        open_ = sum(1 for p in pool if p.get("status") == "open")

    per_kw = 1000.0 / max(words, 1)
    return {
        "arm": arm,
        "words": words,
        "chapters": len(chapters),
        "findings_per_kw": round(len(rep.findings) * per_kw, 2),
        "distinct_2": round(md.get("distinct_2", 0), 3),
        "sensory": round(md.get("sensory_word_density", 0), 4),
        "dialogue": round(md.get("dialogue_ratio", 0), 2),
        "echo_last_ch": echo_last,
        "check_errors": errors,
        "check_warnings": warnings,
        "promises_paid": paid,
        "promises_triggered": triggered,
        "promises_open": open_,
        "text": text,
    }


def holistic_scores(stats: list[dict]) -> dict[str, float]:
    from metanovel.adapters import ClaudeAdapter

    adapter = ClaudeAdapter(working_dir=str(REPO))
    out: dict[str, float] = {}
    for s in stats:
        # Anonymize lightly: strip nothing (same premise across arms), truncate to
        # ~6000 words to keep the judge call bounded and comparable across arms.
        sample = " ".join(s["text"].split()[:6000])
        res = adapter.run(HOLISTIC_PROMPT % sample, timeout_s=240)
        try:
            m = re.search(r"\{.*\}", res.text, re.DOTALL)
            out[s["arm"]] = float(json.loads(m.group(0))["score"]) if m else float("nan")
        except Exception:
            out[s["arm"]] = float("nan")
    adapter.close()
    return out


def hybrid_rank_key(s: dict) -> tuple:
    """Hybrid stack ordering: fewer craft findings, healthier distinct-2, fewer check
    errors, better promise payoff discipline. Deterministic, documented, crude — the
    point of H7 is comparing THIS ordering against a single holistic score."""
    return (
        s["findings_per_kw"],
        -(s["distinct_2"]),
        s["check_errors"] if s["check_errors"] is not None else 0,
        -(s["promises_paid"] or 0),
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-holistic", action="store_true")
    args = ap.parse_args()

    stats = [s for s in (arm_stats(a) for a in ARMS) if s]
    missing = [a for a in ARMS if not any(s["arm"] == a for s in stats)]

    lines = [
        "# H-program scorecard (novella scale, one seed — directional)",
        "",
        "Arms share one premise (Edge of Charted Space), 15K-word target, FULL minus one",
        "layer each (experiments/h-program/README.md documents approximations; H4 not run",
        "— character agents unbuilt).",
        "",
    ]
    if missing:
        lines.append(f"MISSING/INCOMPLETE ARMS: {', '.join(missing)}")
        lines.append("")
    lines.append(
        "| arm | words | ch | findings/kw | distinct-2 | sensory | dialogue | echo(last) "
        "| chk err | chk warn | prm paid/trig/open |"
    )
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for s in stats:
        prm = (
            f"{s['promises_paid']}/{s['promises_triggered']}/{s['promises_open']}"
            if s["promises_paid"] is not None
            else "-"
        )
        lines.append(
            f"| {s['arm']} | {s['words']} | {s['chapters']} | {s['findings_per_kw']} | "
            f"{s['distinct_2']} | {s['sensory']} | {s['dialogue']} | "
            f"{s['echo_last_ch'] if s['echo_last_ch'] is not None else '-'} | "
            f"{s['check_errors'] if s['check_errors'] is not None else '-'} | "
            f"{s['check_warnings'] if s['check_warnings'] is not None else '-'} | {prm} |"
        )

    hybrid_order = [s["arm"] for s in sorted(stats, key=hybrid_rank_key)]
    lines += ["", f"**Hybrid-stack ranking (best first):** {' > '.join(hybrid_order)}"]

    if not args.skip_holistic:
        holo = holistic_scores(stats)
        holo_order = sorted(holo, key=lambda a: -holo[a])
        lines += [
            "",
            "## H7: holistic single-judge vs hybrid stack",
            "",
            "| arm | holistic 1-10 |",
            "|---|---|",
        ]
        lines += [f"| {a} | {holo[a]} |" for a in holo_order]
        lines += [
            "",
            f"**Holistic ranking:** {' > '.join(holo_order)}",
            "",
            "Agreement/disagreement between the two rankings is the H7 observation "
            "(one seed — directional only).",
        ]

    out = REPO / "reports" / "h-program-scorecard.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
