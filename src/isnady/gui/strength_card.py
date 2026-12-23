"""The strength of a hadith's roads on the desktop (0.8.33, core.strength): everything the model computes, in full —
the estimate with its range on the scale of the four words, the isnad tree coloured by each narrator's reliability,
every road with its weakest narrator, the trunk that no number of roads can make stronger, the decisive narrators
(sensitivity, as a tornado), the narrators of the book that stand for the unknown, and how it is computed, with the
table of ranks. The mobile app shows the same figures in a few plain words (2026-12-18: "isnady desktop'ta bu
istatistik ve akademik kriterleri en üst seviyede vereceğiz, isnady mobile'da … çok daha basitleştirilmiş").
"""

from __future__ import annotations

import html

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from isnady.core import strength
from isnady.core.i18n import tr
from isnady.gui import theme

# the colour of each step of core.strength.level (3 sure … 0 very weak), as the rank colours of the chains
LEVEL_COLORS = {
    "light": {3: "#2E7D4F", 2: "#1D4777", 1: "#B4552D", 0: "#A33A3A"},
    "dark": {3: "#6FC08F", 2: "#7FAEE0", 1: "#E08A64", 0: "#E07A7A"},
}
BANDS = ((0, 50, 0), (50, 75, 1), (75, 90, 2), (90, 100, 3))     # the scale of the words: from, to, level


def level_color(level: int) -> QColor:
    return QColor(LEVEL_COLORS["dark" if theme.current().dark else "light"][level])


def word_level(p: int) -> int:
    return 3 if p >= 90 else 2 if p >= 75 else 1 if p >= 50 else 0


def _label(text: str, name: str = "", wrap: bool = False) -> QLabel:
    lab = QLabel(text)
    if name:
        lab.setObjectName(name)
    lab.setWordWrap(wrap)
    lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return lab


class Gauge(QWidget):
    """0–100 with the four bands of the words, the range as a band and the estimate as a mark."""

    def __init__(self, found: dict, parent=None) -> None:
        super().__init__(parent)
        self.found = found
        self.setMinimumHeight(46)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(520, 46)

    def paintEvent(self, _event) -> None:  # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width() - 2
        top, bar = 6, 12

        def x(v: float) -> float:
            return 1 + w * v / 100

        for a, b, lv in BANDS:
            c = level_color(lv)
            c.setAlpha(60)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(c)
            p.drawRect(QRectF(x(a), top, x(b) - x(a), bar))
        lo, hi, mid = self.found["low"], self.found["high"], self.found["percent"]
        c = level_color(word_level(mid))
        p.setBrush(c)
        p.drawRoundedRect(QRectF(x(lo), top - 2, max(3.0, x(hi) - x(lo)), bar + 4), 4, 4)
        p.setBrush(QColor(t.surface))
        p.setPen(QPen(QColor(t.ink), 2))
        p.drawEllipse(QPointF(min(max(x(mid), 8.0), self.width() - 8.0), top + bar / 2), 7, 7)
        p.setPen(QColor(t.muted))
        f = QFont(self.font())
        f.setPointSizeF(max(7.0, f.pointSizeF() * 0.85))
        p.setFont(f)
        for v in (0, 50, 75, 90, 100):
            label = f"{v}%"
            fm = QFontMetrics(f)
            tw = fm.horizontalAdvance(label)
            px = min(max(x(v) - tw / 2, 0), self.width() - tw)
            p.drawText(QPointF(px, top + bar + 6 + fm.ascent()), label)
        p.end()


