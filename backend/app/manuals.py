"""The manuals' full names, and where to read them online."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Manual:
    title: str
    url: str


# The names on the left are the file names in data/manuals, without .pdf.
MANUALS = {
    "berkeley-be839": Manual(
        "Berkeley frame-mounted pumps (BE839)",
        "https://www.pentair.com/content/dam/extranet/web/nam/berkeley/manuals/"
        "be839-belt-driven-frame-mounted-centrifugal-pump-iom.pdf",
    ),
    "goulds-3656-3756": Manual(
        "Goulds 3656/3756 (IM190)",
        "https://prod.xylem.com/siteassets/brand/goulds-water-technology/"
        "resources/manual/im190.pdf",
    ),
    "grundfos-cr": Manual(
        "Grundfos CR, CRI, CRN 1s-255",
        "https://api.grundfos.com/literature/Grundfosliterature-6012970.pdf",
    ),
}


def page_link(manual: str, page_number: int) -> str:
    """Return a link that opens the manual at the page, where browsers allow it."""
    return f"{MANUALS[manual].url}#page={page_number}"
