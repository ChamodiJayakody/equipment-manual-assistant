from app.embedder import EMBEDDING_SIZE, embed_texts


def test_each_text_gets_its_own_embedding():
    assert embed_texts(["Stop the pump", "Grease"]).shape == (2, EMBEDDING_SIZE)


def test_similar_meanings_are_closer_than_different_ones():
    question, similar, different = embed_texts(
        ["The pump is too hot", "Motor overheating", "Warranty lasts one year"]
    )

    assert question @ similar > question @ different
