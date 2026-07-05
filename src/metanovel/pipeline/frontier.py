"""Frontier stage — DOME-style dynamic replan (build-plan §3, §2.4).

Regenerated after each accepted chapter: only the next 1-3 chapters are planned at
implementation grade, against the causal graph, the landmark obligations, the prior
world-state ledger's active threats, and a running summary of accepted chapters
(paper §5.2; DOME). This is the anti-frozen-outline design (02-architectures Q6:
DOME frontier = next 1-3 chapters only).

The model owns each chapter's objective and obligations; code owns two things:

  - **Index continuity** — chapter indices and ids are assigned sequentially from
    ``start_index`` in code, so the frontier is always contiguous regardless of what
    the model numbers them.
  - **Window size** — at most ``max_chapters`` (default 3) are kept; a model that
    over-plans is truncated to the DOME window rather than trusted.
"""

from __future__ import annotations

from metanovel.artifacts.control import (
    ActLandmark,
    CausalEventGraph,
    ChapterFrontier,
)
from metanovel.artifacts.state import WorldStateLedger

from ._stage import AdapterLike, PipelineError, provenance, run_schema
from .prompts import render_prompt

_STEP = "frontier"
_PROMPT = "frontier"
_DOME_WINDOW = 3


def _active_threats_text(ledger: WorldStateLedger | None) -> str:
    if ledger is None or not ledger.threats:
        return "(no active threats recorded)"
    lines: list[str] = []
    for t in ledger.threats:
        status = t.status or "active"
        factor = f" — endangered by {t.endangering_factor}" if t.endangering_factor else ""
        lines.append(f"- {t.threat_id} [{status}]: {t.endangered_goal}{factor}")
    return "\n".join(lines)


def _graph_events_text(graph: CausalEventGraph) -> str:
    lines = [
        f"- {e.id} [{e.kernel_satellite.value}]: {e.summary}" for e in graph.events
    ]
    return "\n".join(lines) or "(no events)"


def _landmark_text(landmarks: list[ActLandmark]) -> str:
    lines: list[str] = []
    for act in landmarks:
        obligations = "; ".join(act.turning_point_obligations) or "(none)"
        lines.append(
            f"- Act {act.index} ({act.dramatic_function or 'act'}), "
            f"budget {act.word_budget or '?'}w: {obligations}"
        )
    return "\n".join(lines) or "(no landmarks)"


def plan_frontier(
    adapter: AdapterLike,
    *,
    graph: CausalEventGraph,
    landmarks: list[ActLandmark],
    prior_ledger: WorldStateLedger | None = None,
    accepted_summary: str = "",
    start_index: int = 1,
    max_chapters: int = _DOME_WINDOW,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> ChapterFrontier:
    """Plan the next 1..``max_chapters`` chapters at implementation grade.

    ``start_index`` is the index of the next chapter to plan (the count of already
    accepted chapters + 1). Indices and ids are reassigned in code for continuity.
    Raises :class:`~metanovel.pipeline._stage.PipelineError` if the model plans no
    chapters (a frontier must advance the book).
    """
    if max_chapters < 1:
        raise ValueError("max_chapters must be >= 1")
    prompt = render_prompt(
        _PROMPT,
        start_index=str(start_index),
        max_chapters=str(max_chapters),
        events=_graph_events_text(graph),
        landmarks=_landmark_text(landmarks),
        active_threats=_active_threats_text(prior_ledger),
        accepted_summary=accepted_summary or "(this is the opening of the book)",
    )
    frontier = run_schema(adapter, prompt, ChapterFrontier, step=_STEP, timeout_s=timeout_s)
    if not frontier.chapters:
        raise PipelineError(f"{_STEP}: frontier planned no chapters")

    kept = frontier.chapters[:max_chapters]
    chapters = [
        ch.model_copy(
            update={"index": start_index + offset, "chapter_id": f"ch_{start_index + offset}"}
        )
        for offset, ch in enumerate(kept)
    ]
    return ChapterFrontier(
        act_id=frontier.act_id,
        chapters=chapters,
        provenance=provenance(_STEP, adapter, model=model, timestamp=timestamp),
    )
