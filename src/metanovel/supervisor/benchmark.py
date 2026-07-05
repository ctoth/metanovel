"""Benchmark driver — run the ablation ladder over the chapter benchmark items.

Parses ``experiments/chapter-benchmark-items.md`` (the 13 deliberately-messy briefs, each
with a normalized-intent block) into :class:`BenchmarkItem`s, turns an item into a
chapter-scale :class:`~metanovel.supervisor.config.RunConfig` (target = the item's chapter
length; the item's failure modes become the run's forbidden-failure tags), and drives
:func:`~metanovel.supervisor.loop.run_novel` once per (condition × seed) into a tidy run
tree under ``out_root/<item>/<condition>/seed<n>`` (build-plan §8 Phase 3 ablations).

The March parser is gone; this is a fresh, simple markdown section reader keyed to the
committed benchmark format (``## B<n>. Title`` items with ``### Raw Brief`` and
``### Normalized Intent``/``### Failure Modes To Watch`` subsections).
"""

from __future__ import annotations

import re
from pathlib import Path

from pydantic import BaseModel, Field

from .config import Condition, RunConfig
from .loop import RunResult, run_novel
from .roles import AdapterFactory, default_adapter_factory

_REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ITEMS_PATH = _REPO_ROOT / "experiments" / "chapter-benchmark-items.md"

_ITEM_HEADER = re.compile(r"^##\s+(B\d+)\.\s+(.+?)\s*$", re.MULTILINE)
_SUBSECTION = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)


class BenchmarkItem(BaseModel):
    """One parsed benchmark brief (raw + normalized intent)."""

    item_id: str
    title: str
    raw_brief: str
    genre: str | None = None
    target_words: int = 6000
    quality_profile: str = "high"
    core_chapter_goal: str | None = None
    desired_effects: list[str] = Field(default_factory=list)
    required_elements: list[str] = Field(default_factory=list)
    failure_modes: list[str] = Field(default_factory=list)


def _split_subsections(body: str) -> dict[str, str]:
    """Map each ``### Heading`` to its text (until the next heading) within one item."""
    out: dict[str, str] = {}
    matches = list(_SUBSECTION.finditer(body))
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        out[m.group(1).strip().lower()] = body[start:end].strip()
    return out


def _bullets(text: str) -> list[str]:
    return [line[1:].strip() for line in text.splitlines() if line.strip().startswith("-")]


def _bullet_field(text: str, key: str) -> str | None:
    """Value of a ``- Key: value`` bullet (case-insensitive), or None."""
    for item in _bullets(text):
        if ":" in item:
            k, v = item.split(":", 1)
            if k.strip().lower() == key.lower():
                return v.strip()
    return None


def _parse_target_words(spec: str | None, default: int = 6000) -> int:
    """Upper bound of a length spec like '4,000 to 6,000 words'; default if unparseable."""
    if not spec:
        return default
    nums = [int(n.replace(",", "")) for n in re.findall(r"[\d,]+", spec)]
    return max(nums) if nums else default


def parse_benchmark_items(path: str | Path = DEFAULT_ITEMS_PATH) -> list[BenchmarkItem]:
    """Parse all ``B<n>`` benchmark items from the markdown file."""
    text = Path(path).read_text(encoding="utf-8")
    headers = list(_ITEM_HEADER.finditer(text))
    items: list[BenchmarkItem] = []
    for i, m in enumerate(headers):
        item_id, title = m.group(1), m.group(2)
        body = text[m.end() : headers[i + 1].start() if i + 1 < len(headers) else len(text)]
        subs = _split_subsections(body)
        norm = subs.get("normalized intent", "")
        items.append(
            BenchmarkItem(
                item_id=item_id,
                title=title,
                raw_brief=subs.get("raw brief", "").strip(),
                genre=_bullet_field(norm, "Genre"),
                target_words=_parse_target_words(_bullet_field(norm, "Target length")),
                quality_profile=_bullet_field(norm, "Quality profile") or "high",
                core_chapter_goal=_bullet_field(norm, "Core chapter goal"),
                desired_effects=_split_effects(_bullet_field(norm, "Desired effects")),
                required_elements=_bullets(subs.get("required elements", "")),
                failure_modes=_bullets(subs.get("failure modes to watch", "")),
            )
        )
    return items


def _split_effects(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in re.split(r"[,;]", value) if part.strip()]


def load_item(item_id: str, path: str | Path = DEFAULT_ITEMS_PATH) -> BenchmarkItem:
    """Load a single benchmark item by id (e.g. ``"B5"``)."""
    for item in parse_benchmark_items(path):
        if item.item_id == item_id:
            return item
    raise KeyError(f"benchmark item {item_id!r} not found in {path}")


def item_to_config(item: BenchmarkItem, condition: Condition, **overrides) -> RunConfig:
    """Build a chapter-scale :class:`RunConfig` for one item under one condition.

    ``target_words`` is the item's chapter length and ``chapter_budget`` defaults to 1 (a
    single chapter). ``overrides`` pass through to :class:`RunConfig`.
    """
    kwargs = dict(
        condition=condition,
        quality_target=item.quality_profile,
        forbidden_failure_modes=list(item.failure_modes),
        target_words=item.target_words,
        chapter_budget=1,
    )
    kwargs.update(overrides)
    return RunConfig(**kwargs)


def run_benchmark(
    item_id: str,
    conditions: list[Condition],
    seeds: list[int],
    out_root: str | Path,
    *,
    items_path: str | Path = DEFAULT_ITEMS_PATH,
    adapter_factory: AdapterFactory | None = None,
    working_dir: str | None = None,
    **config_overrides,
) -> dict[str, RunResult]:
    """Run ``item_id`` across ``conditions`` × ``seeds`` into ``out_root``.

    Returns a map of ``"<condition>/seed<n>" -> RunResult``. Each run lands in
    ``out_root/<item_id>/<condition>/seed<n>`` (a stable, resumable checkpoint dir). When
    ``adapter_factory`` is None a real per-config claude factory is used; tests inject a fake.
    """
    item = load_item(item_id, items_path)
    root = Path(out_root)
    results: dict[str, RunResult] = {}
    for condition in conditions:
        config = item_to_config(item, condition, **config_overrides)
        for seed in seeds:
            run_dir = root / item_id / condition.value / f"seed{seed}"
            factory = adapter_factory or default_adapter_factory(config, working_dir=working_dir)
            result = run_novel(config, item.raw_brief, factory, run_dir, benchmark_id=item_id)
            results[f"{condition.value}/seed{seed}"] = result
    return results
