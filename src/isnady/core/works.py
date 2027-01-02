"""Works: every book isnady can open and read (BR1), of any kind and any depth.

A work is a tree (`work_nodes`): containers (volume, kitab, bab, section) and leaves — a hadith (linked to
`hadiths`), a narrator's entry (text, linked to `persons`), a cross-reference, a paragraph. Hadith collections
are built here from their imported hadith and chapters, again whenever those change (`stamp`); other works
(the Taqrib, later commentaries, fiqh manuals, all of a scholar's works) write their own tree when imported.
The reader, the CLI and isnady's own exchange format all speak this one shape.
"""

import re
import sqlite3

from isnady.core import chapters as core_chapters
from isnady.core.i18n import N_, t

CONTAINERS = ("volume", "kitab", "bab", "section")
LEAVES = ("hadith", "entry", "reference", "paragraph")
_WRITTEN_HERE = (N_("Chapter {n}"), N_("Without a chapter in the source"))    # titles isnady writes, shown translated
KIND_LABELS = {"hadith": N_("Hadith collection"), "rijal": N_("Narrators (rijal)"), "sira": N_("Sira"),
               "tabaqat": N_("Lives of the scholars (tabaqat)"), "sahifa": N_("Written source (sahifa)"),
               "fiqh": N_("Fiqh"),
               "commentary": N_("Commentary"), "other": N_("Book")}


def _build_from_table(conn: sqlite3.Connection, wid: int, key: str, cid: int) -> bool:
    """The tree of a book whose data carry no chapters, from the table isnady keeps (core.chapters):
    part → chapter → hadith. False when isnady keeps no table for it."""
    hadith = conn.execute("SELECT id, number, number_sort FROM hadiths WHERE collection_id = ? ORDER BY number_sort",
                          (cid,)).fetchall()
    layout = core_chapters.plan(key, hadith)
    if not layout:
        return False
    rows = []
    for p_ordinal, (part, chapters) in enumerate(layout):
        part_id = conn.execute(
            "INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, title) VALUES (?, NULL, ?, 'kitab', ?)",
            (wid, p_ordinal, part["en"])).lastrowid
        for c_ordinal, (number, title, items) in enumerate(chapters):
            chapter_id = conn.execute(
                "INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, label, title) VALUES (?, ?, ?, 'bab', ?, ?)",
                (wid, part_id, c_ordinal, str(number), title)).lastrowid
            rows.extend((wid, chapter_id, i, num, hid) for i, (hid, num) in enumerate(items, 1))
    conn.executemany("INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, label, hadith_id) "
                     "VALUES (?, ?, ?, 'hadith', ?, ?)", rows)
    return True


def _author_of(collection_key: str) -> str | None:
    from isnady.core.scholars import SCHOLARS

    return next((s["id"] for s in SCHOLARS if collection_key in s.get("compiler_of", [])), None)


def ensure_collection_works(conn: sqlite3.Connection) -> int:
    """Build (or rebuild, when the hadith or chapters changed) the tree of every imported hadith collection:
    kitab → hadith, from `sections` and `hadiths.section_number`. Returns how many were rebuilt.

    Looked at once while the database stays as it is (PERF4): three counts per book, 1,344 reads with 448 books, at
    every click of the Books page."""
    from isnady.core import cache

    # the tables of contents isnady keeps (core.chapters) are part of the program: the same for the whole run
    if _ENSURED.get("at") == (cache._db(conn), tuple(cache.stamp(conn))):
        return 0
    rebuilt = _ensure_collection_works(conn)
    _ENSURED["at"] = (cache._db(conn), tuple(cache.stamp(conn)))          # after its own writes
    return rebuilt


_ENSURED: dict = {}


