"""Tier 2 craft detectors — the parse-checkable subset of catalog Tier 2.

Implements the rows from reports/prose-craft-principles.md §7 Tier 2 that are
checkable without full semantic understanding (T2.3 head-hopping, T2.4 rhyme,
T2.7 generic-detail are left for a later pass):

    T2.1 named emotion without nearby sensory grounding
    T2.2 thought-attribution tag ("she realized", "he knew")
    T2.5 abstract noun as sentence subject ("Silence descended")
    T2.6 narrator editorializing ("little did she know")
    T2.8 exposition dump (biographical / past-perfect run) — best-effort, low-conf

Each detector is `def detect_*(seg | text) -> list[Finding]`. Emotion/exposition
work per-paragraph (they need the paragraph window), so those take a
`Segmentation`; the phrase-pattern detectors take raw text.
"""

from __future__ import annotations

import re

from metanovel.evals import lexicons
from metanovel.evals.findings import Finding, Severity, make_finding
from metanovel.evals.text_units import Segmentation, segment, word_tokens


def _word_alt(words: object) -> str:
    return "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))  # type: ignore[arg-type]


def _phrase_alt(phrases: tuple[str, ...]) -> str:
    return "|".join(
        re.escape(p).replace(r"\ ", r"\s+") for p in sorted(phrases, key=len, reverse=True)
    )


# --- T2.1 named emotion without nearby sensory grounding ----------------------
_EMOTION_RE = re.compile(rf"\b(?:{_word_alt(lexicons.EMOTION_WORDS)})\b", re.IGNORECASE)


def detect_named_emotion_without_grounding(seg: Segmentation) -> list[Finding]:
    """T2.1 — an emotion is named but the paragraph has no concrete sensory detail.

    Chekhov C1 / Gardner G3: name an emotion only when the physical cause is
    rendered. Grounding window = the containing paragraph.
    """
    findings: list[Finding] = []
    for para in seg.paragraphs:
        tokens = set(word_tokens(para.text))
        has_sensory = bool(tokens & lexicons.ALL_SENSORY_WORDS)
        if has_sensory:
            continue
        for m in _EMOTION_RE.finditer(para.text):
            abs_start = para.start + m.start()
            abs_end = para.start + m.end()
            findings.append(
                make_finding(
                    "T2.1", seg.text, abs_start, abs_end, Severity.medium,
                    f"Named emotion '{m.group(0)}' with no concrete sensory detail "
                    "in the paragraph — render the physical cause instead.",
                )
            )
    return findings


# --- T2.2 thought-attribution tags --------------------------------------------
_THOUGHT_RE = re.compile(rf"(?:{_phrase_alt(lexicons.THOUGHT_ATTRIBUTION_PATTERNS)})", re.IGNORECASE)


def detect_thought_attribution(text: str) -> list[Finding]:
    """T2.2 — cognition tags that block free indirect style (Wood W1)."""
    return [
        make_finding(
            "T2.2", text, m.start(), m.end(), Severity.low,
            f"Thought-attribution tag '{m.group(0)}' — in close third, free "
            "indirect style usually carries this without the tag.",
        )
        for m in _THOUGHT_RE.finditer(text)
    ]


# --- T2.5 abstract noun as sentence subject -----------------------------------
# "Silence descended.", "Dread filled her.", "Hope flickered in his chest."
_ABSTRACT_SUBJECT_RE = re.compile(
    rf"(?:^|(?<=[.!?\"”]\s)|(?<=[.!?\"”]\s\s))"
    rf"(?P<subj>{_word_alt(lexicons.ABSTRACT_SUBJECT_NOUNS)})\s+"
    rf"(?P<verb>[a-z]+(?:ed|s)?)\b",
    re.IGNORECASE | re.MULTILINE,
)
# Verbs that make an abstract subject acceptable (copular/relational) — skip these.
_ABSTRACT_OK_VERBS = frozenset({"is", "was", "were", "are", "means", "meant", "seems", "seemed"})


