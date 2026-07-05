"""BooookScore chapter-gate pass: sentence-by-sentence coherence audit.

Segments a chapter into sentences (reusing the Layer A splitter), batches them into
bounded windows, asks the judge to annotate each sentence against the 8-error
taxonomy, and assembles a `ChapterGateReport` whose headline metric is the
proportion of error-free sentences (Chang 2024; 04-evaluation §6 / Layer B).

Windowing keeps the call count bounded and each prompt short (BooookScore is
length-independent, so per-window judging does not degrade the metric). Sentences
are numbered by their *chapter-wide* index inside each window so annotations map
straight back with no per-window offset arithmetic.

Fail-loud (A9): if any window's adapter call errors or its JSON fails validation
after the one repair retry, the pass raises `JudgeError` — it never fabricates
annotations for a window it could not judge.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from metanovel.adapters.base import Adapter
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    ChapterGateReport,
    JudgeError,
    JudgeMeta,
    SentenceAnnotation,
    SentenceError,
)
from metanovel.evals.text_units import Sentence, segment

_PROMPT_NAME = "booookscore-pass.md"
DEFAULT_WINDOW_SIZE = 40


class _WindowSentenceAnnotation(BaseModel):
    """One judged sentence in a window response (index is chapter-wide)."""

    index: int
    errors: list[SentenceError] = Field(default_factory=list)


class _WindowResponse(BaseModel):
    """Schema the judge must return for one window."""

    annotations: list[_WindowSentenceAnnotation] = Field(default_factory=list)


def sentence_windows(
    sentences: list[Sentence], window_size: int
) -> list[list[Sentence]]:
    """Split `sentences` into consecutive windows of at most `window_size`."""
    if window_size < 1:
        raise ValueError(f"window_size must be >= 1, got {window_size}")
    return [
        sentences[i : i + window_size]
        for i in range(0, len(sentences), window_size)
    ]


def _number_window(sentences: list[Sentence], indices: list[int]) -> str:
    """Render a window as "[global_index] text" lines for the prompt."""
    return "\n".join(f"[{idx}] {s.text}" for idx, s in zip(indices, sentences))


def booookscore_pass(
    chapter_text: str,
    adapter: Adapter,
    *,
    window_size: int = DEFAULT_WINDOW_SIZE,
    system_prompt: str | None = None,
    timeout_s: float = 300,
) -> ChapterGateReport:
    """Run the BooookScore sentence-by-sentence coherence audit over one chapter.

    `adapter` is dependency-injected — the pass never constructs one. Raises
    `JudgeError` on any adapter/validation failure (A9).
    """
    seg = segment(chapter_text)
    sentences = seg.sentences
    template = load_prompt(_PROMPT_NAME)

    windows = sentence_windows(sentences, window_size)

    annotations: list[SentenceAnnotation] = []
    total_retries = 0
    calls = 0
    offset = 0

    for window in windows:
        window_indices = list(range(offset, offset + len(window)))
        offset += len(window)
        prompt = render(
            template, numbered_sentences=_number_window(window, window_indices)
        )
        result = adapter.run(
            prompt,
            system_prompt=system_prompt,
            schema=_WindowResponse,
            timeout_s=timeout_s,
        )
        calls += 1
        total_retries += result.malformed_retries
        if result.error is not None or result.parsed is None:
            raise JudgeError(
                f"booookscore window (sentences {window_indices[0]}-"
                f"{window_indices[-1]}) failed: {result.error or 'no parsed output'}"
            )

        response: _WindowResponse = result.parsed
        errors_by_index = {a.index: a.errors for a in response.annotations}
        for idx, sent in zip(window_indices, window):
            annotations.append(
                SentenceAnnotation(
                    index=idx,
                    text=sent.text,
                    errors=errors_by_index.get(idx, []),
                )
            )

    return ChapterGateReport(
        sentences=annotations,
        meta=JudgeMeta(
            model=adapter.backend,
            prompt_path=str(prompt_path(_PROMPT_NAME)),
            malformed_retries=total_retries,
            calls=calls,
        ),
    )
