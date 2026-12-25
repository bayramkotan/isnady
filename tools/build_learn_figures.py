"""Learn → "How isnady weighs a hadith": the figures of the algorithms, drawn as SVG — the same files in isnady,
isnady-rs and isnady.net, in every language of Learn, light and dark (0.8.35; fifteen languages since 0.8.52: the
words beyond Arabic, Turkish and English are in tools/learn_i18n.json).

Bayram (2026-12-18): "Eşleştirmenin çizimini, râvilerin istatistiğinin bir formülü ve algoritmasını detaylıca sunabilir
miyiz? … Grafik ağırlıklı gösterimler olacak daha çok. Learn kısmında garîb, güçlü,… bunların örnekleri grafiklerle
gösterilirse mükemmel olur."

    python tools/build_learn_figures.py --data PATH/isnady.db   # count the examples again from a full database
    python tools/build_learn_figures.py                          # write the SVGs from figures/data.json
    python tools/build_learn_figures.py --check                  # exit 1 when a written SVG is not what it would be
    python tools/build_learn_figures.py --mobile ../isnady-mobile  # the phone's eight, 440 wide (--check too)

The numbers are counted by isnady's own core (strength, turuq, narrators) on a database with every book imported and
kept in src/isnady/assets/learn/figures/data.json, so the figures are drawn without a database and the same on every
computer. The SVGs are written to the Python package, to isnady-rs (../isnady-rs, when it is beside this repository)
and to the site. Only plain SVG (no ids, no markers, no CSS): Qt's renderer draws it as the browsers do.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "src" / "isnady" / "assets" / "learn" / "figures"
DATA = FIG / "data.json"
OUTS = [FIG, ROOT.parent / "isnady-rs" / "crates" / "isnady-gui" / "ui" / "img" / "learn",
        ROOT / "web" / "public_html" / "assets" / "learn"]
LANGS = ("ar", "tr", "en", "de", "fr", "es", "pt", "ru", "id", "ms", "ur", "bn", "fa", "az", "uz")
RTL = ("ar", "fa", "ur")                 # read from the right: the titles stand at the right edge
I18N = json.loads((Path(__file__).resolve().parent / "learn_i18n.json").read_text(encoding="utf-8"))
W = 760

THEMES = {
    "light": {"bg": "#FBFAF6", "ink": "#17231F", "muted": "#5E6B66", "line": "#DCD6C8", "soft": "#EFEBE1",
              "brand": "#0D5C50", "gold": "#B7862A", "book": "#E9EEEB", "on": "#FFFFFF",
              "lv": {3: "#2E7D4F", 2: "#1D4777", 1: "#B4552D", 0: "#A33A3A"}},
    "dark": {"bg": "#16201D", "ink": "#E6EEEA", "muted": "#9AA8A2", "line": "#34433E", "soft": "#1F2B27",
             "brand": "#5CC4AC", "gold": "#D6B25E", "book": "#25322E", "on": "#0E1715",
             "lv": {3: "#6FC08F", 2: "#7FAEE0", 1: "#E08A64", 0: "#E07A7A"}},
}
UI = "Public Sans"                     # one family each: Qt's SVG reads no list of families; the apps carry both
AR = "Noto Naskh Arabic"

# ------------------------------------------------------------------------------------------------ the words
T = {
    "strong": {"ar": "قوي", "tr": "Güçlü", "en": "Strong"},
    "good": {"ar": "جيد", "tr": "İyi", "en": "Good"},
    "weak": {"ar": "ضعيف", "tr": "Zayıf", "en": "Weak"},
    "vweak": {"ar": "ضعيف جدًا", "tr": "Çok zayıf", "en": "Very weak"},
    "gharib": {"ar": "غريب", "tr": "Garîb", "en": "Gharib"},
    "aziz": {"ar": "عزيز", "tr": "Azîz", "en": "'Aziz"},
    "mashhur": {"ar": "مشهور", "tr": "Meşhûr", "en": "Mashhur"},
    "prophet": {"ar": "النبي ﷺ", "tr": "Peygamber ﷺ", "en": "The Prophet ﷺ"},
    "chains": {"ar": "سندًا", "tr": "senet", "en": "chains"},
    "candidates": {"ar": "مرشحًا", "tr": "aday", "en": "candidates"},
    # identification
    "id_title": {"ar": "من «نافع» في هذا السند؟", "tr": "Bu senetteki «نافع» kim?",
                 "en": "Who is «نافع» in this chain?"},
    "id_chain": {"ar": "البخاري: مالك عن نافع عن ابن عمر", "tr": "Buhârî: مالك عن نافع عن ابن عمر",
                 "en": "al-Bukhari: مالك عن نافع عن ابن عمر"},
    "id_s1": {"ar": "الاسم: كل من اسمه نافع في التقريب", "tr": "İsim: Takrîb'de adı Nâfi' olan herkes",
              "en": "Name: everyone called Nafi' in the Taqrib"},
    "id_s2": {"ar": "الكتاب: من له رواية في البخاري (خ، خت، ع)", "tr": "Kitap: Buhârî'de rivayeti olanlar (خ، خت، ع)",
              "en": "Book: those with hadith in al-Bukhari (خ، خت، ع)"},
    "id_s3": {"ar": "الترتيب: طبقته بين ابن عمر (1) ومالك (7)", "tr": "Sıra: tabakası İbn Ömer (1) ile Mâlik (7) arasında",
              "en": "Order: his generation between Ibn 'Umar (1) and Malik (7)"},
    "id_s4": {"ar": "الشيخ والتلميذ: يُرى بين مالك وابن عمر في الأسانيد المعروفة",
              "tr": "Hoca ve talebe: tanınmış senetlerde Mâlik ile İbn Ömer arasında görülen",
              "en": "Teacher and student: seen between Malik and Ibn 'Umar in the chains already read"},
    "id_vs": {"ar": "{a} سندًا، والباقون {b}", "tr": "{a} senet, ötekiler {b}", "en": "{a} chains, the others {b}"},
    "id_res": {"ar": "نافع أبو عبد الله المدني، مولى ابن عمر — ثقة ثبت (المرتبة 2)",
               "tr": "Nâfi' Ebû Abdillâh el-Medenî, İbn Ömer'in mevlâsı — sika sebt (2. mertebe)",
               "en": "Nafi' Abu 'Abd Allah al-Madani, the client of Ibn 'Umar — thiqa thabt (rank 2)"},
    # meeting
    "mt_title": {"ar": "كم مرة التقى الراويان؟", "tr": "İki râvi kaç senette buluşuyor?",
                 "en": "How often do two narrators meet?"},
    "mt_note": {"ar": "سُمك الخط = عدد الأسانيد التي يقف فيها الاثنان متجاورين",
                "tr": "Çizginin kalınlığı = ikisinin yan yana durduğu senet sayısı",
                "en": "Line width = the chains in which the two stand side by side"},
    "mt_teacher": {"ar": "شيخه", "tr": "hocası", "en": "his teacher"},
    "mt_students": {"ar": "تلاميذه", "tr": "talebeleri", "en": "his students"},
    # ranks
    "rk_title": {"ar": "ثقة الراوي r من مرتبته عند ابن حجر", "tr": "Râvinin güvenilirliği r: İbn Hacer'in mertebesinden",
                 "en": "A narrator's reliability r, from Ibn Hajar's rank"},
    "rk_note": {"ar": "النقطة: r · الخط: المدى (أدنى–أعلى)", "tr": "Nokta: r · çizgi: aralık (en düşük–en yüksek)",
                "en": "Dot: r · bar: its range (low–high)"},
    # serial
    "se_title": {"ar": "طريق واحد: R = r₁ · r₂ · … · rₙ", "tr": "Tek yol: R = r₁ · r₂ · … · rₙ",
                 "en": "One road: R = r₁ · r₂ · … · rₙ"},
    "se_note": {"ar": "الأشرطة: قوي ≥ 90٪ · جيد ≥ 75٪ · ضعيف ≥ 50٪ · ضعيف جدًا دون ذلك",
                "tr": "Bantlar: Güçlü ≥ %90 · İyi ≥ %75 · Zayıf ≥ %50 · altı Çok zayıf",
                "en": "Bands: Strong ≥ 90% · Good ≥ 75% · Weak ≥ 50% · Very weak below"},
    "se_x": {"ar": "عدد الرواة في السند", "tr": "Senetteki râvi sayısı", "en": "Narrators in the chain"},
    "se_thiqa": {"ar": "ثقة", "tr": "sika", "en": "thiqa"},
    "se_saduq": {"ar": "صدوق", "tr": "sadûk", "en": "saduq"},
    "se_yahim": {"ar": "صدوق يهم", "tr": "sadûk, vehimli", "en": "saduq with lapses"},
    "se_maqbul": {"ar": "مقبول", "tr": "makbûl", "en": "maqbul"},
    "se_daif": {"ar": "ثقات + ضعيف واحد", "tr": "sikalar + bir zayıf", "en": "thiqat + one da'if"},
    # roads
    "rd_title": {"ar": "طرق يقوّي بعضها بعضًا", "tr": "Birbirini destekleyen yollar",
                 "en": "Roads that hold each other up"},
    "rd_formula": {"ar": "R(عقدة) = r · (1 − Π (1 − R(طريق تحتها)))", "tr": "R(düğüm) = r · (1 − Π (1 − R(alttaki yol)))",
                   "en": "R(knot) = r · (1 − Π (1 − R(road below)))"},
    "rd_comp": {"ar": "صحابي", "tr": "Sahâbî", "en": "Companion"},
    "rd_a": {"ar": "طريق أ", "tr": "A yolu", "en": "road A"},
    "rd_b": {"ar": "طريق ب", "tr": "B yolu", "en": "road B"},
    "rd_k": {"ar": "طرق مستقلة كل منها 60٪", "tr": "Her biri %60 olan bağımsız yollar",
             "en": "Independent roads of 60% each"},
    "rd_kx": {"ar": "عدد الطرق", "tr": "Yol sayısı", "en": "Number of roads"},
    "rd_lost": {"ar": "تضيع الكلمات فقط إذا ضاعت في كل الطرق", "tr": "Söz ancak bütün yollarda kaybolursa kaybolur",
                "en": "The words are lost only if every road loses them"},
    # priors
    "pr_title": {"ar": "الراوي غير المعروف: يمثله رواة كتابه", "tr": "Tanınmayan râvi: kitabının râvileri onu temsil eder",
                 "en": "An unknown narrator: his book's narrators stand for him"},
    "pr_note": {"ar": "المتوسط والنسبة 10٪–90٪ لرواة أسانيد كل كتاب المعروفين",
                "tr": "Her kitabın tanınan senet râvilerinin ortalaması ve %10–%90 aralığı",
                "en": "Mean and 10th–90th percentile of each book's identified narrators"},
    "pr_links": {"ar": "حلقة", "tr": "halka", "en": "links"},
    # range
    "ra_title": {"ar": "ما الذي يحسم النتيجة؟", "tr": "Sonucu kim belirliyor?", "en": "What decides the result?"},
    "ra_note": {"ar": "R إذا كان الراوي في أدنى مداه وأعلاه، والباقون في الوسط",
                "tr": "Râvi aralığının en altında ve en üstündeyken R; ötekiler ortada",
                "en": "R with the narrator at the foot and the top of his range, the others in the middle"},
    "ra_all": {"ar": "الكل معًا", "tr": "hepsi birlikte", "en": "all together"},
    # scale
    "sc_title": {"ar": "قوي، جيد، ضعيف، ضعيف جدًا: أربعة أمثلة", "tr": "Güçlü, iyi, zayıf, çok zayıf: dört örnek",
                 "en": "Strong, good, weak, very weak: four examples"},
    "sc_note": {"ar": "النقطة: R · الخط: المدى · مدى 40 نقطة أو أكثر = غير مؤكد",
                "tr": "Nokta: R · çizgi: aralık · 40 puan ve üstü aralık = belirsiz",
                "en": "Dot: R · bar: its range · a range of 40 points or more = uncertain"},
    # trees
    "tr_road": {"ar": "طريق", "tr": "yol", "en": "road"},
    "tr_cut": {"ar": "طريق مقطوع: الساقط يُعد مجهولًا", "tr": "Kesik yol: düşen râvi meçhul sayılır",
               "en": "A road cut short: the dropped narrator counts as unknown"},
    "tr_unknown": {"ar": "متقطع: راوٍ لا حكم عليه هنا، يمثله رواة كتابه", "tr": "Kesik çizgi: hakkında hüküm okunamayan râvi; kitabının râvileri onu temsil eder",
                   "en": "Dashed: no verdict to read for him; his book's narrators stand for him"},
    "ch_note": {"ar": "كل راوٍ بثقته r، وبجانبه ما يصل إلى ما تحته: حاصل ضرب r من الأعلى",
                "tr": "Her râvi kendi r'siyle; yanında alta ulaşan pay: yukarıdan r'lerin çarpımı",
                "en": "Each narrator with his r; beside him what reaches below him: the product of the r above"},
    "ch_r": {"ar": "R حتى هنا", "tr": "Buraya kadar R", "en": "R so far"},
    # turuq
    "tq_below": {"ar": "تحتها: لا تُعد", "tr": "Altında: sayılmaz", "en": "Below: not counted"},
    "tq_place": {"ar": "الطبقة {n}", "tr": "{n}. tabaka", "en": "place {n}"},
    "tq_fewest": {"ar": "أقل عدد: {n} ← {k}", "tr": "En az: {n} → {k}", "en": "Fewest: {n} → {k}"},
    "tq_rule_gharib": {"ar": "ينفرد به راوٍ واحد في موضع ما من السند", "tr": "Senedin bir yerinde tek râvi",
                       "en": "One narrator alone at some place of the chain"},
    "tq_rule_aziz": {"ar": "لا يرويه أقل من اثنين عن اثنين", "tr": "Hiçbir yerde ikiden az değil",
                     "en": "Never fewer than two"},
    "tq_rule_mashhur": {"ar": "أكثر من اثنين في كل موضع", "tr": "Her yerde ikiden fazla",
                        "en": "More than two at every place"},
}
KIND_WORD = {"Strong": "strong", "Good": "good", "Weak": "weak", "Very weak": "vweak"}


def tx(key: str, lang: str, **kw) -> str:
    s = T[key].get(lang) or I18N["fig"].get(lang, {}).get(key) or T[key]["en"]
    return s.format(**kw) if kw else s


def num(n, lang: str) -> str:
    s = f"{n:,}"
    sep = ("." if lang in ("tr", "de", "es", "pt", "id", "az") else "\u202f" if lang in ("fr", "ru", "uz")
           else "" if lang in RTL else ",")     # right to left: no separator, it breaks the number in the line
    return s.replace(",", sep)


def pc(p: int, lang: str) -> str:
    if lang == "tr":
        return f"%{p}"
    if lang in RTL:
        return f"{p}٪"
    return f"{p}\u202f%" if lang in ("fr", "de", "ru", "es", "pt") else f"{p}%"


def bk(names: dict, lang: str) -> str:
    """A book's name in the language, or in English (data.json names them in Arabic, Turkish and English)."""
    return names.get(lang) or names["ar" if lang in RTL else "en"]   # Persian and Urdu: the Arabic name


