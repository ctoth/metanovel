"""Tier 1 craft detectors — directly detectable via regex + curated lexicons.

Implements the Tier-1 rows of the anti-pattern catalog in
reports/prose-craft-principles.md §7:

    T1.1 adverb on dialogue tag ("said softly")
    T1.2 redundant default modifier ("dark night")
    T1.3 Orwell pretentious / Latinate diction ("utilize")
    T1.4 hedging filler + "began to / started to"
    T1.5 cliché / dead-metaphor blocklist
    T1.6 LLM-signature diction ("delve", "tapestry", "testament")
    T1.7 passive voice without agent (heuristic; spaCy-refined when available)

T1.8 (low sentence-length variance) is a statistic, not a Finding — see metrics.py.

Each detector is `def detect_*(text: str) -> list[Finding]`. `run_all(text)`
returns the concatenation. All matching is case-insensitive and word-boundary
aware. Detectors never mutate input and never raise on ordinary prose.
"""

from __future__ import annotations

import re

from metanovel.evals import lexicons
from metanovel.evals.findings import Finding, Severity, make_finding
from metanovel.evals.spacy_util import load_pipeline


def _word_alt(words: object) -> str:
    """Regex alternation for a word set, longest-first (avoids prefix shadowing)."""
    return "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))  # type: ignore[arg-type]


def _phrase_alt(phrases: tuple[str, ...]) -> str:
    """Regex alternation for phrases with flexible internal whitespace."""
    return "|".join(re.escape(p).replace(r"\ ", r"\s+") for p in sorted(phrases, key=len, reverse=True))


# --- T1.1 adverb on dialogue tag ----------------------------------------------
_SPEECH_ALT = _word_alt(lexicons.SPEECH_VERBS)
# "said softly" / "said, softly" and "softly said"
_ADVERB_AFTER_TAG_RE = re.compile(
    rf"\b(?P<verb>{_SPEECH_ALT})\b[,]?\s+(?P<adv>[A-Za-z]+ly)\b", re.IGNORECASE
)
_ADVERB_BEFORE_TAG_RE = re.compile(
    rf"\b(?P<adv>[A-Za-z]+ly)\s+(?P<verb>{_SPEECH_ALT})\b", re.IGNORECASE
)
# A small allow-list of -ly words that are not manner adverbs on the tag.
_LY_NONADVERBS = frozenset({"reply", "family", "only", "early", "likely", "supply", "apply"})


def detect_adverb_on_dialogue_tag(text: str) -> list[Finding]:
    """T1.1 — flag manner adverbs attached to a speech verb (Le Guin L4)."""
    findings: list[Finding] = []
    seen: set[tuple[int, int]] = set()
    for rx in (_ADVERB_AFTER_TAG_RE, _ADVERB_BEFORE_TAG_RE):
        for m in rx.finditer(text):
            adv = m.group("adv").lower()
            if adv in _LY_NONADVERBS or len(adv) <= 3:
                continue
            key = (m.start(), m.end())
            if key in seen:
                continue
            seen.add(key)
            findings.append(
                make_finding(
                    "T1.1",
                    text,
                    m.start(),
                    m.end(),
                    Severity.high,
                    f"Adverb '{m.group('adv')}' on dialogue tag "
                    f"'{m.group('verb')}'; put the manner in a stronger verb.",
                )
            )
    return findings


# --- T1.2 redundant default modifier ------------------------------------------
_REDUNDANT_RE = re.compile(
    rf"\b(?:{_phrase_alt(lexicons.REDUNDANT_MODIFIER_PHRASES)})\b", re.IGNORECASE
)


def detect_redundant_modifier(text: str) -> list[Finding]:
    """T1.2 — modifier whose quality the noun already implies (Le Guin L5)."""
    return [
        make_finding(
            "T1.2", text, m.start(), m.end(), Severity.medium,
            f"Redundant modifier: '{m.group(0)}' — the noun already implies it.",
        )
        for m in _REDUNDANT_RE.finditer(text)
    ]


# --- T1.3 Orwell pretentious / Latinate diction -------------------------------
_PRETENTIOUS_RE = re.compile(rf"\b(?:{_word_alt(lexicons.PRETENTIOUS_DICTION.keys())})\b", re.IGNORECASE)


def detect_pretentious_diction(text: str) -> list[Finding]:
    """T1.3 — Latinate word where a short Anglo-Saxon one works (Orwell R2/R5)."""
    findings: list[Finding] = []
    for m in _PRETENTIOUS_RE.finditer(text):
        word = m.group(0).lower()
        plain = lexicons.PRETENTIOUS_DICTION.get(word)
        findings.append(
            make_finding(
                "T1.3", text, m.start(), m.end(), Severity.low,
                f"Pretentious diction '{m.group(0)}'"
                + (f" — prefer '{plain}'." if plain else "."),
            )
        )
    return findings


# --- T1.4 hedging filler + began/started to -----------------------------------
_HEDGING_RE = re.compile(rf"(?:{_phrase_alt(lexicons.HEDGING_PHRASES)})", re.IGNORECASE)
_ONSET_RE = re.compile(
    rf"\b(?P<onset>{_word_alt(lexicons.FILLER_ONSET_VERBS)})\s+to\s+(?P<verb>[a-z]+)\b",
    re.IGNORECASE,
)


