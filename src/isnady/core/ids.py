"""isnady ID: one name for each hadith that never changes, whatever book is added, whatever edition is printed.

Bayram, 2026-12-20: "kitaplara isnady ID vermemiz lazım. Yani DOI gibi bir şey. Kaynaklarda ararken bir genel
standart olması lazım" — "lütfen literatürü bozmayalım. Yani sakın yeni bir yol getirme … farklı basımlar varsa
onları da belirtebiliriz" — "Bu isnady ID çok evrensel bir şey olmalı. Sonradan bir kitap eklediğimizde diğerlerini
bozmayacak yani düzeni".

An ID is the book's code and the hadith's number in the edition the literature cites that book by:

    MUS.1196.2    Sahih Muslim, Fu'ad 'Abd al-Baqi's number 1196, its second narration
    BUK.1         Sahih al-Bukhari 1 (the numbering of Fath al-Bari, Fu'ad 'Abd al-Baqi)
    TBK.10.10000  al-Tabarani's al-Mu'jam al-Kabir, volume 10, number 10000
    MUS.M.5       the fifth report of Muslim's introduction (al-Muqaddima, not numbered with the book)

so it reads as the citation it already is, and nothing new is made up. The rules that keep it from ever breaking:

* no running number over all the books: an ID holds only its own book's code and number, so a book added later
  starts in its own code (a new code, never an old one), and no other ID moves;
* a code, once given, is never changed nor given to another book (ids/books.json only grows; a book taken out of
  isnady-data keeps its code, retired);
* a hadith keeps the ID it was first given (ids/<CODE>.json, ID → the book's number in isnady-data): when the data is
  rebuilt, an edition added or the numbering of the source changed, the old ID stays where it was; an ID whose hadith
  is no longer there is kept as retired and never given again;
* a hadith whose number in the cited edition is not known yet gets its number in isnady-data with D before it
  (MUS.D128: the 253 entries of Muslim the source gives no number of 'Abd al-Baqi's nor of the introduction);
  when the edition's number is known later it stays, the other being added beside it;
* Latin capitals, digits and dots only, compared without regard to case: the same in every language, in an address
  (isnady.net/h/MUS.1196.2) and in a search box.

The other numbers of a hadith (the edition isnady-data follows when it is not the cited one, Tuhfat al-Ashraf …) are
kept beside it in hadith_refs, each with the edition it belongs to; the ID does not replace any of them.
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import date
from pathlib import Path

FORMAT = 1

# key in isnady-data → (code, the edition the ID's numbers are of). Only ever added to: see ids/books.json.
BOOKS: dict[str, tuple[str, str]] = {
    "bukhari": ("BUK", "Fath al-Bari numbering (Fu'ad 'Abd al-Baqi), 1-7563"),
    "muslim": ("MUS", "Fu'ad 'Abd al-Baqi, 1-3033 with its narrations; al-Muqaddima as M"),
    "abudawud": ("ABD", "the common numbering, 1-5274 (as sunnah.com)"),
    "tirmidhi": ("TIR", "Ahmad Shakir's numbering, 1-3956 (as sunnah.com)"),
    "nasai": ("NAS", "al-Mujtaba, 1-5758 (as sunnah.com; some printings differ by a few)"),
    "ibnmajah": ("IBM", "Fu'ad 'Abd al-Baqi, 1-4341"),
    "malik": ("MAL", "the numbering of isnady-data's source (Yahya's recension)"),
    "nawawi": ("NW40", "al-Nawawi's own, 1-42"),
    "qudsi": ("QD40", "1-40"),
    "dehlawi": ("DH40", "1-40"),
    "ahmad": ("AHM", "the numbering of isnady-data's source (1-26363), not al-Risala's"),
    "darimi": ("DAR", "the numbering of isnady-data's source (1-3367), not Dar al-Mughni's"),
    "riyad": ("RIY", "1-1896"),
    "shamail": ("SHM", "the numbering of isnady-data's source"),
    "bulugh": ("BUL", "the numbering of isnady-data's source"),
    "adab": ("ADB", "the numbering of isnady-data's source"),
    "mishkat": ("MSK", "the numbering of isnady-data's source"),
    "mustadrak": ("HAK", "the numbering of isnady-data's source"),
    "sunan-kubra": ("BAY", "the numbering of isnady-data's source"),
    "musannaf-ibn-abi-shayba": ("IAS", "the numbering of isnady-data's source"),
    "musannaf-abd-al-razzaq": ("ARZ", "the numbering of isnady-data's source (1-21033)"),
    "ibn-khuzayma": ("KHZ", "the numbering of isnady-data's source (1-3079)"),
    "tabarani-kabir": ("TBK", "volume and number"),
    "kafi": ("KAF", "volume and number"),
    "faqih": ("FQH", "the numbering of isnady-data's source"),
    "tahdhib": ("THZ", "volume and number"),
    "istibsar": ("IST", "volume and number"),
    "kashshi": ("KSH", "the numbering of isnady-data's source"),
    "uyun": ("UYN", "volume and number"),
    "amali-saduq": ("AMS", "the numbering of isnady-data's source"),
    "khisal": ("KHS", "the numbering of isnady-data's source"),
    "tawhid": ("TWH", "the numbering of isnady-data's source"),
    "maani": ("MAN", "the numbering of isnady-data's source"),
    "thawab": ("THW", "the numbering of isnady-data's source"),
    "sifat-shia": ("SFS", "the numbering of isnady-data's source"),
    "fadail-shia": ("FDS", "the numbering of isnady-data's source"),
    "amali-mufid": ("AMF", "the numbering of isnady-data's source"),
    "kamil-ziyarat": ("KZY", "the numbering of isnady-data's source"),
    "ghayba-numani": ("GHN", "the numbering of isnady-data's source"),
    "ghayba-tusi": ("GHT", "the numbering of isnady-data's source"),
    "mumin": ("MUM", "the numbering of isnady-data's source"),
    "zuhd": ("ZHD", "the numbering of isnady-data's source"),
    "mujam-mutabara": ("MJM", "the numbering of isnady-data's source"),
    # 2026-12-20: the hadith books of hadith-kg (tools/build_data_repo.py --hkg), each numbered as its source numbers
    # it, the page of the printed edition beside the number (refs.page)
    "ibn-hibban": ("HIB", "the numbering of isnady-data's source (hadith-kg)"),
    "abu-awana": ("AWN", "the numbering of isnady-data's source (hadith-kg)"),
    "mustakhraj-abu-nuaym": ("NUM", "the numbering of isnady-data's source (hadith-kg)"),
    "mukhtara": ("MKH", "the numbering of isnady-data's source (hadith-kg)"),
    "mukhtasar-ahkam": ("MAT", "the numbering of isnady-data's source (hadith-kg)"),
    "nasai-kubra": ("NSK", "the numbering of isnady-data's source (hadith-kg)"),
    "said-ibn-mansur": ("SMN", "the numbering of isnady-data's source (hadith-kg)"),
    "ibn-al-jarud": ("JRD", "the numbering of isnady-data's source (hadith-kg)"),
    "daraqutni": ("DRQ", "the numbering of isnady-data's source (hadith-kg)"),
    "bayhaqi-saghir": ("BYS", "the numbering of isnady-data's source (hadith-kg)"),
    "bayhaqi-madkhal": ("BYM", "the numbering of isnady-data's source (hadith-kg)"),
    "bayhaqi-marifa": ("BYR", "the numbering of isnady-data's source (hadith-kg)"),
    "muwatta-shaybani": ("MWS", "the numbering of isnady-data's source (hadith-kg)"),
    "muwatta-abu-musab": ("MWZ", "the numbering of isnady-data's source (hadith-kg)"),
    "muwatta-ibn-wahb": ("MWW", "the numbering of isnady-data's source (hadith-kg)"),
    "sunan-mathura": ("SNM", "the numbering of isnady-data's source (hadith-kg)"),
    "tayalisi": ("TYL", "the numbering of isnady-data's source (hadith-kg)"),
    "ibn-rahawayh": ("RHW", "the numbering of isnady-data's source (hadith-kg)"),
    "humaydi": ("HMD", "the numbering of isnady-data's source (hadith-kg)"),
    "ibn-al-jad": ("JAD", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-shafii": ("MSF", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-ibn-abi-shayba": ("MIS", "the numbering of isnady-data's source (hadith-kg)"),
    "bazzar": ("BZR", "the numbering of isnady-data's source (hadith-kg)"),
    "bazzar-10-13": ("BZX", "the numbering of isnady-data's source (hadith-kg)"),
    "abu-yala": ("YLA", "the numbering of isnady-data's source (hadith-kg)"),
    "ruyani": ("RYN", "the numbering of isnady-data's source (hadith-kg)"),
    "shashi": ("SHS", "the numbering of isnady-data's source (hadith-kg)"),
    "matalib-aliya": ("MTL", "the numbering of isnady-data's source (hadith-kg)"),
    "ithaf-khiyara": ("ITH", "the numbering of isnady-data's source (hadith-kg)"),
    "bughyat-al-bahith": ("BGH", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-sarraj": ("SRJ", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-aisha": ("AIS", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-shamiyyin": ("TSH", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-muwatta-jawhari": ("JWM", "the numbering of isnady-data's source (hadith-kg)"),
    "abu-hanifa-haskafi": ("AHN", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-shihab": ("QDI", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-ibn-mubarak": ("MBR", "the numbering of isnady-data's source (hadith-kg)"),
    "abu-hanifa-abu-nuaym": ("AHU", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-saad": ("DWQ", "the numbering of isnady-data's source (hadith-kg)"),
    "abd-ibn-humayd": ("ABH", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-ibn-umar": ("TRS", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-abu-bakr": ("MRZ", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-shafii-sanjar": ("SNJ", "the numbering of isnady-data's source (hadith-kg)"),
    "maqsad-ali": ("MQS", "the numbering of isnady-data's source (hadith-kg)"),
    "kashf-al-astar": ("KSF", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-uqba": ("UQB", "the numbering of isnady-data's source (hadith-kg)"),
    "jami-mamar": ("MAM", "the numbering of isnady-data's source (hadith-kg)"),
    "jami-ibn-wahb": ("JWH", "the numbering of isnady-data's source (hadith-kg)"),
    "tabarani-saghir": ("TBS", "the numbering of isnady-data's source (hadith-kg)"),
    "tabarani-awsat": ("TBA", "the numbering of isnady-data's source (hadith-kg)"),
    "mashyakha-ibn-tahman": ("THM", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-abu-yala": ("YLM", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ibn-al-arabi": ("ARB", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ibn-qani": ("QNI", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ismaili": ("ISM", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ibn-al-muqri": ("MQR", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ibn-jumay": ("JMY", "the numbering of isnady-data's source (hadith-kg)"),
    "mashyakha-shuhda": ("SHD", "the numbering of isnady-data's source (hadith-kg)"),
    "mashyakha-razi": ("RZI", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-al-safar": ("SFR", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-mukhtass": ("DMK", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-ibn-al-samani": ("SMA", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-sadafi": ("SDF", "the numbering of isnady-data's source (hadith-kg)"),
    "mashyakha-ibn-jamaa": ("JMA", "the numbering of isnady-data's source (hadith-kg)"),
    "mashyakha-ibn-al-bukhari": ("IBB", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-dhahabi": ("DMQ", "the numbering of isnady-data's source (hadith-kg)"),
    "mujam-subki": ("SBK", "the numbering of isnady-data's source (hadith-kg)"),
    "hadith-ismail-ibn-jafar": ("IJF", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-abi-al-jahm": ("AJH", "the numbering of isnady-data's source (hadith-kg)"),
    "hadith-ibn-main": ("IMN", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-luwayn": ("LWN", "the numbering of isnady-data's source (hadith-kg)"),
    "hadith-hisham-ibn-ammar": ("HAM", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-hanbal": ("HNB", "the numbering of isnady-data's source (hadith-kg)"),
    "awail-ibn-abi-asim": ("AWA", "the numbering of isnady-data's source (hadith-kg)"),
    "mafarid-abu-yala": ("MFR", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-ibn-al-bakhtari-11": ("BKA", "the numbering of isnady-data's source (hadith-kg)"),
    "hadith-ibn-al-bakhtari-4": ("BKB", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-ibn-al-bakhtari": ("BKC", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-fakihi": ("FKH", "the numbering of isnady-data's source (hadith-kg)"),
    "ghaylaniyyat": ("GHY", "the numbering of isnady-data's source (hadith-kg)"),
    "turuq-man-kadhaba": ("MKD", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-alf-dinar": ("ALF", "the numbering of isnady-data's source (hadith-kg)"),
    "abu-al-zubayr": ("AZB", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-ibn-hayyan": ("FHY", "the numbering of isnady-data's source (hadith-kg)"),
    "gharaib-malik": ("GML", "the numbering of isnady-data's source (hadith-kg)"),
    "hadith-abi-al-fadl-zuhri": ("ZHR", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-harbi": ("HRB", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-abi-al-tahir": ("ATH", "the numbering of isnady-data's source (hadith-kg)"),
    "ibn-marduyah-tabarani": ("MRD", "the numbering of isnady-data's source (hadith-kg)"),
    "arbain-malini": ("MLN", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-tammam": ("TMM", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-al-iraqiyyin": ("NQS", "the numbering of isnady-data's source (hadith-kg)"),
    "arbain-bayhaqi": ("BYA", "the numbering of isnady-data's source (hadith-kg)"),
    "mihrawaniyyat": ("MHR", "the numbering of isnady-data's source (hadith-kg)"),
    "arbain-ibn-al-mufaddal": ("MFD", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-ibn-al-muqri": ("MQJ", "the numbering of isnady-data's source (hadith-kg)"),
    "awali-malik-ibn-al-hajib": ("AMH", "the numbering of isnady-data's source (hadith-kg)"),
    "awali-malik-abu-ahmad": ("AMK", "the numbering of isnady-data's source (hadith-kg)"),
    "awail-abu-aruba": ("AAR", "the numbering of isnady-data's source (hadith-kg)"),
    "nuskhat-ibrahim-ibn-sad": ("IBS", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-ibn-bishran": ("BSF", "the numbering of isnady-data's source (hadith-kg)"),
    "athar-atima": ("ATM", "the numbering of isnady-data's source (hadith-kg)"),
    "arbain-musawat": ("MSW", "the numbering of isnady-data's source (hadith-kg)"),
    "tuyuriyyat": ("TYR", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-ibn-ism": ("ISA", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-ibn-rashiq": ("RSQ", "the numbering of isnady-data's source (hadith-kg)"),
    "fawaid-ibn-akhi-mimi": ("MIM", "the numbering of isnady-data's source (hadith-kg)"),
    "ahadith-affan": ("AFN", "the numbering of isnady-data's source (hadith-kg)"),
    "juz-sadan": ("SDN", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-abu-hurayra-2": ("AHR", "the numbering of isnady-data's source (hadith-kg)"),
    "ahadith-miia-ibn-tulun": ("TLN", "the numbering of isnady-data's source (hadith-kg)"),
    "bughyat-al-multamis": ("ALA", "the numbering of isnady-data's source (hadith-kg)"),
    "nazm-al-laali": ("NZM", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-abd-al-razzaq": ("ARA", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-abi-ishaq": ("AIH", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-mahamili": ("MHM", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-zajjaji": ("ZJJ", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-ibn-samun": ("SMU", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-ibn-bishran": ("BSA", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-shajari": ("SHJ", "the numbering of isnady-data's source (hadith-kg)"),
    # the Zaydi and Ibadi hadith, on the hadith shelf among the works (2026-12-21)
    "musnad-zayd": ("ZYD", "the numbering of isnady-data's source (hadith-kg)"),
    "musnad-al-rabi": ("RBH", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-ibn-bishran-2": ("BSB", "the numbering of isnady-data's source (hadith-kg)"),
    "amali-ibn-manda": ("MND", "the numbering of isnady-data's source (hadith-kg)"),
}

CODE = re.compile(r"[A-Z][A-Z0-9]{1,4}")
ID = re.compile(r"[A-Z][A-Z0-9]{1,4}(?:\.[A-Z]?[0-9]+)+|[A-Z][A-Z0-9]{1,4}\.M(?:\.[0-9]+)+")


def norm(value: str) -> str:
    """An ID as it is kept: capitals, no spaces (" mus.1196.2 " → "MUS.1196.2")."""
    return re.sub(r"\s+", "", value).upper()


def _number(n: str) -> str:
    """isnady-data's number as the part of an ID: "10:10000" → "10.10000", a stray mark of the source dropped."""
    return ".".join(p for p in re.split(r"[.:]", re.sub(r"[^0-9.:]", "", n)) if p != "")


