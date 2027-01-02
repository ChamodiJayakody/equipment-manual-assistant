import numpy as np
import pytest

from app.chunker import Chunk
from app.database import replace_manual
from app.embedder import EMBEDDING_SIZE, embed_texts
from app.search import find_closest, search


def embedding(heat, money):
    """An embedding where only the first two numbers are used."""
    return np.array([heat, money] + [0] * (EMBEDDING_SIZE - 2), dtype=np.float32)


OVERHEATING = Chunk(manual="pump", page_number=3, text="Motor overheating")
WARRANTY = Chunk(manual="pump", page_number=9, text="Warranty lasts one year")


def test_closest_chunk_comes_first_with_its_score(connection):
    embeddings = np.array([embedding(0.1, 0.9), embedding(0.9, 0.1)])
    replace_manual(connection, "pump", [WARRANTY, OVERHEATING], embeddings)

    results = find_closest(connection, embedding(1, 0), limit=5)

    assert [result.chunk for result in results] == [OVERHEATING, WARRANTY]
    assert [result.score for result in results] == pytest.approx([0.9, 0.1])


def test_limit_is_the_most_results_returned(connection):
    embeddings = np.array([embedding(0.1, 0.9), embedding(0.9, 0.1)])
    replace_manual(connection, "pump", [WARRANTY, OVERHEATING], embeddings)

    assert len(find_closest(connection, embedding(1, 0), limit=1)) == 1


def test_question_in_other_words_finds_the_right_chunk(connection):
    chunks = [WARRANTY, OVERHEATING]
    embeddings = embed_texts([chunk.text for chunk in chunks])
    replace_manual(connection, "pump", chunks, embeddings)

    results = search(connection, "Why is the pump so hot?")

    assert results[0].chunk == OVERHEATING
