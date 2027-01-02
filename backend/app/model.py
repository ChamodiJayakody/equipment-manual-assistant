"""Send a question to the hosted language model and return what it writes."""

import os

from dotenv import load_dotenv
from google import genai

MODEL_NAME = "gemini-3.5-flash-lite"
TIMEOUT_SECONDS = 60

CHECK_THE_KEY = (
    "Check the key after MODEL_API_KEY= in the .env file,"
    " then run: docker compose up -d"
)


class ModelError(RuntimeError):
    """The model gave no answer. The message says why, in words for the user."""


def ask_model(instructions: str, message: str) -> str:
    """Return the model's reply to the message.

    The instructions are the rules the model must follow. Raise ModelError if the
    key is missing, the model can't be reached, or it stops before it finishes.
    """
    client = genai.Client(api_key=read_api_key())
    try:
        reply = client.interactions.create(
            model=MODEL_NAME,
            system_instruction=instructions,
            input=message,
            generation_config={"thinking_level": "low"},
            # Each question stands alone, so Google needn't keep the conversation.
            store=False,
            timeout=TIMEOUT_SECONDS,
        )
    except Exception as error:
        # Google's library has no public name for these errors, so catch them all.
        raise ModelError(explain_error(error)) from error
    if reply.status != "completed" or not reply.output_text:
        raise ModelError("Gemini didn't finish its answer. Please try again.")
    return reply.output_text


def read_api_key() -> str:
    """Read the key from .env. The key itself must never be in the code."""
    load_dotenv()
    api_key = os.environ.get("MODEL_API_KEY", "").strip()
    if not api_key:
        raise ModelError(f"The Gemini key is missing. {CHECK_THE_KEY}")
    return api_key


def explain_error(error: Exception) -> str:
    """Turn an error from Google into a sentence that says what to do."""
    status = getattr(error, "status_code", None)
    if status == 429:
        return "Gemini's usage limit is reached for now. Wait a minute and try again."
    if status in (401, 403) or "API key" in str(error):
        return f"Gemini didn't accept the key. {CHECK_THE_KEY}"
    return "Gemini isn't answering right now. Please try again in a minute."