def local(key: str, h: dict) -> str:
    """The number of a hadith (book.json's entry) in the edition its book's ID follows."""
    refs = h.get("refs") or {}
    if key == "muslim":
        a = str(refs.get("arabic") or "")
        if a:
            main, _, sub = a.partition(".")
            return main + (f".{int(sub)}" if sub else "")
        place = str(refs.get("in-book") or "")
        if h.get("s") == 0 and place.startswith("0:") and place != "0:0":
            return "M." + place[2:]
        return "D" + _number(h["n"])
    return _number(h["n"])


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")


def _books(repo: Path) -> list[tuple[str, Path]]:
    cat = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
    # the hadith collections, and the hadith among the works (the Zaydi and Ibadi books, 2026-12-21)
    return [(e["book"], repo / e["location"]) for e in cat.get("entries", []) + cat.get("works", [])
            if e.get("kind") == "hadith" and e.get("book") and e.get("location")]


def update(repo: Path, today: str | None = None) -> dict:
    """ids/ of the isnady-data folder for every hadith of its books: the IDs given before kept, the new ones given,
    none lost. Returns {code: (all, new, retired)}; raises ValueError when a rule would be broken."""
    today = today or date.today().isoformat()
    ids_dir = repo / "ids"
    reg_path = ids_dir / "books.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else \
        {"format": FORMAT, "books": {}}
    by_key = {v["key"]: c for c, v in reg["books"].items()}
    out = {}
    for key, path in _books(repo):
        code = by_key.get(key)
        if code and reg["books"][code].get("retired"):
            # a book taken out and come back (al-Shajari, now among the Zaydi books): its own code again, its IDs kept
            back = json.loads(path.read_text(encoding="utf-8"))
            reg["books"][code].pop("retired")
            reg["books"][code]["tradition"] = back.get("tradition", reg["books"][code].get("tradition", ""))
        if not code:
            if key not in BOOKS:
                raise ValueError(f"{key}: no code yet; add it to isnady.core.ids.BOOKS (a code never used before)")
            code, edition = BOOKS[key]
            if code in reg["books"]:
                raise ValueError(f"{key}: {code} is already {reg['books'][code]['key']}'s")
            book = json.loads(path.read_text(encoding="utf-8"))
            reg["books"][code] = {"key": key, "title": book.get("title", key), "title_ar": book.get("title_ar", ""),
                                  "tradition": book.get("tradition", ""), "edition": edition, "since": today}
            by_key[key] = code
        book = json.loads(path.read_text(encoding="utf-8"))
        file = ids_dir / f"{code}.json"
        old = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {"code": code, "ids": {}, "retired": {}}
        given = {n: i for i, n in old["ids"].items()}
        taken = set(old["ids"]) | set(old["retired"])
        ids: dict[str, str] = {}
        new = 0
        for h in book["hadiths"]:
            n = h["n"]
            i = given.get(n)
            if not i:
                i = f"{code}.{local(key, h)}"
                if old["retired"].get(i) == n and i not in ids:
                    taken.discard(i)                    # the same number come back: its own ID again
                if i in taken or i in ids:
                    i = f"{code}.D{_number(n)}"
                if i in taken or i in ids:
                    raise ValueError(f"{key} {n}: {i} is taken")
                new += 1
            if not ID.fullmatch(i):
                raise ValueError(f"{key} {n}: {i} is not an isnady ID")
            ids[i] = n
        retired = {i: n for i, n in old["retired"].items() if i not in ids}
        for i, n in old["ids"].items():
            if i not in ids:
                retired[i] = n
        _write(file, {"code": code, "key": key, "ids": ids, "retired": retired})
        out[code] = (len(ids), new, len(set(retired) - set(old["retired"])))
    for code, v in reg["books"].items():
        if v["key"] not in {k for k, _ in _books(repo)} and not v.get("retired"):
            v["retired"] = today
    reg["format"] = FORMAT
    _write(reg_path, reg)
    (ids_dir / "README.md").write_text(readme(reg), encoding="utf-8", newline="\n")
    return out


