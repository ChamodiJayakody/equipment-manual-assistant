# Equipment manual assistant

Answers questions from industrial pump manuals and shows the page each answer
came from.

**Status:** the app works on your own computer, with a web page. Still to come: test
scores, improvements and an online demo.

## Run it on Windows

You need [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/),
open and running. Python runs inside Docker too, because Windows can block some
of the library files it needs. In PowerShell, inside the project folder:

```powershell
docker compose up -d --build --wait
```

The first time, this downloads about 500 MB for the Python code, plus the
database. Three parts are now running:

| Part | Address | What it does |
| --- | --- | --- |
| Web page (Streamlit), in `frontend/` | http://127.0.0.1:8501 | Takes the question and shows the answer |
| Backend (FastAPI), in `backend/` | http://127.0.0.1:8000/docs | Searches the manuals and asks the model |
| Database (PostgreSQL) | inside Docker | Stores the pieces of the manuals |

The web page only talks to the backend. The backend alone has the Gemini key and the
database. Load the manuals and add your key, as described below, before you ask a question.

Changes to the code work straight away. Run the command again only when
a `requirements.txt` or `Dockerfile` changes. `docker compose stop` stops
everything and keeps the data.

## Load the manuals into the database

First download the three PDFs from the [Manuals](#manuals) section.

```powershell
docker compose exec backend python load_manuals.py
```

The last line should say `Total: 266 chunks in the database`. The first run also
downloads the embedding model, about 90 MB.

## Search the manuals

This prints the five pieces of the manuals closest in meaning to a question:

```powershell
docker compose exec backend python search_manuals.py "Why is this pump overheating?"
```

## Ask a question

The answers are written by Gemini 3.5 Flash-Lite, a model that runs on Google's
computers, so you need a key:

1. Create a key in [Google AI Studio](https://aistudio.google.com/api-keys).
2. If you don't have a `.env` file yet, run `copy .env.example .env`.
3. Run `notepad .env`, put the key after `MODEL_API_KEY=`, and save. Git ignores
   this file, so the key stays on your computer.

After changing the key, run `docker compose up -d`. Then open
http://127.0.0.1:8501 and ask. You can also ask in PowerShell:

```powershell
docker compose exec backend python ask_manuals.py "Can I reuse the mechanical seal?"
```

The model sees only the five closest pieces of the manuals. It must name a page
for each fact, or say "I can't find this in the manuals." The code warns you if
the answer names a page that wasn't sent to the model. It can't tell whether the
page really says it, so open the page and check.

On the free tier, Google may use the questions and the manual text you send to
improve its products, so don't send anything private.

## Score the app

```powershell
docker compose exec backend python score.py
docker compose exec backend python score_answers.py
```

The first checks only the search: is the right page in the top five? The second asks
Gemini all 50 questions in `data/test_questions.csv`, then shows you each answer
next to the correct one to mark. It saves everything in `data/answers.csv`, so you
can stop with Ctrl+C and continue later. Git ignores that file, because the answers
can quote the manuals. To score again after a change, rename it first, for example to
`answers-1.csv`. You then mark only the answers that changed.

## Run the tests

```powershell
docker compose exec backend python -m pytest
docker compose exec frontend python -m pytest
```

## Check the text of a manual

This prints five random pages, to compare by eye with the real PDF. The two
numbers are the first and last page to read, and you can leave them out.

```powershell
docker compose exec backend python check_pages.py ../data/manuals/goulds-3656-3756.pdf 1 14
```

Page numbers count from the first page of the file, as a PDF viewer does. They
can differ from the numbers printed on the pages.

## Manuals

The PDFs are copyrighted, so they are not in this repository. Download each one
into `data/manuals/` and save it under the file name below, because the app uses
the file name as the manual's name.

| Manual | Save as | English pages |
| --- | --- | --- |
| [Berkeley frame-mounted pumps (BE839)](https://www.pentair.com/content/dam/extranet/web/nam/berkeley/manuals/be839-belt-driven-frame-mounted-centrifugal-pump-iom.pdf) | `berkeley-be839.pdf` | 1 to 30 |
| [Goulds 3656/3756 (IM190)](https://prod.xylem.com/siteassets/brand/goulds-water-technology/resources/manual/im190.pdf) | `goulds-3656-3756.pdf` | 1 to 14 |
| [Grundfos CR, CRI, CRN 1s-255](https://api.grundfos.com/literature/Grundfosliterature-6012970.pdf) | `grundfos-cr.pdf` | 1 to 52 |

## Why PDFium reads the PDFs

The first library tried, pypdf, lost most of the 2s in the Goulds manual: "212º F"
came out as "1º F" with invisible characters around the 1. PDFium reads the same
page correctly.