def rank_name(rank: int, lang: str) -> str:
    return RANK_NAMES[rank].get(lang) or I18N["rank_names"].get(lang, [None] * 12)[rank - 1] or RANK_NAMES[rank]["en"]


def font_ui(lang: str) -> str:
    return "Noto Sans Bengali" if lang == "bn" else UI


def esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


PARTICLES = ("بن", "بنت", "ابن", "أبو", "أبي", "أم", "عبد", "ذو")


def short(label: str, chars: int = 22) -> str:
    """A name in at most about `chars` letters, whole words, never ending on b., Abu or 'Abd (عبد الله بن عمر, not
    عبد الله بن)."""
    words = label.split()
    out: list[str] = []
    for w in words:
        if out and len(" ".join(out + [w])) > chars:
            break
        out.append(w)
    bare = lambda w: "".join(ch for ch in w if not "\u064b" <= ch <= "\u0652")  # noqa: E731
    while len(out) > 1 and bare(out[-1]) in PARTICLES:
        out.pop()
    if len(out) <= 2 and out and out[0] == "عبد" and len(words) > len(out):
        out = words[:min(len(words), 4)]
        while len(out) > 1 and out[-1] in PARTICLES:
            out.pop()
    return " ".join(out)


# ------------------------------------------------------------------------------------------------ the data
def collect(db: str) -> dict:
    import sqlite3

    sys.path.insert(0, str(ROOT / "src"))
    from isnady.core import narrators as N
    from isnady.core import strength, titles, turuq
    from isnady.core.common_link import _name
    from isnady.core.rijal import COLLECTION_MARKS

    conn = sqlite3.connect(db)

    def hid(book: str, number: str) -> int:
        return conn.execute("SELECT h.id FROM hadiths h JOIN collections c ON c.id = h.collection_id "
                            "WHERE c.key = ? AND h.number = ?", (book, number)).fetchone()[0]

    def books(key: str) -> dict:
        return {lang: titles.book(key, key, lang) for lang in LANGS}

    def person(pattern: str) -> int:
        return conn.execute("SELECT id FROM persons WHERE name_ar LIKE ? AND COALESCE(tradition, 'sunni') = 'sunni' "
                            "ORDER BY id LIMIT 1", (pattern,)).fetchone()[0]

    out: dict = {"about": "Counted by tools/build_learn_figures.py --data from a database with every book imported."}
    # 1. who is Nafi' in "Malik from Nafi' from Ibn 'Umar" (al-Bukhari)
    idx = N.Index(conn)
    malik, ibn_umar = person("مالك بن أنس بن مالك بن أبي عامر%"), person("عبد الله بن عمر بن الخطاب%")
    named = set(idx.candidates(N.without_spelling(N.tokens("نافع"))))
    in_book = {p for p in named if idx.marks[p] & set(COLLECTION_MARKS["bukhari"])}
    lo, hi = idx.tabaqa[ibn_umar], idx.tabaqa[malik]
    ordered = {p for p in in_book if idx.tabaqa[p] is not None and lo <= idx.tabaqa[p] <= hi}
    seen = {}
    for p in ordered:
        seen[p] = conn.execute(
            "SELECT COUNT(*) FROM isnad_links a JOIN isnad_links b ON b.isnad_id = a.isnad_id AND b.position = "
            "a.position + 1 JOIN isnad_links c ON c.isnad_id = a.isnad_id AND c.position = a.position + 2 "
            "WHERE a.person_id = ? AND b.person_id = ? AND c.person_id = ?", (malik, p, ibn_umar)).fetchone()[0]
    best = sorted(seen.items(), key=lambda kv: -kv[1])
    out["ident"] = {"steps": [len(named), len(in_book), len(ordered), 1], "seen": best[0][1],
                    "others": best[1][1] if len(best) > 1 else 0}
    nafi = best[0][0]
    # 2. Nafi' and the narrators he meets
    q = ("SELECT b.person_id, COUNT(*) FROM isnad_links a JOIN isnad_links b ON b.isnad_id = a.isnad_id "
         "AND b.position = a.position {} WHERE a.person_id = ? AND b.person_id IS NOT NULL "
         "AND b.person_id != a.person_id GROUP BY b.person_id ORDER BY 2 DESC, 1 LIMIT 6")
    out["meet"] = {"name": _name(conn, nafi),
                   "teachers": [[_name(conn, p), n] for p, n in conn.execute(q.format("+ 1"), (nafi,))][:2],
                   "students": [[_name(conn, p), n] for p, n in conn.execute(q.format("- 1"), (nafi,))]}
    # 3. the books' narrators (empirical Bayes)
    out["priors"] = []
    for key in ("bukhari", "muslim", "malik", "nasai", "abudawud", "ahmad", "tirmidhi", "ibnmajah",
                "istibsar", "tahdhib", "faqih", "kafi"):
        r, lo_, hi_, links = strength.prior(conn, key)
        out["priors"].append({"book": books(key), "r": strength.pct(r), "low": strength.pct(lo_),
                              "high": strength.pct(hi_), "links": links,
                              "shia": key in ("istibsar", "tahdhib", "faqih", "kafi")})

    # 4. four hadith weighed, from strong to very weak
    def weighed(book: str, number: str) -> dict:
        s = strength.analyse(conn, hid(book, number))
        nodes = []
        for n in s["nodes"]:
            nodes.append({"id": n["id"], "parent": n["parent"], "kind": n["kind"], "percent": n["percent"],
                          "r": round(n["r"], 6),
                          "known": n["known"], "cut": n.get("cut", False), "rank": n.get("rank"),
                          "label": n["label"] if n["kind"] not in ("book", "prophet") else ""})
            if n["kind"] == "book":
                k, _, no = n["label"].rpartition(" ")
                key = next((c for (c,) in conn.execute("SELECT c.key FROM hadiths h JOIN collections c ON "
                                                       "c.id = h.collection_id WHERE h.id = ?", (n["hadith"],))), "")
                nodes[-1]["book"] = books(key)
                nodes[-1]["number"] = no
        names = {n["id"]: n["label"] for n in s["nodes"]}
        return {"book": books(book), "number": number, "percent": s["percent"], "low": s["low"], "high": s["high"],
                "word": s["word"], "uncertain": s["uncertain"], "nodes": nodes,
                "roads": [r["percent"] for r in s["roads"]],
                "decisive": [{"name": short(names[d["knot"]], 26), "low": d["low"], "high": d["high"]}
                             for d in s["decisive"]]}

    out["weighed"] = [weighed("bukhari", "2333"), weighed("tirmidhi", "85"), weighed("tirmidhi", "4"),
                      weighed("tirmidhi", "347")]

    # 5. the roads counted: gharib, 'aziz, mashhur
    def counted(book: str, number: str) -> dict:
        h = hid(book, number)
        c = turuq.classify(conn, h, names=False)
        depth = len(c["places"])
        paths = []
        for x in [h] + [r["hadith_id"] for r in turuq._same(conn, h)]:
            for p in turuq._paths(conn, x):
                paths.append([_name(conn, q) for q in p[:depth + 1]])
        return {"book": books(book), "number": number, "kind": c["kind"], "chains": c["chains"],
                "places": [p["count"] for p in c["places"]], "paths": paths}

    out["counted"] = [counted("bukhari", "1"), counted("bukhari", "388"), counted("bukhari", "1843")]
    return out


