"""CoKe chapter pass: keyword-first aspect ratings across the StoryER aspects.

The judge rates each aspect by producing keywords BEFORE a rationale BEFORE a score
(Joshi 2025). This ordering is the anti-positivity-bias mechanism: standard CoT
optimizes for a fluent rationale that biases scores upward, whereas the keywords
carry the actual score signal. The schema (`AspectRating`) enforces the field order
and the prompt reinforces it.

Aspects default to StoryER's 10 (Chen 2022; 04-evaluation §6): three structure, two
style, five genre-type. Callers may pass their own aspect list.

Fail-loud (A9): an adapter error or post-repair validation failure raises `JudgeError`.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from metanovel.adapters.base import Adapter
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    AspectRating,
    CoKeReport,
    JudgeError,
    JudgeMeta,
)

_PROMPT_NAME = "coke-pass.md"

# StoryER's 10 aspects (Chen 2022): (name, description). Structure, then style, then
# the five genre-type aspects.
STORYER_ASPECTS: tuple[tuple[str, str], ...] = (
    ("opening", "the beginning — does it hook and orient the reader?"),
    ("middle", "the middle — twist, flow, and momentum through the chapter."),
    ("ending", "the ending — does the chapter close on a resonant or propulsive beat?"),
    ("character_shaping", "how vividly and consistently characters are drawn."),
    ("scene_description", "the concreteness and vividness of setting and action."),
    ("heartwarming", "capacity to evoke warmth or tenderness where apt."),
    ("sad", "capacity to evoke sadness or tragedy where apt."),
    ("horror", "capacity to evoke fear, dread, or unease where apt."),
    ("funny", "capacity to amuse where apt."),
    ("novelty", "freshness and originality versus generic, modal storytelling."),
)


def _aspect_block(aspects: tuple[tuple[str, str], ...]) -> str:
    """Render aspects as a "- name: description" list for the prompt."""
    return "\n".join(f"- {name}: {desc}" for name, desc in aspects)


class _CoKeResponse(BaseModel):
    """Schema the judge must return."""

    ratings: list[AspectRating] = Field(default_factory=list)


def coke_pass(
    chapter_text: str,
    adapter: Adapter,
    *,
    aspects: tuple[tuple[str, str], ...] = STORYER_ASPECTS,
    system_prompt: str | None = None,
    timeout_s: float = 300,
) -> CoKeReport:
    """Produce keyword-first aspect ratings for one chapter (dependency-injected adapter)."""
    template = load_prompt(_PROMPT_NAME)
    prompt = render(
        template,
        aspect_block=_aspect_block(aspects),
        chapter_text=chapter_text,
    )
    result = adapter.run(
        prompt,
        system_prompt=system_prompt,
        schema=_CoKeResponse,
        timeout_s=timeout_s,
    )
    if result.error is not None or result.parsed is None:
        raise JudgeError(f"coke pass failed: {result.error or 'no parsed output'}")

    response: _CoKeResponse = result.parsed
    return CoKeReport(
        ratings=response.ratings,
        meta=JudgeMeta(
            model=adapter.backend,
            prompt_path=str(prompt_path(_PROMPT_NAME)),
            malformed_retries=result.malformed_retries,
            calls=1,
        ),
    )
