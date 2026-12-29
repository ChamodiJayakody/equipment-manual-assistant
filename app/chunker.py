"""Cut a page of a manual into small overlapping pieces, called chunks."""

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
    before it. The words in a chunk are separated by single spaces. Stop once a
    chunk reaches the last word of the page. A page with no words gives no chunks.

    Raise ValueError if overlap is negative, or not smaller than chunk_size.
    """
    raise NotImplementedError("Session 3: write this function")
