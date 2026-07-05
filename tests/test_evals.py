"""Tests for the Layer A eval harness (src/metanovel/evals).

Per detector: a positive snippet that must fire and a negative snippet that must
not (examples drawn from reports/prose-craft-principles.md §7). Plus metrics
sanity on a known paragraph and arc functions on synthetic series.

All tests are dependency-free (no spaCy model / vaderSentiment required); the
harness degrades gracefully and the assertions target the always-available paths.
"""

from __future__ import annotations

import math

import pytest

from metanovel.evals import analyze, calibrate, compute_metrics, segment
from metanovel.evals.arc import (
    analyze_arc,
    approximate_entropy,
    hurst_exponent,
    sentiment_series,
)
from metanovel.evals.detectors import tier1, tier2


def _ids(findings) -> set[str]:
    return {f.detector_id for f in findings}


# --------------------------------------------------------------------------- #
# text_units
# --------------------------------------------------------------------------- #
def test_segment_paragraphs_and_sentences():
    text = "The door creaked open. He stepped inside.\n\nDust lay everywhere."
    seg = segment(text)
    assert len(seg.paragraphs) == 2
    # First paragraph has two sentences.
    assert len(seg.paragraphs[0].sentences) == 2
    assert seg.paragraphs[0].sentences[0].text == "The door creaked open."


def test_segment_offsets_roundtrip():
    text = "First sentence here. Second one follows."
    seg = segment(text)
    for s in seg.sentences:
        assert seg.text[s.start : s.end] == s.text


def test_segment_abbreviation_not_split():
    seg = segment("Mr. Smith walked in. He sat down.")
    assert len(seg.sentences) == 2


def test_dialogue_detection():
    text = 'She turned. "Get out," he said. The room went cold.'
    seg = segment(text)
    assert seg.dialogue_word_count() >= 2  # "Get out"
    assert len(seg.dialogue_spans) == 1


# --------------------------------------------------------------------------- #
# Tier 1 detectors — positive fires, negative silent
# --------------------------------------------------------------------------- #
def test_t1_1_adverb_on_dialogue_tag_positive():
    findings = tier1.detect_adverb_on_dialogue_tag('"Stop," she said softly.')
    assert "T1.1" in _ids(findings)


def test_t1_1_negative_no_adverb():
    # Canonical negative from the report: "The door creaked open."
    findings = tier1.detect_adverb_on_dialogue_tag("The door creaked open.")
    assert findings == []


def test_t1_1_negative_plain_tag():
    findings = tier1.detect_adverb_on_dialogue_tag('"Stop," she said.')
    assert findings == []


def test_t1_2_redundant_modifier_positive():
    findings = tier1.detect_redundant_modifier("It was a dark night and cold ice formed.")
    assert "T1.2" in _ids(findings)


def test_t1_2_negative():
    findings = tier1.detect_redundant_modifier("The cold sun gave no heat.")
    assert findings == []


def test_t1_3_pretentious_diction_positive():
    findings = tier1.detect_pretentious_diction("We will utilize the tools to facilitate work.")
    assert "T1.3" in _ids(findings)
    assert len(findings) == 2


def test_t1_3_negative():
    findings = tier1.detect_pretentious_diction("We will use the tools to help.")
    assert findings == []


def test_t1_4_hedging_positive():
    findings = tier1.detect_hedging_filler("It should be noted that she began to walk away.")
    ids = _ids(findings)
    assert "T1.4" in ids
    # Both the hedging phrase and the "began to walk" onset should fire.
    assert len(findings) >= 2


def test_t1_4_negative():
    findings = tier1.detect_hedging_filler("She walked away.")
    assert findings == []


def test_t1_5_cliche_positive():
    findings = tier1.detect_cliche("Her heart pounding in her chest, she felt shivers down her spine.")
    assert "T1.5" in _ids(findings)
    assert len(findings) >= 2


def test_t1_5_negative():
    findings = tier1.detect_cliche("She pushed the food around her plate.")
    assert findings == []


