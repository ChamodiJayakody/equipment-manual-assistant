"""The web backend. For now it only reports that it is running."""

from fastapi import FastAPI

app = FastAPI(title="Equipment manual assistant")


@app.get("/health")
def health() -> dict[str, str]:
    """Let a person, or a hosting service, check that the app is up."""
    return {"status": "running"}
