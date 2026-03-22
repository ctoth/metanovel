from __future__ import annotations

import argparse
import sys
from pathlib import Path

from metanovel.adapters import ClaudeAdapter, GeminiAdapter, CodexAdapter
from metanovel.orchestrator import Orchestrator
from metanovel.prompts import load_benchmark_item


ADAPTERS = {
    "claude": ClaudeAdapter,
    "gemini": GeminiAdapter,
    "codex": CodexAdapter,
}

BENCHMARKS_PATH = Path(__file__).parent.parent.parent / "experiments" / "chapter-benchmark-items.md"


def cmd_smoke(args):
    adapter_cls = ADAPTERS[args.backend]
    adapter = adapter_cls()
    result = adapter.run("Reply with exactly: SMOKE_OK", timeout_s=30)
    if result.exit_code == 0 and "SMOKE_OK" in result.stdout:
        print(f"{args.backend}: PASS ({result.duration_s:.1f}s)")
    else:
        print(f"{args.backend}: FAIL (exit={result.exit_code})")
        if result.stderr:
            print(f"  stderr: {result.stderr[:200]}")
        sys.exit(1)


def cmd_run(args):
    benchmarks = Path(args.benchmarks) if args.benchmarks else BENCHMARKS_PATH
    item = load_benchmark_item(args.benchmark, benchmarks)
    adapter = ADAPTERS[args.backend]()
    runs_dir = Path(args.runs_dir)

    orch = Orchestrator(
        runs_dir=runs_dir,
        adapter=adapter,
        condition=args.condition,
        benchmark_item=item,
    )
    run_dir = orch.run()
    print(f"Run complete: {run_dir}")

    chapter = run_dir / "final" / "chapter.txt"
    if chapter.exists():
        text = chapter.read_text(encoding="utf-8")
        words = len(text.split())
        print(f"Chapter: {words} words")


def main():
    parser = argparse.ArgumentParser(prog="metanovel")
    sub = parser.add_subparsers(dest="command")

    smoke = sub.add_parser("smoke", help="Smoke test a backend CLI")
    smoke.add_argument("--backend", required=True, choices=list(ADAPTERS.keys()))

    run = sub.add_parser("run", help="Run a benchmark experiment")
    run.add_argument("--benchmark", required=True, help="Benchmark item ID (e.g. B5)")
    run.add_argument("--condition", required=True, choices=["C0", "C1", "C2"])
    run.add_argument("--backend", required=True, choices=list(ADAPTERS.keys()))
    run.add_argument("--runs-dir", default="runs", help="Directory for run output")
    run.add_argument("--benchmarks", default=None, help="Path to benchmarks file")

    args = parser.parse_args()
    if args.command == "smoke":
        cmd_smoke(args)
    elif args.command == "run":
        cmd_run(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
