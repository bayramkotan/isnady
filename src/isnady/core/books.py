"""The imported hadith collections as the reader sees them: in a fixed order, Sunni first and Shia after them,
and only the ones he keeps active.

  order      the six books, the Muwatta, the Musnad and al-Darimi first (in their classical order), then the
             others by name — a name read without its leading apostrophe or article ('Uyun → Uyun, al-Kafi → Kafi);
             Shia collections after all Sunni ones, al-Kafi first.
  active     a book can be switched off in Settings → Books (`books.disabled`): it stays in the database but is
             left out of searches, book lists and statistics until switched on again.
  editions   a second edition of a book isnady-data already has (Sahih al-Bukhari of the LK corpus, of Open Hadith
             Data, of sunnah.com …: key "bukhari-lk", "bukhari-ohd") is off until switched on (`books.enabled`), so
             each book is searched, listed and counted once; it stays in Settings → Books to be switched on.

Qt-free: the window, the command line and the statistics read the same list.
"""

from __future__ import annotations

import re
import sqlite3

from isnady import config
from isnady.core.i18n import N_

TRADITIONS = (("sunni", N_("Sunni")), ("shia", N_("Shia")), ("zaydi", N_("Zaydi")), ("ibadi", N_("Ibadi")),
              ("other", N_("Other")))
TRADITIONS_KEYS = tuple(t for t, _l in TRADITIONS)
# a hadith collection (c: collections): not one of the works beyond them on their shelves (collection_groups,
# 2026-12-21) — the grades, the statistics and the library count these alone
HADITH_SHELF = "NOT EXISTS (SELECT 1 FROM collection_groups g WHERE g.collection_id = c.id AND g.kind <> 'hadith')"
CANON = {"sunni": ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik", "ahmad", "darimi"],
         "shia": ["kafi", "faqih", "tahdhib", "istibsar"]}
# the well-known collections after the canon, before the rest by name (0.8.47, TODO "kitap sırası": the important
# books first, the little-known juz', fawa'id and amali last): the books readers learn from, then the great sahih,
# sunan, musannaf, mu'jam and musnad collections
KNOWN = {"sunni": ["riyad", "bulugh", "mishkat", "nawawi", "qudsi", "adab", "shamail", "dehlawi", "nasai-kubra",
                   "ibn-hibban", "ibn-khuzayma", "mustadrak", "sunan-kubra", "daraqutni", "musannaf-ibn-abi-shayba",
                   "musannaf-abd-al-razzaq", "tabarani-kabir", "tabarani-awsat", "tabarani-saghir", "abu-yala",
                   "bazzar", "abu-awana", "tayalisi", "humaydi", "said-ibn-mansur", "ibn-rahawayh", "abd-ibn-humayd",
                   "musnad-shafii", "mukhtara", "bayhaqi-marifa", "bayhaqi-saghir", "ibn-al-jarud", "ibn-al-jad",
                   "jami-mamar", "musnad-shihab", "matalib-aliya", "ithaf-khiyara", "kashf-al-astar"],
         "shia": ["amali-saduq", "khisal", "tawhid", "uyun", "maani", "thawab", "amali-mufid", "kamil-ziyarat",
                  "ghayba-numani", "ghayba-tusi"]}


def sort_name(name: str) -> str:
    """A title as it is alphabetised: no leading quote marks or 'ayn signs, no article (al-, an-, as- …)."""
    n = re.sub(r"^[\s'‘’`ʿʾ\"]+", "", name or "").lower()
    n = re.sub(r"^(al|an|as|ash|at|ad|adh|ar|az|az-z)[- ]", "", n)
    return re.sub(r"^[\s'‘’`ʿʾ\"]+", "", n)


