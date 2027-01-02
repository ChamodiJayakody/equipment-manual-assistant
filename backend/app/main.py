"""The web backend: it takes a question and sends back an answer with its sources."""

from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints

from app.answer import page_label, write_answer
from app.chunker import Chunk
from app.database import connect
from app.manuals import MANUALS, page_link
from app.model import ModelError
from app.search import search

NO_MANUALS = (
    "No manuals are loaded yet. Run: docker compose exec backend python load_manuals.py"
)

app = FastAPI(title="Equipment manual assistant")


class Question(BaseModel):
    # A limit on the length stops one question from using up the free tier.
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
    ]


class Source(BaseModel):
    """A page named in the answer, and the pieces of it the model read."""

    manual: str
    page_number: int
    link: str
    texts: list[str]


class AnswerWithSources(BaseModel):
    text: str
    sources: list[Source]
    pages_are_valid: bool


@app.get("/health")
def health() -> dict[str, str]:
    """Let a person, or a hosting service, check that the app is up."""
    return {"status": "running"}


@app.post("/ask")
def ask(question: Question) -> AnswerWithSources:
    """Answer a question from the manuals, or say why that isn't possible."""
    chunks = find_chunks(question.text)
    try:
        answer = write_answer(question.text, chunks)
    except ModelError as error:
        raise HTTPException(503, str(error)) from error
    return AnswerWithSources(
        text=answer.text,
        sources=find_sources(answer.pages, chunks),
        pages_are_valid=answer.pages_are_valid,
    )


def find_chunks(question: str) -> list[Chunk]:
    """Search the manuals. Error 503 means that the app isn't ready."""
    try:
        with connect() as connection:
            results = search(connection, question)
    except psycopg.OperationalError as error:
        raise HTTPException(503, "The database isn't running.") from error
    except psycopg.errors.UndefinedTable as error:
        raise HTTPException(503, NO_MANUALS) from error
    if not results:
        raise HTTPException(503, NO_MANUALS)
    return [result.chunk for result in results]


def find_sources(pages: list[str], chunks: list[Chunk]) -> list[Source]:
    """Describe each page named in the answer once, in the order it is named."""
    sources = []
    for page in pages:
        on_page = [chunk for chunk in chunks if page_label(chunk) == page]
        if not on_page:
            continue
        manual, page_number = on_page[0].manual, on_page[0].page_number
        sources.append(
            Source(
                manual=MANUALS[manual].title,
                page_number=page_number,
                link=page_link(manual, page_number),
                texts=[chunk.text for chunk in on_page],
            )
        )
    return sources
