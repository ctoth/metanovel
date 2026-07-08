"""Run-directory persistence for the supervisor — the checkpoint (build-plan §2.13, R6).

Mirrors the March/:class:`~metanovel.logger.RunLogger` conventions (manifest.json,
events.jsonl, artifacts/, raw/, normalized/, final/, metrics/) but writes them directly
into a caller-supplied ``run_dir`` rather than minting a fresh timestamped subdirectory.
That difference is deliberate and load-bearing: **the run directory IS the checkpoint**
(build-plan R6, resume design). A stable path is what lets :mod:`metanovel.supervisor.resume`
find a partially-completed run and continue it, and what lets
:class:`~metanovel.drafting.persistence.DraftingPersistence` write its trail into the same
place (this class duck-types the exact ``RunLogger`` surface that persistence depends on:
``run_dir``, ``path``, ``write_text``, ``write_json``, ``log_event``).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class RunStore:
    """A stable run directory with RunLogger-compatible write helpers.

    Unlike :class:`~metanovel.logger.RunLogger`, ``run_dir`` is taken verbatim (no
    auto-subdir) so it doubles as the resume checkpoint. ``resumed`` records whether the
    manifest already existed when the store was opened.
    """

    def __init__(
        self,
        run_dir: str | Path,
        *,
        benchmark_id: str = "adhoc",
        condition_id: str = "FULL",
        backend_label: str = "claude",
    ) -> None:
        self.run_dir = Path(run_dir)
        self.resumed = (self.run_dir / "manifest.json").exists()
        self._setup_dirs()
        if not self.resumed:
            self._write_manifest(benchmark_id, condition_id, backend_label)

    def _setup_dirs(self) -> None:
        for subdir in ["", "artifacts", "artifacts/prompts", "raw", "normalized", "final", "metrics"]:
            (self.run_dir / subdir).mkdir(parents=True, exist_ok=True)
        (self.run_dir / "events.jsonl").touch()

    def _write_manifest(self, benchmark_id: str, condition_id: str, backend_label: str) -> None:
        manifest = {
            "benchmark_item_id": benchmark_id,
            "condition_id": condition_id,
            "backend_label": backend_label,
            "run_dir": str(self.run_dir),
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        (self.run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    def update_manifest(self, **fields: object) -> None:
        """Merge ``fields`` into manifest.json (e.g. completion status, chapter count)."""
        path = self.run_dir / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        manifest.update(fields)
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    def log_event(self, event_type: str, **payload: object) -> None:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            **payload,
        }
        with open(self.run_dir / "events.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def path(self, relpath: str) -> Path:
        """Absolute path for ``relpath`` under the run directory, creating parent dirs."""
        target = self.run_dir / relpath
        target.parent.mkdir(parents=True, exist_ok=True)
        return target

    def write_text(self, relpath: str, text: str) -> Path:
        target = self.path(relpath)
        target.write_text(text, encoding="utf-8")
        return target

    def write_json(self, relpath: str, obj: object) -> Path:
        """Write a pydantic model (via ``model_dump_json``) or JSON-serializable object."""
        target = self.path(relpath)
        dumper = getattr(obj, "model_dump_json", None)
        if callable(dumper):
            target.write_text(dumper(indent=2), encoding="utf-8")
        else:
            target.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
        return target

    def append_jsonl(self, relpath: str, obj: object) -> Path:
        """Append one JSON line (incremental streams, e.g. the quality tripwire)."""
        target = self.path(relpath)
        with open(target, "a", encoding="utf-8") as f:
            f.write(json.dumps(obj) + "\n")
        return target