def _ensure_collection_works(conn: sqlite3.Connection) -> int:
    rebuilt = 0
    for cid, key, name in conn.execute("SELECT id, key, name FROM collections").fetchall():
        n, top = conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM hadiths WHERE collection_id = ?", (cid,)).fetchone()
        chapters = conn.execute("SELECT COUNT(*) FROM sections WHERE collection_id = ?", (cid,)).fetchone()[0]
        stamp = f"collection|{n}|{top}|{chapters}|{name}" + (f"|{core_chapters.stamp(key)}" if core_chapters.stamp(key) else "")
        row = conn.execute("SELECT id, stamp FROM works WHERE key = ?", (key,)).fetchone()
        if row and row[1] == stamp:
            continue
        with conn:
            if row:
                conn.execute("DELETE FROM works WHERE id = ?", (row[0],))
            wid = conn.execute("INSERT INTO works (key, kind, title, author, collection_id, stamp) VALUES (?, 'hadith', ?, ?, ?, ?)",
                               (key, name, _author_of(key), cid, stamp)).lastrowid
            titles = {}
            for number, title in conn.execute(
                    """SELECT s.number, t.title FROM sections s LEFT JOIN section_titles t ON t.section_id = s.id
                       WHERE s.collection_id = ? ORDER BY s.number, t.edition_id""", (cid,)):
                if title and title.strip() and number not in titles:
                    titles[number] = title.strip()
            if not titles and _build_from_table(conn, wid, key, cid):
                rebuilt += 1
                continue
            node_of = {}
            # chapter 0 without a title is how the source marks "no chapter": not a first chapter, but the last
            numbers = sorted({r[0] for r in conn.execute(
                "SELECT DISTINCT section_number FROM hadiths WHERE collection_id = ?", (cid,))
                if r[0] is not None and not (r[0] == 0 and not titles.get(0))})
            for ordinal, number in enumerate(numbers):
                node_of[number] = conn.execute(
                    "INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, label, title) VALUES (?, NULL, ?, 'kitab', ?, ?)",
                    (wid, ordinal, str(number), titles.get(number) or f"Chapter {number}")).lastrowid
            other = None
            counters: dict = {}
            rows = []
            for hid, num, section in conn.execute(
                    "SELECT id, number, section_number FROM hadiths WHERE collection_id = ? ORDER BY number_sort", (cid,)).fetchall():
                parent = node_of.get(section)
                if parent is None:
                    if other is None:
                        other = conn.execute("INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, title) VALUES "
                                             "(?, NULL, ?, 'kitab', 'Without a chapter in the source')",
                                             (wid, len(numbers))).lastrowid
                    parent = other
                counters[parent] = counters.get(parent, 0) + 1
                rows.append((wid, parent, counters[parent], num, hid))
            conn.executemany("INSERT INTO work_nodes (work_id, parent_id, ordinal, kind, label, hadith_id) "
                             "VALUES (?, ?, ?, 'hadith', ?, ?)", rows)
        rebuilt += 1
    if rebuilt:
        _TITLES.clear()
        _KEYS.clear()
    return rebuilt


def list_works(conn: sqlite3.Connection) -> list[dict]:
    """Every book on the shelf, each with its tradition: the Sunni ones first (hadith collections in reading order,
    then the rijal works), the Shia ones after them in the same way (SH1: one shelf, each tradition apart)."""
    from isnady.core import cache

    # counted once per change of the database and kept (core.cache): counting every hadith of every book
    # again on each click of the Books page made it slow on a full database (2026-10-12)
    # a written source's parallels (its "par:" chapters) are not its own hadith and are not counted (SHF1b)
    # each book's shelf, genre, tags and road (collection_groups, 2026-12-21)
    rows = cache.kept(conn, "works-3", lambda c: [list(r) for r in c.execute(
        """SELECT w.id, w.key, w.kind, w.title, w.title_ar, w.author,
                  (SELECT COUNT(*) FROM work_nodes n WHERE n.work_id = w.id AND n.kind IN ('hadith', 'entry', 'paragraph')
                     AND NOT EXISTS (SELECT 1 FROM work_nodes p WHERE p.id = n.parent_id AND p.label LIKE 'par:%')),
                  (SELECT COUNT(*) FROM work_nodes n WHERE n.work_id = w.id AND n.parent_id IS NULL),
                  COALESCE((SELECT c.tradition FROM collections c WHERE c.id = w.collection_id),
                           (SELECT p.tradition FROM persons p WHERE p.source_id = w.source_id LIMIT 1), 'sunni'),
                  g.kind, g.genre, g.tags, g.road
           FROM works w LEFT JOIN collection_groups g ON g.collection_id = w.collection_id""")])
    from isnady.core import books as core_books

    order = {b["key"]: i for i, b in enumerate(core_books.all_books(conn, include_inactive=True))}
    off = {b["key"] for b in core_books.all_books(conn, include_inactive=True) if not b["active"]}
    from isnady.core import titles

    from isnady.core import sahifa as core_sahifa

    shia_sahifa = set(core_sahifa.book_ids("shia"))
    for r in rows:                          # a written source walks its own road (SH1)
        if r[2] == "sahifa":
            r[8] = "shia" if r[1] in shia_sahifa else "sunni"
    import json

    # "shelf": hadith for the hadith collections, else the work's kind (tafsir, fiqh, zuhd …: catalog.KIND_ORDER);
    # "road": sunni, shia, zaydi or ibadi — "tradition" stays sunni / shia / other as before
    works = [{"id": r[0], "key": r[1], "kind": r[2],
              "title": titles.book(r[1], r[3]) if r[2] in ("hadith", "sahifa", "sira", "tabaqat") else r[3],
              "title_ar": r[4], "author": r[5],
              "leaves": r[6], "chapters": r[7], "tradition": r[8] if r[8] in ("sunni", "shia") else "other",
              "shelf": r[9] or r[2], "genre": r[10] or "", "tags": json.loads(r[11] or "[]"),
              "road": r[12] or (r[8] if r[8] in ("sunni", "shia") else "other")}
             for r in rows if not (r[2] == "hadith" and r[1] in off)]
    rank = {"sunni": 0, "shia": 1, "other": 2}
    return sorted(works, key=lambda w: (rank[w["tradition"]], w["kind"] != "hadith", order.get(w["key"], len(order)),
                                        core_books.sort_name(w["title"] or "")))


