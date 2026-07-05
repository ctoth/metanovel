"""Seed stage — :class:`PremiseDossier` (+ landmarks) -> initial state artifacts
(build-plan §3, §2.5-§2.9).

Deterministic and LLM-free: this stage only *projects* the dossier into the typed
state spine so the generation loop starts from a populated store rather than empty
context. It produces three seed artifacts:

  - **World-state ledger** — one entity record per cast sketch; each domain rule
    (physics, fleet logistics) recorded as a standing atomic fact so it is checkable,
    not prose decoration (A12).
  - **Promise ledger** — empty but typed, ready for the extraction pass to fill.
  - **Tension curve target** — a Reagan shape chosen by genre (A1: the mandated arc
    with valleys), sampled at act boundaries derived from the landmark word budgets.

Nothing here calls a model, so it never fails loud; it is pure data transformation.
"""

from __future__ import annotations

from dataclasses import dataclass

from metanovel.artifacts.common import EntityKind, EntityRef
from metanovel.artifacts.control import ActLandmark, PremiseDossier
from metanovel.artifacts.discourse import TensionCurve, TensionPoint
from metanovel.artifacts.promises import PromiseLedger
from metanovel.artifacts.state import (
    AtomicFact,
    EntityRecord,
    PreOrPost,
    WorldStateLedger,
)

from ._stage import provenance

_STEP = "seeds"

# A synthetic entity that owns world-level domain rules (they are about the world, not
# any one character). Uses the ent_* generic-entity id convention (common.py).
_WORLD_ENTITY = EntityRef(id="ent_world", kind=EntityKind.other, name="world")


# --------------------------------------------------------------------------- #
# Reagan emotional-arc presets (Reagan 2016 six shapes)
# --------------------------------------------------------------------------- #
# Piecewise-linear (position, intended-intensity) control points. The intensity is an
# advisory target for the per-position tension reading (build-plan A9: advisory band,
# not a hard gate); the preset *name* records the Reagan shape.
_REAGAN_SHAPES: dict[str, list[tuple[float, float]]] = {
    "rags_to_riches": [(0.0, 0.2), (0.5, 0.5), (1.0, 0.9)],  # rise
    "tragedy": [(0.0, 0.6), (0.5, 0.4), (1.0, 0.1)],  # fall
    "man_in_a_hole": [(0.0, 0.55), (0.45, 0.2), (1.0, 0.75)],  # fall-rise
    "icarus": [(0.0, 0.3), (0.55, 0.85), (1.0, 0.2)],  # rise-fall
    "cinderella": [(0.0, 0.3), (0.4, 0.65), (0.6, 0.25), (1.0, 0.9)],  # rise-fall-rise
    "oedipus": [(0.0, 0.7), (0.35, 0.3), (0.65, 0.7), (1.0, 0.15)],  # fall-rise-fall
}

# Genre keyword -> Reagan shape. First match wins; default is man_in_a_hole (the most
# common human-story shape and a safe non-flat target).
_GENRE_SHAPE: list[tuple[frozenset[str], str]] = [
    (frozenset({"tragedy", "tragic", "horror", "noir", "downfall", "grimdark"}), "icarus"),
    (frozenset({"litrpg", "progression", "cultivation", "power fantasy"}), "rags_to_riches"),
    (frozenset({"mystery", "thriller", "heist", "detective", "suspense"}), "man_in_a_hole"),
    (frozenset({"romance", "coming-of-age", "redemption"}), "cinderella"),
]
_DEFAULT_SHAPE = "man_in_a_hole"


@dataclass
class SeedBundle:
    """The three seed artifacts produced from a dossier."""

    ledger: WorldStateLedger
    promises: PromiseLedger
    tension: TensionCurve


def shape_for_genre(genre: str | None) -> str:
    """Pick a Reagan shape preset for a genre string (keyword match; default fall-rise)."""
    g = (genre or "").casefold()
    for keywords, shape in _GENRE_SHAPE:
        if any(k in g for k in keywords):
            return shape
    return _DEFAULT_SHAPE


