import pytest

from app.answer import NOT_FOUND, build_message, check_answer, write_answer
from app.chunker import Chunk
from app.model import read_api_key

SEAL = Chunk(manual="goulds", page_number=9, text="Discard seal assembly.")
GLAND = Chunk(manual="berkeley", page_number=19, text="Loosen the gland nuts.")


def test_message_holds_the_question_and_every_labelled_chunk():
    message = build_message("Can I reuse the seal?", [SEAL, GLAND])

    assert "[goulds, page 9]\nDiscard seal assembly." in message
    assert "[berkeley, page 19]\nLoosen the gland nuts." in message
    assert message.endswith("Question: Can I reuse the seal?")


def test_answer_names_a_page_we_sent():
    def pretend_model(instructions, message):
        return "No, discard it [goulds, page 9]. Use a new one [goulds, page 9]."

    answer = write_answer("Can I reuse the seal?", [SEAL, GLAND], pretend_model)

    assert answer.pages == ["[goulds, page 9]"]
    assert answer.pages_are_valid


@pytest.mark.parametrize(
    "reply",
    [
        "No, discard it.",
        "No, discard it [goulds, page 12].",
        "No, discard it [goulds, page 9] [grundfos, page 9].",
        "No, discard it [Page 9 of goulds].",
    ],
)
def test_missing_or_unknown_pages_are_not_valid(reply):
    assert not check_answer(reply, [SEAL, GLAND]).pages_are_valid


@pytest.mark.parametrize("reply", [NOT_FOUND, "I can\u2019t find this in the manuals.\n"])
def test_not_found_needs_no_page(reply):
    answer = check_answer(reply, [SEAL])

    assert answer.text == NOT_FOUND
    assert answer.pages == []
    assert answer.pages_are_valid


def test_without_chunks_the_model_is_not_asked():
    def pretend_model(instructions, message):
        pytest.fail("The model should not be asked")

    assert write_answer("Any question", [], pretend_model).text == NOT_FOUND


def test_missing_key_gives_a_clear_message(monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "")

    with pytest.raises(RuntimeError, match="MODEL_API_KEY"):
        read_api_key()