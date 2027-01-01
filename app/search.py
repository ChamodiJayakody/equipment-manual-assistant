"""Find the chunks whose meaning is closest to a question."""

from dataclasses import dataclass

import numpy as np
import psycopg

from app.chunker import Chunk
from app.embedder import embed_texts


@dataclass(frozen=True)
class SearchResult:
    """A chunk, and how close it is to the question. Higher is closer."""

    chunk: Chunk
    score: float


def search(
    connection: psycopg.Connection, question: str, limit: int = 5
) -> list[SearchResult]:
    """Return the chunks closest in meaning to the question, best first."""
    [question_embedding] = embed_texts([question])
    return find_closest(connection, question_embedding, limit)


def find_closest(
    connection: psycopg.Connection, question_embedding: np.ndarray, limit: int
) -> list[SearchResult]:
    """Return the chunks with the highest scores, best first.

    The score multiplies the two embeddings number by number and adds it all up.
    pgvector's <#> does this, but gives the result with a minus sign, so that
    the closest chunk comes first when sorting from low to high.
    """
    rows = connection.execute(
        """
        SELECT manual, page_number, text, -(embedding <#> %(question)s) AS score
        FROM chunks
        ORDER BY embedding <#> %(question)s
        LIMIT %(limit)s
        """,
        {"question": question_embedding, "limit": limit},
    )
    return [
        SearchResult(Chunk(manual, page_number, text), score)
        for manual, page_number, text, score in rows
    ]
