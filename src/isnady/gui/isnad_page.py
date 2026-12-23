"""Isnad Chains page: one hadith's chain drawn as a timeline, the Arabic text
with the chain and the text (matn) told apart, and per-book statistics.

Every fact shown comes from isnady.core.isnad.
"""

import html
import sqlite3

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from isnady.core import isnad as core_isnad
from isnady.core import narrators as core_narrators
from isnady.core import i18n
from isnady.core.i18n import n_, tr, num
from isnady.gui import hadith_panes, theme
from isnady.core import traditions
from isnady.gui.hadith_nav import HadithNavigator
from isnady.gui.widgets import TextBlock, expanding_width_policy



def _label(text: str = "", name: str = "", wrap: bool = False) -> QLabel:
    label = QLabel(text)
    if name:
        label.setObjectName(name)
    label.setWordWrap(wrap)
    if wrap:
        label.setSizePolicy(expanding_width_policy())
    return label



def _known_by_book(conn) -> dict:
    """{book key: (links, identified, looked up)} of the whole chains — counted once per change of the database and
    kept on disk (PERF-START, 2026-10-26: counted again book by book at every start, 80 MB read)."""
    from isnady.core import cache

    def count(c):
        return {r[0]: (r[1], r[2], r[3]) for r in c.execute(
            """SELECT c.key, COUNT(*), SUM(l.person_id IS NOT NULL), SUM(l.candidates IS NOT NULL) FROM isnad_links l
               JOIN isnads i ON i.id = l.isnad_id JOIN hadiths h ON h.id = i.hadith_id
               JOIN collections c ON c.id = h.collection_id WHERE i.problem IS NULL GROUP BY c.key""")}

    return cache.kept(conn, "chains-known-by-book", count)

class _Cell(QTableWidgetItem):
    """A cell shown as text and sorted by its number (a book's name by its place in the reading order)."""

    def __init__(self, text: str, key) -> None:
        super().__init__(text)
        self.setData(Qt.ItemDataRole.UserRole + 1, key)

    def __lt__(self, other) -> bool:
        a, b = self.data(Qt.ItemDataRole.UserRole + 1), other.data(Qt.ItemDataRole.UserRole + 1)
        try:
            return a < b
        except TypeError:
            return str(a) < str(b)