def detect_abstract_noun_subject(text: str) -> list[Finding]:
    """T2.5 — abstract noun in subject position + physical verb (Gardner G3)."""
    findings: list[Finding] = []
    for m in _ABSTRACT_SUBJECT_RE.finditer(text):
        verb = m.group("verb").lower()
        if verb in _ABSTRACT_OK_VERBS:
            continue
        findings.append(
            make_finding(
                "T2.5", text, m.start("subj"), m.end("verb"), Severity.medium,
                f"Abstract noun '{m.group('subj')}' as subject of "
                f"'{m.group('verb')}' — render it as concrete action or sensation.",
            )
        )
    return findings


# --- T2.6 narrator editorializing ---------------------------------------------
_EDITORIALIZING_RE = re.compile(
    rf"(?:{_phrase_alt(lexicons.EDITORIALIZING_PATTERNS)})", re.IGNORECASE
)


def detect_editorializing(text: str) -> list[Finding]:
    """T2.6 — narrator telling the reader what to feel/notice (Chekhov C5, CC2)."""
    return [
        make_finding(
            "T2.6", text, m.start(), m.end(), Severity.high,
            f"Narrator editorializing: '{m.group(0).strip()}' — trust the reader "
            "to infer significance.",
        )
        for m in _EDITORIALIZING_RE.finditer(text)
    ]


# --- T2.8 exposition dump (best-effort, low-confidence) -----------------------
_PAST_PERFECT_RE = re.compile(r"\bhad\s+[a-z]+(?:ed|en|wn|ne|de|ought|aught)\b", re.IGNORECASE)
_BIO_MARKER_RE = re.compile(rf"(?:{_phrase_alt(lexicons.BIOGRAPHICAL_MARKERS)})", re.IGNORECASE)
# "Scene verbs" = a present-action signal; dialogue is a strong scene signal too.
_MIN_EXPOSITION_WORDS = 40


def detect_exposition_dump(seg: Segmentation) -> list[Finding]:
    """T2.8 — paragraph dense in past-perfect / biographical markers, no dialogue.

    Best-effort (Chekhov C4, Le Guin L6). Fires only on substantial paragraphs
    with several backstory markers and no in-scene dialogue; flagged low-severity.
    """
    findings: list[Finding] = []
    dialogue_starts = {s.start for s in seg.dialogue_spans}
    for para in seg.paragraphs:
        wc = para.word_count
        if wc < _MIN_EXPOSITION_WORDS:
            continue
        # A paragraph containing quoted dialogue is a scene, not an exposition dump.
        has_dialogue = any(para.start <= ds < para.end for ds in dialogue_starts)
        if has_dialogue or ('"' in para.text or "“" in para.text):
            continue
        pp = len(_PAST_PERFECT_RE.findall(para.text))
        bio = len(_BIO_MARKER_RE.findall(para.text))
        # Density thresholds tuned to fire on biographical runs, not ordinary past.
        markers = pp + bio
        if markers >= 3 and markers / max(1, wc / 100) >= 2.5:
            findings.append(
                make_finding(
                    "T2.8", seg.text, para.start, min(para.end, para.start + 160),
                    Severity.low,
                    f"Possible exposition dump: {pp} past-perfect + {bio} "
                    f"biographical markers in {wc} words, no dialogue.",
                )
            )
    return findings


def run_all(text: str) -> list[Finding]:
    """Run every Tier-2 detector and return findings sorted by span start."""
    seg = segment(text)
    findings: list[Finding] = []
    findings.extend(detect_named_emotion_without_grounding(seg))
    findings.extend(detect_thought_attribution(text))
    findings.extend(detect_abstract_noun_subject(text))
    findings.extend(detect_editorializing(text))
    findings.extend(detect_exposition_dump(seg))
    findings.sort(key=lambda f: (f.span.start, f.detector_id))
    return findings
