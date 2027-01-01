"""Main window: a lapis sidebar with the sections and a page stack.

Sections without their own page yet show a short description.
"""

from contextlib import contextmanager
from importlib import resources
import time

from PySide6.QtCore import QEvent, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QActionGroup, QDesktopServices, QGuiApplication, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QMenu,
    QPushButton,
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from isnady import __version__
from isnady.core.i18n import N_, tr
from isnady.data.paths import data_dir
from isnady.gui import dialogs, theme
from isnady.gui.isnad_page import IsnadPage
from isnady.gui.search_page import SearchPage

# (key, sidebar label, description shown until the page is built)
# every section of the sidebar; the order shown is config.sidebar_order() (Preferences → Sidebar)
SECTIONS = [
    ("search", N_("Search"), N_("Search hadith text, books and grades.")),
    ("books", N_("Books"), N_("The hadith collections in the database and what each source adds.")),
    ("narrators", N_("Narrators"), N_("Every narrator, Sunni and Shia on one page: biography, teachers and students, "
                                      "generation, narrations and every recorded verdict, each by its own tradition's "
                                      "measure.")),
    ("chains", N_("Isnad Chains"), N_("Chains of transmission drawn link by link, with each narrator's standing "
                                      "and whether each link could have met the next.")),
    ("scholars", N_("Hadith Scholars"), N_("The scholars of hadith: their lives, books, teachers and students, "
                                           "and what their collections contain.")),
    ("companions", N_("Companions and the Household"), N_("The ten promised Paradise, the people of the cloak and the "
                                                          "Mothers of the Believers on the Sunni road; the Fourteen "
                                                          "Infallibles on the Shia road — each with the hadith that "
                                                          "names them and what the books hold of them.")),
    ("sira", N_("Sira"), N_("The life of the Prophet ﷺ on one line, from the Year of the Elephant to his death: "
                            "each event with its date, place and verses, Ibn Hisham's chapter and the hadith that "
                            "name it.")),
    ("sahifa", N_("Written sources"), N_("Hammam's sahifa as it stands in the Musnad, beside its parallels; the "
                                         "writings that live in later books; writing in the chains — the Sunni "
                                         "road and the Shia road apart.")),
    ("genealogy", N_("Genealogies"), N_("The prophets' lineage, Quraysh and the Prophet's family, a narrator's family "
                                       "and his line of learning, drawn as trees.")),
    ("statistics", N_("Statistics"), N_("Narrators, books and grades counted and compared.")),
    ("bookmarks", N_("Bookmarks"), N_("What you marked with ☆, in folders of your own.")),
    ("learn", N_("Learn"), N_("The sciences of hadith: terms, grades, jarh wa ta'dil and the classical works, "
                              "shown on real hadith and real chains.")),
]


def _placeholder(title: str, text: str) -> QWidget:
    page = QWidget()
    page.setObjectName("Page")
    layout = QVBoxLayout(page)
    layout.setContentsMargins(48, 44, 48, 44)
    layout.setAlignment(Qt.AlignmentFlag.AlignTop)
    heading = QLabel(tr(title))
    heading.setObjectName("PageTitle")
    heading.setFont(theme.reading_font(26, bold=True))
    body = QLabel(tr(text))
    body.setObjectName("Lead")
    body.setWordWrap(True)
    body.setMaximumWidth(620)
    note = QLabel(tr("This section is being built."))
    note.setObjectName("Caption")
    layout.addWidget(heading)
    layout.addSpacing(6)
    layout.addWidget(body)
    layout.addSpacing(14)
    layout.addWidget(note)
    return page


class _Nothing:
    """Stands for anything a page that could not be built would have had (signals, methods): does nothing."""

    def __getattr__(self, _name):
        return self

    def __call__(self, *_a, **_k):
        return self

    def __bool__(self) -> bool:
        return False

    def __iter__(self):
        return iter(())


class _BrokenPage(QWidget):
    """A page that could not be built (ROB1): a plain card in its place, the window goes on."""

    def __init__(self, key: str, exc: BaseException, check, sources) -> None:
        super().__init__()
        self.setObjectName("Page")
        from isnady.core import errlog

        errlog.write(f"the page '{key}' could not be built", exc)
        box = QVBoxLayout(self)
        box.setContentsMargins(48, 44, 48, 44)
        box.setAlignment(Qt.AlignmentFlag.AlignTop)
        title = QLabel(tr("This page could not be opened"))
        title.setObjectName("PageTitle")
        title.setFont(theme.reading_font(22, bold=True))
        box.addWidget(title)
        text = QLabel(tr("{error}\n\nThe rest of isnady works. Often the data is incomplete — an import that did not "
                         "finish — or two copies of isnady are installed. The details are written to {log}.",
                         error=f"{type(exc).__name__}: {exc}", log=str(errlog.path())))
        text.setObjectName("Lead")
        text.setWordWrap(True)
        text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(text)
        row = QHBoxLayout()
        for label, slot in ((tr("Check Installation…"), check), (tr("Data Sources…"), sources)):
            b = QPushButton(label)
            b.setObjectName("Quiet")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(slot)
            row.addWidget(b)
        row.addStretch(1)
        box.addSpacing(10)
        box.addLayout(row)

    def __getattr__(self, name):
        return _Nothing()



class _NavDelegate:
    """The Books row of the sidebar with a small "+ Add books" under it while the library has books this computer
    has not (2026-12-18: "Kitaplar kısmında az kitap (hepsi yüklü değilse) varsa hemen altında küçük bir ibare ve
    ikon olsun … add books/kitap ekle"); a click on it opens File → Data Sources."""

    EXTRA = 22


def _nav_delegate(window):
    from PySide6.QtCore import QRect
    from PySide6.QtGui import QColor, QFont
    from PySide6.QtWidgets import QStyledItemDelegate, QStyleOptionViewItem

    class Delegate(QStyledItemDelegate):
        def paint(self, painter, option, index) -> None:
            text = window._add_books_text
            if not text or index.row() != window._books_row():
                super().paint(painter, option, index)
                return
            opt = QStyleOptionViewItem(option)
            opt.rect = option.rect.adjusted(0, 0, 0, -_NavDelegate.EXTRA)
            super().paint(painter, opt, index)
            t = theme.current()
            painter.save()
            font = QFont(option.font)
            font.setPointSizeF(max(7.5, font.pointSizeF() * 0.82))
            painter.setFont(font)
            painter.setPen(QColor(t.gold))
            strip = window._add_books_rect(option.rect)
            painter.drawText(QRect(strip), int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), text)
            painter.restore()

    return Delegate(window.nav)


# the kinds of event the window's filter looks at (the "+ Add books" row, the mouse's back and forward buttons)
_INPUT = frozenset((QEvent.Type.KeyPress, QEvent.Type.Wheel, QEvent.Type.MouseButtonPress))
_FILTERED = frozenset((QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseMove,
                       QEvent.Type.ToolTip)) | _INPUT


