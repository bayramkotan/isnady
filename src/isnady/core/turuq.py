"""A hadith's roads counted (0.8.8): gharib, aziz, mashhur — and mutawatir where a scholar has said it.

Bayram (2026-12-02): "büyük problemlerin hepsini çöz" → chosen among them: "Garîb/azîz/meşhûr/mütevâtir".

Ibn Hajar's division in Nukhbat al-fikar of the report by the number of its roads (turuq):
  mashhur  "ما له طرق محصورة بأكثر من اثنين" — more than two at every place of the chain
  aziz     "أن لا يرويه أقل من اثنين عن اثنين" — never fewer than two
  gharib   "ما ينفرد بروايته شخص واحد في أي موضع وقع التفرد به من السند" — one alone at some place of the chain
  mutawatir: so many at every place that custom rules out their agreeing on a lie. He gives it no number, and isnady
           does not count it into being: a hadith is called mutawatir here only where al-Kattani's Nazm al-mutanathir
           names it (assets/sources/mutanathir.json, tools/build_mutanathir.py), his words found in its text.

The roads counted are this hadith's chains (a tahwil gives more than one) and the chains of its other narrations in the
imported books (the takhrij, kind "same": iy ai build). Each chain is read from its top — the Companion, or the Imam in
the Shia books — down, as far as its narrators are identified (a chain that is not read at its top is not counted).
Place k of the chain is the k-th narrator from the top; the places counted are those every counted chain reaches, so
that a chain cut by an unidentified narrator never makes a place look lonelier than it is. At each place the different
narrators are counted; the fewest of them gives the division. What is counted is only what the imported books and the
identified narrators show: a hadith gharib here may have roads in books not imported.
"""

from __future__ import annotations

import json
import sqlite3
from functools import lru_cache
from pathlib import Path

from isnady.core.normalize import normalize

METHOD_ID = "isnady-turuq-1"
KINDS = ("gharib", "aziz", "mashhur")


@lru_cache(maxsize=1)
def kattani() -> list[dict]:
    """al-Kattani's entries with the words of a hadith, each with its words normalised: [{n, chapter, words, said, norm}]."""
    path = Path(__file__).resolve().parents[1] / "assets" / "sources" / "mutanathir.json"
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))["entries"]
    except (OSError, ValueError, KeyError):
        return []
    out = []
    for e in entries:
        norm = " ".join(normalize(e.get("words") or "").split())
        if len(norm.split()) >= 3:
            out.append({**e, "norm": norm})
    return out


def mutawatir(conn: sqlite3.Connection, hadith_ids: list[int], kept: bool | None = None) -> dict | None:
    """al-Kattani's entry whose words are in the Arabic text of one of these narrations, or None."""
    entries = kattani()
    if not entries or not hadith_ids:
        return None
    marks = ",".join("?" * len(hadith_ids))
    if index_ready(conn) if kept is None else kept:
        (k,) = conn.execute(f"SELECT MIN(entry) FROM road_kattani WHERE hadith_id IN ({marks})", hadith_ids).fetchone()
        if k is None or not 0 <= k < len(entries):
            return None
        e = entries[k]
        return {"n": e["n"], "chapter": e["chapter"], "words": e["words"], "said": e["said"]}
    texts = [" ".join(normalize(t).split()) for (t,) in conn.execute(
        f"""SELECT t.text FROM texts t JOIN editions e ON e.id = t.edition_id
            WHERE e.language = 'Arabic' AND t.hadith_id IN ({marks})""", hadith_ids)]
    for e in entries:
        if any(e["norm"] in t for t in texts):
            return {"n": e["n"], "chapter": e["chapter"], "words": e["words"], "said": e["said"]}
    return None


def _paths(conn: sqlite3.Connection, hadith_id: int) -> list[list[int]]:
    """Every chain of a hadith that is read, as its identified narrators from the top down to the first unidentified."""
    out = []
    for (isnad_id,) in conn.execute("SELECT id FROM isnads WHERE hadith_id = ? AND problem IS NULL ORDER BY ordinal",
                                    (hadith_id,)):
        path = _path_of(pid for (pid,) in conn.execute(
            "SELECT person_id FROM isnad_links WHERE isnad_id = ? ORDER BY position DESC", (isnad_id,)))
        if path:
            out.append(path)
    return out


def _path_of(links) -> list[int]:
    """One chain's identified narrators from the top down, as far as the first unidentified, a narrator named twice
    in a row once."""
    path: list[int] = []
    for pid in links:
        if pid is None:
            break
        if not path or path[-1] != pid:
            path.append(pid)
    return path


