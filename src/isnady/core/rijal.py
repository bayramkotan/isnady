"""Rules of the rijal works, taken from the works themselves.

Ibn Hajar, Taqrib al-Tahdhib, introduction (quoted in the Handoff):
  * twelve RANKS (maratib) of narrators, each with the words that signal it;
  * twelve TABAQAT (generations) with his examples;
  * death years written without the hundreds: tabaqa 1-2 died before 100,
    3-8 after 100, 9-12 after 200 ("and I state the exceptions");
  * book marks (خ م د ت س ق ع 4 ...) naming where a narrator's hadith appear.

Nothing here decides who a narrator is; that is isnady.core.narrators.
"""

import re
from isnady.core.i18n import N_

# ---------------------------------------------------------------- ranks
RANK_LABELS = {
    1: ("الصحابة", N_("Companion")),
    2: ("من أكد مدحه", N_("praise confirmed (thiqa thiqa, thiqa hafiz, awthaq al-nas)")),
    3: ("ثقة", N_("trustworthy (thiqa, mutqin, thabt, 'adl)")),
    4: ("صدوق", N_("truthful (saduq, la ba's bih)")),
    5: ("صدوق يهم", N_("truthful with lapses (saduq yahim, lahu awham, yukhti', taghayyara)")),
    6: ("مقبول", N_("acceptable when followed, otherwise weak (maqbul)")),
    7: ("مستور", N_("unestablished (mastur, majhul al-hal)")),
    8: ("ضعيف", N_("weak (da'if)")),
    9: ("مجهول", N_("unknown (majhul)")),
    10: ("متروك", N_("abandoned (matruk, wahi, saqit)")),
    11: ("متهم بالكذب", N_("accused of lying")),
    12: ("كذاب", N_("liar, fabricator")),
}

_LAPSE = (r"يهم|أوهام|اوهام|يخطئ|يخطىء|يغرب|سيء الحفظ|سيىء الحفظ|تغير|اختلط|رمي|بدعة|يتشيع|تشيع|القدر|نصب|"
          r"إرجاء|ارجاء|يدلس|مدلس|مناكير|غرائب|أفراد")
# Ibn Hajar gives HIS verdict first; what follows these words reports or answers other critics
# ("وأفرط العقيلي فقال كذاب" = al-'Uqayli went too far and called him a liar). The rank is read
# from Ibn Hajar's own words only.
_OTHERS = re.compile(r"\s(?:و|ف)?(?:قال|قالوا|قيل|أفرط|ضعفه|ضعفوه|وثقه|وثقوه|لينه|كذبه|كذبوه|تكلم|تحامل|غمزه|"
                     r"وهاه|اتهمه|جرحه|عابه|أنكر|وثق|ضعف)(?!\w)")


def own_words(phrase: str) -> str:
    """The part of a Taqrib verdict that is Ibn Hajar's own judgement."""
    cut = _OTHERS.search(" " + phrase)
    return phrase[: cut.start() - 1].strip() if cut and cut.start() > 1 else phrase


