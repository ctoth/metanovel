"""Scene-packet stage — :class:`ChapterPlan` -> scene packets + per-scene narrating plans
(build-plan §3, §2.8, §2.11; A1/§5).

The director instructs without dictating lines (IBSEN): the model proposes, for each
scene, an objective, participants, causal obligations, and — deliberately — the
discourse parameters that carry the salience budget (A1/§5): a duration mode
(scene/summary/ellipsis so satellites get *permission to be quiet*) and a psychic-
distance band that must vary across the chapter rather than sitting at a uniform
maximum.

Code owns the grounding the model must not hallucinate (A3/A4):

  - **state citations** are resolved from the world-state ledger by entity — for each
    scene participant, the ledger's facts about that entity are attached by fact id;
  - **active promise ids** are pulled from the promise ledger (open/triggered
    commitments), never invented by the model.

:func:`salience_budget_warnings` flags a chapter whose scenes are uniform in duration
mode or psychic distance — the A1 "everything is maximally important" failure surfaced
at the scene grain.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pydantic import Field

from metanovel.artifacts.common import ArtifactModel, EntityKind, EntityRef
from metanovel.artifacts.control import ChapterPlan
from metanovel.artifacts.discourse import (
    DurationMode,
    Frequency,
    NarrativeOrder,
    PlanForNarrating,
)
from metanovel.artifacts.generation import ScenePacket
from metanovel.artifacts.promises import PromiseLedger, PromiseStatus
from metanovel.artifacts.state import WorldStateLedger

from ._stage import AdapterLike, PipelineError, provenance, run_schema
from .prompts import render_prompt

_STEP = "scene_packets"
_PROMPT = "scene_packets"

# Promise statuses that are "in play" for a chapter (eligible to be cited / paid).
_ACTIVE_PROMISE_STATUSES = frozenset({PromiseStatus.open, PromiseStatus.triggered})


class _SceneDraft(ArtifactModel):
    """The model's per-scene proposal: objective + obligations + discourse parameters.

    Entity references are by id only (``participant_ids``, ``setting_id``, ``focalizer_id``);
    code resolves them against the ledger, so the model cannot invent entity metadata.
    """

    scene_id: str  # scn_*
    objective: str
    participant_ids: list[str] = Field(default_factory=list)
    setting_id: str | None = None
    causal_obligations: list[str] = Field(default_factory=list)  # evt_*
    constraints: list[str] = Field(default_factory=list)
    duration: DurationMode = DurationMode.scene
    psychic_distance: int = Field(default=3, ge=1, le=5)
    order: NarrativeOrder = NarrativeOrder.chronological
    focalizer_id: str | None = None
    reveal_policy: str | None = None


class _SceneDraftResponse(ArtifactModel):
    """Wrapper so the adapter can return a list of scene drafts."""

    scenes: list[_SceneDraft] = Field(default_factory=list)


@dataclass
class ScenePacketPlan:
    """The stage output: aligned scene packets and their per-scene narrating plans.

    ``packets[i]`` and ``narrating[i]`` share ``scene_id`` — the generation layer
    (§5) consumes them together (director instruction + discourse plan). ``warnings``
    carries the A1 salience-budget advisories (also available via
    :func:`salience_budget_warnings`).
    """

    packets: list[ScenePacket] = field(default_factory=list)
    narrating: list[PlanForNarrating] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _entity_index(ledger: WorldStateLedger | None) -> dict[str, EntityRef]:
    if ledger is None:
        return {}
    return {rec.entity.id: rec.entity for rec in ledger.entities}


def _resolve_ref(entity_id: str, index: dict[str, EntityRef]) -> EntityRef:
    """Look an entity up in the ledger; fall back to a bare ref if unknown."""
    known = index.get(entity_id)
    if known is not None:
        return known
    return EntityRef(id=entity_id, kind=EntityKind.other)


def _state_citations(participant_ids: list[str], ledger: WorldStateLedger | None) -> list[str]:
    """Fact ids the ledger holds about any scene participant (order-stable, deduped).

    This is the A4 grounding move: rather than trusting the model to remember prior
    facts, we look them up by subject entity and cite them into the packet so the
    drafting prompt is conditioned on real ledger state.
    """
    if ledger is None:
        return []
    wanted = set(participant_ids)
    cited: list[str] = []
    for fact in ledger.facts:
        if fact.subject.id in wanted and fact.fact_id not in cited:
            cited.append(fact.fact_id)
    return cited


def _active_promise_ids(promises: PromiseLedger | None) -> list[str]:
    if promises is None:
        return []
    return [p.promise_id for p in promises.promises if p.status in _ACTIVE_PROMISE_STATUSES]


def salience_budget_warnings(narrating: list[PlanForNarrating]) -> list[str]:
    """Flag uniform-salience risk at the scene grain (A1); empty means varied enough.

    Warns when every scene shares one duration mode (no scene/summary/ellipsis mix —
    nothing gets to be quiet or skipped) or one psychic-distance band (no foregrounding
    variation). A single-scene chapter is exempt (variation is undefined).
    """
    if len(narrating) <= 1:
        return []
    warnings: list[str] = []
    durations = {n.duration for n in narrating}
    if len(durations) == 1:
        only = next(iter(durations))
        warnings.append(
            f"all {len(narrating)} scenes use duration '{only.value}' — no pacing "
            "variation (A1: satellites get no permission to be quiet)."
        )
    distances = {n.psychic_distance for n in narrating if n.psychic_distance is not None}
    if len(distances) == 1:
        warnings.append(
            f"all scenes sit at psychic distance {next(iter(distances))} — no "
            "foregrounding variation (A1)."
        )
    return warnings


def plan_scene_packets(
    adapter: AdapterLike,
    *,
    chapter: ChapterPlan,
    ledger: WorldStateLedger | None = None,
    promises: PromiseLedger | None = None,
    timeout_s: float = 300,
    timestamp: str | None = None,
    model: str | None = None,
) -> ScenePacketPlan:
    """Break ``chapter`` into scene packets + per-scene narrating plans.

    State citations are resolved from ``ledger`` by participant entity; active promise
    ids come from ``promises``. Raises
    :class:`~metanovel.pipeline._stage.PipelineError` if the chapter yields no scenes.
    """
    prompt = render_prompt(
        _PROMPT,
        chapter_index=str(chapter.index),
        objective=chapter.objective,
        obligations="\n".join(f"- {o}" for o in chapter.obligations) or "(none)",
        entering_tensions="\n".join(f"- {t}" for t in chapter.entering_tensions) or "(none)",
        cast=_ledger_cast_text(ledger),
        word_budget=str(chapter.word_budget or "(unspecified)"),
    )
    response = run_schema(
        adapter, prompt, _SceneDraftResponse, step=_STEP, timeout_s=timeout_s
    )
    if not response.scenes:
        raise PipelineError(f"{_STEP}: chapter {chapter.chapter_id} produced no scenes")

    index = _entity_index(ledger)
    active_promises = _active_promise_ids(promises)
    prov = provenance(_STEP, adapter, model=model, timestamp=timestamp)

    packets: list[ScenePacket] = []
    narrating: list[PlanForNarrating] = []
    for draft in response.scenes:
        participants = [_resolve_ref(pid, index) for pid in draft.participant_ids]
        setting = _resolve_ref(draft.setting_id, index) if draft.setting_id else None
        focalizer = _resolve_ref(draft.focalizer_id, index) if draft.focalizer_id else None
        packets.append(
            ScenePacket(
                scene_id=draft.scene_id,
                objective=draft.objective,
                participants=participants,
                setting=setting,
                causal_obligations=draft.causal_obligations,
                state_citations=_state_citations(draft.participant_ids, ledger),
                active_promise_ids=list(active_promises),
                constraints=draft.constraints,
                provenance=prov,
            )
        )
        narrating.append(
            PlanForNarrating(
                scene_id=draft.scene_id,
                order=draft.order,
                duration=draft.duration,
                frequency=Frequency.singulative,
                focalizer=focalizer,
                psychic_distance=draft.psychic_distance,
                reveal_policy=draft.reveal_policy,
            )
        )

    return ScenePacketPlan(
        packets=packets,
        narrating=narrating,
        warnings=salience_budget_warnings(narrating),
    )


def _ledger_cast_text(ledger: WorldStateLedger | None) -> str:
    if ledger is None or not ledger.entities:
        return "(no entities in ledger yet)"
    lines = [
        f"- {rec.entity.id} ({rec.entity.kind.value}): {rec.entity.name or ''}"
        for rec in ledger.entities
    ]
    return "\n".join(lines)
