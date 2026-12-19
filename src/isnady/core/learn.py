"""Learn (G7) and the glossary (S1): the terms of hadith and its sciences, written for isnady with their
classical sources — each with its Arabic, its reading, a one-sentence definition (for hover) and a longer one, in
English, Turkish and Arabic, and since 2026-12-19 in the other interface languages too. Qt-free; the GUI, the
hover texts and `iy term` read it here."""

import json
from functools import lru_cache
from importlib import resources

from isnady.core.normalize import normalize

# the glossary's languages, each by its own name, in the order of the interface languages (Arabic, Turkish, English
# first): every interface language with a translation of the terms (Bayram, 2026-12-19: "Learn kısmında neden sadece
# 3 dil var?"). A term keeps its English, Turkish and Arabic names under "en", "tr", "ar" as before; the names in the
# other languages are under "name" (a term's "id" is its key, so Indonesian could not sit beside it).
LANGUAGES = {"ar": "العربية", "tr": "Türkçe", "en": "English", "de": "Deutsch", "fr": "Français", "es": "Español",
             "pt": "Português", "ru": "Русский", "id": "Bahasa Indonesia", "ms": "Bahasa Melayu", "ur": "اردو",
             "bn": "বাংলা", "fa": "فارسی", "az": "Azərbaycan türkcəsi", "uz": "Oʻzbekcha"}
FIRST = ("en", "tr", "ar")
# grade groups of core.grades → the term that explains them
GROUP_TERM = {4: "sahih", 3: "hasan", 2: "daif", 1: "daif", 0: "mawdu"}


@lru_cache(maxsize=1)
def _data() -> dict:
    path = resources.files("isnady") / "assets" / "learn" / "terms.json"
    return json.loads(path.read_text(encoding="utf-8"))


def categories() -> dict:
    return _data()["categories"]


def terms() -> list[dict]:
    return _data()["terms"]


def get(term_id: str) -> dict | None:
    return next((t for t in terms() if t["id"] == term_id), None)


def _lang(lang: str | None) -> str:
    """The glossary's language: the one asked for, else the interface language, else English (a language the
    glossary has no text in falls back to English, term by term)."""
    if lang:
        return lang
    from isnady.core import i18n

    return i18n.language()


def name(term: dict, lang: str | None = None) -> str:
    code = _lang(lang)
    return (term[code] if code in FIRST else term.get("name", {}).get(code)) or term["en"]


def category(key: str, lang: str | None = None) -> str:
    """A category's name in a language, English where it has none."""
    names = categories()[key]
    return names.get(_lang(lang)) or names["en"]


def text(term: dict, part: str, lang: str | None = None) -> str:
    """term's "short" or "long" text in a language, English where it has none yet."""
    return term[part].get(_lang(lang)) or term[part].get("en", "")


def search(text: str, lang: str = "en") -> list[dict]:
    """Terms whose name (in any of the glossary's languages) or definition contains the words — names first."""
    words = normalize(text).split()
    if not words:
        return terms()
    hits = []
    for t in terms():
        names = normalize(" ".join([t[c] for c in FIRST] + list(t.get("name", {}).values())
                                   + [t["id"].replace("_", " ")]))
        body = normalize(" ".join(list(t["short"].values()) + list(t["long"].values())))
        if all(w in names for w in words):
            hits.append((0, t))
        elif all(w in names or w in body for w in words):
            hits.append((1, t))
    return [t for _r, t in sorted(hits, key=lambda h: h[0])]


def short(term_id: str, lang: str | None = None) -> str:
    t = get(term_id)
    return f"{name(t, lang)} ({t['ar']}): {text(t, 'short', lang)}" if t else ""


def for_group(group: int | None, lang: str | None = None) -> str:
    """The hover text of a grade group (sahih, hasan, da'if, very weak, fabricated)."""
    return short(GROUP_TERM[group], lang) if group in GROUP_TERM else ""
