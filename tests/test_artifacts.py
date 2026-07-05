"""Tests for the v0 artifact schemas (src/metanovel/artifacts).

Covers, per the Phase 0 gate (build-plan-2026-07-04.md §8):
  - round-trip: fixture file -> model -> JSON -> model, equal
  - extra-field rejection (extra="forbid") across every artifact family
  - one invalid-fixture rejection per family
  - JSON-schema export smoke for every exported model

Fixtures live in tests/fixtures/artifacts/ and describe one coherent mini-story
(a smuggler, a customs officer, and a fence) so they cross-reference plausibly.
"""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest
from pydantic import ValidationError

import metanovel.artifacts as artifacts
from metanovel.artifacts import (
    ActLandmark,
    ArtifactModel,
    CandidateSet,
    CausalEventGraph,
    ChapterFrontier,
    Critique,
    LayeredCanon,
    PlanForNarrating,
    PremiseDossier,
    PromiseLedger,
    RevisionPair,
    ScenePacket,
    StyleBible,
    TensionCurve,
    WorldStateLedger,
)

FIXTURES = Path(__file__).parent / "fixtures" / "artifacts"

# Each valid fixture file mapped to the model that should load it.
VALID_FIXTURES: dict[str, type[ArtifactModel]] = {
    "premise_dossier.json": PremiseDossier,
    "act_landmark.json": ActLandmark,
    "causal_event_graph.json": CausalEventGraph,
    "chapter_frontier.json": ChapterFrontier,
    "world_state_ledger.json": WorldStateLedger,
    "promise_ledger.json": PromiseLedger,
    "plan_for_narrating.json": PlanForNarrating,
    "tension_curve.json": TensionCurve,
    "style_bible.json": StyleBible,
    "scene_packet.json": ScenePacket,
    "critique.json": Critique,
    "revision_pair.json": RevisionPair,
    "candidate_set.json": CandidateSet,
    "layered_canon.json": LayeredCanon,
}

# One invalid fixture per artifact family; each carries a single realistic defect.
INVALID_FIXTURES: dict[str, type[ArtifactModel]] = {
    "control_bad_kernel_satellite.json": CausalEventGraph,
    "state_bad_item_state.json": WorldStateLedger,
    "promises_bad_status.json": PromiseLedger,
    "discourse_bad_psychic_distance.json": PlanForNarrating,
    "generation_bad_severity.json": Critique,
    "canon_bad_layer_kind.json": LayeredCanon,
}


def _exported_models() -> list[type[ArtifactModel]]:
    """Every ArtifactModel subclass exported from the package (excluding the base)."""
    models: list[type[ArtifactModel]] = []
    for name in artifacts.__all__:
        obj = getattr(artifacts, name)
        if (
            inspect.isclass(obj)
            and issubclass(obj, ArtifactModel)
            and obj is not ArtifactModel
        ):
            models.append(obj)
    return models


@pytest.mark.parametrize("filename,model", VALID_FIXTURES.items(), ids=list(VALID_FIXTURES))
def test_roundtrip(filename: str, model: type[ArtifactModel], tmp_path: Path) -> None:
    """Load a fixture, dump it, reload it, and confirm the two models are equal."""
    original = model.from_json_file(FIXTURES / filename)
    out = tmp_path / filename
    original.to_json_file(out)
    reloaded = model.from_json_file(out)
    assert reloaded == original


@pytest.mark.parametrize("filename,model", VALID_FIXTURES.items(), ids=list(VALID_FIXTURES))
def test_extra_field_rejected(filename: str, model: type[ArtifactModel]) -> None:
    """Injecting an unknown top-level field is rejected (extra='forbid')."""
    original = model.from_json_file(FIXTURES / filename)
    payload = original.model_dump(mode="json")
    payload["__unexpected_field__"] = "nope"
    with pytest.raises(ValidationError):
        model.model_validate(payload)


@pytest.mark.parametrize(
    "filename,model", INVALID_FIXTURES.items(), ids=list(INVALID_FIXTURES)
)
def test_invalid_fixture_rejected(filename: str, model: type[ArtifactModel]) -> None:
    """Each per-family invalid fixture fails validation."""
    with pytest.raises(ValidationError):
        model.from_json_file(FIXTURES / "invalid" / filename)


@pytest.mark.parametrize(
    "model", _exported_models(), ids=[m.__name__ for m in _exported_models()]
)
def test_json_schema_export(model: type[ArtifactModel]) -> None:
    """model_json_schema() succeeds for every exported model."""
    schema = model.model_json_schema()
    assert schema["type"] == "object"


def test_every_valid_fixture_has_a_test() -> None:
    """Guard: every *.json in the fixtures dir is exercised by VALID_FIXTURES."""
    on_disk = {p.name for p in FIXTURES.glob("*.json")}
    assert on_disk == set(VALID_FIXTURES)
