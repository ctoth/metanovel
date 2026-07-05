"""R1 scale de-risk: run the forward extraction + symbolic-check pipeline over a real
novel span (Heir to the Empire, chapters 1..N), one arm at a time.

Two arms (build-plan §6 R1, §8 Phase-2 gate "planted-error recall at full-novel length"):
  control    — original chapters, unmodified. Any finding here is a FALSE POSITIVE.
  perturbed  — the same chapters with `experiments/r1/perturbations.json` planted errors
               applied (exact-substring replacement; fails loud if a snippet is missing).

Per chapter the pipeline: strip front-matter -> (perturbed arm) apply plants ->
extract_chapter (ClaudeAdapter, dependency-injected) -> apply to the ledger -> accumulate
item-state history -> check_all -> write a per-chapter JSON snapshot + a flushed progress
line. Resumable: a chapter whose `chapter-NN.json` already exists in the out dir is skipped
and its persisted ledger is reloaded, so an interrupted run restarts idempotently. The
lead session runs the full 16-chapter arms in the background; this script is the worker.

Run (PowerShell — the ward hook blocks bare `python` in Bash):
    Set-Location C:\\Users\\Q\\code\\metanovel
    uv run python scripts/r1_run.py --arm perturbed --chapters 3 --out runs/r1/perturbed/
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

from metanovel.adapters.claude import ClaudeAdapter
from metanovel.artifacts.common import EntityRef, StoryTime
from metanovel.artifacts.state import ItemState, WorldStateLedger
from metanovel.checks.runner import check_all
from metanovel.extraction import ExtractionResult, apply, extract_chapter

REPO = Path(__file__).resolve().parent.parent
CHAPTER_DIR = REPO / "thrawn_markdown" / "heir-to-the-empire"
PERTURBATIONS = REPO / "experiments" / "r1" / "perturbations.json"


# --------------------------------------------------------------------------- #
# Chapter loading (front-matter strip mirrors scripts/calibrate_corpus.py)
# --------------------------------------------------------------------------- #


def strip_frontmatter(text: str) -> str:
    """Drop the markdown heading, `- key: value` bullet block, and CHAPTER/number lines
    that precede a Thrawn chapter's prose. Identical policy to calibrate_corpus so the
    stripped body (and thus every planted snippet's substring position) is consistent."""
    lines = text.splitlines()
    out: list[str] = []
    started = False
    for line in lines:
        s = line.strip()
        if not started:
            if not s:
                continue
            if s.startswith("#") or s.startswith("- ") or s.startswith("* "):
                continue
            if s.upper() == "CHAPTER" or re.fullmatch(r"[0-9]+", s):
                continue
            started = True
        out.append(line)
    return "\n".join(out).strip()


def load_chapter_body(chapter_file: str) -> str:
    path = CHAPTER_DIR / chapter_file
    if not path.exists():
        raise SystemExit(f"chapter file not found: {path}")
    return strip_frontmatter(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# Perturbations
# --------------------------------------------------------------------------- #


def load_perturbations() -> tuple[dict, list[dict]]:
    data = json.loads(PERTURBATIONS.read_text(encoding="utf-8"))
    return data, data["perturbations"]


def apply_perturbations(body: str, perts: list[dict]) -> tuple[str, list[str]]:
    """Apply every perturbation for one chapter via exact-substring replacement.

    Fails loud (SystemExit) if a perturbation's `original_snippet` is not a substring of
    the stripped chapter body — a stale snippet must never silently no-op (build-plan A9).
    Returns the modified body and the list of applied perturbation ids.
    """
    applied: list[str] = []
    for p in perts:
        original = p["original_snippet"]
        if original not in body:
            raise SystemExit(
                f"perturbation {p['id']}: original_snippet not found in "
                f"{p['chapter_file']} (stripped). Snippet: {original!r}"
            )
        body = body.replace(original, p["perturbed_snippet"], 1)
        applied.append(p["id"])
    return body, applied


# --------------------------------------------------------------------------- #
# Item-state history (feeds SCORE monotonicity check)
# --------------------------------------------------------------------------- #


def observe_item_states(
    histories: dict[str, list[tuple[StoryTime, ItemState]]],
    result: ExtractionResult,
    story_time: StoryTime,
) -> None:
    """Append this chapter's item-state observations to the cumulative per-entity history.

    The ledger only retains an entity's CURRENT item_state; the monotonicity checker needs
    the ordered sequence, so we accumulate it here across chapters from the extraction's
    transitions and any new entity that arrives already carrying a state.
    """
    for record in result.entity_updates.new_entities:
        if record.item_state is not None:
            at = record.first_seen or story_time
            histories.setdefault(record.entity.id, []).append((at, record.item_state))
    for t in result.entity_updates.item_state_transitions:
        histories.setdefault(t.entity_id, []).append((t.at or story_time, t.to_state))


def _serialize_histories(
    histories: dict[str, list[tuple[StoryTime, ItemState]]],
) -> dict:
    return {
        eid: [[st.model_dump(), state.value] for st, state in seq]
        for eid, seq in histories.items()
    }


def _deserialize_histories(
    raw: dict,
) -> dict[str, list[tuple[StoryTime, ItemState]]]:
    return {
        eid: [(StoryTime(**st), ItemState(state)) for st, state in seq]
        for eid, seq in raw.items()
    }


# --------------------------------------------------------------------------- #
# Ledger stats
# --------------------------------------------------------------------------- #


def triple_fill_rate(ledger: WorldStateLedger) -> float:
    if not ledger.facts:
        return 0.0
    filled = sum(1 for f in ledger.facts if f.predicate is not None and f.value is not None)
    return filled / len(ledger.facts)


def ledger_stats(ledger: WorldStateLedger) -> dict:
    filled = sum(1 for f in ledger.facts if f.predicate is not None and f.value is not None)
    return {
        "n_facts": len(ledger.facts),
        "n_facts_with_triple": filled,
        "triple_fill_rate": round(triple_fill_rate(ledger), 4),
        "n_entities": len(ledger.entities),
        "n_character_knowledge": len(ledger.character_knowledge),
        "n_character_affect": len(ledger.character_affect),
    }


def cast_hint_from_ledger(ledger: WorldStateLedger) -> list[EntityRef]:
    """Feed known entity refs back to the extractor so it REUSES ids across chapters.

    Cross-chapter contradiction detection compares fact `subject.id` equality; without a
    stable id the same character extracted in ch1 and ch13 gets two ids and never contradicts.
    This is the single biggest R1 risk (build-plan §6 R1) and the cast hint is the mitigation.
    """
    return [e.entity.model_copy(deep=True) for e in ledger.entities]


# --------------------------------------------------------------------------- #
# Persistence / resume
# --------------------------------------------------------------------------- #


def chapter_snapshot_path(out: Path, k: int) -> Path:
    return out / f"chapter-{k:02d}.json"


def ledger_path(out: Path, k: int) -> Path:
    return out / f"ledger-{k:02d}.json"


def histories_path(out: Path, k: int) -> Path:
    return out / f"item-histories-{k:02d}.json"


def contiguous_completed_prefix(out: Path, n: int) -> int:
    """Largest M such that chapter-01..chapter-MM snapshots all exist (0 if none)."""
    m = 0
    for k in range(1, n + 1):
        if chapter_snapshot_path(out, k).exists():
            m = k
        else:
            break
    return m


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #


def build_adapter(model: str | None) -> ClaudeAdapter:
    # working_dir = repo so the Claude CLI resolves relative paths against the project.
    return ClaudeAdapter(model=model, working_dir=str(REPO))


def run(args: argparse.Namespace) -> None:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    data, all_perts = load_perturbations()
    perts_by_chapter: dict[int, list[dict]] = {}
    if args.arm == "perturbed":
        for p in all_perts:
            perts_by_chapter.setdefault(p["chapter_index"], []).append(p)

    chapter_files: dict[str, str] = data["chapter_files"]

    ledger = WorldStateLedger()
    histories: dict[str, list[tuple[StoryTime, ItemState]]] = {}

    resume_from = contiguous_completed_prefix(out, args.chapters)
    if resume_from > 0:
        lp, hp = ledger_path(out, resume_from), histories_path(out, resume_from)
        if lp.exists() and hp.exists():
            ledger = WorldStateLedger.from_json_file(lp)
            histories = _deserialize_histories(json.loads(hp.read_text(encoding="utf-8")))
            print(f"[resume] chapters 1..{resume_from} already done; reloaded ledger "
                  f"({len(ledger.facts)} facts, {len(ledger.entities)} entities).", flush=True)
        else:
            print(f"[resume] snapshots through {resume_from} exist but ledger/histories "
                  f"missing; restarting from scratch.", flush=True)
            resume_from = 0

    adapter = build_adapter(args.model)
    try:
        for k in range(resume_from + 1, args.chapters + 1):
            if chapter_snapshot_path(out, k).exists():
                print(f"[skip] chapter {k} snapshot exists.", flush=True)
                continue
            chapter_file = chapter_files[str(k)]
            body = load_chapter_body(chapter_file)
            applied: list[str] = []
            if args.arm == "perturbed" and k in perts_by_chapter:
                body, applied = apply_perturbations(body, perts_by_chapter[k])

            story_time = StoryTime(chapter_index=k)
            t0 = time.time()
            result = extract_chapter(
                adapter,
                body,
                story_time,
                prior_state=ledger,
                cast_hint=cast_hint_from_ledger(ledger),
                timeout_s=args.timeout,
            )
            ledger = apply(ledger, result)
            observe_item_states(histories, result, story_time)

            findings = check_all(
                ledger=ledger,
                item_histories=histories,
                current_chapter=k,
            )
            elapsed = time.time() - t0

            snapshot = {
                "arm": args.arm,
                "chapter_index": k,
                "chapter_file": chapter_file,
                "perturbations_applied": applied,
                "word_count": len(body.split()),
                "chapter_facts": len(result.new_facts),
                "chapter_entities": len(result.entity_updates.new_entities),
                "ledger_stats": ledger_stats(ledger),
                "findings": [f.model_dump() for f in findings],
                "extraction_notes": result.extraction_notes,
                "elapsed_s": round(elapsed, 1),
            }
            chapter_snapshot_path(out, k).write_text(
                json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            ledger.to_json_file(ledger_path(out, k))
            histories_path(out, k).write_text(
                json.dumps(_serialize_histories(histories), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )

            print(
                f"[ch {k:02d}] {chapter_file} | {elapsed:5.1f}s | "
                f"+{len(result.new_facts)} facts (fill {triple_fill_rate(ledger):.0%}) | "
                f"{len(findings)} findings"
                + (f" | planted: {','.join(applied)}" if applied else ""),
                flush=True,
            )
    finally:
        adapter.close()

    # Final summary over whatever range completed.
    completed = [k for k in range(1, args.chapters + 1) if chapter_snapshot_path(out, k).exists()]
    all_findings: list[dict] = []
    for k in completed:
        snap = json.loads(chapter_snapshot_path(out, k).read_text(encoding="utf-8"))
        for f in snap["findings"]:
            all_findings.append({"chapter_index": k, **f})
    summary = {
        "arm": args.arm,
        "chapters_requested": args.chapters,
        "chapters_completed": completed,
        "final_ledger_stats": ledger_stats(ledger),
        "total_findings": len(all_findings),
        "findings": all_findings,
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"[done] arm={args.arm} chapters={completed} | "
        f"{summary['final_ledger_stats']['n_facts']} facts "
        f"(fill {summary['final_ledger_stats']['triple_fill_rate']:.0%}) | "
        f"{len(all_findings)} findings total. Wrote {out / 'summary.json'}",
        flush=True,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="R1 scale de-risk pipeline runner.")
    ap.add_argument("--arm", required=True, choices=["control", "perturbed"])
    ap.add_argument("--chapters", required=True, type=int, help="run chapters 1..N")
    ap.add_argument("--out", required=True, help="output run directory")
    ap.add_argument("--model", default=None, help="Claude model id (default: adapter default)")
    ap.add_argument("--timeout", default=300.0, type=float, help="per-segment adapter timeout (s)")
    return ap.parse_args(argv)


def main() -> None:
    args = parse_args()
    if args.chapters < 1 or args.chapters > 16:
        raise SystemExit("--chapters must be in 1..16 (perturbations cover ch1-16)")
    run(args)


if __name__ == "__main__":
    sys.exit(main())
