"""Two books side by side (0.8.9, "isnady'nin 10 büyük problemi"; the plan's "Kitapların istatistik karşılaştırması"):
how many hadith each has, how many of their chains are read, how long they are, how many of their links name a
narrator known to the rijal works, how many reach the Prophet ﷺ, how many narrators each has and how many they share —
the narrators found in both, those most often in both first.

Counted from the books as they are imported and read here (iy chain, the Narrators page), nothing supposed. Shares are
in tenths of a percent and lengths in hundredths, rounded half up with whole numbers, so isnady and isnady-rs give the
same figures to the digit.
"""

from __future__ import annotations

import sqlite3

METHOD_ID = "isnady-compare-1"


def _half_up(num: int, den: int, scale: int) -> int:
    """num/den × scale rounded half up, in whole numbers (0 when den is 0)."""
    return (2 * scale * num + den) // (2 * den) if den else 0


def book_figures(conn: sqlite3.Connection, key: str) -> dict | None:
    """One book's figures; None when it is not imported."""
    from isnady.core import titles

    row = conn.execute("SELECT id, name FROM collections WHERE key = ?", (key,)).fetchone()
    if row is None:
        return None
    cid = row[0]
    hadith = conn.execute("SELECT count(*) FROM hadiths WHERE collection_id = ?", (cid,)).fetchone()[0]
    chains, links, known, reaches = conn.execute(
        """SELECT count(DISTINCT i.id), count(l.position), count(l.person_id),
                  count(DISTINCT CASE WHEN i.reaches_prophet = 1 THEN i.id END)
           FROM hadiths h JOIN isnads i ON i.hadith_id = h.id AND i.ordinal = 1
           JOIN isnad_links l ON l.isnad_id = i.id WHERE h.collection_id = ?""", (cid,)).fetchone()
    narrators = conn.execute(
        """SELECT count(DISTINCT l.person_id) FROM hadiths h JOIN isnads i ON i.hadith_id = h.id
           JOIN isnad_links l ON l.isnad_id = i.id WHERE h.collection_id = ? AND l.person_id IS NOT NULL""",
        (cid,)).fetchone()[0]
    graded = conn.execute("SELECT count(DISTINCT g.hadith_id) FROM grades g JOIN hadiths h ON h.id = g.hadith_id "
                          "WHERE h.collection_id = ?", (cid,)).fetchone()[0]
    return {"key": key, "title": titles.book(key, row[1]), "hadith": hadith, "chains": chains, "links": links,
            "identified": known, "identified_tenths": _half_up(known, links, 1000),
            "mean_length_hundredths": _half_up(links, chains, 100), "reaches": reaches,
            "reaches_tenths": _half_up(reaches, chains, 1000), "narrators": narrators, "graded": graded}


def _counts(conn: sqlite3.Connection, key: str) -> dict[int, int]:
    """How many links of the book name each narrator."""
    return dict(conn.execute(
        """SELECT l.person_id, count(*) FROM collections c JOIN hadiths h ON h.collection_id = c.id
           JOIN isnads i ON i.hadith_id = h.id JOIN isnad_links l ON l.isnad_id = i.id
           WHERE c.key = ? AND l.person_id IS NOT NULL GROUP BY l.person_id""", (key,)).fetchall())


def compare(conn: sqlite3.Connection, a: str, b: str, top: int = 15) -> dict | None:
    """{method, books: [A, B], shared, only_a, only_b, top: [{id, name, a, b}]}; None when either is not imported."""
    from isnady.core.common_link import _name

    fa, fb = book_figures(conn, a), book_figures(conn, b)
    if fa is None or fb is None:
        return None
    ca, cb = _counts(conn, a), _counts(conn, b)
    both = set(ca) & set(cb)
    best = sorted(both, key=lambda pid: (-min(ca[pid], cb[pid]), pid))[:top]
    return {"method": METHOD_ID, "books": [fa, fb], "shared": len(both), "only_a": len(ca) - len(both),
            "only_b": len(cb) - len(both),
            "top": [{"id": pid, "name": _name(conn, pid), "a": ca[pid], "b": cb[pid]} for pid in best]}


def tenths(v: int) -> str:
    """54.2 from 542."""
    return f"{v // 10}.{v % 10}"


def hundredths(v: int) -> str:
    return f"{v // 100}.{v % 100:02d}"
