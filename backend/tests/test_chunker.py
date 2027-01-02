import pytest

from app.chunker import Chunk, chunk_page
from app.pdf_reader import Page


def make_page(text):
    return Page(manual="pump-manual", number=7, text=text)


def chunk_texts(text, chunk_size, overlap):
    chunks = chunk_page(make_page(text), chunk_size=chunk_size, overlap=overlap)
    return [chunk.text for chunk in chunks]


def test_1_short_page_is_one_chunk_with_its_source():
    assert chunk_page(make_page("Stop the pump")) == [
        Chunk(manual="pump-manual", page_number=7, text="Stop the pump")
    ]


def test_2_page_without_words_gives_no_chunks():
    assert chunk_page(make_page("")) == []


def test_3_long_page_is_cut_without_overlap():
    assert chunk_texts("a b c d e", chunk_size=2, overlap=0) == ["a b", "c d", "e"]


def test_4_each_chunk_repeats_the_end_of_the_one_before():
    assert chunk_texts("a b c d e f", chunk_size=4, overlap=1) == ["a b c d", "d e f"]


def test_5_no_extra_chunk_that_only_repeats_words():
    assert chunk_texts("a b c d e", chunk_size=3, overlap=1) == ["a b c", "c d e"]


def test_6_each_row_of_a_table_stays_on_its_own_line():
    table = "3-4 100\n5.5 - 11 50\n18.5 - 22 40\n"

    assert chunk_texts(table, chunk_size=6, overlap=4) == [
        "3-4 100\n5.5 - 11 50",
        "5.5 - 11 50\n18.5 -",
        "11 50\n18.5 - 22 40",
    ]


@pytest.mark.parametrize("overlap", [-1, 3, 4])
def test_7_impossible_overlap_is_refused(overlap):
    with pytest.raises(ValueError):
        chunk_texts("a b c d e", chunk_size=3, overlap=overlap)