# ------------------------------------------------------------------------------------------------ drawing
class Svg:
    def __init__(self, th: dict, lang: str) -> None:
        self.th, self.lang, self.out = th, lang, []

    def text(self, x, y, s, size=13, fill=None, anchor="start", weight=400, arabic=False, opacity=None):
        font = AR if arabic or self.lang in RTL else font_ui(self.lang)
        s = str(s)
        if any("\u0600" <= ch <= "\u06ff" for ch in s) and (self.lang in RTL or arabic):
            s = "\u202b" + s + "\u202c"         # read right to left (Qt and the browsers alike)
        extra = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" '
                        f'font-weight="{weight}" fill="{fill or self.th["ink"]}" text-anchor="{anchor}"{extra}>'
                        f'{esc(s)}</text>')

    def rect(self, x, y, w, h, fill, rx=0, stroke=None, dash=False, opacity=None, sw=1):
        extra = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        extra += ' stroke-dasharray="5 4"' if dash else ""
        extra += f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" '
                        f'rx="{rx}" fill="{fill}"{extra}/>')

    def line(self, x1, y1, x2, y2, stroke, width=1, dash=False, opacity=None):
        extra = ' stroke-dasharray="4 4"' if dash else ""
        extra += f' stroke-opacity="{opacity}"' if opacity is not None else ""
        self.out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                        f'stroke-width="{width}"{extra}/>')

    def path(self, d, stroke, width=1.5, fill="none", opacity=None, dash=False):
        extra = f' stroke-opacity="{opacity}"' if opacity is not None else ""
        extra += ' stroke-dasharray="5 4"' if dash else ""
        self.out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
                        f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    def circle(self, x, y, r, fill, stroke=None):
        extra = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
        self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{extra}/>')

    def poly(self, pts, fill):
        self.out.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"/>')

    def arrow(self, x1, y1, x2, y2, colour, width=2):
        """A line with a filled head at (x2, y2) (no markers: Qt's SVG has none)."""
        import math

        self.line(x1, y1, x2, y2, colour, width)
        a = math.atan2(y2 - y1, x2 - x1)
        s = 7 + width
        self.poly([(x2, y2), (x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45)),
                   (x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45))], colour)

    def head(self, title, note=None) -> float:
        x, anchor = (W - 28, "end") if self.lang in RTL else (28, "start")
        if narrow():                          # the phone (isnady-mobile): smaller, and wrapped
            y = 34
            for line in wrap(title, int((W - 56) / 8.6)):
                self.text(x, y, line, 16, anchor=anchor, weight=700)
                y += 21
            for line in wrap(note or "", int((W - 56) / 6.2)):
                self.text(x, y + 2, line, 12, self.th["muted"], anchor)
                y += 17
            return y + 16
        self.text(x, 40, title, 19, anchor=anchor, weight=700)
        if note:
            self.text(x, 64, note, 12.5, self.th["muted"], anchor)
            return 88
        return 66

    def done(self, h: float) -> str:
        h = int(h + 0.5)
        body = "\n".join(self.out)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">\n'
                f'<rect width="{W}" height="{h}" rx="14" fill="{self.th["bg"]}"/>\n{body}\n</svg>\n')


