"""Books as prepared packs (0.8.12): a book's rows as the publisher's computer made them, added here at once.

tools/build_packs.py cuts each ready database into packs (pack-core.zip: the narrators and the works that are not a
hadith book; pack-<book>.zip: a hadith book with its chains and their narrators already found; pack-<book>-<lang>.zip:
one translation) and packs.json names them. Reading a book from its raw files splits every chain and looks for every
narrator among 17,930 on this computer — minutes for a large book; a pack carries the result.

Bayram, 2026-12-11: "default olarak işlenmiş bilgi olsun, tabi ayarlar altında olsun, kullanıcı mobile'daki gibi
değiştirebilsin" — sources.fetch: "packs" (the default) or "raw" (every book read and processed here, as before).

Two ways of adding them:

  * the database is empty, or was made from packs of the same date (core_meta "pack_build"): the rows go in with
    their own ids, as on the phone — the core first, then the book, its translations, its links;
  * otherwise (a database built here from raw files: other ids): the rows are matched by what names them — a
    source, a narrator, a book by its key, a hadith by its book and number, a translation by its source and key —
    and added under this database's own ids. Chains go in only for hadith that have none here yet. When the
    narrators were found here differently (another matcher, the guesses, rules of one's own, a narrator this
    database lacks) the new chains' narrators are looked for here instead (link_narrators).

A book the packs do not have (a user's own file, another repository, a translation not packed, a schema of another
version) is read from its raw files as before; after that the database no longer has the packs' ids
("pack_build" goes) and later packs are matched by key.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import urllib.parse
import zipfile
from pathlib import Path

from isnady.core.i18n import tr

# Kotan Tech first; fetch.mirrors falls back to bayramkotan, then isnady.net
INFO_URL = "https://raw.githubusercontent.com/kotan-tech/isnady-data/main/packs.json"
FORMAT = 1
MODES = ("packs", "raw")
ARABIC = "Arabic"


def mode() -> str:
    from isnady import config

    value = str(config.get("sources.fetch") or "packs")
    return value if value in MODES else "packs"


def info_location() -> str:
    """ISNADY_PACKS_INFO, else packs.json at the place of isnady-data chosen in Data sources (Kotan Tech's by
    default; the next places when it does not answer, fetch.mirrors)."""
    from isnady.core import repositories

    return os.environ.get("ISNADY_PACKS_INFO") or repositories.own_base() + "packs.json"


_INFO: dict | None = None


def info(refresh: bool = False) -> dict | None:
    """packs.json (read once a session); None when it cannot be read."""
    global _INFO
    if _INFO is not None and not refresh:
        return _INFO
    from isnady.data import fetch

    location = info_location()
    try:
        data = json.loads(fetch.read_bytes(location, timeout=30).decode("utf-8"))
    except Exception:  # noqa: BLE001 — no packs: the raw files, as before
        return None
    if not isinstance(data, dict) or data.get("format") != FORMAT or "books" not in data:
        return None
    base = str(data.get("base") or "")
    # the packs from the place packs.json was read at; on GitHub, Kotan Tech's release first; then each other place
    # (packs.json's mirrors: kotan-tech, isnady.net; its own base, bayramkotan's release), in that order (_bases)
    others = data.get("mirrors") if isinstance(data.get("mirrors"), dict) else {}
    if others.get("kotan-tech") and "raw.githubusercontent.com/" in location:
        base = str(others["kotan-tech"])

    def whole(b: str) -> str:
        if not fetch.is_url(b) and not os.path.isabs(b):
            b = urllib.parse.urljoin(location, b) if fetch.is_url(location) else \
                str(Path(location).expanduser().parent / b)
        return b if b.endswith(("/", os.sep)) else b + "/"

    data["_base"] = whole(base)
    bases = [data["_base"]]
    for b in [others.get("kotan-tech"), str(data.get("base") or ""), others.get("isnady.net")]:
        if b and fetch.is_url(str(b)) and whole(str(b)) not in bases:
            bases.append(whole(str(b)))
    data["_bases"] = bases
    _INFO = data
    return data


def forget(conn: sqlite3.Connection) -> None:
    """A book read from its raw files: the database no longer has only the packs' ids."""
    try:
        with conn:
            conn.execute("DELETE FROM core_meta WHERE key = 'pack_build'")
    except sqlite3.OperationalError:
        pass


