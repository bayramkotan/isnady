"""Search page: hadith text search over every imported edition, and the people of hadith.

The drop-down before the search field chooses what is searched (S3): Hadith (the default), Narrators (both
traditions) or Scholars. All matching logic is in isnady.core (search, narrators.find, scholars.search); this page
only collects the query, calls the core and renders the results as cards.
"""

import dataclasses
import html
import sqlite3

from PySide6.QtCore import QThread, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from isnady import config
from isnady.core import books as core_books
from isnady.core import grades as core_grades
from isnady.core import isnad as core_isnad
from isnady.core import narrators as core_narrators
from isnady.core import recent as core_recent
from isnady.core import repeats as core_repeats
from isnady.core import said as core_said
from isnady.core import search as core
from isnady.data import db
from isnady.gui import theme
from isnady.gui.chain_widgets import ChainStrip
from isnady.gui.widgets import BookPicker, FlowLayout, GradePicker, LanguagePicker, TextBlock, expanding_width_policy
from isnady.core import titles
from isnady.core.i18n import N_, n_, tr

PAGE_SIZE = 25
FIRST_BATCH = 4     # cards shown at once; the rest follow in small batches
NEXT_BATCH = 1       # one card at a time after the first ones: each holds the window ~0.1 s (PERF3)
MODE_LABELS = (("all", N_("All words")), ("any", N_("Any word")), ("phrase", N_("Exact phrase")),
               ("meaning", N_("By meaning (AI)")))
EXAMPLES = ("النيات", "الصلاة", "niyet", "komşu")
KINDS = (("hadith", N_("Hadith")), ("narrators", N_("Narrators")), ("scholars", N_("Scholars")))
KIND_TEXT = {   # placeholder, start-page title, start-page lead, examples
    "hadith": (N_("Search the hadith: a word or phrase in Arabic, Turkish or English (? an unknown letter, * any letters)"), N_("Search the hadith"), "",
               EXAMPLES),
    "narrators": (N_("Search the narrators by name: Arabic, English or Turkish spelling"), N_("Search the narrators"),
                  N_("Every narrator of both traditions — Ibn Hajar's Taqrib for the Sunni books, al-Najashi's Rijal for "
                     "the Shia books — by any part of his name. Names are matched by their letters, without vowels or "
                     "diacritics, so “Abu Hurayra”, “Ebû Hüreyre” and أبو هريرة all find him. Try one of these:"),
                  ("Abu Hurayra", "الزهري", "Ibn Umar", "Âişe", "Zurara")),
    "scholars": (N_("Search the scholars of hadith: a name or a book"), N_("Search the scholars"),
                 N_("The compilers of the books, the scholars who graded their hadith and the critics of narrators — "
                    "by name in any spelling, or by the title of a work. Try one of these:"),
                 ("Buhârî", "Albani", "ابن حجر", "Riyad al-Salihin")),
}
# whose word a report is (2026-12-21: "Peygamber sav'in söylediği bir söz varsa bu tabii ki hadis olarak
# değerlendirilecek"): the Prophet's ﷺ, in whatever book it stands, or a Companion's or a Follower's
WORDS = (("", N_("All reports")), ("hadith", N_("Hadith")), ("athar", N_("Athar")))
TRADITIONS = (("", N_("Both traditions")), ("sunni", N_("Sunni")), ("shia", N_("Shia")))


def _highlight(text: str, spans: list[tuple[int, int]], gilt: str) -> str:
    out, last = [], 0
    for a, b in spans:
        out.append(html.escape(text[last:a]))
        out.append(f"<span style='background-color:{gilt}'>{html.escape(text[a:b])}</span>")
        last = b
    out.append(html.escape(text[last:]))
    return "".join(out)


def _label(text: str = "", name: str = "", wrap: bool = False, selectable: bool = False) -> QLabel:
    from isnady.gui.widgets import WrapLabel

    label = WrapLabel(text) if wrap else QLabel(text)
    if name:
        label.setObjectName(name)
    label.setWordWrap(wrap)
    if wrap:
        label.setSizePolicy(expanding_width_policy())
    if selectable:
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


def _more_languages(conn, imported: list[str]) -> list[str]:
    """Languages the imported books have in isnady's catalog (isnady-data) that are not imported here."""
    from isnady.core import catalog

    keys = {r[0] for r in conn.execute("SELECT key FROM collections")}
    have = set(imported)
    out: list[str] = []
    try:
        entries = catalog.builtin_entries()
    except Exception:              # no catalog: nothing to offer
        return []
    for e in entries:
        if getattr(e, "book", None) in keys:
            for code in getattr(e, "languages", None) or []:
                name = catalog.language_label(code)
                if name not in have and name not in out:
                    out.append(name)
    return out


def text_block(hadith_id: int, text) -> tuple:
    """The key of one text of a card for Read aloud: its speaker, and what the card's speaker lights while it reads
    it."""
    return (hadith_id, "text", text.edition_key, text.language)


def _arabic_first(texts) -> list:
    """The texts of a card in the order they are read: the Arabic, then the translations as they are shown."""
    return [x for x in texts if x.language == "Arabic"] + [x for x in texts if x.language != "Arabic"]


def _matn(arabic: str, chains) -> str:
    """The Arabic without its chain: from where the longest chain the text begins with ends (core.isnad.split_text);
    the whole text when no chain is found in it."""
    best = ""
    for c in chains or []:
        head, rest = core_isnad.split_text(arabic, c.get("raw") or "")
        if head and rest.strip() and len(head) > len(best):
            best = head
    return arabic[len(best):].strip(" ،,:.؛") if best else arabic


def _text_part(result, text, chains) -> tuple:
    """(language, words, block) of one text: a Turkish one without its bare "Tekrar:", the Arabic without its chain
    when Preferences → Read aloud says so (voice.card.arabic)."""
    words = core_repeats.strip_bare(text.text) if text.language == "Turkish" else text.text
    if text.language == "Arabic" and str(config.get("voice.card.arabic")) == "matn":
        words = _matn(words, chains)
    return (text.language, words, text_block(result.hadith_id, text))


def _chain_parts(result, chains, people) -> list:
    """The chain read aloud: each chain once in Arabic as the book gives it, then in the words of the card's
    languages isnady says chains in (Turkish, English), as Preferences → Read aloud says (voice.card.chain)."""
    drawn = [c for c in chains or [] if c.get("links")]
    how = str(config.get("voice.card.chain"))
    block = (result.hadith_id, "chain")
    out = []
    if how in ("both", "arabic"):
        for raw in dict.fromkeys((c.get("raw") or "").strip(" ،,") for c in drawn):
            if raw:
                out.append(("Arabic", raw, block))
    if how in ("both", "words"):
        for language in dict.fromkeys(x.language for x in result.texts):
            code = core_isnad.CHAIN_LANGUAGES.get(language)
            if not code:
                continue
            said = " ".join(w for w in (core_isnad.chain_in_words(c, code, people) for c in drawn) if w)
            if said:
                out.append((language, said, block))
    return out


class SaidPanel(QFrame):
    """The Prophet's words at the head of a card (0.8.60; isnady-mobile 0.4.46; Bayram, 2027-01-02: "Bir sayfaki gibi Hz
    Peygam sav buyurdu:.... gibi olacak hepsi. Basinca normal bizim arapca ve cevirisi (yani full, tam) gelecek";
    "peki desktop icinde aynisini yapabilir miyiz?" … "cok guzel gosterelim"): under a gilt rosette and "The Prophet ﷺ
    said", his words alone as the text gives them, in a larger reading type, on a gilt-washed leaf with a gold rule on
    the side the words start. A click opens the whole hadith under it."""

    def __init__(self, said: core_said.Said, on_click=None, parent=None, on_share=None) -> None:
        super().__init__(parent)
        from isnady.gui.ornaments import Rosette

        rtl = said.direction == "rtl"
        self.setObjectName("SaidPanelRtl" if rtl else "SaidPanel")
        self._on_click = on_click
        if on_click is not None:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr("His words as this hadith's text gives them, not a letter changed.") + "\n"
                        + tr("Click: the whole hadith, its Arabic and its translation"))
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 14, 22, 16)
        box.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(8)
        who = _label(tr("The Prophet ﷺ said"), "SaidWho")
        who.setFont(theme.reading_font(12.5, bold=True, scaled=True))
        if rtl:
            head.addStretch(1)
            head.addWidget(who)
            head.addWidget(Rosette(), 0, Qt.AlignmentFlag.AlignVCenter)
        else:
            head.addWidget(Rosette(), 0, Qt.AlignmentFlag.AlignVCenter)
            head.addWidget(who)
            head.addStretch(1)
        box.addLayout(head)
        script = config.script_for_language(said.language, said.direction)
        words = html.escape(said.text)
        words = f"«{words}»" if rtl else f"“{words}”"
        # the larger type needs less room between its lines than the texts (a share of the face's own line spacing)
        lead = theme.script_line_height(script) if script == "arabic" else 100
        style = f"line-height:{lead}%;color:{theme.script_color(script)}"
        font = theme.script_font(script, factor=1.15 if script == "arabic" else 1.42)
        if rtl:
            body = TextBlock(f"<div dir='rtl' align='right' style='{style}'>{words}</div>", font, rtl=True)
        else:
            body = TextBlock(f"<div style='{style}'>{words}</div>", font)
        body.setObjectName("SaidWords")
        box.addWidget(body)
        if on_share is not None:
            # Share under his words: the share window on them, from the list, the card left as it is (0.8.61; Bayram,
            # 2027-01-02: "aramada Peygamber sav'in soylediklerinin asagisinda paylas butonu olacak sirin bir sekilde,
            # direk oradan o sozu paylasacak … icine girmesine gerek kalmadan")
            share = QPushButton("⤴  " + tr("Share"))
            share.setObjectName("SaidShare")
            share.setCursor(Qt.CursorShape.PointingHandCursor)
            share.setToolTip(tr("Share as a picture…"))
            share.clicked.connect(lambda _c=False: on_share())
            foot = QHBoxLayout()
            if rtl:
                foot.addWidget(share)
                foot.addStretch(1)
            else:
                foot.addStretch(1)
                foot.addWidget(share)
            box.addLayout(foot)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt name)
        if self._on_click is not None and event.button() == Qt.MouseButton.LeftButton:
            self._on_click()
            event.accept()
            return
        super().mousePressEvent(event)


