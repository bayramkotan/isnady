"""Build src/isnady/assets/sources/isaba.json and usd.json: Ibn Hajar's al-Isaba and Ibn al-Athir's Usd al-Ghaba tied
to the Companions of Ibn Hajar's Taqrib (0.8.6).

Bayram's TODO (2026-11-29, "el-İsâbe ve Üsdü'l-ğâbe"): beside al-Dhahabi's Siyar (tools/build_siyar.py), a
Companion's life card shows his entry in the two books of the Companions, in their authors' own words, downloaded once
on request (core.source_entries, "isaba" and "usd").

    python tools/build_companions.py isaba ISABA.mARkdown ISNADY.db
    python tools/build_companions.py usd USD.completed ISNADY.db

ISABA: the OpenITI text 0852IbnHajarCasqalani.IsabaFiTamyiz.JK000533-ara1.mARkdown (12,303 entries numbered through
the work); USD: 0630IbnAthirCizzDin.UsdGhaba.Shamela0023700-ara1.completed (7,715 entries). ISNADY.db: a database with
the Taqrib imported. What is kept is an index — the Taqrib key and the number of the entry — never the text.

The rule, nothing looser: a Companion of the Taqrib (Ibn Hajar's first rank) whose name gives the man and his father
("X b. Y", or more of his nasab); the entry's name, read from its start, gives the same nasab as far as both go; one
entry of the book only has that nasab, and one Companion of the Taqrib only; when the two give no more than the man and
his father, the Taqrib's first nisba ("الأنصاري", "الغفاري") is in the entry's first words too. The entries whose number
the book gives twice are left out.

0.8.7 (Bayram, 2026-12-01: "sana bırakıyorum"): a man the Taqrib names by his kunya ("أبو هريرة الدوسي", "أم سلمة") is
tied to the entry whose name begins with that kunya, when the book has one entry only that begins so and the Taqrib one
Companion only with that kunya; the Taqrib's first nisba, when it gives one, is in the entry's first sixty words too (a
kunya's entry gives the whole nasab first: "أبو هريرة بن عامر بن عبد ذي الشرى … الدوسي").
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from build_siyar import glue

from isnady.core.normalize import normalize
from isnady.core.source_entries import split

WORKS = {"isaba": "0852IbnHajarCasqalani.IsabaFiTamyiz.JK000533-ara1",
         "usd": "0630IbnAthirCizzDin.UsdGhaba.Shamela0023700-ara1"}
_NOT_NISBA = {"الصحابي", "المشهور", "المعروف", "الأمير", "الامير", "الكبير", "الصغير", "الاكبر", "الأكبر"}


def tokens(text: str) -> list[str]:
    text = re.sub(r"\([^()]{0,40}\)|\[[^\[\]]{0,40}\]|[،,:.\-]", " ", text)
    return glue(normalize(text)).split()


def nasab(toks: list[str]) -> list[str]:
    """The man and his fathers, from the start of a name: "X بن Y بن Z …" → [X, Y, Z]."""
    if not toks:
        return []
    out, i = [toks[0]], 1
    while i + 1 < len(toks) and toks[i] in ("بن", "ابن"):
        out.append(toks[i + 1])
        i += 2
    return out


def nisba(toks: list[str], after: int) -> str | None:
    for w in toks[after:after + 4]:
        if w.startswith("ال") and len(w) > 3 and w not in _NOT_NISBA:
            return w
    return None


def same(a: list[str], b: list[str]) -> bool:
    k = min(len(a), len(b))
    return k >= 2 and a[:k] == b[:k]


def main(argv: list[str]) -> int:
    if len(argv) != 4 or argv[1] not in WORKS:
        print(__doc__)
        return 2
    work, text = argv[1], Path(argv[2]).read_text(encoding="utf-8")
    conn = sqlite3.connect(argv[3])
    people = []
    for key, name in conn.execute("""SELECT p.key, p.name_ar FROM persons p WHERE p.key LIKE 'taqrib:%' AND EXISTS
                                     (SELECT 1 FROM verdicts v WHERE v.person_id = p.id AND v.rank = 1)"""):
        t = tokens(name or "")
        n = nasab(t)
        if len(n) >= 2 and not n[0].startswith(("ابو_", "ام_")):
            people.append((key, n, nisba(t, 2 * len(n) - 1)))
    entries = split(text, whole=True)
    numbers: dict[int, int] = {}
    for _v, number, _h, _b in entries:
        numbers[number] = numbers.get(number, 0) + 1
    read = []
    for _v, number, heading, body in entries:
        if numbers[number] > 1:
            continue
        t = tokens(heading + " " + body[:300])
        n = nasab(t)
        # Usd al-Ghaba gives the name short in the heading and again whole below it ("سعد بن معاذ (ب د ع) سعد بن
        # معاذ بن النعمان …"): the longer of the two, when they agree
        again = next((i for i in range(1, min(len(t), 16)) if t[i] == t[0]), None)
        if again is not None and len(nasab(t[again:])) > len(n) and same(n, nasab(t[again:])):
            n = nasab(t[again:])
        read.append((number, n, t[:30], t[:60]))
    by_first: dict[tuple, list] = {}
    for e in read:
        e = e[:3]
        if len(e[1]) >= 2:
            by_first.setdefault(tuple(e[1][:2]), []).append(e)
    pfirst: dict[tuple, list] = {}
    for p in people:
        pfirst.setdefault(tuple(p[1][:2]), []).append(p)
    out, seen = [], {}
    for key, n, nis in people:
        cands = [e for e in by_first.get(tuple(n[:2]), []) if same(n, e[1])]
        if len(cands) != 1:
            continue
        e = cands[0]
        if min(len(n), len(e[1])) == 2 and (nis is None or nis not in e[2]):
            continue
        if len([p for p in pfirst.get(tuple(e[1][:2]), []) if same(p[1], e[1])]) != 1:
            continue
        seen[e[0]] = seen.get(e[0], 0) + 1
        out.append([key, 0, e[0]])
    # a man known by his kunya: the one entry that begins with it, the one Companion that has it (0.8.7)
    kunyas: dict[str, list] = {}
    for key, name in conn.execute("""SELECT p.key, p.name_ar FROM persons p WHERE p.key LIKE 'taqrib:%' AND EXISTS
                                     (SELECT 1 FROM verdicts v WHERE v.person_id = p.id AND v.rank = 1)"""):
        t = tokens(name or "")
        if t and t[0].startswith(("ابو_", "ام_")):
            kunyas.setdefault(t[0], []).append((key, nisba(t, 1)))
    by_kunya: dict[str, list] = {}
    for number, _n, _t, t in read:
        if t and t[0].startswith(("ابو_", "ام_")):
            by_kunya.setdefault(t[0], []).append((number, t))
    for k, who in kunyas.items():
        ents = by_kunya.get(k, [])
        if len(who) != 1 or len(ents) != 1:
            continue
        (key, nis), (number, t) = who[0], ents[0]
        if nis is not None and nis not in t:
            continue
        seen[number] = seen.get(number, 0) + 1
        out.append([key, 0, number])
    out = [o for o in out if seen[o[2]] == 1]
    print(f"{len(entries)} entries, {len(people)} Companions of the Taqrib with their fathers, "
          f"{len(kunyas)} kunyas, {len(out)} tied")
    path = ROOT / "src" / "isnady" / "assets" / "sources" / f"{work}.json"
    path.write_text(json.dumps({"work": WORKS[work], "taqrib": sorted(out)}, ensure_ascii=False,
                               separators=(",", ":")) + "\n", encoding="utf-8")
    print("written", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
