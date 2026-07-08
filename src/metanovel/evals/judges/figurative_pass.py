"""Figurative-language QC pass: extract every figure, filter by HAUSER (He 2023).

The missing filter from 06-prose-craft §5: *generate* figures by tenor/vehicle/ground,
then FILTER by HAUSER — relevance + consistency + creativity (−log vehicle frequency).
This pass is the enforcement side of drafting directive #8 (A8: directives condition
generation, critics enforce it). Q's live complaint drives it: analogies that don't pay
their weight ("the receiver drank that one bearing" — a machines-drinking-data stock
vehicle conveying nothing a plain verb wouldn't) and collapsed cleverness that shipped
("the flat idiom that keeps ceremonies from becoming ones").

Two signals combine:

1. **The judge** (one adapter call per scene/chapter). It EXTRACTS each metaphor / simile
   / personification with its tenor and vehicle, then rules on four independent HAUSER
   gates — `pays_weight` (comparative: state the plain alternative and what is lost),
   `stock_vehicle` (is the vehicle a print/LLM commonplace), `register_fit`, and
   `coherent` (does the figure parse at all).

2. **A deterministic pre-filter** (`prefilter_stock_vehicles`) — a lexicon of the
   commonest LLM/print clichés (machines drinking/breathing/singing data, "the weight of"
   an abstraction, "a symphony/tapestry/dance of", "washed over", "like a living thing").
   It flags stock vehicles WITHOUT an LLM call and merges into the judge's findings
   (deduped by span overlap), so a cliché the judge waves through still gets caught.

`density_per_1000w` is computed deterministically from the merged figure count over the
text's word count (the mannerism budget, T3.6) — never trusted to the model's arithmetic.

Fail-loud (A9): an adapter error or post-repair validation failure raises `JudgeError`.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from metanovel.adapters.base import Adapter
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    FigurativeFigure,
    FigurativeReport,
    JudgeError,
    JudgeMeta,
)

_PROMPT_NAME = "figurative-pass.md"

# Word token, identical to evals.text_units so density matches the Layer A word counts.
_WORD_RE = re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*")


# --------------------------------------------------------------------------- #
# Deterministic stock-vehicle pre-filter (no LLM call)
# --------------------------------------------------------------------------- #

# Each entry: (compiled pattern, human label). These are the cliché families the judge
# most often lets slide because each is individually fluent. Matches are word-boundaried
# and case-insensitive. Kept deliberately narrow — a false positive here becomes a real
# critique, so the bar is "unambiguously a dead metaphor", not "contains a vivid word".
_STOCK_VEHICLE_SPECS: list[tuple[str, str]] = [
    # machines/instruments drinking/breathing/singing/swallowing/devouring data
    (
        r"\b(?:drank|drink|drinking|drinks|breathed?|breathing|breathes|sang|sing|singing|sings|swallow(?:ed|ing|s)?|devour(?:ed|ing|s)?|feasted?)\b"
        r"(?:\s+\w+){0,4}?\s+"
        r"\b(?:data|information|telemetry|signals?|readings?|numbers?|light|the\s+dark(?:ness)?)\b",
        "machine/instrument consuming data (drink/breathe/sing/swallow + data)",
    ),
    # "the weight of" an abstraction
    (
        r"\bthe\s+weight\s+of\s+(?:her|his|its|their|the|that|his|all)?\s*"
        r"\b(?:silence|grief|history|memory|memories|expectation|expectations|responsibility|"
        r"guilt|sorrow|the\s+world|it\s+all|years|knowledge|truth|loss|the\s+past)\b",
        "the weight of <abstraction>",
    ),
    # "a symphony/tapestry/dance/chorus/orchestra of ..."
    (
        r"\ba\s+(?:symphony|tapestry|dance|chorus|orchestra|ballet|cascade|mosaic|kaleidoscope)\s+of\b",
        "a symphony/tapestry/dance of <x>",
    ),
    # emotion "washed/flooded/swept over" someone
    (
        r"\b(?:washed|flooded|swept|surged|crashed|rolled)\s+over\s+(?:her|him|them|me|us|his|the)\b",
        "emotion washed/flooded over <someone>",
    ),
    # "a wave/tide/flood/ocean/sea of <emotion>"
    (
        r"\ba\s+(?:wave|tide|flood|ocean|sea|flood|torrent|surge)\s+of\s+"
        r"\b(?:grief|fear|joy|anger|relief|emotion|sadness|dread|panic|longing|nausea|guilt|rage|love)\b",
        "a wave/tide/ocean of <emotion>",
    ),
    # "like a living thing"
    (
        r"\blike\s+a\s+living\s+thing\b",
        "like a living thing",
    ),
]

_STOCK_VEHICLE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(pat, re.IGNORECASE), label) for pat, label in _STOCK_VEHICLE_SPECS
]


class _PrefilterHit(BaseModel):
    """A deterministic stock-vehicle match with its char span into the text."""

    start: int
    end: int
    excerpt: str
    label: str


def prefilter_stock_vehicles(text: str) -> list[_PrefilterHit]:
    """Find stock-vehicle clichés by lexicon, no LLM call. Char-spanned for merge/dedupe."""
    hits: list[_PrefilterHit] = []
    for pattern, label in _STOCK_VEHICLE_PATTERNS:
        for m in pattern.finditer(text):
            hits.append(
                _PrefilterHit(start=m.start(), end=m.end(), excerpt=m.group(0), label=label)
            )
    return hits


# --------------------------------------------------------------------------- #
# The judge pass
# --------------------------------------------------------------------------- #


class _FigResponse(BaseModel):
    """Schema the judge must return (density is computed deterministically, not judged)."""

    figures: list[FigurativeFigure] = Field(default_factory=list)


def _word_count(text: str) -> int:
    return len(_WORD_RE.findall(text))


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


def _merge_prefilter(
    figures: list[FigurativeFigure], hits: list[_PrefilterHit], text: str
) -> list[FigurativeFigure]:
    """Fold deterministic stock-vehicle hits into the judge's figures (dedupe by span).

    A hit overlapping a judge figure FORCES that figure's `stock_vehicle` True (the
    lexicon is certain where it fires; the judge may have waved the cliché through). A
    hit overlapping no judge figure becomes a new figure the judge missed entirely.
    """
    # Locate each judge figure in the text (best-effort) so we can test overlap by offset.
    located: list[tuple[int, int, FigurativeFigure]] = []
    merged: list[FigurativeFigure] = []
    for fig in figures:
        idx = text.find(fig.span_excerpt) if fig.span_excerpt else -1
        merged.append(fig)
        if idx != -1:
            located.append((idx, idx + len(fig.span_excerpt), fig))

    for hit in hits:
        overlap = next(
            (fig for s, e, fig in located if _overlaps(hit.start, hit.end, s, e)),
            None,
        )
        if overlap is not None:
            overlap.stock_vehicle = True  # deterministic wins on what it is certain of
            continue
        merged.append(
            FigurativeFigure(
                span_excerpt=hit.excerpt,
                tenor="(deterministic match)",
                vehicle=hit.label,
                pays_weight=False,
                stock_vehicle=True,
                register_fit=False,
                coherent=True,
                plain_alternative="state the thing plainly; the stock vehicle adds nothing",
                note=f"deterministic stock-vehicle pattern: {hit.label}",
            )
        )
    return merged


def figurative_pass(
    text: str,
    adapter: Adapter,
    *,
    system_prompt: str | None = None,
    timeout_s: float = 300,
) -> FigurativeReport:
    """Audit one scene/chapter's figurative language (dependency-injected adapter).

    One adapter call extracts and judges every figure; the deterministic pre-filter runs
    offline and merges in. `density_per_1000w` is computed from the merged figure count
    over the text's word count. Raises `JudgeError` on any adapter/validation failure (A9).
    """
    template = load_prompt(_PROMPT_NAME)
    prompt = render(template, scene_text=text)
    result = adapter.run(
        prompt,
        system_prompt=system_prompt,
        schema=_FigResponse,
        timeout_s=timeout_s,
    )
    if result.error is not None or result.parsed is None:
        raise JudgeError(
            f"figurative pass failed: {result.error or 'no parsed output'}"
        )

    response: _FigResponse = result.parsed
    figures = _merge_prefilter(response.figures, prefilter_stock_vehicles(text), text)

    words = _word_count(text)
    density = (len(figures) / words * 1000.0) if words else 0.0

    return FigurativeReport(
        figures=figures,
        density_per_1000w=density,
        meta=JudgeMeta(
            model=adapter.backend,
            prompt_path=str(prompt_path(_PROMPT_NAME)),
            malformed_retries=result.malformed_retries,
            calls=1,
        ),
    )
