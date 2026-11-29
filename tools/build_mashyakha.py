"""al-Tusi's Mashyakha of al-Tahdhib and of al-Istibsar (0.8.6): into isnady-data, beside each book, and the copy
isnady reads (src/isnady/assets/sources/mashyakha.json).

Bayram (2026-11-29): "Tusi nin Mesyehasini nereden bulacagiz??????" — al-Tusi, like al-Saduq in al-Faqih, begins most
hadith of his two books with the man he took them from ("محمد بن يعقوب عن علي بن إبراهيم …") and gives his own road
to each of them at the end of the book ("وما ذكرته عن محمد بن يعقوب الكليني فقد أخبرنا به الشيخ … عن محمد بن
يعقوب"). isnady-data's two books are their hadith as the OpenITI corpus has them, which stop before that last part,
so the roads are read from the printed edition (al-Tahdhib: Dar al-Kutub al-Islamiyya, with the Sharh al-Mashyakha of
Hasan al-Musawi al-Kharsan; al-Istibsar: the same press, volume 4, pages 305-343), the pages as lib.eshia.ir gives
them. Then (Bayram: "isnady-data yi düzenli tut!") the text is kept in isnady-data beside its book, and isnady's copy
is made from there.

    python tools/build_mashyakha.py PAGES ISNADY_DATA     the pages → ISNADY_DATA/hadith/shia/<book>/mashyakha.json
                                                          and isnady's copy
    python tools/build_mashyakha.py --from-data ISNADY_DATA   isnady's copy only, from isnady-data's files

PAGES: a folder with tahdhib/NNNN.html (lib.eshia.ir/27854/1/N) and istibsar/NNNN.html (lib.eshia.ir/11002/4/N).
What is kept is al-Tusi's own text alone: the editor's notes under the line of each page, his note numbers and his
brackets around "ما ذكرته" are left out; nothing of the text is changed. Then run build_data_repo.py --hashes on
isnady-data, so that its catalog carries the books' new fingerprints.
"""
import glob
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "isnady" / "assets" / "sources" / "mashyakha.json"
SCHEMA = "isnady-mashyakha/1"
BOOKS = {
    "tahdhib": {
        "folder": "hadith/shia/tahdhib_al_ahkam_al_shaykh_al_tusi", "pages": "tahdhib",
        "title": "Mashyakha of Tahdhib al-Ahkam — al-Tusi", "title_ar": "مشيخة تهذيب الأحكام",
        "edition": "Tahdhib al-Ahkam, Dar al-Kutub al-Islamiyya, with the Sharh Mashyakhat Tahdhib al-Ahkam of Hasan "
                   "al-Musawi al-Kharsan (al-Tusi's text above the editor's line)",
        "pages_url": "https://ar.lib.eshia.ir/27854/1/4",
        "start": "قال محمد بن الحسن بن علي الطوسي", "end": "وآله الطاهرين وسلم."},
    "istibsar": {
        "folder": "hadith/shia/al_istibsar_al_shaykh_al_tusi", "pages": "istibsar",
        "title": "Mashyakha of al-Istibsar — al-Tusi", "title_ar": "مشيخة الاستبصار",
        "edition": "al-Istibsar, Dar al-Kutub al-Islamiyya, volume 4, pages 305-343",
        "pages_url": "https://ar.lib.eshia.ir/11002/4/305",
        "start": "ثم اختصرت في الجزء الثالث", "end": "انشاء الله تعالى."},
}
ABOUT = ("al-Tusi's own roads to the men he begins his hadith with, from the end of the book, in his words; isnady "
         "draws them at the head of the chains (the book's text is not changed).")


def page_text(path: str) -> str:
    """The text of one page above the editor's line."""
    h = Path(path).read_text(encoding="utf-8")
    m = re.search(r'id="book-page-content".*?</div>(.*?)(?:<hr>|</td>)', h, re.DOTALL)
    if not m:
        return ""
    body = re.split(r"<p class=rfdLine>|_{10,}", m.group(1))[0]
    body = re.sub(r"<span class=rfdAlaem>.*?</span>", "", body)
    body = re.sub(r"<[^>]+>", " ", body)
    return html.unescape(body)


def book_text(folder: str, start: str, end: str) -> str:
    t = " ".join(page_text(p) for p in sorted(glob.glob(str(Path(folder) / "*.html"))))
    t = t.replace("‌", " ")
    t = re.sub(r"\s*\([٠-٩0-9]+\)\s*|\s*\[[٠-٩0-9]+\]\s*", " ", t)  # the editor's note numbers
    t = re.sub(r"\(\s*((?:ف|و)?ما\s+ذكرته)\s*\)", r"\1", t)  # "( فما ذكرته )"
    t = re.sub(r"ومن جملة\.\s*ما", "ومن جملة ما", t)
    t = re.sub(r"\s+", " ", t).strip()
    a, b = t.find(start), t.find(end)
    if a < 0 or b < 0:
        raise SystemExit(f"{folder}: the beginning or the end of the Mashyakha is not in the pages")
    return t[a:b + len(end)]


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def isnady_copy(data_dir: Path) -> None:
    """isnady's copy, from isnady-data's files."""
    out = {"about": "al-Tusi's Mashyakha, his own words, as isnady-data keeps it beside each book "
                    "(tools/build_mashyakha.py)"}
    for key, b in BOOKS.items():
        f = json.loads((data_dir / b["folder"] / "mashyakha.json").read_text(encoding="utf-8"))
        if f.get("schema") != SCHEMA or f.get("book") != key:
            raise SystemExit(f"{b['folder']}/mashyakha.json is not the Mashyakha of {key}")
        out[key] = {"source": f"isnady-data: {b['folder']}/mashyakha.json", "text": f["text"]}
    write_json(OUT, out)
    print(f"written {OUT}")


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "--from-data":
        isnady_copy(Path(argv[2]))
        return 0
    if len(argv) != 3:
        print(__doc__)
        return 2
    pages, data_dir = Path(argv[1]), Path(argv[2])
    for key, b in BOOKS.items():
        text = book_text(str(pages / b["pages"]), b["start"], b["end"])
        write_json(data_dir / b["folder"] / "mashyakha.json",
                   {"schema": SCHEMA, "book": key, "title": b["title"], "title_ar": b["title_ar"],
                    "compiler": "al-Tusi (d. 460)", "edition": b["edition"], "pages": b["pages_url"],
                    "about": ABOUT, "text": text})
        print(f"{b['folder']}/mashyakha.json: {len(text)} characters")
    isnady_copy(data_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
