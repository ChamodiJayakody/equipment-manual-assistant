"""Turn text into embeddings: lists of numbers that stand for its meaning."""

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.chunker import Chunk
from app.manuals import MANUALS

MODEL_NAME = "sentence-transformers/multi-qa-MiniLM-L6-cos-v1"
EMBEDDING_SIZE = 384


@lru_cache
def load_model() -> SentenceTransformer:
    """Load the model once. The first time ever, this downloads it."""
    return SentenceTransformer(MODEL_NAME)


def embed_texts(texts: list[str]) -> np.ndarray:
    """Return one row of EMBEDDING_SIZE numbers for each text.

    Every row is scaled to length 1, so only its direction carries meaning.
    """
    return load_model().encode(texts, normalize_embeddings=True)


def embed_chunks(chunks: list[Chunk]) -> np.ndarray:
    """Embed each chunk together with its manual's name.

    Most chunks don't say which pump they are about. With the name in front, a
    question about a Goulds pump is closer to the chunks of the Goulds manual.
    """
    return embed_texts([f"{MANUALS[chunk.manual].title}\n{chunk.text}" for chunk in chunks])
