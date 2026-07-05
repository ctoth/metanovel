"""Load and render drafting-stage prompt templates from ``prompts/drafting/``.

Mirrors :mod:`metanovel.pipeline.prompts`: prompt text lives on disk (build-plan §4),
edited without touching code, and the ``{name}`` token substitution is reused verbatim
from the judges loader so JSON braces in a template pass through unescaped. Only the
``PROMPTS_DIR`` differs.
"""

from __future__ import annotations

from pathlib import Path

from metanovel.evals.judges.prompt_loader import render

# prompts.py -> drafting -> metanovel -> src -> <repo root>
_REPO_ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = _REPO_ROOT / "prompts" / "drafting"


def prompt_path(name: str) -> Path:
    """Absolute path to a drafting prompt template (accepts name with or without .md)."""
    filename = name if name.endswith(".md") else f"{name}.md"
    return PROMPTS_DIR / filename


def load_prompt(name: str) -> str:
    """Read a drafting prompt template from ``prompts/drafting/``."""
    return prompt_path(name).read_text(encoding="utf-8")


def render_prompt(name: str, /, **variables: str) -> str:
    """Load ``name`` and substitute ``{token}`` variables (JSON braces left intact)."""
    return render(load_prompt(name), **variables)
