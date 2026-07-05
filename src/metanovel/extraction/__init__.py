"""Forward extraction pass — chapter prose decomposed into ledger-ready atoms.

Build-plan Phase 2 (§3 extract step; A4: the LLM decomposes, symbolic checks detect).
"""

from .ids import IdCounters, assign_ids, counters_from_ledger
from .ledger_update import apply
from .models import (
    EntityUpdates,
    ExtractionError,
    ExtractionResult,
    ItemStateTransition,
    KnowledgeDelta,
)
from .pass_ import (
    extract_chapter,
    load_prompt,
    merge_results,
    normalize_result,
    window_text,
)
from .triage import (
    PromiseTriageResponse,
    PromiseVerdict,
    TriageError,
    endgame_release,
    triage_promises,
)

__all__ = [
    "IdCounters",
    "assign_ids",
    "counters_from_ledger",
    "apply",
    "EntityUpdates",
    "ExtractionError",
    "ExtractionResult",
    "ItemStateTransition",
    "KnowledgeDelta",
    "extract_chapter",
    "load_prompt",
    "merge_results",
    "normalize_result",
    "window_text",
    "PromiseTriageResponse",
    "PromiseVerdict",
    "TriageError",
    "endgame_release",
    "triage_promises",
]