def rank_of(phrase: str) -> int | None:
    """Ibn Hajar's rank for a verdict phrase from the Taqrib, or None if it cannot be read with confidence."""
    p = " " + re.sub(r"\s+", " ", own_words(phrase)) + " "

    def has(pattern: str) -> bool:
        return re.search(r"(?<![\w])(?:" + pattern + r")(?![\w])", p) is not None

    if has(r"(?:ال)?صحابي|(?:ال)?صحابية|له صحبة|لها صحبة|له رؤية|لها رؤية|صحب النبي|أم المؤمنين|زوج النبي|"
           r"من الصحابة|المكثرين من الصحابة|من السابقين الأولين|شهد بدرا|أحد العشرة"):
        return 1
    if has(r"كذاب|وضاع|يضع الحديث|كذبوه"):
        return 12
    if has(r"متهم|اتهم|اتهموه"):
        return 11
    if has(r"متروك|متروكة|متروكا|واه|ساقط|تركوه"):
        return 10
    if (has(r"مجهول|مجهولة|لا يعرف|لا تعرف|لا يعرفان") and not has(r"مجهول الحال|مجهولة الحال")):
        return 9
    if has(r"ضعيف|ضعيفة|ضعيفا"):
        return 8
    if has(r"مستور|مستورة|مجهول الحال|مجهولة الحال"):
        return 7
    if has(r"مقبول|مقبولة|لين الحديث|لين"):
        return 6
    if has(r"صدوق|صدوقة|صدوقا|لا بأس به|ليس به بأس"):
        return 5 if has(_LAPSE) else 4
    if has(r"ثقة|ثبت|متقن|عدل|حجة|حافظ|إمام|امام|أوثق|اوثق"):
        # Ibn Hajar: rank 3 is ONE attribute (ثقة, متقن, ثبت, عدل); rank 2 is praise confirmed by a
        # superlative (أوثق الناس), by repeating it (ثقة ثقة) or by a second attribute (ثقة حافظ).
        # فقيه, عابد, زاهد praise learning or worship, not hadith, and do not count.
        if has(r"أوثق|اوثق"):
            return 2
        attributes = re.findall(r"(?<![\w])(ثقة|ثبت|متقن|عدل|حجة|حافظ|إمام|امام)(?![\w])", p)
        return 2 if len(attributes) >= 2 else 3
    if has(r"أمير المؤمنين"):
        return 1
    return None


# -------------------------------------------------------------- tabaqat
TABAQA_WORDS = {
    "الأولى": 1, "الثانية": 2, "الثالثة": 3, "الرابعة": 4, "الخامسة": 5, "السادسة": 6,
    "السابعة": 7, "الثامنة": 8, "التاسعة": 9, "العاشرة": 10, "الحادية عشرة": 11, "الثانية عشرة": 12,
}
TABAQA_LABELS = {
    1: N_("Companions"),
    2: N_("senior Successors (e.g. Ibn al-Musayyab)"),
    3: N_("middle Successors (e.g. al-Hasan, Ibn Sirin)"),
    4: N_("Successors who narrate mostly from senior Successors (e.g. al-Zuhri, Qatada)"),
    5: N_("junior Successors (e.g. al-A'mash)"),
    6: N_("contemporaries of the junior Successors with no proven meeting with a Companion (e.g. Ibn Jurayj)"),
    7: N_("senior Followers of the Successors (e.g. Malik, al-Thawri)"),
    8: N_("middle Followers of the Successors (e.g. Ibn 'Uyayna, Ibn 'Ulayya)"),
    9: N_("junior Followers of the Successors (e.g. Yazid b. Harun, al-Shafi'i, 'Abd al-Razzaq)"),
    10: N_("senior narrators from the Followers' followers (e.g. Ahmad b. Hanbal)"),
    11: N_("middle narrators from them (e.g. al-Dhuhli, al-Bukhari)"),
    12: N_("junior narrators from them (e.g. al-Tirmidhi)"),
}


def generation(tabaqa: int | None) -> str | None:
    if tabaqa is None:
        return None
    if tabaqa == 1:
        return "sahabi"
    if 2 <= tabaqa <= 5:
        return "tabi'i"
    if tabaqa == 6:
        return "contemporary of junior tabi'in"
    if 7 <= tabaqa <= 9:
        return "tabi' al-tabi'in"
    return "later"


# ---------------------------------------------------------- death years
_UNITS = {"واحد": 1, "واحدة": 1, "إحدى": 1, "احدى": 1, "اثنتين": 2, "اثنين": 2, "اثنتي": 2, "اثني": 2,
          "ثنتين": 2, "ثنتي": 2,
          "ثلاث": 3, "ثلاثة": 3, "أربع": 4, "اربع": 4, "أربعة": 4, "خمس": 5, "خمسة": 5, "ست": 6, "ستة": 6,
          "سبع": 7, "سبعة": 7, "ثمان": 8, "ثماني": 8, "ثمانية": 8, "تسع": 9, "تسعة": 9, "عشر": 10, "عشرة": 10}
