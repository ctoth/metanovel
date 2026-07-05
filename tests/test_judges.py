"""Unit tests for the Layer B / Layer D judge passes (no real LLM calls).

A `ScriptedAdapter` returns pre-baked replies (parsed against the schema the pass
passes in, exactly as the real adapter would) so we can exercise window batching,
well-formed and malformed parsing, fail-loud behavior (A9), retry accounting, panel
order determinism under a fixed seed, vote mapping/aggregation, and the verbosity
guard — all deterministically. One live integration test lives at the bottom,
marked `integration` and deselected by `-m "not integration"`.
"""

from __future__ import annotations

import json
import time

import pytest

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.artifacts.control import ChapterPlan
from metanovel.evals.judges import (
    ChecklistItem,
    JudgeError,
    anonymize_names,
    booookscore_pass,
    coke_pass,
    render,
    run_panel,
    sentence_windows,
    tigerscore_pass,
)
from metanovel.evals.judges.prompt_loader import load_prompt
from metanovel.evals.text_units import Sentence

# --------------------------------------------------------------------------- #
# Fakes
# --------------------------------------------------------------------------- #


class ScriptedAdapter(Adapter):
    """Adapter that pops scripted replies and parses them like the real one.

    Each reply is either:
      * a str  -> treated as the model's text; parsed/validated against the pass's
                  schema (malformed_retries=0, no forced error);
      * a dict -> {"text": str?, "error": str?, "malformed_retries": int?} for
                  precise control of error and retry accounting.
    """

    backend = "scripted"

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)
        self.prompts: list[str] = []
        self.schemas: list[object] = []

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
        self.prompts.append(prompt)
        self.schemas.append(schema)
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


class ContentAdapter(Adapter):
    """Panel fake that votes for whichever shown story contains `sentinel`.

    Splits the rendered prompt on the "STORY 2:" marker to see which side the
    sentinel landed on after order randomization, then votes that story number for
    every checklist item — so the canonical winner is deterministic regardless of
    presentation order (exercises true vote de-swapping + aggregation).
    """

    backend = "content"

    def __init__(self, item_ids, sentinel="WINNER"):
        super().__init__()
        self.item_ids = list(item_ids)
        self.sentinel = sentinel

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
        story1_region, _, story2_region = prompt.partition("STORY 2:")
        winner = "1" if self.sentinel in story1_region else "2"
        payload = {
            "item_votes": [{"item_id": i, "winner": winner} for i in self.item_ids],
            "note": None,
        }
        parsed, error = parse_and_validate(json.dumps(payload), schema)
        now = time.time()
        return AdapterResult(
            backend=self.backend,
            session_id="content-session",
            text=json.dumps(payload),
            parsed=parsed,
            started_at=now,
            finished_at=now,
            duration_s=0.0,
            error=error,
            malformed_retries=0,
        )


class TieAdapter(Adapter):
    """Panel fake that ties every checklist item (for order-determinism tests)."""

    backend = "tie"

    def __init__(self, item_ids):
        super().__init__()
        self.item_ids = list(item_ids)

    def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
        payload = {
            "item_votes": [{"item_id": i, "winner": "tie"} for i in self.item_ids],
            "note": None,
        }
        parsed, error = parse_and_validate(json.dumps(payload), schema)
        now = time.time()
        return AdapterResult(
            backend=self.backend,
            session_id="tie-session",
            text=json.dumps(payload),
            parsed=parsed,
            started_at=now,
            finished_at=now,
            duration_s=0.0,
            error=error,
            malformed_retries=0,
        )


THREE_SENTENCES = "The ship docked at dawn. The captain waited. No cargo came."


# --------------------------------------------------------------------------- #
# prompt loader
# --------------------------------------------------------------------------- #


def test_render_substitutes_known_and_leaves_braces():
    template = 'Hello {name}. JSON stays: {"k": 1}. Unknown {other} intact.'
    out = render(template, name="world")
    assert "Hello world." in out
    assert '{"k": 1}' in out  # JSON braces untouched
    assert "{other}" in out  # unknown token untouched


def test_prompt_files_exist_and_have_variables():
    assert "{numbered_sentences}" in load_prompt("booookscore-pass.md")
    assert "{chapter_text}" in load_prompt("tigerscore-pass.md")
    assert "{aspect_block}" in load_prompt("coke-pass.md")


