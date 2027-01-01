"""Send a question to the hosted language model and return what it writes."""

import os

from dotenv import load_dotenv
from google import genai

MODEL_NAME = "gemini-3.5-flash-lite"
TIMEOUT_SECONDS = 60


def ask_model(instructions: str, message: str) -> str:
    """Return the model's reply to the message.

    The instructions are the rules the model must follow. Raise RuntimeError if
    the key is missing, or if the model stops before it finishes.
    """
    client = genai.Client(api_key=read_api_key())
    reply = client.interactions.create(
        model=MODEL_NAME,
        system_instruction=instructions,
        input=message,
        generation_config={"thinking_level": "low"},
        # Each question stands alone, so Google needn't keep the conversation.
        store=False,
        timeout=TIMEOUT_SECONDS,
    )
    if reply.status != "completed" or not reply.output_text:
        raise RuntimeError(f"The model didn't finish its answer: {reply.status}")
    return reply.output_text


def read_api_key() -> str:
    """Read the key from .env. The key itself must never be in the code."""
    load_dotenv()
    api_key = os.environ.get("MODEL_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Put your key after MODEL_API_KEY= in the .env file")
    return api_key