# the short names of the library's works (LIB1): iy book sira, iy book siyar 3
ALIASES = {"sira": "al_sira_al_nabawiyya_ibn_hisham", "ibn-hisham": "al_sira_al_nabawiyya_ibn_hisham",
           "siyar": "siyar_alam_al_nubala_al_dhahabi", "tadhkira": "tadhkirat_al_huffaz_al_dhahabi"}


def find_work(conn: sqlite3.Connection, key: str) -> dict | None:
    key = ALIASES.get(key, key)
    return next((w for w in list_works(conn) if w["key"] == key), None)


_TITLES: dict = {}       # (work id, language) → {chapter number: title in that language}


def _chapter_titles(conn: sqlite3.Connection, work_id: int) -> dict[str, str]:
    """The chapter titles of a hadith collection in the interface language (core.titles), by chapter number."""
    from isnady.core import i18n, titles

    lang = i18n.language()
    key = (work_id, lang)
    if key not in _TITLES:
        row = conn.execute("SELECT kind, collection_id FROM works WHERE id = ?", (work_id,)).fetchone()
        _TITLES[key] = ({str(n): t for n, t in titles.edition_titles(conn, row[1], lang).items()}
                        if row and row[0] == "hadith" and row[1] and lang != "en" else {})
    return _TITLES[key]


_KEYS: dict = {}


def _work_key(conn: sqlite3.Connection, work_id: int) -> str | None:
    if work_id not in _KEYS:
        row = conn.execute("SELECT key FROM works WHERE id = ?", (work_id,)).fetchone()
        _KEYS[work_id] = row[0] if row else None
    return _KEYS[work_id]


# the marks of OpenITI's text left in a heading ("PARATEXT|", "EDITOR|", "### || CHECK", "| 96 - باب …"): not words of
# the book (the audit of 2027-01-02: the Fihrist of al-Tusi opened with a chapter called "PARATEXT|")
_MARKS = re.compile(r"^(?:\s*(?:PARATEXT|EDITOR)\s*\|+|\s*#+\s*\|*\s*CHECK\b|\s*\|+)\s*")


def clean_title(title):
    """A heading without OpenITI's marks; a heading that was only a mark is the book's introduction."""
    if not title:
        return title
    bare = title
    while True:
        cut = _MARKS.sub("", bare, count=1)
        if cut == bare:
            break
        bare = cut
    return bare.strip() or "مقدمة"


