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
    conn = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    per = {key: n for key, n in conn.execute(
        f"SELECT c.key, (SELECT COUNT(*) FROM hadiths h WHERE h.collection_id = c.id AND {ORIGINAL_TEXT}) "
        "FROM collections c ORDER BY c.key")}
    per = {k: n for k, n in per.items() if n > 0}
    tradition = dict(conn.execute("SELECT key, COALESCE(tradition, 'sunni') FROM collections"))
    narrators = conn.execute("SELECT COUNT(*) FROM persons").fetchone()[0]
    date = conn.execute("SELECT MAX(substr(imported_at, 1, 10)) FROM sources").fetchone()[0]
    conn.close()
    return {"date": date, "books": len(per), "hadith": sum(per.values()), "narrators": narrators,
            "traditions": {t: {"books": sum(1 for k in per if tradition[k] == t),
                               "hadith": sum(n for k, n in per.items() if tradition[k] == t)}
                           for t in sorted(set(tradition[k] for k in per))},
            "per_book": per}


def main() -> None:
    db = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "src/isnady/assets/library.json"
    data = counts(db)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{out}: {data['books']} books, {data['hadith']:,} hadith, {data['narrators']:,} narrators")


if __name__ == "__main__":
    main()
