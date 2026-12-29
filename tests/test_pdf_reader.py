import pytest
from fpdf import FPDF

from app.pdf_reader import Page, clean_text, read_pages


@pytest.fixture
def pump_manual(tmp_path):
    """A three-page PDF whose last page has no text."""
    pdf = FPDF()
    pdf.set_font("Helvetica")
    for text in ["Safety first", "Pump overheating"]:
        pdf.add_page()
        pdf.cell(text=text)
    pdf.add_page()

    path = tmp_path / "pump-manual.pdf"
    pdf.output(str(path))
    return path


def test_each_page_keeps_its_manual_and_number(pump_manual):
    assert read_pages(pump_manual) == [
        Page(manual="pump-manual", number=1, text="Safety first"),
        Page(manual="pump-manual", number=2, text="Pump overheating"),
        Page(manual="pump-manual", number=3, text=""),
    ]


def test_page_numbers_stay_right_when_the_first_page_is_skipped(pump_manual):
    pages = read_pages(pump_manual, first_page=2, last_page=2)

    assert pages == [Page(manual="pump-manual", number=2, text="Pump overheating")]


@pytest.mark.parametrize("first_page, last_page", [(0, 2), (3, 2), (1, 4)])
def test_impossible_page_range_is_refused(pump_manual, first_page, last_page):
    with pytest.raises(ValueError, match="has 3 pages"):
        read_pages(pump_manual, first_page, last_page)


def test_clean_text_restores_hyphens_and_line_endings():
    assert clean_text("Check the align\x02ment.\r\nStop.\r\n") == (
        "Check the align-ment.\nStop."
    )
