"""Build src/isnady/assets/sources/mutanathir.json: the hadith al-Kattani counts as mutawatir in his Nazm al-mutanathir
min al-hadith al-mutawatir (0.8.8).

Bayram (2026-12-02): "büyük problemlerin hepsini çöz" → chosen: garîb / azîz / meşhûr / mütevâtir. Ibn Hajar does not
make tawatur a number ("ما بلغت رواته في الكثرة مبلغا أحالت العادة تواطؤهم على الكذب"), so isnady does not call a hadith
mutawatir by counting its chains: it says so where a scholar of the hadith has said it. Muhammad b. Ja'far al-Kattani
(d. 1345) gathered in his Nazm what al-Suyuti (al-Azhar al-mutanathira), al-Zabidi and others counted as mutawatir,
each with the Companions it comes from.

    python tools/build_mutanathir.py NAZM.txt

NAZM: the OpenITI text 1345IbnJacfarKattani.NazmMutanathir.Shamela0007016-ara1 (307 numbered entries). What is kept for
each entry: its number, its chapter, the words of the hadith it begins with, in his brackets ("(من كذب علي متعمدا
فليتبوأ مقعده من النار)"), and the first sentence of his account (who narrated it). An entry that names a subject
rather than a text ("أمر الجنب بالوضوء إذا أراد النوم" — a tawatur of meaning) has no words to find: it is kept, with
no words, and never tied to a hadith.

The hadith he opens with by custom, "إنما الأعمال بالنيات", is left out: he quotes Ibn al-Salah that it is not of
that kind.

A hadith is the one he means when its Arabic text has his words, normalised as isnady normalises (core.turuq).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "isnady" / "assets" / "sources" / "mutanathir.json"
MARK = re.compile(r"\s*(?:ms\d+|PageV\d+P\d+)\s*")


def clean(text: str) -> str:
    text = MARK.sub(" ", text.replace("\n~~", " "))
    text = re.sub(r"^#\s*", "", text, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", text).strip()


def main(path: str) -> None:
    raw = Path(path).read_text(encoding="utf-8")
    chapter = ""
    opening = False
    out = []
    for part in re.split(r"^### \| ", raw, flags=re.MULTILINE)[1:]:
        head, _, body = part.partition("\n")
        number = re.match(r"(\d+)-\s*$", head.strip())
        if not number:
            if head.strip().startswith("[حديث الافتتاح"):
                opening = True          # the hadith he opens with, by custom, and says is not mutawatir
            elif head.strip().startswith("(") and not head.strip().startswith("(مقدمة"):
                chapter = clean(head + "\n" + body).strip("(). ")
            continue
        if opening:
            opening = False
            continue
        text = clean(body.split("\n### ")[0])
        lead = re.match(r"\(([^()]{3,200})\)\s*\.?", text)
        words = lead.group(1).strip() if lead and len(lead.group(1).split()) >= 3 else ""
        rest = text[lead.end():] if lead else text
        said = re.split(r"(?<=[.])\s", rest.lstrip("- ").strip(), maxsplit=1)[0]
        if len(said) > 400:                 # a long list of Companions: cut at a word, and say so
            said = said[:400].rsplit(" ", 1)[0].rstrip(" و،,") + " …"
        out.append({"n": int(number.group(1)), "chapter": chapter, "words": words,
                    "subject": "" if words else re.split(r"\s+-\s+", text, maxsplit=1)[0][:160],
                    "said": said})
    OUT.write_text(json.dumps({"work": "1345IbnJacfarKattani.NazmMutanathir.Shamela0007016-ara1",
                               "entries": out}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(out)} entries, {sum(1 for e in out if e['words'])} with the words of a hadith → {OUT}")


if __name__ == "__main__":
    main(sys.argv[1])