# ------------------------------------------------------------------ which books can come as packs
def _names(codes: list[str]) -> dict[str, str]:
    from isnady.core.catalog import LANGUAGE_NAMES

    return {c: LANGUAGE_NAMES.get(c, c) for c in codes}


def plan(entry, codes: list[str] | None, data: dict | None = None) -> dict | None:
    """The packs of this book with these languages, or None when it is read from its raw files."""
    from isnady.core import repositories
    from isnady.core.catalog import DEFAULT_LANGUAGES, code_for
    from isnady.data.db import SCHEMA_VERSION

    if mode() != "packs" or not entry.builtin or entry.kind != "hadith" or not entry.book:
        return None
    if entry.repo and not repositories.is_own(entry.repo):
        return None
    data = data or info()
    if not data or data.get("schema") != SCHEMA_VERSION:
        return None
    book = data["books"].get(entry.book)
    if not book or (book.get("source") and book["source"] != entry.source_key):
        return None
    wanted = [c for c in (codes or DEFAULT_LANGUAGES) if not entry.languages or c in entry.languages] or ["ara"]
    by_code = {code_for(name): name for name in book.get("languages", {})}
    langs = []
    for c in wanted:
        if c == "ara" or code_for(c) == "ara":
            continue
        name = by_code.get(code_for(c))
        if name is None:
            return None                       # a translation not packed: the whole book from its files
        langs.append(name)
    return {"entry": entry, "book": book, "languages": langs}


# ------------------------------------------------------------------ downloading
def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _folder(data: dict) -> Path:
    from isnady.data.paths import data_dir

    root = data_dir() / "packs"
    here = root / str(data.get("date") or "undated")
    if root.is_dir():
        for old in root.iterdir():
            if old.is_dir() and old != here:
                shutil.rmtree(old, ignore_errors=True)
    here.mkdir(parents=True, exist_ok=True)
    return here


def _fresh(data: dict, item: dict) -> bool:
    """This pack is here already, whole (its size and sha256 as packs.json has them)."""
    z = _folder(data) / item["file"]
    return z.exists() and z.stat().st_size == item["size"] and _sha(z) == item["sha256"]


def _fetch(data: dict, item: dict, progress=None) -> Path:
    """A pack's pack.db, downloaded (or kept from before) and checked."""
    from isnady.data import fetch

    folder = _folder(data)
    z = folder / item["file"]
    if not _fresh(data, item):
        say = progress or (lambda _m: None)
        mb = max(1, round(item["size"] / 1e6))
        say(tr("Downloading {name} ({mb} MB)", name=item["file"], mb=mb))
        part = z.with_name(z.name + ".part")
        error = None
        for base in data.get("_bases") or [data["_base"]]:
            try:
                fetch.save_to(base + item["file"], part)
                error = None
                break
            except fetch.ResourceError as exc:
                error = exc
        if error is not None:
            raise error
        if _sha(part) != item["sha256"]:
            part.unlink(missing_ok=True)
            raise ValueError(f"{item['file']}: sha256 does not match packs.json")
        os.replace(part, z)
    db = folder / (z.stem + ".db")
    if not db.exists():
        with zipfile.ZipFile(z) as zf, zf.open("pack.db") as src, open(db.with_suffix(".part"), "wb") as out:
            shutil.copyfileobj(src, out, 1 << 20)
        os.replace(db.with_suffix(".part"), db)
    return db


# ------------------------------------------------------------------ adding: the same ids
def _build_of(conn: sqlite3.Connection) -> str | None:
    try:
        row = conn.execute("SELECT value FROM core_meta WHERE key = 'pack_build'").fetchone()
    except sqlite3.OperationalError:
        return None
    return row[0] if row else None


