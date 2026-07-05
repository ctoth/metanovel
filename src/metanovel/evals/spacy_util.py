"""Optional spaCy loading with graceful degradation.

Every spaCy-dependent detector calls `load_pipeline()`; if spaCy or the
`en_core_web_sm` model is unavailable it returns None and the detector skips
itself, recording a "requires_spacy" note in the EvalReport (build-plan §4: spaCy
allowed for POS/parse checks, must degrade gracefully). The model is loaded once
and cached for the process.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

_MODEL_NAME = "en_core_web_sm"


@lru_cache(maxsize=1)
def load_pipeline() -> Any | None:
    """Return a loaded spaCy pipeline, or None if unavailable.

    Disables the parser's heavy components we don't need (NER) for speed while
    keeping the tagger + parser needed for POS and dependency checks.
    """
    try:
        import spacy  # type: ignore
    except Exception:
        return None
    try:
        return spacy.load(_MODEL_NAME, disable=["ner", "lemmatizer"])
    except Exception:
        return None


def spacy_available() -> bool:
    """True iff a usable spaCy pipeline could be loaded."""
    return load_pipeline() is not None
