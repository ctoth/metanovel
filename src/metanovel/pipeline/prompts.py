"""Load and render pipeline stage prompt templates from ``prompts/pipeline/``.

Prompt text lives on disk, out of Python strings (build-plan §4): a prompt can be
edited without touching code, and its path is recorded in every artifact's
``Provenance`` for traceability (A9). The ``{name}`` token substitution is reused
verbatim from the judges loader (``render``) so JSON braces in a template pass
through unescaped; only this module's ``PROMPTS_DIR`` differs. The judges module is
imported, never modified.
"""

from __future__ import annotations

from pathlib import Path

from metanovel.evals.judges.prompt_loader import render

# prompts.py -> pipeline -> metanovel -> src -> <repo root>
_REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = _REPO_ROOT / "prompts" / "pipeline"


def prompt_path(name: str) -> Path:
    """Absolute path to a pipeline prompt template (accepts name with or without .md)."""
    filename = name if name.endswith(".md") else f"{name}.md"
    return PROMPTS_DIR / filename


def load_prompt(name: str) -> str:
    """Read a pipeline prompt template from ``prompts/pipeline/``."""
    return prompt_path(name).read_text(encoding="utf-8")


def render_prompt(name: str, /, **variables: str) -> str:
    """Load ``name`` and substitute ``{token}`` variables (JSON braces left intact)."""
    return render(load_prompt(name), **variables)
