"""The grade at the head of a hadith, and how many hadith there are of each grade (GR-HEAD, 0.8.11).

Bayram, 2026-12-10 (isnady-mobile 0.3.5, then the desktop): "Zayıf hadis aradım, çıkanlardan baktım sahih duruyordu?
Bu nasıl olur. Hadisin başında sahih, hasen … olduğu belirtilsin. Bir de bir yerde toplam hadisler içinde kaç sahih kaç
hasen … sayıları olsun … desktop edition'da da aynı strateji olacak."

Each card begins with what its graders said, each grade of its road's scale once (core.grades.verdict): one pill per
grade, in the colours of the Statistics page (accepted in blue, rejected in red; the Imami scale its own), and a note
when the graders differ or when the hadith is al-Bukhari's or Muslim's, sahih by its compiler's condition. The Search
page's start shows the hadith of each grade, the Sunni books and the Shia books apart, each on its own scale.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QLayout, QVBoxLayout, QWidget

from isnady.core import grades as core_grades
from isnady.core.i18n import tr
from isnady.gui import theme

# the same colours as the Statistics page (statistics_page.GRADE_COLORS / IMAMI_GRADE_COLORS), by grade
_SUNNI = {False: ["#1E4A8A", "#8DB4DE", "#E4997A", "#C8564A", "#8E2A25"],
          True: ["#6E9FE0", "#2E5A92", "#B4543F", "#D86A55", "#F08A75"]}
_SHIA = {False: ["#1E4A8A", "#8DB4DE", "#C9C6C0", "#C8564A"],
         True: ["#6E9FE0", "#2E5A92", "#55534F", "#D86A55"]}
_SUNNI_CODES = ["sahih", "hasan", "daif", "very-weak", "fabricated"]
_SHIA_CODES = ["imami-sahih", "imami-hasan", "muwaththaq", "imami-daif"]
_LABELS = {c: l for c, _g, l in core_grades.SUNNI_FILTERS + core_grades.SHIA_FILTERS}


def color(code: str) -> str:
    """The colour of a grade code; the graders differing and no grade in the muted ink of the theme."""
    dark = theme.current().dark
    if code in _SUNNI_CODES:
        return _SUNNI[dark][_SUNNI_CODES.index(code)]
    if code in _SHIA_CODES:
        return _SHIA[dark][_SHIA_CODES.index(code)]
    return theme.current().muted


def _pill(text: str, tint: str, big: bool) -> QLabel:
    c = QColor(tint)
    label = QLabel("●  " + text)
    label.setStyleSheet(
        f"QLabel {{ color: {tint}; background: rgba({c.red()},{c.green()},{c.blue()},0.13); "
        f"border: 1px solid rgba({c.red()},{c.green()},{c.blue()},0.35); border-radius: {13 if big else 11}px; "
        f"padding: {5 if big else 3}px {14 if big else 11}px; font-weight: 700; "
        f"font-size: {14 if big else 12.5}px; }}")
    return label


class VerdictBand(QWidget):
    """One pill per grade the graders gave (soundest first), and what to know beside them."""

    def __init__(self, v: dict, big: bool = False, parent=None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 2, 0, 2)
        row.setSpacing(6)
        if not v["codes"]:
            row.addWidget(_pill(tr("not graded"), theme.current().muted, big))
        for code in v["codes"]:
            row.addWidget(_pill(tr(_LABELS[code]), color(code), big))
        notes = []
        if v["differ"]:
            notes.append(tr("the graders differ"))
        if v["condition"]:
            notes.append(tr("sahih by its compiler's condition"))
        if v["shia"]:
            notes.append(tr("Imami scale"))
        if notes:
            note = QLabel(" · ".join(notes))
            t = theme.current()
            note.setStyleSheet(f"color: {_SUNNI[t.dark][2] if v['differ'] else t.muted}; font-weight: 600;")
            row.addWidget(note)
        row.addStretch(1)
        tips = {True: tr("Its graders gave more than one grade: each is shown, and the hadith is found by a grade "
                         "only when every grade is among those chosen, unless the search takes the hadith the "
                         "graders differ on too."),
                False: tr("What its graders said, each grade of its scale once. Each grader's own words are under "
                          "the chain.")}
        self.setToolTip(tips[bool(v["differ"])] if not v["condition"] else
                        tr("No grader grades the hadith of the two Sahihs: they are sahih by their compiler's "
                           "condition and by the community's acceptance of the two books. This is the rule of "
                           "hadith science, not a grader's grade; each such hadith says so."))


class _Bar(QWidget):
    """The share of each grade, side by side; the graders differing hatched."""

    def __init__(self, parts: list[tuple[str, int]], parent=None) -> None:
        super().__init__(parent)
        self._parts = [(c, n) for c, n in parts if n]
        self.setFixedHeight(14)

    def paintEvent(self, _e) -> None:  # noqa: N802 — Qt's name
        total = sum(n for _c, n in self._parts) or 1
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 7, 7)
        p.setClipPath(clip)
        x, w, gap = 0.0, float(self.width()), 2.0
        for code, n in self._parts:
            width = max(3.0, w * n / total)
            rect = QRectF(x, 0, max(1.0, width - gap), self.height())
            if code == "differ":
                p.setBrush(QBrush(QColor(theme.current().muted), Qt.BrushStyle.BDiagPattern))
                p.setPen(QPen(QColor(theme.current().muted), 1))
            else:
                p.setBrush(QColor(color(code) if "ungraded" not in code else theme.current().border))
                p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(rect)
            x += width
        p.end()


class GradeCounts(QFrame):
    """How many hadith of each grade, the Sunni books and the Shia books apart (core.grades.counts)."""

    def __init__(self, counts: dict, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setMaximumWidth(720)
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 16, 22, 16)
        box.setSpacing(10)
        box.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)     # never squeezed by the page around it
        title = QLabel(tr("Grades of the hadith"))
        title.setObjectName("CardTitle")
        title.setFont(theme.reading_font(15, bold=True))
        box.addWidget(title)
        t = theme.current()
        for road, head, codes in (("sunni", tr("Sunni books"), _SUNNI_CODES),
                                  ("shia", tr("Shia books (Imami scale)"), _SHIA_CODES)):
            r = counts.get(road) or {}
            total = r.get("total", 0)
            if not total:
                continue
            none = "imami-ungraded" if road == "shia" else "ungraded"
            rows = [(c, tr(_LABELS[c])) for c in codes] + [("differ", tr("the graders differ")),
                                                          (none, tr("not graded"))]
            rows = [(c, label, r.get(c, 0)) for c, label in rows if r.get(c, 0)]
            if box.count() > 1:
                box.addSpacing(8)
            top = QHBoxLayout()
            name = QLabel(head)
            name.setFont(theme.reading_font(13, bold=True))
            top.addWidget(name)
            top.addStretch(1)
            # the hadith graded here are those on this computer; the library's, when some of its books are not
            # (core.library, 0.8.25)
            from isnady.core import library

            whole = (library.numbers().get("traditions", {}).get(road) or {}).get("hadith", 0)
            top.addWidget(QLabel(tr("{n:,} of the library's {all:,} hadith", n=total, all=whole) if total < whole
                                 else tr("{n:,} hadith", n=total)))
            box.addLayout(top)
            box.addWidget(_Bar([(c, k) for c, _l, k in rows]))
            grid = QGridLayout()
            grid.setHorizontalSpacing(14)
            grid.setVerticalSpacing(5)
            for i, (code, label, k) in enumerate(rows):
                dot = QLabel("▨" if code == "differ" else "●")
                dot.setStyleSheet(f"color: {t.muted if code == 'differ' else color(code) if 'ungraded' not in code else t.border};")
                col = (i % 2) * 4
                grid.addWidget(dot, i // 2, col)
                grid.addWidget(QLabel(label), i // 2, col + 1)
                num = QLabel(f"{k:,}")
                num.setStyleSheet("font-weight: 700;")
                num.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                grid.addWidget(num, i // 2, col + 2)
                for w in (dot, num):
                    w.setMinimumHeight(w.fontMetrics().height() + 4)     # each row its own height
                share = 100 * k / total
                pct = QLabel(f"{share:.0f}%" if share >= 10 else f"{share:.1f}%" if share >= 1 else "<1%")
                pct.setStyleSheet(f"color: {t.muted};")
                pct.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                grid.addWidget(pct, i // 2, col + 3)
            grid.setColumnStretch(1, 1)
            grid.setColumnStretch(5, 1)
            box.addLayout(grid)
        note = QLabel(tr("Each hadith once: under its grade when its graders agree. al-Bukhari's and Muslim's are sahih "
                         "by their compiler's condition."))
        note.setObjectName("Caption")
        note.setWordWrap(True)
        box.addWidget(note)
