"""Answer a question from the manuals, and name the pages to check.

Usage: python ask_manuals.py "Can I reuse the mechanical seal?"
"""

import sys

from app.answer import write_answer
from app.database import connect
from app.search import search


def main() -> None:
    question = " ".join(sys.argv[1:])
    if not question:
        sys.exit('Type a question, such as: "Can I reuse the mechanical seal?"')

    with connect() as connection:
        results = search(connection, question)

    answer = write_answer(question, [result.chunk for result in results])

    print(f"\n{answer.text}")
    if answer.pages:
        print("\nPages to check:")
        for page in answer.pages:
            print(f"  {page}")
    if not answer.pages_are_valid:
        print("\nWarning: this answer names no page, or a page we didn't send.")
        print("Don't trust it until you have checked the manual yourself.")


if __name__ == "__main__":
    main()