from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


class RunLogger:
    def __init__(
        self,
        *,
        runs_dir: Path,
        benchmark_id: str,
        condition_id: str,
        backend_label: str,
    ) -> None:
        self.started_at = datetime.now(timezone.utc)
        ts = self.started_at.strftime("%Y%m%dT%H%M%SZ")
        short_hash = hashlib.sha256(
            f"{ts}-{benchmark_id}-{condition_id}-{backend_label}".encode()
        ).hexdigest()[:8]
        self.run_id = f"{ts}-{benchmark_id}-{condition_id}-{backend_label}-{short_hash}"
        self.run_dir = runs_dir / self.run_id
        self._setup_dirs()
        self._write_manifest(benchmark_id, condition_id, backend_label)

    def _setup_dirs(self) -> None:
        for subdir in [
            "",
            "artifacts",
            "artifacts/prompts",
            "raw",
            "normalized",
            "final",
            "metrics",
        ]:
            (self.run_dir / subdir).mkdir(parents=True, exist_ok=True)
        (self.run_dir / "events.jsonl").touch()

    def _write_manifest(
        self, benchmark_id: str, condition_id: str, backend_label: str
    ) -> None:
        manifest = {
            "benchmark_item_id": benchmark_id,
            "condition_id": condition_id,
            "backend_label": backend_label,
            "run_id": self.run_id,
            "run_dir": str(self.run_dir),
            "started_at": self.started_at.isoformat(),
        }
        (self.run_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n"
        )

    def log_event(self, event_type: str, **payload: object) -> None:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            **payload,
        }
        with open(self.run_dir / "events.jsonl", "a") as f:
            f.write(json.dumps(event) + "\n")
