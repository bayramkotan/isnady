"""The two languages of isnady (L1): the interface, and the content.

  interface  the language of the window (menus, pages, explanations — core.i18n, I1), the Latin reading of every
             Arabic name (Musaddad b. Musarhad in English and the other languages, Müsedded b. Müserhed in
             Turkish) and the language of the glossary (Learn: English or Turkish so far).
  content    the languages the hadith texts are shown in — Arabic, Turkish, English, … as imported. Empty: every
             language imported. A text that matches a search is shown whatever its language.

Qt-free, like all of isnady.core: the window and the command line read the same two settings.
"""

from isnady import config
from isnady.core.i18n import LANGUAGES

UI_LANGUAGES = {code: own for code, (own, _english, _rtl) in LANGUAGES.items()}


def ui_language() -> str:
    value = config.get("view.ui_language")
    return value if value in UI_LANGUAGES else "en"


def set_ui_language(code: str) -> None:
    config.set("view.ui_language", code)


def content_languages() -> list[str]:
    """The languages chosen for the texts; [] means all."""
    return [part for part in str(config.get("view.content_languages") or "").split(",") if part]


def set_content_languages(languages: list[str]) -> None:
    config.set("view.content_languages", ",".join(languages))
    config.state_forget("reader.languages.")      # every book follows the new choice


# with no order chosen: Turkish, then English, then the rest A to Z — Arabic always first (2026-12-17: "Dil ve arayüzde
# her zaman Arapça başta olacak! Türkçeden de İngilizceden de; 2. sıra Türkçe ve 3. sıra İngilizce")
DEFAULT_ORDER = ["Turkish", "English"]


def order() -> list[str]:
    """The languages after Arabic in the order chosen (Bayram, 2026-10-24: "Dilleri (Arapca disinda) yerlerini
    duzenleyebilmemiz lazim"); none chosen: Turkish, English, then A to Z."""
    chosen = [part for part in str(config.get("view.language_order") or "").split(",") if part and part != "Arabic"]
    return chosen or list(DEFAULT_ORDER)


def set_order(languages: list[str]) -> None:
    config.set("view.language_order", ",".join(languages))


def rank(language: str, chosen: list[str] | None = None) -> tuple:
    """The sort key of a language: Arabic first, then those in the order chosen, then the rest A to Z."""
    if language == "Arabic":
        return (0, 0, "")
    chosen = order() if chosen is None else chosen
    if language in chosen:
        return (1, chosen.index(language), "")
    return (2, 0, language or "")


def sort(languages) -> list[str]:
    """The languages in the order they are shown: Arabic, then the order chosen, then A to Z."""
    chosen = order()
    return sorted(languages, key=lambda lang: rank(lang, chosen))


def shows(language: str) -> bool:
    chosen = content_languages()
    return not chosen or language in chosen


def folds() -> bool:
    """Texts in languages not chosen: folded behind an arrow on each hadith (True), or left out (False)."""
    return config.get("view.other_languages") != "omit"


def set_folds(on: bool) -> None:
    config.set("view.other_languages", "fold" if on else "omit")
