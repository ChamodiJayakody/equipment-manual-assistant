"""Print the five pieces of the manuals closest to a question.

Usage: python search_manuals.py "Why is this pump overheating?"
"""

import sys

from app.database import connect
from app.search import search

PREVIEW_LENGTH = 300


def main() -> None:
    question = " ".join(sys.argv[1:])
    if not question:
        sys.exit('Type a question, such as: "Why is this pump overheating?"')

    with connect() as connection:
        results = search(connection, question)

    for place, result in enumerate(results, start=1):
        chunk = result.chunk
        print(
            f"\n{place}. {chunk.manual}, page {chunk.page_number}"
            f" (score {result.score:.2f})"
        )
        print(f"   {chunk.text[:PREVIEW_LENGTH]}")


if __name__ == "__main__":
    main()
