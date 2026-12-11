"""Build a table of contents from parsed note JSON, without calling an API.

Each page's title is made from its underlined or emphasized text
(EmphasisNode elements), which is how headings appear in handwritten notes.
"""

import argparse
import json
import os
import re
from pathlib import Path

# Underlined words that label part of a page rather than name its topic.
SKIP_WORDS = {"sol", "ex", "example", "ans", "answer", "note"}
# List markers written before a heading, such as "ii>", "a)" or "3.".
MARKER = re.compile(r"^(?:[ivx]+|[a-z]|\d+)\s*[>).]\s*", re.IGNORECASE)
ASIDE = re.compile(r"\s*\([^)]*\)")
MAX_WORDS = 12


def clean_heading(text):
    text = MARKER.sub("", " ".join(text.split()))
    text = ASIDE.sub("", text).strip(" :-–—")
    return "" if text.lower() in SKIP_WORDS else text


def page_title(elements):
    headings, seen, words = [], set(), 0
    for element in elements:
        content = element.get("content")
        if element.get("type") != "EmphasisNode" or not isinstance(content, str):
            continue
        heading = clean_heading(content)
        if not heading or heading.lower() in seen:
            continue
        count = len(heading.split())
        if headings and words + count > MAX_WORDS:
            break
        headings.append(heading)
        seen.add(heading.lower())
        words += count

    if not headings:
        return "Untitled page"
    title = "; ".join(headings)
    return title[0].upper() + title[1:]


def page_number(document_id, path):
    match = re.search(r"page_(\d+)", str(document_id)) or re.search(
        r"page_(\d+)", path.stem
    )
    return int(match.group(1)) if match else None


def main():
    parser = argparse.ArgumentParser(
        description="Generate a table of contents from parsed note JSON."
    )
    parser.add_argument("notes", type=Path, nargs="+", help="Parsed page JSON files")
    parser.add_argument("-o", "--output", type=Path, default=Path("TOC.md"))
    args = parser.parse_args()

    pages = []
    for order, path in enumerate(args.notes, start=1):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            parser.error(f"Could not read {path}: {error}")
        if not isinstance(data, dict) or not isinstance(data.get("elements"), list):
            parser.error(f"No 'elements' list in {path}")
        number = page_number(data.get("document_id"), path) or order
        pages.append((number, page_title(data["elements"]), path))

    pages.sort(key=lambda page: page[0])
    output_dir = args.output.resolve().parent
    entries = ["# Table of contents", ""]
    for number, title, path in pages:
        link = Path(os.path.relpath(path.resolve(), output_dir)).as_posix()
        entries.append(f"- [{title}]({link}) — p. {number}")

    args.output.write_text("\n".join(entries) + "\n", encoding="utf-8")
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
