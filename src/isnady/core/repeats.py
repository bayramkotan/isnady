"""A hadith's repetitions in its own book (isnady-mobile 0.4.2, here 0.8.14).

The Turkish al-Bukhari ends 743 hadith with a bare "Tekrar:", the numbers after it lost in the source. assets/repeats.json
holds where each hadith comes again in the book (3,442 of them), read from the Bengali edition of the same book
(isnady-mobile's tools/repeats.py); the window shows them as links in place of the bare word. The text of the book is
not changed.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

BARE = re.compile(r"\s*Tekrar:\s*$")


@lru_cache(maxsize=1)
def _table() -> dict:
    path = Path(__file__).resolve().parents[1] / "assets" / "repeats.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def of(book: str, number) -> list[int]:
    """The other numbers of this hadith in its book ([] when none is known)."""
    return list(_table().get(book, {}).get(str(number).strip(), []))


def strip_bare(text: str) -> str:
    """The text without a bare "Tekrar:" at its end."""
    return BARE.sub("", text or "")