def _empty(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT (SELECT COUNT(*) FROM persons) + (SELECT COUNT(*) FROM collections)").fetchone()[0] == 0


def _columns(conn: sqlite3.Connection, schema: str, table: str) -> list[str]:
    return [r[1] for r in conn.execute(f"PRAGMA {schema}.table_info({table})")]


def _apply(conn: sqlite3.Connection, pack_db: Path, build: str) -> None:
    """One pack's rows with their own ids (tools/build_packs.apply)."""
    conn.commit()
    conn.execute("ATTACH DATABASE ? AS p", (str(pack_db),))
    try:
        meta = dict(conn.execute("SELECT key, value FROM p._pack").fetchall())
        if meta.get("build") != build:
            raise ValueError(f"{pack_db.name}: a pack of {meta.get('build')}, not of {build}")
        conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        tables = meta["tables"].split(",")
        for t in tables:
            if t == "_links":
                continue
            if not _columns(conn, "main", t):
                (sql,) = conn.execute("SELECT sql FROM p.sqlite_master WHERE type = 'table' AND name = ?",
                                      (t,)).fetchone()
                conn.execute(sql)
            have = set(_columns(conn, "main", t))
            cols = [c for c in _columns(conn, "p", t) if c in have]
            names = ",".join(f'"{c}"' for c in cols)
            conn.execute(f"INSERT OR IGNORE INTO main.{t} ({names}) SELECT {names} FROM p.{t}")
        if "_links" in tables:
            conn.execute("UPDATE work_nodes SET hadith_id = (SELECT l.hadith_id FROM p._links l WHERE l.node_id = "
                         "work_nodes.id) WHERE id IN (SELECT node_id FROM p._links)")
        conn.execute("COMMIT")
        # the pack's normalised texts into the search index as they are (0.8.53): no normalising them again here
        from isnady.core import search

        search.adopt_norm(conn, meta.get("normalizer"))
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("DETACH DATABASE p")


# ------------------------------------------------------------------ adding: matched by key
def _matcher_differs(conn: sqlite3.Connection) -> bool:
    """The packs' narrators were found otherwise than they would be here."""
    from isnady.core import narrator_rules, narrators
    from isnady.core.isnad import PARSER_ID

    row = conn.execute("SELECT value FROM c.core_meta WHERE key = 'narrator_matcher'").fetchone()
    if row is None:
        return True
    parts = row[0].split("|")
    theirs_guess = "guess" in parts
    theirs_rules = any(p.startswith("rules:") for p in parts)
    return (parts[0] != narrators.MATCHER_ID or len(parts) < 3 or parts[2] != PARSER_ID
            or theirs_guess != narrators.guesses_on(conn) or theirs_rules or bool(narrator_rules.stored(conn)))


def _merge(conn: sqlite3.Connection, core_db: Path, book_db: Path, lang_dbs: list[Path]) -> dict:
    """A book (and translations) added under this database's own ids. Returns counts."""
    from isnady.core import tahwil_meet

    tahwil_meet._table(conn)
    conn.commit()
    conn.execute("ATTACH DATABASE ? AS c", (str(core_db),))
    conn.execute("ATTACH DATABASE ? AS p", (str(book_db),))
    out = {"hadith": 0, "texts": 0, "chains": 0, "relink": False}
    try:
        relink = _matcher_differs(conn)
        x = conn.execute
        x("BEGIN")
        x("PRAGMA defer_foreign_keys = ON")
        for t in ("m_src", "m_per", "m_col", "m_sec", "m_had", "m_ed", "m_isn"):
            x(f"DROP TABLE IF EXISTS temp.{t}")
            x(f"CREATE TEMP TABLE {t} (old INTEGER PRIMARY KEY, new INTEGER)")
        _sources(conn, ["SELECT source_id FROM p.editions", "SELECT source_id FROM p.isnads WHERE source_id IS NOT NULL",
                        "SELECT source_id FROM p.grades"])
        x("INSERT INTO m_per SELECT s.id, m.id FROM c.persons s JOIN main.persons m ON m.key = s.key")
        missing = x("SELECT COUNT(*) FROM (SELECT person_id FROM p.isnad_links WHERE person_id IS NOT NULL "
                    "UNION SELECT grader_id FROM p.grades WHERE grader_id IS NOT NULL) WHERE person_id NOT IN "
                    "(SELECT old FROM m_per)").fetchone()[0]
        relink = relink or missing > 0
        out["relink"] = relink
        # the book
        x("INSERT OR IGNORE INTO main.collections (key, name, compiler_id, tradition) SELECT c.key, c.name, "
          "(SELECT new FROM m_per WHERE old = c.compiler_id), c.tradition FROM p.collections c")
        x("INSERT INTO m_col SELECT s.id, m.id FROM p.collections s JOIN main.collections m ON m.key = s.key")
        x("INSERT OR IGNORE INTO main.sections (collection_id, number, first_number, last_number) "
          "SELECT m.new, s.number, s.first_number, s.last_number FROM p.sections s JOIN m_col m ON m.old = s.collection_id")
        x("INSERT INTO m_sec SELECT s.id, t.id FROM p.sections s JOIN m_col m ON m.old = s.collection_id "
          "JOIN main.sections t ON t.collection_id = m.new AND t.number = s.number")
        before = x("SELECT COUNT(*) FROM main.hadiths").fetchone()[0]
        x("INSERT OR IGNORE INTO main.hadiths (collection_id, number, number_sort, section_number) "
          "SELECT m.new, h.number, h.number_sort, h.section_number FROM p.hadiths h JOIN m_col m ON m.old = h.collection_id")
        out["hadith"] = x("SELECT COUNT(*) FROM main.hadiths").fetchone()[0] - before
        x("INSERT INTO m_had SELECT h.id, t.id FROM p.hadiths h JOIN m_col m ON m.old = h.collection_id "
          "JOIN main.hadiths t ON t.collection_id = m.new AND t.number = h.number")
        x("INSERT OR IGNORE INTO main.hadith_refs (hadith_id, scheme, value) SELECT m.new, r.scheme, r.value "
          "FROM p.hadith_refs r JOIN m_had m ON m.old = r.hadith_id")
        out["texts"] += _editions(conn, "p")
        # the chains, for the hadith that have none here
        off = x("SELECT COALESCE((SELECT MAX(id) FROM main.isnads), 0) + 1 - COALESCE((SELECT MIN(id) FROM p.isnads), 0)"
                ).fetchone()[0]
        x("INSERT INTO m_isn SELECT i.id, i.id + ? FROM p.isnads i JOIN m_had m ON m.old = i.hadith_id "
          "WHERE m.new NOT IN (SELECT hadith_id FROM main.isnads)", (off,))
        cols = [c for c in _columns(conn, "p", "isnads") if c not in ("id", "hadith_id", "source_id")
                and c in _columns(conn, "main", "isnads")]
        names = ",".join(f'i."{c}"' for c in cols)
        x(f"INSERT INTO main.isnads (id, hadith_id, source_id, {','.join(cols)}) SELECT n.new, h.new, "
          f"(SELECT new FROM m_src WHERE old = i.source_id), {names} FROM p.isnads i JOIN m_isn n ON n.old = i.id "
          "JOIN m_had h ON h.old = i.hadith_id")
        out["chains"] = x("SELECT COUNT(*) FROM m_isn").fetchone()[0]
        if relink:
            x("INSERT INTO main.isnad_links (isnad_id, position, raw_name, person_id, match_confidence, candidates, "
              "transmission) SELECT n.new, l.position, l.raw_name, NULL, NULL, NULL, l.transmission "
              "FROM p.isnad_links l JOIN m_isn n ON n.old = l.isnad_id")
        else:
            x("INSERT INTO main.isnad_links (isnad_id, position, raw_name, person_id, match_confidence, candidates, "
              "transmission) SELECT n.new, l.position, l.raw_name, (SELECT new FROM m_per WHERE old = l.person_id), "
              "l.match_confidence, l.candidates, l.transmission FROM p.isnad_links l JOIN m_isn n ON n.old = l.isnad_id")
        if _columns(conn, "p", "isnad_meetings") and _columns(conn, "main", "isnad_meetings"):
            # rows left by chains removed since (the table has no foreign keys): never taken for the new ones
            x("DELETE FROM main.isnad_meetings WHERE isnad_id NOT IN (SELECT id FROM main.isnads)")
            x("INSERT OR IGNORE INTO main.isnad_meetings (isnad_id, hadith_id, ordinal, first_position, first_name, "
              "student_id, teacher_id, attested, reaches_before, ends_before) SELECT n.new, h.new, g.ordinal, "
              "g.first_position, g.first_name, (SELECT new FROM m_per WHERE old = g.student_id), "
              "(SELECT new FROM m_per WHERE old = g.teacher_id), g.attested, g.reaches_before, g.ends_before "
              "FROM p.isnad_meetings g JOIN m_isn n ON n.old = g.isnad_id JOIN m_had h ON h.old = g.hadith_id")
        x("INSERT OR IGNORE INTO main.grades (hadith_id, isnad_id, grader_id, grader_name, grade, source_id) "
          "SELECT h.new, (SELECT new FROM m_isn WHERE old = g.isnad_id), (SELECT new FROM m_per WHERE old = g.grader_id), "
          "g.grader_name, g.grade, s.new FROM p.grades g JOIN m_had h ON h.old = g.hadith_id "
          "JOIN m_src s ON s.old = g.source_id")
        x("COMMIT")
        for lang in lang_dbs:
            x("ATTACH DATABASE ? AS l", (str(lang),))
            try:
                x("BEGIN")
                x("PRAGMA defer_foreign_keys = ON")
                _sources(conn, ["SELECT source_id FROM l.editions"])
                out["texts"] += _editions(conn, "l")
                x("COMMIT")
            except Exception:
                if conn.in_transaction:
                    x("ROLLBACK")
                raise
            finally:
                x("DETACH DATABASE l")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("DETACH DATABASE p")
        conn.execute("DETACH DATABASE c")
    return out


def _sources(conn: sqlite3.Connection, used: list[str]) -> None:
    """The sources these rows name, added when missing (the core lists every source of that date); m_src filled."""
    x = conn.execute
    x("CREATE TEMP TABLE IF NOT EXISTS used_src (id INTEGER PRIMARY KEY)")
    x("DELETE FROM temp.used_src")
    for sql in used:
        x(f"INSERT OR IGNORE INTO temp.used_src {sql}")
    cols = [c for c in _columns(conn, "c", "sources") if c != "id" and c in _columns(conn, "main", "sources")]
    names = ",".join(f'"{c}"' for c in cols)
    x(f"INSERT OR IGNORE INTO main.sources ({names}) SELECT {names} FROM c.sources WHERE id IN "
      "(SELECT id FROM temp.used_src) AND key NOT IN (SELECT key FROM main.sources)")
    x("DELETE FROM m_src")
    x("INSERT INTO m_src SELECT s.id, m.id FROM c.sources s JOIN main.sources m ON m.key = s.key")


def _editions(conn: sqlite3.Connection, schema: str) -> int:
    """The editions, texts and chapter titles of one pack (p: the book's Arabic; l: a translation), by key."""
    x = conn.execute
    cols = [c for c in _columns(conn, schema, "editions") if c not in ("id", "source_id", "collection_id")
            and c in _columns(conn, "main", "editions")]
    names = ",".join(f'e."{c}"' for c in cols)
    x(f"INSERT OR IGNORE INTO main.editions (source_id, collection_id, {','.join(cols)}) SELECT s.new, m.new, "
      f"{names} FROM {schema}.editions e JOIN m_src s ON s.old = e.source_id JOIN m_col m ON m.old = e.collection_id")
    x("DELETE FROM m_ed")
    x(f"INSERT INTO m_ed SELECT e.id, t.id FROM {schema}.editions e JOIN m_src s ON s.old = e.source_id "
      "JOIN main.editions t ON t.source_id = s.new AND t.key = e.key")
    cur = x(f"INSERT OR IGNORE INTO main.texts (hadith_id, edition_id, text) SELECT h.new, d.new, t.text "
            f"FROM {schema}.texts t JOIN m_had h ON h.old = t.hadith_id JOIN m_ed d ON d.old = t.edition_id")
    added = cur.rowcount
    x(f"INSERT OR IGNORE INTO main.section_titles (section_id, edition_id, title) SELECT s.new, d.new, t.title "
      f"FROM {schema}.section_titles t JOIN m_sec s ON s.old = t.section_id JOIN m_ed d ON d.old = t.edition_id")
    x("UPDATE main.editions SET text_count = (SELECT COUNT(*) FROM main.texts WHERE edition_id = editions.id) "
      "WHERE id IN (SELECT new FROM m_ed)")
    return max(added, 0)


# ------------------------------------------------------------------ the books
def import_books(conn: sqlite3.Connection, plans: list[dict], progress=None) -> tuple[list, list, bool]:
    """Add these books from their packs. Returns (imported [(title, ImportReport)], failed [(plan, why)], whether the
    core was added — the narrators and the works that are not a hadith book, as the packs' date has them): a book
    that failed is read from its raw files by the caller. The derived tables are the caller's (imports.finish)."""
    say = progress or (lambda _m: None)
    data = info()
    imported: list = []
    failed: list = []
    if not plans or data is None:
        return imported, [(p, "no packs.json") for p in plans], False
    build = str(data.get("date"))
    try:
        core = _fetch(data, data["core"], say)
    except Exception as exc:  # noqa: BLE001 — every book from its files
        return imported, [(p, str(exc)) for p in plans], False
    had = _build_of(conn)
    same = had == build or (had is None and _empty(conn))
    core_added = False
    if same and had is None:
        say(tr("Adding the narrators"))
        try:
            _apply(conn, core, build)
            core_added = True
        except Exception as exc:  # noqa: BLE001 — every book from its files
            return imported, [(p, str(exc)) for p in plans], False
    # every pack downloaded beside the work, six at a time, while the books are added one by one in their order
    # (2026-12-17: "telefonda çok hızlı indirirken bu ne" — a first start waited for 110 packs one after the other,
    # each its own connection to GitHub, with the database idle meanwhile)
    from concurrent.futures import ThreadPoolExecutor

    # the downloads say nothing on their threads: the messages come here in the books' order, one for each pack that
    # was not here yet, as when they came one by one (the parity of iy and iy-rs compares them word for word)
    pool = ThreadPoolExecutor(max_workers=_PARALLEL, thread_name_prefix="isnady-pack")
    ahead = []
    for p in plans:
        items = [p["book"]] + [p["book"]["languages"][n] for n in p["languages"]]
        ahead.append([(item, not _fresh(data, item), pool.submit(_fetch, data, item)) for item in items])
    try:
        return _add_each(conn, plans, ahead, data, core, build, same, imported, failed, core_added, say)
    finally:
        for jobs in ahead:
            for _item, _new, job in jobs:
                job.cancel()
        pool.shutdown(wait=True)


_PARALLEL = 6


def _add_each(conn, plans, ahead, data, core, build, same, imported, failed, core_added, say):
    from isnady.core import log
    from isnady.data.importers.base import ImportReport

    from isnady.core import progress

    for k, (p, jobs) in enumerate(zip(plans, ahead)):
        entry, book = p["entry"], p["book"]
        progress.tick(k, len(plans))
        try:
            files = []
            for item, new, job in jobs:
                if new:
                    say(tr("Downloading {name} ({mb} MB)", name=item["file"], mb=max(1, round(item["size"] / 1e6))))
                files.append(job.result())
            say(tr("Adding {title}", title=entry.title))
            with log.timed("import", f"packs {entry.book} ({', '.join(p['languages']) or 'Arabic'})"):
                if same:
                    for f in files:
                        _apply(conn, f, build)
                    counts = {"hadith": book.get("hadith", 0), "relink": False,
                              "texts": sum(book["languages"][n].get("texts", 0) for n in p["languages"])}
                else:
                    counts = _merge(conn, core, files[0], files[1:])
            report = ImportReport(source_key=entry.source_key, editions=[ARABIC] + p["languages"],
                                  texts=counts.get("texts", 0), new_hadiths=counts.get("hadith", 0))
            if counts.get("relink"):
                report.warnings.append("narrators looked for here")
            imported.append((entry.title, report))
        except Exception as exc:  # noqa: BLE001 — this book from its files
            log.get("import").warning("packs: %s: %s", entry.book, exc)
            failed.append((p, str(exc)))
    progress.tick(len(plans), len(plans))
    return imported, failed, core_added



# ------------------------------------------------------------------ the same hadith across the books (0.8.39)
TAKHRIJ_MARK = "takhrij_pack"


def takhrij(conn: sqlite3.Connection, progress=None, again: bool = True) -> int | None:
    """The narrations of the same hadith across the books (takhrij) from pack-takhrij.zip, matched once where
    isnady-data is published, in place of comparing every text here (Bayram, 2026-12-20, of the phone: "Hazır/işlenmiş
    datanın içinde olması gerekiyordu … tabii desktop için de yap"). Its pairs go by book and number: those whose two
    hadith are here go in, in place of the takhrij there was. A takhrij matched here (iy ai build, or one the ready
    database brought) is kept: only one that came from the pack is put in again, after an import or a removal. The
    number of pairs, or None when there was nothing to do or the pack could not be had (never an error). again=False
    (the desktop's start): not when the pack of this date is in already."""
    if mode() != "packs":
        return None
    try:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        # whether there is any, not how many: the count read 6.7 million rows at every start (PERF4)
        have = conn.execute("SELECT EXISTS (SELECT 1 FROM hadith_relations WHERE method LIKE 'isnady-takhrij%')"
                            ).fetchone()[0]
        mark = conn.execute("SELECT value FROM core_meta WHERE key = ?", (TAKHRIJ_MARK,)).fetchone()
        books = conn.execute("SELECT 1 FROM hadiths LIMIT 1").fetchone()
    except sqlite3.OperationalError:
        return None
    if not books or (have and mark is None):
        return None
    data = info()
    entry = (data or {}).get("takhrij")
    if not isinstance(entry, dict):
        return None
    if not again and have and mark and mark[0] == str(data.get("date")):
        return None
    say = progress or (lambda _m: None)
    try:
        pack_db = _fetch(data, entry, say)
        n = apply_takhrij(conn, pack_db)
        with conn:
            conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES (?, ?)",
                         (TAKHRIJ_MARK, str(data.get("date"))))
    except Exception as exc:  # noqa: BLE001 — no takhrij from the pack: the roads wait for iy ai build, as before
        from isnady.core import log

        log.get("import").warning("⚠ pack-takhrij: %s", exc)
        return None
    kinds = dict(conn.execute("SELECT kind, COUNT(*) FROM hadith_relations WHERE method LIKE 'isnady-takhrij%' "
                              "GROUP BY kind").fetchall())
    say(tr("Takhrij ready: {same:,} pairs of the same hadith, {same_report:,} probably the same report",
           same=kinds.get("same", 0), same_report=kinds.get("same_report", 0)))
    return n