def _interp(points: list[tuple[float, float]], position: float) -> float:
    """Piecewise-linear interpolation of a preset curve at ``position`` in [0,1]."""
    if position <= points[0][0]:
        return points[0][1]
    if position >= points[-1][0]:
        return points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= position <= x1:
            if x1 == x0:
                return y1
            t = (position - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return points[-1][1]  # pragma: no cover - covered by the endpoint guards


def _act_boundaries(landmarks: list[ActLandmark]) -> list[float]:
    """Cumulative fractional end-positions of each act from word budgets.

    Falls back to even spacing when budgets are missing/zero so the target curve is
    always act-aligned when landmarks are supplied.
    """
    budgets = [(a.word_budget or 0) for a in landmarks]
    total = sum(budgets)
    if total <= 0:
        n = len(landmarks)
        return [(i + 1) / n for i in range(n)]
    boundaries: list[float] = []
    running = 0
    for b in budgets:
        running += b
        boundaries.append(running / total)
    return boundaries


def _tension_targets(shape: str, landmarks: list[ActLandmark]) -> list[TensionPoint]:
    """Sample the preset shape at the story open, each act boundary, and the close."""
    points = _REAGAN_SHAPES[shape]
    positions: list[tuple[float, str | None]] = [(0.0, "open")]
    for act, boundary in zip(landmarks, _act_boundaries(landmarks)):
        positions.append((boundary, act.dramatic_function or f"act {act.index}"))
    if not landmarks:
        positions.append((1.0, "close"))
    # Dedupe positions (the last act boundary is 1.0) while keeping order.
    seen: set[float] = set()
    targets: list[TensionPoint] = []
    for pos, label in positions:
        rounded = round(pos, 4)
        if rounded in seen:
            continue
        seen.add(rounded)
        targets.append(
            TensionPoint(position=rounded, tension=round(_interp(points, rounded), 4), label=label)
        )
    return targets


def _domain_rule_facts(dossier: PremiseDossier) -> list[AtomicFact]:
    """Project each domain rule into a standing (pre-) atomic fact.

    Domain rules are world invariants (they hold before any event), so ``pre`` with no
    validity bound. ``predicate`` is set to the rule's domain where present so a later
    checker has a stable key; free-text-only rules keep the statement.
    """
    facts: list[AtomicFact] = []
    for i, rule in enumerate(dossier.domain_rules):
        facts.append(
            AtomicFact(
                fact_id=f"fact_seed_{i}",
                statement=rule.statement,
                subject=_WORLD_ENTITY,
                pre_or_post=PreOrPost.pre,
                predicate=(rule.domain or None),
                value=None,
            )
        )
    return facts


def _cast_records(dossier: PremiseDossier) -> list[EntityRecord]:
    records: list[EntityRecord] = []
    for cs in dossier.cast_sketches:
        attributes: dict[str, str] = {}
        if cs.role:
            attributes["role"] = cs.role
        if cs.sketch:
            attributes["sketch"] = cs.sketch
        records.append(EntityRecord(entity=cs.entity, attributes=attributes))
    return records


def seed_state(
    dossier: PremiseDossier,
    landmarks: list[ActLandmark] | None = None,
    *,
    timestamp: str | None = None,
) -> SeedBundle:
    """Project a dossier (and landmarks) into the initial state spine.

    Returns a :class:`SeedBundle` of the world-state ledger, an empty typed promise
    ledger, and a genre-selected tension-curve target. Pure and deterministic.
    """
    landmarks = landmarks or []
    prov = provenance(_STEP, timestamp=timestamp)

    ledger = WorldStateLedger(
        entities=_cast_records(dossier),
        facts=_domain_rule_facts(dossier),
        provenance=prov,
    )
    promises = PromiseLedger(provenance=prov)

    shape = shape_for_genre(dossier.genre)
    tension = TensionCurve(
        shape_preset=shape,
        target_points=_tension_targets(shape, landmarks),
        provenance=prov,
    )
    return SeedBundle(ledger=ledger, promises=promises, tension=tension)
