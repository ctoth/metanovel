"""Layer D system-level comparison: an anonymizing, order-randomized persona panel.

Layer D is the only place LLM judge scores are trusted (04-evaluation §1: system-level
Kendall ~0.70; passage-level 0.16-0.25). This module runs a *pairwise* A/B comparison
of two candidate texts through a panel of persona judges, wrapped in the four
anti-gaming controls from 04-evaluation §4:

* **Anonymization** (`anonymize_names`) — strips distinctive names before judging, the
  fix that recovered PerSE's 91%->42.5% contamination collapse. The caller pre-anonymizes
  both texts (so the same name maps consistently across A and B) and passes the results in.
* **Randomized presentation order** — a seeded RNG (never ambient `random`) decides, per
  persona, whether candidate A is shown as "Story 1" or "Story 2", defeating position bias.
  The seed and the per-persona order are recorded in the result for reproducibility (A9).
* **Binary checklist** — scoring is per-item "which candidate wins", supplied as config
  (TTCW-style). This removes the length dial that verbosity bias exploits; the result is
  per-item vote tallies, never a bare scalar.
* **Persona panel** — one call per persona, aggregated by majority. No single model/persona
  wins all dimensions (PDS/MoP), so a heterogeneous panel is the design.

Plus a **verbosity guard**: the result flags when the declared winner is materially
(>1.5x) longer than the loser, so a length-driven "win" is visible rather than silent
(OpenMEVA metric-improvement illusion).

Fail-loud (A9): any persona's adapter call erroring raises `JudgeError`.
"""

from __future__ import annotations

import random
import re
from typing import Literal

from pydantic import BaseModel, Field

from metanovel.adapters.base import Adapter
from metanovel.evals.judges.prompt_loader import load_prompt, prompt_path, render
from metanovel.evals.judges.protocols import (
    ChecklistItem,
    Choice,
    ItemVote,
    JudgeError,
    JudgeMeta,
    JudgeVerdict,
    PanelResult,
)
from metanovel.evals.text_units import word_tokens

_PROMPT_NAME = "panel-pairwise.md"

# Length ratio above which a same-direction winner trips the verbosity guard.
VERBOSITY_RATIO = 1.5

# Neutral placeholder names for anonymization (gender-ambiguous, non-distinctive).
_PLACEHOLDER_POOL: tuple[str, ...] = (
    "Alex", "Blair", "Casey", "Devon", "Ellis", "Frankie", "Gray", "Harper",
    "Indigo", "Jordan", "Kai", "Lane", "Morgan", "Nico", "Oakley", "Parker",
    "Quinn", "Reese", "Sage", "Tatum", "Umber", "Vesper", "Wren", "Yael",
)


def anonymize_names(
    text: str,
    names: list[str],
    *,
    rng: random.Random | None = None,
) -> tuple[str, dict[str, str]]:
    """Replace each entity name in `text` with a neutral placeholder.

    Returns the anonymized text and the substitution mapping. Assignment is
    deterministic under `rng` (defaults to a fixed seed). Names are replaced
    longest-first so "John Smith" is handled before "John"; matching is
    word-boundaried so substrings of ordinary words are left alone.
    """
    rng = rng or random.Random(0)
    unique = [n for n in dict.fromkeys(names) if n]  # de-dup, preserve source order
    by_length = sorted(unique, key=len, reverse=True)

    pool = list(_PLACEHOLDER_POOL)
    rng.shuffle(pool)
    mapping: dict[str, str] = {}
    for i, name in enumerate(sorted(unique)):  # sorted -> stable assignment
        mapping[name] = pool[i] if i < len(pool) else f"Person{i}"

    out = text
    for name in by_length:
        out = re.sub(rf"\b{re.escape(name)}\b", mapping[name], out)
    return out, mapping


def _word_count(text: str) -> int:
    return len(word_tokens(text))


class _ItemVoteIn(BaseModel):
    """One item vote as the judge returns it (Story 1 / Story 2 / tie)."""

    item_id: str
    winner: Literal["1", "2", "tie"]


class _VerdictResponse(BaseModel):
    """Schema each persona judge must return."""

    item_votes: list[_ItemVoteIn] = Field(default_factory=list)
    note: str | None = None


def _checklist_block(items: list[ChecklistItem]) -> str:
    return "\n".join(f"- [{it.id}] {it.question}" for it in items)


def _persona_block(persona: str | None) -> str:
    return f"You are evaluating as: {persona}.\n\n" if persona else ""


