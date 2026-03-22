from __future__ import annotations

import json
import re
from pathlib import Path


def load_benchmark_item(item_id: str, benchmarks_path: Path) -> dict:
    """Parse a benchmark item from the markdown file."""
    text = benchmarks_path.read_text(encoding="utf-8")
    # Find the section for this item
    pattern = rf"^## {re.escape(item_id)}\.\s+(.+)$"
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise KeyError(f"Benchmark item {item_id} not found")

    title = match.group(1).strip()
    start = match.start()

    # Find the next ## section or end of file
    next_section = re.search(r"^## ", text[start + 1:], re.MULTILINE)
    if next_section:
        section_text = text[start:start + 1 + next_section.start()]
    else:
        section_text = text[start:]

    raw_brief = _extract_section(section_text, "Raw Brief")
    normalized = _extract_section(section_text, "Normalized Intent")
    required = _extract_section(section_text, "Required Elements")
    failures = _extract_section(section_text, "Failure Modes To Watch")

    # Parse normalized intent into fields
    genre = _extract_field(normalized, "Genre")
    target_length = _extract_field(normalized, "Target length")
    quality_profile = _extract_field(normalized, "Quality profile")
    core_goal = _extract_field(normalized, "Core chapter goal")
    desired_effects = _extract_field(normalized, "Desired effects")

    return {
        "id": item_id,
        "title": title,
        "genre": genre,
        "target_length": target_length,
        "quality_profile": quality_profile,
        "core_goal": core_goal,
        "desired_effects": [e.strip() for e in desired_effects.split(",")],
        "raw_brief": raw_brief.strip(),
        "required_elements": _extract_list(required),
        "failure_modes": _extract_list(failures),
    }


def _extract_section(text: str, heading: str) -> str:
    pattern = rf"^### {re.escape(heading)}\s*$"
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        return ""
    start = match.end()
    next_heading = re.search(r"^### ", text[start:], re.MULTILINE)
    if next_heading:
        return text[start:start + next_heading.start()].strip()
    return text[start:].strip()


def _extract_field(text: str, field: str) -> str:
    pattern = rf"^-\s+{re.escape(field)}:\s*(.+)$"
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        return ""
    return match.group(1).strip()


def _extract_list(text: str) -> list[str]:
    items = []
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("- "):
            items.append(line[2:].strip())
    return items


def compose_prompt(
    role: str,
    benchmark_item: dict,
    upstream_outputs: dict[str, str],
) -> str:
    """Compose a prompt for a given role using benchmark data and upstream outputs."""
    item = benchmark_item

    header = f"""Write a single chapter that satisfies the benchmark brief below.

Benchmark:
- id: {item["id"]}
- title: {item["title"]}
- genre: {item["genre"]}
- target length: {item["target_length"]}
- quality profile: {item["quality_profile"]}
- core chapter goal: {item["core_goal"]}

Desired effects:
{json.dumps(item["desired_effects"], indent=2)}

Required elements:
{json.dumps(item["required_elements"], indent=2)}

Failure modes to avoid:
{json.dumps(item["failure_modes"], indent=2)}"""

    # Add upstream planning artifacts if present
    planning_section = ""
    if "outline_planner" in upstream_outputs:
        planning_section = f"\n\nPlanning artifact:\n{upstream_outputs['outline_planner']}"
    elif "scene_planner" in upstream_outputs:
        planning_section = f"\n\nPlanning artifact:\n{upstream_outputs['scene_planner']}"

    # For planning roles, add role-specific instructions
    if role == "intent_parser":
        return f"""You are the intent parser for a chapter-generation system.

{header}

Raw brief:
{item["raw_brief"]}

Return JSON only with this shape:
{{
  "story_goal": "string",
  "genre": "string",
  "quality_profile": "string",
  "target_length_words": {{"min": 0, "max": 0}},
  "constraints": ["string"],
  "target_effects": ["string"],
  "forbidden_failures": ["string"]
}}"""

    if role == "structure_planner":
        intent = upstream_outputs.get("intent_parser", "{}")
        return f"""You are the structure planner for a chapter-generation system.

{header}

Normalized intent:
{intent}

Return JSON only with this shape:
{{
  "act_structure": "string",
  "scene_count": 0,
  "scene_purposes": ["string"],
  "pacing_notes": "string"
}}"""

    if role == "scene_planner":
        intent = upstream_outputs.get("intent_parser", "{}")
        structure = upstream_outputs.get("structure_planner", "{}")
        return f"""You are the scene planner for a chapter-generation system.

{header}

Normalized intent:
{intent}

Structure plan:
{structure}

Return JSON only with a shape containing scene_count and a scenes array where each scene has scene_id, purpose, beats (array of strings), and required_elements (array of strings)."""

    # Default: oneshot_writer or chapter_writer
    return f"""{header}{planning_section}

Raw brief:
{item["raw_brief"]}

Return only the chapter prose. No title. No markdown. No commentary."""
