"""Build src/isnady/assets/sources/mashyakha.json: al-Tusi's Mashyakha of al-Tahdhib and of al-Istibsar (0.8.6).

Bayram (2026-11-29): "Tusi nin Mesyehasini nereden bulacagiz??????" — al-Tusi, like al-Saduq in al-Faqih, begins most
hadith of his two books with the man he took them from ("محمد بن يعقوب عن علي بن إبراهيم …") and gives his own road
to each of them at the end of the book ("وما ذكرته عن محمد بن يعقوب الكليني فقد أخبرنا به الشيخ … عن محمد بن
يعقوب"). isnady-data's two books are their hadith alone, without that last part, so the roads are read from the
printed edition (al-Tahdhib: Dar al-Kutub al-Islamiyya, with the Sharh al-Mashyakha of Hasan al-Musawi al-Kharsan;
al-Istibsar: the same press, volume 4, pages 305-343), the pages as lib.eshia.ir gives them.

    python tools/build_mashyakha.py PAGES

PAGES: a folder with tahdhib/NNNN.html (lib.eshia.ir/27854/1/N) and istibsar/NNNN.html (lib.eshia.ir/11002/4/N).
What is kept is al-Tusi's own text alone: the editor's notes under the line of each page, his note numbers and his
brackets around "ما ذكرته" are left out; nothing of the text is changed.
"""
import glob
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "isnady" / "assets" / "sources" / "mashyakha.json"
BOOKS = {
    "tahdhib": {"pages": "tahdhib", "source": "https://ar.lib.eshia.ir/27854/1/4",
                "start": "قال محمد بن الحسن بن علي الطوسي", "end": "وآله الطاهرين وسلم."},
    "istibsar": {"pages": "istibsar", "source": "https://ar.lib.eshia.ir/11002/4/305",
                 "start": "ثم اختصرت في الجزء الثالث", "end": "انشاء الله تعالى."},
}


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


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    out = {"about": "al-Tusi's Mashyakha, his own words, from the printed edition (tools/build_mashyakha.py)"}
    for key, b in BOOKS.items():
        out[key] = {"source": b["source"], "text": book_text(str(Path(argv[1]) / b["pages"]), b["start"], b["end"])}
        print(key, len(out[key]["text"]), "characters")
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
