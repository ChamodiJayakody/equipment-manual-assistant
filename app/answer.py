"""Write an answer from chunks of the manuals, and check the pages it names."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from app.chunker import Chunk
from app.model import ask_model

NOT_FOUND = "I can't find this in the manuals."

INSTRUCTIONS = f"""\
You answer questions about industrial pumps for maintenance workers.

Rules:
- Use only the manual pages in the message. Don't use anything else you know.
- After each fact, copy the label of the page it came from, exactly as written,
  such as [some-manual, page 4]. Give each page its own label.
- The pages can come from different pumps. Say which manual a fact is about.
- If the pages don't answer the question, reply with only this sentence:
  {NOT_FOUND}
- Keep the answer short and in simple English.
"""


@dataclass(frozen=True)
class Answer:
    """An answer, and the page labels it names.

    pages_are_valid is False if the answer names a page we didn't send, or
    states something without naming any page.
    """

    text: str
    pages: list[str]
    pages_are_valid: bool


def write_answer(
    question: str,
    chunks: list[Chunk],
    ask: Callable[[str, str], str] = ask_model,
) -> Answer:
    """Answer the question using only the chunks.

    Tests pass their own `ask`, so that they don't need a key or the internet.
    """
    if not chunks:
        return Answer(NOT_FOUND, [], True)
    reply = ask(INSTRUCTIONS, build_message(question, chunks))
    return check_answer(reply, chunks)


def page_label(chunk: Chunk) -> str:
    """Name the page a chunk came from, such as [goulds-3656-3756, page 9]."""
    return f"[{chunk.manual}, page {chunk.page_number}]"


def build_message(question: str, chunks: list[Chunk]) -> str:
    """Put the labelled chunks first, and the question after them."""
    pages = "\n\n".join(f"{page_label(chunk)}\n{chunk.text}" for chunk in chunks)
    return f"Manual pages:\n\n{pages}\n\nQuestion: {question}"


def check_answer(reply: str, chunks: list[Chunk]) -> Answer:
    """Check that every page named in the reply is one of the pages we sent."""
    # \u2019 is the curly apostrophe, which some models write in "can't".
    text = reply.strip().replace("\u2019", "'")
    if text == NOT_FOUND:
        return Answer(text, [], True)

    # Find everything in square brackets that mentions a page, without repeats.
    named = re.findall(r"\[[^\]]*page[^\]]*\]", text, flags=re.IGNORECASE)
    pages = list(dict.fromkeys(named))
    sent = {page_label(chunk) for chunk in chunks}
    return Answer(text, pages, bool(pages) and set(pages) <= sent)