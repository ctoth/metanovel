"""Resume a partially-completed run — the run directory is the checkpoint (build-plan R6).

After each accepted chapter the loop snapshots everything needed to continue: the once-only
planning artifacts (dossier / landmarks / graph / tension), the running world-state and
promise ledgers, and a :class:`ProgressRecord` listing every chapter realized so far. If a
run is interrupted, re-invoking it against the same ``run_dir`` reloads those snapshots and
continues *after the last accepted chapter* — no chapter is rewritten, no planning is redone.

:func:`load_resume_state` reads whatever is present and returns a :class:`ResumeState`;
fields left unwritten (a run that died during planning) come back ``None``/empty so the loop
can pick up from exactly where it stopped.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, Field

from metanovel.artifacts.control import ActLandmark, CausalEventGraph, PremiseDossier
from metanovel.artifacts.discourse import TensionCurve
from metanovel.artifacts.promises import PromiseLedger
from metanovel.artifacts.state import WorldStateLedger

# Canonical on-disk artifact paths (relative to the run directory).
DOSSIER_PATH = "artifacts/dossier.json"
LANDMARKS_PATH = "artifacts/landmarks.json"
GRAPH_PATH = "artifacts/graph.json"
TENSION_PATH = "artifacts/tension.json"
PROGRESS_PATH = "artifacts/progress.json"
MANUSCRIPT_PATH = "final/manuscript.md"
ECHO_INDEX_PATH = "artifacts/echo-index.json"


def ledger_path(chapter_id: str) -> str:
    return f"artifacts/{chapter_id}.ledger.json"


def promises_path(chapter_id: str) -> str:
    return f"artifacts/{chapter_id}.promises.json"


def chapter_text_path(chapter_id: str) -> str:
    # Matches DraftingPersistence.persist_chapter's final/<chapter_id>.txt.
    return f"final/{chapter_id}.txt"


class AcceptedChapter(BaseModel):
    """One realized chapter's bookkeeping (persisted in the progress record)."""

    chapter_id: str
    index: int
    summary: str = ""
    words: int = 0
    accepted: bool = True
    gate_failed: bool = False  # True when accept-best kept a chapter that never passed


class LandmarkList(BaseModel):
    """Wrapper so the act-landmark list round-trips as one JSON document."""

    acts: list[ActLandmark] = Field(default_factory=list)


class ProgressRecord(BaseModel):
    """The running record of realized chapters (the resume anchor)."""

    chapters: list[AcceptedChapter] = Field(default_factory=list)
    total_words: int = 0
    accepted_summary: str = ""

    @property
    def next_index(self) -> int:
        return (max((c.index for c in self.chapters), default=0)) + 1


@dataclass
class ResumeState:
    """Everything reload-able from a run directory, for continuing after an interrupt."""

    resumed: bool
    dossier: PremiseDossier | None = None
    landmarks: list[ActLandmark] = field(default_factory=list)
    graph: CausalEventGraph | None = None
    tension: TensionCurve | None = None
    ledger: WorldStateLedger | None = None
    promises: PromiseLedger | None = None
    progress: ProgressRecord = field(default_factory=ProgressRecord)

    @property
    def next_index(self) -> int:
        return self.progress.next_index

    @property
    def prior_summaries(self) -> list[str]:
        return [c.summary for c in self.progress.chapters if c.summary]


def _load(model: type[BaseModel], run_dir: Path, relpath: str):
    path = run_dir / relpath
    if not path.exists():
        return None
    return model.model_validate_json(path.read_text(encoding="utf-8"))


def load_resume_state(run_dir: str | Path) -> ResumeState:
    """Reload whatever a run directory holds; ``resumed`` is False for a fresh directory.

    Planning artifacts and per-chapter ledger/promise snapshots are loaded when present.
    The world-state and promise ledgers are taken from the *last* accepted chapter's
    snapshot so the loop continues from the accumulated state.
    """
    rd = Path(run_dir)
    progress = _load(ProgressRecord, rd, PROGRESS_PATH) or ProgressRecord()
    resumed = bool(progress.chapters) or (rd / DOSSIER_PATH).exists()

    landmark_list = _load(LandmarkList, rd, LANDMARKS_PATH)
    ledger = promises = None
    if progress.chapters:
        last = progress.chapters[-1].chapter_id
        ledger = _load(WorldStateLedger, rd, ledger_path(last))
        promises = _load(PromiseLedger, rd, promises_path(last))

    return ResumeState(
        resumed=resumed,
        dossier=_load(PremiseDossier, rd, DOSSIER_PATH),
        landmarks=landmark_list.acts if landmark_list else [],
        graph=_load(CausalEventGraph, rd, GRAPH_PATH),
        tension=_load(TensionCurve, rd, TENSION_PATH),
        ledger=ledger,
        promises=promises,
        progress=progress,
    )
