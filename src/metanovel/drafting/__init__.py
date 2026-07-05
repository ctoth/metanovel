"""Drafting stage: serial scene draft + bounded located-defect critique loop.

Build-plan §3 (drafting + critique loop) and §5 (salience budget); axioms A1/A3/A7/A8/A10.
The public surface:

  * :func:`build_context_bundle` — assemble the budget-aware Gurung context (A10, A2).
  * :func:`draft_scene` — generate N candidates and rerank deterministically (§3, Q6).
  * :func:`run_critique_loop` — bounded accept-best located-defect revision (A3, A7).
  * :func:`draft_chapter` — drive scenes serially and gate the chapter (§3).
  * :class:`DraftingPersistence` — write the full artifact trail to a run directory.
"""

from .chapter_loop import ChapterResult, DraftingConfig, SceneOutcome, draft_chapter
from .context_bundle import (
    BundleSection,
    ContextBundle,
    build_context_bundle,
    trim_to_budget,
)
from .critique_loop import (
    CritiqueLoopResult,
    CritiqueRound,
    find_defects,
    render_revise_prompt,
    run_critique_loop,
)
from .persistence import DraftingPersistence, ScenePaths
from .scene_draft import (
    DraftingError,
    DraftResult,
    RerankWeights,
    ScoredCandidate,
    draft_scene,
    length_penalty,
    obligation_coverage,
    rerank,
    render_draft_prompt,
    score_candidate,
)

__all__ = [
    "BundleSection",
    "ContextBundle",
    "build_context_bundle",
    "trim_to_budget",
    "DraftingError",
    "DraftResult",
    "RerankWeights",
    "ScoredCandidate",
    "draft_scene",
    "length_penalty",
    "obligation_coverage",
    "rerank",
    "render_draft_prompt",
    "score_candidate",
    "CritiqueLoopResult",
    "CritiqueRound",
    "find_defects",
    "render_revise_prompt",
    "run_critique_loop",
    "ChapterResult",
    "DraftingConfig",
    "SceneOutcome",
    "draft_chapter",
    "DraftingPersistence",
    "ScenePaths",
]