class ResultCard(QFrame):
    def __init__(self, result: core.SearchResult, chain: dict | None = None, open_chain=None,
                 people: dict | None = None, score: float | None = None, related: list | None = None,
                 open_book=None, folded: list | None = None, chains: list | None = None,
                 on_person=None, on_name=None, on_end=None, on_languages=None, on_export=None,
                 verses: list | None = None, on_verse=None, verdict: dict | None = None, on_share=None,
                 on_ref=None, on_listen=None, on_listen_chain=None, on_say=None, on_pane=None,
                 said: core_said.Said | None = None) -> None:
        """on_listen: the card's speaker (the whole card); on_listen_chain: its chain's; on_say(text): one text's
        (0.8.23, read aloud each in its own). on_pane(kind): the card's Chain, Years or Roads pane, made when it is
        first opened (gui.hadith_panes). said: the Prophet's words the text gives (core.said, 0.8.60): shown alone at
        the head of the text, the whole hadith under them opened on a click."""
        super().__init__()
        self.setObjectName("Card")
        # kept for the right-click menu (CTX1): the same actions as the links of the card
        self._result, self._open_chain, self._open_book, self._on_export = result, open_chain, open_book, on_export
        self._on_share = on_share
        self._on_say = on_say
        self._hid = result.hadith_id
        self._related, self._folded = related or [], folded or []
        self._verses, self._on_verse = verses or [], on_verse
        t = theme.current()
        box = QVBoxLayout(self)
        box.setContentsMargins(26, 20, 26, 20)
        box.setSpacing(10)

        head = QHBoxLayout()
        title = _label(titles.book(result.collection_key, result.collection_name), "CardTitle")
        title.setFont(theme.reading_font(15, bold=True, scaled=True))
        # the number in a gilt eight-pointed star (0.8.40, Bayram 2026-12-20: "desktopda da güzellikler yapmamız
        # mümkün değil mi?"), then the book
        from isnady.gui.ornaments import Medallion

        head.addWidget(Medallion(result.number), 0, Qt.AlignmentFlag.AlignVCenter)
        head.addSpacing(12)
        head.addWidget(title, 0, Qt.AlignmentFlag.AlignVCenter)
        if result.isnady_id:
            # its isnady ID (core.ids, 0.8.41, Bayram 2026-12-20: "kitaplara isnady ID vermemiz lazım. Yani DOI gibi
            # bir şey"): the book's code and the number the literature cites it by; opens it at isnady.net/h/<ID>
            from isnady.core import ids as core_ids

            pin = _label(f"<a href='{core_ids.url(result.isnady_id)}' style='color:{t.lapis};text-decoration:none'>"
                         f"{html.escape(result.isnady_id)}</a>", "CardNumber")
            pin.setTextFormat(Qt.TextFormat.RichText)
            pin.setOpenExternalLinks(True)
            pin.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
            pin.setToolTip(tr("isnady ID: this hadith's name that never changes — the book's code and the number the "
                              "literature cites it by. Type it in the search box, or open it at isnady.net/h/…")
                           + "\n" + tr("Click: open it at isnady.net"))
            head.addSpacing(10)
            head.addWidget(pin, 0, Qt.AlignmentFlag.AlignVCenter)
        if score is not None:
            meaning = _label(f"meaning {score:.2f}", "CardNumber")
            meaning.setToolTip(tr("How close this hadith is in meaning to the search, from 0 to 1: shared words and shared concepts "
                                 "learnt from the Arabic texts and their translations.\nA measure of closeness, not of authenticity."))
            head.addSpacing(10)
            head.addWidget(meaning, 0, Qt.AlignmentFlag.AlignBaseline)
        head.addStretch(1)
        from isnady.gui.bookmarks_page import BookmarkButton

        first = next((x.text for x in result.texts if x.language != "Arabic"), result.texts[0].text if result.texts else "")
        drawn = [c for c in (chains or ([chain] if chain else [])) if c["links"] or c.get("problem") == core_isnad.DIRECT]
        if on_listen_chain is not None and any(c.get("raw") for c in drawn):
            # the chain read aloud on its own (0.8.23, Bayram: "Senetleri okumak için bir tane! … Kenarda senet için")
            from isnady.gui.voice import SpeakerButton

            head.addWidget(SpeakerButton((result.hadith_id, "chain"), on_listen_chain, label=tr("Chain"),
                                         tip=tr("Read the chain aloud: in Arabic, then in the words of the card's "
                                                "languages (Preferences → Read aloud)")))
            head.addSpacing(8)
        head.addWidget(BookmarkButton("hadith", f"{result.collection_key}:{result.number}",
                                      f"{titles.book(result.collection_key, result.collection_name)} {result.number}",
                                      " ".join((first or "").split())[:160]))
        head.addSpacing(6)
        if on_listen is not None and result.texts:
            # read aloud (0.8.20; 0.8.21 a speaker in place of the word, and the AI voice): the Arabic and each
            # translation shown, each in its language with the voice chosen in Preferences → Read aloud
            from isnady.gui.voice import SpeakerButton

            head.addWidget(SpeakerButton(result.hadith_id, on_listen,
                                         tip=tr("Read this hadith aloud: the Arabic first, then each translation "
                                                "shown, each in its own language") + "\n"
                                         + tr("The voice of each language: Preferences → Read aloud")))
            head.addSpacing(10)
        if on_share is not None:
            # the hadith as a picture for WhatsApp, Instagram, X … (0.8.14; isnady-mobile 0.4.1)
            share = QPushButton(tr("Share"))
            share.setObjectName("Link")
            share.setCursor(Qt.CursorShape.PointingHandCursor)
            share.setToolTip(tr("This hadith as a picture: its text, its chain or an invitation to isnady, in the size "
                                "of WhatsApp, Instagram, X …, over a landscape or a pattern"))
            share.clicked.connect(on_share)
            head.addWidget(share)
            head.addSpacing(14)
        if on_export is not None:
            # this hadith to a file (EX1): PDF, Word, Markdown, JSON …
            out = QPushButton(tr("Export"))
            out.setObjectName("Link")
            out.setCursor(Qt.CursorShape.PointingHandCursor)
            out.setToolTip(tr("Write this hadith to a file: PDF, Word, Markdown, JSON, Excel …"))
            out.clicked.connect(lambda: on_export(f"{result.collection_key}:{result.number}"))
            head.addWidget(out)
            head.addSpacing(14)
        if open_book is not None:
            book = QPushButton(tr("In its book"))
            book.setObjectName("Link")
            book.setCursor(Qt.CursorShape.PointingHandCursor)
            book.setToolTip(tr("Read this hadith where it stands in its book, among the hadith of its chapter"))
            book.clicked.connect(lambda: open_book(result.hadith_id))
            head.addWidget(book)
            head.addSpacing(14)
        if open_chain is not None:
            view = QPushButton(tr("View chain"))
            view.setObjectName("Link")
            view.setCursor(Qt.CursorShape.PointingHandCursor)
            view.setToolTip(tr("Open this hadith's chain of transmission"))
            view.clicked.connect(lambda: open_chain(result.hadith_id))
            head.addWidget(view)
        box.addLayout(head)
        if verdict is not None:
            # what its graders said, at the head of the hadith (GR-HEAD, 0.8.11)
            from isnady.gui.grade_band import VerdictBand

            box.addWidget(VerdictBand(verdict))
        if drawn and on_pane is not None:
            box = self._add_panes(box, drawn, on_pane)
        if said is not None:
            box = self._add_said(box, said)
        if related:
            # other narrations of the same hadith (YZ2, takhrij); each number opens that hadith's chain
            groups: dict = {}
            for r in related:
                groups.setdefault(r["book_name"], []).append(r)
            t = theme.current()
            parts = []
            for book, items in groups.items():
                links = []
                for r in items:
                    style = "" if r["kind"] == "same" else "font-style:italic;"
                    links.append(f"<a href='{r['hadith_id']}' style='color:{t.lapis};text-decoration:none;{style}'>"
                                 f"{html.escape(r['number'])}</a>")
                parts.append(f"{html.escape(book)} " + " · ".join(links))
            also = _label(tr("Also narrated in:") + " " + "&nbsp;&nbsp;|&nbsp;&nbsp;".join(parts), "Caption", wrap=True)
            also.setTextFormat(Qt.TextFormat.RichText)
            also.setToolTip(tr("Other narrations of this hadith found by comparing the texts (takhrij).\nUpright numbers: the "
                              "same text. Italic: probably the same report (the texts overlap and the same Companion narrates "
                              "both).\nClick a number to open it."))
            if open_chain is not None:
                also.linkActivated.connect(lambda hid: open_chain(int(hid)))
            box.addWidget(also)
        if verses and on_verse is not None:
            # the verses its translation marks (Q2, GEN1-H2): each opens in the Qur'an
            from isnady.core import i18n
            from isnady.core import quran as core_quran

            t = theme.current()
            links = " · ".join(f"<a href='{s}:{a}' style='color:{t.lapis};text-decoration:none'>"
                               f"{html.escape(core_quran.label(s, a, b, i18n.language()))}</a>" for s, a, b in verses)
            ayat = _label("📖 " + tr("Verses it names:") + " " + links, "Caption", wrap=True)
            ayat.setTextFormat(Qt.TextFormat.RichText)
            ayat.setToolTip(tr("The verses this hadith's translation marks as the ones it quotes or explains — the "
                               "translator's mark. Click one to read it in the Qur'an, with the other hadith that "
                               "name it."))
            ayat.linkActivated.connect(lambda ref: on_verse(*(int(x) for x in ref.split(":"))))
            box.addWidget(ayat)
        if drawn:
            if len(drawn) > 1:
                # a tahwil: the compiler joined roads in one hadith — each drawn (2026-10-13)
                box.addWidget(_label(n_("{n} chain", "{n} chains of this hadith", len(drawn)), "ChainCount"))
            for i, c in enumerate(drawn, 1):
                if len(drawn) > 1:
                    box.addWidget(_label(tr("Chain {i}", i=i), "Caption"))
                # under each Arabic name, its piece of the chain in the languages the card shows (ISN-TR1)
                codes = [code for code in (core_isnad.CHAIN_LANGUAGES.get(x.language) for x in result.texts) if code]
                box.addWidget(ChainStrip(c, people, on_person=on_person, on_name=on_name, on_end=on_end,
                                         codes=list(dict.fromkeys(codes)),
                                         compiler=core_isnad.compiler_of(result.collection_key)))
            box.addSpacing(6)

        if result.grades:
            pills = FlowLayout(spacing=6)
            for grader, grade in result.grades:
                pill = _label(f"{html.escape(grader)}: <b>{html.escape(grade)}</b>", "Pill")
                pill.setTextFormat(Qt.TextFormat.RichText)
                from isnady.core import learn
                from isnady.core.grades import group as grade_group

                meaning = learn.for_group(grade_group(grade))
                pill.setToolTip(tr("{grader} graded this hadith: {grade}", grader=grader, grade=grade) + (f"\n\n{meaning}" if meaning else ""))
                pills.addWidget(pill)
            box.addLayout(pills)
            box.addSpacing(4)
        for text in result.texts:
            self._add_text(box, text, t)
        # where it comes again in its book (0.8.14): the Turkish al-Bukhari lost these numbers after a bare "Tekrar:"
        again = core_repeats.of(result.collection_key, result.number)
        if again and on_ref is not None:
            links = " ".join(f"<a href='{n}' style='color:{t.lapis};text-decoration:none'>{n}</a>" for n in again)
            repeated = _label(tr("Repeated in the book:") + " " + links, "Caption", wrap=True)
            repeated.setTextFormat(Qt.TextFormat.RichText)
            repeated.setToolTip(tr("The other places of this hadith in its book. Click a number to read it there."))
            repeated.linkActivated.connect(lambda n, key=result.collection_key: on_ref(key, n))
            box.addWidget(repeated)
        # the languages shown, chosen where the card is (Bayram, 2026-10-24: "Dil Ayarlar")
        settings_link = None
        if on_languages is not None:
            settings_link = QPushButton(tr("Language settings"))
            settings_link.setObjectName("Link")
            settings_link.setCursor(Qt.CursorShape.PointingHandCursor)
            settings_link.setToolTip(tr("Choose the languages the hadith are shown in (Settings → Books and languages)"))
            settings_link.clicked.connect(on_languages)
        if folded:
            # the languages not chosen in Settings → Books and languages: behind an arrow, opened on a click
            names = ", ".join(dict.fromkeys(x.language for x in folded))
            more = QPushButton(tr("▸  Other languages: {names}", names=names))
            more.setObjectName("Link")
            more.setCursor(Qt.CursorShape.PointingHandCursor)
            more.setToolTip(tr("Languages you chose not to show (Settings → Books and languages). Click to show them here."))
            holder = QWidget()
            inner = QVBoxLayout(holder)
            inner.setContentsMargins(0, 0, 0, 0)
            inner.setSpacing(10)
            holder.hide()
            built = []

            def flip(_c=False, h=holder, b=more, lay=inner) -> None:
                if not built:
                    for x in folded:
                        self._add_text(lay, x, theme.current())
                    built.append(True)
                h.setVisible(not h.isVisible())
                b.setText(("▾  " if h.isVisible() else "▸  ") + b.text()[3:])
            more.clicked.connect(flip)
            row = QHBoxLayout()
            row.addWidget(more)
            if settings_link is not None:
                row.addSpacing(18)
                row.addWidget(settings_link)
            row.addStretch(1)
            box.addLayout(row)
            box.addWidget(holder)
        elif settings_link is not None:
            row = QHBoxLayout()
            row.addWidget(settings_link)
            row.addStretch(1)
            box.addLayout(row)

    def _add_said(self, box: QVBoxLayout, said: core_said.Said) -> QVBoxLayout:
        """His words alone, then the whole hadith (the other narrations, the chain, the grades, the Arabic and the
        translations) folded under a link, opened by it or by a click on the words. Returns the layout the rest of the
        card is filled in."""
        holder = QWidget()
        inner = QVBoxLayout(holder)
        inner.setContentsMargins(0, 4, 0, 0)
        inner.setSpacing(10)
        holder.hide()
        more = QPushButton(tr("▸  The whole hadith: its Arabic and its translation"))
        more.setObjectName("Link")
        more.setCursor(Qt.CursorShape.PointingHandCursor)
        more.setToolTip(tr("The text of the hadith as the book gives it: the Arabic and the translations, with its "
                           "chain and its grades"))

        def flip(_c=False) -> None:
            holder.setVisible(not holder.isVisible())
            more.setText(("▾  " if holder.isVisible() else "▸  ") + more.text()[3:])
        more.clicked.connect(flip)
        box.addWidget(SaidPanel(said, on_click=flip, on_share=self._on_share))
        row = QHBoxLayout()
        if said.direction == "rtl":
            row.addStretch(1)
            row.addWidget(more)
        else:
            row.addWidget(more)
            row.addStretch(1)
        box.addLayout(row)
        box.addWidget(holder)
        self._said_holder = holder
        return inner

    def _add_panes(self, box: QVBoxLayout, drawn: list, on_pane) -> QVBoxLayout:
        """Text, Chain, Years, Roads: the panes of the card, as isnady-mobile has them (2026-12-18: "mobil deki gibi
        … yollar, yıllar, zincir çok güzel"). The text is the card as it was; each other pane is made when first
        opened. Returns the layout the text pane is filled in."""
        row = QHBoxLayout()
        row.setSpacing(6)
        group = QButtonGroup(self)
        group.setExclusive(True)
        holder = QVBoxLayout()
        holder.setContentsMargins(0, 0, 0, 0)
        holder.setSpacing(0)
        text = QWidget()
        inner = QVBoxLayout(text)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(10)
        holder.addWidget(text)
        panes = {"text": text}
        chains = tr("Chain") + (f" · {len(drawn)}" if len(drawn) > 1 else "")
        tips = {"text": tr("The text of the hadith, its chain in short and its grades"),
                "chain": tr("The chain narrator by narrator: the word of each road, who gave it to whom and how often "
                            "the two meet in the chains of the books"),
                "years": tr("The chain laid on the years: each narrator at the year he died"),
                "roads": tr("The strength of its roads, the number of its roads and where its chains meet")}

        def show(key: str) -> None:
            if key not in panes:
                QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                try:
                    panes[key] = on_pane(key)
                finally:
                    QGuiApplication.restoreOverrideCursor()
                holder.addWidget(panes[key])
            for k, w in panes.items():
                w.setVisible(k == key)
        for key, label in (("text", tr("Text")), ("chain", chains), ("years", tr("Years")), ("roads", tr("Roads"))):
            b = QPushButton(label)
            b.setObjectName("Segment")
            b.setCheckable(True)
            b.setChecked(key == "text")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(tips[key])
            b.clicked.connect(lambda _c=False, k=key: show(k))
            group.addButton(b)
            row.addWidget(b)
        row.addStretch(1)
        box.addLayout(row)
        box.addLayout(holder)
        return inner

    def contextMenuEvent(self, event) -> None:  # noqa: N802
        """Right-click on a hadith (CTX1): open it in its book or its chain, the other narrations, bookmark, copy, export."""
        from isnady.gui import context_menu as cm

        r = self._result
        book = titles.book(r.collection_key, r.collection_name)
        reference = f"{book}, " + tr("hadith {number}", number=r.number)
        if r.isnady_id:                   # the isnady ID with it (0.8.41): "Sahih Muslim, hadith 2852 (MUS.1196.2)"
            reference += f" ({r.isnady_id})"
        texts = list(r.texts) + list(self._folded)
        arabic = [x for x in texts if x.direction == "rtl"]
        others = [x for x in texts if x.direction != "rtl"]
        first = next((x.text for x in others), arabic[0].text if arabic else "")

        def whole() -> str:
            parts = [reference] + [x.text for x in arabic] + [f"{x.text}\n({tr(x.language)}, {x.edition_key})" for x in others]
            if r.grades:
                parts.append("; ".join(f"{g}: {v}" for g, v in r.grades))
            return "\n\n".join(parts)

        copies = [(tr("Reference ({reference})", reference=reference), lambda: cm.copy(reference))]
        copies += [(tr("Arabic text"), lambda x=x: cm.copy(x.text)) for x in arabic[:1]]
        copies += [(tr("Translation: {language}", language=tr(x.language)), lambda x=x: cm.copy(x.text)) for x in others]
        if r.isnady_id:
            from isnady.core import ids as core_ids

            copies += [(tr("isnady ID ({id})", id=r.isnady_id), lambda: cm.copy(r.isnady_id)),
                       (tr("Its address ({url})", url=core_ids.url(r.isnady_id)), lambda: cm.copy(core_ids.url(r.isnady_id)))]
        copies += [None, (tr("Everything: reference, texts and grades"), lambda: cm.copy(whole()))]
        related = [(f"{x['book_name']} {x['number']}" + ("" if x["kind"] == "same" else "  ~"),
                    (lambda hid=x["hadith_id"]: self._open_chain(int(hid))) if self._open_chain else None)
                   for x in self._related[:20]]
        cm.popup(self, event.globalPos(), [
            *([(tr("In its book"), lambda: self._open_book(r.hadith_id))] if self._open_book else []),
            (tr("View chain"), (lambda: self._open_chain(r.hadith_id)) if self._open_chain else None),
            (tr("Also narrated in"), related),
            (tr("Verses it names"), [(f"{s}:{a}" + (f"-{b}" if b != a else ""),
                                      lambda s=s, a=a: self._on_verse(s, a)) for s, a, b in self._verses]
             if self._on_verse else []),
            None,
            cm.bookmark_entry("hadith", f"{r.collection_key}:{r.number}", f"{book} {r.number}",
                              " ".join((first or "").split())[:160]),
            (tr("Copy"), copies),
            (tr("Export…"), (lambda: self._on_export(f"{r.collection_key}:{r.number}")) if self._on_export else None),
            (tr("Share as a picture…"), self._on_share),
        ])

    def _add_text(self, box: QVBoxLayout, text, t) -> None:
        if self._on_say is not None and str(config.get("voice.card.speakers")) != "off":
            # its own speaker (0.8.23: "Mealler hepsi ayrı ayrı"), at the side the text starts on, with its language
            from isnady.gui.voice import SpeakerButton

            row = QHBoxLayout()
            row.setSpacing(4)
            say = SpeakerButton(text_block(self._hid, text), lambda _c=False, x=text: self._on_say(x), small=True,
                                tip=tr("Read this text aloud in {language}", language=tr(text.language)))
            name = _label(tr(text.language), "Caption")
            if text.direction == "rtl":
                row.addStretch(1)
                row.addWidget(name)
                row.addWidget(say)
            else:
                row.addWidget(say)
                row.addWidget(name)
                row.addStretch(1)
            box.addLayout(row)
        if text.language == "Turkish":
            # a bare "Tekrar:" at the end (the numbers are under the texts, as links): the word alone is left out
            text = dataclasses.replace(text, text=core_repeats.strip_bare(text.text))
        body = _highlight(text.text, text.spans, t.gilt)
        script = config.script_for_language(text.language, text.direction)
        style = (f"line-height:{theme.script_line_height(script)}%;"
                 f"color:{theme.script_color(script)}")
        if text.direction == "rtl":
            # the Arabic on a leaf of paper, a gilt rosette at its head (0.8.40, as isnady-mobile 0.4.23)
            from isnady.gui.ornaments import Rosette

            leaf = QFrame()
            leaf.setObjectName("ArabicLeaf")
            inner = QVBoxLayout(leaf)
            inner.setContentsMargins(18, 8, 18, 12)
            inner.setSpacing(4)
            inner.addWidget(Rosette(), 0, Qt.AlignmentFlag.AlignHCenter)
            inner.addWidget(TextBlock(f"<div dir='rtl' align='right' style='{style}'>{body}</div>",
                                      theme.script_font(script), rtl=True))
            box.addWidget(leaf)
        else:
            frame = QFrame()
            frame.setObjectName("Translation")
            inner = QVBoxLayout(frame)
            inner.setContentsMargins(16, 2, 0, 2)
            inner.addWidget(TextBlock(f"<div style='{style}'>{body}</div>", theme.script_font(script)))
            box.addWidget(frame)
        caption = _label(f"{tr(text.language)}, {text.edition_key}", "Caption")
        if text.direction == "rtl":
            caption.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignAbsolute)
        box.addWidget(caption)


