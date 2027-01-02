"""The web page. It sends each question to the backend and shows the answer."""

import os

import httpx2
import streamlit as st

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")
TIMEOUT_SECONDS = 120


def main() -> None:
    st.set_page_config(page_title="Equipment manual assistant", page_icon="🔧")
    st.title("Equipment manual assistant")
    st.write(
        "Ask about the Berkeley, Goulds or Grundfos pumps. Each answer names the"
        " pages of the manual to check."
    )

    with st.form("question"):
        question = st.text_input(
            "Your question",
            placeholder="Can I reuse the mechanical seal?",
            max_chars=500,
        )
        asked = st.form_submit_button("Ask", type="primary")
    st.caption("Questions go to Google's Gemini, so don't type anything private.")

    if not asked:
        return
    if not question.strip():
        st.info("Type a question first.")
        return

    with st.spinner("Reading the manuals..."):
        answer, problem = ask_backend(question)
    if problem:
        st.error(problem)
    else:
        show_answer(answer)


def ask_backend(question: str) -> tuple[dict | None, str | None]:
    """Return the answer and no problem, or no answer and the problem."""
    try:
        response = httpx2.post(
            f"{API_URL}/ask", json={"text": question}, timeout=TIMEOUT_SECONDS
        )
    except httpx2.TimeoutException:
        return None, "This is taking too long. Please try again."
    except httpx2.TransportError:
        return None, "The app is still starting. Wait a few seconds and try again."
    if response.status_code == 503:
        return None, response.json()["detail"]
    if response.status_code != 200:
        return None, "Something went wrong. Please try again."
    return response.json(), None


def show_answer(answer: dict) -> None:
    st.subheader("Answer")
    st.write(answer["text"])
    if not answer["pages_are_valid"]:
        st.warning(
            "This answer names no page, or a page the model didn't read. Don't"
            " trust it until you have checked the manual yourself."
        )
    if not answer["sources"]:
        return

    st.subheader("Pages to check")
    for source in answer["sources"]:
        st.link_button(
            f"{source['manual']}, page {source['page_number']}", source["link"]
        )
        with st.expander(f"What the model read from page {source['page_number']}"):
            for text in source["texts"]:
                st.text(text)


main()
