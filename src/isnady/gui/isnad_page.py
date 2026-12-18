"""Isnad Chains page: one hadith's chain drawn as a timeline, the Arabic text
with the chain and the text (matn) told apart, and per-book statistics.

Every fact shown comes from isnady.core.isnad.
"""

import html
import sqlite3

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from isnady.core import isnad as core_isnad
from isnady.core import narrators as core_narrators
from isnady.core.i18n import n_, tr
from isnady.gui import theme
from isnady.core import traditions
from isnady.gui.chain_widgets import ChainNode, end_chip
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
            for b in core_isnad.book_stats(self.conn):
                self.body_layout.addWidget(self._stats_card(b))
                self.body_layout.addSpacing(12)
        self.body_layout.addStretch(1)

    def _stats_card(self, b: dict) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(24, 18, 24, 18)
        box.setSpacing(8)
        shia = b.get("tradition") == "shia"
        if b.get("key"):
            # a book of the overview opens its first chain (2026-10-18: everything named on a page opens)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            card.setToolTip(tr("Click to read the chains of this book, from its first hadith"))
            card.mouseReleaseEvent = (lambda e, k=b["key"]: e.button() == Qt.MouseButton.LeftButton
                                      and self._open_first(k))
        top = QHBoxLayout()
        name = _label(b["name"], "CardTitle")
        name.setFont(theme.reading_font(16, bold=True))
        top.addWidget(name)
        if shia:
            tag = QLabel(tr("Shia"))
            tag.setObjectName("TagGold")
            top.addSpacing(8)
            top.addWidget(tag, 0, Qt.AlignmentFlag.AlignVCenter)
        top.addStretch(1)
        box.addLayout(top)
        numbers = QHBoxLayout()
        numbers.setSpacing(28)
        split_pct = 100 * b["split"] / b["chains"] if b["chains"] else 0
        marfu_pct = 100 * b["marfu"] / b["split"] if b["split"] else 0
        avg = b["links"] / b["split"] if b["split"] else 0
        cells = [(f"{b['chains']:,}", tr("chains read")), (f"{split_pct:.1f}%", tr("split into narrators")),
                 (f"{marfu_pct:.1f}%", tr("of those reach a Ma'sum") if shia else tr("of those reach the Prophet")),
                 (f"{avg:.1f}", tr("narrators per chain"))]
        known = _known_by_book(self.conn).get(b["key"])
        if known and known[2]:
            cells.append((f"{100 * (known[1] or 0) / known[0]:.1f}%",
                          tr("identified in al-Najashi") if shia else tr("identified in the Taqrib")))
        for value, caption in cells:
            cell = QVBoxLayout()
            cell.setSpacing(0)
            v = _label(value, "StatValue")
            cell.addWidget(v)
            cell.addWidget(_label(caption, "Caption"))
            numbers.addLayout(cell)
        numbers.addStretch(1)
        box.addLayout(numbers)
        if b["problems"]:
            lines = "<br>".join(f"{n:,} &nbsp;{html.escape(tr(p))}" for p, n in b["problems"])
            kept = _label(tr("<span style='font-weight:600'>Kept whole, not split:</span><br>{lines}", lines=lines), "Caption", wrap=True)
            kept.setTextFormat(Qt.TextFormat.RichText)
            box.addWidget(kept)
        return card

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
        # ST7-L: where the chains of its narrations meet (when the takhrij is built and two chains are read)
        from isnady.core import common_link

        found = common_link.analyse(self.conn, hid)
        if found["chains"] >= 2:
            self.body_layout.addSpacing(14)
            self.body_layout.addWidget(self._common_link_card(found))
        # 0.8.8: gharib, aziz, mashhur by the count of its roads; mutawatir where al-Kattani says
        from isnady.core import turuq

        roads = turuq.classify(self.conn, hid)
        if roads["mutawatir"] or roads["kind"]:
            self.body_layout.addSpacing(14)
            self.body_layout.addWidget(self._turuq_card(roads))
        # 0.8.33: the strength of its roads on its isnad tree (core.strength), in full
        from isnady.gui import strength_card

        found_card = strength_card.card(self.conn, hid)
        if found_card is not None:
            self.body_layout.addSpacing(14)
            self.body_layout.addWidget(found_card)
        self.body_layout.addStretch(1)
        self.scroll.verticalScrollBar().setValue(0)

    def _common_link_card(self, found: dict) -> QFrame:
        """The common link (madar) of a hadith's narrations, the strand above him and the partial common links."""
        card = QFrame()
        card.setObjectName("Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(26, 18, 26, 18)
        box.setSpacing(6)
        head = _label(tr("Where the chains of its narrations meet"), "CardTitle")
        head.setFont(theme.reading_font(14, bold=True))
        box.addWidget(head)
        box.addWidget(_label(tr("{n} narrations of the same text (takhrij), {chains} of them with a chain read and "
                                "identified at its top: {books}.", n=len(found["narrations"]), chains=found["chains"],
                                books="; ".join(f"{x['book_name']} {x['number']}" for x in found["narrations"])),
                             "Lead", wrap=True))
        cl = found["common_link"]
        if cl:
            line = _label(tr("<b>Common link (madar):</b> {name} — every chain passes through him, and below him "
                             "they part ({students} students).", name=html.escape(cl["name"]),
                             students=cl["students"]), "Lead", wrap=True)
            line.setTextFormat(Qt.TextFormat.RichText)
            box.addWidget(line)
            if found["strand"]:
                box.addWidget(_label(tr("Above him the chains are one strand: {names}.",
                                        names=" → ".join(x["name"] for x in found["strand"])), "Caption", wrap=True))
        else:
            box.addWidget(_label(tr("No common link: no narrator through whom every chain passes and below whom they "
                                    "part."), "Lead", wrap=True))
        if found["partial"]:
            box.addWidget(_label(tr("Partial common links: {names}.", names="; ".join(
                tr("{name} ({chains} chains, {students} students)", name=x["name"], chains=x["chains"],
                   students=x["students"]) for x in found["partial"])), "Caption", wrap=True))
        box.addWidget(_label(tr("Counted from the chains as they are read and identified here (a chain counts above its "
                                "first unidentified narrator); no judgment on the hadith is drawn from it."),
                             "Caption", wrap=True))
        # 0.8.9: the same chains as one tree from the top, kept as a picture (iy isnad-tree)
        save = QPushButton(tr("Save the isnad tree (SVG)…"))
        save.setToolTip(tr("Every narration's chain as one tree from the top, the Prophet ﷺ and the Companion down to "
                           "the book and its number, where they part and where they meet"))
        first = found["narrations"][0]
        save.clicked.connect(lambda: self._save_tree(first["hadith_id"], f"{first['book']} {first['number']}"))
        row = QHBoxLayout()
        row.addWidget(save)
        row.addStretch(1)
        box.addLayout(row)
        return card

    def _save_tree(self, hadith_id: int, title: str) -> None:
        """The isnad tree of the hadith as an SVG file (core.isnad_tree)."""
        from PySide6.QtWidgets import QFileDialog

        from isnady.core import isnad_tree

        safe = "".join(ch if ch.isalnum() else "-" for ch in title)
        path, _f = QFileDialog.getSaveFileName(self, tr("Save the isnad tree (SVG)…"), f"isnad-tree-{safe}.svg",
                                               "SVG (*.svg)")
        if not path:
            return
        tree = isnad_tree.build(self.conn, hadith_id)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(isnad_tree.svg(tree, title))

    def _turuq_card(self, roads: dict) -> QFrame:
        """How many roads the hadith has: gharib, aziz or mashhur by the count; mutawatir where al-Kattani says."""
        card = QFrame()
        card.setObjectName("Card")
        box = QVBoxLayout(card)
        box.setContentsMargins(26, 18, 26, 18)
        box.setSpacing(6)
        head = _label(tr("The number of its roads"), "CardTitle")
        head.setFont(theme.reading_font(14, bold=True))
        box.addWidget(head)
        m = roads["mutawatir"]
        if m:
            line = _label(tr("<b>Mutawatir</b> — al-Kattani counts it so in his Nazm al-mutanathir (no. {n}, {chapter}).",
                             n=m["n"], chapter=html.escape(m["chapter"])), "Lead", wrap=True)
            line.setTextFormat(Qt.TextFormat.RichText)
            box.addWidget(line)
            said = _label(m["said"], "Caption", wrap=True)
            said.setFont(theme.script_font("arabic", factor=0.6))
            said.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            box.addWidget(said)
        if roads["kind"]:
            words = {"gharib": tr("<b>Gharib</b> (غريب): one narrator alone at some place of the chain."),
                     "aziz": tr("<b>Aziz</b> (عزيز): never fewer than two narrators at any place of the chain."),
                     "mashhur": tr("<b>Mashhur</b> (مشهور): more than two narrators at every place of the chain.")}
            line = _label(words[roads["kind"]], "Lead", wrap=True)
            line.setTextFormat(Qt.TextFormat.RichText)
            box.addWidget(line)
            box.addWidget(_label(tr("Narrators at each place of the chain, from the top: {counts}.", counts=", ".join(
                f"{p['place']}: {p['count']}" for p in roads["places"])), "Caption", wrap=True))
            if roads["alone"]:
                box.addWidget(_label(tr("Alone at place {place}: {name}.", place=roads["alone"]["place"],
                                        name=roads["alone"]["name"]), "Caption", wrap=True))
            box.addWidget(_label(tr("Counted over {n} narrations of the same text and their {chains} chains read at "
                                    "their top, in the imported books and with the identified narrators only (Ibn "
                                    "Hajar's division; tawatur is not a number, it is said only where a scholar said "
                                    "it).", n=roads["narrations"], chains=roads["chains"]), "Caption", wrap=True))
        return card

    @staticmethod
    def _meeting_words(meeting: dict, links: list, i: int) -> str:
        before = core_isnad.short_name(links[i - 1]["raw_name"]) if i else ""
        here = core_isnad.short_name(links[i]["raw_name"])
        if meeting["said"]:
            return tr("The tahwil (ح): this road joins the others here — the text says they all narrate from {here} "
                      "(\u201cكلهم عن …\u201d), and {before} is found narrating from him in {n} other hadith.",
                      here=here, before=before, n=meeting["attested"])
        return tr("The tahwil (ح): the text does not say where this road joins the others; it goes on here because "
                  "{before} is found narrating from {here} in {n} other hadith of these books, in chains read whole.",
                  before=before, here=here, n=meeting["attested"])

    def _flip_order(self) -> None:
        from isnady import config

        now = str(config.get("view.chain_order") or "prophet")
        config.set("view.chain_order", "book" if now == "prophet" else "prophet")
        if self._current and self._current.get("id"):
            self.show_hadith(self._current["id"])

    def _draw_chain(self, chain: dict, info: dict) -> None:
        """One chain between the compiler's book and whom it reaches, node by node: the Prophet ﷺ at the top by default
        (2026-12-16: "Senette Peygamber sav her zaman yukarıda olsun (default)"), or the book (view.chain_order). The
        word of each road stands at the top of the node below it, with who gave the hadith to whom."""
        from isnady import config
        from isnady.gui.chain_widgets import tell

        up = str(config.get("view.chain_order") or "prophet") == "prophet"
        # [what is drawn: a caption before the node, or the node's ChainNode arguments], in the book's order
        steps: list[tuple[str, object]] = []
        roads: list[tuple[str | None, str]] = []      # each link: its term and its name as the sentence reads it
        if chain and (chain["links"] or chain["problem"] == core_isnad.DIRECT):
            steps.append(("node", dict(title=info["book_name"], subtitle=tr("The compiler's book, where the chain "
                                                                            "begins"), latin=True,
                                       on_click=lambda h=info["id"]: self.open_in_book.emit(h),
                                       click_tip=tr("Click to read this hadith in its book, among the hadith of its "
                                                    "chapter"))))
            links = chain["links"]
            from isnady.core import i18n as _i18n

            people = {link["person_id"]: core_narrators.describe(self.conn, link["person_id"])
                      for link in links if link.get("person_id")}
            # each name as the whole chain reads it: "his father" says whose (KIN1), a Companion has "(r.a.)"
            names = core_isnad.chain_link_names(chain, "tr" if _i18n.language() == "tr" else "en", people)
            if not links:
                # al-Dehlawi's Forty, al-Mu'min: the words of the Prophet ﷺ or the Ma'sum with no narrator between
                steps.append(("node", dict(title="…", subtitle=tr("The compiler gives no narrators between himself "
                                                                  "and whom the words are from"))))
            meeting = chain.get("meeting")
            for i, link in enumerate(links):
                if meeting and link["position"] == meeting["first_position"]:
                    # where a tahwil road goes on as the other road does, and why there (ISN-TAH)
                    steps.append(("caption", "⤷ " + self._meeting_words(meeting, links, i)))
                person = people.get(link.get("person_id"))
                nxt = links[i + 1]["raw_name"] if i + 1 < len(links) else ""
                note = core_isnad.link_note(link["raw_name"], nxt)
                look = None
                if person is None and not note and link.get("candidates"):
                    look = (lambda n=core_isnad.short_name(link["raw_name"]): self.find_narrator.emit(n))
                said = names[i] if i < len(names) and names[i] and not _i18n.rtl() else \
                    core_isnad.short_name(link["raw_name"])
                roads.append((link["transmission"], said))
                steps.append(("node", dict(title=core_isnad.short_name(link["raw_name"]), full_name=link["raw_name"],
                                           person=person, candidates=link.get("candidates"),
                                           on_person=self.open_narrator.emit, note=note,
                                           confidence=link.get("match_confidence"), on_click=look,
                                           click_tip=tr("Click to look for this name among the narrators"),
                                           reading_text=names[i] if i < len(names) else "", link=i)))
            if chain["reaches_prophet"] or chain.get("ends_with"):
                key = chain.get("ends_with") or "prophet"
                subtitle = tr("The Messenger of God") if key == "prophet" else core_isnad.end_label(chain)
                from isnady.gui.chain_widgets import end_node

                node = end_node(key)
                life = node is not None
                steps.append(("node", dict(
                    title=end_chip(chain), subtitle=subtitle, prophet=True,
                    on_click=(lambda n=node: self.open_tree.emit("quraysh", n)) if life else None,
                    click_tip=tr("Click to read his life ﷺ and his place in the family of the Prophet ﷺ")
                    if key == "prophet" else tr("Click to read his life and his place in the family of the Prophet ﷺ"))))
            elif chain.get("raised"):
                # "رفعه": the narrator raises it to the Ma'sum without the links between — a gap, shown as one
                steps.append(("node", dict(title="رفعه", subtitle=tr("Raised (marfu'): the rest of the chain is left "
                                                                     "out — whom it reaches is not named"))))
            elif chain.get("problem") and chain["problem"] != core_isnad.BORROWED:
                from isnady.gui.chain_widgets import stop_note

                steps.append(("node", dict(title="…", subtitle=stop_note(chain))))
        if not steps:
            return
        if up:
            # from the top down: each caption still stands before its node
            pairs, pending = [], []
            for kind, what in steps:
                if kind == "caption":
                    pending.append(what)
                else:
                    pairs.append((pending, what))
                    pending = []
            steps = [x for caps, node in reversed(pairs) for x in [("caption", c) for c in caps] + [("node", node)]]
        count = sum(1 for kind, _ in steps if kind == "node")
        k = -1
        for kind, what in steps:
            if kind == "caption":
                self.body_layout.addWidget(_label(what, "Caption", wrap=True))
                continue
            k += 1
            nodes = count
            args = dict(what)
            i = args.pop("link", None)
            args["first"], args["last"] = k == 0, k == nodes - 1
            # the road above this node: in the book's order the link's own word (from the one before it); with the
            # Prophet ﷺ on top the word of the link above, the road coming down to this one
            term, sentence = None, ""
            if not up and i is not None:
                term = roads[i][0]
                if i:
                    sentence = tell(term, roads[i][1], roads[i - 1][1])
            elif up:
                above = (i + 1) if i is not None else (0 if args.get("latin") and k == nodes - 1 else None)
                if above is not None and above < len(roads):
                    term = roads[above][0]
                    if i is not None:
                        sentence = tell(term, roads[above][1], roads[i][1])
            if sentence:
                sentence = ("↓ " if up else "↑ ") + sentence
            self.body_layout.addWidget(ChainNode(args.pop("title"), args.pop("subtitle", ""), term, tell=sentence,
                                                 **args))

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