READY_MARK = "counts_pack"


def ready_counts(conn: sqlite3.Connection, progress=None, again: bool = False) -> int | None:
    """The desktop's kept counts (core.ready, 0.8.59) from pack-counts.zip, counted where isnady-data is published
    over the ready database (tools/build_packs._desktop_counts): those made over a database holding what this one
    holds (the same stamp, core.cache) go into cache/, so nothing is counted here (Bayram, 2027-01-01: "Hicbirseyi
    hesaplamasin gerekmiyorsa"). How many were taken, or None when there was nothing to do or the pack could not be
    had (never an error): a database of other books or another date counts its own, as before. again=False: not when
    the pack of this date was read already."""
    if mode() != "packs":
        return None
    try:
        mark = conn.execute("SELECT value FROM core_meta WHERE key = ?", (READY_MARK,)).fetchone()
    except sqlite3.OperationalError:
        mark = None
    data = info()
    entry = (data or {}).get("counts")
    if not isinstance(entry, dict) or not entry.get("desktop"):      # a pack of before 0.8.59 has none
        return None
    if not again and mark and mark[0] == str(data.get("date")):
        return None
    from isnady.core import cache

    try:
        pack_db = _fetch(data, entry, progress)
        src = sqlite3.connect(f"file:{pack_db}?mode=ro", uri=True)
        try:
            rows = src.execute("SELECT name, stamp, value FROM desktop").fetchall()
        finally:
            src.close()
        now = cache.stamp(conn)
        folder = cache.folder()
        taken = 0
        if folder is not None:
            folder.mkdir(parents=True, exist_ok=True)
            for name, stamp, value in rows:
                if json.loads(stamp) != now:
                    continue
                path = cache._file(name)
                if path is None:
                    continue
                tmp = path.with_suffix(".tmp")
                tmp.write_text('{"database": "", "stamp": ' + stamp + ', "value": ' + value + "}", encoding="utf-8")
                tmp.replace(path)
                taken += 1
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES (?, ?)", (READY_MARK, str(data.get("date"))))
    except Exception as exc:  # noqa: BLE001 — no counts from the pack: core.ready counts them, as before
        from isnady.core import log

        log.get("import").warning("⚠ pack-counts: %s", exc)
        return None
    cache.forget()
    return taken


