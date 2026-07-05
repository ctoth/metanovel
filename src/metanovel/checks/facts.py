"""FACTTRACK contradiction detection over `state.AtomicFact`.

A contradiction is two facts about the *same subject* whose statements are incompatible
AND whose validity intervals overlap (build-plan A4; FACTTRACK interval-overlap recall
62.8% vs ~5% for naive LLM checking). Interval overlap is done in `intervals.py`;
incompatibility is the hard part, and v0 is deliberately narrow.

WHAT v0 CAN CATCH
  - Value/negation incompatibility *when the caller supplies structured triples*. The
    extraction pass is expected to emit, per fact, a `(predicate, value, negated)` triple
    (`FactTriple`). Two facts about the same subject contradict when their triples share a
    predicate key and either carry different values, or one negates a shared value — and
    their intervals overlap. This is the reliable path and the one to rely on.

WHAT v0 CANNOT CATCH
  - Incompatibility inferred from the free-text `AtomicFact.statement` alone. `AtomicFact`
    carries only a natural-language statement (no predicate/value structure), and deciding
    whether two sentences contradict is exactly the task LLMs do at ~5% recall. Facts with
    no supplied triple are therefore skipped for value-based detection; this checker never
    guesses contradiction from prose. Recall of the free-text case is 0 by construction
    until the extraction pass emits triples — the R1 scale experiment (plan §6) will
    measure real recall once it does.
  - Semantic predicate aliasing ("is dead" vs "has died") — predicate keys are matched by
    exact (normalized) string, so two triples must agree on the predicate spelling to be
    compared. Cross-predicate entailment is out of scope for v0.
"""

from __future__ import annotations

from collections.abc import Mapping

from pydantic import BaseModel

from metanovel.artifacts.state import AtomicFact
from metanovel.checks.findings import CheckFinding, Severity
from metanovel.checks.intervals import intervals_overlap

CHECK_ID = "facts.interval_overlap_contradiction"


class FactTriple(BaseModel):
    """Structured decomposition of a fact, supplied by the caller alongside the facts.

    This is a *checker input*, not part of the AtomicFact schema (the schema stays
    free-text; build-plan forbids modifying artifacts/). `predicate` is a stable key
    (e.g. "location", "alive", "owner"); `value` the asserted value; `negated` flips it
    ("NOT at the docks"). The extraction pass populates these.
    """

    predicate: str
    value: str
    negated: bool = False


def _predicate_key(triple: FactTriple) -> str:
    return triple.predicate.strip().casefold()


def _incompatible(a: FactTriple, b: FactTriple) -> bool:
    """Two triples on the same subject+predicate are incompatible when they assert
    different values, or one negates a value the other affirms. Value comparison
    uses normalized equivalence (see _values_equivalent) so lexical variants of
    the same value do not count as different."""
    if _predicate_key(a) != _predicate_key(b):
        return False
    same_value = _values_equivalent(a.value, b.value)
    if a.negated == b.negated:
        # Both affirm or both deny: incompatible only if the values differ.
        return not same_value
    # One affirms, one denies: incompatible when they concern the same value.
    return same_value


def triples_from_facts(facts: list[AtomicFact]) -> dict[str, FactTriple]:
    """Build the fact_id -> FactTriple map from facts whose structured fields
    (AtomicFact.predicate / .value / .negated, schema v0.1) are populated.
    Facts without both predicate and value are omitted (and thus skipped by
    value-based contradiction detection — the honest-recall rule stands)."""
    out: dict[str, FactTriple] = {}
    for f in facts:
        if f.predicate is not None and f.value is not None:
            out[f.fact_id] = FactTriple(predicate=f.predicate, value=f.value, negated=f.negated)
    return out


# Predicates whose values are mutually exclusive at any one time — the only ones
# where "different value = contradiction" is sound. Multi-valued predicates
# (role, identity, trait, affiliation, goal, ...) accumulate complementary values
# and must NOT be contradiction-checked this way. Calibrated on the R1 smoke run
# (2026-07-05): 'role'/'identity' produced all predicate-class false positives.
EXCLUSIVE_PREDICATES: frozenset[str] = frozenset(
    {
        "location",
        "aboard",
        "alive",
        "rank",
        "owner",
        "commands",
        "count",
        "item_state",
        "species",
    }
)

# Exclusive predicates whose value changes over story time are NORMAL (movement,
# transfer) rather than contradictions. Conflicts on these are downgraded to
# warning severity ("verify the transition happens on the page") instead of error.
# Sticky predicates (rank, alive, owner, species) stay error-level: their changes
# require an explicit on-page event (promotion, death, sale), and until event-based
# transition validation exists (Phase 3+), an overlap is presumed a defect.
# Calibrated on the R1 smoke recheck (2026-07-05): the only surviving control FP
# was sequential ship movement (course-for vs orbit-over Myrkr).
FREELY_MUTABLE_PREDICATES: frozenset[str] = frozenset({"location", "aboard", "possesses"})