def readme(reg: dict) -> str:
    """ids/README.md: what an isnady ID is, why it is made so, and the code of every book."""
    rows = "\n".join(f"| `{c}` | {v['title']} | {v.get('title_ar', '')} | {v['edition']} | {v['since']}"
                     f"{' (retired ' + v['retired'] + ')' if v.get('retired') else ''} |"
                     for c, v in sorted(reg["books"].items(), key=lambda x: (x[1].get("tradition") != "sunni",
                                                                                  x[1]["since"], x[0])))
    return f"""# isnady IDs

One name for each hadith, the same in every app, every language and every edition of the data, that never changes.

    MUS.1196.2    Sahih Muslim 1196, its second narration (Fu'ad 'Abd al-Baqi's numbering)
    BUK.1         Sahih al-Bukhari 1 (the numbering of Fath al-Bari)
    TBK.10.10000  al-Tabarani, al-Mu'jam al-Kabir, volume 10, number 10000
    MUS.M.5       the fifth report of Muslim's introduction (al-Muqaddima)

An ID is the book's code and the hadith's number in the edition the literature cites the book by, so it reads as the
citation it already is: nothing new is numbered. The numbers of the other editions stay beside it; the ID replaces
none of them. It opens the hadith at isnady.net/h/MUS.1196.2 and in a search box of any of the apps.

Why it never breaks:

* there is no running number over all the books: an ID holds only its own book's code and number, so a book added
  later starts in a code of its own and no other ID moves;
* a code is given once, never changed and never given to another book (books.json only grows; a book taken out keeps
  its code, retired);
* a hadith keeps the ID it was first given (`<CODE>.json`: each ID and the hadith's number in isnady-data): when the
  data is rebuilt or an edition is added, the ID stays; one whose hadith is gone is kept under `retired` and never
  given to another hadith;
* when the number in the cited edition is not known, the ID has isnady-data's number with `D` before it
  (`MUS.D128`); it stays, the edition's number being added beside it when it is known;
* Latin capitals, digits and dots only, compared without regard to case.

`tools/isnady_ids.py` of isnady gives the new hadith their IDs; `tools/publish_database.py` checks that none is lost
and puts them into the ready database and every pack (`hadith_refs`, scheme `isnady`).

| Code | Book | | IDs follow | Since |
|---|---|---|---|---|
{rows}
"""