class TreeView(QWidget):
    """The isnad tree, each narrator in the colour of his reliability; not known: grey and dashed."""

    W, H, PAD, BOX_W, BOX_H = 170, 74, 24, 152, 46

    def __init__(self, found: dict, names: dict[int, str], parent=None) -> None:
        super().__init__(parent)
        self.nodes = {n["id"]: n for n in found["nodes"]}
        self.names = names
        right = max((n["x"] for n in found["nodes"]), default=0) + self.W // 2 + self.PAD
        depth = max((n["depth"] for n in found["nodes"]), default=0) + 1
        self.setFixedSize(max(right, 320), 2 * self.PAD + depth * self.H)

    def _box(self, n: dict) -> QRectF:
        cx = n["x"]
        cy = self.PAD + n["depth"] * self.H + self.BOX_H / 2
        return QRectF(cx - self.BOX_W / 2, cy - self.BOX_H / 2, self.BOX_W, self.BOX_H)

    def paintEvent(self, _event) -> None:  # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(t.border), 1.6))
        for n in self.nodes.values():
            parent = self.nodes.get(n["parent"])
            if parent is None:
                continue
            a, b = self._box(parent), self._box(n)
            path = QPainterPath(QPointF(a.center().x(), a.bottom()))
            mid = (a.bottom() + b.top()) / 2
            path.cubicTo(QPointF(a.center().x(), mid), QPointF(b.center().x(), mid), QPointF(b.center().x(), b.top()))
            p.drawPath(path)
        base = QFont(self.font())
        small = QFont(base)
        small.setPointSizeF(max(7.0, base.pointSizeF() * 0.85))
        for n in self.nodes.values():
            r = self._box(n)
            if n["kind"] == "prophet":
                fill, edge, dashed = QColor(t.gilt), QColor(t.gold), False
            elif n["kind"] == "book":
                fill, edge, dashed = QColor(t.lapis_soft), (level_color(0) if n.get("cut") else QColor(t.lapis)), \
                    bool(n.get("cut"))
            elif not n["known"]:
                fill, edge, dashed = QColor(t.surface), QColor(t.muted), True
            else:
                edge = level_color(strength.level(n["r"]))
                fill = QColor(edge)
                fill.setAlpha(40)
                dashed = False
            pen = QPen(edge, 1.8)
            if dashed:
                pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.setBrush(fill)
            p.drawRoundedRect(r, 10, 10)
            p.setPen(QColor(t.ink))
            p.setFont(base)
            name = self.names.get(n["id"], n["label"])
            fm = QFontMetrics(base)
            shown = fm.elidedText(name, Qt.TextElideMode.ElideRight, int(r.width() - 16))
            if n["kind"] in ("narrator", "unread"):
                p.drawText(QRectF(r.left() + 8, r.top() + 4, r.width() - 16, r.height() / 2),
                           Qt.AlignmentFlag.AlignCenter, shown)
                p.setFont(small)
                p.setPen(QColor(t.muted) if not n["known"] else edge)
                note = f"{n['percent']}%" + ("" if n["known"] else " · " + (
                    tr("not identified") if n["kind"] == "unread" else tr("no verdict of his own")))
                p.drawText(QRectF(r.left() + 6, r.center().y(), r.width() - 12, r.height() / 2 - 4),
                           Qt.AlignmentFlag.AlignCenter, QFontMetrics(small).elidedText(
                               note, Qt.TextElideMode.ElideRight, int(r.width() - 12)))
            elif n.get("cut"):
                p.drawText(QRectF(r.left() + 8, r.top() + 4, r.width() - 16, r.height() / 2),
                           Qt.AlignmentFlag.AlignCenter, shown)
                p.setFont(small)
                p.setPen(level_color(0))
                p.drawText(QRectF(r.left() + 6, r.center().y(), r.width() - 12, r.height() / 2 - 4),
                           Qt.AlignmentFlag.AlignCenter, QFontMetrics(small).elidedText(
                               tr("chain cut short"), Qt.TextElideMode.ElideRight, int(r.width() - 12)))
            else:
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, shown)
        p.end()


class Tornado(QWidget):
    """The decisive narrators: the result with each at the foot and at the top of his range, on 0–100."""

    ROW = 26

    def __init__(self, found: dict, names: dict[int, str], parent=None) -> None:
        super().__init__(parent)
        self.rows = [(names.get(d["knot"], ""), d["low"], d["high"]) for d in found["decisive"]]
        self.mid = found["percent"]
        self.setMinimumHeight(self.ROW * len(self.rows) + 22)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(520, self.ROW * len(self.rows) + 22)

    def paintEvent(self, _event) -> None:  # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fm = QFontMetrics(p.font())
        name_w = min(280, max((fm.horizontalAdvance(n) for n, _a, _b in self.rows), default=80) + 28)
        left, right = name_w, self.width() - 64
        span = max(1, right - left)

        def x(v: float) -> float:
            return left + span * v / 100

        p.setPen(QPen(QColor(t.border), 1, Qt.PenStyle.DashLine))
        p.drawLine(QPointF(x(self.mid), 0), QPointF(x(self.mid), self.ROW * len(self.rows)))
        for i, (name, lo, hi) in enumerate(self.rows):
            y = i * self.ROW
            p.setPen(QColor(t.ink))
            p.drawText(QRectF(0, y, name_w - 10, self.ROW), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
                       fm.elidedText(name, Qt.TextElideMode.ElideRight, name_w - 14))
            c = level_color(word_level(lo))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(QRectF(x(lo), y + 7, max(3.0, x(hi) - x(lo)), self.ROW - 14), 4, 4)
            p.setPen(QColor(t.muted))
            p.drawText(QRectF(right + 8, y, 60, self.ROW), Qt.AlignmentFlag.AlignVCenter, f"{lo}–{hi}%")
        p.setPen(QColor(t.muted))
        for v in (0, 50, 100):
            label = f"{v}%"
            p.drawText(QPointF(x(v) - fm.horizontalAdvance(label) / 2, self.ROW * len(self.rows) + 16), label)
        p.end()


