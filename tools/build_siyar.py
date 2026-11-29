"""Build src/isnady/assets/sources/siyar.json: al-Dhahabi's Siyar A'lam al-Nubala' tied to Ibn Hajar's Taqrib (BIO2b,
0.8.4).

Bayram (2026-10-13): "Sahabelerin, Tâbiînin....Âlimlerin ve Ravilerin hayatları nerede?????? çok çok kısa vermişsin!!!!"
— a narrator's life card shows, beside the Taqrib's few words, his entry in the Siyar in al-Dhahabi's own words (read
when the reader downloads the work: core.source_entries, "siyar").

    python tools/build_siyar.py SIYAR.mARkdown ISNADY.db

SIYAR: the OpenITI text 0748Dhahabi.SiyarAclamNubala.Shamela0010906-ara1.mARkdown (isnady-data keeps the same file,
tabaqat/sunni/siyar_alam_al_nubala_al_dhahabi.md). ISNADY.db: a database with the Taqrib imported. What is kept is
an index — the Taqrib key, the volume and the number of the entry — never the text.

An entry is tied to a Taqrib narrator by the rule of the huffaz (tools/build_huffaz.py, HFZ1), nothing looser: his
name and father (and grandfather) as the entry gives them, the man of the entry (not one it mentions), no other father
or grandfather given, the years of death within three years — or within ten with the grandfather too —, one
candidate only. The year is al-Dhahabi's, read from his words ("مات سنة …"). Nothing else is guessed.
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from isnady.core.normalize import normalize
from isnady.core.source_entries import split

UNITS = {"اثنتي": 2, "اثني": 2, "اثنا": 2, "ثنتي": 2, "احدي": 1, "احد": 1, "واحد": 1, "اثنتين": 2, "اثنين": 2,
         "ثنتين": 2, "ثلاث": 3, "اربع": 4, "خمس": 5, "ست": 6, "سته": 6, "ستة": 6, "سبع": 7, "ثمان": 8, "ثماني": 8,
         "ثمانيه": 8, "تسع": 9}
TENS = {"عشر": 10, "عشره": 10, "عشرين": 20, "ثلاثين": 30, "اربعين": 40, "خمسين": 50, "ستين": 60, "سبعين": 70,
        "ثمانين": 80, "تسعين": 90}
HUND = {"مايه": 100, "ماييه": 100, "مائه": 100, "مايتين": 200, "مائتين": 200}
for _k, _v in list(UNITS.items()):
    if _v >= 3:
        HUND[_k + "مايه"] = _v * 100
        HUND[_k + "مائه"] = _v * 100
NUMBER_WORD = re.compile(r"(?:احدي|احد|اثنتين|اثنين|ثنتين|ثلاث|اربع|خمس|ست|سبع|ثمان|ثماني|تسع|عشر|عشره|عشرين|ثلاثين|"
                         r"اربعين|خمسين|ستين|سبعين|ثمانين|تسعين|مايه|ماييه|مائه|مايتين|مائتين|ثلاثمايه|ثلاثمائه|"
                         r"اربعمايه|اربعمائه|خمسمايه|خمسمائه|ستمايه|ستمائه|سبعمايه|سبعمائه|ثمانمايه|ثمانمائه|تسعمايه|"
                         r"تسعمائه|ستة|سته|ثمانيه)")


def number_words(w: str) -> tuple[int | None, bool]:
    total, hundreds = 0, False
    for tok in w.split():
        t = normalize(tok)
        t = t[1:] if t.startswith("و") and len(t) > 3 and t[1:] in {**UNITS, **TENS, **HUND} else t
        if t in HUND:
            total += HUND[t]
            hundreds = True
        elif t in TENS:
            total += TENS[t]
        elif t in UNITS:
            total += UNITS[t]
        else:
            break
    return (total or None), hundreds


def year(text: str) -> int | None:
    """The year of death as al-Dhahabi writes it in words, in the first words that say he died."""
    for m in re.finditer(r"(?:مات|توفي|توفى|قتل|استشهد|وفاته|توفاه)[^.]{0,90}?سنة ([^.،؛:\(\)\d]{3,60})", text):
        w = re.sub(r"(ثلاث|أربع|اربع|خمس|ست|سبع|ثمان|تسع)\s+(مائة|مئة|ماية)", r"\1مائة", m.group(1))
        run = []
        for tok in w.split():
            core = normalize(tok)
            core = core[1:] if core.startswith("و") and len(core) > 3 else core
            if NUMBER_WORD.fullmatch(core):
                run.append(tok)
            else:
                break
        if not run:
            continue
        n, hundreds = number_words(" ".join(run))
        if n and (hundreds or n < 100) and 1 <= n <= 800:
            return n
    return None


def glue(t: str) -> str:
    return re.sub(r"(?<!\S)(عبد|ابو|ابي|ابا|ام) (?!بن )", r"\1_", t)


def main() -> int:
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    conn = sqlite3.connect(sys.argv[2])
    persons = [(key, glue(normalize(n or "")), d) for key, n, d in
               conn.execute("SELECT key, name_ar, death_year_ah FROM persons WHERE key LIKE 'taqrib:%'")]
    by_pair: dict[str, list] = {}
    for p in persons:
        t = p[1].split()
        if len(t) >= 3 and t[1] == "بن":
            by_pair.setdefault(" ".join(t[:3]), []).append(p)
    out, seen, twice = [], set(), set()
    entries = split(text)
    for volume, number, heading, body in entries:
        d = year(body)
        if not d:
            continue
        hay = glue(normalize(heading + " " + body[:160])).split()
        cands = set()
        for i in range(len(hay) - 2):
            if hay[i + 1] == "بن":
                cands.update(by_pair.get(" ".join(hay[i:i + 3]), []))
        joined = " " + " ".join(hay) + " "

        def depth(p):
            t = p[1].split()
            k = 1
            while k + 2 <= len(t) and t[k] == "بن" and (" " + " ".join(t[:k + 2]) + " ") in joined:
                k += 2
            return (k + 1) // 2

        headtoks = set(glue(normalize(heading)).split()[:12])
        cands = {p for p in cands if p[1].split()[0] in headtoks}

        def clash(p):
            if depth(p) >= 3:
                return False
            t = p[1].split()
            k = depth(p) * 2 - 1
            if k + 1 >= len(t) or t[k] != "بن":
                return False
            run = " ".join(t[:k])
            for i in range(len(hay) - k - 1):
                if " ".join(hay[i:i + k]) == run and hay[i + k] == "بن" and i + k + 1 < len(hay):
                    return hay[i + k + 1] != t[k + 1]
            return False

        cands = {p for p in cands if not clash(p)}
        good = [p for p in cands if p[2] and abs(p[2] - d) <= 3]
        if not good:
            good = [p for p in cands if depth(p) >= 3 and p[2] and abs(p[2] - d) <= 10]
        if len(good) != 1:
            continue
        key = good[0][0]
        if key in seen:                      # one Taqrib man, two entries of the Siyar: neither
            twice.add(key)
            continue
        seen.add(key)
        out.append([key, volume, number])
    out = [o for o in out if o[0] not in twice]
    print(f"{len(entries)} entries, {len(out)} tied to the Taqrib")
    path = ROOT / "src" / "isnady" / "assets" / "sources" / "siyar.json"
    path.write_text(json.dumps({"work": "0748Dhahabi.SiyarAclamNubala.Shamela0010906-ara1", "taqrib": out},
                               ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("written", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
