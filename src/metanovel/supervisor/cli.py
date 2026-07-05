"""Command-line entry for the supervisor (build-plan §8 Phase 3).

    uv run python -m metanovel.supervisor --config run.json --brief-file brief.txt \
        --out runs/my-run
    uv run python -m metanovel.supervisor --benchmark B5 --condition C4 --out runs/b5-c4

``--condition`` and ``--target-words`` override whatever the config file (or benchmark
item) sets, so the ablation ladder can be swept without editing files. The out directory is
the resumable checkpoint: re-running the same command continues an interrupted run.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .benchmark import item_to_config, load_item
from .config import Condition, RunConfig, load_config
from .loop import run_novel
from .roles import default_adapter_factory


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m metanovel.supervisor",
        description="Run the metanovel supervisor loop for one novel/chapter.",
    )
    p.add_argument("--config", type=Path, help="RunConfig JSON/YAML file")
    p.add_argument("--brief-file", type=Path, help="file holding the messy brief")
    p.add_argument("--brief", help="the brief as a literal string (alternative to --brief-file)")
    p.add_argument("--benchmark", help="benchmark item id (e.g. B5); supplies brief + config")
    p.add_argument("--out", type=Path, required=True, help="run directory (the checkpoint)")
    p.add_argument(
        "--condition",
        choices=[c.value for c in Condition],
        help="override the ablation condition (C0..C4, FULL)",
    )
    p.add_argument("--target-words", type=int, help="override the target word count")
    p.add_argument("--working-dir", help="working directory passed to the claude adapter")
    return p


def _resolve(args: argparse.Namespace) -> tuple[RunConfig, str]:
    """Resolve (config, brief) from the CLI args, applying condition/target overrides."""
    overrides: dict = {}
    if args.condition:
        overrides["condition"] = Condition(args.condition)
    if args.target_words:
        overrides["target_words"] = args.target_words

    if args.benchmark:
        item = load_item(args.benchmark)
        condition = Condition(args.condition) if args.condition else Condition.FULL
        config = item_to_config(item, condition, **{k: v for k, v in overrides.items() if k != "condition"})
        brief = item.raw_brief
        return config, brief

    if args.config:
        config = load_config(args.config, **overrides)
    else:
        config = RunConfig(**overrides)

    if args.brief:
        brief = args.brief
    elif args.brief_file:
        brief = Path(args.brief_file).read_text(encoding="utf-8")
    else:
        raise SystemExit("a brief is required: pass --brief, --brief-file, or --benchmark")
    return config, brief


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config, brief = _resolve(args)
    factory = default_adapter_factory(config, working_dir=args.working_dir)
    result = run_novel(config, brief, factory, args.out, benchmark_id=args.benchmark or "adhoc")
    print(f"condition={result.condition.value} chapters={len(result.chapters)} "
          f"accepted={result.accepted_count} words={result.total_words} "
          f"gate_failures={result.gate_failures} resumed={result.resumed}")
    print(f"manuscript: {result.manuscript_path}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