def narrow() -> bool:
    """Drawing for the phone (W 440, `--mobile`): the same figures laid out in one column."""
    return W < 600


def wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for word in text.split():
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def level(p: int) -> int:
    return 3 if p >= 90 else 2 if p >= 75 else 1 if p >= 40 else 0


def word_level(p: int) -> int:
    return 3 if p >= 90 else 2 if p >= 75 else 1 if p >= 50 else 0


def fig_ident(d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("id_title", lang), tx("id_chain", lang))
    steps = d["ident"]["steps"]
    keys = ["id_s1", "id_s2", "id_s3", "id_s4"]
    top = max(steps)
    x0, full = 28, W - 56
    for i, (k, n) in enumerate(zip(keys, steps)):
        w = max(full * n / top, 150) if i < 3 else 150
        x = x0 + (full - w) / 2
        last = i == 3
        fill = th["brand"] if last else th["soft"]
        g.rect(x, y, w, 46, fill, rx=10, stroke=None if last else th["line"])
        g.text(x0 + full / 2, y + 30, f"{num(n, lang)}", 22, th["on"] if last else th["ink"], "middle", 700)
        g.text(x0 + full / 2, y + 66, tx(k, lang), 13, th["muted"], "middle")
        if last:
            g.text(x0 + full / 2, y + 84, tx("id_vs", lang, a=num(d["ident"]["seen"], lang),
                                             b=num(d["ident"]["others"], lang)), 12.5, th["gold"], "middle", 700)
        if not last:
            g.arrow(x0 + full / 2, y + 74, x0 + full / 2, y + 92, th["line"], 2)
        y += 100
    y += 6
    g.rect(28, y, W - 56, 50, th["soft"], rx=12, stroke=th["lv"][3], sw=2)
    g.text(W / 2, y + 31, tx("id_res", lang), 14, th["lv"][3], "middle", 700)
    return g.done(y + 74)


def fig_meet(d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("mt_title", lang), tx("mt_note", lang))
    m = d["meet"]
    cx = W / 2
    ty, cy, sy = y + 30, y + 150, y + 290
    biggest = max([n for _, n in m["teachers"]] + [n for _, n in m["students"]])

    def width(n: int) -> float:
        return 2 + 16 * (n / biggest) ** 0.5

    teachers = m["teachers"]
    for i, (name, n) in enumerate(teachers):
        x = cx + (i - (len(teachers) - 1) / 2) * 260
        g.path(f"M{x:.1f} {ty + 20} C{x:.1f} {(ty + cy) / 2} {cx:.1f} {(ty + cy) / 2} {cx:.1f} {cy - 22}",
               th["gold"], width(n), opacity=0.8)
        g.rect(x - 100, ty - 22, 200, 42, th["lv"][3], rx=10)
        g.text(x, ty + 5, short(name, 24), 16, th["on"], "middle", 700, arabic=True)
        g.text(x + 112, (ty + cy) / 2, f"{num(n, lang)} {tx('chains', lang)}", 13, th["gold"], "start", 700)
    g.text(28, ty + 5, tx("mt_teacher", lang), 12.5, th["muted"])
    studs = m["students"]
    step = (W - 80) / len(studs)
    for i, (name, n) in enumerate(studs):
        x = 40 + step * (i + 0.5)
        g.path(f"M{cx:.1f} {cy + 22} C{cx:.1f} {(cy + sy) / 2} {x:.1f} {(cy + sy) / 2} {x:.1f} {sy - 22}",
               th["gold"], width(n), opacity=0.8)
    for i, (name, n) in enumerate(studs):
        x = 40 + step * (i + 0.5)
        g.rect(x - step / 2 + 4, sy - 22, step - 8, 42, th["lv"][2], rx=10)
        g.text(x, sy + 4, short(name, int((step - 16) / 8.5)), 13, th["on"], "middle", 700, arabic=True)
        g.text(x, sy + 42, num(n, lang), 14, th["gold"], "middle", 700)
    g.text(28, sy + 70, tx("mt_students", lang), 12.5, th["muted"])
    g.rect(cx - 130, cy - 24, 260, 46, th["brand"], rx=12)
    g.text(cx, cy + 6, short(m["name"], 30), 17, th["on"], "middle", 700, arabic=True)
    return g.done(sy + 90)


RANK_NAMES = {
    1: {"ar": "الصحابة", "tr": "Sahâbe", "en": "Companions"},
    2: {"ar": "أوثق الناس، ثقة ثقة، ثقة حافظ", "tr": "En üst övgü: sika sika, sika hâfız",
        "en": "Highest praise: thiqa thiqa, thiqa hafiz"},
    3: {"ar": "ثقة، متقن، ثبت", "tr": "sika, mütkin, sebt", "en": "thiqa, mutqin, thabt"},
    4: {"ar": "صدوق، لا بأس به", "tr": "sadûk, lâ be'se bih", "en": "saduq, la ba's bihi"},
    5: {"ar": "صدوق يهم، سيئ الحفظ", "tr": "sadûk yehim, kötü hafızalı", "en": "saduq with lapses"},
    6: {"ar": "مقبول", "tr": "makbûl", "en": "maqbul"},
    7: {"ar": "مستور، مجهول الحال", "tr": "mestûr, meçhûlü'l-hâl", "en": "mastur, majhul al-hal"},
    8: {"ar": "ضعيف", "tr": "zayıf", "en": "da'if"},
    9: {"ar": "مجهول", "tr": "meçhul", "en": "majhul"},
    10: {"ar": "متروك، واهٍ", "tr": "metrûk, vâhî", "en": "matruk, wahi"},
    11: {"ar": "متهم بالكذب", "tr": "yalanla itham edilen", "en": "accused of lying"},
    12: {"ar": "كذاب، وضاع", "tr": "kezzâb, vazzâ'", "en": "liar, forger"},
}
RANKS = {1: (0.995, 0.99, 1.00), 2: (0.99, 0.98, 0.997), 3: (0.985, 0.97, 0.995), 4: (0.96, 0.93, 0.98),
         5: (0.92, 0.86, 0.96), 6: (0.85, 0.75, 0.92), 7: (0.75, 0.60, 0.88), 8: (0.60, 0.45, 0.75),
         9: (0.55, 0.30, 0.75), 10: (0.30, 0.15, 0.45), 11: (0.10, 0.03, 0.20), 12: (0.02, 0.00, 0.05)}