def classify(conn: sqlite3.Connection, hadith_id: int, names: bool = True) -> dict:
    """{method, narrations, chains, places: [{place, count, narrators}], kind, alone, mutawatir}."""
    others = [r["hadith_id"] for r in _same(conn, hadith_id)]
    narrations = [hadith_id] + others
    kept = index_ready(conn)
    paths = []
    for h in narrations:
        paths += _kept_paths(conn, h) if kept else _paths(conn, h)
    out = {"method": METHOD_ID, "narrations": len(narrations), "takhrij": _built(conn), "chains": len(paths),
           "places": [], "kind": None, "alone": None, "mutawatir": mutawatir(conn, narrations, kept)}
    if not paths or not out["takhrij"]:
        return out                      # without the takhrij every hadith would look gharib: nothing is said
    depth = min(len(p) for p in paths)
    fewest = None
    for k in range(depth):
        who: list[int] = []
        for p in paths:
            if p[k] not in who:
                who.append(p[k])
        place = {"place": k + 1, "count": len(who)}
        if names:
            place["narrators"] = [{"id": pid, "name": _name(conn, pid)} for pid in who[:12]]
        out["places"].append(place)
        if fewest is None or len(who) < fewest[1]:
            fewest = (k, len(who), who)
    k, count, who = fewest
    out["kind"] = KINDS[min(count, 3) - 1]
    if count == 1:
        out["alone"] = {"place": k + 1, "id": who[0], "name": _name(conn, who[0]) if names else ""}
    return out


def book_summary(conn: sqlite3.Connection, book: str) -> dict:
    """How the hadith of a book divide: {hadith, counted, gharib, aziz, mashhur, mutawatir}."""
    out = {"hadith": 0, "counted": 0, "gharib": 0, "aziz": 0, "mashhur": 0, "mutawatir": 0, "takhrij": _built(conn)}
    for (hid,) in conn.execute("SELECT h.id FROM hadiths h JOIN collections c ON c.id = h.collection_id "
                               "WHERE c.key = ? ORDER BY h.number_sort, h.id", (book,)):
        out["hadith"] += 1
        found = classify(conn, hid, names=False)
        if found["mutawatir"]:
            out["mutawatir"] += 1
        if found["kind"]:
            out["counted"] += 1
            out[found["kind"]] += 1
    return out


def _same(conn: sqlite3.Connection, hadith_id: int) -> list[dict]:
    from isnady.core import takhrij

    return [r for r in takhrij.related(conn, hadith_id) if r["kind"] == "same"]


def _built(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT 1 FROM hadith_relations LIMIT 1").fetchone() is not None


def _name(conn: sqlite3.Connection, person_id: int) -> str:
    from isnady.core.common_link import _name as short

    return short(conn, person_id)



# ------------------------------------------------------------------ the roads made once (desktop 0.8.56, mobile 0.4.38)
# Bayram, 2026-12-25: "Yollar'a girince duraklıyor … hesaplanmış bir şekilde mobil (ve desktop için varsa) yapıp
# versek olmaz mı?" and 2026-12-26: "yollar gibi sıkıntıları da bitirelim". Counting a hadith's roads read every chain
# of every narration of it, link by link, and the Arabic text of each for al-Kattani's list: hundreds of small reads
# scattered over a database of gigabytes, seconds when they are not in the disk cache. road_paths keeps each hadith's
# counted chains in one row, road_first its first chain (the common link, the isnad tree and the strength of the roads
# read it), road_kattani the first of al-Kattani's entries whose words its Arabic text has. Made once in the
# background (core.stats_jobs "catchup"), again when the chains, the texts or the identification of the narrators
# change; until then everything is read as before, and the result is the same either way. The tables, their blobs and
# the stamp are those of isnady-rs (crates/isnady-core/src/turuq.rs) and of the phone: one database, either program.
INDEX_ID = "isnady-roads-index-1"
_BATCH = 20000


def _one(conn: sqlite3.Connection, sql: str) -> str:
    try:
        row = conn.execute(sql).fetchone()
    except sqlite3.Error:
        return ""
    if row is None or row[0] is None:
        return ""
    return str(row[0]) if isinstance(row[0], (int, str)) else ""


def _sign(conn: sqlite3.Connection) -> str:
    """What the index is made from: the chains, their links, the texts, how the narrators were found, the list."""
    return "|".join([INDEX_ID, _one(conn, "SELECT MAX(id) FROM isnads"), _one(conn, "SELECT MAX(rowid) FROM isnad_links"),
                     _one(conn, "SELECT MAX(rowid) FROM texts"),
                     _one(conn, "SELECT value FROM core_meta WHERE key = 'narrator_matcher'"), str(len(kattani()))])


def index_ready(conn: sqlite3.Connection) -> bool:
    """Whether the roads index is made and still fits the database."""
    made = _one(conn, "SELECT value FROM core_meta WHERE key = 'road_index'")
    if not made:
        return False
    (n,) = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name IN "
                        "('road_paths', 'road_kattani', 'road_first')").fetchone()
    return n == 3 and made == _sign(conn)