class MainWindow(QMainWindow):
    language_switched = Signal()          # another interface language chosen: main.py builds the window again

    def __init__(self) -> None:
        super().__init__()
        from isnady.core import profiles

        person = profiles.name_of(profiles.active())
        self.setWindowTitle(f"isnady — {person}" if person else "isnady")        # the profile in use (PRF1)
        self.resize(1240, 820)
        self.setMinimumSize(900, 600)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(232)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(0, 26, 0, 16)
        side.setSpacing(0)

        wordmark = QLabel("isnady")
        wordmark.setObjectName("Wordmark")
        wordmark.setFont(theme.reading_font(26, bold=True))
        wordmark.setContentsMargins(26, 0, 26, 0)
        arabic = QLabel("إسنادي")                  # as the icon reads, on the phone and here
        arabic.setObjectName("WordmarkArabic")
        arabic.setFont(theme.reading_font(17))
        arabic.setContentsMargins(26, 0, 26, 0)
        arabic.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute
                            | Qt.AlignmentFlag.AlignVCenter)
        side.addWidget(wordmark)
        side.addWidget(arabic)
        side.addSpacing(14)
        # ◀ ▶ back and forward through what was opened (NAV2), like a browser
        self._last_input = 0.0                 # when the reader last typed, clicked or scrolled (PERF3)
        self._history: list[tuple] = []
        self._at = -1
        self._replaying = False
        self._opening = False
        self.back_button = QPushButton("◀")
        self.forward_button = QPushButton("▶")
        history_row = QHBoxLayout()
        history_row.setContentsMargins(22, 0, 22, 0)
        history_row.setSpacing(6)
        for b, step in ((self.back_button, -1), (self.forward_button, +1)):
            b.setObjectName("SidebarLang")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedWidth(44)
            b.clicked.connect(lambda _c=False, d=step: self._go_history(d))
            history_row.addWidget(b)
        history_row.addStretch(1)
        side.addLayout(history_row)
        side.addSpacing(12)

        self.nav = QListWidget()
        self.nav.setObjectName("Nav")
        self.nav.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._add_books_text = ""
        self.nav.setItemDelegate(_nav_delegate(self))
        self.nav.viewport().setMouseTracking(True)       # the hand over "+ Add books" (eventFilter)
        side.addWidget(self.nav, 1)

        # shown only when the check at start finds another copy of isnady (see check_installation_later)
        self.install_notice = QPushButton("⚠  " + tr("Check installation"))
        self.install_notice.setObjectName("SidebarNotice")
        self.install_notice.setCursor(Qt.CursorShape.PointingHandCursor)
        self.install_notice.clicked.connect(self._check_installation)
        self.install_notice.hide()
        side.addWidget(self.install_notice)
        # the two languages, always in sight (L1): the interface (how names and terms are read) and the content
        # (the languages the hadith texts are shown in); each opens its choices
        self.ui_lang_button = QPushButton()
        self.content_lang_button = QPushButton()
        languages = QWidget()
        lang_box = QVBoxLayout(languages)
        lang_box.setContentsMargins(18, 0, 18, 6)
        lang_box.setSpacing(6)
        for button in (self.ui_lang_button, self.content_lang_button):
            button.setObjectName("SidebarLang")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            lang_box.addWidget(button)
        side.addWidget(languages)
        self.ui_lang_button.setMenu(QMenu(self.ui_lang_button))
        self.content_lang_button.setMenu(QMenu(self.content_lang_button))
        self.ui_lang_button.menu().aboutToShow.connect(lambda: self._fill_ui_language_menu(self.ui_lang_button.menu()))
        self.content_lang_button.menu().aboutToShow.connect(
            lambda: self._fill_content_language_menu(self.content_lang_button.menu()))
        self.footer = QLabel(tr("version {version}", version=__version__))
        self.footer.setObjectName("SidebarFooter")
        self.footer.setContentsMargins(26, 0, 26, 0)
        self.footer.setWordWrap(True)
        side.addWidget(self.footer)
        # the two marks at the foot of the side bar, each opening its site (0.8.20, 2026-12-13: "aşağıda bir yerde
        # isnady logo ve linki ve yanına kotan.tech logo ve linki"): isnady → isnady.net, Kotan Tech → kotan.tech
        brands = QWidget()
        brand_box = QHBoxLayout(brands)
        brand_box.setContentsMargins(20, 6, 18, 14)
        brand_box.setSpacing(4)
        icons = resources.files("isnady") / "assets" / "icons"
        for picture, label, url, tip in (("isnady-mark@2x.png", "isnady.net", "https://isnady.net",
                                          tr("isnady on the web: the phone app and the desktop editions")),
                                         ("kotan-tech@2x.png", "kotan.tech", "https://kotan.tech", "Kotan Tech")):
            link = QPushButton(label)
            link.setObjectName("SidebarBrand")
            link.setIcon(QIcon(str(icons / picture)))
            link.setIconSize(QSize(22, 22))
            link.setCursor(Qt.CursorShape.PointingHandCursor)
            link.setToolTip(f"{tip}\n{url}")
            link.clicked.connect(lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            brand_box.addWidget(link)
        brand_box.addStretch(1)
        side.addWidget(brands)

        self.pages = QStackedWidget()
        self.search_page = SearchPage(status_message=self._set_footer)
        self.isnad_page = self._build('chains', lambda: IsnadPage(self.search_page.connection))
        from isnady.gui.narrators_page import NarratorsPage

        self.narrators_page = self._build('narrators', lambda: NarratorsPage(self.search_page.connection, tradition="sunni"))
        from isnady.gui.statistics_page import StatisticsPage

        self.statistics_page = self._build('statistics', lambda: StatisticsPage(self.search_page.connection))
        from isnady.gui.learn_page import LearnPage

        self.learn_page = self._build('learn', lambda: LearnPage(conn_of=self.search_page.connection))
        from isnady.gui.books_page import BooksPage
        from isnady.gui.scholars_page import ScholarsPage

        self.books_page = self._build('books', lambda: BooksPage(self.search_page.connection, self.search_page.make_card))
        self._books_loaded = False

        self.scholars_page = self._build('scholars', lambda: ScholarsPage(self.search_page.connection))
        from isnady.gui.bookmarks_page import BookmarksPage
        from isnady.gui.genealogy_page import GenealogyPage

        self.genealogy_page = self._build('genealogy', lambda: GenealogyPage(self.search_page.connection))
        from isnady.gui.companions_page import CompanionsPage

        self.companions_page = self._build('companions', lambda: CompanionsPage(self.search_page.connection,
                                                                                self.search_page.make_card))
        from isnady.gui.sira_page import SiraPage

        self.sira_page = self._build('sira', lambda: SiraPage(self.search_page.connection))
        from isnady.gui.sahifa_page import SahifaPage

        self.sahifa_page = self._build('sahifa', lambda: SahifaPage(self.search_page.connection,
                                                                    self.search_page.make_card))
        self.bookmarks_page = self._build('bookmarks', lambda: BookmarksPage(self.search_page.connection))
        self._page_of = {"search": self.search_page, "chains": self.isnad_page, "narrators": self.narrators_page,
                         "scholars": self.scholars_page, "books": self.books_page, "statistics": self.statistics_page,
                         "learn": self.learn_page, "genealogy": self.genealogy_page, "bookmarks": self.bookmarks_page,
                         "companions": self.companions_page, "sahifa": self.sahifa_page,
                         "sira": self.sira_page}
        self._fill_sidebar()
        self.search_page.open_chain.connect(self._open_chain)
        # pages drawn when first opened, not at start (Bayram 2026-10-12: "çok hızlı"); a change of the data marks
        # them to be drawn again when next opened (the one in view at once)
        self._lazy = {"chains": self.isnad_page.refresh, "narrators": self.narrators_page.refresh,
                      "scholars": self.scholars_page.refresh}
        if hasattr(self.companions_page, "refresh"):
            self._lazy["companions"] = self.companions_page.refresh
        if hasattr(self.sira_page, "refresh"):
            self._lazy["sira"] = self.sira_page.refresh
            self.sira_page.open_chapter.connect(self._open_chapter)
            self.sira_page.open_verse.connect(self._open_verse)
            self.sira_page.search.connect(self._search_phrase)
            self.search_page.data_changed.connect(lambda: self._refresh_or_later("sira"))
        if hasattr(self.sahifa_page, "refresh"):
            self._lazy["sahifa"] = self.sahifa_page.refresh
            self.sahifa_page.open_hadith.connect(self._open_in_book)
            self.sahifa_page.open_book.connect(self._open_book)
            self.sahifa_page.wants_sources.connect(lambda: self._preferences("sources"))
            self.search_page.data_changed.connect(lambda: self._refresh_or_later("sahifa"))
        self._pending = set(self._lazy)
        self.nav.currentRowChanged.connect(self._refresh_pending)
        self.search_page.data_changed.connect(lambda: self._refresh_or_later("chains"))
        self.search_page.data_changed.connect(lambda: self._refresh_or_later("narrators"))
        self.narrators_page.open_chain.connect(self._open_chain)
        self.narrators_page.open_sources.connect(lambda: self._preferences("sources"))
        self.isnad_page.open_narrator.connect(self._open_narrator)
        self.isnad_page.open_in_book.connect(self._open_in_book)
        self.isnad_page.open_tree.connect(self._open_tree)
        self.isnad_page.find_narrator.connect(self._find_narrator)
        self.scholars_page.open_narrator.connect(self._open_narrator)
        if hasattr(self.companions_page, "open_narrator"):
            self.companions_page.open_narrator.connect(self._open_narrator)
            self.companions_page.open_tree.connect(self._open_tree)
        self.scholars_page.open_chain.connect(self._open_chain)
        self.scholars_page.open_book.connect(self._open_book)
        self.search_page.data_changed.connect(lambda: self._refresh_or_later("scholars"))
        self.books_page.open_chain.connect(self._open_chain)
        self.books_page.open_narrator.connect(self._open_narrator)
        self.books_page.search_in_chapter.connect(self._search_in_chapter)
        self.books_page.wants_export.connect(
            lambda key, chapter: self.export_dialog("book", book=key, format="pdf", chapter=chapter or None))
        self.search_page.open_book.connect(self._open_in_book)
        self.search_page.open_verse.connect(self._open_verse)
        if hasattr(self.books_page, "quran"):
            self.books_page.quran.open_hadith.connect(self._open_in_book)
        self.search_page.open_person.connect(self._open_person)
        self.search_page.open_scholar.connect(self._open_scholar)
        self.search_page.open_narrator.connect(self._open_narrator)
        self.search_page.open_tree.connect(self._open_tree)
        self.search_page.find_narrator.connect(self._find_narrator)
        self.search_page.wants_sources.connect(lambda: self._preferences("sources"))
        self.search_page.wants_languages.connect(lambda: self._preferences("books"))
        self.search_page.wants_bookmarks.connect(lambda: self.nav.setCurrentRow(self._row("bookmarks")))
        self.search_page.wants_export.connect(lambda ref: self.export_dialog("hadith", refs=ref))
        self.search_page.wants_search_export.connect(
            lambda words, filters: self.export_dialog("search", query=words, search=filters))
        self.search_page.retry_requested.connect(self.language_switched)   # main.py builds the window again
        self.search_page.open_term.connect(self._open_term)
        self.search_page.data_changed.connect(lambda: setattr(self, "_books_loaded", False))
        self.nav.currentRowChanged.connect(self._load_books_when_shown)
        self.narrators_page.open_in_book.connect(self._open_person_in_book)
        self._statistics_loaded = False
        self.statistics_page.open_hadith.connect(self._open_in_book)
        self.statistics_page.open_narrator.connect(self._open_narrator)
        self.statistics_page.open_sources.connect(lambda: self._preferences("sources"))
        self.search_page.data_changed.connect(lambda: setattr(self, "_statistics_loaded", False))
        self.nav.currentRowChanged.connect(self._load_statistics_when_shown)
        # GEN1 and BM1
        self.nav.currentRowChanged.connect(lambda row: row == self._row("genealogy") and self.genealogy_page.ensure())
        self.genealogy_page.open_narrator.connect(self._open_narrator)
        self.genealogy_page.open_hadith.connect(self._open_in_book)
        self.genealogy_page.open_book.connect(self._open_book)
        self.narrators_page.open_genealogy.connect(self._open_genealogy)
        self.narrators_page.open_narrator.connect(self._open_narrator)
        self.narrators_page.open_book.connect(self._open_book)
        self.narrators_page.find_name.connect(self._find_narrator)
        # what is picked inside a page goes into Back and Forward too (NAV2b, Bayram's 11 October list): a narrator in
        # the list, a scholar or hafiz, a book and a chapter of Books, a term of Learn
        for page, signal, kind in ((self.narrators_page, "visited", "narrator"), (self.scholars_page, "visited", "scholar"),
                                   (self.books_page, "visited_book", "book"),
                                   (self.books_page, "visited_chapter", "chapter"), (self.learn_page, "visited", "term"),
                                   (self.companions_page, "visited", "group"),
                                   (self.sahifa_page, "visited", "sahifa"), (self.sira_page, "visited", "sira")):
            if hasattr(page, signal):     # a page that could not be built has none (ROB1)
                getattr(page, signal).connect(lambda ref, k=kind: self._visited((k, ref)))
        self.scholars_page.find_name.connect(self._find_narrator)
        self.genealogy_page.find_name.connect(self._find_narrator)
        self.bookmarks_page.open_hadith.connect(self._open_in_book)
        self.bookmarks_page.open_narrator.connect(self._open_narrator)
        self.bookmarks_page.open_scholar.connect(self._open_scholar)
        self.bookmarks_page.open_term.connect(self._open_term)
        self.bookmarks_page.open_chapter.connect(self._open_chapter)
        self.bookmarks_page.open_tree.connect(self._open_tree)
        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.nav.currentRowChanged.connect(self._retheme_when_shown)
        self.nav.currentRowChanged.connect(self._section_shown)
        self.nav.setCurrentRow(0)
        QApplication.instance().installEventFilter(self)       # the mouse's back and forward buttons
        QTimer.singleShot(1500, self.update_add_books)        # "+ Add books" under Books, when some are missing
        QTimer.singleShot(5000, self.takhrij_from_pack)       # the roads' takhrij from isnady-data, once (0.8.39)

        central = QWidget()
        row = QHBoxLayout(central)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addWidget(sidebar)
        row.addWidget(self.pages, 1)
        self.setCentralWidget(central)
        self.statusBar().hide()
        from isnady.gui.jobs import Jobs

        self.jobs = Jobs(self)               # long exports beside the window, in the bottom bar (EX3)
        self._open_dialogs: list = []
        self._build_menus()
        self._update_language_buttons()

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt's name)
        """Closing while an import runs: say what happens, and on yes really end — an import left running in the
        background kept the database locked for the next start ("database is locked", 2026-10-11)."""
        from PySide6.QtWidgets import QMessageBox

        from isnady.gui import sources_page

        exporting = self.jobs.running() if hasattr(self, "jobs") else []
        if exporting:
            answer = QMessageBox.question(
                self, tr("An export is running"),
                tr("An export is still being written. If isnady closes now, it is stopped and its unfinished file "
                   "removed.\n\nClose isnady?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.jobs.stop_all()
        running = [w for w in sources_page._LIVE_WORKERS if w.isRunning()]
        if running:
            answer = QMessageBox.question(
                self, tr("An import is running"),
                tr("Books are being imported. If isnady closes now, the book being imported is not kept (the books "
                   "already imported stay); it can be imported again from File → Data Sources.\n\nClose isnady?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        super().closeEvent(event)

    # --------------------------------------------------------------- the sidebar's order
    def _toggle_guesses(self, checked: bool = False) -> None:
        """Tools → Narrator Guesses: isnady's own inference on or off, after saying what it is."""
        from PySide6.QtWidgets import QMessageBox

        search = self.search_page
        if checked:
            text = tr("By default isnady links a name of a chain to a narrator only by the rijal works' own words: his "
                      "name as Ibn Hajar, al-Najashi or al-Tusi gives it, the book's mark, the order of generations, "
                      "his patron, his father's name in his son's entry, the compiler's own teacher.\n\n"
                      "Turned on, isnady also guesses by its own rules: which teacher and student are seen together "
                      "in other chains, the famous narrator of a bare name, its lists of who narrates from whom, a "
                      "name found inside an entry, a father weighed from his son's nasab. These are isnady's "
                      "inference, not the scholars' words: each narrator found this way is marked \"isnady's "
                      "guess\" in the chain, with the reason.\n\nTurn the guesses on and identify the narrators "
                      "again?")
        else:
            text = tr("Remove isnady's guesses and identify the narrators again by the rijal works' own words "
                      "alone? The names only isnady's rules decided are left unidentified.")
        answer = QMessageBox.question(self, tr("Narrator Guesses (isnady's Own Inference)"), text)
        if answer != QMessageBox.StandardButton.Yes:
            self._guess_action.setChecked(not checked)
            return
        search.set_narrator_guesses(checked)

    def _narrator_rules(self) -> None:
        from isnady.gui.narrator_rules_dialog import open_dialog

        open_dialog(self)

    def _clear_cache(self) -> None:
        from PySide6.QtWidgets import QMessageBox

        from isnady.core import cache

        files, size = cache.info()
        n = cache.clear()
        QMessageBox.information(self, tr("Clear the Cache"), tr(
            "{n} kept file(s) deleted ({size:,.0f} KB). isnady counts them again when a page next needs them; "
            "this is needed only if something looks out of date.", n=n, size=size / 1024))

    def _refresh_pending(self, row: int) -> None:
        key = self._order[row] if 0 <= row < len(self._order) else None
        if key is not None:
            from isnady.core import log

            log.get("window").debug("page %s", key)
        if key in self._pending:
            self._pending.discard(key)
            from isnady.core import log

            with log.timed("window", f"page {key} drawn"):
                self._lazy[key]()

    def showEvent(self, event) -> None:  # noqa: N802 (Qt's name)
        super().showEvent(event)
        if not getattr(self, "_warming", False):
            self._warming = True
            # the pages left for later are drawn while nobody waits, one at a time, right after the window shows:
            # a fast start AND instant switching (2026-10-12: drawn only on the first click, switching felt slower)
            from PySide6.QtCore import QTimer

            # what the pages count over the whole database, counted beside the window when not kept yet (0.8.59,
            # core.ready): the pages drawn ahead wait for it rather than count it here while the window holds
            self._make_ready()
            QTimer.singleShot(300, self._warm_next)
            # the words of every text (the spellings of a search, 0.5 s) read on their own connection in the
            # background, so the first search does not wait for them (PERF3)
            import threading

            def words() -> None:
                try:
                    from isnady.core import search as core_search
                    from isnady.data import db

                    conn = db.connect()
                    try:
                        core_search._vocabulary(conn)
                    finally:
                        conn.close()
                except Exception:  # noqa: BLE001 — the first search reads them itself
                    pass

            threading.Thread(target=words, daemon=True).start()
            # the written sources are counted in the background a little later, so their page opens at once
            # (0.8.59: core.ready counts them too, first; these find them kept and only count what it could not)
            if hasattr(self.sahifa_page, "warm"):
                QTimer.singleShot(4000, lambda: self._after_ready(self.sahifa_page.warm))
            QTimer.singleShot(6000, lambda: self._after_ready(self._count_prophets))
            QTimer.singleShot(2500, lambda: self._after_ready(self._count_pairs))
            # Windows: shortcuts that start a broken pip launcher (pythonww.exe) written anew to start pythonw.exe
            # -m isnady, quietly, in the background (2026-12-16)
            import os

            if os.name == "nt":
                import threading

                def mend() -> None:
                    try:
                        from isnady.core import log, shortcut

                        for what, path in shortcut.repair():
                            log.get("window").info("shortcut %s written anew: %s", what, path)
                    except Exception:  # noqa: BLE001 — the shortcut stays as it was
                        pass

                threading.Thread(target=mend, daemon=True).start()

    def _count_prophets(self) -> None:
        """The prophets' hadith of the Genealogies counted beside the window, in a process of its own, when they are
        not kept yet (after an update): the page then opens at once (PERF4)."""
        import threading

        def run() -> None:
            from isnady.core import genealogy, stats_jobs
            from isnady.data import db

            try:
                conn = db.connect()
                try:
                    if genealogy.prophets_counted(conn):
                        return
                finally:
                    conn.close()
                stats_jobs.task("prophets")
            except Exception:  # noqa: BLE001 — the page counts them itself when opened
                pass

        threading.Thread(target=run, name="prophets-count", daemon=True).start()

    def _count_pairs(self) -> None:
        """How often each two narrators meet in the chains, counted once in a process of its own when not kept yet
        (after an update): an isnad tree then reads them from memory (PERF5)."""
        import threading

        def run() -> None:
            from isnady.core import cache, stats_jobs
            from isnady.core import isnad as core_isnad
            from isnady.data import db

            try:
                conn = db.connect()
                try:
                    if cache.ready(conn, core_isnad.PAIRS) is not None:
                        return
                finally:
                    conn.close()
                stats_jobs.task("pairs")
            except Exception:  # noqa: BLE001 — a tree counts its own links until they are kept
                pass

        threading.Thread(target=run, name="pairs-count", daemon=True).start()

    def _make_ready(self) -> None:
        """core.ready's counts made in a process of its own when any is missing (after a new database, an import or
        an update); meanwhile _warm_next waits, at most two minutes."""
        import threading

        self._ready_busy = True
        self._ready_since = time.monotonic()

        def run() -> None:
            try:
                from isnady.core import ready, stats_jobs
                from isnady.data import db

                conn = db.connect()
                try:
                    if not ready.missing(conn):
                        return
                finally:
                    conn.close()
                stats_jobs.task("ready")
            except Exception:  # noqa: BLE001 — each page counts what it needs itself
                pass
            finally:
                self._ready_busy = False

        threading.Thread(target=run, name="ready-counts", daemon=True).start()

    def _after_ready(self, then) -> None:
        """then() once core.ready's counts are made (at most two minutes after the window opened)."""
        from PySide6.QtCore import QTimer

        if getattr(self, "_ready_busy", False) and time.monotonic() - self._ready_since < 120:
            QTimer.singleShot(1000, lambda: self._after_ready(then))
            return
        then()

    def _warm_next(self) -> None:
        from PySide6.QtCore import QTimer

        if getattr(self, "_ready_busy", False) and time.monotonic() - self._ready_since < 120:
            QTimer.singleShot(500, self._warm_next)
            return

        # PERF3 (Bayram 2026-12-22, "arama yazarken kasıyor"): a page drawn ahead holds the window for up to a second;
        # while the reader types, clicks or scrolls it waits until they have stopped for a moment
        if time.monotonic() - self._last_input < 1.5:
            QTimer.singleShot(700, self._warm_next)
            return
        current = self._order[self.nav.currentRow()] if self.nav.currentRow() >= 0 else None
        waiting = [k for k in ("chains", "narrators", "scholars") if k in self._pending and k != current]
        if not waiting:
            if not self._books_loaded and current != "books":
                self._books_loaded = True                 # Books, its first chapter ready too
                self.books_page.refresh()
            return
        key = waiting[0]
        self._pending.discard(key)
        from isnady.core import log

        with log.timed("window", f"page {key} drawn ahead"):
            self._lazy[key]()
        QTimer.singleShot(60, self._warm_next)

    def _refresh_or_later(self, key: str) -> None:
        if self._order[self.nav.currentRow()] == key if self.nav.currentRow() >= 0 else False:
            self._pending.discard(key)
            self._lazy[key]()
        else:
            self._pending.add(key)

    def _row(self, key: str) -> int:
        return self._order.index(key)

    def _fill_sidebar(self) -> None:
        """The sections in the order chosen (config.sidebar_order), each with its page in the same place."""
        from isnady import config

        labels = {k: l for k, l, _t in SECTIONS}
        self._order = config.sidebar_order()
        self.nav.blockSignals(True)
        self.nav.clear()
        while self.pages.count():
            self.pages.removeWidget(self.pages.widget(0))
        for key in self._order:
            sign = theme.NAV_SIGNS.get(key, "") if theme.current().nav_signs else ""
            self.nav.addItem((sign + "   " if sign else "") + tr(labels[key]))
            self.nav.item(self.nav.count() - 1).setSizeHint(QSize(0, self._nav_height(key, sign)))
            self.pages.addWidget(self._page_of[key])
        self.nav.blockSignals(False)

    def _resign_sidebar(self) -> None:
        """The sections' signs shown or taken away when the theme changes (UI-FRESH)."""
        labels = {k: l for k, l, _t in SECTIONS}
        signs = theme.current().nav_signs
        for row, key in enumerate(getattr(self, "_order", [])):
            item = self.nav.item(row)
            if item is None:
                continue
            sign = theme.NAV_SIGNS.get(key, "") if signs else ""
            item.setText((sign + "   " if sign else "") + tr(labels[key]))
            item.setSizeHint(QSize(0, self._nav_height(key, sign)))

    def _nav_height(self, key: str, sign: str) -> int:
        return (44 if sign else 38) + (_NavDelegate.EXTRA if key == "books" and self._add_books_text else 0)

    def _books_row(self) -> int:
        order = getattr(self, "_order", [])
        return order.index("books") if "books" in order else -1

    def _add_books_rect(self, rect):
        """Where "+ Add books" stands in the Books row: under its name, as far in as the name."""
        from PySide6.QtCore import QRect

        return QRect(rect.left() + 12 + 16 + (30 if theme.current().nav_signs else 0),
                     rect.bottom() - _NavDelegate.EXTRA - 2, rect.width() - 60, _NavDelegate.EXTRA)

    def update_add_books(self) -> None:
        """How many books of the library are not on this computer: "+ Add books" under Books while there are."""
        missing = 0
        conn = self.search_page.connection()
        if conn is not None:
            try:
                from isnady.core import catalog

                have = {r[0] for r in conn.execute("SELECT key FROM sources")}
                missing = sum(1 for e in catalog.builtin_entries()
                              if e.kind != "quran" and e.source_key and e.source_key not in have)
            except Exception:  # noqa: BLE001 — the repository not readable: nothing said
                missing = 0
        text = ("＋  " + tr("Add books") + f"  ({missing})") if missing else ""
        self._missing_books = missing
        if text == self._add_books_text:
            return
        self._add_books_text = text
        row = self._books_row()
        item = self.nav.item(row) if row >= 0 else None
        if item is not None:
            sign = theme.NAV_SIGNS.get("books", "") if theme.current().nav_signs else ""
            item.setSizeHint(QSize(0, self._nav_height("books", sign)))
        self.nav.viewport().update()

    def _on_add_books(self, pos) -> bool:
        if not self._add_books_text:
            return False
        item = self.nav.itemAt(pos)
        if item is None or self.nav.row(item) != self._books_row():
            return False
        return self._add_books_rect(self.nav.visualItemRect(item)).adjusted(-8, 0, 0, 2).contains(pos)

    def apply_sidebar_order(self) -> None:
        """Preferences → Sidebar changed the order: the same page stays in view, the shortcuts follow the order."""
        current = self._order[self.nav.currentRow()] if self.nav.currentRow() >= 0 else "search"
        self._fill_sidebar()
        self.nav.blockSignals(True)
        self.nav.setCurrentRow(self._row(current))
        self.nav.blockSignals(False)
        self.pages.setCurrentIndex(self._row(current))
        self._refresh_pending(self._row(current))
        actions = getattr(self, "_section_actions", {})
        menu = getattr(self, "_view_menu", None)
        if menu is None or not actions:
            return
        anchor = next((a for a in menu.actions() if a not in actions.values()), None)
        for action in actions.values():         # the View menu in the same order, Ctrl+1 … Ctrl+9 with it
            menu.removeAction(action)
        for i, key in enumerate(self._order):
            menu.insertAction(anchor, actions[key])
            actions[key].setShortcut(QKeySequence(f"Ctrl+{i + 1}"))

    # --------------------------------------------------------------- menus
    # ------------------------------------------------------------------ profiles (PRF1)
    def _fill_profile_menu(self, menu) -> None:
        """File → Profiles: the profiles to switch to, and making, renaming, deleting, exporting, importing one."""
        from isnady.core import profiles

        menu.clear()
        group = QActionGroup(menu)
        for p in profiles.all_profiles():
            action = menu.addAction(p["name"] or tr("Default"))
            action.setCheckable(True)
            action.setChecked(p["active"])
            group.addAction(action)
            action.triggered.connect(lambda _c=False, pid=p["id"]: self._use_profile(pid))
        menu.addSeparator()
        menu.addAction(tr("New Profile…"), self._new_profile).setToolTip(
            tr("Another person's own settings, place in the books and bookmarks; the books are shared"))
        menu.addAction(tr("Rename This Profile…"), self._rename_profile)
        menu.addAction(tr("Delete a Profile…"), self._delete_profile)
        menu.addSeparator()
        menu.addAction(tr("Export This Profile…"), self._export_profile).setToolTip(
            tr("One file with this profile's settings, place and bookmarks — for another computer"))
        menu.addAction(tr("Import a Profile…"), self._import_profile)

    def _use_profile(self, pid: str) -> None:
        from isnady.core import profiles

        if pid == profiles.active():
            return
        profiles.switch(pid)
        self.language_switched.emit()        # main.py builds the window again, with this profile's settings

    def _profile_error(self, exc) -> None:
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.warning(self, tr("Profiles"), str(exc))

    def _new_profile(self) -> None:
        from PySide6.QtWidgets import QInputDialog

        from isnady.core import profiles

        name, ok = QInputDialog.getText(self, tr("New Profile"), tr("Name of the new profile:"))
        if not ok or not name.strip():
            return
        try:
            pid = profiles.create(name)
        except profiles.ProfileError as exc:
            self._profile_error(exc)
            return
        self._use_profile(pid)

    def _rename_profile(self) -> None:
        from PySide6.QtWidgets import QInputDialog

        from isnady.core import profiles

        pid = profiles.active()
        name, ok = QInputDialog.getText(self, tr("Rename This Profile"), tr("New name:"),
                                        text=profiles.name_of(pid) or tr("Default"))
        if not ok or not name.strip():
            return
        try:
            profiles.rename(pid, name)
        except profiles.ProfileError as exc:
            self._profile_error(exc)
            return
        self.setWindowTitle(f"isnady — {name.strip()}")

    def _delete_profile(self) -> None:
        from PySide6.QtWidgets import QInputDialog, QMessageBox

        from isnady.core import profiles

        others = [p for p in profiles.all_profiles() if p["id"] not in (profiles.DEFAULT, profiles.active())]
        if not others:
            QMessageBox.information(self, tr("Profiles"), tr("There is no other profile to delete. The first profile and "
                                                            "the one in use cannot be deleted."))
            return
        names = [p["name"] for p in others]
        name, ok = QInputDialog.getItem(self, tr("Delete a Profile"),
                                        tr("Its settings, place and bookmarks are deleted; the books stay."), names, 0, False)
        if not ok:
            return
        try:
            profiles.delete(others[names.index(name)]["id"])
        except profiles.ProfileError as exc:
            self._profile_error(exc)

    def _export_profile(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        from isnady.core import profiles

        pid = profiles.active()
        suggested = (profiles.name_of(pid) or "default") + profiles.EXTENSION
        path, _f = QFileDialog.getSaveFileName(self, tr("Export This Profile"), suggested,
                                               tr("isnady profile") + f" (*{profiles.EXTENSION})")
        if not path:
            return
        if not path.endswith(profiles.EXTENSION):
            path += profiles.EXTENSION
        try:
            written = profiles.export(pid, path)
        except (OSError, profiles.ProfileError) as exc:
            self._profile_error(exc)
            return
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.information(self, tr("Profiles"), tr("Written: {path}", path=str(written)))

    def _import_profile(self) -> None:
        from PySide6.QtWidgets import QFileDialog, QMessageBox

        from isnady.core import profiles

        path, _f = QFileDialog.getOpenFileName(self, tr("Import a Profile"), "",
                                               tr("isnady profile") + f" (*{profiles.EXTENSION} *.zip)")
        if not path:
            return
        try:
            pid = profiles.import_file(path)
        except profiles.ProfileError as exc:
            self._profile_error(exc)
            return
        answer = QMessageBox.question(self, tr("Profiles"),
                                      tr("Imported as {name}. Use it now?", name=profiles.name_of(pid)))
        if answer == QMessageBox.StandardButton.Yes:
            self._use_profile(pid)

    def _action(self, menu, text: str, slot, shortcut=None, tip: str = "") -> QAction:
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        if tip:
            action.setStatusTip(tip)
            action.setToolTip(tip)
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    def _build_menus(self) -> None:
        bar = self.menuBar()
        search = self.search_page

        file_menu = bar.addMenu(tr("&File"))
        self._action(file_menu, tr("Data Sources…"), lambda: self._preferences("sources"), "Ctrl+Shift+I",
                     tip=tr("Import built-in sources with one click, or add your own"))
        self._action(file_menu, tr("Open Data Folder"), self._open_data_folder,
                     tip=tr("Open the folder that holds the isnady database"))
        file_menu.addSeparator()
        self._action(file_menu, tr("Export…"), lambda: self.export_dialog(), "Ctrl+E",
                     tip=tr("Hadith, a book or chapter, search results, bookmarks, narrators, the isnad network, "
                            "settings, a profile or everything of yours, in the format you choose"))
        self._action(file_menu, tr("Import…"), lambda: self.import_dialog(), "Ctrl+Shift+E",
                     tip=tr("Bring back a book, bookmarks, settings, a profile or a backup from a file"))
        file_menu.addSeparator()
        profile_menu = file_menu.addMenu(tr("Profiles"))
        profile_menu.setToolTipsVisible(True)
        profile_menu.aboutToShow.connect(lambda m=profile_menu: self._fill_profile_menu(m))
        file_menu.addSeparator()
        self._action(file_menu, tr("Quit"), QApplication.quit, "Ctrl+Q")

        edit_menu = bar.addMenu(tr("&Edit"))
        self._action(edit_menu, tr("Find"), self._find, QKeySequence.StandardKey.Find)
        self._action(edit_menu, tr("Copy"), self._copy, QKeySequence.StandardKey.Copy)
        edit_menu.addSeparator()
        for text, step, key, standard in ((tr("Back"), -1, "Alt+Left", QKeySequence.StandardKey.Back),
                                          (tr("Forward"), +1, "Alt+Right", QKeySequence.StandardKey.Forward)):
            action = self._action(edit_menu, text, lambda _c=False, d=step: self._go_history(d))
            keys = [QKeySequence(key)]                 # and the platform's own (Cmd+[ on a Mac), once each
            keys += [k for k in QKeySequence.keyBindings(standard) if k.toString() != keys[0].toString()]
            action.setShortcuts(keys)
        edit_menu.addSeparator()
        self._action(edit_menu, tr("Preferences…"), lambda: self._preferences(), "Ctrl+,",
                     tip=tr("Fonts, sizes and colours for each script, theme colours, interface font"))

        view_menu = bar.addMenu(tr("&View"))
        self._section_actions = {}
        self._view_menu = view_menu
        for i, key in enumerate(self._order):
            label = dict((k, l) for k, l, _t in SECTIONS)[key]
            self._section_actions[key] = self._action(view_menu, tr(label),
                                                      lambda _c=False, k=key: self.nav.setCurrentRow(self._row(k)),
                                                      f"Ctrl+{i + 1}")
        view_menu.addSeparator()
        ui_menu = view_menu.addMenu(tr("Interface Language"))
        ui_menu.aboutToShow.connect(lambda: self._fill_ui_language_menu(ui_menu))
        content_menu = view_menu.addMenu(tr("Content Languages"))
        content_menu.aboutToShow.connect(lambda: self._fill_content_language_menu(content_menu))
        theme_menu = view_menu.addMenu(tr("Theme"))
        group = QActionGroup(self)
        self._theme_actions = {}
        choices = ([("system", tr("Follow system (Sky / Starry Night)"))]
                   + [(k, tr(v[0])) for k, v in theme.THEMES.items()])
        for n, (mode, label) in enumerate(choices):
            action = self._action(theme_menu, label, lambda _c=False, m=mode: self._set_theme(m))
            action.setCheckable(True)
            action.setChecked(theme.theme_mode() == mode)
            group.addAction(action)
            self._theme_actions[mode] = action
            if n == 0:
                theme_menu.addSeparator()
        theme_menu.addSeparator()
        self._action(theme_menu, tr("Choose with previews…"), lambda: self._preferences("themes"))
        text_menu = view_menu.addMenu(tr("Reading Text Size"))
        self._action(text_menu, tr("Larger"), lambda: self._change_text_scale(+1), "Ctrl++")
        self._action(text_menu, tr("Smaller"), lambda: self._change_text_scale(-1), "Ctrl+-")
        self._action(text_menu, tr("Default Size"), lambda: self._change_text_scale(0), "Ctrl+0")
        view_menu.addSeparator()
        self._action(view_menu, tr("Full Screen"), self._toggle_full_screen, "F11")

        tools_menu = bar.addMenu(tr("&Tools"))
        self._action(tools_menu, tr("Clear the Cache"), self._clear_cache,
                     tip=tr("Delete what isnady keeps so pages open fast; it is counted again when next needed"))
        self._action(tools_menu, tr("Rebuild Search Index"), lambda: search.rebuild_index(),
                     tip=tr("Rebuild the search index from every imported text"))
        self._action(tools_menu, tr("Read Chains Again"), lambda: search.rebuild_chains(),
                     tip=tr("Read every chain of transmission from the Arabic texts again"))
        self._action(tools_menu, tr("Identify Narrators Again"), lambda: search.identify_narrators(),
                     tip=tr("Match every name in the chains against the imported rijal works again"))
        # 0.7.8: isnady's own inference about who a narrator is — off unless turned on here, marked where it decides
        self._guess_action = self._action(
            tools_menu, tr("Narrator Guesses (isnady's Own Inference)…"), self._toggle_guesses,
            tip=tr("Also identify narrators by isnady's own rules, not only by the rijal works' words; every "
                   "narrator found this way is marked as isnady's guess"))
        self._guess_action.setCheckable(True)
        tools_menu.aboutToShow.connect(lambda: self._guess_action.setChecked(search.narrator_guesses_on()))
        # 0.8.0: every way of identifying a narrator, its parameters and how many links it decided
        self._action(tools_menu, tr("Narrator Identification…"), self._narrator_rules,
                     tip=tr("How isnady identifies the narrators: every way, its parameters and what it decided; "
                            "change them and identify the narrators again"))
        tools_menu.addSeparator()
        self._action(tools_menu, tr("Create Desktop Shortcut…"), self._create_shortcut,
                     tip=tr("Put isnady on the desktop and in the applications menu, with its icon"))
        tools_menu.addSeparator()
        self._action(tools_menu, tr("Build AI Indexes (Meaning, Takhrij)"), lambda: search.build_meaning_index(),
                     tip=tr("Learn the meaning index (Match → By meaning) and find the narrations of each hadith "
                           "across the books (Also narrated in)"))

        help_menu = bar.addMenu(tr("&Help"))
        self._action(help_menu, tr("Search Tips"), lambda: dialogs.search_tips(self).exec())
        self._action(help_menu, tr("Keyboard Shortcuts"), lambda: dialogs.shortcuts(self).exec())
        help_menu.addSeparator()
        self._action(help_menu, tr("Check for Updates…"), self._check_updates,
                     tip=tr("The latest isnady on PyPI and npm, what is new, and the update"))
        self._action(help_menu, tr("Check Installation…"), self._check_installation,
                     tip=tr("Every copy of isnady on this computer, and which one really runs"))
        self._action(help_menu, tr("Log…"), self.show_log, "Ctrl+Shift+L",
                     tip=tr("What isnady did and what went wrong, followed live; the crash reports (iy log)"))
        self._action(help_menu, tr("Licences"), lambda: dialogs.licenses(self, search.connection()).exec())
        self._action(help_menu, tr("isnady on GitHub"), lambda: QDesktopServices.openUrl(QUrl(dialogs.REPO_URL)))
        self._action(help_menu, tr("Report an Issue"), lambda: QDesktopServices.openUrl(QUrl(dialogs.ISSUES_URL)))
        self._action(help_menu, tr("Share isnady…"), self._share_isnady,
                     tip=tr("A picture inviting to isnady, for WhatsApp, Instagram, X …"))
        help_menu.addSeparator()
        self._action(help_menu, tr("About isnady"), lambda: dialogs.about(self).exec())

    def _share_isnady(self) -> None:
        """Help → Share isnady (0.8.14): the invitation card of the share dialog."""
        from isnady.gui import share_dialog

        share_dialog.open_share(self, None)

    def show_log(self) -> None:
        """Help → Log (LOG1): one log window, raised when already open."""
        from isnady.gui.log_viewer import LogViewer

        viewer = getattr(self, "_log_viewer", None)
        try:
            if viewer is not None and viewer.isVisible():
                viewer.raise_()
                viewer.activateWindow()
                return
        except RuntimeError:
            pass
        self._log_viewer = LogViewer(self)
        self._log_viewer.show()

    def _create_shortcut(self) -> None:
        import html as _html

        from PySide6.QtWidgets import QMessageBox

        from isnady.core import shortcut

        program, args, how = shortcut.launch_command()
        try:
            made = shortcut.create()
        except OSError as exc:
            QMessageBox.warning(self, tr("Create Desktop Shortcut"),
                                tr("The shortcut could not be created.") + f"\n\n{exc}")
            return
        where = {"desktop": tr("On the desktop"), "menu": tr("In the applications menu")}
        lines = "".join(f"<li><b>{where.get(w, w)}</b>: <code>{_html.escape(str(p))}</code></li>" for w, p in made)
        command = _html.escape(" ".join([program, *args]))
        box = QMessageBox(self)
        box.setWindowTitle(tr("Create Desktop Shortcut"))
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText("<p>" + tr("isnady now has a shortcut, with its own icon:") + f"</p><ul>{lines}</ul>"
                    "<p>" + tr("It starts {how}:", how=_html.escape(how)) + f"<br><code>{command}</code></p>"
                    "<p style='color:gray'>" + tr("Making it again replaces it, so after moving isnady or changing how "
                                                  "it is installed, create it once more.") + "</p>")
        box.exec()

    def _load_statistics_when_shown(self, row: int) -> None:
        """Statistics reads (or computes) only when it is opened."""
        if row == self._row("statistics") and not self._statistics_loaded:
            self._statistics_loaded = True
            self.statistics_page.refresh()

    def _load_books_when_shown(self, row: int) -> None:
        """The Books section reads its first chapter only when it is opened, not at start."""
        if row == self._row("books") and not self._books_loaded:
            self._books_loaded = True
            self.books_page.refresh()

    def _build(self, key: str, make):
        """A page, or a plain error card in its place when it cannot be built (ROB1: one page never stops isnady)."""
        try:
            return make()
        except Exception as exc:
            return _BrokenPage(key, exc, lambda: self._check_installation(), lambda: self._preferences("sources"))

    def check_interrupted_import(self) -> None:
        """An import cut short the last time (ROB1): said on the Search page, with where to import again."""
        try:
            from isnady.core import imports

            cut = imports.interrupted()
        except Exception:
            cut = None
        if not cut:
            return
        names = ", ".join(cut["titles"][:6]) + (" …" if len(cut["titles"]) > 6 else "")
        self.search_page._notice = tr("An import did not finish ({when}): {names}. The books imported before it are "
                                      "kept; import the rest again in File → Data Sources.",
                                      when=cut["started"].replace("T", " "), names=names)
        if not self.search_page.query_edit.text().strip():
            self.search_page._show_start()

    # --------------------------------------------------------------- back and forward (NAV2)
    _PLACE_SECTION = {"person_in_book": "books", "book": "books", "in_book": "books", "chapter": "books",
                      "narrator": "narrators", "scholar": "scholars", "term": "learn", "chain": "chains",
                      "tree": "genealogy", "genealogy": "genealogy", "find": "search", "group": "companions", "sahifa": "sahifa", "sira": "sira",
                      "verse": "books"}

    @contextmanager
    def _place(self, entry: tuple):
        """Open something and leave it in the history; the section switch it makes is not a place of its own."""
        before, self._opening = self._opening, True
        try:
            yield
        finally:
            self._opening = before
        self._record(entry)

    def _section_shown(self, row: int) -> None:
        if not self._opening and 0 <= row < len(self._order):
            self._record(("section", self._order[row]))

    def _visited(self, entry: tuple) -> None:
        if not self._opening:            # opened through the window, it is recorded by _place already
            self._record(entry)

    def _record(self, entry: tuple) -> None:
        if self._replaying:
            return
        if 0 <= self._at < len(self._history) and self._history[self._at] == entry:
            return
        del self._history[self._at + 1:]
        self._history.append(entry)
        if len(self._history) > 100:
            del self._history[0]
        self._at = len(self._history) - 1
        self._update_history_buttons()

    def _where(self, entry: tuple) -> str:
        labels = {k: l for k, l, _t in SECTIONS}
        key = entry[1] if entry[0] == "section" else self._PLACE_SECTION.get(entry[0], "search")
        return tr(labels.get(key, key))

    def _update_history_buttons(self) -> None:
        back = self._at > 0
        forward = self._at + 1 < len(self._history)
        self.back_button.setEnabled(back)
        self.forward_button.setEnabled(forward)
        self.back_button.setToolTip(tr("Back to {place} (Alt+Left)", place=self._where(self._history[self._at - 1]))
                                    if back else tr("Back (Alt+Left)"))
        self.forward_button.setToolTip(tr("Forward to {place} (Alt+Right)",
                                          place=self._where(self._history[self._at + 1]))
                                       if forward else tr("Forward (Alt+Right)"))

    def _go_history(self, step: int) -> None:
        target = self._at + step
        if not 0 <= target < len(self._history):
            return
        self._at = target
        entry = self._history[target]
        self._replaying = True
        try:
            if entry[0] == "section":
                if entry[1] in self._order:
                    self.nav.setCurrentRow(self._row(entry[1]))
            else:
                handler = {"person_in_book": self._open_person_in_book, "book": self._open_book,
                           "in_book": self._open_in_book, "narrator": self._open_narrator,
                           "scholar": self._open_scholar, "term": self._open_term, "chapter": self._open_chapter,
                           "chain": self._open_chain, "tree": self._open_tree,
                           "genealogy": self._open_genealogy, "find": self._find_narrator,
                           "group": self._open_group, "verse": self._open_verse,
                           "sahifa": self._open_sahifa, "sira": self._open_sira}[entry[0]]
                handler(*entry[1:])
        except Exception:                 # a place that is gone (a book removed): stay where we are
            pass
        finally:
            self._replaying = False
        self._update_history_buttons()

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt name)
        # PERF3: every event of the application passes here (400,000 in a few minutes): the rare kinds are told first
        kind = event.type()
        if kind not in _FILTERED:
            return False
        if kind in _INPUT:
            self._last_input = time.monotonic()
            if kind != QEvent.Type.MouseButtonPress:
                return False
        if self._add_books_text and obj is self.nav.viewport():
            if kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseMove):
                on = self._on_add_books(event.position().toPoint())
                if kind == QEvent.Type.MouseMove:
                    self.nav.viewport().setCursor(Qt.CursorShape.PointingHandCursor if on
                                                  else Qt.CursorShape.ArrowCursor)
                elif on:
                    if kind == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
                        QTimer.singleShot(0, lambda: self._preferences("sources"))
                    return True
            elif kind == QEvent.Type.ToolTip and self._on_add_books(event.pos()):
                from PySide6.QtWidgets import QToolTip

                QToolTip.showText(event.globalPos(), tr("{n} books of the library are not on this computer yet. "
                                                        "Click to add them (File → Data Sources).",
                                                        n=self._missing_books), self.nav)
                return True
        if kind == QEvent.Type.MouseButtonPress and self.isActiveWindow():
            if event.button() == Qt.MouseButton.BackButton:
                self._go_history(-1)
                return True
            if event.button() == Qt.MouseButton.ForwardButton:
                self._go_history(+1)
                return True
        return super().eventFilter(obj, event)

    def _open_person_in_book(self, person_id: int) -> None:
        with self._place(('person_in_book', person_id)):
            self._books_loaded = True
            self.nav.setCurrentRow(self._row("books"))
            self.books_page.show_person(person_id)

    def _open_book(self, key: str) -> None:
        with self._place(('book', key)):
            self._books_loaded = True
            self.nav.setCurrentRow(self._row("books"))
            self.books_page.refresh()
            self.books_page.select_work(key)

    def _search_in_chapter(self, book: str, chapter_id: int, title: str) -> None:
        """Books → "Search in this chapter": the Search page, that book and chapter only (SRCH-SEC1)."""
        self.nav.setCurrentRow(self._row("search"))
        self.search_page.set_chapter_scope(book, chapter_id, title)

    def _open_in_book(self, hadith_id: int) -> None:
        with self._place(('in_book', hadith_id)):
            self._books_loaded = True
            self.nav.setCurrentRow(self._row("books"))
            self.books_page.show_hadith(hadith_id)

    def _open_narrator(self, person_id: int) -> None:
        with self._place(('narrator', person_id)):
            self.nav.setCurrentRow(self._row("narrators"))
            self.narrators_page.select(person_id)

    def _open_person(self, person_id: int, tradition: str) -> None:
        """A narrator found by Search, Sunni or Shia: on Narrators, which shows each by his tradition's measure."""
        self._open_narrator(person_id)

    def _open_scholar(self, scholar_id: str) -> None:
        with self._place(('scholar', scholar_id)):
            self.nav.setCurrentRow(self._row("scholars"))
            self.scholars_page.select(scholar_id)

    def _find_narrator(self, name: str) -> None:
        """A name of a chain isnady could not tell (several narrators bear it): the narrators of that name, on Search."""
        with self._place(("find", name)):
            self.nav.setCurrentRow(self._row("search"))
            self.search_page.search_for(name, "narrators")

    def _open_tree(self, which: str, target) -> None:
        with self._place(('tree', which, target)):
            self.nav.setCurrentRow(self._row("genealogy"))
            self.genealogy_page.open_place(which, target)

    def _open_genealogy(self, person_id: int, which: str) -> None:
        with self._place(('genealogy', person_id, which)):
            self.nav.setCurrentRow(self._row("genealogy"))
            self.genealogy_page.show_person(person_id, which)

    def _open_verse(self, sura: int, ayah: int | None = None) -> None:
        with self._place(('verse', sura, ayah)):
            self._books_loaded = True
            self.nav.setCurrentRow(self._row("books"))
            self.books_page.show_verse(sura, ayah)

    def _open_sira(self, event_id: str) -> None:
        with self._place(('sira', event_id)):
            self.nav.setCurrentRow(self._row("sira"))
            self.sira_page.select(event_id)

    def _search_phrase(self, phrase: str) -> None:
        """Sira → the hadith that name an event: the Search page with that phrase."""
        self.nav.setCurrentRow(self._row("search"))
        combo = self.search_page.mode_combo           # the words in that order, as the count on the Sira page
        combo.setCurrentIndex(max(0, combo.findData("phrase")))
        self.search_page.search_for(phrase, "hadith")

    def _open_sahifa(self, source_id: str) -> None:
        with self._place(('sahifa', source_id)):
            self.nav.setCurrentRow(self._row("sahifa"))
            self.sahifa_page.select(source_id)

    def _open_group(self, group_id: str) -> None:
        with self._place(('group', group_id)):
            self.nav.setCurrentRow(self._row("companions"))
            self.companions_page.select(group_id)

    def _open_term(self, term_id: str) -> None:
        with self._place(('term', term_id)):
            self.nav.setCurrentRow(self._row("learn"))
            self.learn_page.show_term(term_id)

    def _open_chapter(self, chapter_id: int) -> None:
        with self._place(('chapter', chapter_id)):
            self._books_loaded = True
            self.nav.setCurrentRow(self._row("books"))
            self.books_page.show_chapter(chapter_id)

    def _open_chain(self, hadith_id: int) -> None:
        with self._place(('chain', hadith_id)):
            self.nav.setCurrentRow(self._row("chains"))
            self.isnad_page.show_hadith(hadith_id)

    def _open_data_folder(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(data_dir())))

    def _find(self) -> None:
        self.nav.setCurrentRow(self._row("search"))
        self.search_page.focus_search()

    def _copy(self) -> None:
        widget = QApplication.focusWidget()
        if hasattr(widget, "copy"):
            widget.copy()
        elif hasattr(widget, "selectedText") and widget.selectedText():
            QApplication.clipboard().setText(widget.selectedText())

    def check_installation_later(self) -> None:
        """At start, quietly look for other copies of isnady; show the notice only if something is wrong.

        A newer isnady cannot be shadowed while it runs, but it CAN see an older copy that would start
        from another command (an old ~/.local copy after a system-wide upgrade, 2026-09-30).
        """
        from PySide6.QtCore import QThread, Signal

        from isnady import doctor

        class _Quiet(QThread):
            done = Signal(object)

            def run(self) -> None:
                try:
                    self.done.emit(doctor.diagnose(check_pypi=False))
                except Exception:      # a check that fails must never disturb the window
                    pass

        worker = _Quiet()
        self._install_check = worker            # kept until Qt reports it finished
        worker.finished.connect(lambda: setattr(self, "_install_check", None))
        worker.done.connect(self._install_checked)
        worker.start()

    def takhrij_from_pack(self) -> None:
        """At start, quietly: the same hadith across the books from isnady-data's pack when this database has books
        but no takhrij yet (or the pack's, kept up to date), so the roads need no iy ai build (0.8.39)."""
        from PySide6.QtCore import QThread, Signal

        from isnady.core import packs

        if packs.mode() != "packs" or getattr(self, "_takhrij_worker", None) is not None:
            return

        class _Takhrij(QThread):
            done = Signal(object)

            def run(self) -> None:
                from isnady.core import stats_jobs
                from isnady.data import db as _db

                try:
                    conn = _db.connect()
                    try:
                        if not packs.due(conn):            # the packs of this date are in: nothing to start
                            return
                    finally:
                        conn.close()
                    # in a process of its own (PERF4): millions of pairs written beside the window
                    message = stats_jobs.task("takhrij")
                    if message:
                        self.done.emit(message)
                except Exception:  # noqa: BLE001 — a check that fails must never disturb the window
                    pass

        worker = _Takhrij()
        self._takhrij_worker = worker           # kept until Qt reports it finished
        worker.finished.connect(lambda: setattr(self, "_takhrij_worker", None))
        worker.done.connect(self._takhrij_done)
        worker.start()

    def _takhrij_done(self, message: str) -> None:
        self.statusBar().show()
        self.statusBar().showMessage(message, 10000)
        QTimer.singleShot(10000, self.statusBar().hide)

    def _install_checked(self, report) -> None:
        if report.problems:
            self.install_notice.setToolTip("\n".join(report.problems) + "\n\n" + tr(
                "Click for the report and the Update button: every copy is updated where it is installed."))
            self.install_notice.show()
        else:
            self.install_notice.hide()

    def _check_updates(self) -> None:
        from isnady.gui.update_dialog import UpdateDialog

        UpdateDialog(self).exec()

    def _check_installation(self) -> None:
        from isnady.gui.install_dialog import InstallDialog

        dialog = InstallDialog(self)
        dialog.exec()
        if dialog.report is not None:              # the warning in the sidebar follows the last report
            self._install_checked(dialog.report)

    def _preferences(self, tab: str = "") -> None:
        from isnady.gui.preferences import PreferencesDialog

        dialog = PreferencesDialog(self, start_tab=tab)
        dialog.changed.connect(self._apply_settings)
        dialog.data_imported.connect(self._data_imported)
        dialog.languages_changed.connect(self._languages_changed)
        dialog.sidebar_changed.connect(self.apply_sidebar_order)
        dialog.open_book.connect(lambda key: QTimer.singleShot(0, lambda: self._open_book(key)))
        dialog.export_book.connect(lambda key: QTimer.singleShot(0, lambda: self.export_dialog("book", book=key)))
        dialog.exec()

    # --------------------------------------------------------------- export and import (EX1)
    def export_dialog(self, kind: str = "hadith", **preset) -> None:
        from isnady.gui.transfer_dialog import ExportDialog

        # not modal: the window can be used while the dialog is open, and while an export runs (EX3)
        dialog = ExportDialog(self.search_page.connection, self, kind, preset)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._open_dialogs.append(dialog)
        dialog.destroyed.connect(lambda _o=None, d=dialog: d in self._open_dialogs and self._open_dialogs.remove(d))
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def import_dialog(self, kind: str = "book") -> None:
        from isnady.gui.transfer_dialog import ImportDialog

        dialog = ImportDialog(self.search_page.connection, self, kind)
        dialog.data_imported.connect(self._data_imported)
        dialog.settings_imported.connect(self._apply_settings)
        dialog.settings_imported.connect(self._languages_changed)
        dialog.exec()

    # --------------------------------------------------------------- the first start (FR1)
    def offer_first_import(self) -> None:
        """An empty database at the start: ask whether to bring in isnady-data's books — every hadith book and rijal
        work, with one click — then import them in the background; the window stays usable, the progress shows in
        the bar at the bottom. Asked at every start while there is no book (Bayram, 2026-10-24: "ilk calistirildiginda
        hadis kitaplari olmayacagindan otomatik acip icine aktarmayi sorsun! Tek bir onaylama ile kitaplarin hepsini
        yuklesin"; it was asked once only, and never again after "No" or a new database)."""
        from PySide6.QtWidgets import QMessageBox

        from isnady.core import catalog
        from isnady.gui import sources_page

        conn = self.search_page.connection()
        try:
            empty = conn is None or conn.execute("SELECT 1 FROM hadiths LIMIT 1").fetchone() is None
        except Exception:
            empty = False
        if not empty or any(w.isRunning() for w in sources_page._LIVE_WORKERS):
            return
        try:
            entries = catalog.builtin_entries()
        except Exception:
            entries = []
        books = sum(1 for e in entries if e.kind == "hadith")
        rijal = sum(1 for e in entries if e.kind == "rijal")
        if not entries:
            return
        # DB-READY (0.7.5): isnady-data's ready database, offered beside importing book by book when there is one
        # this isnady can open; asked for briefly, so that an offline start is not held up
        from isnady.data import ready

        try:
            offer = ready.available(timeout=5)
        except ready.ReadyError:
            offer = None
        if offer is not None and not offer["usable"]:
            offer = None
        langs = ", ".join(tr(catalog.language_label(c)) for c in catalog.DEFAULT_LANGUAGES)
        text = tr("isnady has no books yet. Import the {books} hadith books and the {rijal} rijal works of "
                  "isnady-data now? Languages: {langs} (others can be added in File → Data Sources).\n\nThe "
                  "import runs in the background and the window can be used meanwhile; the progress is "
                  "shown at the bottom.", books=books, rijal=rijal, langs=langs)
        if offer is not None:
            text += "\n\n" + tr("Or download the ready database of isnady-data, used from the next start:") + " " \
                + sources_page.ready_offer_text(offer)
        box = QMessageBox(QMessageBox.Icon.Question, tr("Import the books?"), text, parent=self)
        go = box.addButton(tr("Import all"), QMessageBox.ButtonRole.AcceptRole)
        quick = (box.addButton(tr("Download the ready database"), QMessageBox.ButtonRole.ActionRole)
                 if offer is not None else None)
        box.addButton(tr("Not now"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(go)
        box.exec()
        if box.clickedButton() is go:
            self.import_in_background()
        elif quick is not None and box.clickedButton() is quick:
            self.download_ready_in_background(offer)

    def import_in_background(self, languages=None) -> None:
        """Every source of the repository, imported by the Data Sources worker; the bottom bar shows where it is."""
        self._background_job("import_all", languages, tr("Importing the books of isnady-data…"),
                             self._background_import_done)

    def download_ready_in_background(self, info: dict) -> None:
        """DB-READY: isnady-data's ready database downloaded by the Data Sources worker, the bottom bar showing how
        much has come; then it waits for the next start."""
        self._background_job("ready_download", info, tr("Downloading the ready database…"), self._ready_download_done)

    def _ready_download_done(self, ok: bool, message: str) -> None:
        from isnady.gui import sources_page

        self._import_bar.hide()
        self._import_label.setText(("" if ok else tr("Failed: ")) + message)
        if ok:
            sources_page.ask_quit_for_ready(self)

    def _background_job(self, action: str, argument, first: str, finished) -> None:
        from PySide6.QtWidgets import QLabel as _Label, QProgressBar

        from isnady.gui import sources_page

        if any(w.isRunning() for w in sources_page._LIVE_WORKERS):
            return
        bar = self.statusBar()
        if not hasattr(self, "_import_label"):
            self._import_label = _Label()
            self._import_bar = QProgressBar()
            self._import_bar.setRange(0, 0)
            self._import_bar.setMaximumWidth(220)
            self._import_bar.setMaximumHeight(10)
            self._import_bar.setTextVisible(False)
            bar.addWidget(self._import_label, 1)
            bar.addPermanentWidget(self._import_bar)
        self._import_label.setText(first)
        self._import_bar.show()
        bar.show()
        worker = sources_page.Worker(action, None, argument)
        sources_page._LIVE_WORKERS.add(worker)
        worker.finished.connect(lambda w=worker: (sources_page._LIVE_WORKERS.discard(w), w.deleteLater()))
        worker.progress.connect(lambda m: self._import_label.setText(m))
        self._import_bar.setRange(0, 0)
        sources_page.follow(self._import_bar, worker)
        worker.done.connect(finished)
        worker.start()

    def _background_import_done(self, ok: bool, message: str) -> None:
        from PySide6.QtCore import QTimer

        self._import_bar.hide()
        self._import_label.setText(("" if ok else tr("Failed: ")) + message)
        self._data_imported()
        QTimer.singleShot(15000, self.statusBar().hide)

    def _data_imported(self) -> None:
        """A source was imported or removed from Data sources: bring every page up to date."""
        self.search_page._sync_with_database(force=True)
        self.update_add_books()
        for key in self._lazy:
            self._refresh_or_later(key)
        if hasattr(self.sahifa_page, "warm"):          # counted again in the background, not when it is opened
            self.sahifa_page.warm()
        self.books_page.refresh()
        self.statistics_page.refresh()

    def _apply_settings(self) -> None:
        """Preferences changed something: applied once the changes stop for a moment, not at every step of a slider
        or every key of a size (2026-12-17: "ayarları çekerken bir şey değiştirirken çok yavaş")."""
        timer = getattr(self, "_settings_timer", None)
        if timer is None:
            timer = self._settings_timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(350)
            timer.timeout.connect(self._apply_settings_now)
        timer.start()

    def _apply_settings_now(self) -> None:
        app = QApplication.instance()
        if theme.restyles(app):
            self._restyle(lambda: theme.apply(app))     # a new look: every page lets go first, then is drawn again
        else:
            theme.apply(app)                             # the same style sheet: the interface font, if it changed
            self.retheme()                               # the page in view drawn again, the others when opened
        for mode, action in getattr(self, "_theme_actions", {}).items():
            action.setChecked(theme.theme_mode() == mode)

    def _set_theme(self, mode: str) -> None:
        theme.set_theme_mode(mode)
        self._restyle(lambda: theme.apply(QApplication.instance(), mode))

    # ------------------------------------------------------------------ languages (L1)
    def _update_language_buttons(self) -> None:
        from isnady.core import language

        ui = language.UI_LANGUAGES[language.ui_language()]
        chosen = language.content_languages()
        content = ", ".join(tr(c) for c in chosen) if chosen else tr("all languages")
        self.ui_lang_button.setText(tr("Interface:") + "  " + ui)
        self.ui_lang_button.setToolTip(tr(
            "The interface language: the menus, pages and explanations, how every Arabic name is read (Musaddad b. "
            "Musarhad / Müsedded b. Müserhed) and the language of the glossary."))
        self.content_lang_button.setText(tr("Content:") + "  " + content)
        self.content_lang_button.setToolTip(tr(
            "The hadith texts are shown in: {languages}.\nA text that matches a search is shown whatever its "
            "language; each book in Books can still choose its own.", languages=content))

    def _fill_ui_language_menu(self, menu) -> None:
        """English and the translated languages first; the languages not translated yet in a submenu of their own.
        UI-B1 (Bayram, 2026-10-17: "Arayüz dilinden English kayboldu!"): one menu of all 58 languages was taller
        than the screen; opened upward from the sidebar it lost its first rows — English first of all — where the
        window system cannot move a menu (Wayland)."""
        from isnady.core import language

        from isnady.core import i18n

        menu.clear()
        group = QActionGroup(menu)
        current = language.ui_language()
        later = None

        def add(target, code, own):
            share = i18n.coverage(code)
            # its own name, its name in the interface language beside it, and how much of the interface is translated
            other = i18n.name_of(code)
            label = (own if other == own else f"{own}  ·  {other}") + ("" if share >= 0.995 else f"  ({share:.0%})")
            action = target.addAction(label)
            action.setCheckable(True)
            action.setChecked(code == current)
            group.addAction(action)
            action.triggered.connect(lambda _c=False, c=code: self._set_ui_language(c))

        for code, (own, _english, _rtl) in i18n.LANGUAGES.items():
            if code == "en" or i18n.coverage(code) > 0:
                add(menu, code, own)
                continue
            if later is None:
                menu.addSeparator()
                later = menu.addMenu(tr("Languages not translated yet"))
            add(later, code, own)
        menu.addSeparator()
        note = menu.addAction(tr("A text not yet translated is shown in English"))
        note.setEnabled(False)

    def _fill_content_language_menu(self, menu) -> None:
        """The languages the texts are shown in, ticked in place: the menu stays open while they are ticked and the
        choice is applied when it closes (Bayram, 2026-10-24: "diller secilmiyor" — with "All languages" on, a
        click on one language changed nothing, and every click closed the menu)."""
        from PySide6.QtWidgets import QCheckBox, QWidgetAction

        from isnady.core import language
        from isnady.core import search as core_search

        menu.clear()
        earlier = getattr(menu, "_apply_languages", None)
        if earlier is not None:
            menu.aboutToHide.disconnect(earlier)
            menu._apply_languages = None
        conn = self.search_page.connection()
        available = core_search.list_languages(conn) if conn is not None else []
        if not available:
            menu.addAction(tr("No texts imported yet")).setEnabled(False)
            return
        chosen = language.content_languages()
        shown = set(chosen) if chosen else set(available)

        def box(text: str, on: bool) -> QCheckBox:
            check = QCheckBox(text)
            check.setChecked(on)
            check.setStyleSheet("QCheckBox { padding: 5px 14px; }")
            holder = QWidgetAction(menu)
            holder.setDefaultWidget(check)
            menu.addAction(holder)
            return check

        every = box(tr("All languages"), shown == set(available))
        menu.addSeparator()
        boxes = {lang: box(tr(lang), lang in shown) for lang in available}
        busy = []

        def every_toggled(on: bool) -> None:
            if busy:
                return
            busy.append(1)
            for b in boxes.values():
                b.setChecked(on or False)
            busy.clear()

        def one_toggled(_on: bool) -> None:
            if busy:
                return
            busy.append(1)
            every.setChecked(all(b.isChecked() for b in boxes.values()))
            busy.clear()

        every.toggled.connect(every_toggled)
        for b in boxes.values():
            b.toggled.connect(one_toggled)

        def apply() -> None:
            picked = [lang for lang, b in boxes.items() if b.isChecked()]
            wanted = [] if not picked or set(picked) == set(available) else picked
            if wanted != language.content_languages():
                self._set_content_languages(wanted)

        menu.aboutToHide.connect(apply)
        menu._apply_languages = apply

    def _set_ui_language(self, code: str) -> None:
        from isnady.core import language

        if code == language.ui_language():
            return
        language.set_ui_language(code)                   # Learn follows it too: the glossary has no chooser of its own
        self.language_switched.emit()                    # main.py builds the window again in the new language

    def _set_content_languages(self, languages: list[str]) -> None:
        from isnady.core import language

        language.set_content_languages(languages)
        self._languages_changed()

    def _languages_changed(self) -> None:
        self.search_page.__dict__.pop("_person_cache", None)      # the narrators of the chains, read again
        self._update_language_buttons()
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.retheme()                                        # the page in view now, the others when opened
        finally:
            QGuiApplication.restoreOverrideCursor()

    def _restyle(self, apply) -> None:
        """A new theme, fast (UI5-P). Qt styles EVERY widget of the application again, hidden pages too, and was
        then asked to redraw every page: 5–7 seconds with the narrator lists and a book open. Now every page lets go
        of what it shows first (release) — the page in view too, since it is drawn again anyway — so the new style
        meets only the frame of the window; the page in view is then drawn at once, the others when next opened."""
        from PySide6.QtCore import QCoreApplication, QEvent

        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            for i in range(self.pages.count()):
                page = self.pages.widget(i)
                if hasattr(page, "release"):
                    page.release()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)   # gone before the new style
            apply()
            self.retheme()
        finally:
            QGuiApplication.restoreOverrideCursor()

    def _change_text_scale(self, direction: int) -> None:
        if direction == 0:
            theme.set_text_scale(1.0)
        else:
            theme.set_text_scale(theme.text_scale() + direction * theme.TEXT_SCALE_STEP)
        self.retheme()

    def _toggle_full_screen(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def _set_footer(self, message: str) -> None:
        self.footer.setText(message + "\n" + tr("version {version}", version=__version__))

    def retheme(self) -> None:
        """Called when the theme, the text size or any appearance setting changes: the page in view is redrawn
        now, every other page when it is next opened (_retheme_when_shown)."""
        current = self.pages.currentWidget()
        self._resign_sidebar()
        self._stale = {self.pages.widget(i) for i in range(self.pages.count())
                       if hasattr(self.pages.widget(i), "retheme")} - {current}
        if hasattr(current, "retheme"):
            current.retheme()

    def _retheme_when_shown(self, row: int) -> None:
        page = self.pages.widget(row)
        if page in getattr(self, "_stale", set()):
            self._stale.discard(page)
            page.retheme()
