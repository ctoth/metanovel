"""Unit tests for the cross-chapter anti-echo index (metanovel.evals.echo) and its
wiring into the drafting rerank and the chapter gate.

Everything here is LLM-free: the index is pure Python, and the drafting tests use a
ScriptedAdapter that pops fixed candidate prose. The load-bearing behaviors pinned:
n-gram accumulation, the domain-term exemption ("terminology is not echo"), echo_score
edge properties (empty index -> 0, identical text -> high), the rerank penalty steering
away from an echoing candidate, and the advisory (non-fatal) gate warning.
"""

from __future__ import annotations

import time

from metanovel.adapters.base import Adapter, AdapterResult, parse_and_validate
from metanovel.artifacts.common import EntityRef
from metanovel.artifacts.control import CastSketch, ChapterPlan, PremiseDossier
from metanovel.artifacts.discourse import DurationMode, PlanForNarrating
from metanovel.artifacts.generation import ScenePacket
from metanovel.artifacts.state import EntityRecord, WorldStateLedger
from metanovel.drafting import DraftingConfig, build_context_bundle, draft_chapter, draft_scene, rerank
from metanovel.drafting.scene_draft import RerankWeights, score_candidate
from metanovel.evals.echo import EchoIndex, domain_terms_from_run, echo_score


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


class ScriptedAdapter(Adapter):
    """Pops scripted replies and parses them like the real adapter (from test_drafting)."""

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
        parsed = None
        error = forced_error
        if forced_error is None and schema is not None:
            parsed, error = parse_and_validate(text, schema)
        now = time.time()
        return AdapterResult(
            backend=self.backend, session_id="scripted", text=text, parsed=parsed,
            started_at=now, finished_at=now, duration_s=0.0, error=error, malformed_retries=0,
        )


def _packet(**kw) -> ScenePacket:
    base = dict(scene_id="scn_1", objective="A quiet watch on the bridge.")
    base.update(kw)
    return ScenePacket(**base)


def _plan(**kw) -> PlanForNarrating:
    base = dict(scene_id="scn_1", duration=DurationMode.scene, psychic_distance=3)
    base.update(kw)
    return PlanForNarrating(**base)


# A distinctive non-domain phrasing the index will hold; a candidate reusing it echoes.
PRIOR = (
    "She watched the rain fall on the empty street below and did not move. "
    "The version of her that wanted to leave stayed very still. "
    "She watched the rain fall on the empty street below and counted."
)
ECHO_CAND = (
    "She watched the rain fall on the empty street below and did not move again. "
    "The version of her that wanted to leave was still there."
)
FRESH_CAND = (
    "Cold light broke across the distant hills. A gull turned once over the harbor, "
    "then dropped behind the seawall without any sound at all."
)


# --------------------------------------------------------------------------- #
# Index accumulation
# --------------------------------------------------------------------------- #


def test_index_accumulates_ngram_counts_across_texts():
    idx = EchoIndex()
    assert idx.is_empty
    idx.add_text("the cat sat on the mat")
    idx.add_text("the cat sat on the roof")
    assert not idx.is_empty
    assert idx.chapters_added == 2
    # "the cat sat" seen in both texts -> count 2; a once-seen trigram -> 1; absent -> 0.
    assert idx.seen_count(("the", "cat", "sat")) == 2
    assert idx.seen_count(("on", "the", "mat")) == 1
    assert idx.seen_count(("never", "seen", "here")) == 0


def test_add_text_updates_all_n_sizes():
    idx = EchoIndex()
    idx.add_text("alpha beta gamma delta epsilon")
    assert idx.seen_count(("alpha", "beta")) == 1  # n=2
    assert idx.seen_count(("alpha", "beta", "gamma")) == 1  # n=3
    assert idx.seen_count(("alpha", "beta", "gamma", "delta")) == 1  # n=4


# --------------------------------------------------------------------------- #
# Domain-term exemption
# --------------------------------------------------------------------------- #