def _shown(conn: sqlite3.Connection, work_id: int, kind: str, label, title):
    """A chapter's title as shown: in the interface language where isnady has it; the titles isnady writes itself
    ("Chapter 3", "Without a chapter in the source") translated."""
    title = clean_title(title)
    if kind == "kitab" and label and str(label).startswith(("book:", "par:")):
        from isnady.core import titles as core_titles

        name = core_titles.book(str(label)[5:] if str(label).startswith("book:") else str(label)[4:], title)
        return name if str(label).startswith("book:") else t("Its parallels in {book}", book=name)
    if kind == "kitab" and label is not None:
        own = _chapter_titles(conn, work_id).get(str(label))
        if own:
            return own
    if title == "Without a chapter in the source":
        return t(title)
    if kind == "kitab" and label is None:
        part = core_chapters.part_title(title)          # a part of a table isnady keeps (Musnad Ahmad, al-Darimi)
        if part:
            return part
    if kind == "bab" and label and str(label).isdigit():
        key = _work_key(conn, work_id)
        if key and core_chapters.table(key):
            return core_chapters.chapter_title(key, int(label)) or title
    m = re.fullmatch(r"Chapter (\d+)", title or "")
    return t("Chapter {n}", n=m.group(1)) if m else title


def containers(conn: sqlite3.Connection, work_id: int, parent_id: int | None = None) -> list[dict]:
    """The chapters (non-leaf nodes) under a parent, with how many leaves each holds directly."""
    rows = conn.execute(
        f"""SELECT n.id, n.kind, n.label, n.title,
                   (SELECT COUNT(*) FROM work_nodes c WHERE c.parent_id = n.id AND c.kind IN ({','.join('?' * len(LEAVES))})),
                   (SELECT COUNT(*) FROM work_nodes c WHERE c.parent_id = n.id AND c.kind IN ({','.join('?' * len(CONTAINERS))}))
            FROM work_nodes n WHERE n.work_id = ? AND n.parent_id {'IS NULL' if parent_id is None else '= ?'}
              AND n.kind IN ({','.join('?' * len(CONTAINERS))}) ORDER BY n.ordinal""",
        (*LEAVES, *CONTAINERS, work_id, *(() if parent_id is None else (parent_id,)), *CONTAINERS)).fetchall()
    # a chapter with nothing in it (the empty introduction of a rijal work) is not listed
    return [{"id": r[0], "kind": r[1], "label": r[2], "title": _shown(conn, work_id, r[1], r[2], r[3]), "leaves": r[4],
             "subchapters": r[5]} for r in rows if r[4] or r[5]]


def node(conn: sqlite3.Connection, node_id: int) -> dict | None:
    r = conn.execute("SELECT id, work_id, parent_id, ordinal, kind, label, title FROM work_nodes WHERE id = ?", (node_id,)).fetchone()
    return None if r is None else {"id": r[0], "work_id": r[1], "parent_id": r[2], "ordinal": r[3], "kind": r[4],
                                   "label": r[5], "title": _shown(conn, r[1], r[4], r[5], r[6])}


def path(conn: sqlite3.Connection, node_id: int) -> list[dict]:
    out, current = [], node(conn, node_id)
    while current:
        out.insert(0, current)
        current = node(conn, current["parent_id"]) if current["parent_id"] else None
    return out


def leaves(conn: sqlite3.Connection, node_id: int, offset: int = 0, limit: int = 1000) -> tuple[list[dict], int]:
    """The readable items directly under a chapter, in order: (items, total)."""
    total = conn.execute(f"SELECT COUNT(*) FROM work_nodes WHERE parent_id = ? AND kind IN ({','.join('?' * len(LEAVES))})",
                         (node_id, *LEAVES)).fetchone()[0]
    rows = conn.execute(
        f"""SELECT id, kind, label, title, hadith_id, person_id, text FROM work_nodes
            WHERE parent_id = ? AND kind IN ({','.join('?' * len(LEAVES))}) ORDER BY ordinal LIMIT ? OFFSET ?""",
        (node_id, *LEAVES, limit, offset)).fetchall()
    return [{"id": r[0], "kind": r[1], "label": r[2], "title": r[3], "hadith_id": r[4], "person_id": r[5], "text": r[6]}
            for r in rows], total


def with_text(conn: sqlite3.Connection, items: list[dict]) -> list[dict]:
    """The items of a chapter without the hadith that have no text in any language: the source keeps a few numbers
    whose words are in the hadith before them (Tirmidhi 455, 458) and they read as empty cards."""
    ids = [i["hadith_id"] for i in items if i.get("hadith_id")]
    if not ids:
        return items
    have: set[int] = set()
    for at in range(0, len(ids), 900):
        part = ids[at:at + 900]
        have.update(r[0] for r in conn.execute(
            f"SELECT DISTINCT hadith_id FROM texts WHERE hadith_id IN ({','.join('?' * len(part))}) AND trim(text) <> ''",
            part))
    return [i for i in items if not i.get("hadith_id") or i["hadith_id"] in have]


