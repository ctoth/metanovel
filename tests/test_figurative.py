"""Unit tests for the figurative-language QC pass (no real LLM calls).

Covers: the deterministic stock-vehicle pre-filter firing on clichés and staying quiet on
plain prose; the judge pass parsing + fail-loud (A9); the pre-filter/judge merge (span
overlap forces `stock_vehicle`; a miss becomes a new figure); the defect-construction
rules in the critique loop (incoherent -> major defect; stock+decorative -> minor defect
with a CUT recommendation; a figure that pays its weight -> NO defect); and the density
guard. One live integration test at the bottom, marked `integration`.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.drafting.critique_loop import _figurative_critiques
from metanovel.evals.judges import figurative_pass, prefilter_stock_vehicles
from metanovel.evals.judges.protocols import JudgeError

_REPO_ROOT = Path(__file__).resolve().parents[1]


# --------------------------------------------------------------------------- #
# Fake adapter (mirrors tests/test_judges.py ScriptedAdapter)
# --------------------------------------------------------------------------- #


class ScriptedAdapter(Adapter):
    """Adapter that pops scripted replies and parses them like the real one."""

    backend = "scripted"

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)
        self.prompts: list[str] = []

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        text = reply if isinstance(reply, str) else reply.get("text", "")
        forced_error = None if isinstance(reply, str) else reply.get("error")
        retries = 0 if isinstance(reply, str) else reply.get("malformed_retries", 0)

        parsed = None
        error = forced_error
        if forced_error is None and schema is not None:
            parsed, error = parse_and_validate(text, schema)

        now = time.time()
        return AdapterResult(
            backend=self.backend,
            session_id="scripted-session",
            text=text,
            parsed=parsed,
            started_at=now,
            finished_at=now,
            duration_s=0.0,
            error=error,
            malformed_retries=retries,
        )


def _figure(
    span,
    *,
    tenor="x",
    vehicle="y",
    pays_weight=True,
    stock_vehicle=False,
    register_fit=True,
    coherent=True,
    plain_alternative="",
    note="",
):
    return {
        "span_excerpt": span,
        "tenor": tenor,
        "vehicle": vehicle,
        "pays_weight": pays_weight,
        "stock_vehicle": stock_vehicle,
        "register_fit": register_fit,
        "coherent": coherent,
        "plain_alternative": plain_alternative,
        "note": note,
    }


def _reply(figures):
    return json.dumps({"figures": figures})


# --------------------------------------------------------------------------- #
# Deterministic pre-filter
# --------------------------------------------------------------------------- #


def test_prefilter_fires_on_machine_drinking_data():
    hits = prefilter_stock_vehicles("Her recorders drank the data through the night.")
    assert len(hits) == 1
    assert "drank" in hits[0].excerpt


def test_prefilter_fires_on_wave_washing_over():
    text = "A wave of grief washed over her as the airlock cycled."
    labels = {h.label for h in prefilter_stock_vehicles(text)}
    # Both the "a wave of <emotion>" and the "washed over <someone>" patterns are clichés.
    assert any("wave" in l for l in labels)
    assert any("washed" in l for l in labels)


def test_prefilter_quiet_on_plain_prose():
    text = (
        "The receiver held that one bearing, long and cold and patient. "
        "Okoye logged each null result and started the next integration."
    )
    assert prefilter_stock_vehicles(text) == []


def test_prefilter_catches_weight_of_abstraction_and_symphony():
    assert prefilter_stock_vehicles("She felt the weight of history on the bridge.")
    assert prefilter_stock_vehicles("a symphony of alarms filled the corridor")
    assert prefilter_stock_vehicles("the hull flexed like a living thing")


# --------------------------------------------------------------------------- #
# figurative_pass: parsing, merge, density, fail-loud
# --------------------------------------------------------------------------- #


def test_pass_clean_prose_no_defects():
    text = "The captain read the interval and moved on. The solution stayed green."
    adapter = ScriptedAdapter([_reply([])])
    report = figurative_pass(text, adapter)
    assert report.figures == []
    assert report.defects() == []
    assert report.density_per_1000w == pytest.approx(0.0)
    assert report.meta.prompt_path.endswith("figurative-pass.md")
    assert report.meta.calls == 1


def test_pass_paying_figure_is_not_a_defect():
    text = "The mast swung to the same bearing and listened like a sentry at a wall."
    adapter = ScriptedAdapter(
        [_reply([_figure("listened like a sentry at a wall")])]
    )
    report = figurative_pass(text, adapter)
    assert len(report.figures) == 1
    assert report.defects() == []


def test_pass_incoherent_figure_is_a_defect():
    text = "the flat idiom that keeps ceremonies from becoming ones"
    adapter = ScriptedAdapter(
        [_reply([_figure(text, coherent=False, pays_weight=True)])]
    )
    report = figurative_pass(text, adapter)
    defects = report.defects()
    assert len(defects) == 1
    assert "incoherent" in defects[0].defect_reason()


def test_pass_merges_prefilter_hit_forcing_stock_vehicle():
    # Judge extracts the figure but marks it clean; the deterministic filter overrides.
    text = "The receiver drank the data all night."
    adapter = ScriptedAdapter(
        [_reply([_figure("drank the data", stock_vehicle=False, pays_weight=True)])]
    )
    report = figurative_pass(text, adapter)
    assert len(report.figures) == 1  # merged, not duplicated
    assert report.figures[0].stock_vehicle is True
    assert report.defects()  # now a defect


def test_pass_prefilter_adds_figure_judge_missed():
    text = "The recorders drank the data while she slept."
    adapter = ScriptedAdapter([_reply([])])  # judge finds nothing
    report = figurative_pass(text, adapter)
    assert len(report.figures) == 1
    assert report.figures[0].stock_vehicle is True
    assert "stock-vehicle pattern" in report.figures[0].note


def test_pass_density_computed_from_word_count():
    text = " ".join(["word"] * 100)  # 100 words
    adapter = ScriptedAdapter(
        [_reply([_figure("word", pays_weight=True), _figure("word", pays_weight=True)])]
    )
    report = figurative_pass(text, adapter)
    assert report.density_per_1000w == pytest.approx(20.0)  # 2 / 100 * 1000


def test_pass_fails_loudly_on_adapter_error():
    adapter = ScriptedAdapter([{"error": "timeout after 300s"}])
    with pytest.raises(JudgeError, match="timeout"):
        figurative_pass("some prose", adapter)


def test_pass_fails_loudly_on_unparseable_json():
    adapter = ScriptedAdapter(["not json at all"])
    with pytest.raises(JudgeError):
        figurative_pass("some prose", adapter)


# --------------------------------------------------------------------------- #
# Defect construction in the critique loop
# --------------------------------------------------------------------------- #


def test_critiques_incoherent_is_major_stock_is_minor():
    text = "alpha beta gamma delta epsilon"
    adapter = ScriptedAdapter(
        [
            _reply(
                [
                    _figure("alpha", coherent=False, plain_alternative="just say alpha"),
                    _figure("beta", stock_vehicle=True, pays_weight=False, plain_alternative="cut it"),
                ]
            )
        ]
    )
    crits = _figurative_critiques(
        text,
        adapter,
        scene_id="scn_1",
        round_index=0,
        start_seq=0,
        density_ceiling=1e9,  # isolate per-figure construction from the density guard
        timeout_s=10,
    )
    assert len(crits) == 2
    by_ev = {c.evidence: c for c in crits}
    assert by_ev["alpha"].severity.value == "major"  # incoherent
    assert by_ev["beta"].severity.value == "minor"  # stock/decorative
    assert "CUT" in by_ev["beta"].defect
    assert "cut it" in by_ev["beta"].defect  # plain_alternative carried as repair direction


def test_critiques_paying_figure_yields_no_defect():
    text = "the mast listened like a sentry at a wall and that was the whole of it"
    adapter = ScriptedAdapter([_reply([_figure("listened like a sentry at a wall")])])
    crits = _figurative_critiques(
        text, adapter, scene_id="scn_1", round_index=0, start_seq=0,
        density_ceiling=1e9, timeout_s=10,  # isolate from the density guard
    )
    assert crits == []


def test_critiques_density_guard_fires_over_ceiling():
    # 10 words, 3 paying figures -> density 300/1000w, well over a ceiling of 8.
    text = "one two three four five six seven eight nine ten"
    figs = [_figure("one"), _figure("two"), _figure("three")]
    adapter = ScriptedAdapter([_reply(figs)])
    crits = _figurative_critiques(
        text, adapter, scene_id="scn_1", round_index=0, start_seq=0,
        density_ceiling=8.0, timeout_s=10,
    )
    # No per-figure defects (all pay weight), but the density guard adds exactly one.
    assert len(crits) == 1
    assert "density" in crits[0].defect
    assert "over budget" in crits[0].defect


def test_critiques_density_guard_quiet_under_ceiling():
    # A long text with one paying figure stays well under the ceiling.
    text = " ".join(["word"] * 1000)
    adapter = ScriptedAdapter([_reply([_figure("word")])])
    crits = _figurative_critiques(
        text, adapter, scene_id="scn_1", round_index=0, start_seq=0,
        density_ceiling=8.0, timeout_s=10,
    )
    assert crits == []


# --------------------------------------------------------------------------- #
# Live integration (deselected by -m "not integration")
# --------------------------------------------------------------------------- #


@pytest.mark.integration
def test_figurative_live_claude_flags_a_defect():
    from metanovel.adapters import ClaudeAdapter

    chapter = _REPO_ROOT / "runs" / "h-program" / "H3-nostate" / "final" / "ch_1.txt"
    text = chapter.read_text(encoding="utf-8")

    adapter = ClaudeAdapter(working_dir=str(_REPO_ROOT), allowed_tools=[])
    try:
        report = figurative_pass(text, adapter, timeout_s=300)
    finally:
        adapter.close()

    assert report.meta.calls == 1
    assert len(report.defects()) >= 1  # the chapter carries known-weak figures
    print(
        f"\n[live figurative] figures={len(report.figures)} "
        f"defects={len(report.defects())} "
        f"density={report.density_per_1000w:.2f}/1000w "
        f"malformed_retries={report.meta.malformed_retries}"
    )
    for f in report.defects():
        print(f'  DEFECT: "{f.span_excerpt}" — {f.defect_reason()}')