def test_domain_terms_from_run_pulls_entity_and_cast_names():
    ledger = WorldStateLedger(
        entities=[EntityRecord(entity=EntityRef(id="loc_1", name="the Chimaera"))]
    )
    dossier = PremiseDossier(
        premise="p",
        cast_sketches=[CastSketch(entity=EntityRef(id="chr_1", name="Doyle"), sketch="s")],
    )
    terms = domain_terms_from_run(dossier=dossier, ledger=ledger)
    assert "the Chimaera" in terms
    assert "Doyle" in terms


def test_terminology_phrase_is_exempt_but_stylistic_echo_is_not():
    idx = EchoIndex(domain_terms=["Chimaera", "bridge"])
    # "the chimaera's bridge" is mostly domain terms -> exempt; "the way a man" is echo.
    assert idx._is_domain_gram(("the", "chimaera's", "bridge"))
    assert not idx._is_domain_gram(("the", "way", "a", "man"))
    # Pure function words never count as echo.
    assert idx._is_domain_gram(("out", "of", "the"))


def test_echo_score_excludes_domain_terminology():
    prior = "the chimaera's bridge the chimaera's bridge the chimaera's bridge"
    plain = EchoIndex()
    plain.add_text(prior)
    exempt = EchoIndex(domain_terms=["Chimaera", "bridge"])
    exempt.add_text(prior)
    draft = "the chimaera's bridge again"
    # Without the allowlist the reused terminology scores as echo; with it, ~0.
    assert echo_score(draft, plain) > 0.0
    assert echo_score(draft, exempt) == 0.0


# --------------------------------------------------------------------------- #
# echo_score properties
# --------------------------------------------------------------------------- #


def test_echo_score_zero_against_empty_index():
    assert echo_score("any text at all here", EchoIndex()) == 0.0


def test_echo_score_high_for_identical_text():
    text = "a long enough passage of prose to have many overlapping ngrams in it indeed"
    idx = EchoIndex()
    idx.add_text(text)
    # Every ngram of the draft was already seen -> score 1.0.
    assert echo_score(text, idx) == 1.0


def test_echo_score_higher_for_echoing_than_fresh_draft():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    assert echo_score(ECHO_CAND, idx) > echo_score(FRESH_CAND, idx)
    # A wholly fresh continuation shares no ngrams with the prior chapter.
    assert echo_score(FRESH_CAND, idx) == 0.0


def test_echo_score_in_unit_range():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    for text in (PRIOR, ECHO_CAND, FRESH_CAND, ""):
        assert 0.0 <= echo_score(text, idx) <= 1.0


# --------------------------------------------------------------------------- #
# repeated_phrases / top_phrases
# --------------------------------------------------------------------------- #


def test_repeated_phrases_reports_reuse_and_ranks_by_frequency():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    hits = idx.repeated_phrases(ECHO_CAND, min_n=3, min_count=2)
    phrases = [p for p, _prior, _draft in hits]
    # "watched the rain fall" appears twice in PRIOR and is reused by ECHO_CAND.
    assert any("watched the rain fall" in p for p in phrases)
    # Reported prior counts are >= the min_count filter.
    assert all(prior >= 2 for _p, prior, _d in hits)


def test_top_phrases_surfaces_most_repeated_non_domain_phrase():
    idx = EchoIndex(domain_terms=["Chimaera"])
    idx.add_text(PRIOR)
    top = idx.top_phrases(min_n=3, min_count=2, limit=5)
    assert top  # non-empty
    # Ranked by count descending.
    counts = [c for _p, c in top]
    assert counts == sorted(counts, reverse=True)


# --------------------------------------------------------------------------- #
# Rerank penalty wiring
# --------------------------------------------------------------------------- #


def test_score_candidate_echo_penalty_lowers_score():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    kw = dict(constraints=[], word_budget=60, duration=DurationMode.scene, weights=RerankWeights())
    without = score_candidate(ECHO_CAND, **kw)
    with_echo = score_candidate(ECHO_CAND, echo_index=idx, **kw)
    assert with_echo.echo_score > 0.0
    assert with_echo.score < without.score


