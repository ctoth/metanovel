"""Sentiment-arc dynamics over a full text (Layer C, advisory only).

Computes a windowed valence series and summary statistics — standard deviation
(emotional range), a rescaled-range Hurst exponent estimate (arc persistence),
and approximate entropy (arc regularity) — following Bizzoni 2023 / Reagan 2016
(reports/build-synthesis/04-evaluation §2, 06-prose-craft §4.2).

IMPORTANT — weak-R² caveat: Bizzoni reports these predictors at R² only .07–.24,
and VADER-class sentiment is coarse. Treat every number here as ONE advisory voice
in an ensemble and prefer *relative* comparisons (is chapter 12 flatter than
chapter 3?) over absolute pass/fail gates. Do not gate a pipeline step on these.

Sentiment backend: vaderSentiment if installed, else a small built-in lexicon so
the module works dependency-free and deterministically.
"""

from __future__ import annotations

import math
import re
from functools import lru_cache
from typing import Any

from pydantic import BaseModel

_WORD_RE = re.compile(r"[A-Za-z']+")

# Compact fallback valence lexicon (used only when vaderSentiment is absent).
# Values roughly in [-1, 1]; deliberately small — this is a floor, not a model.
_FALLBACK_POS = {
    "good": 0.6, "great": 0.8, "happy": 0.8, "joy": 0.8, "love": 0.8, "hope": 0.5,
    "hopeful": 0.6, "delight": 0.7, "delighted": 0.7, "smile": 0.5, "smiled": 0.5,
    "warm": 0.4, "bright": 0.4, "beautiful": 0.6, "calm": 0.4, "peace": 0.5,
    "safe": 0.4, "relief": 0.5, "relieved": 0.5, "won": 0.6, "win": 0.6,
    "success": 0.7, "laugh": 0.6, "laughed": 0.6, "kind": 0.5, "gentle": 0.4,
    "triumph": 0.8, "wonderful": 0.8, "pleased": 0.6, "comfort": 0.5,
}
_FALLBACK_NEG = {
    "bad": -0.6, "sad": -0.7, "sadness": -0.7, "grief": -0.8, "fear": -0.7,
    "afraid": -0.7, "terror": -0.9, "angry": -0.7, "anger": -0.7, "rage": -0.8,
    "hate": -0.8, "death": -0.7, "dead": -0.7, "kill": -0.8, "killed": -0.8,
    "pain": -0.6, "hurt": -0.6, "cry": -0.6, "cried": -0.6, "dread": -0.7,
    "despair": -0.9, "misery": -0.8, "dark": -0.3, "cold": -0.3, "lost": -0.5,
    "fail": -0.6, "failed": -0.6, "war": -0.5, "blood": -0.5, "fell": -0.3,
    "broken": -0.5, "alone": -0.5, "lonely": -0.6, "wound": -0.6, "scream": -0.7,
}


class ArcSummary(BaseModel):
    """Summary statistics of a windowed sentiment series (all advisory)."""

    n_windows: int
    window_size: int
    step: int
    mean: float
    std_dev: float  # emotional range; higher = wider dynamic range (Bizzoni: good)
    hurst: float | None  # >0.5 persistent arc (Bizzoni: good); None if too short
    approximate_entropy: float | None  # moderate best; None if too short
    min: float
    max: float
    series: list[float]
    backend: str  # "vader" | "fallback-lexicon"


@lru_cache(maxsize=1)
def _vader() -> Any | None:
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer  # type: ignore
    except Exception:
        return None
    return SentimentIntensityAnalyzer()


def _fallback_valence(text: str) -> float:
    toks = [t.lower() for t in _WORD_RE.findall(text)]
    if not toks:
        return 0.0
    score = sum(_FALLBACK_POS.get(t, 0.0) + _FALLBACK_NEG.get(t, 0.0) for t in toks)
    # Normalize by sqrt(len) to keep magnitude bounded (VADER-like compound feel).
    return max(-1.0, min(1.0, score / math.sqrt(len(toks))))


def valence(text: str) -> float:
    """Valence of a text window in [-1, 1] (VADER compound or fallback)."""
    analyzer = _vader()
    if analyzer is not None:
        return float(analyzer.polarity_scores(text)["compound"])
    return _fallback_valence(text)


