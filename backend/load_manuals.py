"""Read every manual, cut it into chunks, embed them and store them.

Usage: python load_manuals.py
"""

from pathlib import Path

from app.chunker import chunk_page
from app.database import connect, count_chunks, create_table, replace_manual
from app.embedder import embed_texts
from app.pdf_reader import read_pages

MANUALS_FOLDER = Path(__file__).parent.parent / "data" / "manuals"

# The last English page of each manual. The pages after it repeat the text in
# other languages, or list addresses.
LAST_ENGLISH_PAGE = {
    "berkeley-be839": 30,
    "goulds-3656-3756": 14,
    "grundfos-cr": 52,
}


def main() -> None:
    with connect() as connection:
        create_table(connection)
        for manual, last_page in LAST_ENGLISH_PAGE.items():
            pages = read_pages(MANUALS_FOLDER / f"{manual}.pdf", last_page=last_page)
            chunks = [chunk for page in pages for chunk in chunk_page(page)]
            embeddings = embed_texts([chunk.text for chunk in chunks])
            replace_manual(connection, manual, chunks, embeddings)

        counts = count_chunks(connection)

    for manual, count in counts.items():
        print(f"{manual}: {count} chunks")
    print(f"Total: {sum(counts.values())} chunks in the database")


if __name__ == "__main__":
    main()
