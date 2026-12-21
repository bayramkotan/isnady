"""The library's own numbers, the same in isnady, isnady-rs and isnady mobile (0.8.25).

Read from the ready database of isnady-data (isnady.db, or the zip tools/publish_database.py makes): for each hadith
book, the hadith of the book's own text, a hadith with a text in the book's Arabic edition (any text for a book that
has no Arabic edition). A translation brings numbers of its own (a hadith split in two, a number the Arabic edition
does not have), kept as hadith rows with the translation alone; they are not counted. The narrators are the persons
of the rijal works.

    python tools/library_counts.py path/to/isnady.db [src/isnady/assets/library.json]

isnady shows these numbers on its home and in the status line whatever is installed, with how many of the books are
on this computer; tools/gen_tables.py gives the same file to isnady-rs, and isnady mobile carries a copy.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ARABIC = "('Arabic', 'ara', 'ar')"
ORIGINAL_TEXT = (f"EXISTS (SELECT 1 FROM texts t JOIN editions e ON e.id = t.edition_id WHERE t.hadith_id = h.id "
                 f"AND (e.language IN {ARABIC} OR NOT EXISTS (SELECT 1 FROM editions a "
                 f"WHERE a.collection_id = h.collection_id AND a.language IN {ARABIC})))")


def counts(db: Path) -> dict:
    """The hadith collections (books, hadith, per_book, traditions) and, apart, the works beyond them on their shelves
    (works: books, reports, per shelf; per_work) — a database made before the shelves (no collection_groups) has
    hadith collections only (2026-12-21)."""
    conn = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    every = {key: n for key, n in conn.execute(
        f"SELECT c.key, (SELECT COUNT(*) FROM hadiths h WHERE h.collection_id = c.id AND {ORIGINAL_TEXT}) "
        "FROM collections c ORDER BY c.key")}
    every = {k: n for k, n in every.items() if n > 0}
    has_groups = conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'collection_groups'").fetchone()
    shelf = dict(conn.execute("SELECT c.key, g.kind FROM collections c JOIN collection_groups g ON g.collection_id = c.id")) \
        if has_groups else {}
    tradition = dict(conn.execute("SELECT key, COALESCE(tradition, 'sunni') FROM collections"))
    narrators = conn.execute("SELECT COUNT(*) FROM persons").fetchone()[0]
    date = conn.execute("SELECT MAX(substr(imported_at, 1, 10)) FROM sources").fetchone()[0]
    conn.close()
    per = {k: n for k, n in every.items() if shelf.get(k, "hadith") == "hadith"}
    per_work = {k: n for k, n in every.items() if shelf.get(k, "hadith") != "hadith"}
    shelves: dict = {}
    for k, n in per_work.items():
        box = shelves.setdefault(shelf[k], {"books": 0, "reports": 0})
        box["books"] += 1
        box["reports"] += n
    return {"date": date, "books": len(per), "hadith": sum(per.values()), "narrators": narrators,
            "traditions": {t: {"books": sum(1 for k in per if tradition[k] == t),
                               "hadith": sum(n for k, n in per.items() if tradition[k] == t)}
                           for t in sorted(set(tradition[k] for k in per))},
            "works": {"books": len(per_work), "reports": sum(per_work.values()), "shelves": dict(sorted(shelves.items()))},
            "per_book": per, "per_work": per_work}


def main() -> None:
    db = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "src/isnady/assets/library.json"
    data = counts(db)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{out}: {data['books']} books, {data['hadith']:,} hadith, {data['narrators']:,} narrators; "
          f"{data['works']['books']} works, {data['works']['reports']:,} reports")


if __name__ == "__main__":
    main()
