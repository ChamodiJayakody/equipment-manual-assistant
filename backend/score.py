"""Score the search on the test questions: is the right page in the top 5?"""

import csv
from pathlib import Path

from app.database import connect
from app.search import search

QUESTIONS_FILE = Path(__file__).parent.parent / "data" / "test_questions.csv"


def found_page(manual, page, results):
    """Return True if the right manual and page are in the results."""
    for result_manual, result_page in results:
        if result_manual == manual and result_page == page:
            return True
    return False


def main():
    with open(QUESTIONS_FILE, encoding="utf-8-sig", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["type"] != "not_found"]

    hits = 0
    with connect() as connection:
        for row in rows:
            closest = search(connection, row["question"])
            results = [(r.chunk.manual, r.chunk.page_number) for r in closest]
            if found_page(row["manual"], int(row["page"]), results):
                hits += 1
            else:
                print(f"MISS ({row['type']}): {row['question']}")
                print(f"  Right page: {row['manual']}, page {row['page']}")
                print(f"  Found: {results}")

    print(f"\nRight page in the top 5: {hits} of {len(rows)} ({hits / len(rows):.0%})")


if __name__ == "__main__":
    main()