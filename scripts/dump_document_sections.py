# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "document_parsers @ git+https://github.com/accessibleapps/document_parsers.git",
# ]
# [tool.uv.sources]
# html_to_text = { git = "https://github.com/accessibleapps/html_to_text.git" }
# isbn_utils = { git = "https://github.com/accessibleapps/isbn_utils.git" }
# mobi_parser = { git = "https://github.com/accessibleapps/mobi_parser.git" }
# epublib = { git = "https://github.com/accessibleapps/epublib.git" }
# chm_lib = { git = "https://github.com/accessibleapps/chm_lib.git" }
# ///

from __future__ import annotations

import argparse
import json
import re
import shutil
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from document_parsers import find_parser


DEFAULT_OUTPUT_DIR = Path("document_markdown")
SUPPORTED_SUFFIXES = {".epub", ".mobi", ".html", ".htm", ".htmlz", ".txt", ".docx"}


@dataclass(frozen=True)
class Section:
    index: int
    title: str
    start: int
    end: int
    source: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Dump documents into one Markdown file per TOC section."
    )
    parser.add_argument(
        "documents",
        type=Path,
        nargs="+",
        help="Document file(s), or directories containing supported documents.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory for generated Markdown. Default: {DEFAULT_OUTPUT_DIR}",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="When an input is a directory, search it recursively.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace generated per-document output directories if they already exist.",
    )
    parser.add_argument(
        "--min-section-chars",
        type=int,
        default=400,
        help="Skip TOC spans shorter than this many characters. Default: 400",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_dir = args.output_dir.resolve()
    document_paths = collect_document_paths(args.documents, recursive=args.recursive)

    if not document_paths:
        supported = ", ".join(sorted(SUPPORTED_SUFFIXES))
        raise SystemExit(f"No supported documents found. Supported suffixes: {supported}")

    output_dir.mkdir(parents=True, exist_ok=True)

    manifest: list[dict[str, Any]] = []
    for document_path in document_paths:
        manifest.append(
            dump_document(
                document_path=document_path,
                output_dir=output_dir,
                force=args.force,
                min_section_chars=args.min_section_chars,
            )
        )

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(manifest)} document manifest entries to {manifest_path}")
    return 0


def collect_document_paths(inputs: list[Path], recursive: bool) -> list[Path]:
    documents: list[Path] = []
    for input_path in inputs:
        resolved = input_path.resolve()
        if not resolved.exists():
            raise SystemExit(f"Input path does not exist: {resolved}")
        if resolved.is_file():
            if resolved.suffix.lower() not in SUPPORTED_SUFFIXES:
                raise SystemExit(f"Unsupported document suffix: {resolved}")
            documents.append(resolved)
            continue
        if not resolved.is_dir():
            raise SystemExit(f"Input path is neither a file nor a directory: {resolved}")
        pattern = "**/*" if recursive else "*"
        documents.extend(
            path
            for path in resolved.glob(pattern)
            if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
        )
    return sorted(dict.fromkeys(documents), key=document_sort_key)