def _put_varint(out: bytearray, v: int) -> None:
    while True:
        b = v & 0x7F
        v >>= 7
        if v == 0:
            out.append(b)
            return
        out.append(b | 0x80)


def _get_varint(data: bytes, at: int) -> tuple[int, int]:
    """(value, the position after it); ValueError when the data ends inside it."""
    v = shift = 0
    while True:
        if at >= len(data) or shift > 63:
            raise ValueError("varint")
        b = data[at]
        at += 1
        v |= (b & 0x7F) << shift
        if not b & 0x80:
            return v, at
        shift += 7


def _encode(paths: list[list[int]]) -> bytes:
    out = bytearray()
    _put_varint(out, len(paths))
    for p in paths:
        _put_varint(out, len(p))
        for pid in p:
            _put_varint(out, max(pid, 0))
    return bytes(out)


def _decode(data: bytes) -> list[list[int]]:
    out: list[list[int]] = []
    try:
        n, at = _get_varint(data, 0)
        for _ in range(n):
            length, at = _get_varint(data, at)
            p = []
            for _ in range(length):
                pid, at = _get_varint(data, at)
                p.append(pid)
            out.append(p)
    except ValueError:
        pass
    return out


def _kept_paths(conn: sqlite3.Connection, hadith_id: int) -> list[list[int]]:
    row = conn.execute("SELECT paths FROM road_paths WHERE hadith_id = ?", (hadith_id,)).fetchone()
    return _decode(bytes(row[0])) if row and row[0] is not None else []


def first_chain(conn: sqlite3.Connection, hadith_id: int):
    """A hadith's first chain (ordinal 1) from road_first, the index being made: (reaches the Prophet, without a
    problem, [(person id or None, the written name where the tree shows it, else "")] from the top down); no links
    when it has none; None when it is to be read as before (two first chains)."""
    row = conn.execute("SELECT chain FROM road_first WHERE hadith_id = ?", (hadith_id,)).fetchone()
    if row is None:
        return False, False, []
    if row[0] is None:
        return None
    data = bytes(row[0])
    try:
        flags = data[0]
        n, at = _get_varint(data, 1)
        links = []
        for _ in range(n):
            v, at = _get_varint(data, at)
            pid = v >> 1
            raw = ""
            if v & 1:
                length, at = _get_varint(data, at)
                if at + length > len(data):
                    return None
                raw = data[at:at + length].decode("utf-8", "replace")
                at += length
            links.append((pid if pid > 0 else None, raw))
    except (IndexError, ValueError):
        return None
    return bool(flags & 1), bool(flags & 2), links


def _kattani_finder():
    """A function text → the smallest index of al-Kattani's entries whose words are in it, or None. Each entry has
    three words or more, so its second word stands between two spaces: wherever the entry is in a text, that word is a
    whole word of the text. The entries are looked for only in the texts that have their second word (a few, not all
    300, for each of a million texts); the answer is that of looking for every one of them."""
    entries = [e["norm"] for e in kattani()]
    by_second: dict[str, list[int]] = {}
    for i, norm in enumerate(entries):
        by_second.setdefault(norm.split(" ")[1], []).append(i)

    def find(text: str) -> int | None:
        best = None
        for word in set(text.split(" ")):
            for i in by_second.get(word, ()):
                if (best is None or i < best) and entries[i] in text:
                    best = i
        return best
    return find


