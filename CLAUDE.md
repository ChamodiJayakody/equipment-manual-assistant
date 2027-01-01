# Equipment manual assistant

An app that answers questions from PDF manuals and shows the manual name and
page number for every answer. Built to learn AI engineering and to show in job
interviews.

## Choices

- Equipment: industrial pumps
- Python, FastAPI, Streamlit
- PostgreSQL with pgvector
- Sentence Transformers for embeddings
- A hosted model API for answers
- Docker for the database and for running Python

## How to work

- Do one session at a time and stop at the end of each.
- Before writing code, explain the plan simply and wait for my OK.
- Keep functions small and add tests for the important ones.
- Don't write the chunking function or the scoring script. Let me try first,
  then review my code.
- Don't write the 50 test questions. I write them from the manuals.
- After each session, ask me 3 interview-style questions about the code and tell
  me honestly where my answers are weak.
- Keep API keys in a .env file and never commit it.
- Link to the manuals. Never commit the PDFs.
