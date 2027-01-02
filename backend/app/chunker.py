"""Cut a page of a manual into small overlapping pieces, called chunks."""

import re
from dataclasses import dataclass

from app.pdf_reader import Page


@dataclass(frozen=True)
class Chunk:
    """A piece of a page's text, and where it came from."""

    manual: str
    page_number: int
    text: str


def chunk_page(page: Page, chunk_size: int = 150, overlap: int = 30) -> list[Chunk]:
    """Cut one page into chunks of at most chunk_size words.

    Each chunk after the first starts with the last `overlap` words of the chunk
    before it. Line breaks are kept, because each row of a table is a line: without
    them, a number looks as if it belongs to the next row. Stop once a chunk
    reaches the last word of the page. A page with no words gives no chunks.

    Raise ValueError if overlap is negative, or not smaller than chunk_size.
    """
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be 0 or more, and smaller than chunk_size")

    # Each word keeps the space or line break that comes after it.
    words = re.findall(r"\S+\s*", page.text)
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        piece = words[start:end]
        chunks.append(Chunk(page.manual, page.number, "".join(piece).strip()))
        if end >= len(words):
            break
        start = start + chunk_size - overlap
    return chunks