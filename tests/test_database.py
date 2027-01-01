import numpy as np

from app.chunker import Chunk
from app.database import count_chunks, replace_manual
from app.embedder import EMBEDDING_SIZE


def store(connection, manual, texts):
    chunks = [Chunk(manual=manual, page_number=7, text=text) for text in texts]
    embeddings = np.ones((len(texts), EMBEDDING_SIZE), dtype=np.float32)
    replace_manual(connection, manual, chunks, embeddings)


def test_stored_chunk_keeps_its_source_and_embedding(connection):
    store(connection, "pump", ["Stop the pump"])

    [(manual, page_number, text, embedding)] = connection.execute(
        "SELECT manual, page_number, text, embedding FROM chunks"
    ).fetchall()
    assert (manual, page_number, text) == ("pump", 7, "Stop the pump")
    assert embedding.to_list() == [1.0] * EMBEDDING_SIZE


def test_loading_a_manual_twice_makes_no_copies(connection):
    store(connection, "pump", ["old one", "old two"])
    store(connection, "motor", ["other manual"])

    store(connection, "pump", ["new"])

    assert count_chunks(connection) == {"motor": 1, "pump": 1}
