# Equipment manual assistant

Answers questions from industrial pump manuals and shows the page each answer
came from.

**Status:** session 4 of 10. The manuals are in the database as searchable pieces, but the
project does not answer questions yet.

## Run it on Windows

You need Python 3.11 or newer. In PowerShell, inside the project folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/health and you should see `{"status":"running"}`.
FastAPI also makes a documentation page at http://127.0.0.1:8000/docs.
Press Ctrl+C to stop the app.

## Load the manuals into the database

You need [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/),
open and running, and the three PDFs from the [Manuals](#manuals) section.

```powershell
copy .env.example .env
docker compose up -d --wait
.venv\Scripts\python load_manuals.py
```

The last line should say `Total: 266 chunks in the database`. The first run also
downloads the embedding model, about 90 MB. `docker compose stop` stops the
database and keeps its data.

## Run the tests

```powershell
.venv\Scripts\python -m pytest
```

The database tests are skipped if the database isn't running.

## Check the text of a manual

This prints five random pages, to compare by eye with the real PDF. The two
numbers are the first and last page to read, and you can leave them out.

```powershell
.venv\Scripts\python check_pages.py data\manuals\goulds-3656-3756.pdf 1 14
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