def _names(conn, found: dict) -> dict[int, str]:
    """Each knot's name in the reader's letters: the identified narrator's reading, else the words of the book."""
    from isnady.core import i18n
    from isnady.core import isnad as core_isnad
    from isnady.core import narrators as core_narrators

    lang = i18n.language()
    out = {}
    for n in found["nodes"]:
        if n["kind"] == "prophet":
            out[n["id"]] = tr("the Prophet ﷺ") if lang != "ar" else n["label"]
        elif n["kind"] == "narrator" and n.get("person") is not None and lang != "ar":
            out[n["id"]] = core_narrators.reading(conn, n["person"], n["label"])[0] or n["label"]
        elif n["kind"] == "unread" and lang != "ar":
            out[n["id"]] = core_isnad.name_reading(n["label"], lang)[0] or n["label"]
        else:
            out[n["id"]] = n["label"]
    return out


def _method_html() -> str:
    """How it is computed, with the table of ranks."""
    rows = "".join(
        f"<tr><td align='center'>{rank}</td><td align='right'>{round(r * 100, 1):g}%</td>"
        f"<td align='right'>{round(lo * 100, 1):g}–{round(hi * 100, 1):g}%</td></tr>"
        for rank, (r, lo, hi) in sorted(strength.RANKS.items()))
    shia = "".join(
        f"<tr><td align='center'>{rank}</td><td align='right'>{round(r * 100, 1):g}%</td>"
        f"<td align='right'>{round(lo * 100, 1):g}–{round(hi * 100, 1):g}%</td></tr>"
        for rank, (r, lo, hi) in sorted(strength.RANKS_SHIA.items()))
    head = (f"<tr><th>{html.escape(tr('Rank'))}</th><th>{html.escape(tr('Reliability'))}</th>"
            f"<th>{html.escape(tr('Range'))}</th></tr>")
    text = html.escape(tr(
        "Each narrator has a reliability: the chance that he passed this narration on as he heard it, with a range "
        "of how sure that is, from his critic's rank (the table: an assumption, written out). A narrator without a "
        "verdict of his own stands as the identified narrators of his book (empirical Bayes). On the tree the words "
        "reach the books through a narrator when he passed them on and at least one road below him carries them on; "
        "the errors of different narrators are taken as independent, as every count of roads takes them. All "
        "narrators at the low end of their range give the lowest result, all at the high end the highest: the exact "
        "bounds, the same every time. No number of roads makes the hadith stronger than the trunk all its roads "
        "share, and a road is as strong as its weakest narrator. A model of the chains: the grades of the scholars, "
        "the matn and its defects ('illa, shudhudh) are not in it."))
    # the heading apart: a quote of the f-string's own kind inside it is Python 3.12's, and isnady runs from 3.10
    rank = html.escape(tr("Ibn Hajar's rank"))
    return (f"<p>{text}</p><p><b>{rank}</b></p>"
            f"<table cellspacing='0' cellpadding='3'>{head}{rows}</table>"
            f"<p><b>{html.escape(tr('Shia'))}</b></p><table cellspacing='0' cellpadding='3'>{head}{shia}</table>")


def data(conn, hadith_id: int) -> tuple[dict, dict] | None:
    """What the card shows (the weighing and the narrators' names), or None when no road reaches the Prophet ﷺ:
    read on the reader beside the window (gui.background), the card drawn from it after."""
    found = strength.analyse(conn, hadith_id)
    if not found["reaches"]:
        return None
    return found, _names(conn, found)


