"""The ready database cut into packs: one for the narrators, one for each book, one for each translation of a book.

    python tools/build_packs.py release/isnady.db release/packs --date 2026-12-11 [--base URL]

Bayram, 2026-12-11: "isnady serverdan bir data çekiyor ve onu işliyor. O işlenmiş data serverda olsa her bir kitap
için ve topyekûn toplam için ayrı bir data (işlenmiş), sonra bunları çeksek hızlıca?" — a book downloaded on its own
was read on the phone: its chains split into narrators, each narrator looked for among 17,930, which took minutes for
a large book. Here it is done once, on the computer that publishes isnady-data, and the phone (and the desktop) only
adds the rows.

  * pack-core.zip — every source, the narrators (persons and their names, roles, marks, links, the critics'
    verdicts) and the works that are not a hadith book (the rijal works, the Sira, the Sahifa), core_meta;
  * pack-<book>.zip — a hadith book: its collection, hadith, numbers, chapters, the Arabic, the chains and the
    narrators found in them, the grades, the book's own tree of chapters;
  * pack-<book>-<language>.zip — one translation of a book: its edition, texts and chapter titles;
  * pack-takhrij.zip — the narrations of the same hadith across the books (takhrij, isnady.core.takhrij), matched
    once here over every book (Bayram, 2026-12-19, the phone matching 229,443 texts for minutes on the Roads tab:
    "Neden bu işlenmiş bilgiyi de çekmiyoruz?"). Its pairs go by book and number, not by id: a phone adds those of
    the books it has, whatever date its database is of, and again after a book is added or removed.
  * pack-counts.zip — what the apps counted over every Arabic text the first time a page was opened, counted here
    once (Bayram, 2026-12-20, Explore → Written sources waiting on the phone: "işlenmiş/hazır data yapacağız bu
    geciken her şeyi. Kullanıcı hiçbir şekilde takılmayacak"): the hadith of the written sources and Hammam's
    parallels (isnady.core.sahifa), the hadith that name each event of the Sira (isnady.core.sira), each book's
    figures (isnady.core.compare) and how its hadith divide by their roads (isnady.core.turuq, over every book). By
    book and number too: a phone counts those of its books. Not rows of isnady.db: kept beside it, never added.

Each zip holds pack.db: the same tables as isnady.db, with the rows of that pack and their ids as they are in the
ready database of the same date — the packs of one date fit each other and that ready database, and only them
(core_meta "pack_build" = the date). Added in any order after the core, INSERT OR IGNORE each table in the order of
_pack "tables", with the foreign keys checked at the end; then _links: the nodes of the core's works that point to a
hadith of this book (the Sahifa's), which the core carries without it. The search index is the phone's (isnady-core
indexes the new texts alone).

packs.json beside them names each file with its size and sha256: the apps read it. check() builds a database from
the packs and compares it with the one they were cut from, table by table, and checks every foreign key.
"""

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

FORMAT = 1
# the tables of the narrators and of the works that are not a hadith book
CORE = ["sources", "persons", "person_names", "person_roles", "person_marks", "person_links", "verdicts", "works",
        "work_nodes", "core_meta"]
# a book, in the order its rows can be added (each refers only to the rows before it, or to the core)
BOOK = ["sources", "collections", "hadiths", "hadith_refs", "sections", "editions", "texts", "section_titles",
        "isnads", "isnad_links", "isnad_meetings", "grades", "works", "work_nodes"]
LANG = ["editions", "texts", "section_titles"]
# what the database makes itself, from the texts: never in a pack as such (the normalised texts come in _norm: 0.4.36)
LEFT = {"text_norm", "words", "index_ready", "normalizer_version"}
ARABIC = "Arabic"


def slug(text: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in text.lower()).strip("-")


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _create(pack: sqlite3.Connection, src: sqlite3.Connection, tables: list[str]) -> None:
    for t in dict.fromkeys(tables):
        (sql,) = src.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (t,)).fetchone()
        pack.execute(sql)