def test_t1_6_llm_signature_positive():
    findings = tier1.detect_llm_signature_diction(
        "Let us delve into the rich tapestry, a testament to the myriad wonders."
    )
    ids_hit = {f.span.excerpt.lower() for f in findings}
    assert "T1.6" in _ids(findings)
    assert len(findings) >= 4  # delve, tapestry, testament, myriad
    assert any("tapestry" in e for e in ids_hit)


def test_t1_6_negative():
    findings = tier1.detect_llm_signature_diction("He dug into the old cloth, proof of many wonders.")
    assert findings == []


def test_t1_7_passive_without_agent_heuristic():
    # Heuristic path (no spaCy model required): agentless passive should fire.
    findings = tier1.detect_passive_without_agent("The door was opened. A decision was made.")
    assert "T1.7" in _ids(findings)


def test_t1_7_active_negative():
    findings = tier1.detect_passive_without_agent("He opened the door. She decided.")
    assert findings == []


def test_tier1_run_all_sorted():
    text = '"Go," she said softly. We must utilize the dark night.'
    findings = tier1.run_all(text)
    starts = [f.span.start for f in findings]
    assert starts == sorted(starts)
    assert {"T1.1", "T1.2", "T1.3"} <= _ids(findings)


# --------------------------------------------------------------------------- #
# Tier 2 detectors
# --------------------------------------------------------------------------- #
def test_t2_1_named_emotion_without_grounding_positive():
    seg = segment("She felt a deep sadness. Nothing else mattered to her at all.")
    findings = tier2.detect_named_emotion_without_grounding(seg)
    assert "T2.1" in _ids(findings)


def test_t2_1_grounded_negative():
    # Emotion named but grounded by concrete sensory detail (cold, glass) => silent.
    seg = segment(
        "A cold dread. She pushed the cracked glass across the rough table, warm blood on it."
    )
    findings = tier2.detect_named_emotion_without_grounding(seg)
    assert findings == []


def test_t2_2_thought_attribution_positive():
    findings = tier2.detect_thought_attribution("She realized she had to leave. He knew it too.")
    assert "T2.2" in _ids(findings)
    assert len(findings) >= 2


def test_t2_2_negative():
    findings = tier2.detect_thought_attribution("Nothing would ever change. She had to leave.")
    assert findings == []


def test_t2_5_abstract_noun_subject_positive():
    findings = tier2.detect_abstract_noun_subject("Silence descended. Dread filled her.")
    assert "T2.5" in _ids(findings)
    assert len(findings) == 2


def test_t2_5_negative_copular():
    # Copular verb after abstract noun is acceptable; should not fire.
    findings = tier2.detect_abstract_noun_subject("Silence was the only answer.")
    assert findings == []


def test_t2_6_editorializing_positive():
    findings = tier2.detect_editorializing("Little did she know, it would change everything.")
    assert "T2.6" in _ids(findings)


def test_t2_6_negative():
    findings = tier2.detect_editorializing("She locked the door and left.")
    assert findings == []


def test_t2_8_exposition_dump_positive():
    para = (
        "Elena had grown up in the coastal town of Marsh End. She had always been "
        "a quiet child. Years ago, before the war, her father had owned a fishing "
        "boat, and she had spent every summer mending nets. She had married young. "
        "She had lost her mother when she was only ten years old, and ever since "
        "she had carried that grief quietly through the long grey winters there."
    )
    seg = segment(para)
    findings = tier2.detect_exposition_dump(seg)
    assert "T2.8" in _ids(findings)


def test_t2_8_dialogue_scene_negative():
    para = (
        '"Where were you?" she asked. He shrugged and crossed the room. '
        '"Out," he said. "Just out." She watched him pour a glass of water '
        "and drink it down in one go, saying nothing more about the night."
    )
    seg = segment(para)
    findings = tier2.detect_exposition_dump(seg)
    assert findings == []


# --------------------------------------------------------------------------- #
# Metrics
# --------------------------------------------------------------------------- #
def test_metrics_known_paragraph():
    text = "The cat sat. The dog ran across the wide green field toward the old barn."
    m = compute_metrics(text)
    assert m.sentence_count == 2
    assert m.word_count == 15
    assert 0.0 <= m.distinct_1 <= 1.0
    assert m.sentence_length_std > 0  # 3-word vs 13-word sentence => real variance