def check(repo: Path) -> list[str]:
    """What is wrong with ids/ of the isnady-data folder (nothing: []): a book without a code, a hadith without an
    ID, an ID that went missing."""
    reg_path = repo / "ids" / "books.json"
    if not reg_path.exists():
        return ["ids/books.json is not there: python tools/isnady_ids.py <isnady-data>"]
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    by_key = {v["key"]: c for c, v in reg["books"].items()}
    wrong = []
    for key, path in _books(repo):
        code = by_key.get(key)
        if not code:
            wrong.append(f"{key}: no code")
            continue
        file = repo / "ids" / f"{code}.json"
        if not file.exists():
            wrong.append(f"{key}: ids/{code}.json is not there")
            continue
        have = set(json.loads(file.read_text(encoding="utf-8"))["ids"].values())
        book = json.loads(path.read_text(encoding="utf-8"))
        lacking = [h["n"] for h in book["hadiths"] if h["n"] not in have]
        if lacking:
            wrong.append(f"{key}: {len(lacking)} hadith without an ID ({', '.join(lacking[:5])} …)")
    return wrong


def apply(conn: sqlite3.Connection, repo: Path) -> int:
    """The IDs of ids/ into a database (hadith_refs, scheme 'isnady'), by book key and number: the ready database
    publish_database.py makes, and so every pack cut from it. Returns how many hadith got one."""
    conn.execute("DELETE FROM hadith_refs WHERE scheme = 'isnady'")
    reg = json.loads((repo / "ids" / "books.json").read_text(encoding="utf-8"))
    n = 0
    for code, v in reg["books"].items():
        file = repo / "ids" / f"{code}.json"
        if not file.exists():
            continue
        row = conn.execute("SELECT id FROM collections WHERE key = ?", (v["key"],)).fetchone()
        if not row:
            continue
        numbers = {num: hid for hid, num in conn.execute(
            "SELECT id, number FROM hadiths WHERE collection_id = ?", (row[0],))}
        pairs = [(numbers[num], i) for i, num in json.loads(file.read_text(encoding="utf-8"))["ids"].items()
                 if num in numbers]
        conn.executemany("INSERT OR IGNORE INTO hadith_refs (hadith_id, scheme, value) VALUES (?, 'isnady', ?)",
                         pairs)
        n += len(pairs)
    return n


