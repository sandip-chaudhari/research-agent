"""Read a Document (PDF) into one text, remembering where each page and each section heading starts.

A heading is a short block that is either set noticeably larger than the body text (the body size being the
size most of the Document's characters use) or numbered like a section ("3 Method", "2.1. USD", "II. RELATED
WORK", as IEEE papers set them at body size). Rotated text, such as arXiv's margin stamp, is skipped. Labels
inside figures can still pass for headings; where none is found, Passages simply carry no section.
"""

import re
from collections import Counter
from dataclasses import dataclass

import pymupdf

HEADING_SCALE = 1.15  # a heading is at least 15% larger than the body text
HEADING_MAX_CHARS = 80
NUMBERED = re.compile(r"^(?:[IVX]+|[A-Z]|\d+(?:\.\d+)*)\.?\s+[A-Z][A-Za-z0-9\-,:&()' ]+$")


@dataclass
class Document:
    text: str
    pages: list[tuple[int, int]]     # (offset in text, page number from 1), in order
    headings: list[tuple[int, str]]  # (offset in text, heading), in order

    def page_at(self, offset: int) -> int:
        return max(number for start, number in self.pages if start <= offset)

    def heading_at(self, offset: int) -> str | None:
        before = [heading for start, heading in self.headings if start <= offset]
        return before[-1] if before else None


def join_lines(lines: list[str]) -> str:
    """Join a block's lines into one paragraph, mending words hyphenated across a line break."""
    text = ""
    for line in lines:
        if text.endswith("-") and line[:1].islower():
            text = text[:-1] + line
        else:
            text = f"{text} {line}" if text else line
    return text


def read_document(path: str) -> Document:
    with pymupdf.open(path) as pdf:
        pages = [page.get_text("dict")["blocks"] for page in pdf]

    blocks_per_page = []  # [[(paragraph, size of its largest span)]]
    sizes = Counter()
    for blocks in pages:
        paragraphs = []
        for block in blocks:
            lines, size = [], 0.0
            for line in block.get("lines", []):
                if abs(line["dir"][1]) > 0.1:  # rotated: margin stamps, axis labels
                    continue
                text = "".join(span["text"] for span in line["spans"]).strip()
                if text:
                    lines.append(text)
                    for span in line["spans"]:
                        sizes[round(span["size"], 1)] += len(span["text"])
                        size = max(size, span["size"])
            if lines:
                paragraphs.append((join_lines(lines), size))
        blocks_per_page.append(paragraphs)
    body = sizes.most_common(1)[0][0] if sizes else 0.0

    text, page_starts, headings = "", [], []
    for number, paragraphs in enumerate(blocks_per_page, start=1):
        page_starts.append((len(text), number))
        for paragraph, size in paragraphs:
            short = len(paragraph) <= HEADING_MAX_CHARS and re.search(r"[A-Za-z]{3}", paragraph)
            if short and (size >= body * HEADING_SCALE or NUMBERED.match(paragraph)):
                headings.append((len(text), paragraph))
            text += paragraph + "\n"
    return Document(text=text, pages=page_starts, headings=headings)