_TENS = {"عشرين": 20, "ثلاثين": 30, "أربعين": 40, "اربعين": 40, "خمسين": 50, "ستين": 60, "سبعين": 70,
         "ثمانين": 80, "تسعين": 90}
_HUNDREDS = {"مائة": 100, "مئة": 100, "المائة": 100, "مائتين": 200, "المائتين": 200, "ثلاثمائة": 300,
             "أربعمائة": 400, "اربعمائة": 400}


def parse_year_words(words: str) -> tuple[int | None, bool]:
    """Arabic number words (or digits) -> (number, hundreds_written)."""
    digits = re.search(r"\d{1,3}", words)
    if digits:
        n = int(digits.group())
        return n, n >= 100
    total, seen, hundreds = 0, False, False
    for token in re.split(r"\s+", words.replace("و", " و ").strip()):
        token = token.strip("،,.")
        if token in ("و", ""):
            continue
        if token in _UNITS:
            total += _UNITS[token]
            seen = True
        elif token in _TENS:
            total += _TENS[token]
            seen = True
        elif token in _HUNDREDS:
            total += _HUNDREDS[token]
            seen, hundreds = True, True
        else:
            break
    return (total if seen else None), hundreds


_OTHER_YEAR = re.compile(r"(?<!\w)(?:وقيل|ويقال|أو|او|سنة)\s+(?:سنة\s+|في\s+سنة\s+)?(.+)$")


def death_year(phrase: str, tabaqa: int | None) -> int | None:
    """Full hijri year from Ibn Hajar's wording, adding the hundreds his rule leaves out.
    "خمس وقيل ست وتسعين" (five, or it is said six, and ninety): the tens said once belong to every year named —
    95 (BIO2, 2026-10-17: Abu Hurayra showed "d. 8" for "سبع وقيل ثمان وقيل تسع وخمسين", 57–59)."""
    number, hundreds_written = parse_year_words(phrase)
    if number is None:
        return None
    if number < 10 and not hundreds_written:
        rest = phrase
        while True:
            other = _OTHER_YEAR.search(rest)
            if not other or re.search(r"(?:مولده|ولد|وله|وهو بن|عن)\s", rest[:other.start()]):
                break                       # "… وكان مولده سنة ستين": the year of his birth, not of his death
            value, other_hundreds = parse_year_words(other.group(1))
            if value is not None and (value % 100 >= 20 or value >= 100):
                # its tens and hundreds: 96 → 90, 226 → 220; "تسع أو عشر ومائتين" → 200 (ten is no tens)
                number += (value - value % 100) + ((value % 100) - (value % 10) if value % 100 >= 20 else 0)
                hundreds_written = hundreds_written or other_hundreds
                break
            rest = other.group(1)
    if hundreds_written or tabaqa is None:
        return number if hundreds_written else None
    # Ibn Hajar's rule (his preface to the Taqrib): tabaqa 1–2 died before 100, 3–8 after 100, 9 on after 200.
    # Where the rule cannot hold, the century is the one the generation lived in: a Successor of tabaqa 3–6 who
    # "died in ninety-six" died in 96 (Ibrahim al-Nakha'i, Sa'id b. Jubayr), a man of tabaqa 9 who "died in
    # ninety-eight" in 198 (Yahya al-Qattan, 'Abd al-Rahman b. Mahdi), not a century later
    if tabaqa <= 2:
        return number
    if tabaqa <= 8:
        return number if tabaqa <= 6 and number >= 80 else number + 100
    return number + 100 if tabaqa == 9 and number >= 80 else number + 200


