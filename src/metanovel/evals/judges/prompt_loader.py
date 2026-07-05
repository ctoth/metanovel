"""Load and render judge prompt templates from ``prompts/judges/``.

Prompt text lives on disk, out of Python strings (build-plan §4 / the task spec):
edit a prompt without touching code, and the file path is recorded in every report's
`JudgeMeta` for provenance (A9).

Rendering replaces only the ``{name}`` tokens the caller supplies; any other braces
(e.g. JSON braces in an example) are left verbatim, so templates never need to
escape them.
"""

from __future__ import annotations

import re
from pathlib import Path

# prompt_loader.py -> judges -> evals -> metanovel -> src -> <repo root>
_REPO_ROOT = Path(__file__).resolve().parents[4]
PROMPTS_DIR = _REPO_ROOT / "prompts" / "judges"

_TOKEN_RE = re.compile(r"\{(\w+)\}")


def prompt_path(name: str) -> Path:
    """Absolute path to a judge prompt template (accepts name with or without .md)."""
    filename = name if name.endswith(".md") else f"{name}.md"
    return PROMPTS_DIR / filename


def load_prompt(name: str) -> str:
    """Read a judge prompt template from ``prompts/judges/``."""
    return prompt_path(name).read_text(encoding="utf-8")


def render(template: str, /, **variables: str) -> str:
    """Substitute ``{name}`` tokens for supplied `variables`, leaving others intact.

    Unknown ``{tokens}`` (including JSON braces) pass through unchanged, so a
    template may contain literal braces without escaping. A supplied variable that
    the template never references is simply ignored.
    """

    def _sub(match: re.Match[str]) -> str:
        key = match.group(1)
        return variables[key] if key in variables else match.group(0)

    return _TOKEN_RE.sub(_sub, template)