def _values_equivalent(a: str, b: str) -> bool:
    """Normalized value equivalence: case-folded equality OR containment of the
    shorter value in the longer one ('Grand Admiral' vs 'the rank of Grand
    Admiral...'). Calibrated on the R1 smoke run, where sentence-length values
    produced lexical-mismatch false positives. Containment requires the shorter
    value to be a meaningful token (>2 chars) to avoid trivial matches."""
    na, nb = a.strip().casefold(), b.strip().casefold()
    if na == nb:
        return True
    shorter, longer = (na, nb) if len(na) <= len(nb) else (nb, na)
    return len(shorter) > 2 and shorter in longer


def _with_superseded_intervals(
    facts: list[AtomicFact],
    triples: Mapping[str, FactTriple],
) -> list[AtomicFact]:
    """Interval supersession for freely-mutable predicates (R1 full-run lesson,
    2026-07-05: v0 open intervals made every legitimate movement pair overlap —
    35 of 36 distinct findings on 60K words were travel churn drowning the
    planted aboard/location errors).

    For each (subject, freely-mutable predicate) group, sort facts by valid_from
    (None first) and close each open-ended interval (valid_until is None) at the
    NEXT fact's valid_from — a new location supersedes the old one. Overlap then
    survives only when two facts assert different values for the SAME story time
    (valid_from equal or genuinely nested intervals), which is a real simultaneity
    conflict. Sticky predicates are left untouched: their whole point is that an
    unclosed interval SHOULD collide with a later change absent an on-page event.
    Returns shallow copies; the caller's ledger is never mutated.
    """
    by_group: dict[tuple[str, str], list[int]] = {}
    for idx, f in enumerate(facts):
        t = triples.get(f.fact_id)
        if t is None:
            continue
        key = _predicate_key(t)
        if key not in FREELY_MUTABLE_PREDICATES:
            continue
        by_group.setdefault((f.subject.id, key), []).append(idx)

    out = list(facts)

    def _from_key(i: int) -> int:
        vf = facts[i].valid_from
        return vf.chapter_index if vf is not None else -1

    for indices in by_group.values():
        ordered = sorted(indices, key=_from_key)
        for pos, idx in enumerate(ordered[:-1]):
            fact = out[idx]
            if fact.valid_until is not None:
                continue
            nxt = facts[ordered[pos + 1]]
            if nxt.valid_from is None:
                continue
            # Same-chapter facts are a genuine simultaneity candidate: don't close.
            if _from_key(idx) == _from_key(ordered[pos + 1]):
                continue
            out[idx] = fact.model_copy(update={"valid_until": nxt.valid_from})
    return out


def check_fact_contradictions(
    facts: list[AtomicFact],
    *,
    triples: Mapping[str, FactTriple] | None = None,
    exclusive_predicates: frozenset[str] = EXCLUSIVE_PREDICATES,
) -> list[CheckFinding]:
    """Flag pairs of same-subject facts with incompatible triples and overlapping
    validity intervals.

    `triples` maps `fact_id -> FactTriple`; facts absent from it are skipped for
    value-based comparison (see module docstring — free-text incompatibility is not
    inferred). Only predicates in `exclusive_predicates` are checked — multi-valued
    predicates accumulate complementary facts and are not contradictions. Returns
    one finding per contradicting pair, ordered by the pair's fact ids.
    """
    triples = triples or {}
    facts = _with_superseded_intervals(facts, triples)
    findings: list[CheckFinding] = []
    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            fa, fb = facts[i], facts[j]
            if fa.subject.id != fb.subject.id:
                continue
            ta, tb = triples.get(fa.fact_id), triples.get(fb.fact_id)
            if ta is None or tb is None:
                continue
            if _predicate_key(ta) not in exclusive_predicates:
                continue
            if not _incompatible(ta, tb):
                continue
            if not intervals_overlap(
                fa.valid_from, fa.valid_until, fb.valid_from, fb.valid_until
            ):
                continue
            mutable = _predicate_key(ta) in FREELY_MUTABLE_PREDICATES
            findings.append(
                CheckFinding(
                    check_id=CHECK_ID,
                    severity=Severity.warning if mutable else Severity.error,
                    subjects=[fa.fact_id, fb.fact_id],
                    note=(
                        f"Facts about {fa.subject.id} contradict over predicate "
                        f"'{ta.predicate}' with overlapping validity intervals: "
                        f"'{fa.statement}' vs '{fb.statement}'."
                        + (
                            " (freely-mutable predicate: may be legitimate movement/"
                            "transfer — verify the transition happens on the page)"
                            if mutable
                            else ""
                        )
                    ),
                    story_time=fa.valid_from or fb.valid_from,
                )
            )
    return findings
