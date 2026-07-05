"""Story-time ordinals and validity-interval overlap (FACTTRACK arithmetic).

The artifact schemas express validity intervals as `StoryTime` bounds rather than
FACTTRACK's normalized [0, 1] floats (state.AtomicFact docstring), so the overlap test
here reduces `StoryTime` to a single comparable ordinal and compares half-open
intervals.

Conventions (documented once, relied on by facts.py and items.py):
  - Ordinal = chapter_index * 1000 + (scene_index or 0). This assumes fewer than 1000
    scenes per chapter; a missing scene_index sorts as scene 0 (chapter start). It is a
    v0 total order for diffable ordinals, NOT a claim about in-world clock time
    (`StoryTime.in_world_timestamp` is ignored here).
  - Intervals are half-open [valid_from, valid_until): the upper bound is exclusive so a
    pre-fact ending exactly where its post-fact begins (a clean state transition at one
    instant) does NOT register as an overlap/contradiction.
  - `valid_from = None` means open start (-inf); `valid_until = None` means open end
    (+inf).
"""

from __future__ import annotations

import math

from metanovel.artifacts.common import StoryTime

_SCENES_PER_CHAPTER = 1000


def story_time_ordinal(t: StoryTime) -> float:
    """Reduce a StoryTime to a single comparable ordinal (see module docstring)."""
    return t.chapter_index * _SCENES_PER_CHAPTER + (t.scene_index or 0)


def _lower(bound: StoryTime | None) -> float:
    return -math.inf if bound is None else story_time_ordinal(bound)


def _upper(bound: StoryTime | None) -> float:
    return math.inf if bound is None else story_time_ordinal(bound)


def intervals_overlap(
    from_a: StoryTime | None,
    until_a: StoryTime | None,
    from_b: StoryTime | None,
    until_b: StoryTime | None,
) -> bool:
    """True if the two half-open [from, until) validity intervals overlap.

    None bounds are treated as open (see module docstring). Two half-open intervals
    overlap iff `lower_a < upper_b and lower_b < upper_a`.
    """
    lo_a, hi_a = _lower(from_a), _upper(until_a)
    lo_b, hi_b = _lower(from_b), _upper(until_b)
    return lo_a < hi_b and lo_b < hi_a