def axis(g: Svg, x0, x1, y, lang, ticks=(0, 25, 50, 75, 100)) -> None:
    th = g.th
    for t in ticks:
        x = x0 + (x1 - x0) * t / 100
        g.line(x, y, x, y + 5, th["muted"])
        g.text(x, y + 19, pc(t, lang), 11, th["muted"], "middle")


def fig_ranks(_d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("rk_title", lang), tx("rk_note", lang))
    x0, x1 = 330, W - 175
    for t in (0, 25, 50, 75, 100):
        x = x0 + (x1 - x0) * t / 100
        g.line(x, y - 4, x, y + 12 * 30, th["line"])
    g.text(W - 28, y - 8, "r (lo–hi)", 10.5, th["muted"], "end")
    for rank in range(1, 13):
        r, lo, hi = RANKS[rank]
        yy = y + (rank - 1) * 30 + 14
        col = th["lv"][level(int(r * 100 + 0.5))]
        g.text(28, yy + 5, f"{rank}", 12, th["muted"], weight=700)
        g.text(50, yy + 5, rank_name(rank, lang), 13)
        g.rect(x0 + (x1 - x0) * lo, yy - 4, (x1 - x0) * (hi - lo), 8, col, rx=4, opacity=0.35)
        g.circle(x0 + (x1 - x0) * r, yy, 6, col)
        g.text(W - 28, yy + 4, f"{r:g} ({lo:g}–{hi:g})", 11, col, "end", 700)
    axis(g, x0, x1, y + 12 * 30, lang)
    return g.done(y + 12 * 30 + 40)


def bands(g: Svg, x0, x1, y0, y1, horizontal: bool, lang: str, labels: bool = True) -> None:
    """The four words as soft bands (90, 75, 50) along an axis of 0–100%."""
    th = g.th
    for lo, hi, lv, key in ((90, 100, 3, "strong"), (75, 90, 2, "good"), (50, 75, 1, "weak"), (0, 50, 0, "vweak")):
        if horizontal:
            a, b = x0 + (x1 - x0) * lo / 100, x0 + (x1 - x0) * hi / 100
            g.rect(a, y0, b - a, y1 - y0, th["lv"][lv], opacity=0.08)
            g.text((a + b) / 2, y0 + 14, tx(key, lang), 11, th["lv"][lv], "middle", 700)
        else:
            a, b = y1 - (y1 - y0) * hi / 100, y1 - (y1 - y0) * lo / 100
            g.rect(x0, a, x1 - x0, b - a, th["lv"][lv], opacity=0.08)
            if labels:
                g.text(x0 + 8, b - 6, tx(key, lang), 11, th["lv"][lv], "start", 700)


def fig_serial(_d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("se_title", lang), tx("se_note", lang))
    x0, x1, y0, y1 = 70, W - 190, y + 4, y + 300
    bands(g, x0, x1, y0, y1, False, lang, labels=False)
    for t in (0, 25, 50, 75, 100):
        yy = y1 - (y1 - y0) * t / 100
        g.line(x0 - 4, yy, x0, yy, th["muted"])
        g.text(x0 - 8, yy + 4, pc(t, lang), 11, th["muted"], "end")
    g.line(x0, y1, x1, y1, th["muted"])
    g.line(x0, y0, x0, y1, th["muted"])
    ns = range(1, 11)
    for n in ns:
        x = x0 + (x1 - x0) * (n - 1) / 9
        g.text(x, y1 + 18, str(n), 11, th["muted"], "middle")
    g.text((x0 + x1) / 2, y1 + 38, tx("se_x", lang), 12, th["muted"], "middle")
    series = [("se_thiqa", lambda n: 0.985 ** n, th["lv"][3]), ("se_saduq", lambda n: 0.96 ** n, th["lv"][2]),
              ("se_yahim", lambda n: 0.92 ** n, th["gold"]), ("se_maqbul", lambda n: 0.85 ** n, th["lv"][1]),
              ("se_daif", lambda n: 0.60 * 0.985 ** (n - 1), th["lv"][0])]
    labels = []
    for key, f, col in series:
        pts = [(x0 + (x1 - x0) * (n - 1) / 9, y1 - (y1 - y0) * f(n)) for n in ns]
        g.path("M" + " L".join(f"{x:.1f} {yy:.1f}" for x, yy in pts), col, 2.5)
        for x, yy in pts:
            g.circle(x, yy, 3, col)
        labels.append([pts[-1][1], key, col, f(10)])
    labels.sort()
    last = -99
    for yy, key, col, v in labels:             # keep the names of the lines apart
        yy = max(yy, last + 17)
        last = yy
        g.text(x1 + 10, yy + 4, f"{tx(key, lang)} {pc(int(v * 100 + 0.5), lang)}", 12, col, weight=700)
    return g.done(y1 + 56)


def fig_roads(_d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("rd_title", lang), tx("rd_lost", lang))
    # left: a small tree with its numbers
    comp, ra, rb = 0.995, 0.96, 0.60
    total = comp * (1 - (1 - ra) * (1 - rb))
    cx = 175
    nodes = [(cx, y + 20, tx("prophet", lang), th["gold"], None), (cx, y + 100, tx("rd_comp", lang), th["lv"][3], comp),
             (cx - 85, y + 190, tx("rd_a", lang), th["lv"][3], ra), (cx + 85, y + 190, tx("rd_b", lang), th["lv"][1], rb)]
    for a, b in ((0, 1), (1, 2), (1, 3)):
        g.line(nodes[a][0], nodes[a][1] + 20, nodes[b][0], nodes[b][1] - 20, th["line"], 3)
    for x, yy, label, col, r in nodes:
        g.rect(x - 70, yy - 20, 140, 40, col, rx=10)
        g.text(x, yy + 1 if r else yy + 5, label, 13, th["on"], "middle", 700)
        if r is not None:
            g.text(x, yy + 15, f"r = {r:g}", 11, th["on"], "middle")
    fy = y + 250
    g.text(28, fy, tx("rd_formula", lang), 13, th["brand"], weight=700)
    g.text(28, fy + 22, f"R = {comp:g} · (1 − (1 − {ra:g}) · (1 − {rb:g}))", 13)
    g.text(28, fy + 44, f"   = {comp:g} · (1 − {1 - ra:.2f} · {1 - rb:.2f}) = {total:.3f}  →  "
                        f"{pc(int(total * 100 + 0.5), lang)}", 13, weight=700)
    # right: k independent roads of 60%
    x0, x1, y0, y1 = 420, W - 40, y + 30, y + 220
    g.text(x0, y + 10, tx("rd_k", lang), 13, weight=700)
    bands(g, x0, x1, y0, y1, False, lang, labels=False)
    g.line(x0, y1, x1, y1, th["muted"])
    g.line(x0, y0, x0, y1, th["muted"])
    for t in (0, 50, 100):
        yy = y1 - (y1 - y0) * t / 100
        g.text(x0 - 6, yy + 4, pc(t, lang), 10.5, th["muted"], "end")
    bw = (x1 - x0) / 5
    for k in range(1, 6):
        v = 1 - 0.4 ** k
        x = x0 + bw * (k - 1) + bw * 0.2
        hgt = (y1 - y0) * v
        g.rect(x, y1 - hgt, bw * 0.6, hgt, th["lv"][word_level(int(v * 100 + 0.5))], rx=4, opacity=0.85)
        g.text(x + bw * 0.3, y1 - hgt - 6, pc(int(v * 100 + 0.5), lang), 11.5, th["ink"], "middle", 700)
        g.text(x + bw * 0.3, y1 + 16, str(k), 11, th["muted"], "middle")
    g.text((x0 + x1) / 2, y1 + 34, tx("rd_kx", lang) + "  ·  R = 1 − 0.4ᵏ", 12, th["muted"], "middle")
    return g.done(fy + 66)