def ensure_index(conn: sqlite3.Connection, progress=None) -> bool:
    """The roads index made, unless it is made and fits already: whether it was made now."""
    if index_ready(conn):
        return False
    from isnady.core.i18n import tr

    if progress:
        progress(tr("Preparing the roads…"))
    chain: dict[int, tuple[int, int]] = {}
    first: dict[int, tuple[int, int]] = {}
    firsts_of: dict[int, int] = {}
    for isnad_id, hadith, ordinal, clean, reaches in conn.execute(
            "SELECT id, hadith_id, ordinal, problem IS NULL, COALESCE(reaches_prophet, 0) != 0 FROM isnads"):
        if clean:
            chain[isnad_id] = (hadith, ordinal)
        if ordinal == 1:
            firsts_of[hadith] = firsts_of.get(hadith, 0) + 1
            first[isnad_id] = (hadith, (1 if reaches else 0) | (2 if clean else 0))
    conn.executescript(
        """DROP TABLE IF EXISTS road_paths_new;
           DROP TABLE IF EXISTS road_first_new;
           DROP TABLE IF EXISTS road_kattani_new;
           CREATE TABLE road_paths_new (hadith_id INTEGER PRIMARY KEY, paths BLOB NOT NULL);
           CREATE TABLE road_first_new (hadith_id INTEGER PRIMARY KEY, chain BLOB);
           CREATE TABLE road_kattani_new (hadith_id INTEGER PRIMARY KEY, entry INTEGER NOT NULL);""")

    def put_firsts(rows: list) -> None:
        if rows:
            with conn:
                conn.executemany("INSERT INTO road_first_new (hadith_id, chain) VALUES (?, ?)", rows)
            rows.clear()

    from isnady.core.common_link import _name as short_name

    shorts: dict[int, bool] = {}
    firsts: list = []
    found: list[tuple[int, int, int, list[int]]] = []

    def flush(isnad_id: int, links: list) -> None:
        where = chain.get(isnad_id)
        if where is not None:
            path = _path_of(pid for pid, _ in reversed(links))
            if path:
                found.append((where[0], where[1], isnad_id, path))
        top = first.get(isnad_id)
        if top is not None and firsts_of.get(top[0]) == 1 and links:
            blob = bytearray([top[1]])
            _put_varint(blob, len(links))
            for pid, raw in reversed(links):
                # the written name kept only where the tree shows it: an unidentified narrator, or one whose entry
                # gives no short name
                if pid is None:
                    keep = True
                else:
                    keep = shorts.get(pid)
                    if keep is None:
                        keep = shorts[pid] = not short_name(conn, pid)
                _put_varint(blob, (max(pid or 0, 0) << 1) | (1 if keep else 0))
                if keep:
                    r = " ".join((raw or "").split()).encode("utf-8")
                    _put_varint(blob, len(r))
                    blob += r
            firsts.append((top[0], bytes(blob)))
            if len(firsts) >= _BATCH:
                put_firsts(firsts)

    cur = None
    links: list = []
    for isnad_id, pid, raw in conn.execute(
            "SELECT isnad_id, person_id, raw_name FROM isnad_links ORDER BY isnad_id, position"):
        if isnad_id != cur:
            if cur is not None:
                flush(cur, links)
                links = []
            cur = isnad_id
        links.append((pid, raw))
    if cur is not None:
        flush(cur, links)
    put_firsts(firsts)
    doubled = [h for h, n in firsts_of.items() if n > 1]
    found.sort(key=lambda f: (f[0], f[1], f[2]))
    find = _kattani_finder()
    kattani_of: dict[int, int] = {}
    if kattani():
        for hadith, text in conn.execute("SELECT t.hadith_id, t.text FROM texts t JOIN editions e ON e.id = t.edition_id "
                                         "WHERE e.language = 'Arabic'"):
            k = find(" ".join(normalize(text or "").split()))
            if k is not None and (hadith not in kattani_of or k < kattani_of[hadith]):
                kattani_of[hadith] = k
    sign = _sign(conn)
    with conn:
        rows = []
        i = 0
        while i < len(found):
            h = found[i][0]
            ps = []
            while i < len(found) and found[i][0] == h:
                ps.append(found[i][3])
                i += 1
            rows.append((h, _encode(ps)))
        conn.executemany("INSERT INTO road_paths_new (hadith_id, paths) VALUES (?, ?)", rows)
        conn.executemany("INSERT INTO road_first_new (hadith_id, chain) VALUES (?, NULL)", [(h,) for h in doubled])
        conn.executemany("INSERT INTO road_kattani_new (hadith_id, entry) VALUES (?, ?)", list(kattani_of.items()))
        for name in ("road_paths", "road_first", "road_kattani"):
            conn.execute(f"DROP TABLE IF EXISTS {name}")
            conn.execute(f"ALTER TABLE {name}_new RENAME TO {name}")
        conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES ('road_index', ?)", (sign,))
    return True