def _fill(pack: sqlite3.Connection, table: str, where: str, args: tuple = ()) -> int:
    cur = pack.execute(f"INSERT OR IGNORE INTO main.{table} SELECT * FROM s.{table} WHERE {where}", args)
    return cur.rowcount


def _norm(conn: sqlite3.Connection, src: sqlite3.Connection) -> dict:
    """The search index's normalised texts of the pack's texts, in a table of the pack's own (_norm, not listed in its
    tables: a phone before 0.4.36 leaves it), so the phone does not normalise them itself (0.4.36: the waiting for
    "Preparing the search…" ends). Only when the database's index is of this normaliser; {"normalizer": n} for _pack."""
    from isnady.core.normalize import NORMALIZER_VERSION

    row = src.execute("SELECT value FROM core_meta WHERE key = 'normalizer_version'").fetchone() if src.execute(
        "SELECT 1 FROM sqlite_master WHERE name = 'core_meta'").fetchone() else None
    if not row or str(row[0]) != str(NORMALIZER_VERSION) or not src.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'text_norm'").fetchone():
        return {}
    conn.execute("CREATE TABLE _norm (text_id INTEGER PRIMARY KEY, norm TEXT NOT NULL)")
    conn.execute("INSERT INTO _norm SELECT n.text_id, n.norm FROM s.text_norm n WHERE n.text_id IN (SELECT id FROM main.texts)")
    return {"normalizer": str(NORMALIZER_VERSION)}


