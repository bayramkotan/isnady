"""The Prophet's words in a hadith, as its text gives them (0.8.60; isnady-mobile 0.4.46).

Bayram, 2027-01-02: "hadisleri aratirken ve gosterirken, once … Peygamber sav'in orada ne dedigi (sadece ne dedigi)
gosterilsin guzel puntolarla"; "Bir sayfaki gibi Hz Peygam sav buyurdu:.... gibi olacak hepsi. Basinca normal bizim
arapca ve cevirisi (yani full, tam) gelecek"; "peki desktop icinde aynisini yapabilir miyiz?"

A result whose text gives his words shows them alone under "The Prophet ﷺ said", in larger type; opened, the
hadith shows its full Arabic and translation as before. The words are taken as they are, not a letter changed:

* from a translation: his name, a verb of saying and the words between quotation marks, or after the colon to the
  end of the text; nothing when he is spoken to or asked, when a Companion speaks, when the words bless him;
* for an Arabic reader from the Arabic itself: after the words of the chain naming him, between its quotation marks,
  harakat and all;
* only words with a message of their own: not a greeting, not an answer that needs its question, not a question,
  not words to one person there, not a few words.

The same rules as isnady-mobile's ui/app.js (prophetSaid, messageOf, prophetSaidAr) and isnady-rs's said.rs.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_L = r"[^\W\d_]"                     # a letter (\p{L})

NAMES = {
    "English": r"(?:[Tt]he Prophet|Allah'?s (?:Messenger|Apostle)|Messenger of Allah|Apostle of Allah|Allah's Messenger)",
    "Turkish": r"(?:Peygamber|Res[uû]lull[aâ]h|Ras[uû]lull[aâ]h|Neb[iî]yy-i M[üu]kerrem|Neb[iî]|Hz\. Muhammed|"
               r"All[aâ]h Res[uû]l[üu]|All[aâ]h['`’][ıi]n Res[uû]l[üu]|All[aâ]h['`’][ıi]n El[çc]isi)",
    "French": r"(?:Proph[eè]te|Messager d'Allah|Envoy[ée] d'Allah)",
    "German": r"(?:Prophet|Gesandte[rn]? Allahs)",
    "Spanish": r"(?:Profeta|Mensajero de (?:Allah|Al[aá]))",
    "Indonesian": r"(?:Nabi|Rasulullah|Rasul Allah)",
    "Malay": r"(?:Nabi|Rasulullah)",
    "Russian": r"(?:Пророк|Посланник Аллаха)",
    "Bosnian": r"(?:Poslanik|Vjerovjesnik|Allahov Poslanik)",
}
VERBS = {
    "English": r"\b(?:said|says|saying|say|replied|answered|stated|declared)\b",
    "French": r"\b(?:dit|a dit|dire|disant|répondit|déclara)\b",
    "German": r"\b(?:sagte|sagen|spricht|sprach|antwortete)\b",
    "Spanish": r"\b(?:dijo|decir|diciendo|respondió|afirmó)\b",
    "Indonesian": r"\b(?:bersabda|berkata|menjawab)\b",
    "Malay": r"\b(?:bersabda|berkata|menjawab)\b",
    "Russian": r"(?:сказал|говорил|ответил)",
    "Bosnian": r"\b(?:rekao|reče|kaže|odgovorio)\b",
    "Turkish": r"(?:buyur|dedi|demi[sş]|s[oö]yle|[sş][oö]yle)",
}
_QUOTE = {k: re.compile(v + r"([^\"“”«»„]{0,110}?)[\"“«„]([^\"“”«»„]{12,700})[\"”»“]") for k, v in NAMES.items()}
_COLON = {k: re.compile(v + r"([^\"“”«»„:]{0,110}?):\s*") for k, v in NAMES.items()}
# a quotation mark opened and never closed: the words run to the end of the text (0.8.60; al-Bukhari 1 in Turkish and
# in English: "… söylediğini duydum: "Ameller niyetlere göredir … Tekrar: 54 …", "… saying, "The reward of deeds …")
_OPEN = {k: re.compile(v + r"([^\"“”«»„]{0,110}?)[\"“«„]") for k, v in NAMES.items()}
_VERB = {k: re.compile(v, re.IGNORECASE) for k, v in VERBS.items()}
# his name with the blessing inside the words: someone else speaking of him
_BLESSED = {k: re.compile(v + r"\s*\(?\s*(?:ﷺ|s\.a\.v|s\.a\.w|sallall|shallall|aleyhi|alaihi|pbuh)", re.IGNORECASE)
            for k, v in NAMES.items()}

_NOT = re.compile(rf"(?<!{_L})(?:asked|ask|a man|someone|people|they|Bedouin|sordu|sordum|soruldu|sorulunca|dedim|"
                  rf"dedik|bir adam|biri|kad[ıi]n|demanda|fragte|preguntó|bertanya|спросил|спросили|upita|upitao)"
                  rf"(?!{_L})", re.IGNORECASE)
_NOT_EN = re.compile(r"\b(?:I|We|we)\b")
# he was spoken to, not speaking
_TO_BEFORE = re.compile(rf"(?<!{_L})(?:to|came to|went to|with|asked|told|upon|from|of|about|wife of|au|à|auprès du|"
                        rf"épouse du|kepada|kepadanya|isteri|istri|к|ко|жена)\s+$", re.IGNORECASE)
# (0.8.60: "Allah Resulü'nün … söylediğini duydum" is his own: the Turkish genitive names the speaker; with "yanına",
# "huzuruna" after it he is gone to)
_TO_AFTER = re.compile(rf"^(?:['’]?(?:e|a|ye|ya|den|dan|ten|tan)(?!{_L})|(?:['’]?(?:n?in|n?ın|n?un|n?ün)(?!{_L}))?"
                       rf"\s*(?:yan[ıi]na|huzuruna|geldi|gelip|came|went|vint|alla|datang|пришёл|пришел))", re.IGNORECASE)
_CALL = re.compile(r"^\s*(?:O |Oh |Ey |Ya |Yâ |Wahai |Ô |О |Muhammad|Muhammed|Мухаммад)")
_CAME = re.compile(rf"(?<!{_L})(?:came|went|wife|vint|épouse|datang|kepada|isteri|istri|geldi|gelip|han[ıi]m[ıi]|"
                   rf"zevcesi|пришёл|пришел|жена)(?!{_L})", re.IGNORECASE)
_HE_SAID = re.compile(rf"(?<!{_L})(?:ia|dia) berkata", re.IGNORECASE)
_STOP = re.compile(r"[.!?]\s")
_BLESS_Q = re.compile(r"^\s*(?:\(?\s*(?:s\.?a\.?v\.?|a\.?s\.?|ﷺ|saw|s\.a\.w\.?|pbuh)\s*\)?|(?:Sallallahu|Sallallâhu|"
                      r"shallallahu|sallallahu|salla Allahu)[^\"“«„:,.]{0,40}?(?:Sellem|wasallam|wa sallam|wasalam))",
                      re.IGNORECASE)
_BLESS_C = re.compile(r"^\s*(?:\(?\s*(?:s\.?a\.?v\.?|a\.?s\.?|ﷺ|saw|s\.a\.w\.?|pbuh)\s*\)?|\(?(?:Sallallahu|"
                      r"Sallallâhu|shallallahu|sallallahu|salla Allahu)[^\"“«„:,.]{0,40}?(?:Sellem|wasallam|"
                      r"wa sallam|wasalam)\)?)", re.IGNORECASE)
_PARENS = re.compile(r"\([^()]*\)")
_TR_AFTER = re.compile(r"^\s*(?:diye\s+)?(?:buyur|dedi|demi[sş])", re.IGNORECASE)
_BARE_REPEAT = re.compile(r"\s*Tekrar:\s*$")
_NOTE = re.compile(r"\s*(?:Tekrar|Diğer tahric|Fethu'l-Bari)[\s\S]*$", re.IGNORECASE)
_QUOTES = re.compile(r"[\"“”«»„]")
_OTHER_SPEAKS = re.compile(rf"(?<!{_L})(?:dedi|dedim|sordu|cevap verdi|said|asked|replied|a dit|demanda|berkata|"
                           rf"bertanya|сказал|спросил)(?!{_L})", re.IGNORECASE)

SHORT = 40
_REPLY = re.compile(rf"^\s*(?:hay[ıi]r|evet|merhaba|ho[sş] ?geldin|peki|no|yes|nay|welcome|non|oui|bienvenue|nein|ja|"
                    rf"willkommen|tidak|bukan|ya|iya|selamat datang|нет|да|добро пожаловать|ne|da|dobrodošl|jo|po|"
                    rf"mirë se|as-?salamu|assalamu|es-?sel[aâ]mu|essel[aâ]mu|sel[aâ]m[üu]n)(?!{_L})", re.IGNORECASE)
# words the translator cut short (0.8.60): "… the rest of the hadith is the same"
_CUT_SHORT = re.compile(r"rest of the hadith|the hadith is the same|same as (?:above|the previous)|"
                        r"hadisin (?:geri kalan|devam|kalan)|(?:geri kalan|kalan)ı (?:aynı|aynen)|"
                        r"la suite du hadith|reste du hadith|остальн\w* (?:часть )?хадис", re.IGNORECASE)
_ASKED = re.compile(r"[?؟]\s*[\"”»]?\s*$")
_VOCATIVE = re.compile(r"(?:^|[\s,(])(?:O|Oh|ô|Ô|ey|Ey|ya|Ya|yâ|Yâ|wahai|Wahai|о|О)\s+[`'‘’]?(" + _L + ")")

# the Arabic: after "قال رسول الله صلى الله عليه وسلم" (or النبي, نبي الله), between its quotation marks
_AR_MARKS = "[\u064B-\u065F\u0670\u0640\u200f\u200e]*"


def _ar_loose(w: str) -> str:
    return "".join(r"\s+" if ch == " " else re.escape(ch) + _AR_MARKS for ch in w)


_AR_NAME = "(?:" + "|".join(_ar_loose(w) for w in ("رسول الله", "النبي", "نبي الله")) + ")"
_AR_BLESS = r"(?:\s*(?:صلى الله عليه وسلم|ﷺ|عليه السلام))?"
_AR_SAID = re.compile(_AR_NAME + _AR_BLESS + r"[^\"«»]{0,40}?(?:" + "|".join(_ar_loose(w) for w in ("قال", "يقول", "فقال"))
                      + r")[^\"«»]{0,12}?[\"«]([^\"«»]{10,900})[\"»]")
# the Arabic's only quotation mark opened and never closed: his words to the end of the text (al-Bukhari 1)
_AR_OPEN = re.compile(_AR_NAME + _AR_BLESS + r"[^\"«»]{0,40}?(?:" + "|".join(_ar_loose(w) for w in ("قال", "يقول", "فقال"))
                      + r")[^\"«»]{0,12}?[\"«]")
_AR_MARKS_ALL = re.compile(r"[\"«»]")
_AR_STRIP = re.compile("[\u064B-\u065F\u0670\u0640\u200f\u200e]")
_AR_TO = re.compile(r"(?:إلى|الى|سأل|سألت|سألنا|قلت|قالوا|قال رجل)\s*$")
_AR_REPLY = re.compile(r"^(?:نعم|مرحبا|بلى)(?![\u0621-\u064A])")
# words to one person there ("يا عائشة …"), not to the people or the believers; an answer "لا ." that needs its question
_AR_CALL = re.compile(r"^يا\s+(?!أيها|ايها|معشر|عباد|بني|أمة|امة|أهل|اهل|الناس)")
_AR_NO = re.compile(r"^لا\s*[.،,؛]")


@dataclass(frozen=True)
class Said:
    text: str                 # his words, as the text gives them
    direction: str            # "rtl" or "ltr", as the text's
    language: str             # the language of the text they come from
    arabic: bool = False      # from the Arabic text


# Python's re takes "İ" for an "i" when the case is ignored ("SAİD" would be "said"); isnady-rs and the phone do not:
# the rules read the text with it as another letter, one for one, and the words are cut from the text as it is
_SAFE = str.maketrans({"İ": "Ɨ"})


def _bare(w: str) -> str:
    return _AR_STRIP.sub("", w)


def _from_translation(texts) -> Said | None:
    for x in texts or []:
        lang, original = getattr(x, "language", ""), getattr(x, "text", "") or ""
        if lang not in NAMES or not original:
            continue
        direction = getattr(x, "direction", "ltr")
        text = original.translate(_SAFE)
        for m in _QUOTE[lang].finditer(text):
            rest = _BLESS_Q.sub("", m.group(1), count=1)
            between = _PARENS.sub(" ", rest)
            words = m.group(2)
            if (_TO_BEFORE.search(text[max(0, m.start() - 16):m.start()]) or _TO_AFTER.search(rest)
                    or _CALL.search(words)):
                continue
            if _CAME.search(between) or _HE_SAID.search(between):
                continue
            if _NOT.search(between) or (lang == "English" and _NOT_EN.search(between)) or _STOP.search(between):
                continue
            after = text[m.end():m.end() + 28]
            if not (_VERB[lang].search(between) or (lang == "Turkish" and _TR_AFTER.search(after))):
                continue
            if _BLESSED[lang].search(words):
                continue
            trimmed = words.strip()
            if re.search(r"[,:;]\s*$", words) or (re.search(r"['‘’]\s*$", trimmed)
                                                  and not re.search(r"['‘’]", trimmed[:-1])):
                continue
            return Said(original[m.start(2):m.end(2)].strip(), direction, lang)
        for m in _OPEN[lang].finditer(text) if len(_QUOTES.findall(text)) == 1 else ():
            tail = text[m.end():]
            rest = _BLESS_Q.sub("", m.group(1), count=1)
            between = _PARENS.sub(" ", rest)
            cut = _NOTE.sub("", _BARE_REPEAT.sub("", tail, count=1), count=1)
            words = cut.strip()
            if (_VERB[lang].search(between) and not _NOT.search(between)
                    and not (lang == "English" and _NOT_EN.search(between)) and not _STOP.search(between)
                    and not _CAME.search(between) and not _HE_SAID.search(between)
                    and not _TO_BEFORE.search(text[max(0, m.start() - 16):m.start()]) and not _TO_AFTER.search(rest)
                    and not _CALL.search(words) and 12 <= len(words) <= 600
                    and not _BLESSED[lang].search(words) and not _OTHER_SPEAKS.search(words)):
                return Said(original[m.end():m.end() + len(cut)].strip(), direction, lang)
        best = None
        for c in _COLON[lang].finditer(text):
            rest = _BLESS_C.sub("", c.group(1), count=1)
            between = _PARENS.sub(" ", rest)
            cut = _NOTE.sub("", _BARE_REPEAT.sub("", text[c.end():], count=1), count=1)
            words = cut.strip()
            if (_VERB[lang].search(between) and not _NOT.search(between)
                    and not (lang == "English" and _NOT_EN.search(between)) and not _STOP.search(between)
                    and not _TO_BEFORE.search(text[max(0, c.start() - 16):c.start()]) and not _TO_AFTER.search(rest)
                    and not _CALL.search(words) and 12 <= len(words) <= 600 and not _QUOTES.search(words)
                    and not _BLESSED[lang].search(words) and not _OTHER_SPEAKS.search(words)):
                best = original[c.end():c.end() + len(cut)].strip()
        if best:
            return Said(best, direction, lang)
    return None


def message_of(said: Said | None) -> Said | None:
    """Only words with a message of their own (Bayram, 2027-01-02: "merhaba hosgeldiniz demis … ya da birilerine cevap
    vermis: hayir vermezsin … Cunku bunlarda bir mesaj yok")."""
    if said is None:
        return None
    w = said.text.strip().translate(_SAFE)
    if len(w) < SHORT or _REPLY.search(w) or _ASKED.search(w) or _CUT_SHORT.search(w):
        return None
    if any(m.group(1).isupper() for m in _VOCATIVE.finditer(w)):
        return None                   # words to one person there ("Release him, O 'Umar!")
    return said


def from_arabic(texts) -> Said | None:
    """His words from the Arabic text itself, for an Arabic reader."""
    for x in texts or []:
        text = getattr(x, "text", "") or ""
        if getattr(x, "language", "") != "Arabic" or not text:
            continue
        for m in _AR_SAID.finditer(text):
            if _AR_TO.search(_bare(text[max(0, m.start() - 14):m.start()])):
                continue
            w = m.group(1).replace("\u200f", "").replace("\u200e", "").strip()
            b = _bare(w)
            if len(b) < 25 or _AR_REPLY.search(b) or _AR_CALL.search(b) or _AR_NO.search(b) or "صلى الله عليه وسلم" in b:
                continue
            return Said(w, "rtl", "Arabic", True)
        if len(_AR_MARKS_ALL.findall(text)) == 1:
            for m in _AR_OPEN.finditer(text):
                if _AR_TO.search(_bare(text[max(0, m.start() - 14):m.start()])):
                    continue
                # a book that closes the words with "}" (Bulugh al-Maram) and adds "متفق عليه" after them
                w = text[m.end():].split("}")[0].replace("\u200f", "").replace("\u200e", "").strip()
                b = _bare(w)
                if (len(b) < 25 or len(w) > 900 or _AR_REPLY.search(b) or _AR_CALL.search(b) or _AR_NO.search(b)
                        or "صلى الله عليه وسلم" in b):
                    continue
                return Said(w, "rtl", "Arabic", True)
    return None


# the interface language → the language of the translation read first
READER = {"tr": "Turkish", "en": "English", "fr": "French", "de": "German", "es": "Spanish", "id": "Indonesian",
          "ms": "Malay", "ru": "Russian", "bs": "Bosnian"}


def of(texts, ui_language: str = "en") -> Said | None:
    """The Prophet's words of a hadith for a reader of ui_language: from the Arabic for an Arabic reader, else from
    the translations — the one in the reader's own language alone when the hadith has it, else the English, else the
    others in the order given (a Turkish reader is not shown his words in English or Russian beside a Turkish text
    that gives none); None when the text gives none with a message of its own."""
    code = (ui_language or "").split("-")[0]
    if code == "ar":
        return from_arabic(texts)
    own = READER.get(code, "English")
    rank = {own: 0, "English": 1}
    shown = [x for x in texts or [] if getattr(x, "language", "") != "Arabic"]
    shown.sort(key=lambda x: rank.get(getattr(x, "language", ""), 2))
    # 0.8.61 (Bayram, 2027-01-02: "turkce aradim ve ingilizce … cikti ki Turkcesi var zaten icinde"): the reader's
    # own language alone when the hadith has it — no English words beside a Turkish text that gives none
    if shown:
        best = rank.get(getattr(shown[0], "language", ""), 2)
        if best < 2:
            shown = [x for x in shown if rank.get(getattr(x, "language", ""), 2) == best]
    for x in shown:                   # the first translation whose words carry a message of their own
        said = message_of(_from_translation([x]))
        if said is not None:
            return said
    return None


def tier(has_words: bool, sahih: bool) -> int:
    """0 his words in a sahih hadith, 1 his words, 2 a sahih hadith, 3 the rest (0.8.61; Bayram, 2027-01-02: "oncelik
    olarak peygamberin soyledikleri ve sahih hadis, sonra peygamber sav soyledikleri yoksa sahih hadis")."""
    return (0 if sahih else 1) if has_words else (2 if sahih else 3)


def first(results: list, ui_language: str = "en", texts=lambda r: r.texts, sahih=lambda r: False) -> list:
    """The results in four groups, each in the order found: his words in a sahih hadith, his words, a sahih hadith,
    the rest (Bayram, 2027-01-02: "once o zaman peygamber sav'in sozu varsa oncelik verelim"; 0.8.61 with sahih)."""
    keys = [tier(of(texts(r), ui_language) is not None, bool(sahih(r))) for r in results]
    return [r for _, r in sorted(zip(keys, results), key=lambda p: p[0])]