def _key(row: dict, read: set | None = None) -> tuple:
    """The hadith collections first, road by road; then the works beyond them, shelf by shelf (2026-12-21). In a
    road (0.8.47): the canon (the six books, the Muwatta, the Musnad, al-Darimi; al-Kafi and the three after it),
    the well-known collections (KNOWN), the rest by name — and when `read` is given (the keys of the books with a
    translation in the interface language), the books the reader can read before those he cannot, each part in
    that order: a Turkish reader is not shown first a book that has no Turkish."""
    from isnady.core.catalog import KIND_ORDER

    kind = row.get("kind") or "hadith"
    shelf = KIND_ORDER.index(kind) if kind in KIND_ORDER else len(KIND_ORDER)
    road = row.get("road") or row["tradition"]
    roads = [t for t, _l in TRADITIONS]
    order = roads.index(road) if road in roads else len(roads)
    canon = CANON.get(row["tradition"], []) if kind == "hadith" else []
    known = KNOWN.get(row["tradition"], []) if kind == "hadith" else []
    key = row["key"]
    # a second edition ("bukhari-lk") beside its book; a book of its own ("nasai-kubra") is not al-Nasa'i's Sunan
    base = key.split("-")[0] if key not in canon and second_edition(key) else key
    rank = canon.index(base) if base in canon else len(canon) + (known.index(key) if key in known else len(known))
    unread = 0 if read is None or key in read else 1
    return shelf, order, unread, rank, sort_name(row.get("source_name") or row["name"]), key


def read_keys(conn: sqlite3.Connection) -> set | None:
    """The books with a translation in the interface language (view.ui_language), for the order of the books; None
    for Arabic (every book is read in it) and when nothing is known of the translations."""
    from isnady.core import language
    from isnady.core.i18n import LANGUAGES

    code = language.ui_language()
    if code == "ar":
        return None
    name = LANGUAGES.get(code, ("", "English", False))[1]
    return {k for k, have in languages_of(conn).items() if name in have}


def languages_of(conn: sqlite3.Connection) -> dict:
    """{book key: [the languages of its translations]} (not Arabic, the language of every book): under each book on
    the Books page (0.8.48) and for the order of the books (read_keys)."""
    from isnady.core import cache

    pairs = cache.kept(conn, "book-languages-1", lambda c: [list(r) for r in c.execute(
        "SELECT DISTINCT c.key, e.language FROM editions e JOIN collections c ON c.id = e.collection_id "
        "WHERE e.language IS NOT NULL AND e.language <> 'Arabic'")])
    out: dict = {}
    for key, lang in pairs:
        out.setdefault(key, []).append(lang)
    return out


def _keys(name: str) -> set[str]:
    return {k for k in str(config.get(name) or "").split(",") if k}


def disabled() -> set[str]:
    """The books switched off by hand."""
    return _keys("books.disabled")


def enabled() -> set[str]:
    """The second editions switched on by hand."""
    return _keys("books.enabled")


def second_edition(key: str) -> bool:
    """A second edition of a book of isnady-data ("bukhari-lk" beside "bukhari"): its key is the book's key and a
    dash and the source's mark, and the key itself is no book of the catalog ("amali-saduq" is a book of its own)."""
    from isnady.core import titles

    base, dash, _rest = key.partition("-")
    return bool(dash) and base in titles._catalog() and key not in titles._catalog()


def is_off(key: str, off: set[str] | None = None, on: set[str] | None = None) -> bool:
    """Whether a book is left out: switched off by hand, or a second edition not switched on."""
    off = disabled() if off is None else off
    on = enabled() if on is None else on
    return key in off or (second_edition(key) and key not in on)


def state() -> list[str]:
    """What was switched by hand, for the names and fingerprints of the statistics ("-key" off, "+key" on)."""
    return sorted("-" + k for k in disabled()) + sorted("+" + k for k in enabled())


def set_active(key: str, active: bool) -> None:
    off, on = disabled(), enabled()
    off.discard(key) if active else off.add(key)
    if second_edition(key):
        on.add(key) if active else on.discard(key)
    config.set("books.disabled", ",".join(sorted(off)))
    config.set("books.enabled", ",".join(sorted(on)))


def is_active(key: str) -> bool:
    return not is_off(key)