def year_of_death(note: str, tabaqa: int | None) -> int | None:
    """The year of Ibn Hajar's death phrase as the Taqrib gives it ("مات سنة سبع وخمسين", "قتل ظلما سنة …")."""
    words = re.sub(r"^(?:مات|قتل|استشهد|توفي)(?: سنة| في سنة)? ", "", note)
    # slips of the printed text, read as the word they stand for (NR-TQ1): "إحدى وعسرين" ('Asim b. 'Ali, d. 221 —
    # read 201 before), the dots of the shin left out
    words = re.sub(r"(?<!\S)(و?)عسر(ين|ة)?(?!\S)", lambda m: f"{m.group(1)}عشر{m.group(2) or ''}", words)
    # "قتل ظلما سنة ...", "استشهد في كائنة الزنج بالبصرة سنة ...": up to five words of place or manner before the year;
    # more, and the sentence is about someone else ("استشهد بأحد ومات حذيفة في أول خلافة علي سنة ست وثلاثين")
    within = re.match(r"^((?:\S+ ){1,5}?)سنة (.+)$", words)
    # not "سبع وقيل سنة ثمان …": the words before that "سنة" are already the year
    # and not "مات أيام قتل عثمان وقيل سنة …": the year that follows "it is said" is the other report, not his
    if within and not re.match(r"(?:قبل|بعد|في حدود)", words) and parse_year_words(within.group(1))[0] is None \
            and not re.search(r"(?<!\S)(?:وقيل|ويقال|أو|او)(?!\S)", within.group(1)):
        words = within.group(2)
    if re.match(r"(?:قبل|بعد|في حدود|بضع|سنة بضع)", words):
        return None
    return death_year(words, tabaqa)


DEATH_RULE = "6"        # the years read again once when the rule changes (2: the tens said once; 3: the century, BIO2; 5: slips, NR-TQ1; 6: KNOWN_YEARS)

# Where Ibn Hajar's rule gives the wrong century and the chains show it (the audit of 2027-01-02: each man's
# teachers and students died a century from the year the rule gives; the histories give the year below)
KNOWN_YEARS = {
    "taqrib:3063": 74,      # 'Asim b. Damra al-Saluli, of the third generation, a student of 'Ali (d. 40): not 174
    "taqrib:2941": 74,      # Safwan b. Muhriz al-Mazini, a student of Ibn 'Umar and Abu Musa: not 174
    "taqrib:7314": 179,     # Hiql b. Ziyad, al-Awza'i's scribe (al-Awza'i d. 157): not 279
    "taqrib:3980": 191,     # 'Abd al-Rahman b. al-Qasim al-'Utaqi, Malik's companion: not 291
}


def fix_death_years(conn) -> int:
    """Read the years of death of the Taqrib's narrators again when the rule changed; returns how many changed."""
    conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    row = conn.execute("SELECT value FROM core_meta WHERE key = 'death_rule'").fetchone()
    if row is not None and row[0] == DEATH_RULE:
        return 0
    changes = []
    for pid, key, note, tabaqa, year in conn.execute(
            "SELECT id, key, death_year_note, tabaqa, death_year_ah FROM persons "
            "WHERE key LIKE 'taqrib:%' AND death_year_note IS NOT NULL"):
        new = KNOWN_YEARS.get(key) or year_of_death(note, tabaqa)
        if new != year:
            changes.append((new, pid))
    conn.executemany("UPDATE persons SET death_year_ah = ? WHERE id = ?", changes)
    conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES ('death_rule', ?)", (DEATH_RULE,))
    conn.commit()
    if changes:
        # the lists kept with the old years (core.cache) are counted again: its stamp does not see updated rows
        from isnady.core import cache

        cache.clear()
    return len(changes)


