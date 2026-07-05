"""Craft anti-pattern detectors (Layer A, build-plan §4).

tier1 = directly detectable via regex/lexicon (prose-craft-principles.md §7 Tier 1);
tier2 = parse-checkable subset of Tier 2. Tier 3 (LLM-judge) is out of scope here.
"""

from __future__ import annotations

from metanovel.evals.detectors import tier1, tier2

__all__ = ["tier1", "tier2"]
