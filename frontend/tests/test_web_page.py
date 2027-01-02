import httpx2
import pytest
from streamlit.testing.v1 import AppTest

ANSWER = {
    "text": "No, discard it [goulds-3656-3756, page 9].",
    "sources": [
        {
            "manual": "Goulds 3656/3756 (IM190)",
            "page_number": 9,
            "link": "https://example.com/manual.pdf#page=9",
            "texts": ["Discard seal assembly."],
        }
    ],
    "pages_are_valid": True,
}


@pytest.fixture
def ask(monkeypatch):
    """Ask a question on the page, with a pretend backend that replies."""

    def ask(question, status_code=200, reply=ANSWER, error=None):
        def pretend_post(url, json, timeout):
            if error:
                raise error
            return httpx2.Response(status_code, json=reply)

        monkeypatch.setattr(httpx2, "post", pretend_post)
        page = AppTest.from_file("../web_page.py", default_timeout=30).run()
        page.text_input[0].input(question)
        page.button[0].click().run()
        assert not page.exception
        return page

    return ask


def test_answer_and_its_page_are_shown(ask):
    page = ask("Can I reuse the seal?")

    assert ANSWER["text"] in [text.value for text in page.markdown]
    assert page.expander[0].label == "What the model read from page 9"
    assert page.text[0].value == "Discard seal assembly."
    assert not page.warning
    assert not page.error


def test_answer_without_a_valid_page_gets_a_warning(ask):
    page = ask("Seal?", reply={**ANSWER, "sources": [], "pages_are_valid": False})

    assert "Don't trust it" in page.warning[0].value


def test_backend_problem_is_shown(ask):
    page = ask("Seal?", status_code=503, reply={"detail": "Gemini isn't answering."})

    assert page.error[0].value == "Gemini isn't answering."


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (httpx2.ConnectError("no"), "still starting"),
        (httpx2.ReadTimeout("slow"), "too long"),
    ],
)
def test_unreachable_backend_gives_a_clear_message(ask, error, expected):
    assert expected in ask("Seal?", error=error).error[0].value


def test_empty_question_asks_for_one(ask):
    assert ask("  ").info[0].value == "Type a question first."