# ----------------------------------------------------------- book marks
BOOK_MARKS = {
    "خ": N_("al-Bukhari, Sahih"), "خت": N_("al-Bukhari, Sahih (mu'allaq)"), "بخ": N_("al-Bukhari, al-Adab al-Mufrad"),
    "عخ": N_("al-Bukhari, Khalq Af'al al-'Ibad"), "ر": N_("al-Bukhari, Juz' al-Qira'a"), "ي": N_("al-Bukhari, Raf' al-Yadayn"),
    "م": N_("Muslim, Sahih"), "د": N_("Abu Dawud, Sunan"), "مد": N_("Abu Dawud, al-Marasil"), "صد": N_("Abu Dawud, Fada'il al-Ansar"),
    "خد": N_("Abu Dawud, al-Nasikh"), "قد": N_("Abu Dawud, al-Qadar"), "ف": N_("Abu Dawud, al-Tafarrud"), "ل": N_("Abu Dawud, al-Masa'il"),
    "كد": N_("Abu Dawud, Musnad Malik"), "ت": N_("al-Tirmidhi, Jami'"), "تم": N_("al-Tirmidhi, al-Shama'il"),
    "س": N_("al-Nasa'i, Sunan"), "عس": N_("al-Nasa'i, Musnad 'Ali"), "كن": N_("al-Nasa'i, Musnad Malik"),
    "ق": N_("Ibn Maja, Sunan"), "فق": N_("Ibn Maja, al-Tafsir"), "ع": N_("all six books"), "4": N_("the four Sunan"),
    "تمييز": N_("no narration in these books; named to tell him apart"),
}
# which marks mean "narrates in this collection" (collection keys as imported)
COLLECTION_MARKS = {
    "bukhari": {"خ", "خت", "ع"}, "muslim": {"م", "ع"}, "abudawud": {"د", "ع", "4"},
    "tirmidhi": {"ت", "ع", "4"}, "nasai": {"س", "ع", "4"}, "ibnmajah": {"ق", "ع", "4"},
}


# ------------------------------------------------------------ display name
# Ibn Hajar spells out hard names ("بفتح المعجمة وسكون الزاي", "بنون وفاء مصغر"); the notes are kept
# with the entry and shown on request, but a name on screen reads better without them.
_NOTE_START = re.compile(
    r"^[بو]?(?:بتقديم|بتأخير|تقديم|تأخير|بالضم|بالفتح|بالكسر|بالسكون|الضم|الفتح|الكسر|همزة|بهمزة|الهمزة|ياء|فتح|ضم|كسر|سكون|تشديد|تخفيف|التشديد|التخفيف|تثقيل|التثقيل|الموحدة|موحدة|المعجمة|معجمة|معجمتين|"
    r"المهملة|مهملة|مهملتين|مهملات|التحتانية|تحتانية|الفوقانية|فوقانية|المثناة|مثناة|المثلثة|مثلثة|نون|النون|"
    r"راء|الراء|زاي|الزاي|فاء|الفاء|قاف|القاف|جيم|الجيم|حاء|خاء|دال|ذال|سين|شين|صاد|ضاد|طاء|ظاء|عين|غين|"
    r"كاف|لام|ميم|هاء|واو|ياء|مصغر|مصغرا|مكبر|بالتصغير|بالتكبير|بوزن|بلفظ|وزن)$")
_NOTE_WORDS = re.compile(
    r"^(?:و|ثم|بعدها|قبلها|آخره|وآخره|أوله|ثانيه|ثالثه|الأولى|الثانية|خفيفة|ثقيلة|مفتوحة|مضمومة|مكسورة|ساكنة|"
    r"بعد|على|المشهور|الصحيح|وقيل|ويقال|أو|مثلها|كذلك|مخففة|مشددة|المضمومة|المفتوحة|المكسورة|الساكنة|"
    r"الخفيفة|الثقيلة|المشددة|المخففة|المثقلة|الأخيرة|الأخرى|مضمومة|مفتوحة|مكسورة|مثقلة)$")


def display_name(name: str) -> str:
    out, skipping = [], False
    for word in name.split():
        if _NOTE_START.match(word):
            skipping = True
            continue
        if skipping:
            if word in ("بن", "ابن", "أبو", "أبي", "أم", "بنت") or (word.startswith("ال") and not _NOTE_START.match(word)
                                                                      and not _NOTE_WORDS.match(word)):
                skipping = False
            else:
                continue
        out.append(word)
    return " ".join(out)


def short_name(name: str, words: int = 4) -> str:
    """The first words of a name for a list or a bar, never ending on a dangling "بن" / "بنت"."""
    parts = name.split()[:words]
    while parts and parts[-1] in ("بن", "بنت", "ابن", "أبو", "أبي", "أم"):
        parts.pop()
    return " ".join(parts)