def _finish(path: Path, out: Path, kind: str, key: str, tables: list[str], stamp: str, schema: int,
            extra: dict | None = None, more: dict | None = None) -> dict:
    """pack.db zipped as out; the entry of packs.json (extra: more of it; more: more of the pack's own _pack)."""
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE _pack (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    meta = {"format": str(FORMAT), "kind": kind, "key": key, "build": stamp, "schema": str(schema),
            "tables": ",".join(dict.fromkeys(tables))}
    meta.update(more or {})
    conn.executemany("INSERT INTO _pack VALUES (?, ?)", list(meta.items()))
    conn.commit()
    conn.execute("VACUUM")
    conn.close()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(path, "pack.db")
    entry = {"file": out.name, "size": out.stat().st_size, "sha256": _sha(out), "unpacked": path.stat().st_size}
    entry.update(extra or {})
    path.unlink()
    return entry


def build(db: Path, out: Path, stamp: str, base: str = "") -> dict:
    """Every pack of db into out; packs.json's content."""
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("pack-*.zip"):
        old.unlink()
    src = sqlite3.connect(db)
    schema = src.execute("PRAGMA user_version").fetchone()[0]
    tmp = Path(tempfile.mkdtemp(prefix="isnady-packs-"))

    def new(name: str, tables: list[str]) -> tuple[sqlite3.Connection, Path]:
        path = tmp / f"{name}.db"
        if path.exists():
            path.unlink()
        conn = sqlite3.connect(path)
        conn.execute("PRAGMA journal_mode = OFF")
        conn.execute("PRAGMA synchronous = OFF")
        _create(conn, src, tables)
        conn.execute("ATTACH DATABASE ? AS s", (str(db),))
        return conn, path

    # ---- the core
    conn, path = new("core", CORE)
    _fill(conn, "sources", "1")
    for t in ["persons", "person_names", "person_roles", "person_marks", "person_links", "verdicts"]:
        _fill(conn, t, "1")
    _fill(conn, "works", "collection_id IS NULL")
    _fill(conn, "work_nodes", "work_id IN (SELECT id FROM s.works WHERE collection_id IS NULL)")
    # a node of these works that points to a hadith (the Sahifa's) waits for its book: the book's pack sets it
    conn.execute("UPDATE work_nodes SET hadith_id = NULL WHERE hadith_id IS NOT NULL")
    marks = ",".join("?" * len(LEFT))
    conn.execute(f"INSERT INTO core_meta SELECT key, value FROM s.core_meta WHERE key NOT IN ({marks})", tuple(LEFT))
    conn.execute("INSERT OR REPLACE INTO core_meta VALUES ('pack_build', ?)", (stamp,))
    conn.commit()
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ["persons", "works"]}
    conn.close()
    core = _finish(path, out / "pack-core.zip", "core", "core", CORE, stamp, schema,
                   {"narrators": counts["persons"], "works": counts["works"]})
    print(f"  pack-core.zip {core['size'] / 1e6:,.1f} MB: {counts['persons']:,} narrators, {counts['works']} works")

    # ---- the books, and each translation of them
    books = {}
    rows = src.execute("SELECT id, key, name FROM collections ORDER BY id").fetchall()
    for cid, key, name in rows:
        conn, path = new(f"book-{key}", BOOK)
        conn.execute("CREATE TABLE _links (node_id INTEGER PRIMARY KEY, hadith_id INTEGER NOT NULL)")
        _fill(conn, "sources", "id IN (SELECT source_id FROM s.editions WHERE collection_id = ?)", (cid,))
        _fill(conn, "collections", "id = ?", (cid,))
        _fill(conn, "hadiths", "collection_id = ?", (cid,))
        _fill(conn, "hadith_refs", "hadith_id IN (SELECT id FROM s.hadiths WHERE collection_id = ?)", (cid,))
        _fill(conn, "sections", "collection_id = ?", (cid,))
        _fill(conn, "editions", "collection_id = ? AND language = ?", (cid, ARABIC))
        _fill(conn, "texts", "edition_id IN (SELECT id FROM s.editions WHERE collection_id = ? AND language = ?)",
              (cid, ARABIC))
        _fill(conn, "section_titles",
              "edition_id IN (SELECT id FROM s.editions WHERE collection_id = ? AND language = ?)", (cid, ARABIC))
        _fill(conn, "isnads", "hadith_id IN (SELECT id FROM s.hadiths WHERE collection_id = ?)", (cid,))
        _fill(conn, "isnad_links", "isnad_id IN (SELECT i.id FROM s.isnads i JOIN s.hadiths h ON h.id = i.hadith_id "
              "WHERE h.collection_id = ?)", (cid,))
        # only the meetings of chains still there (a table without foreign keys: a chain read again leaves its old row
        # behind; 2026-12-20, 74 of them made the check fail)
        _fill(conn, "isnad_meetings", "hadith_id IN (SELECT id FROM s.hadiths WHERE collection_id = ?) "
              "AND isnad_id IN (SELECT id FROM s.isnads)", (cid,))
        _fill(conn, "grades", "hadith_id IN (SELECT id FROM s.hadiths WHERE collection_id = ?)", (cid,))
        _fill(conn, "works", "collection_id = ?", (cid,))
        _fill(conn, "work_nodes", "work_id IN (SELECT id FROM s.works WHERE collection_id = ?)", (cid,))
        conn.execute("INSERT INTO _links SELECT n.id, n.hadith_id FROM s.work_nodes n JOIN s.works w ON w.id = n.work_id "
                     "JOIN s.hadiths h ON h.id = n.hadith_id WHERE w.collection_id IS NULL AND h.collection_id = ?",
                     (cid,))
        norm = _norm(conn, src)
        conn.commit()
        n_hadith = conn.execute("SELECT COUNT(*) FROM hadiths").fetchone()[0]
        source = conn.execute("SELECT key FROM sources ORDER BY id LIMIT 1").fetchone()
        conn.close()
        entry = _finish(path, out / f"pack-{slug(key)}.zip", "book", key, BOOK + ["_links"], stamp, schema,
                        {"name": name, "source": source[0] if source else "", "hadith": n_hadith}, norm)
        langs = {}
        for (language,) in src.execute("SELECT DISTINCT language FROM editions WHERE collection_id = ? AND "
                                       "language IS NOT NULL AND language != ? ORDER BY language", (cid, ARABIC)):
            conn, path = new(f"lang-{key}-{language}", LANG)
            _fill(conn, "editions", "collection_id = ? AND language = ?", (cid, language))
            _fill(conn, "texts", "edition_id IN (SELECT id FROM s.editions WHERE collection_id = ? AND language = ?)",
                  (cid, language))
            _fill(conn, "section_titles",
                  "edition_id IN (SELECT id FROM s.editions WHERE collection_id = ? AND language = ?)", (cid, language))
            norm = _norm(conn, src)
            conn.commit()
            n_texts = conn.execute("SELECT COUNT(*) FROM texts").fetchone()[0]
            conn.close()
            langs[language] = _finish(path, out / f"pack-{slug(key)}-{slug(language)}.zip", "language",
                                      f"{key}/{language}", LANG, stamp, schema, {"texts": n_texts}, norm)
        entry["languages"] = langs
        books[key] = entry
        size = entry["size"] + sum(x["size"] for x in langs.values())
        print(f"  {key}: {n_hadith:,} hadith, {len(langs)} translation(s), {size / 1e6:,.1f} MB")
    takhrij = _takhrij(src, db, tmp, out, stamp, schema)
    counts = _counts(src, tmp, out, stamp, schema)
    named = _ids(src, db, tmp, out, stamp, schema)
    src.close()
    os.rmdir(tmp)
    info = {"format": FORMAT, "date": stamp, "schema": schema, "base": base, "core": core, "books": books}
    if takhrij:
        info["takhrij"] = takhrij
    info["counts"] = counts
    if named:
        info["ids"] = named
    (out / "packs.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return info


TAKHRIJ = ["books", "pairs"]


def _takhrij(src: sqlite3.Connection, db: Path, tmp: Path, out: Path, stamp: str, schema: int) -> dict | None:
    """pack-takhrij.zip: every pair of hadith_relations (isnady-takhrij) as book and number; None without any."""
    there = src.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'hadith_relations'").fetchone()
    pairs = src.execute("SELECT COUNT(*) FROM hadith_relations WHERE method LIKE 'isnady-takhrij%'").fetchone()[0] \
        if there else 0
    if not pairs:
        print("  no takhrij in the database: no pack-takhrij.zip (the phones match the books themselves)")
        return None
    path = tmp / "takhrij.db"
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA synchronous = OFF")
    conn.executescript("""
        CREATE TABLE books (id INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE);
        CREATE TABLE pairs (book_a INTEGER NOT NULL, number_a TEXT NOT NULL, book_b INTEGER NOT NULL,
                            number_b TEXT NOT NULL, kind TEXT NOT NULL, score REAL NOT NULL);""")
    conn.execute("ATTACH DATABASE ? AS s", (str(db),))
    conn.execute("INSERT INTO books SELECT id, key FROM s.collections")
    conn.execute("""INSERT INTO pairs SELECT ha.collection_id, ha.number, hb.collection_id, hb.number, r.kind, r.score
                    FROM s.hadith_relations r JOIN s.hadiths ha ON ha.id = r.hadith_a JOIN s.hadiths hb ON hb.id = r.hadith_b
                    WHERE r.method LIKE 'isnady-takhrij%' ORDER BY ha.collection_id, ha.number_sort, hb.collection_id""")
    method = conn.execute("SELECT method FROM s.hadith_relations WHERE method LIKE 'isnady-takhrij%' LIMIT 1").fetchone()[0]
    same = conn.execute("SELECT COUNT(*) FROM pairs WHERE kind = 'same'").fetchone()[0]
    conn.commit()
    conn.execute("DETACH DATABASE s")
    conn.close()
    entry = _finish(path, out / "pack-takhrij.zip", "takhrij", "takhrij", TAKHRIJ, stamp, schema,
                    {"pairs": pairs, "same": same, "same_report": pairs - same, "method": method}, {"method": method})
    print(f"  takhrij: {pairs:,} pairs ({same:,} the same hadith), {entry['size'] / 1e6:,.1f} MB")
    return entry


IDS = ["books", "ids"]


def _ids(src: sqlite3.Connection, db: Path, tmp: Path, out: Path, stamp: str, schema: int) -> dict | None:
    """pack-ids.zip: every hadith's isnady ID (hadith_refs, scheme 'isnady'; core.ids) as book and number, for the
    apps whose books came before the IDs (a book pack brings them with it; this gives them to what is installed)."""
    n = src.execute("SELECT COUNT(*) FROM hadith_refs WHERE scheme = 'isnady'").fetchone()[0]
    if not n:
        print("  no isnady IDs in the database: no pack-ids.zip")
        return None
    path = tmp / "ids.db"
    if path.exists():
        path.unlink()
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA synchronous = OFF")
    conn.executescript("""
        CREATE TABLE books (id INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE);
        CREATE TABLE ids (book INTEGER NOT NULL, number TEXT NOT NULL, id TEXT NOT NULL);""")
    conn.execute("ATTACH DATABASE ? AS s", (str(db),))
    conn.execute("INSERT INTO books SELECT id, key FROM s.collections")
    conn.execute("""INSERT INTO ids SELECT h.collection_id, h.number, r.value FROM s.hadith_refs r
                    JOIN s.hadiths h ON h.id = r.hadith_id WHERE r.scheme = 'isnady'
                    ORDER BY h.collection_id, h.number_sort""")
    conn.commit()
    conn.execute("DETACH DATABASE s")
    conn.close()
    entry = _finish(path, out / "pack-ids.zip", "ids", "ids", IDS, stamp, schema, {"ids": n})
    print(f"  ids: {n:,} isnady IDs, {entry['size'] / 1e6:,.1f} MB")
    return entry


COUNTS = ["books", "sahifa", "parallels", "sira", "figures", "roads", "desktop"]


def _counts(src: sqlite3.Connection, tmp: Path, out: Path, stamp: str, schema: int) -> dict:
    """pack-counts.zip: the counts the apps made over every Arabic text, made here once, by book and number."""
    from isnady.core import compare, sahifa, sira, turuq
    from isnady.core.normalize import normalize

    print("  counts: the written sources, the Sira's events, each book's figures and roads …")
    path = tmp / "counts.db"
    if path.exists():
        path.unlink()
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA synchronous = OFF")
    conn.executescript("""
        CREATE TABLE books (id INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE);
        CREATE TABLE sahifa (source TEXT NOT NULL, ord INTEGER NOT NULL, book INTEGER NOT NULL, number TEXT NOT NULL);
        CREATE TABLE parallels (book INTEGER NOT NULL, number TEXT NOT NULL, pbook INTEGER NOT NULL,
                                pnumber TEXT NOT NULL);
        CREATE TABLE sira (event TEXT NOT NULL, book INTEGER NOT NULL, number TEXT NOT NULL);
        CREATE TABLE figures (book INTEGER PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE roads (book INTEGER PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE desktop (name TEXT PRIMARY KEY, stamp TEXT NOT NULL, value TEXT NOT NULL);""")
    books = src.execute("SELECT id, key FROM collections ORDER BY id").fetchall()
    conn.executemany("INSERT INTO books VALUES (?, ?)", books)
    ref = {hid: (cid, num) for hid, cid, num in src.execute("SELECT id, collection_id, number FROM hadiths")}

    # the written sources: each one's hadith in the order of the books, and Hammam's parallels
    data = sahifa._counted(src)
    lists = {"hammam": data["hammam"]["items"], **data["found"]}
    rows = [(sid, i, *ref[h]) for sid, ids in lists.items() for i, h in enumerate(ids) if h in ref]
    conn.executemany("INSERT INTO sahifa VALUES (?, ?, ?, ?)", rows)
    pairs = [(*ref[int(item)], *ref[p]) for item, ps in data["hammam"]["parallels"].items() for p in ps
             if int(item) in ref and p in ref]
    conn.executemany("INSERT INTO parallels VALUES (?, ?, ?, ?)", pairs)

    # the Sira: every Arabic text of a Sunni book that holds an event's phrase (sira._counted, with its book and number)
    phrases = {e["id"]: normalize(e["phrase"]) for e in sira.EVENTS if e.get("phrase")}
    named = []
    for cid, num, t in src.execute(
            """SELECT h.collection_id, h.number, t.text FROM texts t JOIN editions e ON e.id = t.edition_id
               JOIN hadiths h ON h.id = t.hadith_id JOIN collections c ON c.id = h.collection_id
               WHERE e.language = 'Arabic' AND COALESCE(c.tradition, 'sunni') = 'sunni'"""):
        n = normalize(t)
        named.extend((k, cid, num) for k, p in phrases.items() if p in n)
    conn.executemany("INSERT INTO sira VALUES (?, ?, ?)", named)

    # each book's figures, and its roads over every book (the takhrij of this database)
    for cid, key in books:
        f = compare.book_figures(src, key)
        if not f or not f["hadith"]:
            continue
        conn.execute("INSERT INTO figures VALUES (?, ?)",
                     (cid, json.dumps({k: v for k, v in f.items() if k not in ("key", "title")})))
        conn.execute("INSERT INTO roads VALUES (?, ?)", (cid, json.dumps(turuq.book_summary(src, key))))
    n_roads = conn.execute("SELECT COUNT(*) FROM roads").fetchone()[0]

    # the desktop's kept counts of this very database (core.ready, 0.8.59): a desktop whose database is this one
    # (its stamp, core.cache) takes them into cache/ and counts nothing (core.packs.ready_counts)
    conn.executemany("INSERT INTO desktop VALUES (?, ?, ?)", _desktop_counts(src))
    n_desktop = conn.execute("SELECT COUNT(*) FROM desktop").fetchone()[0]
    conn.commit()
    conn.close()
    entry = _finish(path, out / "pack-counts.zip", "counts", "counts", COUNTS, stamp, schema,
                    {"sahifa": len(rows), "parallels": len(pairs), "sira": len(named), "books": n_roads,
                     "desktop": n_desktop})
    print(f"  counts: {len(rows):,} hadith of the written sources, {len(pairs):,} parallels, {len(named):,} texts "
          f"naming an event of the Sira, {n_roads} books' figures and roads, {n_desktop} of the desktop's counts, "
          f"{entry['size'] / 1e6:,.1f} MB")
    return entry


def _desktop_counts(src: sqlite3.Connection) -> list[tuple[str, str, str]]:
    """(name, stamp, value) of each of core.ready's counts over src, as core.cache keeps them in cache/<name>.json —
    counted in memory here (nothing is written to this computer's cache/)."""
    from isnady.core import cache, ready

    keep_file = cache._file
    cache._file = lambda _name: None
    try:
        ready.make(src, lambda name: print(f"    desktop: {name}"))
    finally:
        cache._file = keep_file
    db = cache._db(src)
    out = []
    # every value kept on the way (each prophet's hadith, the books' languages …), not only ready.names()
    for (where, name), (stamp, value) in list(cache._MEMORY.items()):
        if where == db:
            out.append((name, json.dumps(stamp), json.dumps(cache._pack(value), ensure_ascii=False)))
    return out


def add_counts(data: Path) -> dict:
    """pack-counts.zip for the ready database isnady-data already published (database.json's date), added to its
    packs.json: the packs and the database stay as they are. isnady-data/release/isnady-db-<date>.zip is read."""
    repo = data
    info_path = repo / "packs.json"
    info = json.loads(info_path.read_text(encoding="utf-8"))
    stamp = json.loads((repo / "database.json").read_text(encoding="utf-8"))["date"]
    if info.get("date") != stamp:
        raise SystemExit(f"packs.json is of {info.get('date')}, database.json of {stamp}: publish again")
    z = repo / "release" / f"isnady-db-{stamp}.zip"
    if not z.exists():
        raise SystemExit(f"{z} is not there (gh release download db-{stamp} -R bayramkotan/isnady-data "
                         f"-p isnady-db-{stamp}.zip -D {repo / 'release'})")
    out = repo / "release" / "packs"
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="isnady-counts-"))
    try:
        print(f"Reading {z.name} …")
        with zipfile.ZipFile(z) as zf:
            zf.extract("isnady.db", tmp)
        src = sqlite3.connect(tmp / "isnady.db")
        try:
            if (src.execute("SELECT value FROM core_meta WHERE key = 'pack_build'").fetchone() or [""])[0] != stamp:
                raise SystemExit(f"{z.name} is not the database the packs of {stamp} were cut from")
            entry = _counts(src, tmp, out, stamp, info.get("schema", 0))
        finally:
            src.close()
    finally:
        for f in tmp.iterdir():
            f.unlink()
        os.rmdir(tmp)
    info["counts"] = entry
    info_path.write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