class IsnadPage(QWidget):
    open_narrator = Signal(int)      # person id → Narrators page
    open_in_book = Signal(int)       # the compiler's book at the top of a chain → this hadith in Books
    open_tree = Signal(str, object)  # the Prophet ﷺ or an Imam at its end → his life in the Genealogies
    find_narrator = Signal(str)      # a name not identified → the narrators of that name, on Search

    def __init__(self, connection_getter, parent=None) -> None:
        super().__init__(parent)
        self._tradition = "sunni"
        self.setObjectName("Page")
        self._conn_of = connection_getter          # the Search page owns the connection
        self._current: dict | None = None
        self._overview_road = "sunni"            # the overview's road (SH1): the Sunni books first

        self.book_combo = QComboBox()
        self.book_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.book_combo.currentIndexChanged.connect(lambda _i: self._book_changed())
        self.book_combo.setMinimumWidth(260)
        # back to the overview of every book's chains from a chain shown (Bayram, 2026-11-28: "home")
        self.home_button = QPushButton("⌂  " + tr("Home"))
        self.home_button.setObjectName("Quiet")
        self.home_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.home_button.setToolTip(tr("Back to the overview of every book's chains"))
        self.home_button.clicked.connect(self._home)
        self.home_button.setEnabled(False)
        self.random_button = QPushButton(tr("Random hadith"))
        self.random_button.setObjectName("Quiet")
        self.random_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.random_button.setToolTip(tr("A hadith of this book chosen at random, among those whose chain was read"))
        self.random_button.clicked.connect(self._random)
        # a hadith chosen from the book's contents, its number unknown (CH2b)
        self.contents_button = QPushButton("📖  " + tr("From the contents…"))
        self.contents_button.setObjectName("Quiet")
        self.contents_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.contents_button.setToolTip(tr("Choose a chapter of this book, then one of its hadith, without knowing its "
                                           "number"))
        self.contents_button.clicked.connect(self._from_contents)
        # the Prophet ﷺ at the top, or the book: chosen here and kept (view.chain_order, 2026-12-16)
        self.order_button = QPushButton("⇅")
        self.order_button.setObjectName("Quiet")
        self.order_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.order_button.setToolTip(tr("Chain order: the Prophet ﷺ at the top, or the book at the top"))
        self.order_button.clicked.connect(self._flip_order)
        # the number, the last number, first / previous / next / last and the place in the book, on a line of their
        # own (NAV3, Bayram 2026-10-24: "Max hadis nerede???? … Isnad Chain de de ayni durum var!!!")
        self.nav = HadithNavigator(lambda: self.conn, tr("Show chain"))
        self.nav.activated.connect(self._go)
        self.number_edit = self.nav.field
        self.prev_button = self.nav.prev_button
        self.next_button = self.nav.next_button

        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.home_button)
        row.addSpacing(8)
        row.addWidget(_label(tr("Book"), "FilterLabel"))
        row.addWidget(self.book_combo, 1)
        row.addSpacing(8)
        row.addWidget(self.contents_button)
        row.addWidget(self.random_button)
        row.addWidget(self.order_button)
        top = QVBoxLayout()
        top.setSpacing(8)
        top.addLayout(row)
        top.addWidget(self.nav)

        self.body = QWidget()
        self.body.setObjectName("ResultsBody")
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 8, 8, 28)
        self.body_layout.setSpacing(0)
        scroll = QScrollArea()
        scroll.setObjectName("Results")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self.body)
        self.scroll = scroll

        column = QWidget()
        # the column follows the window (Bayram, 2026-10-04: like the Narrators page), with margins only
        inner = QVBoxLayout(column)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(14)
        inner.addLayout(top)
        inner.addWidget(scroll, 1)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(36, 28, 28, 12)
        layout.addWidget(column, 1)          # no alignment: an aligned widget keeps its own width and does not follow the window

    # ------------------------------------------------------------- helpers
    @property
    def conn(self) -> sqlite3.Connection | None:
        return self._conn_of()

    def refresh(self) -> None:
        """Fill the book list and show either the current hadith or the overview."""
        if self.conn is None:
            return
        from isnady.gui.widgets import fill_book_combo

        fill_book_combo(self.book_combo, self.conn)
        self._book_changed()
        if self._current:
            self.show_hadith(self._current["id"])
        else:
            self._show_overview()

    def _clear(self, layout=None) -> None:
        """Empty the page, including widgets inside nested layouts."""
        layout = layout or self.body_layout
        while layout.count():
            item = layout.takeAt(0)
            widget, child = item.widget(), item.layout()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
            elif child is not None:
                self._clear(child)

    # ------------------------------------------------------------- the number field (CH2)
    def _book(self) -> str | None:
        key = self.book_combo.currentData()
        return key if key and key != "__heading__" else None

    def _book_changed(self) -> None:
        """The range of the book beside the number: "/ 7563", and where the hadith stands among the book's."""
        self.nav.set_book(self._book())

    def _open_first(self, book: str) -> None:
        index = self.book_combo.findData(book)
        if index < 0 or self.conn is None:
            return
        self.book_combo.setCurrentIndex(index)
        rng = core_isnad.number_range(self.conn, book)
        if rng:
            self.number_edit.setText(rng["first"])
            self._go()

    def _from_contents(self) -> None:
        from isnady.core import works as core_works
        from isnady.gui.chapter_picker import ChapterPicker

        book = self._book()
        if not book or self.conn is None:
            return
        # opened at the chapter of the hadith shown, when it is of this book
        here = None
        if self._current and self._current.get("id"):
            here = core_works.chapter_of_hadith(self.conn, self._current["id"])
        picker = ChapterPicker(self.conn, book, self, chapter=here)
        if picker.exec() and picker.hadith_id:
            self.show_hadith(picker.hadith_id)

    def _random(self) -> None:
        book = self._book()
        if book and self.conn is not None:
            number = core_isnad.random_number(self.conn, book)
            if number:
                self.number_edit.setText(number)
                self._go()

    def _go(self) -> None:
        book, number = self._book(), self.number_edit.text().strip()
        if not book or not number or self.conn is None:
            return
        hid = core_isnad.hadith_id(self.conn, book, number)
        if hid is None:
            self._clear()
            near = core_isnad.nearest_number(self.conn, book, number)
            if near:
                b = QPushButton(tr("Show {number} instead", number=near))
                b.setObjectName("Quiet")
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(lambda _c=False, n=near: (self.number_edit.setText(n), self._go()))
            # say how this book numbers its hadith: al-Kafi and 'Uyun count volume:hadith ("5:1740"), not "1740"
            sample = [r[0] for r in self.conn.execute(
                "SELECT h.number FROM hadiths h JOIN collections c ON c.id = h.collection_id WHERE c.key = ? "
                "ORDER BY h.number_sort LIMIT 3", (book,))]
            hint = (" " + tr("Its numbers are written like {sample} …", sample=", ".join(html.escape(x) for x in sample))
                    + " — " + tr("volume:hadith.")) if any(":" in x for x in sample) else ""
            rng = core_isnad.number_range(self.conn, book)
            span = (" " + tr("Its numbers run from {first} to {last}.", first=rng["first"], last=rng["last"])) if rng else ""
            msg = _label(tr("There is no hadith {number} in this book.{hint}", number=html.escape(number), hint=hint)
                         + span, "Lead", wrap=True)
            t = theme.current()
            msg.setStyleSheet(f"color: {getattr(t, 'danger', '#B3261E')};")
            self.body_layout.addWidget(msg)
            if near:
                self.body_layout.addSpacing(8)
                self.body_layout.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
            self.body_layout.addStretch(1)
            return
        self.show_hadith(hid)

    def _home(self) -> None:
        """The overview of every book's chains, as when the page is first opened."""
        self._current = None
        self.number_edit.clear()
        self._show_overview()

    def _step(self, direction: str) -> None:
        if self._current and self._current.get(direction):
            self.show_hadith(self._current[direction])

    # --------------------------------------------------------------- views
    def _show_overview(self) -> None:
        self._clear()
        self.home_button.setEnabled(False)
        self.prev_button.setEnabled(False)
        self.next_button.setEnabled(False)
        title = _label(tr("Chains of transmission"), "Hero")
        title.setFont(theme.reading_font(28, bold=True))
        lead = _label(
            tr("Every chain below was read from the Arabic text: who narrated to whom, with which words, and whom "
              "it reaches. Each book is read along the road of its own tradition: a Sunni book's chain ends at "
              "the Prophet ﷺ and its narrators are identified in Ibn Hajar's Taqrib; a Shia book's chain is read "
              "the Shia way, ends at a Ma'sum and its narrators are identified in al-Najashi. Names are shown "
              "exactly as written. Where the wording could not be read with confidence, the chain is kept whole "
              "and not split, so nothing is guessed. Choose a book and a number, or open a chain from a search "
              "result."),
            "Lead", wrap=True)
        self.body_layout.addWidget(title)
        self.body_layout.addSpacing(6)
        self.body_layout.addWidget(lead)
        self.body_layout.addSpacing(18)
        if self.conn is not None:
            books = core_isnad.book_stats(self.conn)
            roads = [r for r in ("sunni", "shia") if any((b.get("tradition") or "sunni") == r for b in books)]
            if self._overview_road not in roads:
                self._overview_road = roads[0] if roads else "sunni"
            bar = QHBoxLayout()
            bar.setSpacing(6)
            if len(roads) > 1:
                # the two roads apart, as on every page (SH1): each with its own measures (Taqrib, al-Najashi)
                for road, text in (("sunni", tr("Sunni books")), ("shia", tr("Shia books"))):
                    n = sum(1 for b in books if (b.get("tradition") or "sunni") == road)
                    button = QPushButton(f"{text} · {num(n)}")
                    button.setObjectName("Segment")
                    button.setCheckable(True)
                    button.setChecked(road == self._overview_road)
                    button.setCursor(Qt.CursorShape.PointingHandCursor)
                    button.clicked.connect(lambda _c=False, r=road: self._set_overview_road(r))
                    bar.addWidget(button)
                bar.addSpacing(12)
            find = QLineEdit()
            find.setObjectName("Find")
            find.setClearButtonEnabled(True)
            find.setPlaceholderText(tr("Find a book"))
            find.setMaximumWidth(360)
            bar.addWidget(find)
            bar.addStretch(1)
            table = self._stats_table([b for b in books if (b.get("tradition") or "sunni") == self._overview_road],
                                      self._overview_road == "shia")
            find.textChanged.connect(lambda text: self._filter_books(table, text))
            self.body_layout.addLayout(bar)
            self.body_layout.addSpacing(10)
            self.body_layout.addWidget(table, 1)
        else:
            self.body_layout.addStretch(1)

    def _set_overview_road(self, road: str) -> None:
        self._overview_road = road
        self._show_overview()

    def _stats_table(self, books: list[dict], shia: bool) -> QTableWidget:
        """Every book's chains of one road in one table, sortable by any column (PERF4, 2026-12-23: a card per book,
        448 of them, was 5,800 widgets — the page took seconds to draw and every switch to it laid them all out
        again)."""
        def head(text: str) -> str:
            first = text[:1]
            if i18n.language() in ("tr", "az") and first == "i":
                first = "İ"                       # the Turkish dotted capital
            text = first.upper() + text[1:]
            words = text.split(" ")
            if len(words) < 2:
                return text
            # on two lines, broken at the space nearest the middle: the column as narrow as its numbers allow
            cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(text) / 2))
            return " ".join(words[:cut]) + "\n" + " ".join(words[cut:])

        heads = [tr("Book"), head(tr("chains read")), head(tr("split into narrators")),
                 head(tr("of those reach a Ma'sum") if shia else tr("of those reach the Prophet")),
                 head(tr("narrators per chain")),
                 head(tr("identified in al-Najashi") if shia else tr("identified in the Taqrib")),
                 head(tr("kept whole"))]
        table = QTableWidget(len(books), len(heads))
        table.setObjectName("BookTable")
        table.setHorizontalHeaderLabels(heads)
        table.verticalHeader().hide()
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setWordWrap(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        table.setTextElideMode(Qt.TextElideMode.ElideRight)
        table.setCursor(Qt.CursorShape.PointingHandCursor)
        table.verticalHeader().setDefaultSectionSize(36)
        known_all = _known_by_book(self.conn)
        name_font = theme.reading_font(13, bold=True)
        right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        tip = tr("Click to read the chains of this book, from its first hadith")
        for row, b in enumerate(books):
            split_pct = 100 * b["split"] / b["chains"] if b["chains"] else 0
            marfu_pct = 100 * b["marfu"] / b["split"] if b["split"] else 0
            avg = b["links"] / b["split"] if b["split"] else 0
            known = known_all.get(b["key"])
            ident = 100 * (known[1] or 0) / known[0] if known and known[2] and known[0] else None
            kept = sum(n for _p, n in b["problems"]) if b["problems"] else 0
            name = _Cell(b["name"], row)
            name.setFont(name_font)
            name.setData(Qt.ItemDataRole.UserRole, b.get("key"))
            name.setToolTip(f"{b['name']}\n{tip}")
            cells = [name,
                     _Cell(f"{num(b['chains'])}", b["chains"]),
                     _Cell(f"{num(split_pct, '.1f')}%", split_pct),
                     _Cell(f"{num(marfu_pct, '.1f')}%", marfu_pct),
                     _Cell(f"{avg:.1f}", avg),
                     _Cell(f"{num(ident, '.1f')}%" if ident is not None else "—", ident if ident is not None else -1.0),
                     _Cell(f"{num(kept)}" if kept else "—", kept)]
            if b["problems"]:
                cells[6].setToolTip("\n".join(f"{num(n)}  {tr(p)}" for p, n in b["problems"]))
            for col, cell in enumerate(cells):
                if col:
                    cell.setTextAlignment(right)
                    if not cell.toolTip():
                        cell.setToolTip(tip)
                table.setItem(row, col, cell)
        header = table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(False)
        table.resizeColumnsToContents()
        for col in range(1, len(heads)):          # the numbers as wide as their heading needs, no wider
            table.setColumnWidth(col, max(table.columnWidth(col) + 28, 104))   # + the heading's own padding
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.setSortingEnabled(True)
        table.sortItems(0, Qt.SortOrder.AscendingOrder)          # the books' reading order first
        table.setMinimumHeight(560)
        table.cellClicked.connect(
            lambda r, _c: (table.item(r, 0) is not None and table.item(r, 0).data(Qt.ItemDataRole.UserRole)
                           and self._open_first(table.item(r, 0).data(Qt.ItemDataRole.UserRole))))
        return table

    @staticmethod
    def _filter_books(table: QTableWidget, text: str) -> None:
        from isnady.core.normalize import normalize

        wanted = normalize(text).strip()
        for r in range(table.rowCount()):
            item = table.item(r, 0)
            table.setRowHidden(r, bool(wanted) and wanted not in normalize(item.text() if item else ""))

    def show_hadith(self, hid: int) -> None:
        if self.conn is None:
            return
        info = core_isnad.describe(self.conn, hid)
        if info is None:
            self._current = None
            self._show_overview()
            return
        self._current = info
        self.home_button.setEnabled(True)
        index = self.book_combo.findData(info["book"])
        if index >= 0:
            self.book_combo.blockSignals(True)
            self.book_combo.setCurrentIndex(index)
            self.book_combo.blockSignals(False)
            self._book_changed()
        self.nav.set_number(info["number"])

        self._clear()
        chains = core_isnad.chain(self.conn, hid)
        chain = chains[0] if chains else None

        head = QHBoxLayout()
        title = _label(info["book_name"], "Hero")
        title.setFont(theme.reading_font(24, bold=True))
        number = _label(tr("hadith {number}", number=info["number"]), "CardNumber")
        head.addWidget(title)
        head.addSpacing(10)
        head.addWidget(number, 0, Qt.AlignmentFlag.AlignBaseline)
        self._tradition = traditions.of_collection(self.conn, info["book"])
        if self._tradition == "shia":
            tag = QLabel(tr("Shia — read the Shia way"))
            tag.setObjectName("TagGold")
            tag.setToolTip(tr("Road B: the teacher named without a term, al-Kulayni's groups, the chain ending at a Ma'sum; the "
                             "narrators identified only in the Shia rijal works and judged in the Imami terms."))
            head.addSpacing(10)
            head.addWidget(tag, 0, Qt.AlignmentFlag.AlignVCenter)
        head.addStretch(1)
        self.body_layout.addLayout(head)

        drawn = [c for c in chains if c["links"] or c["problem"] == core_isnad.DIRECT]
        text = core_isnad.arabic_text(self.conn, hid)
        if not drawn:
            # nothing to draw: said plainly, never an empty page (2026-10-25: "rasgele hadis … hicbirsey cikmiyor")
            if not text:
                why = tr("No Arabic text for this hadith, so no chain was read.")
            elif chain is not None and chain["problem"] == core_isnad.CONTINUED:
                why = tr("This text goes on from the hadith before it and names no chain of its own; none is drawn "
                         "for it. The text is below.")
            elif chain is not None and chain["problem"] == core_isnad.NOTE:
                why = tr("These are the compiler's own words, not a narration: there is no chain to draw. The text "
                         "is below.")
            elif chain is not None and chain["problem"] and chain["problem"] not in (
                    "does not start with a transmission term", core_isnad.NO_CHAIN):
                why = tr("No chain could be read from this hadith's text: {reason}. Its text is below.",
                         reason=tr(chain["problem"]))
            else:
                why = tr("This book gives the hadith without a chain (the compiler names only the Companion, or none); "
                         "its text is below.")
            note = _label(why, "Lead", wrap=True)
            self.body_layout.addWidget(note)
        elif chain is None or not chain["problem"] or chain["problem"] == core_isnad.BORROWED:
            self.body_layout.addWidget(self._verdict(chain))
        borrowed = [c for c in drawn if c.get("problem") == core_isnad.BORROWED]
        if borrowed and chain is not None and chain["problem"] != core_isnad.BORROWED:
            # "… عن الأعمش بهذا الإسناد": the road as written, and beside it the chain the book points to (v0.5.1)
            self.body_layout.addWidget(_label(tr(
                "This road ends where its text says \"بهذا الإسناد\" (with the chain of the hadith before). The chain "
                "marked \"from the hadith before\" goes on as that hadith's chain does; it is not written here and is "
                "not counted in the statistics."), "Lead", wrap=True))
        self.body_layout.addSpacing(16)

        own = [c for c in drawn if c.get("problem") != core_isnad.BORROWED]
        if len(own) > 1:
            self.body_layout.addWidget(_label(
                n_("{n} chain", "{n} chains of this hadith: the compiler joined roads (tahwil, ح), a second road "
                   "follows a link (\"وعن\", \"وحدثنا\") or two narrators stand at one link; each is drawn whole, the "
                   "links they share included.", len(own)),
                "ChainCount", wrap=True))
            self.body_layout.addSpacing(8)
        for i, c in enumerate(drawn, 1):
            if len(drawn) > 1:
                self.body_layout.addWidget(_label(
                    tr("Chain {i}", i=i) + (" — " + tr("from the hadith before (بهذا الإسناد), not counted in the "
                                                        "statistics") if c.get("problem") == core_isnad.BORROWED else ""),
                    "ChainSection"))
            self._draw_chain(c, info)
            self.body_layout.addSpacing(14)
        self.body_layout.addSpacing(4)

        if text:
            self.body_layout.addWidget(self._text_card(text, chain, drawn))
        # ST7-L where its narrations meet, 0.8.8 the number of its roads, 0.8.33 the strength of its roads: weighed on
        # the reader beside the window and set in here when ready (PERF5: 12.6 s on a cold disk held the window)
        from isnady.gui import background

        waiting = _label(tr("Weighing its roads…"), "Caption")
        self.body_layout.addSpacing(14)
        self.body_layout.addWidget(waiting)
        self._shown_hid = hid

        def done(read, error) -> None:
            place = self.body_layout.indexOf(waiting)
            waiting.deleteLater()
            if error is not None or place < 0:
                return
            for card in hadith_panes.roads_cards(self.conn, read, self, strength_first=False):
                self.body_layout.insertWidget(place, card)
                place += 1
                self.body_layout.insertSpacing(place, 14)
                place += 1

        background.submit(lambda c: hadith_panes.roads_read(c, hid), done,
                          lambda: getattr(self, "_shown_hid", None) == hid and hadith_panes._alive(waiting))
        self.body_layout.addStretch(1)
        self.scroll.verticalScrollBar().setValue(0)

    def _common_link_card(self, found: dict) -> QFrame:
        """The common link (madar) of a hadith's narrations (hadith_panes.common_link_card)."""
        return hadith_panes.common_link_card(self.conn, found, self)

    def _save_tree(self, hadith_id: int, title: str) -> None:
        hadith_panes.save_tree(self, self.conn, hadith_id, title)

    def _turuq_card(self, roads: dict) -> QFrame:
        return hadith_panes.turuq_card(roads)

    def _flip_order(self) -> None:
        from isnady import config

        now = str(config.get("view.chain_order") or "prophet")
        config.set("view.chain_order", "book" if now == "prophet" else "prophet")
        if self._current and self._current.get("id"):
            self.show_hadith(self._current["id"])

    def _draw_chain(self, chain: dict, info: dict) -> None:
        """One chain between the compiler's book and whom it reaches, node by node (hadith_panes.draw_chain; the same
        thread as a card's Chain pane)."""
        hadith_panes.draw_chain(self.body_layout.addWidget, self.conn, chain, info,
                                on_book=self.open_in_book.emit, on_person=self.open_narrator.emit,
                                on_find=self.find_narrator.emit, on_tree=self.open_tree.emit)

    def _verdict(self, chain: dict | None) -> QLabel:
        if chain is None:
            text = tr("No Arabic text for this hadith, so no chain was read.")
        elif chain["problem"] == core_isnad.BORROWED:
            text = tr("This hadith names no chain of its own: the book says it is the chain of the hadith before it "
                      "(\"وعنه\", \"وبهذا الإسناد\"). The chain drawn is taken from that hadith and is not counted in "
                      "the statistics.")
        elif chain["problem"]:
            text = tr("This chain was kept whole and not split: {reason}. The full wording is shown below.",
                      reason=tr(chain["problem"]))
        elif self._tradition == "shia" and chain["links"]:
            # road B: the chain is read in the Shia way and ends at one of the Fourteen Ma'sumun
            n = len(chain["links"])
            known = sum(1 for link in chain["links"] if link.get("person_id"))
            end = core_isnad.end_label(chain)
            if end:
                text = n_("Read as a Shia chain: {n} link between the compiler and {end}.",
                          "Read as a Shia chain: {n} links between the compiler and {end}.", n, end=end)
            elif chain.get("raised"):
                text = n_("Read as a Shia chain: {n} link, then raised (رفعه) without the rest of its links — a gap "
                          "(marfu' in the Imami usage): whom it reaches is not named.",
                          "Read as a Shia chain: {n} links, then raised (رفعه) without the rest of its links — a gap "
                          "(marfu' in the Imami usage): whom it reaches is not named.", n)
            else:
                text = n_("Read as a Shia chain: {n} link; it stops before a Ma'sum is named (maqtu', or the last "
                          "link could not be read with confidence).",
                          "Read as a Shia chain: {n} links; it stops before a Ma'sum is named (maqtu', or the last "
                          "link could not be read with confidence).", n)
            if any(link.get("candidates") is not None for link in chain["links"]):
                text += " " + tr("{known} of them identified in the Shia rijal works (al-Najashi …).", known=known)
            from isnady.core.normalize import normalize

            if "جميعا" in normalize(chain.get("raw") or ""):
                text += " " + tr("A second road joins it (\"jami'an\"); the first road is drawn.")
        elif chain["reaches_prophet"]:
            n = len(chain["links"])
            known = sum(1 for link in chain["links"] if link.get("person_id"))
            text = n_("{n} narrator between the compiler and the Prophet, as read from the text.",
                      "{n} narrators between the compiler and the Prophet, as read from the text.", n)
            if any(link.get("candidates") is not None for link in chain["links"]):
                text += " " + tr("{known} of them identified in Ibn Hajar's Taqrib al-Tahdhib.", known=known)
        else:
            text = tr("The chain as read stops before the Prophet: the report may be from a Companion or a later "
                      "narrator, or the last link could not be read with confidence.")
        label = _label(text, "Lead", wrap=True)
        return label

    def _text_card(self, text: str, chain: dict | None, drawn: list | None = None) -> QFrame:
        t = theme.current()
        split_known = bool(chain and chain["links"] and not chain["problem"])
        isnad_part, matn = core_isnad.split_text(text, chain["raw"] if split_known else None)
        card = QFrame()
        card.setObjectName("Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(26, 18, 26, 18)
        box.setSpacing(6)
        caption = _label(tr("The chain in lighter ink, the text of the hadith (matn) in full ink") if split_known
                         else tr("The full wording as written; the chain was not separated from the text"),
                         "Caption", wrap=True)
        body = TextBlock(
            f"<div dir='rtl' align='right' style='line-height:{theme.script_line_height('arabic')}%'>"
            f"<span style='color:{t.muted}'>{html.escape(isnad_part)}</span>"
            f"<span style='color:{theme.script_color('arabic')}'>{html.escape(matn)}</span></div>",
            theme.script_font("arabic"), rtl=True)
        box.addWidget(caption)
        box.addWidget(body)
        # under the Arabic, the chain in the languages the texts are shown in (ISN-TR1; Settings → Books and languages)
        from isnady.core import language as content

        roads = [c for c in (drawn or []) if not c.get("problem") or c["links"]]
        # the identified narrators, so that "his father" says whose father and who he is
        people = {link["person_id"]: core_narrators.describe(self.conn, link["person_id"])
                  for c in roads for link in c["links"] if link.get("person_id")}
        for code in core_isnad.chain_codes(content.content_languages()):
            name = {"tr": "Turkish", "en": "English"}[code]
            for i, c in enumerate(roads, 1):
                words = core_isnad.chain_in_words(c, code, people)
                if not words:
                    continue
                head = tr(name) + (" — " + tr("Chain {i}", i=i) if len(roads) > 1 else "")
                line = _label(f"<b>{html.escape(head)}:</b> {html.escape(words)}", "ChainWords", wrap=True)
                line.setTextFormat(Qt.TextFormat.RichText)
                line.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                line.setToolTip(tr("The chain as the Arabic says it, link by link: each name read from the "
                                   "chain's own wording, with the term that brings it"))
                box.addWidget(line)
        return card

    def retheme(self) -> None:
        if self._current:
            self.show_hadith(self._current["id"])
        else:
            self._show_overview()
