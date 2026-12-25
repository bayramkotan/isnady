"""Learn → Basitçe (isnady 0.8.50): the small pictures beside the plain words of every term of the glossary, for a
reader who knows nothing of the sciences of hadith (Bayram, 2026-12-23: "Normal hadis ilmini hiç bilmeyene daha basit
anlatma yolu!! … basitleştirilmiş anlatım diye vermemiz lazım her başlığa", "çok hoş grafiklerle (isnady.net'teki
learn'deki gibi) süsle").

The palette and type of the other learn figures (build_learn_figures.py), 560 × 210, light and dark, in Arabic (drawn
mirrored: it reads from the right), Turkish and English; the other languages take the English ones. Written by
build_learn_figures.py into assets/learn/figures/<theme>/<lang>/simple/<term>.svg, isnady-rs's ui/img/learn and, with
--mobile, the phone's.
"""

import json
import math
from pathlib import Path

RTL = ("ar", "fa", "ur")  # read from the right: the pictures are laid out mirrored
# the words of the other languages of Learn (0.8.52): {"simple": {lang: {Turkish: word}}, "rank": …, "rank_fmt": …}
I18N = json.loads((Path(__file__).resolve().parent / "learn_i18n.json").read_text(encoding="utf-8"))

# the words in the pictures, Turkish → (English, Arabic)
L = {
    "Sahih": ("Sahih", "صحيح"),
    "Hasen": ("Hasan", "حسن"),
    "Zayıf": ("Weak", "ضعيف"),
    "Mevzû": ("Fabricated", "موضوع"),
    "en sağlam": ("soundest", "أصحّ"),
    "uydurma": ("fabricated", "مكذوب"),
    "Bütün şartlar tam": ("Every condition is met", "اجتمعت الشروط كلها"),
    "Biri hafızada biraz zayıf": ("One narrator's memory a little weaker", "أحد الرواة أخفّ ضبطًا"),
    "Bir şart eksik": ("A condition is missing", "فُقد شرط"),
    "Peygamber'e ﷺ yalan yere mal edilmiş": ("Falsely put in the Prophet's ﷺ mouth", "نُسب إلى النبي ﷺ كذبًا"),
    "Peygamber ﷺ": ("The Prophet ﷺ", "النبي ﷺ"),
    "aynı sözü söylüyor": ("says the same words", "يروي اللفظ نفسه"),
    "başka türlü söylüyor": ("says it differently", "يرويه مخالفًا"),
    "güvenilir biri": ("a reliable one", "ثقة"),
    "zayıf biri": ("a weak one", "ضعيف"),
    "Yazar": ("Author", "المصنّف"),
    "Râvi": ("Narrator", "راوٍ"),
    "Dışarıdan sağlam; yakından bakınca gizli bir çatlak": (
        "Sound outside; a hidden crack up close",
        "سليم في الظاهر، وفيه شقّ خفيّ عند التدقيق",
    ),
    "çok sayıda yol": ("very many routes", "طرق كثيرة جدًّا"),
    "mütevâtir kadar çok değil": ("not as many as mutawatir", "دون التواتر"),
    "her yerde en az üç": ("at least three everywhere", "ثلاثة فأكثر في كل طبقة"),
    "her yerde en az iki": ("at least two everywhere", "اثنان فأكثر في كل طبقة"),
    "tek kişi": ("one person", "راوٍ واحد"),
    "bir yerde tek kişi": ("one person at some point", "راوٍ واحد في موضع"),
    "Sahâbî": ("Companion", "صحابي"),
    "Tâbiî": ("Successor", "تابعي"),
    "Sonrakiler": ("Later", "من بعدهم"),
    "söz": ("words", "قول"),
    "söz burada": ("said here", "القول هنا"),
    "merfû": ("marfu'", "مرفوع"),
    "mevkûf": ("mawquf", "موقوف"),
    "maktû": ("maqtu'", "مقطوع"),
    "Her halka bir öncekinden duymuş; boşluk yok": (
        "Each link heard from the one before; no gap",
        "كل راوٍ سمع ممن قبله، لا سقط",
    ),
    "?": ("?", "؟"),
    "düşmüş": ("dropped", "سقط"),
    "Sahâbînin adı söylenmemiş": ("The Companion is not named", "لم يُذكر الصحابي"),
    "Ortada bir halka eksik": ("A link missing in the middle", "سقط راوٍ في الوسط"),
    "Art arda iki halka eksik": ("Two links missing in a row", "سقط راويان متواليان"),
    "Yazar kendi tarafındaki ismi atlamış": ("The author left out the name at his end", "حذف المصنّف من أول السند"),
    "…den": ("from…", "عن…"),
    '"Duydum" demiyor, "…den" diyor: arada biri olabilir': (
        'Says "from", not "I heard": someone may be missing',
        "قال «عن» ولم يقل «سمعت»: قد يكون بينهما أحد",
    ),
    "Buhârî": ("al-Bukhari", "البخاري"),
    "Humeydî": ("al-Humaydi", "الحميدي"),
    "Süfyân": ("Sufyan", "سفيان"),
    "Yahyâ": ("Yahya", "يحيى"),
    "Ömer": ("'Umar", "عمر"),
    "SENED: kim kimden duydu": ("SANAD: who heard from whom", "السند: من سمع ممن"),
    "Buhârî ← Humeydî ← Süfyân": ("al-Bukhari ← al-Humaydi ← Sufyan", "البخاري عن الحميدي عن سفيان"),
    "← … ← Hz. Ömer": ("← … ← 'Umar", "… عن عمر"),
    "METİN: söylenen söz": ("MATN: the words said", "المتن: القول نفسه"),
    '"Ameller niyetlere': ('"Deeds are only', "«إنما الأعمال"),
    'göredir."': ('by intentions."', "بالنيات»"),
    "Önce isimler, sonra söz": ("First the names, then the words", "الأسماء أولًا، ثم القول"),
    "üç ayrı yol": ("three separate routes", "ثلاثة طرق"),
    "aynı hoca": ("the same teacher", "الشيخ نفسه"),
    "A kişisi": ("Person A", "الراوي أ"),
    "B kişisi": ("Person B", "الراوي ب"),
    "Aynı hocadan iki kişi aynı sözü aktarıyor": (
        "Two people pass on the same words from the same teacher",
        "اثنان يرويان القول نفسه عن الشيخ نفسه",
    ),
    "1. sahâbî": ("Companion 1", "صحابي ١"),
    "2. sahâbî": ("Companion 2", "صحابي ٢"),
    "aynı anlam": ("same meaning", "المعنى نفسه"),
    "Aynı anlam iki ayrı sahâbîden geliyor": ("The same meaning comes from two Companions", "المعنى نفسه عن صحابيين"),
    "bu kişi": ("this narrator", "هذا الراوي"),
    "Başkası da aynı şeyi söylemiş mi?": ("Did anyone else say the same?", "هل رواه غيره؟"),
    "aynı hadis": ("the same hadith", "الحديث نفسه"),
    "ortak halka": ("common link", "المدار"),
    "farklı yollar": ("different routes", "طرق مختلفة"),
    "âlî: az halka": ("'ali: few links", "عالٍ: رجال قليلون"),
    "nâzil: çok halka": ("nazil: many links", "نازل: رجال كثيرون"),
    "Hoca": ("Teacher", "الشيخ"),
    "Talebe": ("Student", "الطالب"),
    "Dinledi": ("Heard him", "سمع منه"),
    "onay": ("approval", "إقرار"),
    "Okudu, hoca onayladı": ("Read to him, the teacher approved", "قرأ عليه فأقرّه"),
    "İzin verdi": ("Gave permission", "أجازه"),
    "Kitabını verdi": ("Handed over his book", "ناوله كتابه"),
    "Yazıp gönderdi": ("Wrote and sent it", "كتب إليه"),
    "Yazısını buldu": ("Found his writing", "وجد خطّه"),
    '"bize anlattı"': ('"he told us"', "«حدّثنا»"),
    "bizzat duyduğunu söylüyor": ("says he heard it himself", "يصرّح بالسماع"),
    '"bize haber verdi"': ('"he informed us"', "«أخبرنا»"),
    '"…den"': ('"from…"', "«عن…»"),
    "nasıl duyduğunu söylemiyor": ("does not say how he got it", "لا يبيّن كيف أخذه"),
    "Medine": ("Medina", "المدينة"),
    "Şam": ("Damascus", "الشام"),
    "bir ay yol": ("a month's journey", "مسيرة شهر"),
    "Tek bir hadisi doğru kişiden duymak için": ("To hear one hadith from the right man", "لسماع حديث واحد من صاحبه"),
    "dürüst mü?": ("honest?", "عدل؟"),
    "hafızası güçlü mü?": ("sound memory?", "ضابط؟"),
    "Her aktaran iki soruyla tartılır": ("Each narrator is weighed by two questions", "يوزن كل راوٍ بسؤالين"),
    "Dürüstlük": ("Honesty", "العدالة"),
    "yalan söylemez": ("does not lie", "لا يكذب"),
    "Hafıza": ("Memory", "الضبط"),
    "duyduğunu aynen tutar": ("keeps what he heard exactly", "يحفظ ما سمع كما سمع"),
    "+": ("+", "+"),
    "Güvenilir olmak için ikisi birden gerekir": ("Both are needed to be reliable", "لا يكون ثقة إلا بهما معًا"),
    "en güvenilir": ("most reliable", "أوثق"),
    "yalancı": ("liar", "كذّاب"),
    "İbn Hacer'in on iki basamağı": ("Ibn Hajar's twelve ranks", "مراتب ابن حجر الاثنتا عشرة"),
    "hafızası karıştı": ("memory failed", "اختلط"),
    "önce dinleyenler: kabul": ("heard before: accepted", "من سمع قبل: مقبول"),
    "sonra dinleyenler: şüpheli": ("heard after: doubtful", "من سمع بعد: فيه نظر"),
    "gençlik": ("youth", "الشباب"),
    "yaşlılık": ("old age", "الكبر"),
    "sert": ("strict", "متشدّد"),
    "dengeli": ("balanced", "معتدل"),
    "yumuşak": ("lenient", "متساهل"),
    "Yahyâ b. Maîn": ("Yahya b. Ma'in", "يحيى بن معين"),
    "Ahmed, Buhârî": ("Ahmad, al-Bukhari", "أحمد، البخاري"),
    "Tirmizî, Hâkim": ("al-Tirmidhi, al-Hakim", "الترمذي، الحاكم"),
    "Notu kim verdi?": ("Who gave the verdict?", "من الناقد؟"),
    "Sahâbîler": ("Companions", "الصحابة"),
    "Tâbiîler": ("Successors", "التابعون"),
    "Etbâu't-tâbiîn": ("Their followers", "أتباع التابعين"),
    "Ebû Muhammed": ("Abu Muhammad", "أبو محمد"),
    "künye": ("kunya", "الكنية"),
    "Süleyman": ("Sulayman", "سليمان"),
    "isim": ("ism", "الاسم"),
    "b. Mihrân": ("b. Mihran", "بن مهران"),
    "neseb": ("nasab", "النسب"),
    "mevlâ Benî Kâhil": ("mawla Bani Kahil", "مولى بني كاهل"),
    "velâ": ("wala'", "الولاء"),
    "el-Kûfî": ("al-Kufi", "الكوفي"),
    "nisbe": ("nisba", "النسبة"),
    "el-A'meş": ("al-A'mash", "الأعمش"),
    "lakap": ("laqab", "اللقب"),
    "Bir âlimin tam adı, parça parça: el-A'meş": (
        "A scholar's full name, piece by piece: al-A'mash",
        "اسم عالم كاملًا، جزءًا جزءًا: الأعمش",
    ),
    "Muvessak": ("Muwaththaq", "موثّق"),
    "İmâmî âlimlerin dört derecesi": ("The four grades of the Imami scholars", "الأقسام الأربعة عند الإمامية"),
    "1. bölüm · Temizlik": ("Chapter 1 · Purity", "الكتاب ١ · الطهارة"),
    "2. bölüm · Namaz": ("Chapter 2 · Prayer", "الكتاب ٢ · الصلاة"),
    "3. bölüm · Oruç": ("Chapter 3 · Fasting", "الكتاب ٣ · الصيام"),
    "4. bölüm · Zekât": ("Chapter 4 · Zakat", "الكتاب ٤ · الزكاة"),
    "5. bölüm · Alışveriş": ("Chapter 5 · Trade", "الكتاب ٥ · البيوع"),
    "konu konu": ("topic by topic", "على الأبواب"),
    "Nâfi'": ("Nafi'", "نافع"),
    "güvenilir": ("reliable", "ثقة"),
    "3. nesil": ("generation 3", "الطبقة ٣"),
    "ö. 117": ("d. 117", "ت ١١٧"),
    "5. nesil": ("generation 5", "الطبقة ٥"),
    "ö. 147": ("d. 147", "ت ١٤٧"),
    "…": ("…", "…"),
    "8.800'den fazla kişi, tek tek": ("More than 8,800 people, one by one", "أكثر من ٨٨٠٠ راوٍ، واحدًا واحدًا"),
    "Aynı hadise aynı notu veriyorlar mı?": (
        "Do they give the same hadith the same grade?",
        "هل يحكمون على الحديث نفسه بالحكم نفسه؟",
    ),
    "%0": ("0%", "٠٪"),
    "%25": ("25%", "٢٥٪"),
    "%50": ("50%", "٥٠٪"),
    "%75": ("75%", "٧٥٪"),
    "%100": ("100%", "١٠٠٪"),
    "%74": ("74%", "٧٤٪"),
    "%65": ("65%", "٦٥٪"),
    "%82": ("82%", "٨٢٪"),
    "Gerçek değer büyük ihtimalle bu aralıkta": (
        "The true value most likely lies in this range",
        "القيمة الحقيقية في هذا المجال على الأرجح",
    ),
    "hesap": ("model", "الحساب"),
    "en olası": ("most likely", "الأرجح"),
    "Notları birleştirir, her âlimin eğilimini de öğrenir": (
        "Combines the grades and learns each grader's leaning",
        "يجمع الأحكام ويتعلّم ميل كل ناقد",
    ),
    # books
    "Müslim": ("Muslim", "مسلم"),
    "Tirmizî": ("Tirmidhi", "الترمذي"),
    "Nesâî": ("Nasa'i", "النسائي"),
    "Ahmed": ("Ahmad", "أحمد"),
    "Ebû Dâvûd": ("Abu Dawud", "أبو داود"),
    "İbn Mâce": ("Ibn Majah", "ابن ماجه"),
    "Muvatta'": ("Muwatta'", "الموطأ"),
    "Sünen": ("Sunan", "السنن"),
    "Takrîb": ("Taqrib", "التقريب"),
}
# the twelve ranks, as the figure names them
RANK = {
    "tr": [
        "sahâbî",
        "çok güvenilir",
        "güvenilir",
        "doğru sözlü",
        "arada hata yapan doğru sözlü",
        "desteklenirse kabul",
        "durumu bilinmiyor",
        "zayıf",
        "tanınmayan",
        "bırakılmış",
        "yalanla suçlanmış",
        "yalancı",
    ],
    "en": [
        "Companion",
        "highly reliable",
        "reliable",
        "truthful",
        "truthful, makes mistakes",
        "accepted if supported",
        "standing unknown",
        "weak",
        "unknown",
        "abandoned",
        "accused of lying",
        "liar",
    ],
    "ar": [
        "صحابي",
        "ثقة ثقة",
        "ثقة",
        "صدوق",
        "صدوق يهم",
        "مقبول",
        "مستور",
        "ضعيف",
        "مجهول",
        "متروك",
        "متهم بالكذب",
        "كذّاب",
    ],
}
RANK_FMT = {"tr": "{n}. basamak: {x}", "en": "Rank {n}: {x}", "ar": "المرتبة {n}: {x}"}


