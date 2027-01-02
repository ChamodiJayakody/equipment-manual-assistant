import psycopg
import pytest
from fastapi.testclient import TestClient

from app import main
from app.answer import Answer
from app.chunker import Chunk
from app.manuals import MANUALS
from app.model import ModelError, explain_error
from app.search import SearchResult

SEAL = Chunk("goulds-3656-3756", 9, "Discard seal assembly.")
SEAL_TOO = Chunk("goulds-3656-3756", 9, "Fit a new seal.")
GLAND = Chunk("berkeley-be839", 19, "Loosen the gland nuts.")


class PretendConnection:
    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False


@pytest.fixture
def client(monkeypatch):
    """A backend where the search and the model are pretend ones."""
    results = [SearchResult(chunk, 0.5) for chunk in (SEAL, GLAND, SEAL_TOO)]
    monkeypatch.setattr(main, "connect", PretendConnection)
    monkeypatch.setattr(main, "search", lambda connection, question: results)
    answer = Answer("No [goulds-3656-3756, page 9].", ["[goulds-3656-3756, page 9]"], True)
    monkeypatch.setattr(main, "write_answer", lambda question, chunks: answer)
    return TestClient(main.app)


def test_answer_comes_with_a_link_and_the_text_of_its_page(client):
    response = client.post("/ask", json={"text": "Can I reuse the seal?"})

    assert response.status_code == 200
    assert response.json() == {
        "text": "No [goulds-3656-3756, page 9].",
        "sources": [
            {
                "manual": "Goulds 3656/3756 (IM190)",
                "page_number": 9,
                "link": MANUALS["goulds-3656-3756"].url + "#page=9",
                "texts": ["Discard seal assembly.", "Fit a new seal."],
            }
        ],
        "pages_are_valid": True,
    }


@pytest.mark.parametrize("text", ["", "   ", "x" * 501])
def test_empty_and_very_long_questions_are_refused(client, text):
    assert client.post("/ask", json={"text": text}).status_code == 422


def test_model_problem_is_explained(client, monkeypatch):
    def broken(question, chunks):
        raise ModelError("Gemini isn't answering.")

    monkeypatch.setattr(main, "write_answer", broken)

    response = client.post("/ask", json={"text": "Can I reuse the seal?"})

    assert response.status_code == 503
    assert response.json()["detail"] == "Gemini isn't answering."


def test_database_problem_is_explained(client, monkeypatch):
    def broken():
        raise psycopg.OperationalError

    monkeypatch.setattr(main, "connect", broken)

    response = client.post("/ask", json={"text": "Can I reuse the seal?"})

    assert response.status_code == 503
    assert "database" in response.json()["detail"]


def test_missing_manuals_are_explained(client, monkeypatch):
    monkeypatch.setattr(main, "search", lambda connection, question: [])

    response = client.post("/ask", json={"text": "Can I reuse the seal?"})

    assert response.status_code == 503
    assert "load_manuals.py" in response.json()["detail"]


class GoogleError(Exception):
    def __init__(self, status_code, message=""):
        super().__init__(message)
        self.status_code = status_code


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (GoogleError(429), "limit"),
        (GoogleError(400, "API key not valid."), "key"),
        (GoogleError(403), "key"),
        (GoogleError(500), "isn't answering"),
        (TimeoutError(), "isn't answering"),
    ],
)
def test_google_errors_become_clear_sentences(error, expected):
    assert expected in explain_error(error)