def fig_priors(d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("pr_title", lang), tx("pr_note", lang))
    x0, x1 = 300, W - 110
    lo_axis = 40
    rows = d["priors"]
    span = lambda v: x0 + (x1 - x0) * (v - lo_axis) / (100 - lo_axis)  # noqa: E731
    for t in (40, 60, 80, 100):
        g.line(span(t), y - 4, span(t), y + len(rows) * 28, th["line"])
    for i, p in enumerate(rows):
        yy = y + i * 28 + 14
        col = th["gold"] if p["shia"] else th["brand"]
        g.text(28, yy + 5, bk(p['book'], lang), 13)
        g.rect(span(p["low"]), yy - 4, span(p["high"]) - span(p["low"]), 8, col, rx=4, opacity=0.3)
        g.circle(span(p["r"]), yy, 6, col)
        g.text(x1 + 12, yy + 4, f"{pc(p['r'], lang)} · {num(p['links'], lang)}", 11, th["muted"])
    for t in (40, 60, 80, 100):
        g.text(span(t), y + len(rows) * 28 + 18, pc(t, lang), 11, th["muted"], "middle")
    g.text(x1 + 12, y - 8, tx("pr_links", lang), 10.5, th["muted"])
    return g.done(y + len(rows) * 28 + 40)


def book_label(n: dict, lang: str) -> str:
    title = bk(n['book'], lang)
    if len(title) > 22:
        title = " ".join(title.split()[:2])
    return f"{title} {n['number']}"