IDS_MARK = "ids_pack"


def due(conn: sqlite3.Connection) -> bool:
    """Whether takhrij() or ids() at the start (again=False) would bring something: a pack of another date than the
    one in. Read from two marks and packs.json alone, so the start's check needs no process of its own (PERF4)."""
    if mode() != "packs":
        return False
    try:
        marks = dict(conn.execute("SELECT key, value FROM core_meta WHERE key IN (?, ?)",
                                  (TAKHRIJ_MARK, IDS_MARK)).fetchall())
    except sqlite3.OperationalError:
        return True
    data = info()
    if not data:
        return False
    date = str(data.get("date"))
    wanted = [m for m, k in ((TAKHRIJ_MARK, "takhrij"), (IDS_MARK, "ids")) if isinstance(data.get(k), dict)]
    return any(marks.get(m) != date for m in wanted)


def ids(conn: sqlite3.Connection, progress=None, again: bool = True) -> int | None:
    """Every hadith's isnady ID (core.ids, 0.8.41) from pack-ids.zip, by book and number: for books installed before
    the IDs (a book pack or isnady-data's ids/ brings them with a book). The number given, or None when there was
    nothing to do or the pack could not be had (never an error). again=False (the start): not when the pack of this
    date is in already."""
    try:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        mark = conn.execute("SELECT value FROM core_meta WHERE key = ?", (IDS_MARK,)).fetchone()
        books = conn.execute("SELECT 1 FROM hadiths LIMIT 1").fetchone()
    except sqlite3.OperationalError:
        return None
    if not books:
        return None
    data = info()
    entry = (data or {}).get("ids")
    if not isinstance(entry, dict):
        return None
    if not again and mark and mark[0] == str(data.get("date")):
        return None
    say = progress or (lambda _m: None)
    try:
        pack_db = _fetch(data, entry, say)
        n = apply_ids(conn, pack_db)
        with conn:
            conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES (?, ?)", (IDS_MARK, str(data.get("date"))))
    except Exception as exc:  # noqa: BLE001 — no IDs from the pack: the cards show none, as before
        from isnady.core import log

        log.get("import").warning("⚠ pack-ids: %s", exc)
        return None
    return n


