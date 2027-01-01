"""What the pages count over the whole database, counted once beside the window (0.8.59).

Bayram (2027-01-01), after the measurement of 0.8.58 (the window 4.8 s, Books 5.6 s, Chains 2.4 s on its first
opening): "Ama islenmis bilgiye yogunlasalim: hem telefonda hem de Desktopda. Hicbirseyi hesaplamasin gerekmiyorsa."

Each of these is kept in cache/ with the database's stamp (core.cache) and read from there for as long as the database
is unchanged, a new version of isnady or not (core.upgrade, 0.8.59). When one is missing — a new database, an import,
an update of the data, or the pack of ready counts (core.packs.ready_counts) not fitting this database — the window
counts them here in a process of its own right after it opens (stats_jobs task "ready"), so a page finds them kept
instead of counting them while the reader waits.
"""

from __future__ import annotations

import sqlite3


def _grade_counts(conn):
    from isnady.core import grades

    grades.counts(conn)


def _grade_codes(conn):
    from isnady.core import grades

    grades._codes(conn)


def _quran(conn):
    from isnady.core import quran

    quran.cites(conn)


def _books(conn):
    from isnady.core import books

    books.all_books(conn)
    books.languages_of(conn)


def _works(conn):
    from isnady.core import works

    works.list_works(conn)


def _book_stats(conn):
    from isnady.core import isnad

    isnad.book_stats(conn)


def _known(conn):
    known_by_book(conn)


def _family(conn):
    from isnady.core import genealogy

    genealogy._family_edges(conn)


def _sira(conn):
    from isnady.core import sira

    sira.hadith_counts(conn)


def _sahifa(conn):
    from isnady.core import sahifa

    sahifa.counted(conn)


def _pairs(conn):
    from isnady.core import isnad

    isnad.pair_counts(conn)


def _prophets(conn):
    from isnady.core import genealogy

    genealogy.count_prophets(conn)


def _last_prophet() -> str:
    from isnady.core import genealogy

    return f"prophet-hadith-{list(genealogy.PROPHET_WORDS)[-1]}"


def _narrators(conn):
    from isnady.core import narrators

    for tradition in ("sunni", "shia"):
        narrators.overview(conn, tradition)


# (the name kept in cache/, what counts it) — in the order the window needs them: the search page's grades and
# verses first, then Books, Chains, Narrators, the Genealogies and the Sira
KEPT = (
    ("grade-counts-4", _grade_counts),
    ("grade-codes", _grade_codes),
    ("books-3", _books),
    ("works-3", _works),
    ("quran-cites", _quran),
    ("book-stats", _book_stats),
    ("chains-known-by-book", _known),
    ("narrators-overview-sunni", _narrators),
    ("family-edges", _family),
    ("sira-events", _sira),
    ("sahifa", _sahifa),
    ("chain-pairs-1", _pairs),
    (_last_prophet, _prophets),        # every prophet's hadith, the last one kept last
)


def _name(name) -> str:
    return name() if callable(name) else name


def known_by_book(conn) -> dict:
    """{book key: (links, identified, looked up)} of the whole chains — counted once per change of the database and
    kept on disk (PERF-START, 2026-10-26: counted again book by book at every start, 80 MB read)."""
    from isnady.core import cache

    def count(c):
        return {r[0]: (r[1], r[2], r[3]) for r in c.execute(
            """SELECT c.key, COUNT(*), SUM(l.person_id IS NOT NULL), SUM(l.candidates IS NOT NULL) FROM isnad_links l
               JOIN isnads i ON i.id = l.isnad_id JOIN hadiths h ON h.id = i.hadith_id
               JOIN collections c ON c.id = h.collection_id WHERE i.problem IS NULL GROUP BY c.key""")}

    return cache.kept(conn, "chains-known-by-book", count)


def names() -> list[str]:
    return [_name(name) for name, _f in KEPT]


def missing(conn: sqlite3.Connection) -> list[str]:
    """The names of KEPT not kept for this database yet (read from memory or cache/, never counted)."""
    from isnady.core import cache

    return [_name(name) for name, _f in KEPT if cache.ready(conn, _name(name)) is None]


def make(conn: sqlite3.Connection, progress=None) -> list[str]:
    """Count what is missing, one after another; a count that fails is passed over (its page counts it itself).
    Returns the names counted."""
    from isnady.core import log

    done = []
    for name, count in KEPT:
        from isnady.core import cache

        name = _name(name)
        if cache.ready(conn, name) is not None:
            continue
        if progress:
            progress(name)
        try:
            with log.timed("ready", f"{name} counted"):
                count(conn)
            done.append(name)
        except Exception as e:  # noqa: BLE001
            log.get("ready").warning("%s could not be counted: %s", name, e)
    return done