# ------------------------------------------------------------------ adding a pack, as the apps do
def apply_takhrij(conn: sqlite3.Connection, pack_db: Path) -> int:
    """The pairs of pack-takhrij whose two hadith are both in the database, by book and number, in place of the
    takhrij there was (the apps do the same, in Rust); how many."""
    conn.execute("ATTACH DATABASE ? AS p", (str(pack_db),))
    try:
        method = conn.execute("SELECT value FROM p._pack WHERE key = 'method'").fetchone()[0]
        conn.execute("BEGIN")
        try:
            conn.execute("DELETE FROM hadith_relations WHERE method LIKE 'isnady-takhrij%'")
            cur = conn.execute(
                """INSERT OR IGNORE INTO hadith_relations (hadith_a, hadith_b, kind, score, method)
                   SELECT MIN(ha.id, hb.id), MAX(ha.id, hb.id), r.kind, r.score, ?
                   FROM p.pairs r
                   JOIN p.books ba ON ba.id = r.book_a JOIN collections ca ON ca.key = ba.key
                   JOIN hadiths ha ON ha.collection_id = ca.id AND ha.number = r.number_a
                   JOIN p.books bb ON bb.id = r.book_b JOIN collections cb ON cb.key = bb.key
                   JOIN hadiths hb ON hb.collection_id = cb.id AND hb.number = r.number_b""", (method,))
            conn.execute("COMMIT")
        except Exception:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        return cur.rowcount
    finally:
        conn.execute("DETACH DATABASE p")


