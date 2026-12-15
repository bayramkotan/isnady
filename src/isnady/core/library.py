"""The library's own numbers (0.8.25: "Her yerde sayılar eşit olacak. Kaynaklarımız sabit").

isnady, isnady-rs and isnady mobile show the same numbers on their home and in the status line: the hadith, books and
narrators of the library, the ready database of isnady-data, counted once by tools/library_counts.py into
assets/library.json. A hadith is one of its book's own text: it has a text in the book's Arabic edition (any text for
a book with no Arabic edition); a translation's numbers of its own (a hadith split in two, a number the Arabic edition
does not have) are not hadith of the book. What is installed is told beside it: "33 of the 43 books on this computer".

ORIGINAL_TEXT is the same rule as SQL, for what is counted in the database (the books' list, the grades, the
statistics), so a book shows the same number here as in the library.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "assets" / "library.json"

ARABIC = "('Arabic', 'ara', 'ar')"
# a hadith (aliased h) of its book's own text
ORIGINAL_TEXT = (f"EXISTS (SELECT 1 FROM texts t JOIN editions e ON e.id = t.edition_id WHERE t.hadith_id = h.id "
                 f"AND (e.language IN {ARABIC} OR NOT EXISTS (SELECT 1 FROM editions a "
                 f"WHERE a.collection_id = h.collection_id AND a.language IN {ARABIC})))")


@lru_cache(maxsize=1)
def numbers() -> dict:
    """{"date", "books", "hadith", "narrators", "traditions": {tradition: {"books", "hadith"}}, "per_book": {key: n}}"""
    try:
        return json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"date": None, "books": 0, "hadith": 0, "narrators": 0, "traditions": {}, "per_book": {}}


def installed(keys) -> int:
    """How many of the library's books are among these book keys."""
    per = numbers()["per_book"]
    return sum(1 for k in set(keys) if k in per)