def reading_order(conn: sqlite3.Connection, work_id: int) -> list[int]:
    """Every chapter that holds readable items, in reading order (for previous / next)."""
    out = []

    def walk(parent):
        for c in containers(conn, work_id, parent):
            if c["leaves"]:
                out.append(c["id"])
            if c["subchapters"]:
                walk(c["id"])
    walk(None)
    return out


def chapter_of_hadith(conn: sqlite3.Connection, hadith_id: int) -> int | None:
    r = conn.execute("SELECT parent_id FROM work_nodes WHERE hadith_id = ? LIMIT 1", (hadith_id,)).fetchone()
    return r[0] if r else None


def chapter_of_person(conn: sqlite3.Connection, person_id: int) -> int | None:
    r = conn.execute("SELECT parent_id FROM work_nodes WHERE person_id = ? AND kind = 'entry' LIMIT 1", (person_id,)).fetchone()
    return r[0] if r else None


def hadith_under(conn: sqlite3.Connection, node_ids) -> set[int]:
    """Every hadith in these chapters and in the chapters under them (search in a chapter, SRCH-SEC1)."""
    ids = [int(n) for n in node_ids or []]
    if not ids:
        return set()
    rows = conn.execute(
        f"""WITH RECURSIVE sub(id) AS (
                SELECT id FROM work_nodes WHERE id IN ({','.join('?' * len(ids))})
                UNION SELECT w.id FROM work_nodes w JOIN sub ON w.parent_id = sub.id)
            SELECT w.hadith_id FROM work_nodes w JOIN sub ON sub.id = w.id WHERE w.hadith_id IS NOT NULL""", ids)
    return {r[0] for r in rows}


def chapter_hadith(conn: sqlite3.Connection, node_id: int, language: str | None = None, width: int = 90) -> list[dict]:
    """The hadith of one chapter, in the book's order, to choose from without knowing their numbers (CH2b):
    [{hadith_id, number, words, links}] — words: the start of its text in the language asked for (else Arabic),
    links: how many narrators its chain was split into (0: not split)."""
    rows = conn.execute(
        """SELECT w.hadith_id, h.number FROM work_nodes w JOIN hadiths h ON h.id = w.hadith_id
           WHERE w.parent_id = ? AND w.hadith_id IS NOT NULL ORDER BY w.ordinal""", (node_id,)).fetchall()
    if not rows:
        return []
    ids = [r[0] for r in rows]
    marks = ",".join("?" * len(ids))
    words: dict[int, tuple[int, str]] = {}
    for hid, lang, text in conn.execute(
            f"""SELECT t.hadith_id, e.language, t.text FROM texts t JOIN editions e ON e.id = t.edition_id
                WHERE t.hadith_id IN ({marks})""", ids):
        rank = 0 if language and lang == language else (1 if lang == "Arabic" else 2)
        if hid not in words or rank < words[hid][0]:
            words[hid] = (rank, " ".join((text or "").split()))
    links = {hid: n for hid, n in conn.execute(
        f"""SELECT i.hadith_id, COUNT(l.position) FROM isnads i LEFT JOIN isnad_links l ON l.isnad_id = i.id
            WHERE i.hadith_id IN ({marks}) GROUP BY i.hadith_id""", ids)}
    out = []
    for hid, number in rows:
        text = words.get(hid, (0, ""))[1]
        out.append({"hadith_id": hid, "number": number, "links": links.get(hid, 0),
                    "words": text if len(text) <= width else text[:width].rsplit(" ", 1)[0] + " …"})
    return out


def chapter_named(conn: sqlite3.Connection, book: str, label: str) -> dict | None:
    """A chapter of a book by its label as the book numbers it ("3", "1:2") or by the start of its title."""
    work = find_work(conn, book)
    if work is None:
        return None
    row = conn.execute("SELECT id FROM work_nodes WHERE work_id = ? AND label = ? AND hadith_id IS NULL "
                       "ORDER BY id LIMIT 1", (work["id"], str(label))).fetchone()
    if row is None:
        row = conn.execute("SELECT id FROM work_nodes WHERE work_id = ? AND hadith_id IS NULL AND title LIKE ? "
                           "ORDER BY id LIMIT 1", (work["id"], f"{label}%")).fetchone()
    return node(conn, row[0]) if row else None