def _kind(pack_db: Path) -> str:
    p = sqlite3.connect(pack_db)
    try:
        row = p.execute("SELECT value FROM _pack WHERE key = 'kind'").fetchone()
    finally:
        p.close()
    return row[0] if row else ""

def apply(conn: sqlite3.Connection, pack_db: Path) -> None:
    """Add one pack's rows to an isnady database (the apps do the same, in Rust)."""
    if _kind(pack_db) == "takhrij":
        apply_takhrij(conn, pack_db)
        return
    conn.execute("ATTACH DATABASE ? AS p", (str(pack_db),))
    try:
        meta = dict(conn.execute("SELECT key, value FROM p._pack").fetchall())
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        for t in meta["tables"].split(","):
            if t == "_links":
                continue
            cols = [r[1] for r in conn.execute(f"PRAGMA p.table_info({t})")]
            have = {r[1] for r in conn.execute(f"PRAGMA main.table_info({t})")}
            cols = [c for c in cols if c in have]
            names = ",".join(f'"{c}"' for c in cols)
            conn.execute(f"INSERT OR IGNORE INTO main.{t} ({names}) SELECT {names} FROM p.{t}")
        if "_links" in meta["tables"].split(","):
            conn.execute("UPDATE work_nodes SET hadith_id = (SELECT l.hadith_id FROM p._links l WHERE l.node_id = "
                         "work_nodes.id) WHERE id IN (SELECT node_id FROM p._links)")
        conn.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("DETACH DATABASE p")


