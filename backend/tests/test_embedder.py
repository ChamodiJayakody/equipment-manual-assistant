from app.chunker import Chunk
from app.embedder import EMBEDDING_SIZE, embed_chunks, embed_texts


def test_each_text_gets_its_own_embedding():
    assert embed_texts(["Stop the pump", "Grease"]).shape == (2, EMBEDDING_SIZE)


def test_similar_meanings_are_closer_than_different_ones():
    question, similar, different = embed_texts(
        ["The pump is too hot", "Motor overheating", "Warranty lasts one year"]
    )

    assert question @ similar > question @ different


def test_naming_a_pump_brings_its_own_manual_closer():
    [question] = embed_texts(["How often should I grease my Goulds pump?"])
    goulds, grundfos = embed_chunks(
        [
            Chunk("goulds-3656-3756", 8, "Grease the bearings."),
            Chunk("grundfos-cr", 31, "Grease the bearings."),
        ]
    )

    assert question @ goulds > question @ grundfos