# --------------------------------------------------------------------------- #
# BooookScore: window math
# --------------------------------------------------------------------------- #


def _dummy_sentences(n):
    return [Sentence(text=f"s{i}", start=0, end=0) for i in range(n)]


def test_sentence_windows_math():
    windows = sentence_windows(_dummy_sentences(100), 40)
    assert [len(w) for w in windows] == [40, 40, 20]


def test_sentence_windows_exact_and_single():
    assert [len(w) for w in sentence_windows(_dummy_sentences(80), 40)] == [40, 40]
    assert [len(w) for w in sentence_windows(_dummy_sentences(10), 40)] == [10]
    assert sentence_windows([], 40) == []


def test_sentence_windows_rejects_bad_size():
    with pytest.raises(ValueError):
        sentence_windows(_dummy_sentences(3), 0)


# --------------------------------------------------------------------------- #
# BooookScore: parsing, windowing, fail-loud, retries
# --------------------------------------------------------------------------- #


def test_booookscore_wellformed_single_window():
    reply = json.dumps(
        {"annotations": [
            {"index": 1, "errors": [
                {"error_type": "inconsistency", "explanation": "captain waits but ship empty"}
            ]}
        ]}
    )
    adapter = ScriptedAdapter([reply])
    report = booookscore_pass(THREE_SENTENCES, adapter)

    assert len(report.sentences) == 3
    assert report.sentences[0].is_error_free
    assert not report.sentences[1].is_error_free
    assert report.sentences[1].errors[0].error_type.value == "inconsistency"
    assert report.error_free_proportion == pytest.approx(2 / 3)
    assert report.error_counts() == {"inconsistency": 1}
    assert report.meta.calls == 1
    assert report.meta.prompt_path.endswith("booookscore-pass.md")
    # Sentences are numbered by chapter-wide index in the prompt.
    assert "[0]" in adapter.prompts[0] and "[2]" in adapter.prompts[0]


def test_booookscore_windows_map_global_indices():
    # window_size=2 over 3 sentences -> 2 windows / 2 calls; index 2 lands in window 2.
    reply1 = json.dumps({"annotations": []})
    reply2 = json.dumps(
        {"annotations": [
            {"index": 2, "errors": [
                {"error_type": "causal_omission", "explanation": "no reason cargo missing"}
            ]}
        ]}
    )
    adapter = ScriptedAdapter([reply1, reply2])
    report = booookscore_pass(THREE_SENTENCES, adapter, window_size=2)

    assert adapter.prompts and report.meta.calls == 2
    assert [s.index for s in report.sentences] == [0, 1, 2]
    assert report.sentences[2].errors[0].error_type.value == "causal_omission"
    assert report.error_free_proportion == pytest.approx(2 / 3)
    # Second window's prompt addresses sentence index 2, not a reset-to-0 index.
    assert "[2]" in adapter.prompts[1]


def test_booookscore_fails_loudly_on_adapter_error():
    adapter = ScriptedAdapter([{"error": "timeout after 300s"}])
    with pytest.raises(JudgeError, match="timeout"):
        booookscore_pass(THREE_SENTENCES, adapter)


def test_booookscore_fails_loudly_on_unparseable_json():
    # No forced error, but a schema-invalid reply -> parse_and_validate errors -> JudgeError.
    adapter = ScriptedAdapter(["not json at all"])
    with pytest.raises(JudgeError):
        booookscore_pass(THREE_SENTENCES, adapter)


def test_booookscore_sums_malformed_retries_across_windows():
    reply = {"text": json.dumps({"annotations": []}), "malformed_retries": 1}
    adapter = ScriptedAdapter([dict(reply), dict(reply)])
    report = booookscore_pass(THREE_SENTENCES, adapter, window_size=2)
    assert report.meta.malformed_retries == 2
    assert report.meta.calls == 2


# --------------------------------------------------------------------------- #
# TIGERScore
# --------------------------------------------------------------------------- #


