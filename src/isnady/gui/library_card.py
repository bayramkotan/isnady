"""The library at a glance, on the start page: the hadith, the hadith books and the narrators large, and under them,
small, the works beyond the hadith collections and the totals (0.8.43).

Bayram, 2026-12-22: "bizim için önemli olan hadis sayısı … önceliğimiz hadis ve hadis kitapları … bunları büyük
göstereceğiz. Ama diğer kaynakları küçükte olsa göstermemiz lazım. Ne olduklarını da açıklamamız lazım." The numbers
are the library's (core.library), the same in isnady, isnady-rs, isnady mobile and on isnady.net, whatever is on this
computer; the works are counted apart because their reports are not all hadith (Learn → Kinds of books)."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLayout, QPushButton, QVBoxLayout

from isnady.core.i18n import tr, num
from isnady.gui import theme


def totals(lib: dict) -> tuple[int, int, int, int]:
    """(works, their reports, books in all, texts in all) of the library's numbers."""
    works = lib.get("works") or {}
    w, r = int(works.get("books", 0) or 0), int(works.get("reports", 0) or 0)
    return w, r, int(lib.get("books", 0) or 0) + w, int(lib.get("hadith", 0) or 0) + r


class LibraryCard(QFrame):
    def __init__(self, lib: dict, open_works: Callable[[], None] | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setMaximumWidth(720)
        t = theme.current()
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 16, 22, 16)
        box.setSpacing(10)
        box.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        title = QLabel(tr("The library"))
        title.setObjectName("CardTitle")
        title.setFont(theme.reading_font(15, bold=True))
        box.addWidget(title)

        row = QHBoxLayout()
        row.setSpacing(34)
        for value, label in ((lib.get("hadith", 0), tr("Hadith")), (lib.get("books", 0), tr("Hadith books")),
                             (lib.get("narrators", 0), tr("Narrators"))):
            if not value:
                continue
            cell = QVBoxLayout()
            cell.setSpacing(0)
            number = QLabel(f"{num(int(value))}")
            number.setFont(theme.reading_font(26, bold=True))
            number.setStyleSheet(f"color: {t.ink};")
            name = QLabel(label)
            name.setStyleSheet(f"color: {t.muted};")
            cell.addWidget(number)
            cell.addWidget(name)
            row.addLayout(cell)
        row.addStretch(1)
        box.addLayout(row)

        works, reports, books, texts = totals(lib)
        if works:
            small = QLabel(
                tr("Beside the hadith books, and counted apart: {works} works of tafsir, fiqh, zuhd, history and other "
                   "fields, with {reports:,} reports.", works=works, reports=reports) + " "
                + tr("Many of their reports are sayings of the Companions and the Successors, or hadith already in "
                     "the hadith books with other chains; so they are counted apart, and the hadith count is that of "
                     "the hadith books.") + " "
                + tr("In all: {books} books, {texts:,} texts.", books=books, texts=texts))
            small.setWordWrap(True)
            small.setStyleSheet(f"color: {t.muted}; font-size: 9pt;")
            box.addWidget(small)
            if open_works is not None:
                more = QPushButton(tr("What are the works? ▸"))
                more.setObjectName("Link")
                more.setCursor(Qt.CursorShape.PointingHandCursor)
                more.clicked.connect(lambda _c=False: open_works())
                foot = QHBoxLayout()
                foot.addWidget(more)
                foot.addStretch(1)
                box.addLayout(foot)
