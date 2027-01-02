"""Read the text of a PDF manual, one page at a time."""

from dataclasses import dataclass
from pathlib import Path

from pypdfium2 import PdfDocument

# PDFium returns this character for a hyphen at the end of a line.
LINE_END_HYPHEN = "\x02"


@dataclass(frozen=True)
class Page:
    """The text of one page, and where it came from."""

    manual: str
    number: int
    text: str


def read_pages(
    pdf_path: Path, first_page: int = 1, last_page: int | None = None
) -> list[Page]:
    """Return the pages from first_page to last_page, including both.

    Page 1 is the first page of the file, the same number a PDF viewer shows.
    It can differ from the number printed on the paper. Without last_page, read
    to the end. A page with no text, such as a scan, is kept with empty text.
    """
    with PdfDocument(pdf_path) as pdf:
        page_count = len(pdf)
        if last_page is None:
            last_page = page_count
        if not 1 <= first_page <= last_page <= page_count:
            raise ValueError(
                f"{pdf_path.name} has {page_count} pages, "
                f"so pages {first_page} to {last_page} can't be read"
            )

        return [
            Page(
                manual=pdf_path.stem,
                number=number,
                text=clean_text(pdf[number - 1].get_textpage().get_text_bounded()),
            )
            for number in range(first_page, last_page + 1)
        ]


def clean_text(raw_text: str) -> str:
    """Use ordinary line endings and hyphens, and trim the ends."""
    return raw_text.replace("\r\n", "\n").replace(LINE_END_HYPHEN, "-").strip()