def test_tigerscore_wellformed_with_context():
    reply = json.dumps(
        {"errors": [
            {"location": "opening paragraph", "aspect": "pacing",
             "severity": "minor", "explanation": "slow start", "penalty": -1.0},
            {"location": "the reveal", "aspect": "motivation",
             "severity": "major", "explanation": "unmotivated betrayal", "penalty": -3.5},
        ]}
    )
    plan = ChapterPlan(chapter_id="ch_1", index=0, objective="introduce the heist crew")
    adapter = ScriptedAdapter([reply])
    report = tigerscore_pass(THREE_SENTENCES, adapter, chapter_plan=plan)

    assert len(report.errors) == 2
    assert report.total_penalty == pytest.approx(-4.5)
    assert report.errors[1].severity.value == "major"
    assert report.meta.prompt_path.endswith("tigerscore-pass.md")
    # The plan objective is serialized into the prompt context.
    assert "heist crew" in adapter.prompts[0]


def test_tigerscore_penalty_out_of_range_fails_loudly():
    reply = json.dumps(
        {"errors": [
            {"location": "x", "aspect": "y", "severity": "major",
             "explanation": "z", "penalty": -6.0}  # below the -5.0 floor
        ]}
    )
    with pytest.raises(JudgeError):
        tigerscore_pass(THREE_SENTENCES, ScriptedAdapter([reply]))


def test_tigerscore_no_plan_still_runs():
    adapter = ScriptedAdapter([json.dumps({"errors": []})])
    report = tigerscore_pass(THREE_SENTENCES, adapter)
    assert report.errors == []
    assert "(no plan supplied)" in adapter.prompts[0]


# --------------------------------------------------------------------------- #
# CoKe
# --------------------------------------------------------------------------- #


def test_coke_wellformed_keyword_first():
    reply = json.dumps(
        {"ratings": [
            {"aspect": "opening", "keywords": ["in medias res", "vivid dock"],
             "rationale": "strong sensory hook", "score": 4},
            {"aspect": "novelty", "keywords": ["stock heist setup"],
             "rationale": "familiar beats", "score": 2},
        ]}
    )
    adapter = ScriptedAdapter([reply])
    report = coke_pass(THREE_SENTENCES, adapter)

    assert [r.aspect for r in report.ratings] == ["opening", "novelty"]
    assert report.ratings[0].keywords == ["in medias res", "vivid dock"]
    assert report.ratings[0].score == 4
    assert report.meta.prompt_path.endswith("coke-pass.md")
    # All 10 StoryER aspects are named in the prompt.
    assert "character_shaping" in adapter.prompts[0]


def test_coke_out_of_range_score_fails_loudly():
    reply = json.dumps(
        {"ratings": [
            {"aspect": "opening", "keywords": ["x"], "rationale": "y", "score": 9}
        ]}
    )
    with pytest.raises(JudgeError):
        coke_pass(THREE_SENTENCES, ScriptedAdapter([reply]))


# --------------------------------------------------------------------------- #
# Panel: anonymization
# --------------------------------------------------------------------------- #


def test_anonymize_names_word_boundaried_and_consistent():
    text = "Thrawn studied the map. Thrawn's fleet waited. Pellaeon saluted."
    anon, mapping = anonymize_names(text, ["Thrawn", "Pellaeon"])
    assert "Thrawn" not in anon
    assert "Pellaeon" not in anon
    # Each name maps to one placeholder, used consistently.
    assert anon.count(mapping["Thrawn"]) == 2
    assert mapping["Thrawn"] != mapping["Pellaeon"]


def test_anonymize_names_longest_first():
    text = "John Smith met John."
    anon, mapping = anonymize_names(text, ["John", "John Smith"])
    # "John Smith" replaced as a unit, not mangled by the shorter "John".
    assert mapping["John Smith"] in anon
    assert "John Smith" not in anon


# --------------------------------------------------------------------------- #
# Panel: order determinism, mapping, aggregation, verbosity
# --------------------------------------------------------------------------- #

PERSONAS = ["a demanding literary critic", "an average genre reader", "a developmental editor"]
CHECKLIST = [
    ChecklistItem(id="coherence", question="Which story has the more coherent plot?"),
    ChecklistItem(id="ending", question="Which story has the stronger ending?"),
]
ITEM_IDS = [c.id for c in CHECKLIST]