def _schema_of(db: Path) -> list[str]:
    src = sqlite3.connect(db)
    sqls = [s for (s,) in src.execute(
        "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'texts_fts%' AND name NOT LIKE "
        "'sqlite_%' ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 ELSE 2 END")]
    version = src.execute("PRAGMA user_version").fetchone()[0]
    src.close()
    return sqls + [f"PRAGMA user_version = {version}"]


def check(db: Path, out: Path, only: list[str] | None = None) -> bool:
    """A database built from the packs (all, or the core and the books named) against the one they came from."""
    info = json.loads((out / "packs.json").read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp(prefix="isnady-packcheck-"))
    target = tmp / "isnady.db"
    conn = sqlite3.connect(target, isolation_level=None)
    for sql in _schema_of(db):
        conn.execute(sql)

    def add(entry: dict) -> None:
        z = out / entry["file"]
        if _sha(z) != entry["sha256"]:
            raise SystemExit(f"{z.name}: sha256 does not match packs.json")
        with zipfile.ZipFile(z) as zf:
            zf.extract("pack.db", tmp)
        apply(conn, tmp / "pack.db")
        (tmp / "pack.db").unlink()

    add(info["core"])
    keys = only or list(info["books"])
    for k in keys:
        add(info["books"][k])
        for lang in info["books"][k]["languages"].values():
            add(lang)
    if info.get("takhrij"):
        add(info["takhrij"])
    ok = True
    bad = conn.execute("PRAGMA foreign_key_check").fetchall()
    if bad:
        print(f"  foreign keys broken: {len(bad)} (first: {bad[0]})")
        ok = False
    if not only:
        conn.execute("ATTACH DATABASE ? AS s", (str(db),))
        for t in sorted(set(CORE + BOOK)):
            only_data = " WHERE key NOT IN ('index_ready', 'normalizer_version', 'pack_build')" if t == "core_meta" else ""
            mine = conn.execute(f"SELECT COUNT(*) FROM main.{t}{only_data}").fetchone()[0]
            if t == "isnad_meetings":  # a table without foreign keys: rows of chains removed since are not carried
                only_data = " WHERE isnad_id IN (SELECT id FROM s.isnads)"
            theirs = conn.execute(f"SELECT COUNT(*) FROM s.{t}{only_data}").fetchone()[0]
            if mine != theirs:
                print(f"  {t}: {mine:,} rows from the packs, {theirs:,} in the database")
                ok = False
        if info.get("takhrij"):
            # the same pairs as the database's, by their ids (the packs keep the ids of the database they came from)
            q = ("SELECT hadith_a, hadith_b, kind, score FROM {}.hadith_relations WHERE method LIKE 'isnady-takhrij%' "
                 "EXCEPT SELECT hadith_a, hadith_b, kind, score FROM {}.hadith_relations WHERE method LIKE 'isnady-takhrij%'")
            lost = conn.execute(f"SELECT COUNT(*) FROM ({q.format('s', 'main')})").fetchone()[0]
            more = conn.execute(f"SELECT COUNT(*) FROM ({q.format('main', 's')})").fetchone()[0]
            if lost or more:
                print(f"  hadith_relations: {lost:,} pairs of the database not from the packs, {more:,} not in it")
                ok = False
        diff = conn.execute("SELECT COUNT(*) FROM main.work_nodes m JOIN s.work_nodes o ON o.id = m.id "
                            "WHERE m.hadith_id IS NOT o.hadith_id").fetchone()[0]
        if diff:
            print(f"  work_nodes: {diff} pointing elsewhere than in the database")
            ok = False
        conn.execute("DETACH DATABASE s")
    conn.close()
    target.unlink()
    os.rmdir(tmp)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("db", help="the ready database (isnady.db, as publish_database.py leaves it before zipping); "
                               "with --counts: the isnady-data folder")
    ap.add_argument("out", nargs="?", help="the folder of the packs")
    ap.add_argument("--date", help="the date of the ready database (its release is db-<date>)")
    ap.add_argument("--base", default="", help="where the packs are downloaded from (the release's address)")
    ap.add_argument("--counts", action="store_true",
                    help="only pack-counts.zip, for the ready database isnady-data already published")
    a = ap.parse_args()
    if a.counts:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))  # this checkout's isnady.core
        add_counts(Path(a.db))
        return 0
    if not a.out or not a.date:
        ap.error("the folder of the packs and --date are needed")
    db, out = Path(a.db), Path(a.out)
    build(db, out, a.date, a.base)
    print("Checking: every pack together, then a book on its own …")
    ok = check(db, out)
    first = next(iter(json.loads((out / "packs.json").read_text(encoding="utf-8"))["books"]), None)
    if first:
        ok = check(db, out, [first]) and ok
    print("the packs give the same database" if ok else "THE PACKS DO NOT GIVE THE SAME DATABASE")
    return 0 if ok else 4


if __name__ == "__main__":
    sys.exit(main())