T = {
    "light": {
        "bg": "#FBFAF6",
        "ink": "#17231F",
        "muted": "#5E6B66",
        "line": "#DCD6C8",
        "soft": "#EFEBE1",
        "brand": "#0D5C50",
        "gold": "#B7862A",
        "book": "#E9EEEB",
        "on": "#FFFFFF",
        "lv": {3: "#2E7D4F", 2: "#1D4777", 1: "#B4552D", 0: "#A33A3A"},
    },
    "dark": {
        "bg": "#16201D",
        "ink": "#E6EEEA",
        "muted": "#9AA8A2",
        "line": "#34433E",
        "soft": "#1F2B27",
        "brand": "#5CC4AC",
        "gold": "#D6B25E",
        "book": "#25322E",
        "on": "#0E1715",
        "lv": {3: "#6FC08F", 2: "#7FAEE0", 1: "#E08A64", 0: "#E07A7A"},
    },
}
W, H = 560, 210
FONT = "Public Sans"  # as the other learn figures: the phone maps it to its own type (img/learn)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class S:
    def __init__(self, theme, lang="tr"):
        self.c = T[theme]
        self.lang = lang
        self.mx = lang in RTL  # Arabic, Persian and Urdu read from the right: the pictures are laid out mirrored
        self.o = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            f'<rect width="{W}" height="{H}" rx="14" fill="{self.c["bg"]}"/>',
        ]

    def X(self, x):
        return W - x if self.mx else x

    def add(self, s):
        self.o.append(s)

    def raw(self, s):
        """Drawn as written, mirrored as a whole when the picture is (Arabic)."""
        self.add(f'<g transform="translate({W} 0) scale(-1 1)">{s}</g>' if self.mx else s)

    def rect(self, x, y, w, h, fill, rx=10, stroke=None, dash=None, sw=1.5, op=None):
        if self.mx:
            x = W - x - w
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        a += f' stroke-dasharray="{dash}"' if dash else ""
        a += f' opacity="{op}"' if op is not None else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{a}/>')

    def tr(self, s):
        if self.lang == "tr" or s not in L:
            return s
        if self.lang in ("en", "ar"):
            return L[s][0 if self.lang == "en" else 1]
        return I18N["simple"].get(self.lang, {}).get(s) or L[s][0]

    def text(self, x, y, s, size=13, fill=None, weight=400, anchor="middle", italic=False, family=FONT, op=None):
        s = self.tr(s)
        if self.lang in RTL and family == FONT:
            family = "Noto Naskh Arabic"
            size = size * 1.08
        elif self.lang == "bn" and family == FONT:
            family = "Noto Sans Bengali"
        if self.mx:
            x = W - x
            anchor = {"start": "end", "end": "start"}.get(anchor, anchor)
        st = ' font-style="italic"' if italic else ""
        st += f' opacity="{op}"' if op is not None else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill or self.c["ink"]}" text-anchor="{anchor}"{st}>{esc(s)}</text>'
        )

    def line(self, x1, y1, x2, y2, col, w=2, dash=None, op=None):
        x1, x2 = self.X(x1), self.X(x2)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        d += f' stroke-opacity="{op}"' if op is not None else ""
        self.add(
            f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{col}" stroke-width="{w}" '
            f'stroke-linecap="round" fill="none"{d}/>'
        )

    def curve(self, x1, y1, x2, y2, col, w=2, dash=None, op=0.8):
        x1, x2 = self.X(x1), self.X(x2)
        my = (y1 + y2) / 2
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<path d="M{x1:.1f} {y1:.1f} C{x1:.1f} {my:.1f} {x2:.1f} {my:.1f} {x2:.1f} {y2:.1f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round" fill="none" stroke-opacity="{op}"{d}/>'
        )

    def circle(self, x, y, r, fill, stroke=None, sw=1.5, dash=None, op=None):
        x = self.X(x)
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        a += f' stroke-dasharray="{dash}"' if dash else ""
        a += f' opacity="{op}"' if op is not None else ""
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{a}/>')

    def arrow(self, x1, y1, x2, y2, col, w=2, dash=None):
        self.line(x1, y1, x2, y2, col, w, dash)
        x1, x2 = self.X(x1), self.X(x2)
        a = math.atan2(y2 - y1, x2 - x1)
        s = 8
        p = [
            (x2, y2),
            (x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45)),
            (x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45)),
        ]
        self.add('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in p) + f' Z" fill="{col}"/>')

    def person(self, x, y, col, r=15, label=None, faint=False, dash=None, lsize=11.5):
        """A narrator: a round head on shoulders, the name under it."""
        op = 0.35 if faint else None
        if dash:
            self.circle(x, y - 4, r + 6, "none", self.c["lv"][0], 1.6, dash)
        self.circle(x, y - 9, r * 0.42, col, op=op)
        bx = self.X(x)
        self.add(
            f'<path d="M{bx - r * 0.78:.1f} {y + r * 0.62:.1f} Q{bx - r * 0.78:.1f} {y - 1:.1f} {bx:.1f} {y - 1:.1f} '
            f'Q{bx + r * 0.78:.1f} {y - 1:.1f} {bx + r * 0.78:.1f} {y + r * 0.62:.1f} Z" fill="{col}"'
            + (f' opacity="{op}"' if op else "")
            + "/>"
        )
        if label:
            self.text(x, y + r + 14, label, lsize, self.c["muted"] if faint else self.c["ink"], 600)

    def prophet(self, x, y, w=116):
        self.rect(x - w / 2, y - 17, w, 34, self.c["gold"])
        self.text(x, y + 5, "Peygamber ﷺ", 13, self.c["on"], 700)

    def book(self, x, y, w, h, col, label=None, tilt=0, lcol=None):
        if self.mx:  # drawn at its mirrored place, its own parts not mirrored again
            self.mx = False
            try:
                return self.book(W - x - w, y, w, h, col, label, tilt, lcol)
            finally:
                self.mx = True
        self.add(f'<g transform="rotate({tilt} {x + w / 2:.1f} {y + h:.1f})">')
        self.rect(x, y, w, h, col, 3)
        self.rect(x + 3, y + 8, w - 6, 2.2, self.c["bg"], 1, op=0.55)
        self.rect(x + 3, y + h - 12, w - 6, 2.2, self.c["bg"], 1, op=0.55)
        if label:
            label = self.tr(label)
            self.add(
                f'<text x="{x + w / 2 + 4:.1f}" y="{y + h / 2:.1f}" font-family="{FONT}" font-size="10.5" '
                f'font-weight="700" fill="{lcol or self.c["on"]}" text-anchor="middle" '
                f'transform="rotate(-90 {x + w / 2:.1f} {y + h / 2:.1f})">{esc(label)}</text>'
            )
        self.add("</g>")

    def caption(self, s):
        self.text(W / 2, H - 14, s, 12.5, self.c["muted"], 500)

    def done(self):
        return "\n".join(self.o + ["</svg>"])


GRADES = [("Sahih", 3), ("Hasen", 2), ("Zayıf", 1), ("Mevzû", 0)]


def f_grade(s, at):
    c = s.c
    x0, y0, w, gap = 40, 84, 112, 8
    for i, (name, lv) in enumerate(GRADES):
        x = x0 + i * (w + gap)
        on = i == at
        s.rect(x, y0, w, 52, c["lv"][lv] if on else c["soft"], 12, None if on else c["line"])
        s.text(x + w / 2, y0 + 32, name, 16 if on else 14, c["on"] if on else c["muted"], 700 if on else 500)
    s.text(x0, 62, "en sağlam", 11.5, c["muted"], 500, "start")
    s.text(x0 + 4 * w + 3 * gap, 62, "uydurma", 11.5, c["muted"], 500, "end")
    s.arrow(x0 + 70, 58, x0 + 4 * w + 3 * gap - 60, 58, c["line"], 1.6)
    x = s.X(x0 + at * (w + gap) + w / 2)
    s.add(
        f'<path d="M{x - 9:.1f} {y0 + 66} L{x + 9:.1f} {y0 + 66} L{x:.1f} {y0 + 56} Z" '
        f'fill="{c["lv"][GRADES[at][1]]}"/>'
    )
    s.caption(
        ["Bütün şartlar tam", "Biri hafızada biraz zayıf", "Bir şart eksik", "Peygamber'e ﷺ yalan yere mal edilmiş"][at]
    )


def f_odd(s, weak):
    c = s.c
    s.prophet(80, 105)
    ys = [45, 75, 105, 135, 165]
    for i, y in enumerate(ys):
        odd = i == 4
        col = (c["lv"][0] if weak else c["lv"][1]) if odd else c["lv"][3]
        s.curve(138, 105, 250, y, col if odd else c["line"], 2)
        s.person(268, y + 6, col, 12)
        s.rect(300, y - 12, 190, 24, col if odd else c["soft"], 8)
        s.text(
            395, y + 4, "başka türlü söylüyor" if odd else "aynı sözü söylüyor", 12, c["on"] if odd else c["ink"], 600
        )
    s.text(500, 171, "zayıf biri" if weak else "güvenilir biri", 11.5, c["muted"], 600, "start")


def f_hidden(s):
    c = s.c
    xs = [70, 165, 260, 355]
    for i, x in enumerate(xs):
        s.person(x, 92, c["lv"][3], 15, ["Yazar", "Râvi", "Râvi", "Râvi"][i])
        if i:
            s.line(xs[i - 1] + 22, 88, x - 22, 88, c["lv"][3] if i != 2 else c["lv"][3], 2.5)
    s.line(377, 88, 432, 88, c["lv"][3], 2.5)
    s.prophet(492, 88, 104)
    # the crack, found with the glass
    s.raw(
        f'<path d="M207 80 L214 88 L208 92 L216 99" stroke="{c["lv"][0]}" stroke-width="2.4" fill="none" '
        f'stroke-linecap="round"/>'
    )
    s.circle(212, 89, 19, "none", c["ink"], 2.6)
    s.line(225, 103, 240, 122, c["ink"], 5)
    s.caption("Dışarıdan sağlam; yakından bakınca gizli bir çatlak")


def f_count(s, n, label, per=None):
    c = s.c
    s.prophet(W / 2, 34)

    if per:
        pass
    elif n >= 5:
        per = [n, n + 1, n + 2]
    elif n == 1:
        per = [1, 2, 3]
    else:
        per = [n, n, n + 1]
    prev = [W / 2]
    for li, y in enumerate([92, 138]):
        k = per[li]
        xs = [W / 2 + (j - (k - 1) / 2) * min(70, 440 / max(k, 1)) for j in range(k)]
        for j, x in enumerate(xs):
            src = prev[min(j * len(prev) // k, len(prev) - 1)]
            s.curve(src, (51 if li == 0 else 104), x, y - 13, c["gold"], 3, op=0.7)
            s.person(x, y + 2, c["lv"][3] if not (n == 1 and li == 0) else c["lv"][1], 11)
        prev = xs
    if n == 1:
        s.rect(W / 2 - 34, 72, 68, 40, "none", 12, c["lv"][1], "5 4", 1.6)
        s.text(W / 2 + 46, 96, "tek kişi", 12, c["lv"][1], 700, "start")
    s.caption(label)


def f_whose(s, at):
    c = s.c
    labels = [("Peygamber ﷺ", c["gold"]), ("Sahâbî", c["lv"][2]), ("Tâbiî", c["brand"]), ("Sonrakiler", c["muted"])]
    ys = [40, 82, 124, 166]
    for i, (lab, col) in enumerate(labels):
        y = ys[i]
        on = i == at
        if i == 0:
            s.rect(170, y - 16, 220, 32, col if on else c["soft"], 10, None if on else c["gold"])
            s.text(280, y + 5, lab, 13.5, c["on"] if on else c["gold"], 700)
        else:
            s.rect(170, y - 16, 220, 32, col if on else c["soft"], 10, None if on else c["line"])
            s.text(280, y + 5, lab, 13.5, c["on"] if on else c["muted"], 700 if on else 500)
        if i < 3:
            s.line(280, y + 16, 280, ys[i + 1] - 16, c["line"], 2)
    y = ys[at]
    s.raw(
        f'<path d="M440 {y - 14} q14 0 14 14 q0 14 -14 14 h-12 l-10 9 v-9 h-2 q-14 0 -14 -14 q0 -14 14 -14 z" '
        f'fill="{c["ink"]}"/>'
    )
    s.text(436, y + 5, "söz", 12, c["bg"], 700)
    s.text(474, y + 5, "söz burada", 12.5, c["ink"], 600, "start")
    s.text(130, y + 5, ["merfû", "mevkûf", "maktû", "maktû"][at], 13, c["ink"], 700, "end")


CH = ["Yazar", "Râvi", "Râvi", "Tâbiî", "Sahâbî"]
CHN = ["Buhârî", "Humeydî", "Süfyân", "Yahyâ", "Ömer"]


def f_chain(s, gaps, hidden=False, names=False):
    c = s.c
    s.add('<g transform="translate(0 10)">')
    xs = [52, 136, 220, 304, 388]
    labels = CHN if names else CH
    for i, x in enumerate(xs):
        g = i in gaps
        col = c["lv"][3]
        if g and not hidden:
            s.circle(x, 88, 22, "none", c["lv"][0], 1.8, "5 4")
            s.text(x, 95, "?", 20, c["lv"][0], 700)
            s.text(x, 128, "düşmüş", 11.5, c["lv"][0], 600)
        elif g and hidden:
            s.person(x, 92, col, 15, labels[i], faint=True)
        else:
            s.person(x, 92, col, 15, labels[i])
    pts = xs + [472]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        broken = (i in gaps or (i + 1) in gaps) and not hidden
        hid = hidden and (i + 1 in gaps)
        col = c["lv"][0] if broken else (c["lv"][1] if hid else c["lv"][3])
        x1, x2 = a + 24, (446 if i == len(pts) - 2 else b - 24)
        s.line(x1, 88, x2, 88, col, 2.5, "4 5" if broken or hid else None)
        if hid:
            s.text((x1 + x2) / 2, 78, "…den", 12, c["lv"][1], 700)
    s.prophet(500, 88, 104)
    s.add("</g>")
    if not gaps:
        s.caption("Her halka bir öncekinden duymuş; boşluk yok")
    elif hidden:
        s.caption('"Duydum" demiyor, "…den" diyor: arada biri olabilir')
    elif gaps == [1]:
        s.caption("Yazar kendi tarafındaki ismi atlamış")
    elif gaps == [4] and not names:
        s.caption("Sahâbînin adı söylenmemiş")
    elif len(gaps) > 1:
        s.caption("Art arda iki halka eksik")
    else:
        s.caption("Ortada bir halka eksik")


def f_matn(s):
    c = s.c
    s.rect(24, 58, 250, 70, c["soft"], 12, c["line"])
    s.text(149, 50, "SENED: kim kimden duydu", 11.5, c["muted"], 700)
    s.text(149, 88, "Buhârî ← Humeydî ← Süfyân", 12.5, c["ink"], 600)
    s.text(149, 108, "← … ← Hz. Ömer", 12.5, c["ink"], 600)
    s.arrow(282, 93, 306, 93, c["gold"], 2)
    s.rect(314, 58, 222, 70, c["gold"], 12)
    s.text(425, 50, "METİN: söylenen söz", 11.5, c["gold"], 700)
    s.text(425, 90, '"Ameller niyetlere', 14, c["on"], 700)
    s.text(425, 110, 'göredir."', 14, c["on"], 700)
    s.caption("Önce isimler, sonra söz")


def f_support(s, kind):
    c = s.c
    s.prophet(W / 2, 34)
    if kind == "mutabaa":
        s.curve(W / 2, 51, W / 2, 78, c["gold"], 3)
        s.person(W / 2, 94, c["lv"][2], 13, "aynı hoca")
        for x, lab, col in [(180, "A kişisi", c["lv"][3]), (380, "B kişisi", c["brand"])]:
            s.curve(W / 2, 128, x, 150, col, 3)
            s.person(x, 166, col, 12)
            s.text(x + (-24 if x < 280 else 24), 170, lab, 12, c["ink"], 600, "end" if x < 280 else "start")
        s.caption("Aynı hocadan iki kişi aynı sözü aktarıyor")
    else:
        for x, lab, col in [(170, "1. sahâbî", c["lv"][2]), (390, "2. sahâbî", c["brand"])]:
            s.curve(W / 2, 51, x, 80, c["gold"], 3)
            s.person(x, 96, col, 13, lab)
            s.line(x, 130, x, 152, col, 3, op=0.7)
            s.rect(x - 52, 152, 104, 24, c["soft"], 8, c["line"])
            s.text(x, 168, "aynı anlam", 12, c["ink"], 600)
        s.caption("Aynı anlam iki ayrı sahâbîden geliyor")


def f_search(s):
    c = s.c
    s.person(110, 104, c["lv"][3], 16, "bu kişi")
    for i, x in enumerate([270, 306, 342]):
        s.line(140, 96, x + 13, 60, c["line"], 2, "4 5")
        s.book(x, 62, 26, 70, [c["lv"][2], c["brand"], c["lv"][1]][i])
    s.circle(420, 92, 30, "none", c["ink"], 3)
    s.line(441, 114, 468, 144, c["ink"], 6)
    s.text(420, 99, "?", 22, c["ink"], 700)
    s.caption("Başkası da aynı şeyi söylemiş mi?")


def f_books_link(s):
    c = s.c
    cols = [c["lv"][3], c["lv"][2], c["brand"], c["lv"][1], c["gold"]]
    names = ["Buhârî", "Müslim", "Tirmizî", "Nesâî", "Ahmed"]
    for i, n in enumerate(names):
        x = 60 + i * 96
        s.book(x, 40, 34, 92, cols[i], n)
        s.line(x + 17, 136, W / 2, 160, c["line"], 1.6, "4 4")
    s.rect(W / 2 - 80, 150, 160, 28, c["ink"], 10)
    s.text(W / 2, 169, "aynı hadis", 13, c["bg"], 700)


def f_madar(s):
    c = s.c
    s.prophet(W / 2, 30)
    s.line(W / 2, 47, W / 2, 62, c["gold"], 6, op=0.7)
    s.person(W / 2, 80, c["lv"][2], 13)
    s.line(W / 2, 98, W / 2, 112, c["gold"], 6, op=0.7)
    s.circle(W / 2, 128, 22, c["gold"], op=0.18)
    s.person(W / 2, 134, c["gold"], 13)
    s.text(W / 2 + 34, 136, "ortak halka", 13, c["gold"], 700, "start")
    for x in [110, 200, 340, 430]:
        s.curve(W / 2, 150, x, 178, c["gold"], 3)
        s.circle(x, 184, 5, c["lv"][3])
    s.text(470, 172, "farklı yollar", 11.5, c["muted"], 500, "start")


def f_short_long(s):
    c = s.c
    for row, (n, lab, y) in enumerate([(2, "âlî: az halka", 62), (5, "nâzil: çok halka", 138)]):
        s.text(26, y + 5, lab, 13, c["ink"], 700, "start")
        x0, x1 = 170, 420
        xs = [x0 + i * (x1 - x0) / max(n - 1, 1) for i in range(n)]
        for i, x in enumerate(xs):
            if i:
                s.line(xs[i - 1] + 14, y, x - 14, y, c["lv"][3], 2.5)
            s.circle(x, y, 10, c["lv"][3])
        s.line(xs[-1] + 14, y, 462, y, c["lv"][3], 2.5)
        s.prophet(500, y, 96)


ICONS = {}


def draw_icon(s, kind, x, y, col):
    if kind == "ear":
        for i, r in enumerate((7, 14, 21)):
            s.raw(
                f'<path d="M{x - 12 + r * 0.5:.1f} {y - r} A{r} {r} 0 0 1 {x - 12 + r * 0.5:.1f} {y + r}" '
                f'stroke="{col}" '
                f'stroke-width="3" fill="none" stroke-linecap="round" opacity="{1 - i * 0.25}"/>'
            )
    elif kind in ("read", "book"):
        s.raw(f'<path d="M{x - 18} {y - 12} q9 -4 18 2 q9 -6 18 -2 v24 q-9 -4 -18 2 q-9 -6 -18 -2 z" fill="{col}"/>')
        s.line(x, y - 10, x, y + 14, s.c["bg"], 1.5)
    elif kind == "seal":
        s.rect(x - 15, y - 20, 30, 38, col, 3)
        for k in range(3):
            s.rect(x - 10, y - 13 + k * 7, 20 - k * 4, 2.4, s.c["bg"], 1, op=0.8)
        s.circle(x + 11, y + 14, 8, s.c["lv"][0])
    elif kind == "letter":
        s.rect(x - 18, y - 12, 36, 24, col, 3)
        s.raw(
            f'<path d="M{x - 18} {y - 12} L{x} {y + 2} L{x + 18} {y - 12}" stroke="{s.c["bg"]}" '
            f'stroke-width="2" fill="none"/>'
        )
    elif kind == "find":
        s.rect(x - 14, y - 16, 26, 32, col, 3, op=0.55)
        s.circle(x + 6, y + 2, 9, "none", s.c["ink"], 2.5)
        s.line(x + 12, y + 9, x + 19, y + 17, s.c["ink"], 3.5)


def f_pass(s, how, icon, rev=False, weak=False):
    icon_kind = icon
    c = s.c
    s.person(110, 104, c["lv"][2], 20, "Hoca", lsize=13)
    s.person(450, 104, c["lv"][3], 20, "Talebe", lsize=13)
    col = c["lv"][1] if weak else c["gold"]
    if rev:
        s.arrow(402, 92, 160, 92, col, 3, "6 5" if weak else None)
        s.arrow(160, 118, 402, 118, c["line"], 2)
        s.text(280, 136, "onay", 11.5, c["muted"], 600)
    else:
        s.arrow(160, 100, 402, 100, col, 3, "6 5" if weak else None)
    draw_icon(s, icon_kind, 280, 66, col)
    s.caption(how)


def f_word(s, ar, tr, strong):
    c = s.c
    col = c["lv"][3] if strong else c["lv"][1]
    s.person(110, 98, c["lv"][2], 16, "Hoca")
    s.person(450, 98, c["lv"][3], 16, "Talebe")
    s.line(150, 94, 410, 94, col, 3, None if strong else "6 6")
    s.rect(200, 54, 160, 46, c["bg"], 12, col, sw=2)
    s.text(280, 85, ar, 24, col, 700, family="Amiri")
    s.text(280, 128, f'"{tr}"', 14, c["ink"], 700)
    s.caption("bizzat duyduğunu söylüyor" if strong else "nasıl duyduğunu söylemiyor")


def f_journey(s):
    c = s.c
    s.raw(
        f'<path d="M70 150 C 170 40, 330 190, 480 70" stroke="{c["gold"]}" stroke-width="3" fill="none" '
        f'stroke-dasharray="2 9" stroke-linecap="round"/>'
    )
    s.circle(70, 150, 8, c["lv"][2])
    s.text(70, 178, "Medine", 13, c["ink"], 700)
    s.circle(480, 70, 8, c["lv"][3])
    s.text(480, 50, "Şam", 13, c["ink"], 700)
    s.person(260, 112, c["ink"], 13)
    s.text(300, 140, "bir ay yol", 12.5, c["muted"], 600, "start")
    s.caption("Tek bir hadisi doğru kişiden duymak için")


def f_scale(s):
    c = s.c
    s.line(280, 40, 280, 150, c["ink"], 3)
    s.rect(240, 150, 80, 10, c["ink"], 4)
    s.add("<g>")
    s.line(150, 52, 410, 52, c["ink"], 3)
    for x, lab, col in [(160, "dürüst mü?", c["lv"][3]), (400, "hafızası güçlü mü?", c["lv"][2])]:
        s.line(x, 52, x - 22, 96, c["muted"], 1.4)
        s.line(x, 52, x + 22, 96, c["muted"], 1.4)
        s.rect(x - 32, 96, 64, 10, col, 5)
        s.text(x, 126, lab, 12.5, c["ink"], 700)
    s.add("</g>")
    s.circle(280, 40, 6, c["gold"])
    s.caption("Her aktaran iki soruyla tartılır")


def f_two_q(s, on):
    c = s.c
    for i, (lab, sub) in enumerate([("Dürüstlük", "yalan söylemez"), ("Hafıza", "duyduğunu aynen tutar")]):
        x = 60 + i * 250
        hit = i == on
        s.rect(x, 56, 190, 90, c["lv"][3 if i == 0 else 2] if hit else c["soft"], 14, None if hit else c["line"])
        s.text(x + 95, 96, lab, 17, c["on"] if hit else c["muted"], 700)
        s.text(x + 95, 120, sub, 12.5, c["on"] if hit else c["muted"], 500)
    s.text(W / 2, 108, "+", 26, c["muted"], 700)
    s.caption("Güvenilir olmak için ikisi birden gerekir")


LADDER = [
    (3, "sahâbî"),
    (3, "çok güvenilir"),
    (3, "güvenilir"),
    (3, "doğru sözlü"),
    (3, "arada hata yapan doğru sözlü"),
    (2, "desteklenirse kabul"),
    (2, "durumu bilinmiyor"),
    (1, "zayıf"),
    (1, "tanınmayan"),
    (0, "bırakılmış"),
    (0, "yalanla suçlanmış"),
    (0, "yalancı"),
]


def f_ladder(s, mark):
    c = s.c
    x0, y0, w, h = 30, 52, 41, 64
    for i, (lv, lab) in enumerate(LADDER):
        x = x0 + i * (w + 1.5)
        on = mark is None or i == mark
        s.rect(x, y0 + (i * 3), w, h - i * 3, c["lv"][lv], 6, op=1 if on else 0.22)
        s.text(x + w / 2, y0 + h + 18, str(i + 1), 12, c["ink"] if on else c["muted"], 700 if on else 400)
    s.text(x0, 40, "en güvenilir", 11.5, c["muted"], 500, "start")
    s.text(x0 + 12 * (w + 1.5) - 2, 40, "yalancı", 11.5, c["muted"], 500, "end")
    if mark is not None:
        x = s.X(x0 + mark * (w + 1.5) + w / 2)
        s.add(
            f'<path d="M{x - 8:.1f} {y0 + h + 30} L{x + 8:.1f} {y0 + h + 30} L{x:.1f} {y0 + h + 22} Z" '
            f'fill="{c["lv"][LADDER[mark][0]]}"/>'
        )
        fmt = RANK_FMT.get(s.lang) or I18N["rank_fmt"].get(s.lang) or RANK_FMT["en"]
        names = RANK.get(s.lang) or I18N["rank"].get(s.lang) or RANK["en"]
        s.caption(fmt.format(n=mark + 1, x=names[mark]))
    else:
        s.caption("İbn Hacer'in on iki basamağı")


def f_before_after(s):
    c = s.c
    s.rect(40, 84, 480, 10, c["soft"], 5)
    s.rect(40, 84, 300, 10, c["lv"][3], 5)
    s.rect(340, 84, 180, 10, c["lv"][0], 5, op=0.75)
    s.line(340, 64, 340, 116, c["ink"], 2, "4 4")
    s.text(340, 56, "hafızası karıştı", 12.5, c["ink"], 700)
    s.text(190, 128, "önce dinleyenler: kabul", 13, c["lv"][3], 700)
    s.text(440, 128, "sonra dinleyenler: şüpheli", 13, c["lv"][0], 700)
    s.text(40, 74, "gençlik", 11.5, c["muted"], 500, "start")
    s.text(520, 74, "yaşlılık", 11.5, c["muted"], 500, "end")


def f_critics(s):
    c = s.c
    s.rect(60, 90, 440, 12, c["soft"], 6)
    for x, lab, col in [(80, "sert", c["lv"][0]), (280, "dengeli", c["lv"][3]), (480, "yumuşak", c["lv"][2])]:
        s.circle(x, 96, 13, col)
        s.text(x, 134, lab, 13.5, c["ink"], 700)
    s.text(80, 156, "Yahyâ b. Maîn", 11.5, c["muted"], 500)
    s.text(280, 156, "Ahmed, Buhârî", 11.5, c["muted"], 500)
    s.text(480, 156, "Tirmizî, Hâkim", 11.5, c["muted"], 500)
    s.text(W / 2, 54, "Notu kim verdi?", 15, c["ink"], 700)


def f_gen(s, at):
    c = s.c
    s.prophet(340, 30)
    rows = [("Sahâbîler", 3, c["lv"][2]), ("Tâbiîler", 5, c["brand"]), ("Etbâu't-tâbiîn", 7, c["lv"][1])]
    prev, prev_y = [W / 2], 47
    for i, (lab, n, col) in enumerate(rows):
        y = 74 + i * 48
        xs = [340 + (j - (n - 1) / 2) * 46 for j in range(n)]
        on = at is None or at == i
        for j, x in enumerate(xs):
            src = prev[min(j * len(prev) // n, len(prev) - 1)]
            s.line(src, prev_y, x, y - 13, c["line"], 1.4)
        for x in xs:
            s.person(x, y + 2, col, 11, faint=not on)
        s.text(24, y + 4, lab, 13, c["ink"] if on else c["muted"], 700 if on else 500, "start")
        if at is None:
            s.rect(170, y - 18, 340, 36, "none", 10, c["line"], "4 4", 1.2)
        prev, prev_y = xs, y + 10


NAME = [
    ("kunya", "Ebû Muhammed"),
    ("ism", "Süleyman"),
    ("nasab", "b. Mihrân"),
    ("wala", "mevlâ Benî Kâhil"),
    ("nisba", "el-Kûfî"),
    ("laqab", "el-A'meş"),
]
NAMEL = {"kunya": "künye", "ism": "isim", "nasab": "neseb", "wala": "velâ", "nisba": "nisbe", "laqab": "lakap"}


def f_name(s, part):
    c = s.c
    widths = [108, 82, 78, 122, 66, 76]
    total = sum(widths) + 5 * 4
    x = (W - total) / 2
    for (k, txt), w in zip(NAME, widths):
        on = k == part
        s.rect(x, 88, w, 40, c["gold"] if on else c["soft"], 10, None if on else c["line"])
        s.text(x + w / 2, 113, txt, 11.5, c["on"] if on else c["muted"], 700 if on else 500)
        s.text(x + w / 2, 148, NAMEL[k], 12, c["gold"] if on else c["muted"], 700 if on else 400)
        x += w + 4
    s.text(W / 2, 60, "Bir âlimin tam adı, parça parça: el-A'meş", 13, c["ink"], 700)


def f_grade4(s, at):
    c = s.c
    names = [("Sahih", 3), ("Hasen", 2), ("Muvessak", 2), ("Zayıf", 1)]
    for i, (n, lv) in enumerate(names):
        x = 40 + i * 122
        on = at is None or i == at
        s.rect(
            x,
            80,
            112,
            52,
            c["lv"][lv] if (at is not None and on) else c["soft"],
            12,
            None if (at is not None and on) else c["line"],
        )
        s.text(x + 56, 112, n, 15, c["on"] if (at is not None and on) else c["muted"], 700)
    s.caption("İmâmî âlimlerin dört derecesi")


def f_shelf(s, n, hi):
    c = s.c
    names = ["Buhârî", "Müslim", "Ebû Dâvûd", "Tirmizî", "Nesâî", "İbn Mâce"]
    if n == 1:
        names = ["Muvatta'"]
    cols = [c["lv"][3], c["lv"][2], c["brand"], c["lv"][1], c["gold"], c["muted"]]
    total = n * 52
    x0 = (W - total) / 2
    s.rect(x0 - 24, 158, total + 48, 8, c["line"], 3)
    for i, nm in enumerate(names):
        on = i < hi
        s.book(
            x0 + i * 52,
            44 + (i % 2) * 6,
            40,
            114 - (i % 2) * 6,
            cols[i] if on else c["book"],
            nm,
            lcol=None if on else c["muted"],
        )


def f_topics(s):
    c = s.c
    s.book(46, 40, 60, 126, c["brand"], "Sünen")
    for i, t in enumerate(["Temizlik", "Namaz", "Oruç", "Zekât", "Alışveriş"]):
        y = 44 + i * 26
        s.rect(140, y, 220, 22, c["soft"], 6, c["line"])
        s.text(152, y + 15, f"{i + 1}. bölüm · {t}", 12.5, c["ink"], 600, "start")
    s.text(400, 104, "konu konu", 14, c["muted"], 700, "start")


def f_dictionary(s):
    c = s.c
    s.book(40, 40, 70, 126, c["lv"][2], "Takrîb")
    rows = [
        ("Nâfi'", "güvenilir", 3, "3. nesil", "ö. 117"),
        ("el-A'meş", "güvenilir", 3, "5. nesil", "ö. 147"),
        ("…", "", 2, "", ""),
    ]
    for i, (n, r, lv, g, d) in enumerate(rows):
        y = 50 + i * 40
        s.rect(140, y, 380, 32, c["soft"], 8, c["line"])
        s.text(154, y + 21, n, 13, c["ink"], 700, "start")
        if r:
            s.rect(250, y + 7, 76, 18, c["lv"][lv], 9)
            s.text(288, y + 20, r, 11, c["on"], 700)
            s.text(350, y + 21, g, 12, c["muted"], 500, "start")
            s.text(450, y + 21, d, 12, c["muted"], 500, "start")
    s.caption("8.800'den fazla kişi, tek tek")


def f_agree(s, n):
    c = s.c
    grades = [[3, 3, 2, 3, 1, 3, 2, 0], [3, 3, 2, 2, 1, 3, 2, 0], [3, 2, 2, 3, 1, 3, 1, 0], [3, 3, 2, 3, 0, 3, 2, 1]]
    for r in range(n):
        y = 54 + r * (30 if n > 2 else 44)
        s.person(46, y + 8, c["ink"], 10)
        for j, g in enumerate(grades[r]):
            same = all(grades[k][j] == grades[0][j] for k in range(n))
            s.rect(90 + j * 54, y - 6, 44, 22, c["lv"][g], 6, op=1 if same else 0.45)
    s.caption("Aynı hadise aynı notu veriyorlar mı?")


def f_interval(s):
    c = s.c
    s.line(50, 100, 510, 100, c["line"], 2)
    for v in (0, 25, 50, 75, 100):
        x = 50 + v * 4.6
        s.line(x, 94, x, 106, c["muted"], 1.5)
        s.text(x, 126, f"%{v}", 11.5, c["muted"], 500)
    a, m, b = 65, 74, 82
    s.rect(50 + a * 4.6, 90, (b - a) * 4.6, 20, c["lv"][2], 10, op=0.35)
    s.circle(50 + m * 4.6, 100, 8, c["lv"][2])
    s.text(50 + m * 4.6, 76, "%74", 15, c["lv"][2], 700)
    s.text(50 + a * 4.6, 146, "%65", 12, c["ink"], 600)
    s.text(50 + b * 4.6, 146, "%82", 12, c["ink"], 600)
    s.caption("Gerçek değer büyük ihtimalle bu aralıkta")


def f_merge(s):
    c = s.c
    for i, (g, y) in enumerate([(3, 50), (2, 90), (3, 130)]):
        s.person(60, y + 6, c["ink"], 10)
        s.rect(86, y - 8, 64, 22, c["lv"][g], 6)
        s.curve(150, y + 3, 300, 92, c["line"], 2) if False else s.line(150, y + 3, 290, 92, c["line"], 2)
    s.rect(296, 70, 110, 44, c["ink"], 12)
    s.text(351, 97, "hesap", 14, c["bg"], 700)
    s.arrow(410, 92, 446, 92, c["gold"], 2.5)
    s.rect(452, 74, 86, 36, c["lv"][3], 10)
    s.text(495, 97, "en olası", 13, c["on"], 700)
    s.caption("Notları birleştirir, her âlimin eğilimini de öğrenir")


FIG = {k[2:]: v for k, v in globals().items() if k.startswith("f_")}


# each term's picture: (kind, its settings)
SPEC = {
    "sahih": ("grade", {"at": 0}),
    "hasan": ("grade", {"at": 1}),
    "daif": ("grade", {"at": 2}),
    "mawdu": ("grade", {"at": 3}),
    "shadhdh": ("odd", {"weak": False}),
    "munkar": ("odd", {"weak": True}),
    "muallal": ("hidden", {}),
    "mutawatir": ("count", {"n": 6, "label": "çok sayıda yol"}),
    "ahad": ("count", {"n": 2, "per": [1, 2, 2], "label": "mütevâtir kadar çok değil"}),
    "mashhur": ("count", {"n": 3, "label": "her yerde en az üç"}),
    "aziz": ("count", {"n": 2, "label": "her yerde en az iki"}),
    "gharib": ("count", {"n": 1, "label": "bir yerde tek kişi"}),
    "marfu": ("whose", {"at": 0}),
    "mawquf": ("whose", {"at": 1}),
    "maqtu": ("whose", {"at": 2}),
    "musnad": ("chain", {"gaps": []}),
    "muttasil": ("chain", {"gaps": []}),
    "mursal": ("chain", {"gaps": [4]}),
    "munqati": ("chain", {"gaps": [2]}),
    "mudal": ("chain", {"gaps": [2, 3]}),
    "muallaq": ("chain", {"gaps": [1]}),
    "mudallas": ("chain", {"gaps": [2], "hidden": True}),
    "isnad": ("chain", {"gaps": [], "names": True}),
    "sanad": ("chain", {"gaps": [], "names": True}),
    "matn": ("matn", {}),
    "tariq": ("count", {"n": 3, "label": "üç ayrı yol"}),
    "mutabaa": ("support", {"kind": "mutabaa"}),
    "shahid": ("support", {"kind": "shahid"}),
    "itibar": ("search", {}),
    "takhrij": ("books_link", {}),
    "madar": ("madar", {}),
    "ali_nazil": ("short_long", {}),
    "sama": ("pass", {"how": "Dinledi", "icon": "ear"}),
    "qiraa": ("pass", {"how": "Okudu, hoca onayladı", "icon": "read", "rev": True}),
    "ijaza": ("pass", {"how": "İzin verdi", "icon": "seal"}),
    "munawala": ("pass", {"how": "Kitabını verdi", "icon": "book"}),
    "mukataba": ("pass", {"how": "Yazıp gönderdi", "icon": "letter"}),
    "wijada": ("pass", {"how": "Yazısını buldu", "icon": "find", "weak": True}),
    "haddathana": ("word", {"ar": "حَدَّثَنَا", "tr": "bize anlattı", "strong": True}),
    "akhbarana": ("word", {"ar": "أَخْبَرَنَا", "tr": "bize haber verdi", "strong": True}),
    "an": ("word", {"ar": "عَنْ", "tr": "…den", "strong": False}),
    "rihla": ("journey", {}),
    "jarh_tadil": ("scale", {}),
    "adala": ("two_q", {"on": 0}),
    "dabt": ("two_q", {"on": 1}),
    "rank": ("ladder", {"mark": None}),
    "thiqa": ("ladder", {"mark": 2}),
    "thabt": ("ladder", {"mark": 1}),
    "hafiz": ("ladder", {"mark": 1}),
    "saduq": ("ladder", {"mark": 3}),
    "maqbul": ("ladder", {"mark": 5}),
    "majhul": ("ladder", {"mark": 8}),
    "mastur": ("ladder", {"mark": 6}),
    "daif_narrator": ("ladder", {"mark": 7}),
    "matruk": ("ladder", {"mark": 9}),
    "kadhdhab": ("ladder", {"mark": 11}),
    "mudallis": ("chain", {"gaps": [2], "hidden": True}),
    "mukhtalit": ("before_after", {}),
    "mutashaddid": ("critics", {}),
    "sahabi": ("gen", {"at": 0}),
    "tabii": ("gen", {"at": 1}),
    "atba": ("gen", {"at": 2}),
    "tabaqa": ("gen", {"at": None}),
    "ism": ("name", {"part": "ism"}),
    "nasab": ("name", {"part": "nasab"}),
    "kunya": ("name", {"part": "kunya"}),
    "laqab": ("name", {"part": "laqab"}),
    "nisba": ("name", {"part": "nisba"}),
    "wala": ("name", {"part": "wala"}),
    "muwaththaq": ("grade4", {"at": 2}),
    "mamduh": ("grade4", {"at": 1}),
    "imami": ("grade4", {"at": None}),
    "kutub_sitta": ("shelf", {"n": 6, "hi": 6}),
    "sahihayn": ("shelf", {"n": 6, "hi": 2}),
    "sunan": ("topics", {}),
    "muwatta": ("shelf", {"n": 1, "hi": 1}),
    "taqrib": ("dictionary", {}),
    "kappa": ("agree", {"n": 2}),
    "alpha": ("agree", {"n": 4}),
    "interval": ("interval", {}),
    "dawid_skene": ("merge", {}),
}


def render(langs=("ar", "tr", "en")) -> dict[str, str]:
    """Every term's picture: {"<theme>/<lang>/simple/<term>.svg": svg}."""
    return {
        f"{theme}/{lang}/simple/{tid}.svg": draw(kind, args, theme, lang)
        for theme in T
        for lang in langs
        for tid, (kind, args) in SPEC.items()
    }


def draw(kind, args, theme, lang="tr"):
    s = S(theme, lang)
    FIG[kind](s, **args)
    return s.done()
