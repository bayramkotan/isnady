"""Learn → the diagrams of the articles (0.8.13), drawn with QPainter in the theme's colours.

Bayram (2026-12-11): "Learn'de grafikler ekleyebiliriz. Oklar ve şekillerle hadis çeşitlerini güzelce anlatabiliriz"
· (2026-12-12): "Hadisler … Kur'an gibi sözlü ve yazılı olarak korunmuştur. Bunun tarihi sürecini görsel olarak
açıklama".

Four kinds, read from assets/learn/articles.json ("diagrams"):

  * tree    a root and its branches (the kinds by the number of narrators, whose word it reaches, the Sunnah
            explaining the Qur'an's commands): the branches side by side when the page is wide, one under the
            other when it is narrow, their own branches stacked below them;
  * flow    steps one under another with arrows (how the religion reached us, the five conditions of a sahih
            hadith): what happens when a step fails beside it, in red;
  * lanes   periods down, lanes across (the Qur'an, the hadith by memory, the hadith by writing);
  * chains  the links of a chain from the Prophet ﷺ to the compiler, the dropped ones struck out (where a chain
            is broken: mursal, munqati', mu'dal, mu'allaq, tadlis).

The layout is worked out for the width the widget is given (heightForWidth); Arabic is drawn right to left by
mirroring it. Every text is the article's, in the reader's language (English when the article has none).
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import QSizePolicy, QWidget

from isnady.core import learn_history
from isnady.gui import theme

LANE_COLOURS = ("#B7862A", "#2F6FBF", "#2E8B61", "#8B4A2B")
FAIL = "#C9483F"
OK = "#2E8B61"
WRAP = Qt.TextFlag.TextWordWrap


def _mix(a: str, b: str, amount: float) -> QColor:
    x, y = QColor(a), QColor(b)
    return QColor(int(x.red() + (y.red() - x.red()) * amount), int(x.green() + (y.green() - x.green()) * amount),
                  int(x.blue() + (y.blue() - x.blue()) * amount))


class DiagramView(QWidget):
    def __init__(self, diagram_id: str, lang: str, colour: str, parent=None) -> None:
        super().__init__(parent)
        self.d = learn_history.diagram(diagram_id) or {}
        self.lang = lang
        self.colour = colour
        self.rtl = lang in ("ar", "fa", "ur")
        self._ops: list = []
        self._for_width = -1
        self._height = 120
        sp = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sp.setHeightForWidth(True)
        self.setSizePolicy(sp)
        self.setMinimumWidth(280)

    # ------------------------------------------------------------------ sizes
    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        self._layout(width)
        return int(self._height)

    def sizeHint(self) -> QSize:
        w = max(self.width(), 600)
        return QSize(w, self.heightForWidth(w))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._layout(self.width())
        if abs(self.height() - self._height) > 1:
            self.setMinimumHeight(int(self._height))
            self.updateGeometry()

    # ------------------------------------------------------------------ text and fonts
    def say(self, value) -> str:
        return learn_history.say(value, self.lang)

    def _fonts(self) -> tuple[QFont, QFont, QFont]:
        if self.rtl:
            body = theme.script_font("arabic", factor=0.72)
            bold = theme.script_font("arabic", bold=True, factor=0.76)
            small = theme.script_font("arabic", factor=0.64)
        else:
            body = theme.reading_font(12)
            bold = theme.reading_font(12.5, bold=True)
            small = theme.reading_font(11)
        return body, bold, small

    @staticmethod
    def _h(font: QFont, text: str, width: float) -> float:
        if not text:
            return 0.0
        return QFontMetricsF(font).boundingRect(QRectF(0, 0, max(width, 10), 10000), WRAP, text).height()

    def _box_height(self, label: str, note: str, width: float) -> float:
        body, bold, _small = self._fonts()
        inner = width - 24
        h = 10 + self._h(bold, label, inner)
        if note:
            h += 4 + self._h(body, note, inner)
        return h + 10

    # ------------------------------------------------------------------ the layout (a list of things to draw)
    def _layout(self, width: int) -> None:
        if width == self._for_width:
            return
        self._for_width = width
        ops: list = []
        _body, bold, _small = self._fonts()
        y = 4.0
        title = self.say(self.d.get("title"))
        if title:
            th = self._h(bold, title, width)
            ops.append(("text", QRectF(0, y, width, th), title, "title"))
            y += th + 12
        kind = self.d.get("kind")
        if kind == "tree":
            y = self._tree(ops, width, y)
        elif kind == "flow":
            y = self._flow(ops, width, y)
        elif kind == "lanes":
            y = self._lanes(ops, width, y)
        elif kind == "chains":
            y = self._chains(ops, width, y)
        self._ops = ops
        self._height = y + 6

    def _box(self, ops: list, rect: QRectF, label: str, note: str, tone: str, colour: str | None = None) -> None:
        ops.append(("box", rect, label, note, tone, colour or self.colour))

    def _tree(self, ops: list, width: float, y: float) -> float:
        root = self.d.get("root", {})
        label, note = self.say(root.get("label")), self.say(root.get("note"))
        rh = self._box_height(label, note, width)
        rbox = QRectF(0, y, width, rh)
        self._box(ops, rbox, label, note, "root")
        y += rh
        kids = root.get("children", [])
        if not kids:
            return y
        gap = 14.0
        side_by_side = width / len(kids) >= 170
        if side_by_side:
            cw = (width - gap * (len(kids) - 1)) / len(kids)
            heights = [self._box_height(self.say(k.get("label")), self.say(k.get("note")), cw) for k in kids]
            row_h = max(heights)
            bus = y + 16
            top = bus + 14
            ops.append(("line", QPointF(width / 2, y), QPointF(width / 2, bus)))
            xs = [i * (cw + gap) + cw / 2 for i in range(len(kids))]
            ops.append(("line", QPointF(xs[0], bus), QPointF(xs[-1], bus)))
            bottom = top + row_h
            for i, k in enumerate(kids):
                x = i * (cw + gap)
                ops.append(("arrow", QPointF(xs[i], bus), QPointF(xs[i], top)))
                self._box(ops, QRectF(x, top, cw, row_h), self.say(k.get("label")), self.say(k.get("note")), "branch",
                          LANE_COLOURS[i % len(LANE_COLOURS)] if len(kids) > 1 else None)
                gy = top + row_h
                for j, g in enumerate(k.get("children", [])):
                    gw = cw - 18
                    gh = self._box_height(self.say(g.get("label")), self.say(g.get("note")), gw)
                    gy += 10
                    ops.append(("elbow", QPointF(x + 9, gy - 10 if j else top + row_h), QPointF(x + 18, gy + gh / 2)))
                    self._box(ops, QRectF(x + 18, gy, gw, gh), self.say(g.get("label")), self.say(g.get("note")),
                              "leaf", LANE_COLOURS[i % len(LANE_COLOURS)])
                    gy += gh
                bottom = max(bottom, gy)
            return bottom
        # narrow: one under another along a trunk on the leading side
        trunk = 12.0
        y += 6
        start = y - 6
        for i, k in enumerate(kids):
            kh = self._box_height(self.say(k.get("label")), self.say(k.get("note")), width - 28)
            y += 8
            ops.append(("elbow", QPointF(trunk, start), QPointF(28, y + kh / 2)))
            self._box(ops, QRectF(28, y, width - 28, kh), self.say(k.get("label")), self.say(k.get("note")), "branch",
                      LANE_COLOURS[i % len(LANE_COLOURS)])
            start = y + kh / 2
            y += kh
            for g in k.get("children", []):
                gh = self._box_height(self.say(g.get("label")), self.say(g.get("note")), width - 52)
                y += 6
                ops.append(("elbow", QPointF(40, y - 6), QPointF(52, y + gh / 2)))
                self._box(ops, QRectF(52, y, width - 52, gh), self.say(g.get("label")), self.say(g.get("note")), "leaf",
                          LANE_COLOURS[i % len(LANE_COLOURS)])
                y += gh
        return y

    def _flow(self, ops: list, width: float, y: float) -> float:
        steps = self.d.get("steps", [])
        has_fail = any(s.get("fail") for s in steps)
        wide = width >= 560 and has_fail
        main_w = width * (0.56 if wide else 1.0) if has_fail else min(width, 640)
        main_x = 0.0
        fail_x = main_w + 34
        fail_w = width - fail_x
        _body, _bold, small = self._fonts()
        for i, s in enumerate(steps):
            label = f"{i + 1}. {self.say(s.get('label'))}" if has_fail else self.say(s.get("label"))
            note = self.say(s.get("note"))
            h = self._box_height(label, note, main_w)
            fail = self.say(s.get("fail"))
            if wide and fail:
                fh = self._h(small, fail, fail_w - 20) + 16
                h = max(h, fh)
            box = QRectF(main_x, y, main_w, h)
            self._box(ops, box, label, note, "step")
            if fail:
                if wide:
                    fh = self._h(small, fail, fail_w - 20) + 16
                    frect = QRectF(fail_x, y + (h - fh) / 2, fail_w, fh)
                    ops.append(("arrow", QPointF(main_w, y + h / 2), QPointF(fail_x, y + h / 2), FAIL))
                    ops.append(("fail", frect, fail))
                else:
                    fh = self._h(small, "✗ " + fail, width - 44) + 14
                    frect = QRectF(24, y + h + 6, width - 24, fh)
                    ops.append(("elbow", QPointF(12, y + h), QPointF(24, y + h + 6 + fh / 2), FAIL))
                    ops.append(("fail", frect, fail))
                    h += fh + 6
            y += h
            if i < len(steps) - 1 or self.d.get("end"):
                ops.append(("arrow", QPointF(main_x + main_w / 2, y), QPointF(main_x + main_w / 2, y + 22)))
                y += 22
        if self.d.get("end"):
            end = self.say(self.d["end"])
            ew = min(main_w, 260)
            ops.append(("end", QRectF(main_x + (main_w - ew) / 2, y, ew, 40), "✓  " + end))
            y += 40
        return y

    def _lanes(self, ops: list, width: float, y: float) -> float:
        lanes = self.d.get("lanes", [])
        rows = self.d.get("rows", [])
        body, bold, _small = self._fonts()
        n = max(1, len(lanes))
        if width >= 700:
            when_w = 132.0
            gap = 10.0
            lw = (width - when_w - gap * n) / n
            # the lanes' names as coloured heads
            head_h = max(self._h(bold, self.say(l["name"]), lw - 16) for l in lanes) + 14
            for i, lane in enumerate(lanes):
                x = when_w + gap + i * (lw + gap)
                ops.append(("head", QRectF(x, y, lw, head_h), self.say(lane["name"]), LANE_COLOURS[i % len(LANE_COLOURS)]))
            y += head_h + 8
            for r, row in enumerate(rows):
                cells = [self.say(row.get("cells", {}).get(l["key"])) for l in lanes]
                h = max([self._h(body, c, lw - 20) + 18 for c in cells] + [self._h(bold, self.say(row.get("when")), when_w - 10) + 12])
                ops.append(("when", QRectF(0, y, when_w, h), self.say(row.get("when"))))
                for i, c in enumerate(cells):
                    x = when_w + gap + i * (lw + gap)
                    ops.append(("cell", QRectF(x, y, lw, h), c, LANE_COLOURS[i % len(LANE_COLOURS)]))
                y += h
                if r < len(rows) - 1:
                    for i in range(n):
                        x = when_w + gap + i * (lw + gap) + lw / 2
                        ops.append(("arrow", QPointF(x, y + 1), QPointF(x, y + 13), LANE_COLOURS[i % len(LANE_COLOURS)]))
                    y += 14
            return y
        # narrow: period by period, each lane's text under the period
        for row in rows:
            wh = self._h(bold, self.say(row.get("when")), width) + 8
            ops.append(("when", QRectF(0, y, width, wh), self.say(row.get("when"))))
            y += wh + 2
            for i, lane in enumerate(lanes):
                c = self.say(row.get("cells", {}).get(lane["key"]))
                if not c:
                    continue
                text = f"{self.say(lane['name'])}: {c}"
                h = self._h(body, text, width - 26) + 14
                ops.append(("cell", QRectF(0, y, width, h), text, LANE_COLOURS[i % len(LANE_COLOURS)]))
                y += h + 4
            y += 10
        return y

    def _chains(self, ops: list, width: float, y: float) -> float:
        nodes = [self.say(n) for n in self.d.get("nodes", [])]
        _body, bold, small = self._fonts()
        n = max(1, len(nodes))
        label_w = 112.0 if width >= 620 else 0.0
        avail = width - label_w - (10 if label_w else 0)
        gap = 12.0
        nw = (avail - gap * (n - 1)) / n
        pill_h = max(self._h(small, t, nw - 8) for t in nodes) + 12
        for row in self.d.get("rows", []):
            label = self.say(row.get("label"))
            gaps, hidden = set(row.get("gaps", [])), set(row.get("hidden", []))
            x0 = label_w + (10 if label_w else 0)
            if not label_w:
                lh = self._h(bold, label, width) + 4
                ops.append(("text", QRectF(0, y, width, lh), label, "bold"))
                y += lh + 2
            else:
                ops.append(("text", QRectF(0, y, label_w, pill_h), label, "bold-mid"))
            for i, t in enumerate(nodes):
                x = x0 + i * (nw + gap)
                state = "gap" if i in gaps else "hidden" if i in hidden else "ok"
                if i:
                    style = "dash" if state != "ok" or (i - 1) in gaps or (i - 1) in hidden else "solid"
                    ops.append(("link", QPointF(x - gap, y + pill_h / 2), QPointF(x, y + pill_h / 2), style))
                ops.append(("node", QRectF(x, y, nw, pill_h), t, state))
            y += pill_h + 4
            note = self.say(row.get("note"))
            if note:
                nh = self._h(small, note, avail)
                ops.append(("text", QRectF(x0, y, avail, nh), note, "muted"))
                y += nh
            y += 14
        return y

    # ------------------------------------------------------------------ drawing
    def _m(self, r: QRectF) -> QRectF:
        if not self.rtl:
            return r
        return QRectF(self.width() - r.x() - r.width(), r.y(), r.width(), r.height())

    def _p(self, p: QPointF) -> QPointF:
        return QPointF(self.width() - p.x(), p.y()) if self.rtl else p

    def paintEvent(self, _event) -> None:
        self._layout(self.width())
        th = theme.current()
        body, bold, small = self._fonts()
        lead = Qt.AlignmentFlag.AlignRight if self.rtl else Qt.AlignmentFlag.AlignLeft
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setLayoutDirection(Qt.LayoutDirection.RightToLeft if self.rtl else Qt.LayoutDirection.LeftToRight)
        line_colour = QColor(th.muted)
        for op in self._ops:
            kind = op[0]
            if kind == "text":
                _k, r, text, style = op
                p.setPen(QColor(th.muted if style in ("muted", "title") else th.ink))
                p.setFont(bold if style.startswith("bold") or style == "title" else small if style == "muted" else body)
                flags = lead | WRAP | (Qt.AlignmentFlag.AlignVCenter if style == "bold-mid" else Qt.AlignmentFlag.AlignTop)
                p.drawText(self._m(r), flags, text)
            elif kind == "box":
                _k, r, label, note, tone, colour = op
                r = self._m(r)
                fill = _mix(th.surface, colour, 0.16 if th.dark else 0.09)
                if tone == "root":
                    fill = _mix(th.surface, colour, 0.28 if th.dark else 0.16)
                p.setPen(QPen(_mix(th.surface, colour, 0.65), 1.2))
                p.setBrush(fill)
                p.drawRoundedRect(r, 9, 9)
                stripe = QRectF(r.right() - 4, r.y() + 6, 3, r.height() - 12) if self.rtl else \
                    QRectF(r.x() + 1, r.y() + 6, 3, r.height() - 12)
                p.fillRect(stripe, QColor(colour))
                inner = r.adjusted(12, 10, -12, -10)
                lh = self._h(bold, label, inner.width())
                p.setPen(QColor(th.ink))
                p.setFont(bold)
                p.drawText(QRectF(inner.x(), inner.y(), inner.width(), lh), lead | WRAP, label)
                if note:
                    p.setPen(QColor(th.ink if tone in ("root", "step") else th.muted))
                    p.setFont(body)
                    p.drawText(QRectF(inner.x(), inner.y() + lh + 4, inner.width(), inner.height() - lh - 4),
                               lead | WRAP, note)
            elif kind in ("line", "arrow", "elbow"):
                a, b = self._p(op[1]), self._p(op[2])
                colour = QColor(op[3]) if len(op) > 3 else line_colour
                p.setPen(QPen(colour, 1.6))
                p.setBrush(Qt.BrushStyle.NoBrush)
                if kind == "elbow":
                    path = QPainterPath(a)
                    path.lineTo(a.x(), b.y())
                    path.lineTo(b)
                    p.drawPath(path)
                    self._head(p, QPointF(a.x(), b.y()), b, colour)
                else:
                    p.drawLine(a, b)
                    if kind == "arrow":
                        self._head(p, a, b, colour)
            elif kind == "fail":
                _k, r, text = op
                r = self._m(r)
                p.setPen(QPen(QColor(FAIL), 1.2, Qt.PenStyle.DashLine))
                p.setBrush(_mix(th.surface, FAIL, 0.16 if th.dark else 0.07))
                p.drawRoundedRect(r, 8, 8)
                p.setPen(QColor(FAIL) if not th.dark else QColor(FAIL).lighter(140))
                p.setFont(small)
                p.drawText(r.adjusted(10, 7, -10, -7), lead | WRAP | Qt.AlignmentFlag.AlignVCenter, "✗ " + text)
            elif kind == "end":
                _k, r, text = op
                r = self._m(r)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(OK))
                p.drawRoundedRect(r, 20, 20)
                p.setPen(QColor("white"))
                p.setFont(bold)
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
            elif kind == "head":
                _k, r, text, colour = op
                r = self._m(r)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(colour))
                p.drawRoundedRect(r, 8, 8)
                p.setPen(QColor("white"))
                p.setFont(bold)
                p.drawText(r.adjusted(8, 4, -8, -4), Qt.AlignmentFlag.AlignCenter | WRAP, text)
            elif kind == "when":
                _k, r, text = op
                r = self._m(r)
                p.setPen(QColor(self.colour if not th.dark else QColor(self.colour).lighter(160).name()))
                p.setFont(bold)
                p.drawText(r.adjusted(4, 6, -6, -4), lead | WRAP | Qt.AlignmentFlag.AlignTop, text)
            elif kind == "cell":
                _k, r, text, colour = op
                r = self._m(r)
                p.setPen(QPen(_mix(th.surface, colour, 0.55), 1))
                p.setBrush(_mix(th.surface, colour, 0.15 if th.dark else 0.08))
                p.drawRoundedRect(r, 8, 8)
                p.setPen(QColor(th.ink))
                p.setFont(body)
                p.drawText(r.adjusted(10, 8, -10, -8), lead | WRAP | Qt.AlignmentFlag.AlignTop, text)
            elif kind == "link":
                a, b, style = self._p(op[1]), self._p(op[2]), op[3]
                pen = QPen(line_colour if style == "solid" else QColor(FAIL), 1.6,
                           Qt.PenStyle.SolidLine if style == "solid" else Qt.PenStyle.DashLine)
                p.setPen(pen)
                p.drawLine(a, b)
            elif kind == "node":
                _k, r, text, state = op
                r = self._m(r)
                if state == "ok":
                    p.setPen(QPen(_mix(th.surface, self.colour, 0.6), 1.2))
                    p.setBrush(_mix(th.surface, self.colour, 0.14 if th.dark else 0.08))
                    p.drawRoundedRect(r, r.height() / 2.4, r.height() / 2.4)
                    p.setPen(QColor(th.ink))
                    p.setFont(small)
                    p.drawText(r.adjusted(4, 4, -4, -4), Qt.AlignmentFlag.AlignCenter | WRAP, text)
                else:
                    colour = QColor(FAIL) if state == "gap" else QColor("#C98A12")
                    p.setPen(QPen(colour, 1.4, Qt.PenStyle.DashLine if state == "gap" else Qt.PenStyle.DotLine))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawRoundedRect(r, r.height() / 2.4, r.height() / 2.4)
                    p.setPen(colour)
                    p.setFont(bold)
                    p.drawText(r, Qt.AlignmentFlag.AlignCenter, "✗" if state == "gap" else "?")
        p.end()

    @staticmethod
    def _head(p: QPainter, a: QPointF, b: QPointF, colour: QColor) -> None:
        import math

        ang = math.atan2(b.y() - a.y(), b.x() - a.x())
        size = 7.0
        left = QPointF(b.x() - size * math.cos(ang - 0.45), b.y() - size * math.sin(ang - 0.45))
        right = QPointF(b.x() - size * math.cos(ang + 0.45), b.y() - size * math.sin(ang + 0.45))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(colour)
        p.drawPolygon(QPolygonF([b, left, right]))
        p.setBrush(Qt.BrushStyle.NoBrush)


class FigureView(QWidget):
    """A figure of an article (0.8.35, "How isnady weighs a hadith"): the SVG of tools/build_learn_figures.py — the
    same file isnady-rs and isnady.net draw — scaled to the page's width, light or dark with the theme, in the
    reader's language (English where it has none)."""

    MAX = 980

    def __init__(self, figure_id: str, lang: str, parent=None) -> None:
        super().__init__(parent)
        self.figure_id, self.lang = figure_id, lang
        self._dark: bool | None = None
        self._svg = None
        self._load()
        policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setToolTip(learn_history.figure_title(figure_id, lang))

    def _load(self) -> None:
        from PySide6.QtSvg import QSvgRenderer

        dark = theme.current().dark
        if dark == self._dark and self._svg is not None:
            return
        self._dark = dark
        path = learn_history.figure_path(self.figure_id, self.lang, dark)
        self._svg = QSvgRenderer(str(path)) if path is not None else QSvgRenderer()

    def _ratio(self) -> float:
        size = self._svg.defaultSize()
        return size.height() / size.width() if size.width() > 0 else 0.5

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return int(min(width, self.MAX) * self._ratio() + 0.5)

    def sizeHint(self) -> QSize:
        return QSize(760, int(760 * self._ratio()))

    def paintEvent(self, _event) -> None:
        self._load()
        if not self._svg.isValid():
            return
        w = min(self.width(), self.MAX)
        h = w * self._ratio()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self._svg.render(p, QRectF((self.width() - w) / 2, 0, w, h))
        p.end()

