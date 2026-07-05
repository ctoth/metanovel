"""Per-chunk scalar prose metrics (Layer A statistics, build-plan §4/§5).

Computes the deterministic, un-gameable numbers that separate literary from
LLM-modal prose: sentence-length variance (Le Guin L1/L2), distinct-n /
repetition-n (04-evaluation §2 — Repetition-3 predicts coherence, Novelty-1
predicts surprise), dialogue ratio, adverb/adjective/emotion/sensory densities,
sensory modality ratio (06-prose-craft §1.2), and type-token ratio.

Adjective density needs POS and is only populated when spaCy is available
(`adjective_density is None` otherwise — a documented graceful-degrade). Every
other metric is dependency-free and deterministic.
"""

from __future__ import annotations

import math

from pydantic import BaseModel

from metanovel.evals import lexicons
from metanovel.evals.spacy_util import load_pipeline
from metanovel.evals.text_units import Segmentation, segment, word_tokens


class MetricsReport(BaseModel):
    """Scalar prose metrics for one text chunk. All densities are per-word
    fractions in [0, 1] unless noted; counts are integers."""

    word_count: int
    sentence_count: int
    paragraph_count: int

    # Sentence-length distribution (words per sentence) — Le Guin L1/L2 monotony.
    sentence_length_mean: float
    sentence_length_std: float
    sentence_length_cv: float  # std / mean; scale-free monotony signal

    # Paragraph-length distribution (words per paragraph).
    paragraph_length_mean: float
    paragraph_length_std: float

    # Lexical diversity — 04-evaluation §2.
    distinct_1: float
    distinct_2: float
    distinct_3: float
    repetition_1: float  # fraction of tokens that are repeats (1 - distinct_1)
    repetition_2: float
    repetition_3: float
    type_token_ratio: float

    dialogue_ratio: float  # dialogue words / total words

    adverb_density: float  # -ly adverbs / words (heuristic, always populated)
    adjective_density: float | None  # POS-based; None without spaCy
    emotion_word_density: float  # 04-evaluation §5: high density = "no subtext"
    sensory_word_density: float
    sensory_modality_ratio: float | None  # visual / non-visual sensory tokens

    requires_spacy_fields: list[str]  # metric names left None due to missing spaCy


def _std(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    mean = sum(values) / n
    return math.sqrt(sum((v - mean) ** 2 for v in values) / n)


def _distinct_n(tokens: list[str], n: int) -> float:
    """Ratio of unique n-grams to total n-grams (CS4 Dist-n; 0.0 if too short)."""
    if len(tokens) < n:
        return 0.0
    grams = [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
    if not grams:
        return 0.0
    return len(set(grams)) / len(grams)


def compute_metrics(text: str, seg: Segmentation | None = None) -> MetricsReport:
    """Compute all scalar metrics for `text`. Reuses `seg` if provided."""
    seg = seg if seg is not None else segment(text)
    tokens = word_tokens(text)
    word_count = len(tokens)

    sent_lengths = [s.word_count for s in seg.sentences if s.word_count > 0]
    para_lengths = [p.word_count for p in seg.paragraphs if p.word_count > 0]

    sl_mean = sum(sent_lengths) / len(sent_lengths) if sent_lengths else 0.0
    sl_std = _std([float(x) for x in sent_lengths])
    sl_cv = sl_std / sl_mean if sl_mean else 0.0

    pl_mean = sum(para_lengths) / len(para_lengths) if para_lengths else 0.0
    pl_std = _std([float(x) for x in para_lengths])

    d1 = _distinct_n(tokens, 1)
    d2 = _distinct_n(tokens, 2)
    d3 = _distinct_n(tokens, 3)

    ttr = len(set(tokens)) / word_count if word_count else 0.0

    dialogue_ratio = seg.dialogue_word_count() / word_count if word_count else 0.0

    adverb_count = sum(1 for t in tokens if t.endswith("ly") and len(t) > 3)
    adverb_density = adverb_count / word_count if word_count else 0.0

    emotion_count = sum(1 for t in tokens if t in lexicons.EMOTION_WORDS)
    emotion_density = emotion_count / word_count if word_count else 0.0

    sensory_count = sum(1 for t in tokens if t in lexicons.ALL_SENSORY_WORDS)
    sensory_density = sensory_count / word_count if word_count else 0.0

    visual = sum(1 for t in tokens if t in lexicons.VISUAL_SENSORY_WORDS)
    nonvisual = sum(1 for t in tokens if t in lexicons.NONVISUAL_SENSORY_WORDS)
    modality_ratio: float | None = (visual / nonvisual) if nonvisual else None

    # Adjective density needs POS tags.
    adjective_density: float | None = None
    requires_spacy: list[str] = []
    nlp = load_pipeline()
    if nlp is not None and word_count:
        doc = nlp(text)
        adj = sum(1 for tok in doc if tok.pos_ == "ADJ")
        adjective_density = adj / word_count
    else:
        requires_spacy.append("adjective_density")

    return MetricsReport(
        word_count=word_count,
        sentence_count=len(sent_lengths),
        paragraph_count=len(para_lengths),
        sentence_length_mean=sl_mean,
        sentence_length_std=sl_std,
        sentence_length_cv=sl_cv,
        paragraph_length_mean=pl_mean,
        paragraph_length_std=pl_std,
        distinct_1=d1,
        distinct_2=d2,
        distinct_3=d3,
        repetition_1=1.0 - d1,
        repetition_2=1.0 - d2,
        repetition_3=1.0 - d3,
        type_token_ratio=ttr,
        dialogue_ratio=dialogue_ratio,
        adverb_density=adverb_density,
        adjective_density=adjective_density,
        emotion_word_density=emotion_density,
        sensory_word_density=sensory_density,
        sensory_modality_ratio=modality_ratio,
        requires_spacy_fields=requires_spacy,
    )
