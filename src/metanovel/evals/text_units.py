"""Light text segmentation for the Layer A eval harness.

Segments prose into paragraphs, sentences, and dialogue-vs-narration spans using
regex/heuristics only (build-plan §4 Layer A: "inline, deterministic, cheap").
Everything carries character offsets into the original text so detector Findings
can point at exact spans and excerpts.

spaCy is *not* used here — segmentation must be dependency-free and deterministic
so the harness and its tests run without a downloaded model. spaCy (when present)
is reserved for the POS/parse-dependent detectors in detectors/ (see spacy_util).
"""

from __future__ import annotations

import re

from pydantic import BaseModel

# Straight and curly quote pairs. Dialogue is anything between a matched pair.
_QUOTE_SPAN_RE = re.compile(r"“[^”]*”|\"[^\"]*\"")

# Paragraph break = one or more blank lines (markdown/plain-text convention).
_PARA_SPLIT_RE = re.compile(r"\n[ \t]*\n")

# Word token = run of letters, optionally with internal apostrophes/hyphens.
_WORD_RE = re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*")

# Common abbreviations whose trailing period must NOT end a sentence.
_ABBREVIATIONS = frozenset(
    {
        "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "mt", "vs", "etc",
        "e.g", "i.e", "no", "vol", "col", "gen", "capt", "lt", "sgt", "cmdr",
        "adm", "gov", "sen", "rep", "rev", "hon", "messrs", "esq", "ave",
    }
)

# Sentence-ending punctuation followed by whitespace and a likely sentence start.
_SENT_END_RE = re.compile(r'([.!?][.!?"”\')\]]*)(\s+)')


class Sentence(BaseModel):
    """One sentence with absolute char offsets into the source text."""

    text: str
    start: int
    end: int

    @property
    def word_count(self) -> int:
        return len(_WORD_RE.findall(self.text))


class Paragraph(BaseModel):
    """One paragraph, its char offsets, and its constituent sentences."""

    text: str
    start: int
    end: int
    sentences: list[Sentence]

    @property
    def word_count(self) -> int:
        return len(_WORD_RE.findall(self.text))


class Span(BaseModel):
    """A dialogue or narration span (char offsets, inclusive-exclusive)."""

    start: int
    end: int
    kind: str  # "dialogue" | "narration"

    @property
    def text_slice_len(self) -> int:
        return self.end - self.start


class Segmentation(BaseModel):
    """Full segmentation of a text: paragraphs, flat sentence list, dia/narr spans.

    `dialogue_spans` and `narration_spans` together tile the whole text (their
    offsets are disjoint and cover [0, len(text))). `text` is retained so callers
    can slice arbitrary offsets without threading the original string around.
    """

    text: str
    paragraphs: list[Paragraph]
    sentences: list[Sentence]
    dialogue_spans: list[Span]
    narration_spans: list[Span]

    def slice(self, start: int, end: int) -> str:
        return self.text[start:end]

    @property
    def word_count(self) -> int:
        return len(_WORD_RE.findall(self.text))

    def dialogue_word_count(self) -> int:
        return sum(
            len(_WORD_RE.findall(self.text[s.start : s.end])) for s in self.dialogue_spans
        )


def word_tokens(text: str) -> list[str]:
    """Lowercased word tokens (letters + internal apostrophes/hyphens)."""
    return [m.group(0).lower() for m in _WORD_RE.finditer(text)]


def iter_word_matches(text: str) -> list[re.Match[str]]:
    """Word-token match objects, so callers can recover offsets."""
    return list(_WORD_RE.finditer(text))


def _looks_like_abbreviation(text: str, period_index: int) -> bool:
    """True if the period at `period_index` closes a known abbreviation."""
    # Walk back over letters/dots to grab the token ending at the period.
    j = period_index - 1
    while j >= 0 and (text[j].isalpha() or text[j] == "."):
        j -= 1
    token = text[j + 1 : period_index].lower().rstrip(".")
    return token in _ABBREVIATIONS


def split_sentences(text: str, base_offset: int = 0) -> list[Sentence]:
    """Split `text` into sentences, returning offsets relative to `base_offset`.

    Heuristic splitter: breaks on ./!/? + closing quotes/brackets + whitespace,
    unless the period closes a known abbreviation or a single initial. This is
    intentionally simple (build-plan §4); it favors not over-splitting.
    """
    sentences: list[Sentence] = []
    start = 0
    for m in _SENT_END_RE.finditer(text):
        end_punct_index = m.start()  # index of the first terminal punct char
        # Skip abbreviations ("Mr. Smith") and lone capital initials ("A. B.").
        if text[end_punct_index] == "." and _looks_like_abbreviation(text, end_punct_index):
            continue
        sent_end = m.end(1)  # end of the punctuation run (before trailing space)
        chunk = text[start:sent_end].strip()
        if chunk:
            lead = len(text[start:sent_end]) - len(text[start:sent_end].lstrip())
            abs_start = base_offset + start + lead
            sentences.append(
                Sentence(text=chunk, start=abs_start, end=abs_start + len(chunk))
            )
        start = m.end()
    tail = text[start:].strip()
    if tail:
        lead = len(text[start:]) - len(text[start:].lstrip())
        abs_start = base_offset + start + lead
        sentences.append(Sentence(text=tail, start=abs_start, end=abs_start + len(tail)))
    return sentences


def _dialogue_narration_spans(text: str) -> tuple[list[Span], list[Span]]:
    """Partition text into dialogue (inside quotes) and narration spans."""
    dialogue: list[Span] = []
    narration: list[Span] = []
    cursor = 0
    for m in _QUOTE_SPAN_RE.finditer(text):
        if m.start() > cursor:
            narration.append(Span(start=cursor, end=m.start(), kind="narration"))
        dialogue.append(Span(start=m.start(), end=m.end(), kind="dialogue"))
        cursor = m.end()
    if cursor < len(text):
        narration.append(Span(start=cursor, end=len(text), kind="narration"))
    return dialogue, narration


def segment(text: str) -> Segmentation:
    """Segment `text` into paragraphs, sentences, and dialogue/narration spans."""
    paragraphs: list[Paragraph] = []
    all_sentences: list[Sentence] = []

    cursor = 0
    # Split on blank lines, tracking absolute offsets of each paragraph.
    parts = _PARA_SPLIT_RE.split(text)
    for part in parts:
        # Recover this part's absolute start (search from cursor to stay in order).
        if part.strip():
            idx = text.find(part, cursor)
            if idx == -1:
                idx = cursor
            para_sentences = split_sentences(part, base_offset=idx)
            paragraphs.append(
                Paragraph(
                    text=part.strip(),
                    start=idx,
                    end=idx + len(part),
                    sentences=para_sentences,
                )
            )
            all_sentences.extend(para_sentences)
            cursor = idx + len(part)

    dialogue_spans, narration_spans = _dialogue_narration_spans(text)
    return Segmentation(
        text=text,
        paragraphs=paragraphs,
        sentences=all_sentences,
        dialogue_spans=dialogue_spans,
        narration_spans=narration_spans,
    )
