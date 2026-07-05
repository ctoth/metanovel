"""Interpreter stage — Q's messy brief -> :class:`PremiseDossier` (build-plan §3, §2.1).

The schema-typed successor to the March ``intent_parser`` (prompts/harvested-2026-03).
Where the predecessor emitted a thin flat intent record, this produces the full
development-notebook dossier (paper §5.1): premise, themes, thematic questions,
setting constraints, checkable domain rules, a cast sketch, ending pressures, and the
quality profile carrying Q's first-class deal-breakers (A12).

The dossier's quality profile is reconciled in code with any caller-supplied hint so
the run's quality dial and forbidden-failure tags are authoritative rather than
model-invented (A11/A12): explicit hints win, and hinted failure modes are always
present in the output even if the model dropped them.
"""

from __future__ import annotations

from metanovel.artifacts.control import PremiseDossier, QualityProfile

from ._stage import AdapterLike, provenance, run_schema
from .prompts import render_prompt

_STEP = "interpreter"
_PROMPT = "interpreter"


def _merge_quality(
    parsed: QualityProfile | None, hint: QualityProfile | None
) -> QualityProfile | None:
    """Reconcile the model's quality profile with a caller hint (hint wins).

    The union of forbidden failure modes is preserved (order-stable, deduped) so a
    hinted deal-breaker can never be silently dropped by the model.
    """
    if hint is None:
        return parsed
    if parsed is None:
        return hint
    modes: list[str] = []
    for mode in [*hint.forbidden_failure_modes, *parsed.forbidden_failure_modes]:
        if mode not in modes:
            modes.append(mode)
    return QualityProfile(
        quality_target=hint.quality_target or parsed.quality_target,
        forbidden_failure_modes=modes,
        notes=hint.notes or parsed.notes,
    )


def interpret_brief(
    adapter: AdapterLike,
    brief: str,
    quality_hint: QualityProfile | None = None,
    *,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> PremiseDossier:
    """Turn a messy brief into a :class:`PremiseDossier`.

    ``quality_hint`` seeds the run's quality target and forbidden-failure tags; the
    prompt is told to extract deal-breakers into ``forbidden_failure_modes`` and
    domain constraints into ``domain_rules``, and code guarantees the hint survives.
    Raises :class:`~metanovel.pipeline._stage.PipelineError` on any adapter failure.
    """
    quality_target = quality_hint.quality_target if quality_hint else ""
    forbidden = "\n".join(f"- {m}" for m in quality_hint.forbidden_failure_modes) if quality_hint else ""
    prompt = render_prompt(
        _PROMPT,
        brief=brief,
        quality_target=quality_target or "(unspecified — infer from the brief)",
        forbidden_failure_modes=forbidden or "(none supplied — extract Q's deal-breakers from the brief)",
    )
    parsed = run_schema(adapter, prompt, PremiseDossier, step=_STEP, timeout_s=timeout_s)
    return parsed.model_copy(
        update={
            "quality_profile": _merge_quality(parsed.quality_profile, quality_hint),
            "provenance": provenance(_STEP, adapter, model=model, timestamp=timestamp),
        }
    )
