from __future__ import annotations

import json
from pathlib import Path

from metanovel.adapters import BaseAdapter
from metanovel.logger import RunLogger
from metanovel.prompts import compose_prompt


class Orchestrator:
    def __init__(
        self,
        *,
        runs_dir: Path,
        adapter: BaseAdapter,
        condition: str,
        benchmark_item: dict,
    ) -> None:
        self.runs_dir = runs_dir
        self.adapter = adapter
        self.condition = condition
        self.benchmark_item = benchmark_item

    def run(self) -> Path:
        if self.condition == "C0":
            return self._run_c0()
        elif self.condition == "C1":
            return self._run_c1()
        elif self.condition == "C2":
            return self._run_c2()
        else:
            raise ValueError(f"Unknown condition: {self.condition}")

    def _run_c0(self) -> Path:
        item = self.benchmark_item
        logger = RunLogger(
            runs_dir=self.runs_dir,
            benchmark_id=item["id"],
            condition_id="C0",
            backend_label=f"oneshot_writer-{self.adapter.backend}",
        )

        prompt = compose_prompt("oneshot_writer", item, upstream_outputs={})
        prompt_path = logger.run_dir / "artifacts" / "prompts" / "oneshot_writer.md"
        prompt_path.write_text(prompt, encoding="utf-8")
        logger.log_event("prompt_written", role_name="oneshot_writer", path=str(prompt_path))

        result = self.adapter.run(prompt, timeout_s=300)

        # Save raw output
        raw_dir = logger.run_dir / "raw"
        (raw_dir / "oneshot_writer.stdout.txt").write_text(result.stdout, encoding="utf-8")
        (raw_dir / "oneshot_writer.stderr.txt").write_text(result.stderr, encoding="utf-8")
        (raw_dir / "oneshot_writer.command.json").write_text(
            json.dumps({
                "backend": result.backend,
                "role_name": "oneshot_writer",
                "command": result.command,
                "exit_code": result.exit_code,
                "started_at": result.started_at,
                "finished_at": result.finished_at,
                "duration_s": result.duration_s,
            }, indent=2) + "\n",
            encoding="utf-8",
        )

        logger.log_event(
            "adapter_result",
            role_name="oneshot_writer",
            backend=result.backend,
            exit_code=result.exit_code,
            duration_s=result.duration_s,
        )

        # Save final output
        chapter_path = logger.run_dir / "final" / "chapter.txt"
        chapter_path.write_text(result.stdout, encoding="utf-8")
        logger.log_event("final_story_written", path=str(chapter_path))

        # Save summary
        summary = {
            "benchmark_item_id": item["id"],
            "condition_id": "C0",
            "roles_executed": ["oneshot_writer"],
            "backend_label": f"oneshot_writer-{self.adapter.backend}",
            "final_story_path": str(chapter_path),
        }
        (logger.run_dir / "final" / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )

        return logger.run_dir

    def _run_c1(self) -> Path:
        item = self.benchmark_item
        logger = RunLogger(
            runs_dir=self.runs_dir,
            benchmark_id=item["id"],
            condition_id="C1",
            backend_label=f"outline_planner-{self.adapter.backend}__chapter_writer-{self.adapter.backend}",
        )

        # Stage 1: outline planner
        planner_prompt = compose_prompt("outline_planner", item, upstream_outputs={})
        planner_prompt_path = logger.run_dir / "artifacts" / "prompts" / "outline_planner.md"
        planner_prompt_path.write_text(planner_prompt, encoding="utf-8")
        logger.log_event("prompt_written", role_name="outline_planner", path=str(planner_prompt_path))

        planner_result = self.adapter.run(planner_prompt, timeout_s=120)
        self._save_raw(logger, "outline_planner", planner_result)
        logger.log_event(
            "adapter_result", role_name="outline_planner",
            backend=planner_result.backend, exit_code=planner_result.exit_code,
            duration_s=planner_result.duration_s,
        )

        # Stage 2: chapter writer with planning artifact
        writer_prompt = compose_prompt(
            "chapter_writer", item,
            upstream_outputs={"outline_planner": planner_result.stdout},
        )
        writer_prompt_path = logger.run_dir / "artifacts" / "prompts" / "chapter_writer.md"
        writer_prompt_path.write_text(writer_prompt, encoding="utf-8")
        logger.log_event("prompt_written", role_name="chapter_writer", path=str(writer_prompt_path))

        writer_result = self.adapter.run(writer_prompt, timeout_s=300)
        self._save_raw(logger, "chapter_writer", writer_result)
        logger.log_event(
            "adapter_result", role_name="chapter_writer",
            backend=writer_result.backend, exit_code=writer_result.exit_code,
            duration_s=writer_result.duration_s,
        )

        # Save final
        chapter_path = logger.run_dir / "final" / "chapter.txt"
        chapter_path.write_text(writer_result.stdout, encoding="utf-8")
        logger.log_event("final_story_written", path=str(chapter_path))

        summary = {
            "benchmark_item_id": item["id"],
            "condition_id": "C1",
            "roles_executed": ["outline_planner", "chapter_writer"],
            "backend_label": f"outline_planner-{self.adapter.backend}__chapter_writer-{self.adapter.backend}",
            "final_story_path": str(chapter_path),
        }
        (logger.run_dir / "final" / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )

        return logger.run_dir

    def _run_c2(self) -> Path:
        item = self.benchmark_item
        roles = ["intent_parser", "structure_planner", "scene_planner", "chapter_writer"]
        logger = RunLogger(
            runs_dir=self.runs_dir,
            benchmark_id=item["id"],
            condition_id="C2",
            backend_label="__".join(f"{r}-{self.adapter.backend}" for r in roles),
        )

        upstream: dict[str, str] = {}
        for role in roles:
            prompt = compose_prompt(role, item, upstream_outputs=upstream)
            prompt_path = logger.run_dir / "artifacts" / "prompts" / f"{role}.md"
            prompt_path.write_text(prompt, encoding="utf-8")
            logger.log_event("prompt_written", role_name=role, path=str(prompt_path))

            timeout = 300 if role == "chapter_writer" else 120
            result = self.adapter.run(prompt, timeout_s=timeout)
            self._save_raw(logger, role, result)
            logger.log_event(
                "adapter_result", role_name=role,
                backend=result.backend, exit_code=result.exit_code,
                duration_s=result.duration_s,
            )
            upstream[role] = result.stdout

        # Save final (last role is chapter_writer)
        chapter_path = logger.run_dir / "final" / "chapter.txt"
        chapter_path.write_text(upstream["chapter_writer"], encoding="utf-8")
        logger.log_event("final_story_written", path=str(chapter_path))

        summary = {
            "benchmark_item_id": item["id"],
            "condition_id": "C2",
            "roles_executed": roles,
            "backend_label": "__".join(f"{r}-{self.adapter.backend}" for r in roles),
            "final_story_path": str(chapter_path),
        }
        (logger.run_dir / "final" / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )

        return logger.run_dir

    def _save_raw(self, logger: RunLogger, role: str, result) -> None:
        raw_dir = logger.run_dir / "raw"
        (raw_dir / f"{role}.stdout.txt").write_text(result.stdout, encoding="utf-8")
        (raw_dir / f"{role}.stderr.txt").write_text(result.stderr, encoding="utf-8")
        (raw_dir / f"{role}.command.json").write_text(
            json.dumps({
                "backend": result.backend,
                "role_name": role,
                "command": result.command,
                "exit_code": result.exit_code,
                "started_at": result.started_at,
                "finished_at": result.finished_at,
                "duration_s": result.duration_s,
            }, indent=2) + "\n",
            encoding="utf-8",
        )
