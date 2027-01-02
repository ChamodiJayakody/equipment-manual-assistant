"""Store chunks and their embeddings in PostgreSQL."""

import os

import numpy as np
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from app.chunker import Chunk
from app.embedder import EMBEDDING_SIZE


def connect() -> psycopg.Connection:
    """Open the database named in .env, ready to store embeddings."""
    load_dotenv()
    connection = psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5)
    connection.execute("CREATE EXTENSION IF NOT EXISTS vector")
    connection.commit()
    register_vector(connection)
    return connection


def create_table(connection: psycopg.Connection) -> None:
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            manual text NOT NULL,
            page_number integer NOT NULL,
            text text NOT NULL,
            embedding vector({EMBEDDING_SIZE}) NOT NULL
        )
        """
    )


def replace_manual(
    connection: psycopg.Connection,
    manual: str,
    chunks: list[Chunk],
    embeddings: np.ndarray,
) -> None:
    """Store a manual's chunks in place of any it already had.

    Deleting the old rows first means loading a manual twice makes no copies.
    """
    rows = [
        (chunk.manual, chunk.page_number, chunk.text, embedding)
        for chunk, embedding in zip(chunks, embeddings, strict=True)
    ]
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM chunks WHERE manual = %s", (manual,))
        cursor.executemany(
            "INSERT INTO chunks (manual, page_number, text, embedding)"
            " VALUES (%s, %s, %s, %s)",
            rows,
        )


def count_chunks(connection: psycopg.Connection) -> dict[str, int]:
    """Return how many chunks each manual has."""
    rows = connection.execute(
        "SELECT manual, count(*) FROM chunks GROUP BY manual ORDER BY manual"
    )
    return dict(rows.fetchall())
