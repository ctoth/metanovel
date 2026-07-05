"""Persist drafting artifacts into a run directory (build-plan §2.13; March conventions).

Every candidate set, critique, revision pair, gate report, and ledger snapshot is written
to disk so a run is fully reconstructable and diffable (the March lesson: artifacts must
be committed as they are produced). Layout under the :class:`~metanovel.logger.RunLogger`
run directory:

    raw/<scene>/<candidate_id>.txt      every generated candidate's prose (all preserved)
    normalized/<scene>.txt              the chosen (best) scene text
    artifacts/<scene>.candidates.json   the CandidateSet (refs rewritten to the raw paths)
    artifacts/<scene>.critiques.json    the located defects gathered across the loop
    artifacts/<scene>.revisions.json    the pre/post revision pairs
    final/<chapter>.txt                 the assembled chapter prose
    metrics/<chapter>.gate.json         the BooookScore gate report
    artifacts/<chapter>.checks.json     the symbolic check findings
    artifacts/<chapter>.ledger.json     a ledger snapshot (when supplied)

The `CandidateSet` on disk has each candidate's `ref` rewritten from the logical id to the
relative path of its preserved text, so the artifact points at the bytes it scored.
"""

from __future__ import annotations

from dataclasses import dataclass

from metanovel.artifacts.generation import Candidate, CandidateSet
from metanovel.artifacts.state import WorldStateLedger
from metanovel.logger import RunLogger

from .chapter_loop import ChapterResult
from .critique_loop import CritiqueLoopResult
from .scene_draft import DraftResult


@dataclass
class ScenePaths:
    """Where a scene's artifacts landed (all relative to the run directory)."""

    candidate_texts: dict[str, str]
    candidate_set: str
    critiques: str
    revisions: str
    chosen_text: str


class DraftingPersistence:
    """Writes drafting artifacts under a :class:`RunLogger`'s run directory."""

    def __init__(self, logger: RunLogger) -> None:
        self.logger = logger

    # ---- scene-level --------------------------------------------------- #

    def persist_scene(self, draft: DraftResult, critique: CritiqueLoopResult) -> ScenePaths:
        """Persist one scene's candidates, chosen text, critiques, and revisions."""
        scene = draft.scene_id
        # 1. Preserve every candidate's prose and map id -> saved relative path.
        candidate_paths: dict[str, str] = {}
        for scored in draft.scored:
            rel = f"raw/{scene}/{scored.candidate_id}.txt"
            self.logger.write_text(rel, scored.text)
            candidate_paths[scored.candidate_id] = rel

        # 2. Rewrite CandidateSet refs from logical ids to the saved paths, then persist.
        rewritten = CandidateSet(
            candidates=[
                Candidate(
                    candidate_id=c.candidate_id,
                    ref=candidate_paths.get(c.candidate_id, c.ref),
                    rerank_score=c.rerank_score,
                )
                for c in draft.candidate_set.candidates
            ],
            chosen_id=draft.candidate_set.chosen_id,
            provenance=draft.candidate_set.provenance,
        )
        cs_rel = f"artifacts/{scene}.candidates.json"
        self.logger.write_json(cs_rel, rewritten)

        # 3. Chosen (best-after-critique) scene text.
        chosen_rel = f"normalized/{scene}.txt"
        self.logger.write_text(chosen_rel, critique.best_text)

        # 4. Critiques and revision pairs (as JSON arrays of the artifact models).
        crit_rel = f"artifacts/{scene}.critiques.json"
        self.logger.write_text(
            crit_rel,
            "[" + ",\n".join(c.model_dump_json(indent=2) for c in critique.critiques) + "]",
        )
        rev_rel = f"artifacts/{scene}.revisions.json"
        self.logger.write_text(
            rev_rel,
            "[" + ",\n".join(r.model_dump_json(indent=2) for r in critique.revision_pairs) + "]",
        )

        self.logger.log_event(
            "scene_persisted",
            scene_id=scene,
            chosen_id=draft.chosen_id,
            best_round=critique.best_round_index,
            n_candidates=len(draft.scored),
            n_critiques=len(critique.critiques),
            n_revisions=len(critique.revision_pairs),
        )
        return ScenePaths(
            candidate_texts=candidate_paths,
            candidate_set=cs_rel,
            critiques=crit_rel,
            revisions=rev_rel,
            chosen_text=chosen_rel,
        )

    # ---- chapter-level ------------------------------------------------- #

    def persist_chapter(
        self, result: ChapterResult, *, ledger: WorldStateLedger | None = None
    ) -> dict[str, str]:
        """Persist the assembled chapter, its gate report, checks, and (optional) ledger.

        Also persists each scene (candidates/critiques/revisions) so a chapter call leaves
        a complete trail. Returns a map of artifact name -> relative path.
        """
        paths: dict[str, str] = {}
        for scene in result.scenes:
            self.persist_scene(scene.draft, scene.critique)

        chapter = result.chapter_id
        text_rel = f"final/{chapter}.txt"
        self.logger.write_text(text_rel, result.text)
        paths["text"] = text_rel

        if result.gate_report is not None:
            gate_rel = f"metrics/{chapter}.gate.json"
            self.logger.write_json(gate_rel, result.gate_report)
            paths["gate"] = gate_rel

        checks_rel = f"artifacts/{chapter}.checks.json"
        self.logger.write_text(
            checks_rel,
            "[" + ",\n".join(f.model_dump_json(indent=2) for f in result.check_findings) + "]",
        )
        paths["checks"] = checks_rel

        # The gate verdict itself, with its evidence, as a small manifest.
        verdict_rel = f"metrics/{chapter}.verdict.json"
        self.logger.write_json(
            verdict_rel,
            {
                "chapter_id": chapter,
                "accepted": result.accepted,
                "error_free_proportion": result.error_free_proportion,
                "gate_evidence": result.gate_evidence,
            },
        )
        paths["verdict"] = verdict_rel

        if ledger is not None:
            ledger_rel = f"artifacts/{chapter}.ledger.json"
            self.logger.write_json(ledger_rel, ledger)
            paths["ledger"] = ledger_rel

        self.logger.log_event(
            "chapter_persisted",
            chapter_id=chapter,
            accepted=result.accepted,
            error_free_proportion=result.error_free_proportion,
            n_scenes=len(result.scenes),
        )
        return paths