def dump_document(
    document_path: Path,
    output_dir: Path,
    force: bool,
    min_section_chars: int,
) -> dict[str, Any]:
    parser_class = find_parser(str(document_path))
    parser = parser_class(str(document_path))
    try:
        result = parser.parse()
        metadata = parser.get_metadata()
    finally:
        parser.close()

    title = str(metadata.get("title") or document_path.stem).strip()
    authors = metadata.get("authors") or []
    document_slug = unique_slug(title, document_path.stem)
    document_dir = output_dir / document_slug

    prepare_output_dir(document_dir, force=force)

    sections = build_sections(result, min_section_chars=min_section_chars)
    if not sections:
        sections = [
            Section(
                index=1,
                title=title,
                start=0,
                end=len(result.text),
                source="whole-text",
            )
        ]

    written_sections = []
    for section in sections:
        section_text = result.text[section.start : section.end].strip()
        if not section_text:
            continue

        filename = f"{section.index:03d}-{slugify(section.title) or 'section'}.md"
        path = document_dir / filename
        path.write_text(
            render_markdown(
                title=section.title,
                document_title=title,
                authors=authors,
                source_file=document_path.name,
                source=section.source,
                start=section.start,
                end=section.end,
                body=section_text,
            ),
            encoding="utf-8",
        )
        written_sections.append(
            {
                "index": section.index,
                "title": section.title,
                "path": str(path.relative_to(output_dir)),
                "source": section.source,
                "start": section.start,
                "end": section.end,
                "chars": len(section_text),
            }
        )

    document_index = {
        "title": title,
        "authors": authors,
        "source_file": document_path.name,
        "output_dir": str(document_dir.relative_to(output_dir)),
        "section_count": len(written_sections),
        "sections": written_sections,
    }
    (document_dir / "index.json").write_text(
        json.dumps(document_index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(written_sections)} Markdown sections for {document_path.name}")
    return document_index


def prepare_output_dir(document_dir: Path, force: bool) -> None:
    if document_dir.exists():
        if not force:
            raise SystemExit(
                f"Output directory already exists: {document_dir}. "
                "Use --force to replace generated files."
            )
        shutil.rmtree(document_dir)
    document_dir.mkdir(parents=True)


def build_sections(result: Any, min_section_chars: int) -> list[Section]:
    text_length = len(result.text)
    starts = collect_toc_starts(result)
    source = "toc"

    if len(starts) < 2:
        starts = collect_heading_starts(result)
        source = "heading"

    if not starts:
        return []

    starts = normalize_starts(starts, text_length=text_length)
    sections: list[Section] = []
    for index, (title, start) in enumerate(starts, start=1):
        end = starts[index][1] if index < len(starts) else text_length
        if end <= start:
            continue
        if end - start < min_section_chars:
            continue
        sections.append(
            Section(
                index=len(sections) + 1,
                title=title or f"Section {len(sections) + 1}",
                start=start,
                end=end,
                source=source,
            )
        )
    return sections


def collect_toc_starts(result: Any) -> list[tuple[str, int]]:
    starts = []
    for node in nodes_for_type(result, "toc"):
        start = node.get("start")
        if isinstance(start, int):
            starts.append((str(node.get("name") or "Untitled"), start))
    return starts


def collect_heading_starts(result: Any) -> list[tuple[str, int]]:
    starts = []
    for node in nodes_for_type(result, "heading"):
        start = node.get("start")
        if isinstance(start, int):
            starts.append((str(node.get("name") or "Untitled"), start))
    return starts


def nodes_for_type(result: Any, node_type: str) -> Iterable[dict[str, Any]]:
    for node_id in result.tree_indexes.get(node_type, []):
        if 0 <= node_id < len(result.tree):
            yield result.tree[node_id]


def normalize_starts(
    starts: list[tuple[str, int]],
    text_length: int,
) -> list[tuple[str, int]]:
    seen: dict[int, str] = {}
    for title, start in sorted(starts, key=lambda item: item[1]):
        if not 0 <= start < text_length:
            continue
        current = seen.get(start)
        if current is None or len(title) > len(current):
            seen[start] = clean_title(title)
    return [(title, start) for start, title in sorted(seen.items())]


def render_markdown(
    title: str,
    document_title: str,
    authors: list[str],
    source_file: str,
    source: str,
    start: int,
    end: int,
    body: str,
) -> str:
    author_text = ", ".join(str(author) for author in authors) if authors else "Unknown"
    return (
        f"# {title}\n\n"
        f"- Document: {document_title}\n"
        f"- Author: {author_text}\n"
        f"- Source file: {source_file}\n"
        f"- Boundary source: {source}\n"
        f"- Character span: {start}-{end}\n\n"
        f"{normalize_body(body)}\n"
    )


def normalize_body(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    collapsed: list[str] = []
    blank_count = 0
    for line in lines:
        if line:
            blank_count = 0
            collapsed.append(line)
            continue
        blank_count += 1
        if blank_count <= 2:
            collapsed.append("")
    return "\n".join(collapsed).strip()


def document_sort_key(path: Path) -> tuple[int, str]:
    match = re.search(r"(?:^|[^0-9])0?([1-9][0-9]?)(?:[^0-9]|$)", path.name)
    if match:
        return (int(match.group(1)), path.name.casefold())
    return (999, path.name.casefold())


def unique_slug(title: str, fallback: str) -> str:
    slug = slugify(title) or slugify(fallback) or "document"
    return slug[:120].rstrip("-")


def clean_title(title: str) -> str:
    title = re.sub(r"\s+", " ", title).strip()
    return title or "Untitled"


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_value.lower()).strip("-")
    return re.sub(r"-{2,}", "-", slug)


if __name__ == "__main__":
    raise SystemExit(main())