def apply_ids(conn: sqlite3.Connection, pack_db: Path) -> int:
    """pack-ids' IDs of the hadith that are here, by book and number, in place of those there were."""
    conn.commit()
    conn.execute("ATTACH DATABASE ? AS ip", (str(pack_db),))
    try:
        meta = dict(conn.execute("SELECT key, value FROM ip._pack").fetchall())
        if meta.get("kind") != "ids":
            raise ValueError(f"{pack_db.name}: not an ids pack")
        conn.execute("BEGIN")
        conn.execute("DELETE FROM hadith_refs WHERE scheme = 'isnady'")
        cur = conn.execute(
            """INSERT OR IGNORE INTO hadith_refs (hadith_id, scheme, value)
               SELECT h.id, 'isnady', x.id FROM ip.ids x JOIN ip.books b ON b.id = x.book
               JOIN main.collections c ON c.key = b.key JOIN main.hadiths h ON h.collection_id = c.id AND h.number = x.number""")
        n = cur.rowcount
        conn.execute("COMMIT")
        return n
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("DETACH DATABASE ip")


def apply_takhrij(conn: sqlite3.Connection, pack_db: Path) -> int:
    """pack-takhrij's pairs whose two hadith are here, by book and number (tools/build_packs.apply_takhrij)."""
    conn.commit()
    conn.execute("ATTACH DATABASE ? AS tk", (str(pack_db),))
    try:
        meta = dict(conn.execute("SELECT key, value FROM tk._pack").fetchall())
        if meta.get("kind") != "takhrij":
            raise ValueError(f"{pack_db.name}: not a takhrij pack")
        conn.execute("BEGIN")
        conn.execute("DELETE FROM hadith_relations WHERE method LIKE 'isnady-takhrij%'")
        cur = conn.execute(
            """INSERT OR IGNORE INTO hadith_relations (hadith_a, hadith_b, kind, score, method)
               SELECT MIN(ha.id, hb.id), MAX(ha.id, hb.id), r.kind, r.score, ?
               FROM tk.pairs r
               JOIN tk.books ba ON ba.id = r.book_a JOIN main.collections ca ON ca.key = ba.key
               JOIN main.hadiths ha ON ha.collection_id = ca.id AND ha.number = r.number_a
               JOIN tk.books bb ON bb.id = r.book_b JOIN main.collections cb ON cb.key = bb.key
               JOIN main.hadiths hb ON hb.collection_id = cb.id AND hb.number = r.number_b""", (meta["method"],))
        conn.execute("COMMIT")
        return cur.rowcount
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("DETACH DATABASE tk")
