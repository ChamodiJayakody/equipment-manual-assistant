# Equipment manual assistant

Answers questions from industrial pump manuals and shows the page each answer
came from.

**Status:** session 5 of 10. You can search the manuals by meaning, but the project does
not write answers yet.

## Run it on Windows

You need [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/),
open and running. Python runs inside Docker too, because Windows can block some
of the library files it needs. In PowerShell, inside the project folder:

```powershell
docker compose up -d --build --wait
```

The first time, this downloads about 500 MB for the Python code, plus the
database. Then open http://127.0.0.1:8000/health and you should see
`{"status":"running"}`. FastAPI also makes a documentation page at
http://127.0.0.1:8000/docs.

Changes to the code work straight away. Run the command again only when
`requirements.txt` or `Dockerfile` changes. `docker compose stop` stops
everything and keeps the data.

## Load the manuals into the database

First download the three PDFs from the [Manuals](#manuals) section.

```powershell
docker compose exec app python load_manuals.py
```

The last line should say `Total: 266 chunks in the database`. The first run also
downloads the embedding model, about 90 MB.

## Search the manuals

This prints the five pieces of the manuals closest in meaning to a question:

```powershell
docker compose exec app python search_manuals.py "Why is this pump overheating?"
```

## Run the tests

```powershell
docker compose exec app python -m pytest
```

## Check the text of a manual

This prints five random pages, to compare by eye with the real PDF. The two
numbers are the first and last page to read, and you can leave them out.

```powershell
docker compose exec app python check_pages.py data/manuals/goulds-3656-3756.pdf 1 14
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
