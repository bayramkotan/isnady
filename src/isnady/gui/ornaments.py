"""The ornaments of an old hadith book, kept quiet (0.8.40; isnady-mobile 0.4.23).

Bayram, 2026-12-20: "Şimdi biz mobile için pofidik bir arayüz istiyoruz ama desktop çok keskin hatları var mesela,
desktopda da güzellikler yapmamız mümkün değil mi?" — the desktop stays academic, and warmer: a hadith's number in a
gilt eight-pointed star medallion, the Arabic text on a leaf of paper under a gilt rosette, the graders' verdict as a
seal (a ring inside its edge, a small star for its dot). Every colour comes from the theme: they hold in each of them.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QLabel, QSizePolicy, QWidget

from isnady.core.i18n import tr
from isnady.gui import theme


def mix(a: str, b: str, share: float) -> str:
    """Colour b laid over a at this share (0 … 1), as an #RRGGBB."""
    x, y = QColor(a), QColor(b)
    return QColor(round(x.red() + (y.red() - x.red()) * share), round(x.green() + (y.green() - x.green()) * share),
                  round(x.blue() + (y.blue() - x.blue()) * share)).name()


def star8(cx: float, cy: float, r: float) -> QPainterPath:
    """The eight-pointed star: two squares, one turned, as one outline."""
    def square(turn: float) -> QPolygonF:
        return QPolygonF([QPointF(cx + r * math.cos(turn + k * math.pi / 2), cy + r * math.sin(turn + k * math.pi / 2))
                          for k in range(4)])
    a, b = QPainterPath(), QPainterPath()
    a.addPolygon(square(math.pi / 4))
    a.closeSubpath()
    b.addPolygon(square(0))
    b.closeSubpath()
    return a.united(b)


def rosette(cx: float, cy: float, r: float) -> QPainterPath:
    """An eight-petalled rosette (the star with its points drawn in), for the head of the Arabic leaf."""
    p = QPainterPath()
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * 0.5
        a = -math.pi / 2 + k * math.pi / 8
        pts.append(QPointF(cx + rr * math.cos(a), cy + rr * math.sin(a)))
    p.addPolygon(QPolygonF(pts))
    p.closeSubpath()
    return p


class Medallion(QWidget):
    """A hadith's number in a gilt eight-pointed star; its book and number in the tooltip."""

    def __init__(self, number: str, parent=None) -> None:
        super().__init__(parent)
        self.number = str(number)
        self.setToolTip(tr("hadith {number}", number=self.number))
        self.setAccessibleName(tr("hadith {number}", number=self.number))
        n = len(self.number)
        side = 52 if n <= 3 else 58 if n == 4 else 64
        self.setFixedSize(side, side)

    def sizeHint(self) -> QSize:  # noqa: N802
        return self.size()

    def paintEvent(self, _event) -> None:  # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        c = w / 2
        p.setPen(QPen(QColor(t.gold), 1.4))
        p.setBrush(QColor(mix(t.surface, t.gold, 0.10)))
        p.drawPath(star8(c, c, c - 2))
        ring = QPen(QColor(mix(t.surface, t.gold, 0.55)), 1.0, Qt.PenStyle.DotLine)
        p.setPen(ring)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(c, c), c * 0.62, c * 0.62)
        n = len(self.number)
        font = theme.reading_font(12, bold=True)
        # the number fills the inner ring, whatever its length
        px = {1: 22, 2: 19, 3: 15, 4: 13}.get(n, 11)
        font.setPixelSize(px)
        p.setFont(font)
        p.setPen(QColor(t.lapis))
        p.drawText(QRectF(0, 0, w, w), Qt.AlignmentFlag.AlignCenter, self.number)
        p.end()


class Rosette(QWidget):
    """The small gilt rosette at the head of the Arabic leaf."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(22, 16)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(theme.current().gold))
        p.drawPath(rosette(self.width() / 2, self.height() / 2, 7))
        p.end()


class SealPill(QLabel):
    """A grade as a seal: its colour on a soft ground, a ring inside its edge, a small star for its dot."""

    def __init__(self, text: str, tint: str, big: bool = False, parent=None) -> None:
        super().__init__(text, parent)
        self.tint = tint
        self.big = big
        font = self.font()
        font.setWeight(QFont.Weight.Bold)
        font.setPixelSize(14 if big else 13)
        self.setFont(font)
        self.setStyleSheet(f"QLabel {{ color: {tint}; background: transparent; border: none; }}")
        self.setContentsMargins(30 if big else 28, 6 if big else 5, 15 if big else 14, 6 if big else 5)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(self.tint)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        radius = r.height() / 2
        ground = QColor(c)
        ground.setAlphaF(0.12)
        p.setBrush(ground)
        p.setPen(QPen(c, 1.5))
        p.drawRoundedRect(r, radius, radius)
        inner = QColor(c)
        inner.setAlphaF(0.45)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(inner, 1.0, Qt.PenStyle.DashLine))
        ri = r.adjusted(3, 3, -3, -3)
        p.drawRoundedRect(ri, ri.height() / 2, ri.height() / 2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c)
        s = 5.5 if self.big else 4.8
        p.drawPath(rosette(r.left() + (15 if self.big else 13), r.center().y(), s))
        p.end()
        super().paintEvent(event)