def _grades_words(query) -> str:
    from isnady.core import grades as core_grades

    return core_grades.describe_choice(query.grades, query.every_grader)


def _ready(conn) -> bool:
    """The search index, the chains, the narrators and the roads index (0.8.56) all up to date (only small reads)."""
    from isnady.core import turuq

    try:
        return (core.index_ready(conn) and core_isnad.isnads_ready(conn) and core_narrators.links_ready(conn)
                and turuq.index_ready(conn))
    except sqlite3.Error:
        return False


class _CatchUp(QThread):
    """ensure_index → ensure_isnads → link_narrators in a process of its own (core.stats_jobs, PERF4): minutes after
    an update with 448 books, and in a thread of the window every click and scroll waited for it."""

    progress = Signal(str)
    ended = Signal(str)             # "" when done, else what went wrong

    def run(self) -> None:
        from isnady.core import log, stats_jobs

        try:
            with log.timed("window", "chains brought up to date"):
                stats_jobs.task("catchup", progress=self.progress.emit)
            self.ended.emit("")
        except Exception as exc:  # said in the status bar and kept in the log; never a crash of the window
            log.get("window").error("bringing the chains up to date", exc_info=exc)
            self.ended.emit(f"{type(exc).__name__}: {exc}")


class SearchPage(QWidget):
    open_chain = Signal(int)          # hadith id; the main window shows it on the Isnad Chains page
    open_book = Signal(int)           # hadith id; the main window opens its book at its chapter (Books)
    open_verse = Signal(int, int)     # sura, verse a hadith names → the Qur'an in Books (Q2)
    open_person = Signal(int, str)    # person id, tradition; Narrators shows him
    open_scholar = Signal(str)        # scholar id; Hadith Scholars shows him
    open_narrator = Signal(int)       # a narrator of a chain on a card (Search, Books) → Narrators
    open_tree = Signal(str, object)   # the Prophet ﷺ or an Imam a chain reaches → his life in the Genealogies
    find_narrator = Signal(str)       # a name of a chain not identified → looked for among the narrators
    data_changed = Signal()
    wants_sources = Signal()          # "more languages": the main window opens File → Data Sources
    wants_languages = Signal()        # "Language settings" on a card: Settings → Books and languages
    wants_bookmarks = Signal()        # "All" over the favourites of the start page: the Bookmarks page
    wants_export = Signal(str)        # "Export" on a card: File → Export… with that hadith ("bukhari:1")
    wants_search_export = Signal(str, dict)   # "Export these results": the words and every filter of the page
    retry_requested = Signal()        # "Try again" after a locked database: the window is built again
    open_term = Signal(str)           # "What are the works?" on the start page: Learn opens the article (0.8.43)

    def __init__(self, status_message=None, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Page")
        self._status = status_message or (lambda _m: None)
        self._conn: sqlite3.Connection | None = None
        self._data_version = None
        self._notice = ""
        self._page: core.SearchPage | None = None
        self._results: list[core.SearchResult] = []
        self._found: list[dict] | None = None      # narrators or scholars found (S3); None: a hadith search
        self._people_total = 0
        self._people_read = 0
        self._people_shown = 0

        # what is searched (S3): hadith by default, every time isnady starts
        self.kind_combo = QComboBox()
        self.kind_combo.setObjectName("SearchKind")
        self.kind_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        for key, label in KINDS:
            self.kind_combo.addItem(tr(label), key)
        self.kind_combo.setToolTip(tr("What to search: the text of the hadith, the narrators of both traditions by name, or the scholars "
                                     "of hadith"))
        self.kind_combo.currentIndexChanged.connect(self._kind_changed)

        # search bar; 🏠 brings the page back to how it opens (NAV1)
        self.home_button = QPushButton("⌂")
        self.home_button.setObjectName("Quiet")
        self.home_button.setStyleSheet("font-size: 17pt; padding: 0 10px;")
        self.home_button.setFixedHeight(40)
        self.home_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.home_button.setToolTip(tr("Back to the start: clear the search, the filters and the results (Alt+Home)"))
        self.home_button.clicked.connect(self.go_home)
        QShortcut(QKeySequence("Alt+Home"), self, activated=self.go_home)
        self.query_edit = QLineEdit()
        self.query_edit.setObjectName("SearchField")
        self.query_edit.setPlaceholderText(tr("Search the hadith: a word or phrase in Arabic, Turkish or English (? an unknown letter, * any letters)"))
        self.query_edit.setClearButtonEnabled(True)
        self.query_edit.returnPressed.connect(self.run_search)
        self.search_button = QPushButton(tr("Search"))
        self.search_button.setObjectName("Primary")
        self.search_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_button.clicked.connect(self.run_search)

        # filters
        self.mode_combo = QComboBox()
        for key, label in MODE_LABELS:
            self.mode_combo.addItem(tr(label), key)
        self.mode_combo.currentIndexChanged.connect(
            lambda _i: self.whole_words.setEnabled(self.mode_combo.currentData() != "meaning"))
        self.whole_words = QCheckBox(tr("Whole words only"))
        self.whole_words.setToolTip(
            tr("Off: النيات also finds بالنيات, because Arabic words carry attached prefixes.\nOn: only the word "
              "standing on its own.")
        )
        self.book_combo = BookPicker()            # all books, all Sunni, all Shia, or any few ticked
        self.book_combo.changed.connect(self._rerun_if_searched)
        self.language_combo = LanguagePicker()     # all languages, or any few ticked (LANG3)
        self.language_combo.changed.connect(self._rerun_if_searched)
        self.language_combo.wants_import.connect(self.wants_sources.emit)
        self.words_combo = QComboBox()             # every report, the Prophet's words ﷺ, or the athar (2026-12-21)
        for key, label in WORDS:
            self.words_combo.addItem(tr(label), key)
        self.words_combo.setToolTip(tr("Hadith: the words of the Prophet ﷺ wherever they stand — in a hadith collection, "
                                       "a tafsir, a book of fiqh or of zuhd (marfu' and qudsi; every report of a book "
                                       "that does not say whose word it is).\nAthar: the words of the Companions and "
                                       "the Followers (mawquf and maqtu')."))
        self.grade_combo = GradePicker()           # every grade, or sahih / hasan / … ticked (GR-FLT)
        self.grade_combo.changed.connect(self._rerun_if_searched)
        # a chapter of a book to search in (SRCH-SEC1): set from Books ("Search in this chapter"), cleared with ✕
        self._chapter_scope: list[dict] = []
        self.chapter_chip = QPushButton()
        self.chapter_chip.setObjectName("BookPicker")
        self.chapter_chip.setProperty("active", True)
        self.chapter_chip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chapter_chip.setToolTip(tr("Searching in this chapter only — click to search the whole book again"))
        self.chapter_chip.clicked.connect(self.clear_chapter_scope)
        self.chapter_chip.hide()
        for combo in (self.mode_combo, self.words_combo):
            combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
            combo.currentIndexChanged.connect(self._rerun_if_searched)
        self.whole_words.toggled.connect(self._rerun_if_searched)
        self.tradition_combo = QComboBox()
        for key, label in TRADITIONS:
            self.tradition_combo.addItem(tr(label), key)
        self.tradition_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.tradition_combo.setToolTip(tr("Sunni: the narrators of Ibn Hajar's Taqrib. Shia: those of al-Najashi's Rijal.\nThe two are never "
                                          "matched to each other: each keeps its own terms."))
        self.tradition_combo.currentIndexChanged.connect(self._rerun_if_searched)
        self.summary = _label(name="Summary")

        # results
        self.body = QWidget()
        self.body.setObjectName("ResultsBody")
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 4, 8, 24)
        self.body_layout.setSpacing(14)
        self.body_layout.addStretch(1)
        self.scroll = QScrollArea()
        self.scroll.setObjectName("Results")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setWidget(self.body)
        self.more_button = QPushButton()
        self.more_button.setObjectName("Quiet")
        self.more_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.more_button.clicked.connect(self.load_more)

        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(self.home_button)
        top.addWidget(self.kind_combo)
        top.addWidget(self.query_edit, 1)
        top.addWidget(self.search_button)
        filters = QHBoxLayout()
        filters.setSpacing(8)
        self.hadith_filters = QWidget()            # shown for the hadith; the narrators have their own
        row = QHBoxLayout(self.hadith_filters)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        for text, widget in ((tr("Match"), self.mode_combo), (None, self.whole_words),
                             (tr("Books"), self.book_combo), (None, self.chapter_chip), (None, self.words_combo),
                             (tr("Grade"), self.grade_combo),
                             (tr("Language"), self.language_combo)):
            if text:
                row.addSpacing(10)
                row.addWidget(_label(text, "FilterLabel"))
            row.addWidget(widget)
        self.people_filters = QWidget()
        row = QHBoxLayout(self.people_filters)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        row.addSpacing(10)
        row.addWidget(_label(tr("Tradition"), "FilterLabel"))
        row.addWidget(self.tradition_combo)
        self.people_filters.hide()
        filters.addWidget(self.hadith_filters)
        filters.addWidget(self.people_filters)
        filters.addStretch(1)
        filters.addWidget(self.summary)
        # the hadith found, with every choice of the page, to a file (SRCH-EXP1, Bayram 2026-10-27: "Aramalari bir
        # cikti olarak alabilir miyiz?")
        self.export_button = QPushButton("⤓ " + tr("Export these results"))
        self.export_button.setObjectName("Link")
        self.export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_button.setToolTip(tr("All the hadith found (up to 1,000), with the books, languages, grades and "
                                         "chapter chosen here, to a file: Word, PDF, Excel, CSV, JSON …"))
        self.export_button.clicked.connect(self._export_results)
        self.export_button.hide()
        filters.addWidget(self.export_button)

        column = QWidget()
        # the column follows the window (Bayram, 2026-10-04: like the Narrators page), with margins only
        inner = QVBoxLayout(column)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(12)
        inner.addLayout(top)
        inner.addLayout(filters)
        inner.addWidget(self.scroll, 1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(36, 28, 28, 12)
        layout.addWidget(column, 1)          # no alignment: an aligned widget keeps its own width and does not follow the window

        self._open_database()

    # ------------------------------------------------------------ database
    def _open_database(self) -> None:
        try:
            self._conn = db.connect(reset_old=True)
        except db.SchemaReset as exc:
            self._notice = str(exc)
            self._conn = db.connect()
        except Exception as exc:  # shown to the user, in full, rather than crashing the window
            self._conn = None
            self._show_error(exc)
            return
        if _ready(self._conn):
            self._sync_with_database(force=True)        # nothing to catch up: a few small index reads
        else:
            self._catch_up()

    def _catch_up(self) -> None:
        """A new version reads the chains or identifies the narrators again, once (or texts were added by another
        program): in a thread of its own, after the window has opened — the window used to wait minutes for it
        before showing at all (PERF-START, 2026-10-26: "isnady son zamanlarda cok cok gec aciliyor")."""
        from isnady.gui import sources_page

        self._catching = True
        self._fill_filters()
        self._show_start()
        self._status(tr("Bringing the chains up to date after the new version (once)…"))
        worker = _CatchUp()
        worker.progress.connect(self._status)
        worker.ended.connect(self._caught_up)
        sources_page._LIVE_WORKERS.add(worker)          # the window closing waits for it, or ends it (main.py)
        worker.finished.connect(lambda w=worker: (sources_page._LIVE_WORKERS.discard(w), w.deleteLater()))
        self._catch_worker = worker
        QTimer.singleShot(0, worker.start)

    def _caught_up(self, error: str) -> None:
        self._catching = False
        self._catch_worker = None
        if error:
            self._status(tr("The chains could not be brought up to date: {error}", error=error))
            return
        self._sync_with_database(force=True)            # now only the small reads, then every page drawn again

    def _show_error(self, exc: Exception) -> None:
        """The database could not be opened: say why and what to do, in the middle of the page."""
        from isnady import __version__
        from isnady.data.paths import db_path

        self.query_edit.setEnabled(False)
        self.search_button.setEnabled(False)
        for widget in (self.kind_combo, self.mode_combo, self.whole_words, self.book_combo, self.grade_combo,
                       self.language_combo, self.words_combo):
            widget.setEnabled(False)
        self._clear_body()
        box_widget = QWidget()
        box = QVBoxLayout(box_widget)
        box.setContentsMargins(8, 40, 8, 8)
        box.setSpacing(10)
        title = _label(tr("The database could not be opened"), "Hero", wrap=True)
        title.setFont(theme.reading_font(24, bold=True))
        message = str(exc)
        advice = ""
        locked = "locked" in message.lower()
        if locked:
            advice = tr("Another isnady is still using the database — most often the window closed during the first "
                        "import, while the import goes on in the background. Wait until it finishes, or end it "
                        "(Windows: Task Manager → isnady or python → End task; Linux and macOS: "
                        "<code>pkill -f isnady</code>), then press Try again. Nothing is lost: a book cut short is "
                        "not kept and can be imported again from Data Sources.")
        elif "newer than this isnady supports" in message:
            advice = tr("The data was last opened by a newer isnady than the one running now ({version}). Nothing is "
                        "lost: update isnady, or if you work from the source folder, reinstall it there with "
                        "<code>pip install -e .</code>", version=__version__)
        detail = _label(
            tr("{message}<br><br>{advice}<br><br>Database: <code>{db_path}</code>", message=html.escape(message), advice=advice, db_path=html.escape(str(db_path()))),
            "Lead", wrap=True, selectable=True)
        detail.setTextFormat(Qt.TextFormat.RichText)
        box.addWidget(title)
        box.addWidget(detail)
        if locked:
            again = QPushButton(tr("Try again"))
            again.setObjectName("Primary")
            again.setCursor(Qt.CursorShape.PointingHandCursor)
            again.clicked.connect(self.retry_requested)
            box.addWidget(again, 0, Qt.AlignmentFlag.AlignLeft)
        self.body_layout.addWidget(box_widget)
        self.body_layout.addStretch(1)
        self._status(tr("Database not opened"))

    def _sync_with_database(self, force: bool = False) -> None:
        """Index new texts and refresh the filters when another program changed the data."""
        if self._conn is None or getattr(self, "_catching", False):
            return
        version = self._conn.execute("PRAGMA data_version").fetchone()[0]
        if not force and version == self._data_version:
            return
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            core.ensure_index(self._conn, progress=self._status)
            core_isnad.ensure_isnads(self._conn, progress=self._status)
            core_narrators.link_narrators(self._conn, progress=self._status)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self._data_version = self._conn.execute("PRAGMA data_version").fetchone()[0]
        self.__dict__.pop("_person_cache", None)
        self.data_changed.emit()
        self._fill_filters()
        # the library's numbers, the same in isnady, isnady-rs and isnady mobile (core.library, 0.8.25: "Her yerde
        # sayılar eşit olacak"), and how many of its books are on this computer
        from isnady.core import library

        lib = library.numbers()
        here = library.installed(b["key"] for b in core_books.all_books(self._conn, include_inactive=True))
        text = n_("{hadith:,} hadith in {n} book", "{hadith:,} hadith in {n} books", lib["books"], hadith=lib["hadith"])
        if here < lib["books"]:
            text += " · " + tr("{k} of the {n} books on this computer", k=here, n=lib["books"])
        works = (lib.get("works") or {}).get("books", 0)
        if works:             # the works beyond the hadith collections, on their shelves (2026-12-21)
            text += " · " + n_("{n} work of tafsir, fiqh, zuhd …", "{n} works of tafsir, fiqh, zuhd …", works)
        self._status(text)
        if not self._page:
            self._show_start()

    def _fill_filters(self) -> None:
        self.book_combo.fill(self._conn)
        imported = core.list_languages(self._conn)
        # the languages the imported books have in the data repository but not on this computer: the list only
        # holds what was imported, so it says where the others are
        self.language_combo.fill(imported, _more_languages(self._conn, imported))

    # -------------------------------------------------------------- search
    def _query(self, offset: int) -> core.SearchQuery:
        books = self.book_combo.selected()
        return core.SearchQuery(
            text=self.query_edit.text(), mode=self.mode_combo.currentData(),
            whole_words=self.whole_words.isChecked(),
            collections=books or [], languages=self.language_combo.selected(),
            grades=self.grade_combo.selected(), every_grader=self.grade_combo.every,
            sahihayn=self.grade_combo.sahihayn, chapters=[c["id"] for c in self._chapter_scope],
            words=self.words_combo.currentData() or "",
            limit=PAGE_SIZE, offset=offset,
        )

    def _related(self, hadith_id: int) -> list:
        from isnady.core import takhrij

        try:
            return takhrij.related(self._conn, hadith_id)
        except Exception:      # an older database without the table: no line, never an error
            return []

    def _fetch(self, offset: int):
        """One page of results: word search, or search by meaning (YZ1)."""
        query = self._query(offset)
        if query.mode != "meaning":
            return core.search(self._conn, query)
        from isnady.core import semantic

        try:
            meaning = semantic.search(self._conn, query)
        except semantic.NotAvailable as exc:
            self._page = None
            self._show_meaning_notice(str(exc))
            return None
        for result, score in zip(meaning.results, meaning.scores):
            self._scores[result.hadith_id] = score
        self._meaning_stale = semantic.status(self._conn).get("stale", False)
        return core.SearchPage(query, [], meaning.total, meaning.results, True, meaning.elapsed_ms)

    def _show_meaning_notice(self, message: str) -> None:
        """Meaning search cannot run yet: say why, and offer to build the index when that is the reason."""
        from PySide6.QtWidgets import QPushButton

        self._clear_body()
        box_widget = QWidget()
        box = QVBoxLayout(box_widget)
        box.setContentsMargins(8, 40, 8, 8)
        box.setSpacing(10)
        title = _label(tr("Search by meaning"), "Hero", wrap=True)
        title.setFont(theme.reading_font(24, bold=True))
        text = _label(message + "\n\n" + tr("Search by meaning finds hadith that say the same thing in other words or in another language. "
                                  "It learns from the texts imported here; building it takes a few seconds to a minute."), "Lead", wrap=True)
        box.addWidget(title)
        box.addWidget(text)
        if "not built" in message:
            build = QPushButton(tr("Build the meaning index now"))
            build.setObjectName("Primary")
            build.clicked.connect(self.build_meaning_index)
            row = QHBoxLayout()
            row.addWidget(build)
            row.addStretch(1)
            box.addLayout(row)
        self.body_layout.addWidget(box_widget)
        self.body_layout.addStretch(1)
        self.summary.setText("")
        if hasattr(self, "export_button"):
            self.export_button.hide()

    def build_meaning_index(self) -> None:
        """Build the meaning index in the background (its own database connection)."""
        from PySide6.QtCore import QThread, Signal

        from isnady.core import semantic

        missing = semantic.requirements_message()
        if missing:
            self._show_meaning_notice(missing)
            return
        if getattr(self, "_meaning_worker", None) is not None:
            return

        class _Build(QThread):
            progress = Signal(str)
            done = Signal(bool, str)

            def run(self) -> None:
                from isnady.core import stats_jobs

                try:
                    # in a process of its own (PERF4): minutes of numbers beside the window
                    found = stats_jobs.task("meaning", progress=self.progress.emit)
                    self.done.emit(True, tr("AI indexes ready: meaning ({documents:,} hadith, {concepts} concepts); "
                                            "takhrij ({same:,} + {report:,} pairs)", documents=found["documents"],
                                            concepts=found["dims"], same=found["same"], report=found["same_report"]))
                except Exception as exc:  # shown to the user, never lost
                    self.done.emit(False, tr("Meaning index failed: {error}", error=exc))

        worker = _Build()
        self._meaning_worker = worker                   # kept until Qt reports it finished
        worker.progress.connect(self._status)
        worker.done.connect(self._meaning_built)
        worker.finished.connect(lambda: setattr(self, "_meaning_worker", None))
        self._status(tr("Building the AI indexes (meaning, takhrij)…"))
        worker.start()

    def _meaning_built(self, ok: bool, message: str) -> None:
        self._status(message)
        semantic_mode = self.mode_combo.currentData() == "meaning"
        if ok and self.query_edit.text().strip() and (semantic_mode or self._results):
            self.run_search()

    def _export_results(self) -> None:
        if self._page is None or not self.query_edit.text().strip():
            return
        q = self._query(0)
        from isnady.core import transfer

        self.wants_search_export.emit(q.text.strip(), {k: getattr(q, k) for k in transfer.SEARCH_FILTERS})

    def set_chapter_scope(self, book: str, chapter_id: int, title: str) -> None:
        """Search in one chapter of a book (and the chapters under it): asked from Books (SRCH-SEC1)."""
        if self.kind() != "hadith":
            index = self.kind_combo.findData("hadith")
            if index >= 0:
                self.kind_combo.setCurrentIndex(index)
        self.book_combo.choose([book])
        self._chapter_scope = [{"id": chapter_id, "book": book, "title": title}]
        self.chapter_chip.setText("📖 " + (title if len(title) <= 34 else title[:32] + "…") + "   ✕")
        self.chapter_chip.setToolTip(title + "\n" + tr("Searching in this chapter only — click to search the whole "
                                                      "book again"))
        self.chapter_chip.show()
        self.query_edit.setFocus()
        self.query_edit.selectAll()
        if self.query_edit.text().strip():
            self.run_search()
        else:
            self._status(tr("Type the words to search in {chapter}", chapter=title))

    def clear_chapter_scope(self) -> None:
        self._chapter_scope = []
        self.chapter_chip.hide()
        self._rerun_if_searched()

    def _rerun_if_searched(self, *_args) -> None:
        if (self._page is not None or self._found is not None) and self.query_edit.text().strip():
            self.run_search()

    def kind(self) -> str:
        return self.kind_combo.currentData()

    def _kind_changed(self, *_args) -> None:
        """Another thing to search: its own filters, its own hint; the words typed are searched again."""
        kind = self.kind()
        self.hadith_filters.setVisible(kind == "hadith")
        self.people_filters.setVisible(kind == "narrators")
        self.query_edit.setPlaceholderText(tr(KIND_TEXT[kind][0]))
        self.summary.setText("")
        if hasattr(self, "export_button"):
            self.export_button.hide()
        if self.query_edit.text().strip():
            self.run_search()
        else:
            self._page, self._found = None, None
            self._show_start()
        self.query_edit.setFocus()

    def search_for(self, text: str, kind: str | None = None) -> None:
        if kind and kind != self.kind():
            index = self.kind_combo.findData(kind)
            if index >= 0:
                self.kind_combo.blockSignals(True)
                self.kind_combo.setCurrentIndex(index)
                self.kind_combo.blockSignals(False)
                self.hadith_filters.setVisible(kind == "hadith")
                self.people_filters.setVisible(kind == "narrators")
                self.query_edit.setPlaceholderText(tr(KIND_TEXT[kind][0]))
        self.query_edit.setText(text)
        self.run_search()

    def go_home(self) -> None:
        """The page as it opens (NAV1): no words, every filter at its default, the welcome with the recent searches."""
        for combo in (self.mode_combo, self.tradition_combo, self.words_combo):
            combo.blockSignals(True)
            combo.setCurrentIndex(0)
            combo.blockSignals(False)
        self.whole_words.blockSignals(True)
        self.whole_words.setChecked(False)
        self.whole_words.setEnabled(True)
        self.whole_words.blockSignals(False)
        self.book_combo.reset()
        self.grade_combo.reset()
        self._chapter_scope = []
        self.chapter_chip.hide()
        if self.kind() != "hadith":
            self.kind_combo.blockSignals(True)
            self.kind_combo.setCurrentIndex(0)
            self.kind_combo.blockSignals(False)
            self.hadith_filters.show()
            self.people_filters.hide()
            self.query_edit.setPlaceholderText(tr(KIND_TEXT[self.kind()][0]))
        self.query_edit.clear()
        self._page, self._found = None, None
        self._show_start()
        self.scroll.verticalScrollBar().setValue(0)
        self.query_edit.setFocus()

    def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt name)
        if event.key() == Qt.Key.Key_Escape and self.query_edit.text():
            self.query_edit.clear()          # Esc empties the search box (NAV1)
            self.query_edit.setFocus()
            return
        super().keyPressEvent(event)

    def run_search(self) -> None:
        if self._conn is None:
            return
        self._sync_with_database()
        if not self.query_edit.text().strip():
            self._page, self._found = None, None
            self._show_start()
            return
        core_recent.add(self.query_edit.text(), self.kind())      # S4
        if self.kind() != "hadith":
            self._search_people()
            return
        self._found = None
        from isnady.core import log

        # the words isolated (U+2068 … U+2069): Arabic does not turn the rest of the line around
        timer = log.timed("search", "“\u2068" + self.query_edit.text().strip() + "\u2069”")
        timer.__enter__()
        query = self._query(0)
        token = self._search_token = getattr(self, "_search_token", 0) + 1
        if query.mode == "meaning":                     # YZ1: its own index and its own notices, read here
            QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._scores = {}
                self._took(timer, self._fetch(0))
            finally:
                QGuiApplication.restoreOverrideCursor()
            return
        # PERF5: the search reads on the reader beside the window (4.8 s on a cold disk held the window); "Searching…"
        # stands in the summary meanwhile, and a search typed again before the answer drops the old one
        from isnady.gui import background

        self.summary.setText(tr("Searching…"))

        def done(page, error) -> None:
            if error is not None:
                timer.__exit__(type(error), error, None)
                self._show_error(error)
                return
            self._scores = {}
            self._took(timer, page)

        background.submit(lambda c: core.search(c, query), done, lambda: self._search_token == token)

    def _took(self, timer, page) -> None:
        """The first page of a search drawn (and its line in the log)."""
        if page is None:
            timer.note = "nothing"
            timer.__exit__(None, None, None)
            return
        self._said_first(page)
        self._page = page
        self._results = list(self._page.results)
        timer.note = f"{getattr(page, 'total', len(self._results))} hadith"
        timer.__exit__(None, None, None)
        self._render()
        self._read_ahead(page)

    def _read_ahead(self, page) -> None:
        """The cards after the first few read ahead on the reader (gui.background.read_ahead, PERF5)."""
        hids = [r.hadith_id for r in page.results[FIRST_BATCH:]]
        if not hids or page.query.mode == "meaning":
            return
        from isnady.gui import background

        token = self._search_token
        alive = (lambda: self._search_token == token)
        background.submit(lambda c: background.read_ahead(c, hids, list(page.query.languages), alive),
                          lambda _r, _e: None, alive)

    def load_more(self) -> None:
        if self._found is not None:
            if self._people_shown >= len(self._found) and self._people_total > len(self._found):
                self._read_more_people()
            self._show_people(more=True)
            return
        if not self._page:
            return
        query = self._query(len(self._results))
        if query.mode == "meaning":
            QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._more_came(self._fetch(len(self._results)))
            finally:
                QGuiApplication.restoreOverrideCursor()
            return
        from isnady.gui import background

        token = self._search_token

        def done(page, error) -> None:
            if error is not None:
                self._show_error(error)
                return
            self._more_came(page)

        background.submit(lambda c: core.search(c, query), done, lambda: self._search_token == token)

    def _more_came(self, page) -> None:
        if page is None:
            return
        self._said_first(page)
        self._page = page
        self._results.extend(page.results)
        self._append_cards(page.results)
        self._update_summary()
        self._read_ahead(page)

    def _said_first(self, page) -> None:
        """The results of a page in four groups, each in the order found: the Prophet's words in a sahih hadith, his
        words, a sahih hadith, the rest (0.8.60, 0.8.61; Bayram, 2027-01-02: "oncelik olarak peygamberin soyledikleri
        ve sahih hadis, sonra peygamber sav soyledikleri yoksa sahih hadis"); by the texts its card shows and the
        verdict at its head. A search by meaning keeps its order of closeness."""
        if page.query.mode == "meaning" or not page.results:
            return
        from isnady.core import i18n as core_i18n
        from isnady.core import language

        def shown(r):
            kept = [t for t in r.texts if language.shows(t.language) or t.spans]
            return kept or r.texts
        traditions: dict = {}

        def sahih(r):
            key = r.collection_key
            if key not in traditions:
                traditions[key] = core_grades.tradition_of(self._conn, key)
            v = core_grades.verdict(r.grades, traditions[key], key)
            return v["codes"] == ["sahih"]
        page.results[:] = core_said.first(page.results, core_i18n.language(), texts=shown, sahih=sahih)

    # -------------------------------------------------------------- render
    def _clear_body(self) -> None:
        """Remove every card; the "more" button is kept and re-added, never deleted."""
        self._batch_token = getattr(self, "_batch_token", 0) + 1     # cancels batches still queued
        self._pending = []
        self._at_start = False
        while self.body_layout.count():
            item = self.body_layout.takeAt(0)
            widget = item.widget()
            if widget is None:
                continue
            if widget is self.more_button:
                widget.setParent(None)
                continue
            # hidden and deleted when the event loop is free, as the Books page does (PERF1): taken out one by one
            # (setParent(None)) twenty cards cost 0.2–0.3 s more on every new search (PERF5)
            widget.hide()
            widget.deleteLater()

    def _show_start(self) -> None:
        self._clear_body()
        self._at_start = True
        self.summary.setText("")
        if hasattr(self, "export_button"):
            self.export_button.hide()
        hadith = self._conn.execute("SELECT COUNT(*) FROM hadiths").fetchone()[0] if self._conn else 0

        hero = QWidget()
        box = QVBoxLayout(hero)
        box.setContentsMargins(8, 40, 8, 8)
        box.setSpacing(10)
        arabic = _label("وَمَا يَنْطِقُ عَنِ الْهَوَى", "HeroArabic")
        arabic.setFont(theme.reading_font(26))
        arabic.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute)
        kind = self.kind()
        title = _label(tr(KIND_TEXT[kind][1]), "Hero")
        title.setFont(theme.reading_font(30, bold=True))
        box.addWidget(arabic)
        box.addWidget(title)

        if self._notice:
            box.addWidget(_label(html.escape(self._notice), "Lead", wrap=True))
        if hadith == 0 and kind == "hadith":
            lead = _label(
                tr("No books yet. Import them in <b>File → Data Sources</b> (Ctrl+Shift+I) — every book of isnady-data "
                  "with one click — or from a terminal: <code>iy catalog import --all</code>"),
                "Lead", wrap=True, selectable=True)
            lead.setTextFormat(Qt.TextFormat.RichText)
            box.addWidget(lead)
        elif kind == "narrators" and not self._conn.execute("SELECT 1 FROM persons LIMIT 1").fetchone():
            box.addWidget(_label(tr("No narrators yet: import Ibn Hajar's Taqrib or al-Najashi's Rijal (File → Data Sources), or from "
                                   "a terminal: iy catalog import taqrib"),
                                 "Lead", wrap=True))
        else:
            lead = _label(tr(KIND_TEXT[kind][2]) if KIND_TEXT[kind][2] else tr(
                "Arabic diacritics and letter forms are ignored, so الاعمال finds الأَعْمَالُ. "
                "Turkish and other Latin-script text ignores case and accents. Try one of these:"),
                "Lead", wrap=True)
            lead.setMaximumWidth(640)
            box.addWidget(lead)
            examples = QHBoxLayout()
            examples.setSpacing(8)
            for word in KIND_TEXT[kind][3]:
                button = QPushButton(word)
                button.setObjectName("Example")
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setFont(theme.reading_font(13))
                button.clicked.connect(lambda _c=False, w=word: self.search_for(w))
                examples.addWidget(button)
            examples.addStretch(1)
            box.addSpacing(4)
            box.addLayout(examples)
            if kind == "hadith" and hadith:
                self._add_favourites(box)
            self._add_recent(box)
            if kind == "hadith" and hadith:
                # the library at a glance: the hadith large, the works and the totals small (0.8.43)
                try:
                    from isnady.core import library
                    from isnady.gui.library_card import LibraryCard

                    box.addSpacing(18)
                    box.addWidget(LibraryCard(library.numbers(), lambda: self.open_term.emit("article:booktypes")))
                except Exception:  # noqa: BLE001 — the start page is drawn without it
                    pass
            if kind == "hadith" and hadith:
                # how many hadith of each grade, each road on its own scale (GR-HEAD, 0.8.11)
                try:
                    from isnady.gui.grade_band import GradeCounts

                    from isnady.core import cache

                    # read when kept; else counted beside the window (core.ready, 0.8.59) and drawn when it is
                    counted = cache.ready(self._conn, "grade-counts-4")
                    if counted is None:
                        self._grades_later(0)
                    else:
                        box.addSpacing(18)
                        box.addWidget(GradeCounts(counted))
                except Exception:  # noqa: BLE001 — the start page is drawn without it
                    pass
        self.body_layout.addWidget(hero)
        self.body_layout.addStretch(1)

    def _grades_later(self, tries: int) -> None:
        """The start page drawn again once the grades are counted beside the window (every 2 s, two minutes)."""
        from isnady.core import cache

        if tries > 60 or not self._conn:
            return
        if cache.ready(self._conn, "grade-counts-4") is None:
            QTimer.singleShot(2000, lambda: self._grades_later(tries + 1))
        elif self._at_start:
            self._show_start()

    FAVOURITES = 8

    def _add_favourites(self, box: QVBoxLayout) -> None:
        """The hadith starred, the latest first, as small cards on the start page — as the phone keeps them under its
        search (2026-12-18: "Ana ekranda Favorites olsun (telefonda var ama desktopda anlamadım)"); a click reads
        the hadith in its book, All opens Bookmarks. Starring or unstarring one anywhere draws them again."""
        from isnady.core import bookmarks as core_bookmarks
        from isnady.gui.bookmarks_page import HUB

        if not getattr(self, "_favourites_hooked", False):
            self._favourites_hooked = True
            HUB.changed.connect(lambda: self._show_start() if getattr(self, "_at_start", False) else None)
        try:
            items = [i for i in core_bookmarks.Store.load().items if i.kind == "hadith"]
        except Exception:  # noqa: BLE001 — the start page is drawn without them
            return
        items.sort(key=lambda i: i.added, reverse=True)
        t = theme.current()
        box.addSpacing(18)
        head = QHBoxLayout()
        head.addWidget(_label("★  " + tr("Favourites"), "FilterTitle"))
        if items:
            every = QPushButton(tr("All ({n})", n=len(items)))
            every.setObjectName("Quiet")
            every.setCursor(Qt.CursorShape.PointingHandCursor)
            every.setToolTip(tr("Every bookmark, in folders of your own (Bookmarks in the sidebar)"))
            every.clicked.connect(self.wants_bookmarks.emit)
            head.addSpacing(12)
            head.addWidget(every)
        head.addStretch(1)
        box.addLayout(head)
        if not items:
            box.addWidget(_label(tr("Click ☆ on a hadith to keep it here."), "Caption", wrap=True))
            return
        holder = QWidget()
        flow = FlowLayout(holder, spacing=10)
        for item in items[:self.FAVOURITES]:
            card = QFrame()
            card.setObjectName("FavCard")
            card.setStyleSheet(f"QFrame#FavCard {{ background: {t.surface}; border: 1px solid {t.border}; "
                               f"border-radius: 10px; }} QFrame#FavCard:hover {{ border-color: {t.gold}; }}")
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            card.setFixedSize(280, 90)
            inner = QVBoxLayout(card)
            inner.setContentsMargins(12, 8, 12, 8)
            inner.setSpacing(3)
            top = QLabel(f"<span style='color:{t.gold}'>★</span>&nbsp; <b>{html.escape(item.title)}</b>")
            top.setTextFormat(Qt.TextFormat.RichText)
            top.setStyleSheet("background: transparent; border: none;")
            words = " ".join((item.subtitle or "").split())
            lead = QLabel(words if len(words) <= 110 else words[:108].rsplit(" ", 1)[0] + " …")
            lead.setWordWrap(True)
            lead.setObjectName("Caption")
            lead.setStyleSheet("background: transparent; border: none;")
            lead.setFixedHeight(lead.fontMetrics().lineSpacing() * 3 + 2)       # three lines, never a cut one
            arabic = any("\u0600" <= ch <= "\u06ff" for ch in (item.subtitle or "")[:40])
            lead.setAlignment((Qt.AlignmentFlag.AlignRight if arabic else Qt.AlignmentFlag.AlignLeft)
                              | Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignAbsolute)
            for label in (top, lead):
                label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
                inner.addWidget(label)
            inner.addStretch(1)
            card.setToolTip(item.title + ("\n" + item.note if item.note else ""))

            def opened(e, ref=item.ref) -> None:
                if e.button() == Qt.MouseButton.LeftButton:
                    self._open_favourite(ref)
            card.mouseReleaseEvent = opened
            flow.addWidget(card)
        holder.setMaximumWidth(1200)
        box.addWidget(holder)

    def _open_favourite(self, ref: str) -> None:
        from isnady.core import bookmarks as core_bookmarks

        hid = core_bookmarks.resolve_hadith(self._conn, ref) if self._conn is not None else None
        if hid:
            self.open_book.emit(hid)

    def _add_recent(self, box: QVBoxLayout) -> None:
        """The recent searches under the examples (S4): a click searches again; one link forgets them all."""
        rows = core_recent.items()
        if not rows:
            return
        box.addSpacing(18)
        head = QHBoxLayout()
        head.addWidget(_label(tr("Recent searches"), "FilterTitle"))
        clear = QPushButton(tr("Clear recent searches"))
        clear.setObjectName("Quiet")
        clear.setCursor(Qt.CursorShape.PointingHandCursor)
        clear.clicked.connect(self._clear_recent)
        head.addSpacing(12)
        head.addWidget(clear)
        head.addStretch(1)
        box.addLayout(head)
        holder = QWidget()
        flow = FlowLayout(holder, spacing=6)
        names = dict(KINDS)
        for r in rows:
            label = r["text"] if r["kind"] == "hadith" else f"{r['text']}  · {tr(names.get(r['kind'], r['kind']))}"
            button = QPushButton(label)
            button.setObjectName("Example")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFont(theme.reading_font(12))
            button.clicked.connect(lambda _c=False, t=r["text"], k=r["kind"]: self.search_for(t, k))
            flow.addWidget(button)
        holder.setMaximumWidth(900)
        box.addWidget(holder)

    def _clear_recent(self) -> None:
        core_recent.clear()
        self._show_start()

    def _render(self) -> None:
        self._clear_body()
        page = self._page
        if page.total == 0:
            empty = QWidget()
            box = QVBoxLayout(empty)
            box.setContentsMargins(8, 40, 8, 8)
            title = _label(tr("Nothing found for “{strip}”", strip=page.query.text.strip()), "Hero", wrap=True)
            title.setFont(theme.reading_font(20, bold=True))
            hint = tr("Try fewer words, “Any word”, or turn off “Whole words only”.") if (
                len(page.terms) > 1 or page.query.whole_words) else tr("Try another spelling, or search in another "
                                                                       "language.")
            if page.query.chapters and getattr(page, "before_grades", 0):
                hint = n_("The words are in {n:,} hadith, none of them in the chapter chosen.",
                          "The words are in {n:,} hadith, none of them in the chapter chosen.",
                          page.before_grades)
            if page.query.grades and getattr(page, "before_grades", 0):
                hint = n_("The words are in {n:,} hadith, none of them of the grades chosen ({grades}).",
                          "The words are in {n:,} hadith, none of them of the grades chosen ({grades}).",
                          page.before_grades, grades=_grades_words(page.query))
            box.addWidget(title)
            box.addWidget(_label(hint, "Lead", wrap=True))
            self.body_layout.addWidget(empty)
            self.body_layout.addStretch(1)
            self._update_summary()
            return
        self.body_layout.addStretch(1)
        self._append_cards(page.results)
        self._update_summary()
        self.scroll.verticalScrollBar().setValue(0)

    def _append_cards(self, results: list[core.SearchResult]) -> None:
        """Queue cards; they are added a few at a time so the window never freezes."""
        self.more_button.setParent(None)
        last = self.body_layout.count() - 1
        if last < 0 or self.body_layout.itemAt(last).spacerItem() is None:
            self.body_layout.addStretch(1)
        self._pending = list(results)
        self._batch_token = getattr(self, "_batch_token", 0) + 1
        self._add_batch(self._batch_token, FIRST_BATCH)

    def _add_batch(self, token: int, count: int) -> None:
        """Add a few cards, then let the window breathe before adding more."""
        if token != self._batch_token or self._conn is None:
            return                                   # a newer search replaced this one
        stretch = self.body_layout.takeAt(self.body_layout.count() - 1)   # trailing stretch
        self.more_button.setParent(None)
        for result in self._pending[:count]:
            self.body_layout.addWidget(self.make_card(result, getattr(self, "_scores", {}).get(result.hadith_id)))
        self._pending = self._pending[count:]
        if self._pending:
            if stretch is not None:
                self.body_layout.addItem(stretch)
            QTimer.singleShot(0, lambda: self._add_batch(token, NEXT_BATCH))
            return
        remaining = self._page.total - len(self._results)
        if remaining > 0:
            self.more_button.setText(tr("Show {page_size} more ({remaining:,} left)", page_size=min(PAGE_SIZE, remaining), remaining=remaining))
            self.body_layout.addWidget(self.more_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.body_layout.addStretch(1)

    def _update_summary(self) -> None:
        page = self._page
        self.export_button.setVisible(bool(page.total) and self.kind() == "hadith")
        if page.total == 0:
            self.summary.setText("")
            return
        note = "" if page.used_index else ", " + tr("index unavailable")
        if page.query.mode == "meaning":
            note = " " + tr("by meaning") + (" · " + tr("index older than the data (Tools → Build Meaning Index)")
                                             if getattr(self, "_meaning_stale", False) else "")
        if page.spellings:          # words found in another spelling (? and *, or one letter away)
            note += " · " + tr("near spellings: {spellings}", spellings=core.spellings_text(page.spellings))
        if page.query.chapters and not page.query.grades:
            note += " · " + tr("in the chapter: {total:,} / {all:,}", total=page.total,
                               all=getattr(page, "before_grades", 0) or page.total)
        if page.query.grades:
            note += " · " + tr("of the grades chosen: {total:,} / {all:,}", total=page.total,
                               all=getattr(page, "before_grades", 0) or page.total)
            self.summary.setToolTip(_grades_words(page.query))
        else:
            self.summary.setToolTip("")
        self.summary.setText(tr("{total:,} hadith, {ms} ms", total=page.total, ms=page.elapsed_ms) + note)

    # -------------------------------------------------------------- people (S3)
    def _search_people(self) -> None:
        """Narrators (both traditions, or one) or scholars whose names fit the words typed."""
        from isnady.core import scholars as core_scholars

        text = self.query_edit.text().strip()
        self._page = None
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            import time

            start = time.perf_counter()
            if self.kind() == "narrators":
                self._found, self._people_total = core_narrators.find(
                    self._conn, text, self.tradition_combo.currentData() or None)
                self._people_read = core_narrators.SEARCH_RERANK   # the matches find() read; the next from here
            else:
                self._found = core_scholars.search(self._conn, text)
                self._people_total = len(self._found)
            self._people_ms = int((time.perf_counter() - start) * 1000)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self._show_people()

    def _read_more_people(self) -> None:
        """The next narrators found, after the first SEARCH_RERANK (NR-B1)."""
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            have = {r["id"] for r in self._found}
            rows = core_narrators.find_more(self._conn, self.query_edit.text().strip(),
                                            self.tradition_combo.currentData() or None, self._people_read, PAGE_SIZE * 4)
            self._people_read += len(rows)
            new = [r for r in rows if r["id"] not in have]
            self._found.extend(new)
            if not rows:                          # nothing more to read: the total said more than there is
                self._people_total = len(self._found)
        finally:
            QGuiApplication.restoreOverrideCursor()

    def _show_people(self, more: bool = False) -> None:
        from isnady.gui import people_results

        if not more:
            self._clear_body()
            self._people_shown = 0
            self.scroll.verticalScrollBar().setValue(0)
        kind = self.kind()
        if not self._found:
            empty = QWidget()
            box = QVBoxLayout(empty)
            box.setContentsMargins(8, 40, 8, 8)
            typed = self.query_edit.text().strip()
            title = _label(tr("No narrators found for “{typed}”", typed=typed) if kind == "narrators" else
                           tr("No scholars found for “{typed}”", typed=typed), "Hero", wrap=True)
            title.setFont(theme.reading_font(20, bold=True))
            box.addWidget(title)
            box.addWidget(people_results.empty_hint(kind))
            self.body_layout.addWidget(empty)
            self.body_layout.addStretch(1)
            self.summary.setText("")
            self.export_button.hide()
            return
        self.export_button.hide()                      # narrators and scholars: no export of hadith
        self.more_button.setParent(None)
        last = self.body_layout.count() - 1
        if last >= 0 and self.body_layout.itemAt(last).spacerItem() is not None:
            self.body_layout.takeAt(last)
        typed = self.query_edit.text().strip()
        if not more and all(r.get("weak") for r in self._found):
            self.body_layout.addWidget(_label(
                tr("No name reads “{typed}”. Arabic is written without its short vowels, so isnady first matches the "
                  "consonants — these names have the consonants typed, but their readings sound different.", typed=typed),
                "Lead", wrap=True))
        elif not more and all(r.get("close") for r in self._found):
            self.body_layout.addWidget(_label(
                tr("Nothing is written exactly “{typed}”. These are the closest spellings: a letter typed twice or "
                  "missing, or written as Turkish and English differ (h and kh, z and dh).", typed=typed), "Lead", wrap=True))
        batch = self._found[self._people_shown:self._people_shown + PAGE_SIZE]
        for index, row in enumerate(batch, start=self._people_shown):
            if row.get("weak") and index > 0 and not self._found[index - 1].get("weak"):
                # the weaker matches, after the others, under their own heading (S4)
                head = _label(tr("Weaker matches"), "CardTitle")
                head.setFont(theme.reading_font(15, bold=True))
                why = _label(tr("The same consonants as “{typed}”, but the names read differently — Arabic is written without its "
                               "short vowels, so the consonants are matched first.", typed=typed), "Caption",
                             wrap=True)
                self.body_layout.addSpacing(10)
                self.body_layout.addWidget(head)
                self.body_layout.addWidget(why)
            if kind == "narrators":
                card = people_results.person_card(row, self.open_person.emit)
            else:
                card = people_results.scholar_card(row, self.open_scholar.emit)
            self.body_layout.addWidget(card)
        self._people_shown += len(batch)
        # every match can be reached: after the ones read, the next are read when asked for (NR-B1)
        remaining = max(len(self._found), self._people_total) - self._people_shown
        if remaining > 0:
            self.more_button.setText(tr("Show {page_size} more ({remaining:,} left)", page_size=min(PAGE_SIZE, remaining), remaining=remaining))
            self.body_layout.addWidget(self.more_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.body_layout.addStretch(1)
        total = self._people_total
        close = sum(1 for r in self._found if r.get("close"))
        weak = sum(1 for r in self._found if r.get("weak"))
        note = "" if not close else (" — " + tr("by close spelling") if close == len(self._found)
                                     else ", " + tr("{n:,} by close spelling", n=close))
        if weak:
            note += " — " + tr("all weaker matches") if weak == len(self._found) else ", " + tr("{n:,} weaker", n=weak)
        count = (n_("{n:,} narrator", "{n:,} narrators", total) if kind == "narrators" else
                 n_("{n:,} scholar", "{n:,} scholars", total))
        self.summary.setText(count + note + f", {self._people_ms} ms")

    def release(self) -> None:
        """Let go of the cards before a new theme; retheme() draws them again (UI5-P). The start page and the
        "nothing found" notice are small and stay."""
        if self._found or (self._page is not None and self._page.total):
            self._clear_body()

    def retheme(self) -> None:
        """Redraw the results with the current theme and text size."""
        if getattr(self, "_at_start", False):
            # the start page drawn again in the new theme: its example words and recent searches are taller in a
            # roomier theme, and the second row of recent searches was cut (Bayram 2026-10-28)
            self._show_start()
            return
        if self._found is not None:
            scroll = self.scroll.verticalScrollBar().value()
            shown = self._people_shown
            self._show_people()
            while self._people_shown < shown:
                self._show_people(more=True)
            self.scroll.verticalScrollBar().setValue(scroll)
            return
        if self._page is not None and self._page.total:
            scroll = self.scroll.verticalScrollBar().value()
            self._clear_body()
            self.body_layout.addStretch(1)
            self._append_cards(self._results)
            self.scroll.verticalScrollBar().setValue(scroll)

    def focus_search(self) -> None:
        self.query_edit.setFocus()
        self.query_edit.selectAll()

    def rebuild_index(self) -> int:
        if self._conn is None:
            return 0
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            count = core.rebuild_index(self._conn, progress=self._status)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self._data_version = None
        self._sync_with_database(force=True)
        if self._page is not None and self.query_edit.text().strip():
            self.run_search()
        return count

    def connection(self):
        return self._conn

    def make_card(self, result: core.SearchResult, score: float | None = None, in_book: bool = False) -> "ResultCard":
        """The card of one hadith — its chain, identified narrators, other narrations — as every page shows it.
        in_book: the card is already in its book (the reader), so it has no "In its book" link."""
        folded = []
        if not in_book:
            # the content languages (L1): the texts in the languages chosen, and any text the search matched; the
            # others folded behind an arrow (or left out, as Settings → Books and languages says)
            from dataclasses import replace

            from isnady.core import language

            kept = [t for t in result.texts if language.shows(t.language) or t.spans]
            if kept and len(kept) != len(result.texts):
                if language.folds():
                    folded = [t for t in result.texts if t not in kept]
                result = replace(result, texts=kept)
        chains = core_isnad.chain(self._conn, result.hadith_id)
        chain = chains[0] if chains else None
        people: dict = {}
        for c in chains:
            people.update(self._people(c))
        from isnady.core import quran as core_quran

        verses = core_quran.verses_of(self._conn, result.hadith_id, wait=False) if core_quran.available() else []
        verdict = core_grades.verdict(result.grades, core_grades.tradition_of(self._conn, result.collection_key),
                                      result.collection_key)
        # the Prophet's words at its head (0.8.60): not in the reader of its book, which reads the whole of each
        from isnady.core import i18n as core_i18n

        said = None if in_book else core_said.of(result.texts, core_i18n.language())
        card = ResultCard(result, chain, self.open_chain.emit, people, score, self._related(result.hadith_id),
                          None if in_book else self.open_book.emit, folded, chains,
                          on_person=self.open_narrator.emit, on_name=self.find_narrator.emit,
                          on_end=lambda node: self.open_tree.emit("quraysh", node),
                          on_languages=self.wants_languages.emit, on_export=self.wants_export.emit,
                          verses=verses, on_verse=self.open_verse.emit, verdict=verdict,
                          on_share=lambda: self._share(result, chains, people, verdict, folded),
                          on_ref=self._open_ref, on_listen=lambda: self._listen(result, chains, people),
                          on_listen_chain=lambda: self._listen_chain(result, chains, people),
                          on_say=lambda x: self._say(result, x, chains),
                          on_pane=lambda kind, hid=result.hadith_id: self._pane(kind, hid), said=said)
        card.setProperty("hadith_id", result.hadith_id)
        return card

    def _pane(self, kind: str, hid: int) -> QWidget:
        """A card's Chain, Years or Roads pane (gui.hadith_panes), with the links of the page."""
        from isnady.gui import hadith_panes

        if kind == "chain":
            return hadith_panes.chain_pane(self._conn, hid, on_book=self.open_book.emit,
                                           on_person=self.open_narrator.emit, on_find=self.find_narrator.emit,
                                           on_tree=self.open_tree.emit)
        if kind == "years":
            return hadith_panes.years_pane(self._conn, hid, on_person=self.open_narrator.emit)
        return hadith_panes.roads_pane(self._conn, hid, self)

    def _listen(self, result, chains, people) -> None:
        """A card's speaker: the Arabic first, then each translation shown, each in its language (gui/voice.py) —
        and the chain before them when Preferences → Read aloud says so; again, or another speaker, stops it."""
        from isnady.gui import voice

        texts = _chain_parts(result, chains, people) if str(config.get("voice.card.chain_first")) == "on" else []
        texts += [_text_part(result, x, chains) for x in _arabic_first(result.texts)]
        voice.listen(self, result.hadith_id, [x for x in texts if x[1]])

    def _listen_chain(self, result, chains, people) -> None:
        """The chain's speaker (0.8.23): the chain in Arabic as the book gives it, then in the words of the card's
        languages ("Ebû el-Yemân bize rivayet etti, Şuayb bize haber verdi, ez-Zührî'den …")."""
        from isnady.gui import voice

        voice.listen(self, (result.hadith_id, "chain"), _chain_parts(result, chains, people))

    def _say(self, result, text, chains) -> None:
        """A text's own speaker: that text alone, in its language."""
        from isnady.gui import voice

        part = _text_part(result, text, chains)
        voice.listen(self, text_block(result.hadith_id, text), [part] if part[1] else [])

    def _share(self, result, chains, people, verdict, folded) -> None:
        """A card's Share: the hadith as a picture (gui/share_dialog.py)."""
        from isnady.gui import share_dialog

        book = titles.book(result.collection_key, result.collection_name)
        share_dialog.open_share(self, share_dialog.hadith_for_share(result, chains, people, verdict, book, folded))

    def _open_ref(self, book: str, number: str) -> None:
        """A number under "Repeated in the book:": that hadith, where it stands in its book."""
        if self._conn is None:
            return
        hid = core_isnad.hadith_id(self._conn, book, str(number))
        if hid:
            self.open_book.emit(hid)

    def _people(self, chain: dict | None) -> dict:
        """Descriptions of the identified narrators of a chain, cached for the session."""
        cache = self.__dict__.setdefault("_person_cache", {})
        out = {}
        for link in (chain or {}).get("links", []):
            pid = link.get("person_id")
            if pid:
                if pid not in cache:
                    cache[pid] = core_narrators.describe(self._conn, pid)
                out[pid] = cache[pid]
        return out

    def identify_narrators(self) -> dict:
        if self._conn is None:
            return {}
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            stats = core_narrators.link_narrators(self._conn, progress=self._status, rebuild=True)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self.__dict__.pop("_person_cache", None)
        self.data_changed.emit()
        self.retheme()
        return stats

    def narrator_guesses_on(self) -> bool:
        return self._conn is not None and core_narrators.guesses_on(self._conn)

    def set_narrator_guesses(self, on: bool) -> dict:
        """Tools → Narrator Guesses: isnady's own inference on or off, the narrators identified again."""
        if self._conn is None:
            return {}
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            stats = core_narrators.set_guesses(self._conn, on, progress=self._status)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self.__dict__.pop("_person_cache", None)
        self.data_changed.emit()
        self.retheme()
        return stats

    def rebuild_chains(self) -> dict:
        if self._conn is None:
            return {}
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            stats = core_isnad.ensure_isnads(self._conn, progress=self._status, rebuild=True)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self.data_changed.emit()
        self.retheme()
        return stats

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt name)
        if self._conn is not None:
            self._conn.close()
            self._conn = None
        super().closeEvent(event)
