"""Run configuration for the top-level novel supervisor (build-plan §3, §8 Phase 3).

A :class:`RunConfig` is the whole recipe for one run: which ablation condition to run,
which backend serves each role, the quality dial, and every knob the inner loop needs
(candidate count, critique rounds, gate thresholds, chapter/word budgets). It loads from
a small JSON (or YAML, if ``pyyaml`` is importable) file plus keyword overrides.

The A11 quality dial (build-plan axiom A11: "process is configuration") is expressed as
per-component enable flags in :class:`Features`. The C0-C4/FULL conditions
(reports/metanovel-experiment-matrix.md) are *presets* over those flags:

    C0   one-shot only (no outline, no state, no gates)
    C1   + outline (interpret + landmarks, then chapter-from-outline writer)
    C2   + structured planning (frontier + scene packets + candidates/rerank)
    C3   + state (world-state ledger, extraction, symbolic checks)
    C4   + craft gates (BooookScore/TIGERScore) and the bounded critique loop
    FULL + causal graph, promise tracking, and discourse-plan salience

Any individual flag may be overridden on top of a preset (``feature_overrides``) so a run
can dial one component independently of the ladder.
"""

from __future__ import annotations

import json
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator

# --------------------------------------------------------------------------- #
# Roles (the adapter_factory keys)
# --------------------------------------------------------------------------- #

ROLE_PLANNER = "planner"
ROLE_DRAFTER = "drafter"
ROLE_JUDGE = "judge"
ROLE_EXTRACTOR = "extractor"
ROLES = (ROLE_PLANNER, ROLE_DRAFTER, ROLE_JUDGE, ROLE_EXTRACTOR)


class Condition(str, Enum):
    """The ablation ladder (experiment-matrix.md C0-C4 + FULL)."""

    C0 = "C0"
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"
    C4 = "C4"
    FULL = "FULL"


class Features(BaseModel):
    """Per-component enable flags — the A11 quality dial, resolved from a condition.

    Each flag turns one architectural layer on or off. The inner loop reads these, never
    the raw condition, so a component can be toggled independently of the ladder.
    """

    use_outline: bool = False  # interpret + act landmarks
    use_structured_planning: bool = False  # causal-graph-fed frontier + scene packets
    use_graph: bool = False  # real causal event graph (vs empty scaffold)
    use_state: bool = False  # world-state ledger + extraction + symbolic checks
    use_critique: bool = False  # bounded located-defect critique loop
    use_craft_gate: bool = False  # BooookScore/TIGERScore judge gate
    use_promises: bool = False  # promise ledger wired into scene packets + checks
    use_discourse: bool = False  # discourse-plan salience surfaced/enforced


_PRESETS: dict[Condition, dict[str, bool]] = {
    Condition.C0: {},
    Condition.C1: {"use_outline": True},
    Condition.C2: {
        "use_outline": True,
        "use_structured_planning": True,
    },
    Condition.C3: {
        "use_outline": True,
        "use_structured_planning": True,
        "use_state": True,
    },
    Condition.C4: {
        "use_outline": True,
        "use_structured_planning": True,
        "use_state": True,
        "use_critique": True,
        "use_craft_gate": True,
    },
    Condition.FULL: {
        "use_outline": True,
        "use_structured_planning": True,
        "use_graph": True,
        "use_state": True,
        "use_critique": True,
        "use_craft_gate": True,
        "use_promises": True,
        "use_discourse": True,
    },
}


def features_for(condition: Condition) -> Features:
    """Resolve the enable flags for a condition preset."""
    return Features(**_PRESETS[condition])


class RunConfig(BaseModel):
    """The full recipe for one supervisor run.

    ``backends`` maps each role (planner/drafter/judge/extractor) to a backend label
    (default ``claude`` for all — build-plan §7 subscription runtime). ``feature_overrides``
    lets a run flip individual :class:`Features` flags on top of the condition preset.
    """

    condition: Condition = Condition.FULL
    backends: dict[str, str] = Field(
        default_factory=lambda: {role: "claude" for role in ROLES}
    )

    # Quality dial + deal-breakers seed (reconciled into the dossier by the interpreter).
    quality_target: str = "high"
    forbidden_failure_modes: list[str] = Field(default_factory=list)

    # Generation knobs.
    n_candidates: int = 4
    critique_rounds: int = 2
    gate_error_free_threshold: float = 0.8
    register_floor: str = "medium"  # LayerASeverity name
    context_word_budget: int | None = None

    # Model selection: explicit, never the CLI session default. Sonnet by default
    # (frontier quality is the judge/critic tier decision, not the bulk-drafting one);
    # override per role via `models` (e.g. {"judge": "opus"}).
    default_model: str = "sonnet"
    models: dict[str, str] = Field(default_factory=dict)

    # Planning knobs.
    act_count: int = 3
    max_chapters_per_frontier: int = 3
    # H1 ablation arm: False = plan the whole chapter sequence once (DOC-style fixed
    # outline) instead of the DOME per-chapter frontier replan (paper §6.1 H1 baseline).
    dynamic_frontier: bool = True

    # Stop conditions.
    target_words: int = 6000
    # Max chapters to realize. None (default) derives from target_words at ~2500
    # words/chapter plus one slack chapter — the Phase 4 novella stress run stalled
    # at 1 chapter of a 15K target because this defaulted to 1. Chapter-scale
    # benchmark runs pin it to 1 explicitly (benchmark.item_to_config).
    chapter_budget: int | None = None

    timeout_s: float = 300.0

    # Per-component flag overrides on top of the condition preset (None = use preset).
    feature_overrides: dict[str, bool] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _fill_backends(self) -> "RunConfig":
        for role in ROLES:
            self.backends.setdefault(role, "claude")
        if self.chapter_budget is None:
            self.chapter_budget = max(1, -(-self.target_words // 2500) + 1)
        return self

    def features(self) -> Features:
        """The resolved enable flags: the condition preset with any overrides applied."""
        base = features_for(self.condition).model_dump()
        for key, value in self.feature_overrides.items():
            if key not in base:
                raise ValueError(f"unknown feature flag override: {key!r}")
            base[key] = value
        return Features(**base)

    def backend_for(self, role: str) -> str:
        if role not in ROLES:
            raise ValueError(f"unknown role {role!r}; expected one of {ROLES}")
        return self.backends.get(role, "claude")

    def model_for(self, role: str) -> str:
        """Per-role model, defaulting to the run-wide default_model — NEVER the CLI
        session default (2026-07-08: unpinned runs burned the session model's quota)."""
        if role not in ROLES:
            raise ValueError(f"unknown role {role!r}; expected one of {ROLES}")
        return self.models.get(role, self.default_model)


def load_config(path: str | Path, **overrides: Any) -> RunConfig:
    """Load a :class:`RunConfig` from a JSON (or YAML) file, applying keyword overrides.

    ``.yaml``/``.yml`` files are parsed with ``pyyaml`` when it is importable; every other
    extension is parsed as JSON. Keyword ``overrides`` win over the file contents so the CLI
    can override ``--condition`` / ``--target-words`` without editing the file.
    """
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError as exc:  # pragma: no cover - depends on optional dep
            raise ValueError(
                f"{p} is YAML but pyyaml is not installed; use a .json config"
            ) from exc
        data = yaml.safe_load(text) or {}
    else:
        data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError(f"config file {p} must contain a JSON/YAML object")
    data.update({k: v for k, v in overrides.items() if v is not None})
    return RunConfig.model_validate(data)
