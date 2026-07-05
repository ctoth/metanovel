"""R1 scoring: compare the control and perturbed arms and write reports/r1/scorecard.md.

Three numbers matter (build-plan §6 R1 / §8 Phase-2 gate):
  1. Planted-error RECALL — how many of the hand-authored continuity errors the symbolic
     checks actually fired on, split by detectability (structured vs the free-text honest
     floor) and by error_class. This is the de-risk verdict.
  2. FALSE POSITIVES — findings in the CONTROL arm (unmodified text). Every one is either a
     genuine Zahn inconsistency or an extraction/checker artifact; all need manual triage.
  3. UNATTRIBUTED findings in the perturbed arm — fired, but not matched to any plant
     (candidate false positives or real inconsistencies).

Matching heuristic (deliberately transparent, tuned for review not for a headline number):
a planted error is DETECTED if some perturbed-arm finding is near the right chapter AND
names the subject AND mentions either the expected predicate or the injected value word.
Weaker overlaps are reported as NEAR_MISS with the finding text, for a human to adjudicate
— the scorer never hides a partial match behind a pass/fail bit.

Run (PowerShell):
    Set-Location C:\\Users\\Q\\code\\metanovel
    uv run python scripts/r1_score.py --control runs/r1/control --perturbed runs/r1/perturbed
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PERTURBATIONS = REPO / "experiments" / "r1" / "perturbations.json"
DEFAULT_OUT = REPO / "reports" / "r1" / "scorecard.md"

_TOKEN = re.compile(r"[a-z0-9]+")


def _tokens(text: str, min_len: int = 3) -> set[str]:
    return {t for t in _TOKEN.findall(text.lower()) if len(t) >= min_len}


def injected_tokens(original: str, perturbed: str) -> set[str]:
    """Distinctive words the perturbation INTRODUCED (present in perturbed, absent in
    original) — e.g. {'admiral'}, {'judicator'}, {'wayland'}, {'general'}. A strong,
    precise signal that a finding is about the planted change rather than a coincidence."""
    return _tokens(perturbed) - _tokens(original)


@dataclass
class Match:
    status: str  # DETECTED | NEAR_MISS | MISSED
    findings: list[dict] = field(default_factory=list)  # matched finding dicts (for review)


def _finding_haystack(finding: dict) -> str:
    return (finding.get("note", "") + " " + " ".join(finding.get("subjects", []))).lower()


def _chapter_of(finding: dict) -> int | None:
    st = finding.get("story_time")
    if isinstance(st, dict) and st.get("chapter_index") is not None:
        return st["chapter_index"]
    return finding.get("chapter_index")


def match_perturbation(pert: dict, perturbed_findings: list[dict], proximity: int) -> Match:
    """Classify a single planted error against the perturbed-arm findings."""
    subj_tokens = _tokens(pert["expected_subject_hint"])
    pred = pert["expected_predicate"].lower()
    inj = injected_tokens(pert["original_snippet"], pert["perturbed_snippet"])
    anchor_chaps = {pert["chapter_index"], pert.get("establishes_chapter_index", pert["chapter_index"])}

    detected: list[dict] = []
    near: list[dict] = []
    for f in perturbed_findings:
        hay = _finding_haystack(f)
        subj_hit = any(t in hay for t in subj_tokens)
        pred_hit = pred in hay
        inj_hit = any(t in hay for t in inj)
        fchap = _chapter_of(f)
        chap_hit = fchap is not None and any(abs(fchap - c) <= proximity for c in anchor_chaps)

        if chap_hit and subj_hit and (pred_hit or inj_hit):
            detected.append(f)
        elif (subj_hit and (pred_hit or inj_hit)) or (chap_hit and subj_hit) or inj_hit:
            near.append(f)

    if detected:
        return Match("DETECTED", detected)
    if near:
        return Match("NEAR_MISS", near)
    return Match("MISSED", [])


def _load_summary(run_dir: Path) -> dict:
    path = run_dir / "summary.json"
    if not path.exists():
        raise SystemExit(f"no summary.json in {run_dir} — run r1_run.py for that arm first.")
    return json.loads(path.read_text(encoding="utf-8"))


def _pct(n: int, d: int) -> str:
    return f"{(100 * n / d):.0f}%" if d else "n/a"


def score(control_dir: Path, perturbed_dir: Path, proximity: int) -> dict:
    control = _load_summary(control_dir)
    perturbed = _load_summary(perturbed_dir)
    perts = json.loads(PERTURBATIONS.read_text(encoding="utf-8"))["perturbations"]

    # Only score plants whose chapter was actually run in the perturbed arm.
    ran = set(perturbed.get("chapters_completed", []))
    scored = [p for p in perts if p["chapter_index"] in ran]

    perturbed_findings = perturbed.get("findings", [])
    matches: dict[str, Match] = {p["id"]: match_perturbation(p, perturbed_findings, proximity) for p in scored}

    matched_finding_ids = {id(f) for m in matches.values() for f in m.findings}
    unattributed = [f for f in perturbed_findings if id(f) not in matched_finding_ids]

    return {
        "control": control,
        "perturbed": perturbed,
        "proximity": proximity,
        "scored": scored,
        "matches": matches,
        "control_false_positives": control.get("findings", []),
        "unattributed": unattributed,
    }


# --------------------------------------------------------------------------- #
# Scorecard rendering
# --------------------------------------------------------------------------- #


def _recall_line(label: str, items: list[dict], matches: dict[str, Match]) -> str:
    n = len(items)
    det = sum(1 for p in items if matches[p["id"]].status == "DETECTED")
    near = sum(1 for p in items if matches[p["id"]].status == "NEAR_MISS")
    return f"| {label} | {det}/{n} ({_pct(det, n)}) | {near} | {n - det - near} |"


def render(result: dict) -> str:
    matches: dict[str, Match] = result["matches"]
    scored: list[dict] = result["scored"]
    control = result["control"]
    perturbed = result["perturbed"]

    structured = [p for p in scored if p["detectability"] == "structured"]
    free_text = [p for p in scored if p["detectability"] == "free_text"]
    classes = sorted({p["error_class"] for p in scored})

    L: list[str] = []
    L.append("# R1 scale de-risk scorecard")
    L.append("")
    L.append(f"- Control arm: chapters {control.get('chapters_completed')} — "
             f"{control['final_ledger_stats']['n_facts']} facts, "
             f"triple fill {control['final_ledger_stats']['triple_fill_rate']:.0%}")
    L.append(f"- Perturbed arm: chapters {perturbed.get('chapters_completed')} — "
             f"{perturbed['final_ledger_stats']['n_facts']} facts, "
             f"triple fill {perturbed['final_ledger_stats']['triple_fill_rate']:.0%}")
    L.append(f"- Chapter-proximity tolerance for a match: +/-{result['proximity']}")
    L.append(f"- Planted errors scored (chapter within the run): {len(scored)}")
    L.append("")

    L.append("## Recall (the de-risk verdict)")
    L.append("")
    L.append("| Cohort | Detected | Near-miss | Missed |")
    L.append("|---|---|---|---|")
    L.append(_recall_line("ALL", scored, matches))
    L.append(_recall_line("structured (checker COULD catch)", structured, matches))
    L.append(_recall_line("free_text (honest recall floor)", free_text, matches))
    for cls in classes:
        L.append(_recall_line(f"class: {cls}", [p for p in scored if p["error_class"] == cls], matches))
    L.append("")

    L.append("## Per-plant detail")
    L.append("")
    L.append("| id | class | detect | chapter | status | matched finding(s) |")
    L.append("|---|---|---|---|---|---|")
    for p in scored:
        m = matches[p["id"]]
        notes = " ; ".join(
            f"[{f.get('check_id', '?')}] {f.get('note', '')[:160]}" for f in m.findings
        ) or "—"
        notes = notes.replace("|", "\\|").replace("\n", " ")
        L.append(f"| {p['id']} | {p['error_class']} | {p['detectability']} | "
                 f"{p['chapter_index']} | {m.status} | {notes} |")
    L.append("")

    fps = result["control_false_positives"]
    L.append(f"## False positives — control arm ({len(fps)})")
    L.append("")
    L.append("Findings on UNMODIFIED text. Each is a genuine Zahn inconsistency or an "
             "extraction/checker artifact; triage manually.")
    L.append("")
    if fps:
        L.append("| chapter | check_id | severity | subjects | note |")
        L.append("|---|---|---|---|---|")
        for f in fps:
            note = f.get("note", "")[:180].replace("|", "\\|").replace("\n", " ")
            L.append(f"| {f.get('chapter_index', '?')} | {f.get('check_id', '?')} | "
                     f"{f.get('severity', '?')} | {','.join(f.get('subjects', []))} | {note} |")
    else:
        L.append("_None — clean control arm._")
    L.append("")

    ua = result["unattributed"]
    L.append(f"## Unattributed findings — perturbed arm ({len(ua)})")
    L.append("")
    L.append("Fired in the perturbed arm but not matched to any plant (candidate false "
             "positives or real inconsistencies). Review alongside the control-arm list.")
    L.append("")
    if ua:
        L.append("| chapter | check_id | severity | subjects | note |")
        L.append("|---|---|---|---|---|")
        for f in ua:
            note = f.get("note", "")[:180].replace("|", "\\|").replace("\n", " ")
            L.append(f"| {f.get('chapter_index', '?')} | {f.get('check_id', '?')} | "
                     f"{f.get('severity', '?')} | {','.join(f.get('subjects', []))} | {note} |")
    else:
        L.append("_None._")
    L.append("")

    L.append("## Reading the result")
    L.append("")
    L.append("- The structured-cohort recall is the number that decides the R1 gate: it is "
             "the recall the FACTTRACK triple checker achieves at real novel length. The "
             "free_text cohort should approach zero by construction (checks/facts.py) — a "
             "non-zero free_text recall means an incidental catch, not a checker capability.")
    L.append("- A low structured recall with high triple fill implicates the CHECKER or "
             "cross-chapter entity-id INSTABILITY (the same character getting different "
             "subject.ids across chapters, so contradictions never pair up). A low fill "
             "rate implicates the EXTRACTOR. The per-plant near-misses tell you which.")
    L.append("- Control-arm false positives set the precision ceiling: many FPs make the "
             "checker unusable as an inline gate regardless of recall.")
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Score R1 control vs perturbed arms.")
    ap.add_argument("--control", required=True, help="control arm run dir")
    ap.add_argument("--perturbed", required=True, help="perturbed arm run dir")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="scorecard.md path")
    ap.add_argument("--proximity", default=1, type=int, help="chapter-proximity tolerance")
    args = ap.parse_args()

    result = score(Path(args.control), Path(args.perturbed), args.proximity)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(result), encoding="utf-8")

    matches: dict[str, Match] = result["matches"]
    scored = result["scored"]
    det = sum(1 for p in scored if matches[p["id"]].status == "DETECTED")
    print(f"Scored {len(scored)} plants: {det} detected "
          f"({_pct(det, len(scored))} recall), "
          f"{len(result['control_false_positives'])} control false positives, "
          f"{len(result['unattributed'])} unattributed perturbed findings.")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
