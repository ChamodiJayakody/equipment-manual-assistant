"""Print random pages of a manual, to compare by eye with the real PDF.

Usage: python check_pages.py ../data/manuals/NAME.pdf [FIRST_PAGE LAST_PAGE]
"""

import random
import sys
from pathlib import Path

from app.pdf_reader import read_pages

PAGES_TO_CHECK = 5


def main() -> None:
    # Windows may otherwise fail to print symbols such as "≤" to a file or pipe.
    sys.stdout.reconfigure(encoding="utf-8")

    pdf_path = Path(sys.argv[1])
    page_range = [int(number) for number in sys.argv[2:4]]
    pages = read_pages(pdf_path, *page_range)

    empty = [page.number for page in pages if not page.text]
    print(f"{pdf_path.name}: read {len(pages)} pages. Pages with no text: {empty}")

    sample = random.sample(pages, min(PAGES_TO_CHECK, len(pages)))
    for page in sorted(sample, key=lambda page: page.number):
        print(f"\n===== {page.manual}, page {page.number} =====\n{page.text}")


if __name__ == "__main__":
    main()