def test_metrics_low_variance_flag():
    # Five equal-length SVO sentences => near-zero sentence-length std (Le Guin L2).
    text = " ".join(["The man saw the dog today." for _ in range(5)])
    m = compute_metrics(text)
    assert m.sentence_length_std == pytest.approx(0.0, abs=1e-9)
    # Heavy repetition => low distinct-1.
    assert m.distinct_1 < 0.5


def test_metrics_emotion_and_sensory_density():
    text = "She felt sadness and fear and anger and grief and dread."
    m = compute_metrics(text)
    assert m.emotion_word_density > 0.3  # emotion-word-dense = "no subtext" signal


def test_metrics_dialogue_ratio():
    text = 'He waited. "I am not going," she said. "Not now, not ever."'
    m = compute_metrics(text)
    assert m.dialogue_ratio > 0.4


def test_metrics_adjective_density_degrades_without_spacy():
    m = compute_metrics("A short plain sentence.")
    # Either spaCy is present (float) or it degrades to None with a recorded field.
    if m.adjective_density is None:
        assert "adjective_density" in m.requires_spacy_fields


# --------------------------------------------------------------------------- #
# Arc
# --------------------------------------------------------------------------- #
def test_hurst_flat_series_is_low():
    # Constant series has no range => R/S undefined per block; returns None.
    assert hurst_exponent([0.5] * 32) is None


def test_hurst_trending_series_high():
    trend = [i / 64.0 for i in range(64)]  # monotone rise => persistent
    h = hurst_exponent(trend)
    assert h is not None
    assert h > 0.5


def test_approximate_entropy_regular_low():
    regular = [0.0, 1.0] * 32
    chaotic = [math.sin(i) * (i % 7) for i in range(64)]
    ap_reg = approximate_entropy(regular)
    ap_chaos = approximate_entropy(chaotic)
    assert ap_reg is not None and ap_chaos is not None
    assert ap_reg < ap_chaos


def test_sentiment_series_short_text_single_window():
    series, backend = sentiment_series("A short happy line.", window_size=200)
    assert len(series) == 1
    assert backend in {"vader", "fallback-lexicon"}


def test_analyze_arc_dynamic_range():
    text = ("joy happy delight love wonderful triumph " * 40) + \
           ("grief despair terror death misery dread " * 40)
    arc = analyze_arc(text, window_size=50, step=25)
    assert arc.n_windows >= 3
    assert arc.std_dev > 0.0  # a rise-then-fall should have nonzero range


# --------------------------------------------------------------------------- #
# Runner
# --------------------------------------------------------------------------- #
def test_analyze_end_to_end():
    text = (
        '"You never listen," she said softly. Little did he know, the dark night '
        "would change everything. Silence descended. She felt a wave of sadness "
        "washed over her as she began to cry."
    )
    report = analyze(text)
    ids = {f.detector_id for f in report.findings}
    # A snippet stuffed with anti-patterns should trip several detectors.
    assert {"T1.1", "T1.5", "T2.5", "T2.6"} <= ids
    assert report.metrics.word_count > 0
    assert report.arc.n_windows >= 1


def test_analyze_clean_prose_few_findings():
    # Chekhov-compliant concrete prose should trip far fewer detectors.
    text = (
        "She pushed the food around her plate. The floorboard under the rug "
        "groaned when he stepped past the doorway. Glass glittered on the mill dam."
    )
    report = analyze(text)
    high = [f for f in report.findings if f.severity.value == "high"]
    assert high == []


def test_findings_per_1000_words():
    report = analyze("We utilize things. " * 20)
    rates = report.findings_per_1000_words()
    assert rates.get("T1.3", 0) > 0


def test_calibrate_bands():
    docs = [
        ("a", "The cat sat. The dog ran fast across the wide field toward the barn."),
        ("b", "Rain fell. She walked a long way home through the grey streets alone."),
        ("c", "He waited by the door. Nothing moved. The clock ticked in the hall."),
    ]
    bands = calibrate(docs)
    assert bands.n_documents == 3
    assert "sentence_length_std" in bands.metric_bands
    b = bands.metric_bands["sentence_length_std"]
    assert b.p10 <= b.p50 <= b.p90
