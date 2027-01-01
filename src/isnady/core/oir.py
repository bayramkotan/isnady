"""Each book's work in openislamicrepo (OIR), Kotan Tech's open catalog of Islamic works: its permanent ID
(oir-000023) and its page (https://openislamicrepo.com/oir-000023).

The table is assets/oir.json: isnady's book keys (isnady-data's catalog: the hadith books, the works beyond them, the
library) matched on the Arabic title and the author's year of death against OIR's catalog, the uncertain ones checked
by hand (0.8.58, Bayram 2026-12-27: "tum kitaplari/datalari OIR ID ile beraber (hatta linki ile beraber) ver"). A book
OIR does not have yet has none. The IDs of single hadith and of narrators wait until OIR defines their form.
"""

import json
from functools import lru_cache
from importlib import resources

URL = "https://openislamicrepo.com/{id}"


@lru_cache(maxsize=1)
def table() -> dict:
    try:
        return json.loads(resources.files("isnady.assets").joinpath("oir.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"books": {}}


def of(key: str | None) -> str | None:
    """The OIR work ID of a book (its isnady key), or None."""
    if not key:
        return None
    books = table().get("books", {})
    return books.get(key) or books.get(key.replace("_", "-")) or books.get(key.replace("-", "_"))


def url(oir_id: str | None) -> str | None:
    return URL.format(id=oir_id) if oir_id else None


def record(oir_id: str) -> str:
    """The work's record in the openislamicrepo repository on GitHub."""
    return f"https://github.com/openislamicrepo/openislamicrepo/blob/main/catalog/works/{oir_id[4:7]}/{oir_id}.json"


def pair(key: str | None) -> dict:
    """{"oir": ID or None, "oir_url": its page or None}, for --json and the like."""
    i = of(key)
    return {"oir": i, "oir_url": url(i)}


def all_books() -> list[tuple[str, str | None]]:
    return sorted(table().get("books", {}).items())
