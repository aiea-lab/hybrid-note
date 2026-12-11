"""Future work: title each page by sending its image to Claude.

Needs an Anthropic API key with credits in ANTHROPIC_API_KEY.
"""

import argparse
import base64
from pathlib import Path

from anthropic import Anthropic

IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
SUPPORTED_TYPES = set(IMAGE_TYPES) | {".pdf", ".txt", ".md"}
PROMPT = (
    "Read this page of notes. Return only one descriptive table-of-contents "
    "title of at most 12 words, in the language of the notes. Use an existing "
    "heading if it describes the page well. Otherwise, name the main topic "
    "and include a second topic only if it matters. Never invent information. "
    "For a blank or unreadable page, return 'Blank or unreadable page'."
)


def image_block(data, media_type):
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": media_type,
            "data": base64.b64encode(data).decode("ascii"),
        },
    }


def read_pages(path):
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        import pymupdf

        with pymupdf.open(path) as document:
            for page in document:
                image = page.get_pixmap(dpi=150).tobytes("png")
                yield image_block(image, "image/png")
    elif suffix in IMAGE_TYPES:
        yield image_block(path.read_bytes(), IMAGE_TYPES[suffix])
    else:
        for text in path.read_text(encoding="utf-8-sig").split("\f"):
            yield {"type": "text", "text": text.strip() or "[Blank page]"}


def get_title(client, page):
    response = client.messages.create(
        model="claude-haiku-5-5",
        # Haiku 5.5 thinks by default and thinking counts toward max_tokens,
        # so leave room for it; low effort keeps thinking short for a title.
        max_tokens=1024,
        output_config={"effort": "low"},
        system=PROMPT,
        messages=[{"role": "user", "content": [page]}],
    )
    text = " ".join(block.text for block in response.content if block.type == "text")
    title = " ".join(text.split())
    if response.stop_reason != "end_turn" or not title:
        raise ValueError(
            f"Claude did not return a title (stop reason: {response.stop_reason})."
        )
    return title


def main():
    parser = argparse.ArgumentParser(
        description="Generate a table of contents from notes."
    )
    parser.add_argument("notes", type=Path, nargs="+", help="Note files in page order")
    parser.add_argument("-o", "--output", type=Path, default=Path("TOC.md"))
    args = parser.parse_args()

    for path in args.notes:
        if not path.is_file():
            parser.error(f"File does not exist: {path}")
        if path.suffix.lower() not in SUPPORTED_TYPES:
            parser.error(f"Unsupported note format: {path}")

    if args.output.resolve() in {path.resolve() for path in args.notes}:
        parser.error("Choose an output file separate from the notes.")

    client = Anthropic()
    entries = ["# Table of contents", ""]
    page_number = 1

    for path in args.notes:
        for page in read_pages(path):
            entries.append(f"- {get_title(client, page)} — p. {page_number}")
            page_number += 1

    if page_number == 1:
        parser.error("The notes did not contain any pages.")

    args.output.write_text("\n".join(entries) + "\n", encoding="utf-8")
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
