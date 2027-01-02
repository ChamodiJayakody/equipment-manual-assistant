import pytest

import score_answers
from app.answer import NOT_FOUND, Answer
from app.chunker import Chunk
from app.model import CHECK_THE_KEY, ModelError
from app.search import SearchResult


@pytest.fixture(autouse=True)
def waits(monkeypatch, tmp_path):
    """Save to a temporary file, and note the waits instead of waiting."""
    waits = []
    monkeypatch.setattr(score_answers, "ANSWERS_FILE", tmp_path / "answers.csv")
    monkeypatch.setattr(score_answers.time, "sleep", waits.append)
    return waits


def question(**changes):
    row = {"type": "clear", "question": "Reuse the seal?", "manual": "goulds"}
    return row | {"page": "9", "correct_answer": "No."} | changes


def answered(**changes):
    row = question(answer="No.", named_pages="[goulds, page 9]", pages_are_valid="yes")
    return row | {"sent_right_page": "yes", "seconds": "2.0", "mark": "right"} | changes


def pretend_app(monkeypatch, answer):
    chunk = Chunk("goulds", 9, "Discard seal assembly.")
    monkeypatch.setattr(
        score_answers, "search", lambda connection, text: [SearchResult(chunk, 0.9)]
    )
    monkeypatch.setattr(score_answers, "write_answer", lambda text, chunks: answer)


def test_an_answer_waits_for_your_mark(monkeypatch):
    pretend_app(monkeypatch, Answer("No [goulds, page 9].", ["[goulds, page 9]"], True))

    saved = score_answers.answer_question(None, question())

    assert saved["mark"] == ""
    assert saved["sent_right_page"] == "yes"
    assert saved["named_pages"] == "[goulds, page 9]"


def test_the_fixed_refusal_is_marked_by_itself(monkeypatch):
    pretend_app(monkeypatch, Answer(NOT_FOUND, [], True))

    assert score_answers.answer_question(None, question())["mark"] == "refused"


def test_a_busy_model_is_asked_again_after_a_wait(waits):
    replies = [ModelError("Limit reached."), {"answer": "No."}]

    def ask():
        reply = replies.pop(0)
        if isinstance(reply, ModelError):
            raise reply
        return reply

    assert score_answers.try_again(ask) == {"answer": "No."}
    assert waits == [score_answers.RETRY_SECONDS]


@pytest.mark.parametrize(
    "message, expected_waits",
    [("Limit reached.", score_answers.TRIES - 1), (CHECK_THE_KEY, 0)],
)
def test_it_stops_if_waiting_does_not_help(waits, message, expected_waits):
    def ask():
        raise ModelError(message)

    with pytest.raises(ModelError):
        score_answers.try_again(ask)
    assert len(waits) == expected_waits


def test_saved_answers_are_read_back_and_not_asked_again():
    score_answers.save_rows([answered(answer="No, don\u2019t.\nFit a new one."), question()])

    first, second = score_answers.read_rows(score_answers.ANSWERS_FILE)

    assert first["answer"] == "No, don\u2019t.\nFit a new one."
    assert second["answer"] == ""
    score_answers.ask_questions([first])  # Would need the database if it asked.


def test_only_an_unchanged_answer_keeps_its_earlier_mark(monkeypatch):
    score_answers.save_rows([answered(answer="No.", mark="right")])
    score_answers.ANSWERS_FILE.rename(score_answers.ANSWERS_FILE.parent / "answers-1.csv")
    same, changed = answered(answer="No.", mark=""), answered(answer="Yes.", mark="")

    score_answers.copy_earlier_marks([same, changed])

    assert (same["mark"], changed["mark"]) == ("right", "")


def test_a_made_up_answer_cannot_be_marked_right(monkeypatch):
    letters = iter(["r", "w"])
    monkeypatch.setattr("builtins.input", lambda text: next(letters))

    assert score_answers.ask_mark("not_found") == "wrong"


def test_the_two_mistakes_are_counted_apart(capsys):
    score_answers.print_score(
        [
            answered(),
            answered(mark="wrong"),
            answered(mark="refused", named_pages="", sent_right_page="no"),
            answered(type="not_found", manual="", page="", mark="refused", named_pages=""),
            answered(type="not_found", manual="", page="", mark="wrong", named_pages=""),
        ]
    )

    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    assert "Right answer: 1" in lines
    assert "Wrong answer: 1" in lines
    assert lines.count("Said it can't find it: 1") == 2
    assert "Named the right page: 2" in lines
    assert "Made up an answer: 1" in lines
    assert "The search didn't find the right page." in lines