def of(conn: sqlite3.Connection, hadith_id: int) -> str:
    """A hadith's isnady ID in a database ("" when it has none: a database made before 0.8.41, a book of the user's)."""
    try:
        row = conn.execute("SELECT value FROM hadith_refs WHERE hadith_id = ? AND scheme = 'isnady'",
                           (hadith_id,)).fetchone()
    except sqlite3.Error:
        return ""
    return row[0] if row else ""


def find(conn: sqlite3.Connection, text: str) -> int | None:
    """The hadith an isnady ID names (typed in any case, "mus.1196.2"; "MUS 1196.2" too), or None: not an ID, or
    not in this database."""
    t = norm(re.sub(r"^([A-Za-z][A-Za-z0-9]{1,4})\s+(?=[0-9DMdm])", r"\1.", (text or "").strip()))
    if not ID.fullmatch(t):
        return None
    try:
        row = conn.execute("SELECT hadith_id FROM hadith_refs WHERE scheme = 'isnady' AND value = ?", (t,)).fetchone()
    except sqlite3.Error:
        return None
    return row[0] if row else None


URL = "https://isnady.net/h/"


def url(isnady_id: str) -> str:
    """Where an ID opens on the web: isnady.net/h/MUS.1196.2."""
    return URL + isnady_id