def _story_to_choice(story: str, order: list[str]) -> Choice:
    """Map a judge's "1"/"2"/"tie" answer back to a canonical A/B/tie choice.

    `order[0]` is the canonical label shown as Story 1, `order[1]` as Story 2.
    """
    if story == "tie":
        return "tie"
    return order[0] if story == "1" else order[1]  # type: ignore[return-value]


def _majority(choices: list[Choice]) -> Choice:
    """Majority of A/B choices; ties (or empty) resolve to "tie"."""
    a = choices.count("A")
    b = choices.count("B")
    if a > b:
        return "A"
    if b > a:
        return "B"
    return "tie"


def run_panel(
    text_a: str,
    text_b: str,
    adapter: Adapter,
    *,
    personas: list[str],
    checklist: list[ChecklistItem],
    seed: int,
    system_prompt: str | None = None,
    timeout_s: float = 300,
) -> PanelResult:
    """Run a persona panel over a pairwise A/B comparison of two candidate texts.

    `text_a` / `text_b` should already be anonymized by the caller (use
    `anonymize_names` with a shared mapping). `adapter` is dependency-injected.
    Raises `JudgeError` if any persona call fails (A9).
    """
    if not personas:
        raise ValueError("run_panel requires at least one persona")
    if not checklist:
        raise ValueError("run_panel requires at least one checklist item")

    rng = random.Random(seed)
    template = load_prompt(_PROMPT_NAME)
    checklist_block = _checklist_block(checklist)
    item_ids = [it.id for it in checklist]

    verdicts: list[JudgeVerdict] = []
    presentation_orders: list[list[str]] = []
    metas: list[JudgeMeta] = []
    tallies: dict[str, dict[str, int]] = {
        iid: {"A": 0, "B": 0, "tie": 0} for iid in item_ids
    }

    for persona in personas:
        # Seeded order decision: which canonical candidate is shown as Story 1.
        order = ["A", "B"] if rng.random() < 0.5 else ["B", "A"]
        presentation_orders.append(order)
        story_1 = text_a if order[0] == "A" else text_b
        story_2 = text_a if order[1] == "A" else text_b

        prompt = render(
            template,
            persona_block=_persona_block(persona),
            checklist_block=checklist_block,
            story_1=story_1,
            story_2=story_2,
        )
        result = adapter.run(
            prompt,
            system_prompt=system_prompt,
            schema=_VerdictResponse,
            timeout_s=timeout_s,
        )
        metas.append(
            JudgeMeta(
                model=adapter.backend,
                prompt_path=str(prompt_path(_PROMPT_NAME)),
                malformed_retries=result.malformed_retries,
                calls=1,
            )
        )
        if result.error is not None or result.parsed is None:
            raise JudgeError(
                f"panel persona '{persona}' failed: "
                f"{result.error or 'no parsed output'}"
            )

        response: _VerdictResponse = result.parsed
        votes_by_id = {v.item_id: v.winner for v in response.item_votes}
        item_votes: list[ItemVote] = []
        for iid in item_ids:  # cover every checklist item; missing -> tie
            choice = _story_to_choice(votes_by_id.get(iid, "tie"), order)
            item_votes.append(ItemVote(item_id=iid, winner=choice))
            tallies[iid][choice] += 1

        overall = _majority([v.winner for v in item_votes])
        verdicts.append(
            JudgeVerdict(
                persona=persona,
                item_votes=item_votes,
                overall=overall,
                note=response.note,
            )
        )

    overall_winner = _majority([v.overall for v in verdicts])

    words_a = _word_count(text_a)
    words_b = _word_count(text_b)
    hi, lo = max(words_a, words_b), min(words_a, words_b)
    length_ratio = hi / lo if lo else float("inf")
    winner_words = {"A": words_a, "B": words_b}.get(overall_winner)
    loser_words = {"A": words_b, "B": words_a}.get(overall_winner)
    verbosity_flag = (
        winner_words is not None
        and loser_words not in (None, 0)
        and winner_words > VERBOSITY_RATIO * loser_words
    )

    return PanelResult(
        verdicts=verdicts,
        overall_winner=overall_winner,
        item_tallies=tallies,
        seed=seed,
        presentation_orders=presentation_orders,
        length_a_words=words_a,
        length_b_words=words_b,
        length_ratio=length_ratio,
        verbosity_flag=bool(verbosity_flag),
        metas=metas,
    )
