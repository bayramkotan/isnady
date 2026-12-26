"""The common link (ST7-L, 0.8.4): where the chains of one hadith's narrations meet.

Bayram's order of the deep statistics (2026-10-09): "ST7-L ortak halka (Juynboll/Motzki common link: aynı hadisin
tariklerinin buluştuğu medar, kısmi ortak halkalar, teferrüd — takhrij verisi ister)". The narrations of one hadith are
the hadith and those its takhrij finds with the same text (core.takhrij, kind "same"). Each narration's first chain is
read from the top — the Companion or the Imam — down to the compiler's teacher, as far as its narrators are identified.

  common link (madar)   the narrator through whom every chain passes and below whom they part: he has two students
                        or more among them. Above him the chains are one strand (tafarrud of each link on it).
  partial common links  a narrator below or beside him through whom two chains or more pass, with two students or more.

What is shown is counted from the chains as they are read and identified here: a chain cut by an unidentified
narrator counts only above the cut. No judgment on the hadith is drawn from it.
"""

from __future__ import annotations

import sqlite3

METHOD_ID = "isnady-common-link-1"


def _path(conn: sqlite3.Connection, hadith_id: int, kept: bool = False) -> list[int]:
    """The identified narrators of a hadith's first chain, from the top (the Companion or the Imam) down, as far as
    the first one not identified. kept: from the roads index (core.turuq, 0.8.56), the same chain in one small read."""
    if kept:
        from isnady.core import turuq

        found = turuq.first_chain(conn, hadith_id)
        if found is not None:
            _reaches, clean, links = found
            if not clean:
                return []
            path: list[int] = []
            for pid, _raw in links:
                if pid is None:
                    break
                if not path or path[-1] != pid:
                    path.append(pid)
            return path
    rows = conn.execute(
        """SELECT l.person_id FROM isnads i JOIN isnad_links l ON l.isnad_id = i.id
           WHERE i.hadith_id = ? AND i.ordinal = 1 AND i.problem IS NULL ORDER BY l.position DESC""",
        (hadith_id,)).fetchall()
    out: list[int] = []
    for (pid,) in rows:
        if pid is None:
            break
        if not out or out[-1] != pid:
            out.append(pid)
    return out


def _name(conn: sqlite3.Connection, person_id: int) -> str:
    """His name as the entry begins it, at most five words, not ending on "b." or "Abu" (the Narrators page's short)."""
    from isnady.core.rijal import display_name

    row = conn.execute("SELECT name_ar FROM persons WHERE id = ?", (person_id,)).fetchone()
    words = display_name(row[0] or "").split()[:5] if row else []
    while words and words[-1] in ("بن", "بنت", "ابن", "أبو", "أبي", "أم"):
        words.pop()
    return " ".join(words)


def analyse(conn: sqlite3.Connection, hadith_id: int) -> dict:
    """{narrations: [{hadith_id, book, number, chain}], common_link, strand, partial} for one hadith's narrations."""
    from isnady.core import takhrij

    others = [r for r in takhrij.related(conn, hadith_id) if r["kind"] == "same"]
    here = conn.execute("SELECT c.key, c.name, h.number FROM hadiths h JOIN collections c ON c.id = h.collection_id "
                        "WHERE h.id = ?", (hadith_id,)).fetchone()
    from isnady.core import titles

    narrations = [{"hadith_id": hadith_id, "book": here[0], "book_name": titles.book(here[0], here[1]),
                   "number": here[2]}] if here else []
    narrations += [{"hadith_id": r["hadith_id"], "book": r["book"], "book_name": r["book_name"], "number": r["number"]}
                   for r in others]
    paths = []
    from isnady.core import turuq

    kept = turuq.index_ready(conn)
    for n in narrations:
        n["chain"] = _path(conn, n["hadith_id"], kept)
        if len(n["chain"]) >= 2:
            paths.append(n["chain"])
    out = {"method": METHOD_ID, "narrations": narrations, "chains": len(paths), "common_link": None, "strand": [],
           "partial": []}
    if len(paths) < 2:
        return out
    through: dict[int, int] = {}
    students: dict[int, set[int]] = {}
    for p in paths:
        for i, pid in enumerate(p):
            through[pid] = through.get(pid, 0) + 1
            if i + 1 < len(p):
                students.setdefault(pid, set()).add(p[i + 1])
    in_all = [pid for pid in paths[0] if through.get(pid) == len(paths)]
    common = None
    if in_all:
        last = in_all[-1]                      # the lowest of those every chain passes through: where they part
        if len(students.get(last, ())) >= 2:
            common = last
    if common is not None:
        out["common_link"] = {"id": common, "name": _name(conn, common), "students": len(students[common]),
                              "chains": through[common]}
        out["strand"] = [{"id": pid, "name": _name(conn, pid)} for pid in in_all[:-1]]
    seen: list[int] = []
    for p in paths:
        for pid in p:
            if pid != common and pid not in seen and through[pid] >= 2 and len(students.get(pid, ())) >= 2:
                seen.append(pid)
    seen.sort(key=lambda pid: (-through[pid], -len(students[pid])))
    out["partial"] = [{"id": pid, "name": _name(conn, pid), "students": len(students[pid]), "chains": through[pid]}
                      for pid in seen]
    return out


def book_summary(conn: sqlite3.Connection, book: str, top: int = 10) -> dict:
    """The common link over a whole book (ST7-L, 0.8.6): of its hadith with another narration of the same text, how
    many have two chains or more read and identified at their top, how many of those a common link, and the
    narrators most often the common link. Counted from the chains as they are read here, as `analyse`."""
    rows = conn.execute(
        """SELECT h.id FROM hadiths h JOIN collections c ON c.id = h.collection_id
           WHERE c.key = ? AND EXISTS (SELECT 1 FROM hadith_relations r WHERE r.kind = 'same'
                                       AND (r.hadith_a = h.id OR r.hadith_b = h.id))
           ORDER BY h.number_sort, h.id""", (book,)).fetchall()
    with_chains = found = 0
    by: dict[int, int] = {}
    for (hid,) in rows:
        a = analyse(conn, hid)
        if a["chains"] < 2:
            continue
        with_chains += 1
        if a["common_link"]:
            found += 1
            by[a["common_link"]["id"]] = by.get(a["common_link"]["id"], 0) + 1
    best = sorted(by.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    return {"method": METHOD_ID, "book": book, "with_other": len(rows), "with_chains": with_chains,
            "common_link": found, "top": [{"id": pid, "name": _name(conn, pid), "hadith": n} for pid, n in best]}
