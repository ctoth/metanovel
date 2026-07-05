"""Aggregate entry point for the symbolic checkers (build-plan axiom A4).

`check_all` runs every checker whose required inputs are present and whose family is
enabled in `CheckConfig`. The per-family enable flags are the quality dial (axiom A11):
a low-quality-target run may disable the softer advisory checks; a strict run enables all.

The runner never fabricates inputs. Each check block is guarded by the presence of the
artifacts it needs, so calling `check_all(ledger=my_ledger)` runs only the ledger-derived
checks and stays silent about the rest — no false "all clear" for checks that never ran.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

from pydantic import BaseModel

from metanovel.artifacts.common import StoryTime
from metanovel.artifacts.control import CausalEventGraph, ChapterFrontier
from metanovel.artifacts.promises import PromiseLedger
from metanovel.artifacts.state import ItemState, WorldStateLedger
from metanovel.checks import facts as facts_check
from metanovel.checks import graph as graph_check
from metanovel.checks import items as items_check
from metanovel.checks import knowledge as knowledge_check
from metanovel.checks import promises as promises_check
from metanovel.checks import threats as threats_check
from metanovel.checks.facts import FactTriple
from metanovel.checks.findings import CheckFinding


class CheckConfig(BaseModel):
    """Per-family enable flags (all default on). The quality dial disables softer checks
    for lower quality targets (axiom A11)."""

    facts: bool = True
    items: bool = True
    knowledge_leak: bool = True
    acting_on_unknown: bool = True
    graph: bool = True
    promises: bool = True
    threats: bool = True


def check_all(
    *,
    ledger: WorldStateLedger | None = None,
    graph: CausalEventGraph | None = None,
    promises: PromiseLedger | None = None,
    frontier: ChapterFrontier | None = None,
    # facts
    fact_triples: Mapping[str, FactTriple] | None = None,
    # items
    item_histories: Mapping[str, Sequence[tuple[StoryTime, ItemState]]] | None = None,
    # knowledge leak
    focalizer_id: str | None = None,
    referenced_fact_ids: Iterable[str] | None = None,
    scene_story_time: StoryTime | None = None,
    # acting on unknown
    event_known_to: Mapping[str, set[str]] | None = None,
    # graph connectivity
    setup_event_id: str | None = None,
    resolution_event_id: str | None = None,
    # promises
    current_chapter: int | None = None,
    at_end: bool = False,
    dangling_after_chapters: int = 3,
    stale_trigger_after_chapters: int = 2,
    # threats
    chapter_threat_links: Mapping[str, set[str]] | None = None,
    config: CheckConfig | None = None,
) -> list[CheckFinding]:
    """Run every enabled check whose inputs are available; return all findings.

    Only the arguments a given check needs must be passed; absent inputs skip that check
    silently. See each checker module for the CAN/CANNOT-catch contract.
    """
    cfg = config or CheckConfig()
    findings: list[CheckFinding] = []

    if cfg.facts and ledger is not None:
        if fact_triples is None:
            # Default: use the structured fields carried on the facts themselves
            # (AtomicFact.predicate/value/negated, schema v0.1).
            fact_triples = facts_check.triples_from_facts(ledger.facts)
        findings += facts_check.check_fact_contradictions(
            ledger.facts, triples=fact_triples
        )

    if cfg.items and item_histories is not None:
        findings += items_check.check_item_monotonicity(item_histories)

    if (
        cfg.knowledge_leak
        and ledger is not None
        and focalizer_id is not None
        and referenced_fact_ids is not None
    ):
        findings += knowledge_check.check_focalization_leak(
            focalizer_id,
            referenced_fact_ids,
            ledger.character_knowledge,
            story_time=scene_story_time,
        )

    if cfg.acting_on_unknown and graph is not None:
        findings += knowledge_check.check_acting_on_unknown(
            graph.intentionality_frames, event_known_to=event_known_to
        )

    if cfg.graph and graph is not None:
        findings += graph_check.validate_graph(
            graph,
            setup_event_id=setup_event_id,
            resolution_event_id=resolution_event_id,
        )

    if cfg.promises and promises is not None:
        findings += promises_check.check_promises(
            promises,
            current_chapter=current_chapter,
            at_end=at_end,
            dangling_after_chapters=dangling_after_chapters,
            stale_trigger_after_chapters=stale_trigger_after_chapters,
        )

    if cfg.threats and frontier is not None and ledger is not None:
        findings += threats_check.check_inert_chapters(
            frontier, ledger.threats, chapter_threat_links=chapter_threat_links
        )

    return findings