def detect_hedging_filler(text: str) -> list[Finding]:
    """T1.4 — verbal padding and "began to <verb>" onsets (Orwell R3, Chekhov C4)."""
    findings: list[Finding] = [
        make_finding(
            "T1.4", text, m.start(), m.end(), Severity.medium,
            f"Hedging filler: '{m.group(0).strip()}' — cut it.",
        )
        for m in _HEDGING_RE.finditer(text)
    ]
    for m in _ONSET_RE.finditer(text):
        findings.append(
            make_finding(
                "T1.4", text, m.start(), m.end(), Severity.low,
                f"'{m.group('onset')} to {m.group('verb')}' — the action likely "
                f"just happens: '{m.group('verb')}'.",
            )
        )
    return findings


# --- T1.5 cliché / dead metaphor ----------------------------------------------
_CLICHE_RE = re.compile(rf"(?:{_phrase_alt(lexicons.CLICHES)})", re.IGNORECASE)


def detect_cliche(text: str) -> list[Finding]:
    """T1.5 — figure of speech seen in print (Orwell R1)."""
    return [
        make_finding(
            "T1.5", text, m.start(), m.end(), Severity.high,
            f"Cliché / dead metaphor: '{m.group(0).strip()}'.",
        )
        for m in _CLICHE_RE.finditer(text)
    ]


# --- T1.6 LLM-signature diction -----------------------------------------------
_LLM_SIG_RE = re.compile(rf"\b(?:{_word_alt(lexicons.LLM_SIGNATURE_WORDS)})\b", re.IGNORECASE)


def detect_llm_signature_diction(text: str) -> list[Finding]:
    """T1.6 — vocabulary tics LLMs over-produce ('delve', 'tapestry')."""
    return [
        make_finding(
            "T1.6", text, m.start(), m.end(), Severity.medium,
            f"LLM-signature word '{m.group(0)}' — appears far above human-fiction rates.",
        )
        for m in _LLM_SIG_RE.finditer(text)
    ]


# --- T1.7 passive voice without agent -----------------------------------------
# Heuristic fallback: be-verb + past participle, not followed by "by <agent>".
_BE_VERBS = frozenset({"was", "were", "is", "are", "been", "be", "being", "am"})
_HEURISTIC_PASSIVE_RE = re.compile(
    r"\b(?P<be>was|were|is|are|been|be|being|am)\s+"
    r"(?P<adv>(?:[a-z]+ly\s+)?)"
    r"(?P<part>[a-z]+(?:ed|en|wn|de|ne|nt|ung|ought|aught))\b",
    re.IGNORECASE,
)
# Participles the -ed/-en heuristic catches but that are usually adjectival/stative.
_PASSIVE_FALSE_FRIENDS = frozenset(
    {
        "red", "bed", "wed", "led", "fed", "sacred", "tired", "hundred", "naked",
        "wicked", "learned", "aged", "rugged", "crooked", "wooden", "golden",
        "sudden", "hidden", "broken", "open", "even", "seven", "often", "children",
        "garden", "kitchen", "certain", "mountain", "captain", "fountain", "burden",
        "green", "been", "queen", "screen", "between", "wont", "front", "content",
    }
)


def _spacy_passive_without_agent(text: str, nlp: object) -> list[Finding]:
    """Dependency-parse passives lacking an agent (`by`-phrase / nsubjpass+agent)."""
    findings: list[Finding] = []
    doc = nlp(text)  # type: ignore[operator]
    for sent in doc.sents:  # type: ignore[attr-defined]
        has_passive_subj = any(t.dep_ == "nsubjpass" for t in sent)
        if not has_passive_subj:
            continue
        has_agent = any(t.dep_ == "agent" for t in sent)  # the "by" agent phrase
        if has_agent:
            continue
        findings.append(
            make_finding(
                "T1.7", text, sent.start_char, sent.end_char, Severity.low,
                "Passive construction without an agent — prefer active voice "
                "(Orwell R4).",
            )
        )
    return findings


def detect_passive_without_agent(text: str) -> list[Finding]:
    """T1.7 — passive voice with no `by`-agent (Orwell R4).

    Uses spaCy dependency parse when available; otherwise a be-verb + participle
    heuristic that skips a curated set of adjectival false friends.
    """
    nlp = load_pipeline()
    if nlp is not None:
        return _spacy_passive_without_agent(text, nlp)

    findings: list[Finding] = []
    for m in _HEURISTIC_PASSIVE_RE.finditer(text):
        part = m.group("part").lower()
        if part in _PASSIVE_FALSE_FRIENDS or part in _BE_VERBS:
            continue
        # Skip if an agent "by" phrase follows within a short window.
        tail = text[m.end() : m.end() + 40].lower()
        if re.match(r"\s+by\s+[a-z]", tail):
            continue
        findings.append(
            make_finding(
                "T1.7", text, m.start(), m.end(), Severity.low,
                f"Possible agentless passive: '{m.group(0).strip()}' (heuristic; "
                "install spaCy for a parse-based check).",
            )
        )
    return findings


def run_all(text: str) -> list[Finding]:
    """Run every Tier-1 detector and return findings sorted by span start."""
    findings: list[Finding] = []
    for fn in (
        detect_adverb_on_dialogue_tag,
        detect_redundant_modifier,
        detect_pretentious_diction,
        detect_hedging_filler,
        detect_cliche,
        detect_llm_signature_diction,
        detect_passive_without_agent,
    ):
        findings.extend(fn(text))
    findings.sort(key=lambda f: (f.span.start, f.detector_id))
    return findings