def test_rerank_demotes_the_echoing_candidate():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    packet = _packet(constraints=[])
    candidates = [("cand_1", ECHO_CAND), ("cand_2", FRESH_CAND)]
    # Without the index the two clean candidates are close; with it the echo loses.
    ranked = rerank(
        candidates, packet=packet, word_budget=60, duration=DurationMode.scene, echo_index=idx
    )
    assert ranked[0].candidate_id == "cand_2"
    assert ranked[0].score > ranked[1].score


def test_draft_scene_picks_fresh_over_echo_with_index():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    adapter = ScriptedAdapter([ECHO_CAND, FRESH_CAND])  # two candidates
    bundle = build_context_bundle(packet=_packet(constraints=[]))
    result = draft_scene(
        adapter, packet=_packet(constraints=[]), plan=_plan(), bundle=bundle,
        word_budget=60, n_candidates=2, echo_index=idx,
    )
    assert result.chosen_text == FRESH_CAND
    # The AVOID-ECHO block reached the prompt (index was non-empty).
    assert "already used in earlier chapters" in adapter.prompts[0]


def test_draft_scene_no_avoid_block_when_index_empty():
    adapter = ScriptedAdapter([FRESH_CAND])
    bundle = build_context_bundle(packet=_packet(constraints=[]))
    draft_scene(
        adapter, packet=_packet(constraints=[]), plan=_plan(), bundle=bundle,
        word_budget=60, n_candidates=1, echo_index=EchoIndex(),
    )
    assert "already used in earlier chapters" not in adapter.prompts[0]


# --------------------------------------------------------------------------- #
# Chapter gate advisory warning
# --------------------------------------------------------------------------- #


def _draft_chapter_with(text: str, echo_index: EchoIndex | None):
    """Draft a one-scene chapter with a single scripted candidate, no judge/state gates."""
    adapter = ScriptedAdapter([text])
    return draft_chapter(
        adapter,
        chapter_plan=ChapterPlan(chapter_id="ch_2", index=2, objective="watch"),
        packets=[_packet(constraints=[])],
        narrating=[_plan()],
        config=DraftingConfig(n_candidates=1, max_critique_rounds=0),
        echo_index=echo_index,
    )


def test_gate_warns_when_chapter_echoes_prior():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    # The chapter reproduces the prior chapter almost verbatim -> echo_score >> 0.10.
    result = _draft_chapter_with(PRIOR, idx)
    assert any("WARNING: cross-chapter echo" in e for e in result.gate_evidence)
    # Advisory only: the echo warning does not fail the chapter.
    assert result.accepted


def test_gate_reports_ok_when_chapter_is_fresh():
    idx = EchoIndex()
    idx.add_text(PRIOR)
    result = _draft_chapter_with(FRESH_CAND, idx)
    assert any("cross-chapter echo_score" in e and "OK" in e for e in result.gate_evidence)
    assert not any("WARNING: cross-chapter echo" in e for e in result.gate_evidence)


def test_gate_skips_echo_check_without_prior_chapters():
    result = _draft_chapter_with(FRESH_CAND, EchoIndex())
    assert any("echo not evaluated" in e for e in result.gate_evidence)


# --------------------------------------------------------------------------- #
# Persistence round-trip
# --------------------------------------------------------------------------- #


def test_index_json_roundtrip_is_stable():
    idx = EchoIndex(domain_terms=["Chimaera"])
    idx.add_text(PRIOR)
    data = idx.to_json_dict()
    restored = EchoIndex.from_json_dict(data)
    assert restored.chapters_added == idx.chapters_added
    assert restored.domain_terms == idx.domain_terms
    assert restored.seen_count(("watched", "the", "rain")) == idx.seen_count(
        ("watched", "the", "rain")
    )
    # Serialization is deterministic (diffable).
    assert restored.to_json_dict() == data
