"""Top-level novel supervisor: the run loop, conditions, resume, and benchmark driver.

The supervisor assembles the pipeline/drafting/extraction/checks/evals stages into the
build-plan §3 full loop under the C0-C4/FULL ablation ladder (experiment-matrix.md).
Import direction is one-way: this package depends on the rest of ``metanovel``; nothing in
``metanovel`` imports the supervisor.
"""

from .benchmark import (
    BenchmarkItem,
    item_to_config,
    load_item,
    parse_benchmark_items,
    run_benchmark,
)
from .config import (
    Condition,
    Features,
    RunConfig,
    features_for,
    load_config,
)
from .loop import RunResult, run_novel
from .resume import AcceptedChapter, ProgressRecord, ResumeState, load_resume_state
from .roles import AdapterFactory, RoleAdapters, default_adapter_factory
from .run_store import RunStore

__all__ = [
    "Condition",
    "Features",
    "RunConfig",
    "features_for",
    "load_config",
    "RunResult",
    "run_novel",
    "RunStore",
    "AdapterFactory",
    "RoleAdapters",
    "default_adapter_factory",
    "AcceptedChapter",
    "ProgressRecord",
    "ResumeState",
    "load_resume_state",
    "BenchmarkItem",
    "parse_benchmark_items",
    "load_item",
    "item_to_config",
    "run_benchmark",
]
