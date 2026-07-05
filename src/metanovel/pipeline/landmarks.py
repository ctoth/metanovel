"""Landmarks stage — :class:`PremiseDossier` -> act landmarks (build-plan §3, §2.2).

Acts are constraint zones, not labels (paper §5.2): each carries a word budget,
turning-point obligations, entering tensions, closure conditions, and declarative
trajectory constraints. Per A6 the model owns the *structure* (what the turning
points are) while code owns two things the model is bad at:

  1. **Budget arithmetic** — act word budgets are normalized to sum to the dossier's
     target length exactly. Validating this in code, not prose, is A6 discipline:
     the prompt need not do arithmetic and the sum is guaranteed.
  2. **Anti-uniform-salience warnings (A1)** — every act must declare entering
     tensions, and a negative-movement genre must contain at least one degradation
     phase. These are code-side *warnings*, never hard fails (build-plan §3): a
     configurable act structure (3/4/5-act, A11) is honored as given.
"""

from __future__ import annotations

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel
from metanovel.artifacts.control import ActLandmark, PremiseDossier

from ._stage import AdapterLike, run_schema
from .prompts import render_prompt

_STEP = "landmarks"
_PROMPT = "landmarks"

# Genre keywords that call for negative movement — a degradation phase is expected
# somewhere in the act structure (A1; Bremond amelioration/degradation).
_NEGATIVE_GENRE_WORDS = frozenset(
    {
        "tragedy",
        "tragic",
        "horror",
        "cosmic horror",
        "noir",
        "dread",
        "grimdark",
        "dystopia",
        "dystopian",
        "downfall",
        "thriller",
    }
)
# Words in a dramatic function / obligation that read as a degradation phase.
_DEGRADATION_WORDS = frozenset(
    {
        "fall",
        "falls",
        "falling",
        "degrade",
        "degradation",
        "loss",
        "lose",
        "loses",
        "defeat",
        "collapse",
        "decline",
        "descent",
        "ruin",
        "unravel",
        "betrayal",
        "death",
        "despair",
    }
)


class _LandmarkResponse(ArtifactModel):
    """Wrapper so the adapter (which requires a model schema) can return a list."""

    acts: list[ActLandmark] = Field(default_factory=list)


def _normalize_budgets(acts: list[ActLandmark], target: int | None) -> list[ActLandmark]:
    """Rescale act word budgets so they sum to ``target`` exactly.

    Proportional to the model's proposed weights where present; equal split where the
    model left budgets unset or zero. No-op when ``target`` is unknown or there are no
    acts. The last act absorbs the rounding remainder so the sum is exact.
    """
    if target is None or target <= 0 or not acts:
        return acts
    weights = [a.word_budget if (a.word_budget and a.word_budget > 0) else 0 for a in acts]
    total = sum(weights)
    if total <= 0:
        weights = [1] * len(acts)
        total = len(acts)
    budgets = [round(target * w / total) for w in weights]
    budgets[-1] = target - sum(budgets[:-1])  # exact sum
    return [a.model_copy(update={"word_budget": b}) for a, b in zip(acts, budgets)]


def salience_warnings(acts: list[ActLandmark], dossier: PremiseDossier) -> list[str]:
    """Return anti-uniform-salience warnings (A1); empty list means clean.

    Warns when an act declares no entering tensions, and when a negative-movement
    genre has no act carrying a degradation phase. Advisory only — see module docstring.
    """
    warnings: list[str] = []
    for act in acts:
        if not act.entering_tensions:
            warnings.append(
                f"act {act.act_id} (index {act.index}) declares no entering_tensions "
                "— uniform-salience risk (A1)."
            )

    genre = (dossier.genre or "").casefold()
    wants_negative = any(word in genre for word in _NEGATIVE_GENRE_WORDS)
    if wants_negative:
        has_degradation = any(_is_degradation(act) for act in acts)
        if not has_degradation:
            warnings.append(
                f"genre '{dossier.genre}' calls for negative movement but no act "
                "declares a degradation phase (A1; Bremond)."
            )
    return warnings


def _is_degradation(act: ActLandmark) -> bool:
    text = " ".join(
        [
            act.dramatic_function or "",
            *act.turning_point_obligations,
            *act.closure_conditions,
        ]
    ).casefold()
    return any(word in text for word in _DEGRADATION_WORDS)


def plan_landmarks(
    adapter: AdapterLike,
    dossier: PremiseDossier,
    *,
    act_count: int = 3,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> list[ActLandmark]:
    """Produce ``act_count`` act landmarks from ``dossier``, budgets normalized.

    ``act_count`` is the configurable act structure (A11; 3/4/5-act). Word budgets are
    rescaled in code to sum to ``dossier.target_length_words``. Use
    :func:`salience_warnings` on the result for the A1 advisory checks. Raises
    :class:`~metanovel.pipeline._stage.PipelineError` on adapter failure.
    """
    if act_count < 1:
        raise ValueError("act_count must be >= 1")
    prompt = render_prompt(
        _PROMPT,
        act_count=str(act_count),
        premise=dossier.premise,
        genre=dossier.genre or "(unspecified)",
        target_length_words=str(dossier.target_length_words or "(unspecified)"),
        themes="\n".join(f"- {t}" for t in dossier.themes) or "(none)",
        ending_pressures="\n".join(f"- {e}" for e in dossier.ending_pressures) or "(none)",
    )
    response = run_schema(adapter, prompt, _LandmarkResponse, step=_STEP, timeout_s=timeout_s)
    acts = _normalize_budgets(response.acts, dossier.target_length_words)
    return acts
