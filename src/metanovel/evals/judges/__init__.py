"""Layer B chapter-gate and Layer D panel judge protocols.

Phase 1 of plans/build-plan-2026-07-04.md (§4 Layers B and D). LLM-judge passes,
each dependency-injected with an `Adapter`, each recording judge reliability in a
`JudgeMeta` (A9) and failing loudly rather than fabricating annotations.

Layer B (chapter gates):
    booookscore_pass(chapter, adapter) -> ChapterGateReport   # sentence coherence
    tigerscore_pass(chapter, adapter, ...) -> TigerScoreReport # located errors (A3)
    coke_pass(chapter, adapter, ...) -> CoKeReport             # keyword-first aspects

Layer D (system comparison):
    run_panel(text_a, text_b, adapter, ...) -> PanelResult     # anonymized A/B panel
    anonymize_names(text, names) -> (anon_text, mapping)

Prompt text lives in prompts/judges/*.md and is loaded via prompt_loader.
"""

from __future__ import annotations

from metanovel.evals.judges.booookscore_pass import (
    DEFAULT_WINDOW_SIZE,
    booookscore_pass,
    sentence_windows,
)
from metanovel.evals.judges.coke_pass import STORYER_ASPECTS, coke_pass
from metanovel.evals.judges.figurative_pass import (
    figurative_pass,
    prefilter_stock_vehicles,
)
from metanovel.evals.judges.panel import (
    VERBOSITY_RATIO,
    anonymize_names,
    run_panel,
)
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    AspectRating,
    ChapterGateReport,
    ChecklistItem,
    Choice,
    CoKeReport,
    ErrorType,
    FigurativeFigure,
    FigurativeReport,
    ItemVote,
    JudgeError,
    JudgeMeta,
    JudgeSeverity,
    JudgeVerdict,
    LocatedError,
    PanelResult,
    SentenceAnnotation,
    SentenceError,
    TigerScoreReport,
)
from metanovel.evals.judges.tigerscore_pass import tigerscore_pass

__all__ = [
    # protocols
    "AspectRating",
    "ChapterGateReport",
    "ChecklistItem",
    "Choice",
    "CoKeReport",
    "ErrorType",
    "FigurativeFigure",
    "FigurativeReport",
    "ItemVote",
    "JudgeError",
    "JudgeMeta",
    "JudgeSeverity",
    "JudgeVerdict",
    "LocatedError",
    "PanelResult",
    "SentenceAnnotation",
    "SentenceError",
    "TigerScoreReport",
    # passes
    "booookscore_pass",
    "sentence_windows",
    "DEFAULT_WINDOW_SIZE",
    "tigerscore_pass",
    "coke_pass",
    "STORYER_ASPECTS",
    "figurative_pass",
    "prefilter_stock_vehicles",
    "run_panel",
    "anonymize_names",
    "VERBOSITY_RATIO",
    # prompt loading
    "load_prompt",
    "prompt_path",
    "render",
]
