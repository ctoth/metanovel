"""Cross-chapter anti-echo index (build-plan §1 axiom A5; Xu 2025 Sui Generis).

The Phase 4 novella stress run scored distinct_2 = 0.622 against the human band
[0.786-0.864]: phrase repetition that is invisible at chapter scale becomes decisive
across a novella because the model re-reaches for the same idiosyncratic phrasings
chapter after chapter ("the way a man walks when ...", "something like ..."). The
per-text distinct-n metrics in :mod:`metanovel.evals.metrics` cannot see this — each
chapter looks fine in isolation. This module accumulates n-grams *across accepted
chapters* so the drafting loop can penalise, and the prompt can name, the reuse.

Design:

  * :class:`EchoIndex` accumulates n-grams (n = 2..4) with counts from every accepted
    chapter. It is pure Python, deterministic, and unit-testable without any LLM.
  * A *domain-term allowance* exempts phrases that are mostly terminology: "the
    Chimaera's bridge" recurs because it is the name of a place, not because the model
    is echoing itself, whereas "the way a man walks when" is echo. The caller passes an
    allowlist of the run's entity names / domain vocabulary (see
    :func:`domain_terms_from_run`); a phrase whose content tokens are at least half
    allowlisted is treated as terminology and ignored by both the score and the report.
  * :meth:`EchoIndex.repeated_phrases` ranks a draft's reuse of prior-chapter phrases
    (for the AVOID-ECHO prompt block and for diagnostics).
  * :func:`echo_score` is the share of a draft's non-domain n-grams already seen in the
    index, weighted toward the longer (more damning) n-grams. Zero against an empty
    index, so chapter-scale runs are unaffected.

The index serialises to a stable, diffable dict (n-grams sorted) for persistence as
``artifacts/echo-index.json``; the authoritative index is always rebuildable from the
accepted chapter texts, so the artifact is for inspection, not correctness.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence

from metanovel.evals.text_units import word_tokens

# n-gram sizes tracked. distinct_2 was the failing metric; 3/4 catch the longer,
# unmistakable echoes worth surfacing in the prompt.
N_RANGE: tuple[int, ...] = (2, 3, 4)

# Longer repeated spans are weighted harder in the score: a shared 4-gram is far more
# likely to be genuine echo than a shared bigram (which can be incidental).
_NGRAM_WEIGHT: dict[int, float] = {2: 1.0, 3: 2.0, 4: 3.0}

# Function words carry no craft signature; a phrase made only of these (or mostly of
# domain terms) is not the echo we are hunting.
_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "a", "an", "of", "and", "or", "but", "to", "in", "on", "at", "for",
        "with", "as", "is", "was", "were", "be", "been", "am", "are", "it", "its",
        "his", "her", "hers", "their", "theirs", "he", "she", "they", "them", "him",
        "that", "this", "these", "those", "from", "by", "into", "out", "up", "down",
        "over", "under", "then", "than", "so", "if", "when", "while", "had", "has",
        "have", "not", "no", "s", "there", "here", "we", "us", "our", "you", "your",
        "i", "me", "my", "him's",
    }
)


def _strip_possessive(token: str) -> str:
    """Drop a trailing possessive so "chimaera's" matches the entity token "chimaera"."""
    for suffix in ("'s", "’s"):
        if token.endswith(suffix) and len(token) > len(suffix):
            return token[: -len(suffix)]
    return token


def _ngrams(tokens: Sequence[str], n: int) -> list[tuple[str, ...]]:
    if len(tokens) < n:
        return []
    return [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def _phrase(gram: tuple[str, ...]) -> str:
    return " ".join(gram)


def domain_terms_from_run(dossier: object | None = None, ledger: object | None = None) -> list[str]:
    """Collect the run's terminology (entity names) for the echo allowlist.

    Pulls display names off the world-state ledger's entities and the dossier's cast
    sketches. Kept import-light and defensive (duck-typed getattr) so this module does
    not hard-depend on the artifact schemas and the core stays trivially testable.
    Returns raw term strings; :class:`EchoIndex` tokenises them.
    """
    terms: list[str] = []

    def _name_of(ref: object) -> str | None:
        return getattr(ref, "name", None)

    if ledger is not None:
        for record in getattr(ledger, "entities", []) or []:
            name = _name_of(getattr(record, "entity", None))
            if name:
                terms.append(name)
    if dossier is not None:
        for sketch in getattr(dossier, "cast_sketches", []) or []:
            name = _name_of(getattr(sketch, "entity", None))
            if name:
                terms.append(name)
    return terms


class EchoIndex:
    """Accumulates n-grams (n in :data:`N_RANGE`) across accepted chapters, with counts.

    `domain_terms` is an iterable of terminology strings (entity/domain names); each is
    tokenised into an allowlist so terminology-heavy phrases are exempted from the score
    and the repeated-phrase report.
    """

    def __init__(self, domain_terms: Iterable[str] = ()) -> None:
        self._counts: dict[int, Counter[tuple[str, ...]]] = {n: Counter() for n in N_RANGE}
        self.chapters_added = 0
        self.domain_terms: frozenset[str] = self._tokenize_terms(domain_terms)

    # ---- construction -------------------------------------------------- #

    @staticmethod
    def _tokenize_terms(terms: Iterable[str]) -> frozenset[str]:
        out: set[str] = set()
        for term in terms:
            for tok in word_tokens(term):
                out.add(_strip_possessive(tok))
        return frozenset(out)

    def add_text(self, text: str) -> None:
        """Fold one accepted chapter's prose into the index (counts accumulate)."""
        tokens = word_tokens(text)
        for n in N_RANGE:
            self._counts[n].update(_ngrams(tokens, n))
        self.chapters_added += 1

    # ---- queries ------------------------------------------------------- #

    @property
    def is_empty(self) -> bool:
        """True when no chapter has been added (every counter empty)."""
        return all(not c for c in self._counts.values())

    def seen_count(self, gram: tuple[str, ...]) -> int:
        """How many times `gram` was seen across accumulated chapters (0 if never)."""
        return self._counts.get(len(gram), Counter()).get(gram, 0)

    def _is_domain_gram(self, gram: tuple[str, ...]) -> bool:
        """True when the phrase is (mostly) terminology and should not count as echo.

        Content tokens = non-stopword tokens. A gram with no content tokens (pure
        function words — "out of the") is exempt; otherwise it is exempt when at least
        half its content tokens are allowlisted domain terms.
        """
        content = [_strip_possessive(t) for t in gram if t not in _STOPWORDS]
        if not content:
            return True
        hits = sum(1 for t in content if t in self.domain_terms)
        return hits * 2 >= len(content)

    def repeated_phrases(
        self,
        draft_text: str,
        *,
        min_n: int = 3,
        min_count: int = 2,
        limit: int | None = None,
    ) -> list[tuple[str, int, int]]:
        """Rank the draft's reuse of prior-chapter phrases.

        Returns ``(phrase, prior_count, draft_count)`` for each n-gram (n >= `min_n`)
        that appears in the draft and was seen at least `min_count` times in the index,
        excluding domain terminology. Ranked by prior_count desc (most-repeated first —
        the phrases most worth telling the writer to avoid), then n desc, then phrase;
        shorter phrases fully contained in an already-kept longer phrase are dropped so
        the list reads as distinct echoes. `limit` truncates the result.
        """
        draft_tokens = word_tokens(draft_text)
        candidates: list[tuple[int, int, int, str]] = []  # (n, prior, draft, phrase)
        for n in N_RANGE:
            if n < min_n:
                continue
            draft_counts = Counter(_ngrams(draft_tokens, n))
            for gram, draft_ct in draft_counts.items():
                prior_ct = self.seen_count(gram)
                if prior_ct < min_count or self._is_domain_gram(gram):
                    continue
                candidates.append((n, prior_ct, draft_ct, _phrase(gram)))

        candidates.sort(key=lambda c: (-c[1], -c[0], c[3]))

        kept: list[tuple[str, int, int]] = []
        kept_phrases: list[str] = []
        for _n, prior_ct, draft_ct, phrase in candidates:
            if any(phrase in longer and phrase != longer for longer in kept_phrases):
                continue
            kept.append((phrase, prior_ct, draft_ct))
            kept_phrases.append(phrase)
            if limit is not None and len(kept) >= limit:
                break
        return kept

    def top_phrases(
        self,
        *,
        min_n: int = 3,
        min_count: int = 2,
        limit: int | None = 15,
    ) -> list[tuple[str, int]]:
        """Most-repeated non-domain phrases in the index itself (for the AVOID-ECHO block).

        Unlike :meth:`repeated_phrases`, this needs no draft — it surfaces the phrasings
        the accumulated prior chapters lean on most, so the writer can be told to avoid
        them before drafting. Returns ``(phrase, count)`` ranked by count desc, n desc,
        phrase; shorter phrases contained in a kept longer phrase are dropped.
        """
        candidates: list[tuple[int, int, str]] = []  # (n, count, phrase)
        for n in N_RANGE:
            if n < min_n:
                continue
            for gram, count in self._counts[n].items():
                if count < min_count or self._is_domain_gram(gram):
                    continue
                candidates.append((n, count, _phrase(gram)))
        candidates.sort(key=lambda c: (-c[1], -c[0], c[2]))

        kept: list[tuple[str, int]] = []
        kept_phrases: list[str] = []
        for _n, count, phrase in candidates:
            if any(phrase in longer and phrase != longer for longer in kept_phrases):
                continue
            kept.append((phrase, count))
            kept_phrases.append(phrase)
            if limit is not None and len(kept) >= limit:
                break
        return kept

    # ---- persistence (stable, diffable) -------------------------------- #

    def to_json_dict(self) -> dict:
        """A deterministic, diff-friendly dict: n-grams sorted, counts inlined."""
        return {
            "version": 1,
            "chapters_added": self.chapters_added,
            "domain_terms": sorted(self.domain_terms),
            "ngrams": {
                str(n): [[_phrase(g), self._counts[n][g]] for g in sorted(self._counts[n])]
                for n in N_RANGE
            },
        }

    @classmethod
    def from_json_dict(cls, data: dict) -> EchoIndex:
        index = cls(domain_terms=())
        index.domain_terms = frozenset(data.get("domain_terms", []))
        index.chapters_added = int(data.get("chapters_added", 0))
        for n_str, rows in data.get("ngrams", {}).items():
            n = int(n_str)
            if n not in index._counts:
                index._counts[n] = Counter()
            for phrase, count in rows:
                index._counts[n][tuple(phrase.split(" "))] = int(count)
        return index


def echo_score(draft_text: str, index: EchoIndex) -> float:
    """Share of the draft's non-domain n-grams already present in `index`, in [0, 1].

    For each n the fraction of the draft's non-domain n-grams that the index has already
    seen is computed, then those per-n fractions are combined weighted toward longer
    n-grams (:data:`_NGRAM_WEIGHT`). Returns 0.0 against an empty index (so chapter-scale
    runs, where the index has no prior chapters, incur no penalty); returns near 1.0 when
    the draft repeats text the index already holds.
    """
    if index.is_empty:
        return 0.0
    draft_tokens = word_tokens(draft_text)
    weighted_seen = 0.0
    weighted_total = 0.0
    for n in N_RANGE:
        grams = [g for g in _ngrams(draft_tokens, n) if not index._is_domain_gram(g)]
        if not grams:
            continue
        seen = sum(1 for g in grams if index.seen_count(g) > 0)
        weight = _NGRAM_WEIGHT[n]
        weighted_seen += weight * (seen / len(grams))
        weighted_total += weight
    if weighted_total == 0.0:
        return 0.0
    return weighted_seen / weighted_total