def fig_range(d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    h = d["weighed"][2]
    y = g.head(f"{tx('ra_title', lang)} — {bk(h['book'], lang)} {h['number']}", tx("ra_note", lang))
    x0, x1 = 300, W - 50
    sp = lambda v: x0 + (x1 - x0) * v / 100  # noqa: E731
    rows = [{"name": tx("ra_all", lang), "low": h["low"], "high": h["high"], "all": True}] + h["decisive"]
    bands(g, x0, x1, y - 6, y + len(rows) * 34 + 4, True, lang)
    g.line(sp(h["percent"]), y + 10, sp(h["percent"]), y + len(rows) * 34 + 4, th["ink"], 1.5, dash=True)
    for i, r in enumerate(rows):
        yy = y + 30 + i * 34
        col = th["lv"][word_level(h["percent"])]
        g.text(28, yy + 5, r["name"], 14 if not r.get("all") else 13, weight=700 if r.get("all") else 400,
               arabic=not r.get("all"))
        g.rect(sp(r["low"]), yy - 8, sp(r["high"]) - sp(r["low"]), 16, col, rx=5, opacity=0.9 if r.get("all") else 0.6)
        g.text(sp(r["low"]) - 6, yy + 4, pc(r["low"], lang), 11, th["muted"], "end")
        g.text(sp(r["high"]) + 6, yy + 4, pc(r["high"], lang), 11, th["muted"])
    axis(g, x0, x1, y + len(rows) * 34 + 8, lang)
    return g.done(y + len(rows) * 34 + 46)


def fig_scale(d: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    y = g.head(tx("sc_title", lang), tx("sc_note", lang))
    if narrow():
        return scale_narrow(g, d, y)
    x0, x1 = 230, W - 40
    sp = lambda v: x0 + (x1 - x0) * v / 100  # noqa: E731
    rows = d["weighed"]
    bands(g, x0, x1, y - 4, y + len(rows) * 46 + 14, True, lang)
    for i, h in enumerate(rows):
        yy = y + 40 + i * 46
        col = th["lv"][word_level(h["percent"])]
        g.text(28, yy - 2, f"{bk(h['book'], lang)} {h['number']}", 13, weight=700)
        g.text(28, yy + 15, f"{tx(KIND_WORD[h['word']], lang)} · {pc(h['percent'], lang)} "
                            f"({h['low']}–{h['high']})", 11.5, col, weight=700)
        g.rect(sp(h["low"]), yy - 3, sp(h["high"]) - sp(h["low"]), 8, col, rx=4, opacity=0.45)
        g.circle(sp(h["percent"]), yy + 1, 8, col, th["bg"])
    axis(g, x0, x1, y + len(rows) * 46 + 16, lang)
    return g.done(y + len(rows) * 46 + 54)


def fig_chain(h: dict, th: dict, lang: str) -> str:
    """One road: the chain down the left, and beside each narrator what reaches below him (R so far)."""
    g = Svg(th, lang)
    word = tx(KIND_WORD[h["word"]], lang)
    y = g.head(f"{bk(h['book'], lang)} {h['number']}: {word} {pc(h['percent'], lang)} ({h['low']}–{h['high']})",
               tx("ch_note", lang))
    nodes = {n["id"]: n for n in h["nodes"]}
    kids = {n["parent"]: n["id"] for n in h["nodes"]}
    chain, at = [], kids[-1]
    while at is not None:
        chain.append(nodes[at])
        at = kids.get(at)
    if narrow():
        return chain_narrow(Svg(th, lang), h, chain)
    bw, lh, cx = 250, 50, 28 + 125
    x0, x1 = 330, W - 70
    sp = lambda v: x0 + (x1 - x0) * v / 100  # noqa: E731
    top = y + 22
    bands(g, x0, x1, top - 18, top + len(chain) * lh - 10, True, lang)
    g.text(x0, top - 24, tx("ch_r", lang), 11, th["muted"])
    run = 1.0
    for i, n in enumerate(chain):
        yy = top + i * lh
        if i:
            g.line(cx, yy - lh + 34, cx, yy, th["line"], 2.5, dash=n.get("cut", False))
        if n["kind"] == "prophet":
            g.rect(cx - bw / 2, yy, bw, 34, th["gold"], rx=10)
            g.text(cx, yy + 22, tx("prophet", lang), 13, th["on"], "middle", 700)
        elif n["kind"] == "book":
            g.rect(cx - bw / 2, yy, bw, 34, th["book"], rx=10, stroke=th["line"])
            g.text(cx, yy + 22, book_label(n, lang), 12.5, th["ink"], "middle", 700)
        else:
            col = th["lv"][level(n["percent"])]
            if n["known"]:
                g.rect(cx - bw / 2, yy, bw, 34, col, rx=10)
                ink = th["on"]
            else:
                g.rect(cx - bw / 2, yy, bw, 34, th["bg"], rx=10, stroke=col, dash=True, sw=2)
                ink = col
            g.text(cx - bw / 2 + 10, yy + 22, pc(n["percent"], lang), 12, ink, "start", 700)
            g.text(cx + bw / 2 - 10, yy + 23, short(n["label"], 24), 14, ink, "end", 700, arabic=True)
            run *= n["r"]
        if n["kind"] != "prophet":
            p = int(run * 100 + 0.5)
            col = th["lv"][word_level(p)]
            g.rect(x0, yy + 9, sp(p) - x0, 16, col, rx=5, opacity=0.85)
            g.text(sp(p) + 6, yy + 22, pc(p, lang), 12, col, "start", 700)
    yy = top + len(chain) * lh
    axis(g, x0, x1, yy - 6, lang)
    notes = [tx("tr_unknown", lang)] if any(not n["known"] for n in chain if n["kind"] in ("narrator", "unread")) else []
    for i, s in enumerate(notes):
        g.text(28, yy + 34 + i * 18, s, 11.5, th["muted"])
    return g.done(yy + 34 + len(notes) * 18 + 4)


def scale_narrow(g: Svg, d: dict, y: float) -> str:
    th, lang = g.th, g.lang
    x0, x1 = 28, W - 28
    sp = lambda v: x0 + (x1 - x0) * v / 100  # noqa: E731
    rows = d["weighed"]
    bands(g, x0, x1, y - 4, y + len(rows) * 62 + 10, True, lang)
    for i, h in enumerate(rows):
        yy = y + 30 + i * 62
        col = th["lv"][word_level(h["percent"])]
        g.text(x0 + 4, yy, f"{bk(h['book'], lang)} {h['number']}", 12.5, weight=700)
        g.text(x0 + 4, yy + 16, f"{tx(KIND_WORD[h['word']], lang)} · {pc(h['percent'], lang)} ({h['low']}–{h['high']})",
               11.5, col, weight=700)
        g.rect(sp(h["low"]), yy + 26, sp(h["high"]) - sp(h["low"]), 7, col, rx=3.5, opacity=0.45)
        g.circle(sp(h["percent"]), yy + 29.5, 7, col, th["bg"])
    axis(g, x0, x1, y + len(rows) * 62 + 12, lang)
    return g.done(y + len(rows) * 62 + 50)


def chain_narrow(g: Svg, h: dict, chain: list) -> str:
    """One road on the phone: each narrator full width, under him what reaches below him (R so far)."""
    th, lang = g.th, g.lang
    y = g.head(f"{bk(h['book'], lang)} {h['number']}: {tx(KIND_WORD[h['word']], lang)} {pc(h['percent'], lang)} "
               f"({h['low']}–{h['high']})", tx("ch_r", lang))
    x0, x1, lh = 28, W - 28, 62
    run = 1.0
    for i, n in enumerate(chain):
        yy = y + i * lh
        if i:
            g.line(W / 2, yy - lh + 34, W / 2, yy, th["line"], 2.5)
        if n["kind"] == "prophet":
            g.rect(x0, yy, x1 - x0, 34, th["gold"], rx=10)
            g.text(W / 2, yy + 22, tx("prophet", lang), 13, th["on"], "middle", 700)
            continue
        if n["kind"] == "book":
            g.rect(x0, yy, x1 - x0, 34, th["book"], rx=10, stroke=th["line"])
            g.text(W / 2, yy + 22, book_label(n, lang), 12.5, th["ink"], "middle", 700)
        else:
            col = th["lv"][level(n["percent"])]
            if n["known"]:
                g.rect(x0, yy, x1 - x0, 34, col, rx=10)
                ink = th["on"]
            else:
                g.rect(x0, yy, x1 - x0, 34, th["bg"], rx=10, stroke=col, dash=True, sw=2)
                ink = col
            g.text(x0 + 10, yy + 22, pc(n["percent"], lang), 12, ink, "start", 700)
            g.text(x1 - 10, yy + 23, short(n["label"], 30), 14, ink, "end", 700, arabic=True)
            run *= n["r"]
        p = int(run * 100 + 0.5)
        col = th["lv"][word_level(p)]
        g.rect(x0, yy + 40, x1 - x0 - 48, 6, th["soft"], rx=3)
        g.rect(x0, yy + 40, (x1 - x0 - 48) * p / 100, 6, col, rx=3)
        g.text(x1, yy + 47, pc(p, lang), 11, col, "end", 700)
    yy = y + len(chain) * lh
    notes = [tx("tr_unknown", lang)] if any(not n["known"] for n in chain if n["kind"] in ("narrator", "unread")) else []
    out = 0
    for s in notes:
        for line in wrap(s, int((W - 56) / 6)):
            g.text(28, yy + 6 + out * 16, line, 11, th["muted"])
            out += 1
    return g.done(yy + 6 + out * 16 + 8)


def fig_tree(h: dict, th: dict, lang: str) -> str:
    if sum(1 for n in h["nodes"] if n["kind"] == "book") == 1:
        return fig_chain(h, th, lang)
    g = Svg(th, lang)
    word = tx(KIND_WORD[h["word"]], lang)
    y = g.head(f"{bk(h['book'], lang)} {h['number']}: {word} {pc(h['percent'], lang)} ({h['low']}–{h['high']})",
               f"{tx('tr_road', lang)}: " + " · ".join(pc(r, lang) for r in h["roads"]))
    nodes = {n["id"]: dict(n) for n in h["nodes"]}
    kids: dict = {}
    for n in h["nodes"]:
        kids.setdefault(n["parent"], []).append(n["id"])
    leaves = [n for n in h["nodes"] if not kids.get(n["id"])]
    lw = min(230, (W - 40) / max(len(leaves), 1))
    order = []

    def place(n: int, depth: int) -> float:
        nodes[n]["depth"] = depth
        if not kids.get(n):
            x = 20 + lw * (len(order) + 0.5)
            order.append(n)
            nodes[n]["x"] = x
            return x
        xs = [place(c, depth + 1) for c in kids[n]]
        nodes[n]["x"] = (xs[0] + xs[-1]) / 2
        return nodes[n]["x"]

    root = kids[-1][0]
    place(root, 0)
    # centre the whole tree
    used = lw * len(order)
    shift = (W - 40 - used) / 2
    for n in nodes.values():
        n["x"] += shift
    lh = 58
    top = y + 8
    for n in nodes.values():
        if n["parent"] in nodes:
            p = nodes[n["parent"]]
            y1, y2 = top + p["depth"] * lh + 36, top + n["depth"] * lh
            g.path(f"M{p['x']:.1f} {y1:.1f} C{p['x']:.1f} {(y1 + y2) / 2:.1f} {n['x']:.1f} {(y1 + y2) / 2:.1f} "
                   f"{n['x']:.1f} {y2:.1f}", th["line"], 2.5, dash=n.get("cut", False))
    bw = min(lw - 10, 200)
    for n in nodes.values():
        x, yy = n["x"] - bw / 2, top + n["depth"] * lh
        if n["kind"] == "prophet":
            g.rect(x, yy, bw, 36, th["gold"], rx=10)
            g.text(n["x"], yy + 23, tx("prophet", lang), 13, th["on"], "middle", 700)
        elif n["kind"] == "book":
            g.rect(x, yy, bw, 36, th["book"], rx=10, stroke=th["line"], dash=n.get("cut", False))
            g.text(n["x"], yy + 22, book_label(n, lang), 12, th["ink"], "middle", 700)
        else:
            col = th["lv"][level(n["percent"])]
            if n["known"]:
                g.rect(x, yy, bw, 36, col, rx=10)
                ink = th["on"]
            else:
                g.rect(x, yy, bw, 36, th["bg"], rx=10, stroke=col, dash=True, sw=2)
                ink = col
            g.text(n["x"] - bw / 2 + 10, yy + 23, pc(n["percent"], lang), 12, ink, "start", 700)
            g.text(n["x"] + bw / 2 - 10, yy + 24, short(n["label"], int((bw - 56) / 7.2)), 14, ink, "end", 700, arabic=True)
    depth = max(n["depth"] for n in nodes.values()) + 1
    yy = top + depth * lh + 6
    notes = []
    if any(not n["known"] and n["kind"] in ("narrator", "unread") for n in nodes.values()):
        notes.append(tx("tr_unknown", lang))
    if any(n.get("cut") for n in nodes.values()):
        notes.append(tx("tr_cut", lang))
    for i, s in enumerate(notes):
        g.text(28, yy + 14 + i * 18, s, 11.5, th["muted"])
    return g.done(yy + 14 + len(notes) * 18 + 6)


def fig_counted(c: dict, th: dict, lang: str) -> str:
    g = Svg(th, lang)
    kind = c["kind"]
    y = g.head(f"{tx(kind, lang)} — {bk(c['book'], lang)} {c['number']}", tx("tq_rule_" + kind, lang))
    depth = len(c["places"])
    rows: list[list[str]] = []
    for k in range(depth + 1):                 # the places counted, and the one below them (not counted)
        names: list[str] = []
        for p in c["paths"]:
            if len(p) > k and p[k] not in names:
                names.append(p[k])
        if k:                                  # under their teachers, so the lines do not cross
            first = {}
            for p in c["paths"]:
                if len(p) > k:
                    first.setdefault(p[k], rows[k - 1].index(p[k - 1]))
            seen_at = {nm: i for i, nm in enumerate(names)}
            names.sort(key=lambda nm: (first[nm], seen_at[nm]))
        rows.append(names)
    below = rows.pop() if len(rows) > depth else []
    fewest = min(len(r) for r in rows)
    lab = 0 if narrow() else 110
    x0, x1 = (20, W - 20) if narrow() else (28 + lab, W - 60)
    pos: dict = {}
    rh = 96 if narrow() else 86
    top = y + 50
    cx = (x0 + x1) / 2
    g.rect(cx - 70, y, 140, 34, th["gold"], rx=10)
    g.text(cx, y + 22, tx("prophet", lang), 13, th["on"], "middle", 700)
    for k, names in enumerate(rows):
        step = (x1 - x0) / len(names)
        for i, nm in enumerate(names):
            pos[(k, nm)] = (x0 + step * (i + 0.5), top + k * rh)
    # the lines: each chain, place by place, as thick as the chains that share it
    edges: dict = {}
    for p in c["paths"]:
        prev = None
        for k in range(depth):
            key = (prev, (k, p[k]))
            edges[key] = edges.get(key, 0) + 1
            prev = (k, p[k])
    if below:
        bstep = (x1 - x0) / len(below)
        for p in c["paths"]:
            if len(p) > depth:
                xa, ya = pos[(depth - 1, p[depth - 1])]
                xb, yb = x0 + bstep * (below.index(p[depth]) + 0.5), top + depth * rh - 10
                g.path(f"M{xa:.1f} {ya + 36:.1f} C{xa:.1f} {(ya + 36 + yb) / 2:.1f} {xb:.1f} {(ya + 36 + yb) / 2:.1f} "
                       f"{xb:.1f} {yb:.1f}", th["line"], 1.5, dash=True)
    for (a, b), n in edges.items():
        x2, y2 = pos[b]
        if a is None:
            x1_, y1_ = cx, y + 34
        else:
            x1_, y1_ = pos[a]
            y1_ += 36
        g.path(f"M{x1_:.1f} {y1_:.1f} C{x1_:.1f} {(y1_ + y2) / 2:.1f} {x2:.1f} {(y1_ + y2) / 2:.1f} {x2:.1f} {y2:.1f}",
               th["gold"], 1.5 + 1.5 * min(n, 6), opacity=0.7)
    for k, names in enumerate(rows):
        yy = top + k * rh
        alone = len(names) == fewest
        band = th["lv"][word_level(100 if len(names) > 2 else 80 if len(names) == 2 else 60)]
        if narrow():
            g.rect(12, yy - 26, W - 24, 70, band, rx=10, opacity=0.10 if alone else 0.04)
            g.text(20, yy - 9, f"{tx('tq_place', lang, n=k + 1)} · × {len(names)}", 11.5, th["muted"], weight=700)
        else:
            g.rect(20, yy - 6, W - 40, 48, band, rx=10, opacity=0.10 if alone else 0.04)
            g.text(28, yy + 16, tx("tq_place", lang, n=k + 1), 12, th["muted"])
            g.text(28, yy + 33, f"× {len(names)}", 14, th["ink"], weight=700)
        step = (x1 - x0) / len(names)
        bw = min(step - (6 if narrow() else 10), 210)
        for nm in names:
            x, _ = pos[(k, nm)]
            g.rect(x - bw / 2, yy, bw, 36, th["brand"], rx=10)
            g.text(x, yy + 23, short(nm, int((bw - 12) / 7.5)), 13.5, th["on"], "middle", 700, arabic=True)
    yy = top + depth * rh
    if below:
        step = (x1 - x0) / len(below)
        bw = min(step - 8, 170)
        for i, nm in enumerate(below):
            x = x0 + step * (i + 0.5)
            g.rect(x - bw / 2, yy - 10, bw, 30, th["bg"], rx=9, stroke=th["line"], dash=True)
            g.text(x, yy + 10, short(nm, int((bw - 10) / 7)), 12, th["muted"], "middle", 400, arabic=True)
        if not narrow():
            g.text(28, yy + 10, tx("tq_below", lang), 11, th["muted"])
        yy += 46
    g.text(W / 2, yy + 4, tx("tq_fewest", lang, n=fewest, k=tx(kind, lang)), 15, th["brand"], "middle", 700)
    g.text(W / 2, yy + 24, f"{num(c['chains'], lang)} {tx('chains', lang)}", 12, th["muted"], "middle")
    return g.done(yy + 44)


FIGURES = {
    "ident": fig_ident, "meet": fig_meet, "ranks": fig_ranks, "serial": fig_serial, "roads": fig_roads,
    "priors": fig_priors, "range": fig_range, "scale": fig_scale,
    "tree_strong": lambda d, th, l: fig_tree(d["weighed"][0], th, l),
    "tree_good": lambda d, th, l: fig_tree(d["weighed"][1], th, l),
    "tree_weak": lambda d, th, l: fig_tree(d["weighed"][2], th, l),
    "tree_very_weak": lambda d, th, l: fig_tree(d["weighed"][3], th, l),
    "gharib": lambda d, th, l: fig_counted(d["counted"][0], th, l),
    "aziz": lambda d, th, l: fig_counted(d["counted"][1], th, l),
    "mashhur": lambda d, th, l: fig_counted(d["counted"][2], th, l),
}


def render() -> dict[str, str]:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    out = {}
    for theme, th in THEMES.items():
        for lang in LANGS:
            for fid, f in FIGURES.items():
                out[f"{theme}/{lang}/{fid}.svg"] = f(d, th, lang)
    return out


def render_simple() -> dict[str, str]:
    """The pictures of Basitçe, one for every term (tools/learn_simple.py, 0.8.50): the desktops and the phone, not
    isnady.net, which has no glossary."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import learn_simple

    return learn_simple.render(LANGS)


SITE_JSON = ROOT / "web" / "public_html" / "app" / "learn_weighing.json"


def site_json() -> str:
    """The article and the titles of its figures for isnady.net's /learn page (app/learn.php), from articles.json."""
    d = json.loads((FIG.parent / "articles.json").read_text(encoding="utf-8"))
    art = {k: v for k, v in next(a for a in d["articles"] if a["id"] == "weighing").items() if k != "simple"}
    return json.dumps({"about": "Written by tools/build_learn_figures.py from assets/learn/articles.json.",
                       "article": art, "figures": d["figures"], "labels": {k: d["labels"][k] for k in ("sources",)}},
                      ensure_ascii=False, indent=1) + "\n"


MOBILE = ("scale", "tree_strong", "tree_good", "tree_weak", "tree_very_weak", "gharib", "aziz", "mashhur")


def render_mobile() -> dict[str, str]:
    """The phone's figures (isnady-mobile, the plain Learn: ⛔ desktop in full, the phone simple): the four words, the
    four trees and the three counts, 440 wide."""
    global W
    d = json.loads(DATA.read_text(encoding="utf-8"))
    wide, W = W, 440
    try:
        return {f"{theme}/{lang}/{fid}.svg": FIGURES[fid](d, th, lang)
                for theme, th in THEMES.items() for lang in LANGS for fid in MOBILE} | render_simple()
    finally:
        W = wide


def main() -> int:
    args = sys.argv[1:]
    if "--mobile" in args:                   # python tools/build_learn_figures.py --mobile ../isnady-mobile [--check]
        base = Path(args[args.index("--mobile") + 1]) / "ui" / "img" / "learn"
        bad = 0
        for rel, text in render_mobile().items():
            p = base / rel
            if "--check" in args:
                bad += not p.exists() or p.read_text(encoding="utf-8") != text
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8", newline="\n")
        print(f"{bad} phone figures not in step" if bad else f"the phone figures: {base}")
        return 1 if bad else 0
    if "--data" in args:
        db = args[args.index("--data") + 1]
        FIG.mkdir(parents=True, exist_ok=True)
        DATA.write_text(json.dumps(collect(db), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {DATA.relative_to(ROOT)}")
    files = render()
    simple = render_simple()
    bad = 0
    for base in OUTS:
        if base != FIG and not base.parent.parent.exists():
            continue
        for rel, text in (files | simple).items():          # the site shows the terms' pictures too (0.0.65)
            p = base / rel
            if "--check" in args:
                if not p.exists() or p.read_text(encoding="utf-8") != text:
                    print(f"not in step: {p}")
                    bad += 1
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8", newline="\n")
    if "--check" in args:
        if not SITE_JSON.exists() or SITE_JSON.read_text(encoding="utf-8") != site_json():
            print(f"not in step: {SITE_JSON}")
            bad += 1
    else:
        SITE_JSON.write_text(site_json(), encoding="utf-8", newline="\n")
    if "--check" in args:
        print("the figures are in step" if not bad else f"{bad} figures not in step: python tools/build_learn_figures.py")
        return 1 if bad else 0
    print(f"wrote {len(files)} figures and {len(simple)} simple pictures to " + ", ".join(str(b.relative_to(ROOT.parent)) for b in OUTS
                                                         if b == FIG or b.parent.parent.exists()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