def test_panel_order_randomization_deterministic_under_seed():
    r1 = run_panel("A text one", "B text two", TieAdapter(ITEM_IDS),
                   personas=PERSONAS, checklist=CHECKLIST, seed=42)
    r2 = run_panel("A text one", "B text two", TieAdapter(ITEM_IDS),
                   personas=PERSONAS, checklist=CHECKLIST, seed=42)
    assert r1.presentation_orders == r2.presentation_orders
    assert len(r1.presentation_orders) == len(PERSONAS)
    assert r1.overall_winner == "tie"  # everyone tied
    for iid in ITEM_IDS:
        assert r1.item_tallies[iid]["tie"] == len(PERSONAS)


def test_panel_maps_votes_back_to_canonical_and_aggregates():
    # A carries the sentinel -> A must win regardless of per-persona order.
    text_a = "WINNER. A coherent tale with a clean, earned close."
    text_b = "A muddled tale that fizzles out."
    result = run_panel(text_a, text_b, ContentAdapter(ITEM_IDS),
                       personas=PERSONAS, checklist=CHECKLIST, seed=7)

    assert result.overall_winner == "A"
    for iid in ITEM_IDS:
        assert result.item_tallies[iid]["A"] == len(PERSONAS)
        assert result.item_tallies[iid]["B"] == 0
    assert len(result.verdicts) == len(PERSONAS)
    assert all(v.overall == "A" for v in result.verdicts)


def test_panel_verbosity_guard_flags_long_winner():
    long_winner = "WINNER " + "and it went on and on " * 40
    short_loser = "Terse."
    result = run_panel(long_winner, short_loser, ContentAdapter(ITEM_IDS),
                       personas=["a reader"], checklist=CHECKLIST, seed=1)
    assert result.overall_winner == "A"
    assert result.length_ratio > 1.5
    assert result.verbosity_flag is True


def test_panel_verbosity_guard_quiet_when_lengths_close():
    winner = "WINNER coherent and complete story here now."
    loser = "A decent enough story sitting right beside it."
    result = run_panel(winner, loser, ContentAdapter(ITEM_IDS),
                       personas=["a reader"], checklist=CHECKLIST, seed=1)
    assert result.overall_winner == "A"
    assert result.verbosity_flag is False


def test_panel_fails_loudly_on_adapter_error():
    class BoomAdapter(Adapter):
        backend = "boom"

        def run(self, prompt, system_prompt=None, schema=None, timeout_s=300):
            now = time.time()
            return AdapterResult(
                backend="boom", session_id=None, text="", parsed=None,
                started_at=now, finished_at=now, duration_s=0.0,
                error="backend error: boom", malformed_retries=0,
            )

    with pytest.raises(JudgeError, match="boom"):
        run_panel("a", "b", BoomAdapter(), personas=["r"], checklist=CHECKLIST, seed=1)


def test_panel_requires_personas_and_checklist():
    with pytest.raises(ValueError):
        run_panel("a", "b", TieAdapter(ITEM_IDS), personas=[], checklist=CHECKLIST, seed=1)
    with pytest.raises(ValueError):
        run_panel("a", "b", TieAdapter([]), personas=["r"], checklist=[], seed=1)


# --------------------------------------------------------------------------- #
# Live integration (deselected by -m "not integration")
# --------------------------------------------------------------------------- #


@pytest.mark.integration
def test_booookscore_live_claude_excerpt():
    from metanovel.adapters import ClaudeAdapter

    excerpt = (
        "The freighter dropped out of hyperspace at the edge of the system. "
        "Captain Vale checked the sensor board and frowned. "
        "There should have been an escort waiting. "
        "Instead the void was empty, the beacon silent. "
        "She keyed the comm and got only static. "
        "Behind her, the crew fell quiet. "
        "The cargo they carried was not on any manifest. "
        "If the escort had been intercepted, someone already knew that. "
        "Vale ordered the shields raised. "
        "Then the first blip appeared on the edge of the scope."
    )
    adapter = ClaudeAdapter(working_dir=r"C:\Users\Q\code\metanovel", allowed_tools=[])
    try:
        report = booookscore_pass(excerpt, adapter, timeout_s=180)
    finally:
        adapter.close()

    assert report.meta.calls == 1
    assert len(report.sentences) >= 8
    assert 0.0 <= report.error_free_proportion <= 1.0
    print(
        f"\n[live booookscore] sentences={len(report.sentences)} "
        f"error_free_proportion={report.error_free_proportion:.3f} "
        f"error_counts={report.error_counts()} "
        f"malformed_retries={report.meta.malformed_retries}"
    )