def all_books(conn: sqlite3.Connection, include_inactive: bool = False) -> list[dict]:
    """Every collection that has texts: key, name, tradition, hadith count, active — in reading order."""
    off, on = disabled(), enabled()
    from isnady.core import titles

    # "name": the title in the interface language (core.titles); "source_name": as the import named it
    from isnady.core import cache

    from isnady.core.library import ORIGINAL_TEXT

    # the hadith of the book's own text, as the library counts them (core.library, 0.8.25): a translation's numbers
    # of its own are not the book's hadith
    # each book's shelf, genre, tags and road (collection_groups, 2026-12-21): a book without a row is a hadith book
    counted = cache.kept(conn, "books-3", lambda c: [list(r) for r in c.execute(
        f"""SELECT c.key, c.name, c.tradition, COUNT(DISTINCT h.id), COALESCE(g.kind, 'hadith'), g.genre,
                  COALESCE(g.tags, '[]'), g.road FROM collections c
           JOIN hadiths h ON h.collection_id = c.id
           LEFT JOIN collection_groups g ON g.collection_id = c.id
           WHERE {ORIGINAL_TEXT}
           GROUP BY c.id""")])
    import json

    rows = [{"key": k, "name": titles.book(k, n), "source_name": n, "tradition": t or "sunni", "count": c,
             "active": not is_off(k, off, on), "kind": kind, "genre": genre or "", "tags": json.loads(tags or "[]"),
             "road": road or t or "sunni"}
            for k, n, t, c, kind, genre, tags, road in counted]
    read = read_keys(conn)
    rows.sort(key=lambda r: _key(r, read))
    return rows if include_inactive else [r for r in rows if r["active"]]


def shelves(conn: sqlite3.Connection, include_inactive: bool = False) -> list[tuple[str, str, list[dict]]]:
    """[(kind, label, books)]: the books on their shelves (catalog.KIND_ORDER — the hadith collections first, then
    the sciences of hadith, 'aqida, fiqh, tafsir …), empty shelves left out."""
    from isnady.core.catalog import KIND_LABELS, KIND_ORDER
    from isnady.core.i18n import tr

    books = all_books(conn, include_inactive)
    kinds = [k for k in KIND_ORDER if any(b["kind"] == k for b in books)]
    kinds += sorted({b["kind"] for b in books} - set(kinds))
    return [(k, tr(KIND_LABELS[k]) if k in KIND_LABELS else k, [b for b in books if b["kind"] == k]) for k in kinds]


_ORDER_FILLED: dict = {}        # id(connection) → the keys its temp.isnady_book_order holds, in order


def order_sql(conn: sqlite3.Connection, column: str = "c.key") -> str:
    """An SQL expression that sorts by the reading order of the books (Sunni first, in their classical order; Shia
    after them) — for ORDER BY, so results come book by book as the book lists show them, never by title (a title
    sorted alphabetically put al-Kafi and 'Uyun before Sahih al-Bukhari).

    PERF4 (2026-12-23): the place of each book is looked up in a small table of this connection (temp, in memory),
    not in a CASE of every book — with 448 books the CASE was tried branch by branch for every row, and a search or
    a narrator's hadith sorted three to four times slower."""
    keys = [r["key"] for r in all_books(conn, include_inactive=True)]
    if not keys:
        # no book known yet (a new installation): by key. Never a bare number — "ORDER BY 0" is read as a column
        # number and fails ("1st ORDER BY term out of range"), which stopped isnady at start on a new computer
        return column
    if _book_order_table(conn, tuple(keys)):
        return f"COALESCE((SELECT o.ord FROM temp.isnady_book_order o WHERE o.key = {column}), {len(keys)})"
    whens = " ".join(f"WHEN '{k.replace(chr(39), chr(39) * 2)}' THEN {i}" for i, k in enumerate(keys))
    return f"CASE {column} {whens} ELSE {len(keys)} END"


