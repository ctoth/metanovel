"""TIGERScore chapter pass: located structured errors that feed the reviser.

Given a chapter and its planning context (`ChapterPlan` and/or the scene packets it
was drafted from), the judge returns TIGERScore-style structured errors — each with
a location, aspect, severity, explanation, and a penalty in [-5.0, -0.5] (Jiang
2023; Layer B / A3). The summed penalty is the chapter's error score; the individual
errors are the actionable feed to the located-defect revision loop (A3).

The chapter is judged in a single call. TIGERScore's trained model had a 1024-token
window forcing per-chunk runs; here the judge is a frontier model in subscription
mode, so a whole ordinary chapter fits — chunking very long chapters is left to the
caller (open risk noted in the task report).

Fail-loud (A9): an adapter error or post-repair validation failure raises `JudgeError`.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from metanovel.adapters.base import Adapter
from metanovel.artifacts.control import ChapterPlan
from metanovel.artifacts.generation import ScenePacket
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    JudgeError,
    JudgeMeta,
    LocatedError,
    TigerScoreReport,
)

_PROMPT_NAME = "tigerscore-pass.md"


class _TigerResponse(BaseModel):
    """Schema the judge must return."""

    errors: list[LocatedError] = Field(default_factory=list)


def _format_context(
    chapter_plan: ChapterPlan | None,
    scene_packets: list[ScenePacket] | None,
) -> str:
    """Render the planning context the chapter is judged against.

    Serialized as compact JSON so obligations/objectives survive verbatim; a
    "(no plan supplied)" sentinel keeps the prompt well-formed when unplanned.
    """
    parts: list[str] = []
    if chapter_plan is not None:
        parts.append("chapter_plan:\n" + chapter_plan.model_dump_json(indent=2))
    if scene_packets:
        packets = "\n".join(p.model_dump_json(indent=2) for p in scene_packets)
        parts.append("scene_packets:\n" + packets)
    return "\n\n".join(parts) if parts else "(no plan supplied)"


def tigerscore_pass(
    chapter_text: str,
    adapter: Adapter,
    *,
    chapter_plan: ChapterPlan | None = None,
    scene_packets: list[ScenePacket] | None = None,
    system_prompt: str | None = None,
    timeout_s: float = 300,
) -> TigerScoreReport:
    """Produce located structured errors for one chapter (dependency-injected adapter)."""
    template = load_prompt(_PROMPT_NAME)
    prompt = render(
        template,
        chapter_context=_format_context(chapter_plan, scene_packets),
        chapter_text=chapter_text,
    )
    result = adapter.run(
        prompt,
        system_prompt=system_prompt,
        schema=_TigerResponse,
        timeout_s=timeout_s,
    )
    if result.error is not None or result.parsed is None:
        raise JudgeError(
            f"tigerscore pass failed: {result.error or 'no parsed output'}"
        )

    response: _TigerResponse = result.parsed
    return TigerScoreReport(
        errors=response.errors,
        meta=JudgeMeta(
            model=adapter.backend,
            prompt_path=str(prompt_path(_PROMPT_NAME)),
            malformed_retries=result.malformed_retries,
            calls=1,
        ),
    )
