# Equipment manual assistant

Answers questions from industrial pump manuals and shows the page each answer
came from.

**Status:** session 1 of 10. The project runs, but it does not answer questions yet.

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

## Run the tests

```powershell
.venv\Scripts\python -m pytest
```

## Manuals

The PDFs are copyrighted, so they are not in this repository. Download them into
`data/manuals/`:

- [Berkeley frame-mounted centrifugal pumps (BE839)](https://www.pentair.com:443/content/dam/extranet/web/nam/berkeley/manuals/be839-belt-driven-frame-mounted-centrifugal-pump-iom.pdf)
- [Goulds 3656/3756 (IM190)](https://prod.xylem.com/siteassets/brand/goulds-water-technology/resources/manual/im190.pdf)
- [Grundfos CR, CRN 95-255](https://api.grundfos.com/literature/Grundfosliterature-6012970.pdf), English pages 5 to 32
