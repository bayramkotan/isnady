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


def mutawatir(conn: sqlite3.Connection, hadith_ids: list[int]) -> dict | None:
    """al-Kattani's entry whose words are in the Arabic text of one of these narrations, or None."""
    entries = kattani()
    if not entries:
        return None
    marks = ",".join("?" * len(hadith_ids))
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
        path: list[int] = []
        for (pid,) in conn.execute("SELECT person_id FROM isnad_links WHERE isnad_id = ? ORDER BY position DESC",
                                   (isnad_id,)):
            if pid is None:
                break
            if not path or path[-1] != pid:
                path.append(pid)
        if path:
            out.append(path)
    return out


def classify(conn: sqlite3.Connection, hadith_id: int, names: bool = True) -> dict:
    """{method, narrations, chains, places: [{place, count, narrators}], kind, alone, mutawatir}."""
    others = [r["hadith_id"] for r in _same(conn, hadith_id)]
    narrations = [hadith_id] + others
    paths = []
    for h in narrations:
        paths += _paths(conn, h)
    out = {"method": METHOD_ID, "narrations": len(narrations), "takhrij": _built(conn), "chains": len(paths),
           "places": [], "kind": None, "alone": None, "mutawatir": mutawatir(conn, narrations)}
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