def sentiment_series(text: str, window_size: int = 200, step: int = 100) -> tuple[list[float], str]:
    """Windowed valence series over `text` (window/step in word tokens).

    Returns (series, backend). Uses overlapping windows so short chapters still
    yield several points; falls back to one window when the text is short.
    """
    words_with_pos = list(_WORD_RE.finditer(text))
    tokens = [(m.group(0), m.start(), m.end()) for m in words_with_pos]
    backend = "vader" if _vader() is not None else "fallback-lexicon"
    if len(tokens) <= window_size:
        return ([valence(text)] if text.strip() else []), backend

    series: list[float] = []
    i = 0
    n = len(tokens)
    while i < n:
        chunk_tokens = tokens[i : i + window_size]
        if not chunk_tokens:
            break
        start_char = chunk_tokens[0][1]
        end_char = chunk_tokens[-1][2]
        series.append(valence(text[start_char:end_char]))
        if i + window_size >= n:
            break
        i += step
    return series, backend


def hurst_exponent(series: list[float]) -> float | None:
    """Rescaled-range (R/S) Hurst estimate. None if the series is too short.

    H ~ 0.5 random walk; H > 0.5 persistent (trending) arc; H < 0.5 anti-persistent
    (mean-reverting/noisy). Bizzoni: persistent arcs correlate with higher quality.
    Uses a small set of chunk sizes and a log-log R/S regression.
    """
    n = len(series)
    if n < 8:
        return None
    # Candidate window sizes (powers-ish), each dividing the series into blocks.
    sizes = [s for s in (4, 8, 16, 32, 64, 128) if s <= n]
    if len(sizes) < 2:
        return None
    logs_size: list[float] = []
    logs_rs: list[float] = []
    for size in sizes:
        rs_values: list[float] = []
        for start in range(0, n - size + 1, size):
            block = series[start : start + size]
            m = sum(block) / size
            dev = [x - m for x in block]
            cumdev = []
            acc = 0.0
            for d in dev:
                acc += d
                cumdev.append(acc)
            r = max(cumdev) - min(cumdev)
            sd = math.sqrt(sum(d * d for d in dev) / size)
            if sd > 1e-9 and r > 0:
                rs_values.append(r / sd)
        if rs_values:
            logs_size.append(math.log(size))
            logs_rs.append(math.log(sum(rs_values) / len(rs_values)))
    if len(logs_size) < 2:
        return None
    return _linreg_slope(logs_size, logs_rs)


def _linreg_slope(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


def approximate_entropy(series: list[float], m: int = 2, r: float | None = None) -> float | None:
    """Approximate entropy (ApEn) of the series. None if too short.

    Lower ApEn = more regular/repetitive; higher = more irregular. Bizzoni: a
    *moderate* value is best (flat and chaotic both hurt). `r` defaults to
    0.2 * std(series).
    """
    n = len(series)
    if n < m + 2:
        return None
    if r is None:
        mean = sum(series) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in series) / n)
        r = 0.2 * sd if sd > 0 else 0.1

    def _phi(mm: int) -> float:
        patterns = [series[i : i + mm] for i in range(n - mm + 1)]
        counts: list[float] = []
        for i, pi in enumerate(patterns):
            c = 0
            for pj in patterns:
                if all(abs(a - b) <= r for a, b in zip(pi, pj)):
                    c += 1
            counts.append(c / (n - mm + 1))
        return sum(math.log(c) for c in counts if c > 0) / (n - mm + 1)

    return abs(_phi(m) - _phi(m + 1))


def analyze_arc(text: str, window_size: int = 200, step: int = 100) -> ArcSummary:
    """Compute the full advisory arc summary for `text`."""
    series, backend = sentiment_series(text, window_size=window_size, step=step)
    n = len(series)
    if not series:
        return ArcSummary(
            n_windows=0, window_size=window_size, step=step, mean=0.0, std_dev=0.0,
            hurst=None, approximate_entropy=None, min=0.0, max=0.0, series=[],
            backend=backend,
        )
    mean = sum(series) / n
    std = math.sqrt(sum((x - mean) ** 2 for x in series) / n) if n > 1 else 0.0
    return ArcSummary(
        n_windows=n,
        window_size=window_size,
        step=step,
        mean=mean,
        std_dev=std,
        hurst=hurst_exponent(series),
        approximate_entropy=approximate_entropy(series),
        min=min(series),
        max=max(series),
        series=series,
        backend=backend,
    )