def _book_order_table(conn: sqlite3.Connection, keys: tuple) -> bool:
    """temp.isnady_book_order holding these keys in this order on this connection; False when it cannot be written
    now (the connection is inside a transaction of its own: nothing is committed for it)."""
    try:
        if _ORDER_FILLED.get(id(conn)) == keys and conn.execute(
                "SELECT COUNT(*) FROM temp.isnady_book_order").fetchone()[0] == len(keys):
            return True
    except sqlite3.Error:
        pass
    if conn.in_transaction:
        return False
    try:
        conn.execute("CREATE TEMP TABLE IF NOT EXISTS isnady_book_order (key TEXT PRIMARY KEY, ord INTEGER NOT NULL) "
                     "WITHOUT ROWID")
        conn.execute("DELETE FROM temp.isnady_book_order")
        conn.executemany("INSERT INTO temp.isnady_book_order (key, ord) VALUES (?, ?)",
                         [(k, i) for i, k in enumerate(keys)])
        conn.commit()
    except sqlite3.Error:
        try:
            conn.rollback()
        except sqlite3.Error:
            pass
        return False
    _ORDER_FILLED[id(conn)] = keys
    return True


def active_keys(conn: sqlite3.Connection) -> list[str] | None:
    """The keys to search when "all books" is asked for: None when every book is active (no filter needed)."""
    rows = all_books(conn, include_inactive=True)
    if all(r["active"] for r in rows):
        return None
    return [r["key"] for r in rows if r["active"]]


def group_of(book: dict) -> str:
    """The group a book is listed in: its road for a hadith collection (sunni, shia, zaydi, ibadi, other), its shelf
    for a work beyond them (tafsir, fiqh, zuhd …)."""
    if (book.get("kind") or "hadith") != "hadith":
        return book["kind"]
    road = book.get("road") or book["tradition"]
    return road if road in [t for t, _l in TRADITIONS] else "other"


def group_title(gid: str, label: str) -> str:
    """A group's heading: "Sunni collections" for a road, the shelf's name ("Tafsir") for a shelf."""
    from isnady.core.i18n import tr

    if gid in [t for t, _l in TRADITIONS]:
        return tr("{group} collections", group=tr(label))
    return tr(label)


def grouped(conn: sqlite3.Connection, include_inactive: bool = False) -> list[tuple[str, str, list[dict]]]:
    """[(group, label, books)] — the hadith collections road by road (Sunni, Shia, Zaydi, Ibadi, any other), then the
    works beyond them shelf by shelf (2026-12-21); empty groups left out. group_title() gives the heading."""
    from isnady.core.catalog import KIND_LABELS, KIND_ORDER

    books = all_books(conn, include_inactive)
    present = {group_of(b) for b in books}
    order = [(t, label) for t, label in TRADITIONS] + [(k, KIND_LABELS.get(k, k)) for k in KIND_ORDER if k != "hadith"]
    order += [(g, g) for g in sorted(present - {g for g, _l in order})]
    return [(g, label, [b for b in books if group_of(b) == g]) for g, label in order if g in present]


# ------------------------------------------------------------------ full names (NM2)
_FULL: dict[str, str] | None = None


def _full_names() -> dict[str, str]:
    """database key → the book's full name as isnady-data names it (musnad_ahmad_ibn_hanbal), from the catalog
    shipped with isnady."""
    global _FULL
    if _FULL is None:
        _FULL = {}
        try:
            from isnady.core.repositories import bundled

            cat = bundled().get("isnady", {})
            for e in cat.get("entries", []) + cat.get("works", []):
                if e.get("book"):
                    _FULL[e["book"]] = e["id"]
        except Exception:      # a broken install must not stop a file name
            pass
    return _FULL


def title(key: str, fallback: str = "") -> str:
    """The book's title as isnady writes it, in the interface language (core.titles.book)."""
    from isnady.core import titles

    return titles.book(key, fallback)


def full_name(key: str) -> str:
    """The name a book is written as in files and folders: its full title with its compiler (never a bare name)."""
    return _full_names().get(key, key)


def resolve(name: str) -> str:
    """The database key of a book given by its full name, its key, or the id of an earlier version."""
    name = (name or "").strip()
    name = name[len("fawaz-"):] if name.startswith("fawaz-") else name
    back = {v: k for k, v in _full_names().items()}
    return back.get(name, name)