def card(conn, hadith_id: int, read: tuple[dict, dict] | None = None) -> QFrame | None:
    """The card of the isnad page, or None when no road reaches the Prophet ﷺ; read: data() already read."""
    read = read if read is not None else data(conn, hadith_id)
    if read is None:
        return None
    found, names = read
    t = theme.current()
    frame = QFrame()
    frame.setObjectName("Card")
    box = QVBoxLayout(frame)
    box.setContentsMargins(26, 18, 26, 18)
    box.setSpacing(8)
    head = _label(tr("The strength of its roads"), "CardTitle")
    head.setFont(theme.reading_font(14, bold=True))
    box.addWidget(head)
    box.addWidget(_label(tr("A model of the chains, not a verdict on the hadith: how likely the words reached the "
                            "books from the Prophet ﷺ through at least one road."), "Caption", wrap=True))
    # the estimate
    row = QHBoxLayout()
    big = QLabel(f"{found['percent']}%")
    big.setFont(theme.reading_font(30, bold=True))
    big.setStyleSheet(f"color: {level_color(word_level(found['percent'])).name()};")
    row.addWidget(big)
    row.addSpacing(10)
    words = QVBoxLayout()
    words.setSpacing(0)
    w = _label(tr(found["word"]))
    w.setFont(theme.reading_font(15, bold=True))
    words.addWidget(w)
    sub = tr("range {low}%–{high}%", low=found["low"], high=found["high"])
    if found["uncertain"]:
        sub += " · " + tr("uncertain")
    words.addWidget(_label(sub, "Caption"))
    row.addLayout(words)
    row.addStretch(1)
    box.addLayout(row)
    box.addWidget(Gauge(found))
    notes = []
    if found["unknown"]:
        notes.append(tr("{n} narrators without a verdict of their own are counted as the narrators of their book.",
                        n=found["unknown"]))
    if found["trunk"] and found["ceiling"] < 100 and len(found["roads"]) > 1:
        notes.append(tr("The trunk up to the common link, {name}: no number of roads makes it stronger than {p}%.",
                        name=names.get(found["trunk"][-1], ""), p=found["ceiling"]))
    for n in notes:
        box.addWidget(_label(n, "Lead", wrap=True))
    # the tree
    view = TreeView(found, names)
    scroll = QScrollArea()
    scroll.setWidget(view)
    scroll.setWidgetResizable(False)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setFixedHeight(min(view.height() + 18, 640))
    scroll.setStyleSheet(f"QScrollArea {{ background: {t.surface}; }}")
    box.addWidget(scroll)
    legend = QHBoxLayout()
    for lv in (3, 2, 1, 0):
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {level_color(lv).name()};")
        legend.addWidget(dot)
        legend.addWidget(_label(tr(strength.WORDS[3 - lv][1]), "Caption"))
        legend.addSpacing(8)
    dot = QLabel("◌")
    dot.setStyleSheet(f"color: {t.muted};")
    legend.addWidget(dot)
    legend.addWidget(_label(tr("no verdict of his own"), "Caption"))
    legend.addStretch(1)
    box.addLayout(legend)
    # the roads
    box.addSpacing(6)
    roads = _label(tr("Roads"), "ChainSection")
    box.addWidget(roads)
    for r in found["roads"]:
        weak = r["weakest"]
        line = f"{r['book']}: <b>{r['percent']}%</b>"
        if weak is not None and not r["cut"]:
            node = next(n for n in found["nodes"] if n["id"] == weak)
            line += " — " + html.escape(tr("weakest: {name} ({p}%)", name=names.get(weak, ""), p=node["percent"]))
        if r["cut"]:
            line += " — " + html.escape(tr("chain cut short: the narrators dropped count as one unknown man"))
        lab = QLabel(line)
        lab.setWordWrap(True)
        box.addWidget(lab)
    # the decisive narrators
    if found["decisive"]:
        box.addSpacing(6)
        box.addWidget(_label(tr("Decisive narrators"), "ChainSection"))
        box.addWidget(_label(tr("The result with each at the foot and at the top of his range: where knowing him "
                                "better would change it."), "Caption", wrap=True))
        box.addWidget(Tornado(found, names))
    for key, pr in found["priors"].items():
        named = conn.execute("SELECT name FROM collections WHERE key = ?", (key,)).fetchone()
        from isnady.core import titles

        box.addWidget(_label(tr("{book}: its identified narrators {r}% ({low}%–{high}%), {links} links",
                                book=titles.book(key, named[0] if named else key), r=pr["r"], low=pr["low"], high=pr["high"], links=pr["links"]), "Caption",
                             wrap=True))
    # how it is computed
    toggle = QToolButton()
    toggle.setText(tr("How it is computed"))
    toggle.setCheckable(True)
    toggle.setArrowType(Qt.ArrowType.RightArrow)
    toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    method = QLabel(_method_html())
    method.setWordWrap(True)
    method.setTextFormat(Qt.TextFormat.RichText)
    method.setVisible(False)

    def flip(on: bool) -> None:
        method.setVisible(on)
        toggle.setArrowType(Qt.ArrowType.DownArrow if on else Qt.ArrowType.RightArrow)

    toggle.toggled.connect(flip)
    box.addWidget(toggle)
    box.addWidget(method)
    return frame
