"""isnady's share cards, drawn with QPainter (Bayram, 2026-12-12: "İsnady paylaş butonu olsun ama şirin birşey,
whatsapp sosyal medya da paylaşabilsin ama profesyonel bir şekilde … güzel desenli, manzaralı, çiçekli").

The same cards as isnady-mobile's and isnady-rs's ui/share.js, line for line: a hadith, its chain or an invitation to
isnady over a landscape or a pattern drawn here from a seed — nothing is downloaded and no picture is anyone else's.
The drawing is written against a small canvas of the browser's kind (``_Ctx``) so that it reads as share.js does and
the same seed gives the same picture. No living being is drawn on a background (the text is a hadith).
"""

from __future__ import annotations

import math
import re

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetricsF, QImage, QLinearGradient, QPainter, QPainterPath,
                           QPen, QRadialGradient, QTransform)

from isnady.core.i18n import N_

PI = math.pi

# every size a platform asks for: square (a WhatsApp picture, an Instagram post), portrait 4:5 (Instagram's tallest
# post, Facebook), story 9:16 (statuses and stories, TikTok, YouTube Shorts), wide 16:9 (X, YouTube, Telegram), link
# 1.91:1 (Facebook, LinkedIn, a link's preview) and pin 2:3 (Pinterest)
SIZES = {"square": (1080, 1080), "portrait": (1080, 1350), "story": (1080, 1920), "wide": (1600, 900),
         "link": (1200, 630), "pin": (1000, 1500)}
SIZE_NAMES = [("square", N_("Square"), "1:1", "WhatsApp, Instagram, Telegram"),
              ("portrait", N_("Portrait"), "4:5", "Instagram, Facebook"),
              ("story", N_("Story"), "9:16", "WhatsApp, Instagram, Facebook, TikTok, YouTube Shorts"),
              ("wide", N_("Wide"), "16:9", "X, YouTube, Telegram"),
              ("link", N_("Link"), "1.91:1", "Facebook, LinkedIn"),
              ("pin", N_("Pin"), "2:3", "Pinterest")]
GOLD = ["#F6DE95", "#D8B25B", "#A47B2A"]


# ---------------------------------------------------------------- a canvas of the browser's kind over QPainter
_COLORS: dict[str, QColor] = {}


def _color(c: str) -> QColor:
    q = _COLORS.get(c)
    if q is not None:
        return q
    s = c.strip()
    m = re.match(r"rgba?\(([^)]*)\)", s)
    if m:
        v = [float(x) for x in m.group(1).split(",")]
        q = QColor(int(round(v[0])), int(round(v[1])), int(round(v[2])))
        if len(v) > 3:
            q.setAlphaF(max(0.0, min(1.0, v[3])))
    else:
        q = QColor(s)
    _COLORS[c] = q
    return q


class _Grad:
    def __init__(self, g) -> None:
        self.g = g
        self.g.setSpread(QLinearGradient.Spread.PadSpread)

    def addColorStop(self, at: float, c: str) -> None:  # noqa: N802
        self.g.setColorAt(max(0.0, min(1.0, at)), _color(c))


class _Metrics:
    def __init__(self, width: float) -> None:
        self.width = width


def _blurred(img: QImage, radius: float) -> QImage:
    """A soft copy of img: made small and large again, twice (near enough to the canvas's gaussian)."""
    if radius < 1:
        return img
    w, h = img.width(), img.height()
    k = max(1.0, radius / 1.6)
    small = img.scaled(max(1, int(w / k)), max(1, int(h / k)), Qt.AspectRatioMode.IgnoreAspectRatio,
                       Qt.TransformationMode.SmoothTransformation)
    small = small.scaled(max(1, int(w / k / 2)), max(1, int(h / k / 2)), Qt.AspectRatioMode.IgnoreAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)
    mid = small.scaled(max(1, int(w / k)), max(1, int(h / k)), Qt.AspectRatioMode.IgnoreAspectRatio,
                       Qt.TransformationMode.SmoothTransformation)
    return mid.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)


_FONT_RE = re.compile(r"^\s*(italic\s+)?(\d+)\s+([\d.]+)px\s+(.+)$")
_FONTS: dict[str, QFont] = {}


def _font(spec: str) -> QFont:
    f = _FONTS.get(spec)
    if f is not None:
        return f
    m = _FONT_RE.match(spec)
    italic, weight, size, families = (bool(m.group(1)), int(m.group(2)), float(m.group(3)), m.group(4)) if m \
        else (False, 400, 10.0, "sans-serif")
    names = [x.strip().strip('"').strip("'") for x in families.split(",")]
    # isnady-saw is Amiri for ﷺ alone (a unicode-range face in the browser): Qt falls back glyph by glyph instead
    names = [x for x in names if x not in ("isnady-saw", "serif", "sans-serif", "system-ui")] + ["Amiri"]
    f = QFont()
    f.setFamilies(names)
    f.setPointSizeF(size * 0.75)      # the canvas's px on a 96-dpi image
    f.setWeight(QFont.Weight(weight))
    f.setItalic(italic)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    f.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    _FONTS[spec] = f
    return f


class Canvas:
    """A picture to draw on, as a browser's <canvas>."""

    def __init__(self, width: int, height: int) -> None:
        self.width, self.height = int(width), int(height)
        self.image = QImage(max(1, self.width), max(1, self.height), QImage.Format.Format_ARGB32_Premultiplied)
        self.image.setDotsPerMeterX(3780)
        self.image.setDotsPerMeterY(3780)
        self.image.fill(Qt.GlobalColor.transparent)
        self._ctx: _Ctx | None = None

    def getContext(self, _kind: str = "2d") -> _Ctx:  # noqa: N802
        if self._ctx is None:
            self._ctx = _Ctx(self)
        return self._ctx

    def done(self) -> QImage:
        """The picture, the painter put away (a canvas drawn onto another one is finished first)."""
        if self._ctx is not None:
            self._ctx.end()
            self._ctx = None
        return self.image


_STATE = ("fillStyle", "strokeStyle", "lineWidth", "lineCap", "lineJoin", "globalAlpha", "font", "textAlign",
          "textBaseline", "direction", "shadowColor", "shadowBlur", "shadowOffsetX", "shadowOffsetY", "filter",
          "globalCompositeOperation", "imageSmoothingQuality")
_CAPS = {"butt": Qt.PenCapStyle.FlatCap, "round": Qt.PenCapStyle.RoundCap, "square": Qt.PenCapStyle.SquareCap}
_JOINS = {"miter": Qt.PenJoinStyle.MiterJoin, "round": Qt.PenJoinStyle.RoundJoin, "bevel": Qt.PenJoinStyle.BevelJoin}


class _Ctx:
    def __init__(self, canvas: Canvas) -> None:
        self.canvas = canvas
        self.p = QPainter(canvas.image)
        self.p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
                              | QPainter.RenderHint.TextAntialiasing)
        self.path = QPainterPath()
        self.path.setFillRule(Qt.FillRule.WindingFill)
        self._open = False
        self.fillStyle: object = "#000000"
        self.strokeStyle: object = "#000000"
        self.lineWidth = 1.0
        self.lineCap = "butt"
        self.lineJoin = "miter"
        self.globalAlpha = 1.0
        self.font = "400 10px sans-serif"
        self.textAlign = "start"
        self.textBaseline = "alphabetic"
        self.direction = "ltr"
        self.shadowColor = "rgba(0,0,0,0)"
        self.shadowBlur = 0.0
        self.shadowOffsetX = 0.0
        self.shadowOffsetY = 0.0
        self.filter = "none"
        self.globalCompositeOperation = "source-over"
        self.imageSmoothingQuality = "high"
        self._stack: list[dict] = []

    def end(self) -> None:
        if self.p.isActive():
            self.p.end()

    # state
    def save(self) -> None:
        self._stack.append({k: getattr(self, k) for k in _STATE})
        self.p.save()

    def restore(self) -> None:
        if self._stack:
            for k, v in self._stack.pop().items():
                setattr(self, k, v)
            self.p.restore()

    def translate(self, x: float, y: float) -> None:
        self.p.translate(x, y)

    def rotate(self, a: float) -> None:
        self.p.rotate(math.degrees(a))

    # styles
    def createLinearGradient(self, x0, y0, x1, y1) -> _Grad:  # noqa: N802
        return _Grad(QLinearGradient(x0, y0, x1, y1))

    def createRadialGradient(self, x0, y0, r0, x1, y1, r1) -> _Grad:  # noqa: N802
        return _Grad(QRadialGradient(QPointF(x1, y1), r1, QPointF(x0, y0), r0))

    @staticmethod
    def _brush(style) -> QBrush:
        if isinstance(style, _Grad):
            return QBrush(style.g)
        return QBrush(_color(style))

    def _prepare(self) -> None:
        self.p.setOpacity(max(0.0, min(1.0, self.globalAlpha)))
        self.p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationOut
                                  if self.globalCompositeOperation == "destination-out"
                                  else QPainter.CompositionMode.CompositionMode_SourceOver)

    def _pen(self) -> QPen:
        pen = QPen(self._brush(self.strokeStyle), max(0.0001, self.lineWidth), Qt.PenStyle.SolidLine,
                   _CAPS.get(self.lineCap, Qt.PenCapStyle.FlatCap), _JOINS.get(self.lineJoin, Qt.PenJoinStyle.MiterJoin))
        pen.setMiterLimit(10)
        return pen

    # the path
    def beginPath(self) -> None:  # noqa: N802
        self.path = QPainterPath()
        self.path.setFillRule(Qt.FillRule.WindingFill)
        self._open = False

    def moveTo(self, x, y) -> None:  # noqa: N802
        self.path.moveTo(x, y)
        self._open = True

    def lineTo(self, x, y) -> None:  # noqa: N802
        if not self._open:
            self.moveTo(x, y)
        else:
            self.path.lineTo(x, y)

    def closePath(self) -> None:  # noqa: N802
        if self._open:
            self.path.closeSubpath()

    def quadraticCurveTo(self, cx, cy, x, y) -> None:  # noqa: N802
        if not self._open:
            self.moveTo(cx, cy)
        self.path.quadTo(cx, cy, x, y)

    def bezierCurveTo(self, c1x, c1y, c2x, c2y, x, y) -> None:  # noqa: N802
        if not self._open:
            self.moveTo(c1x, c1y)
        self.path.cubicTo(c1x, c1y, c2x, c2y, x, y)

    def arc(self, x, y, r, a0, a1, ccw: bool = False) -> None:
        tau = 2 * PI
        d = (a0 - a1) if ccw else (a1 - a0)
        d = tau if d >= tau else d % tau
        rect = QRectF(x - r, y - r, 2 * r, 2 * r)
        start, sweep = -math.degrees(a0), (math.degrees(d) if ccw else -math.degrees(d))
        if not self._open:
            self.path.arcMoveTo(rect, start)
            self._open = True
        self.path.arcTo(rect, start, sweep)

    def ellipse(self, x, y, rx, ry, rot, _a0=0.0, _a1=2 * PI) -> None:
        e = QPainterPath()
        e.addEllipse(QPointF(0, 0), rx, ry)
        self.path.addPath(QTransform().translate(x, y).rotateRadians(rot).map(e))
        self._open = False

    def roundRect(self, x, y, w, h, r) -> None:  # noqa: N802 — share.js's roundRect: a new path
        self.beginPath()
        r = max(0.0, min(r, w / 2, h / 2))
        self.path.addRoundedRect(QRectF(x, y, w, h), r, r)

    def clip(self) -> None:
        self.p.setClipPath(self.path, Qt.ClipOperation.IntersectClip)

    def _shadow(self, shape: QPainterPath) -> None:
        sc = _color(self.shadowColor)
        if self.shadowBlur <= 0 or sc.alpha() == 0:
            return
        img = QImage(self.canvas.image.size(), QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        q = QPainter(img)
        q.setRenderHint(QPainter.RenderHint.Antialiasing)
        q.setTransform(self.p.transform())
        q.fillPath(shape, QBrush(sc))
        q.end()
        self.p.save()
        self.p.resetTransform()
        self.p.drawImage(QPointF(self.shadowOffsetX, self.shadowOffsetY), _blurred(img, self.shadowBlur / 2))
        self.p.restore()

    # drawing
    def fill(self) -> None:
        self._prepare()
        self._shadow(self.path)
        self.p.fillPath(self.path, self._brush(self.fillStyle))

    def stroke(self) -> None:
        self._prepare()
        self.p.strokePath(self.path, self._pen())

    def fillRect(self, x, y, w, h) -> None:  # noqa: N802
        self._prepare()
        self.p.fillRect(QRectF(x, y, w, h), self._brush(self.fillStyle))

    def strokeRect(self, x, y, w, h) -> None:  # noqa: N802
        self._prepare()
        p = QPainterPath()
        p.addRect(QRectF(x, y, w, h))
        self.p.strokePath(p, self._pen())

    def drawImage(self, src: Canvas, x, y, w=None, h=None) -> None:  # noqa: N802
        self._prepare()
        img = src.done()
        m = re.match(r"blur\(([\d.]+)px\)", self.filter or "")
        if m:
            img = _blurred(img, float(m.group(1)))
        target = QRectF(x, y, w if w is not None else img.width(), h if h is not None else img.height())
        self.p.drawImage(target, img)

    # text
    def _metrics(self) -> QFontMetricsF:
        return QFontMetricsF(_font(self.font), self.canvas.image)

    def measureText(self, text: str) -> _Metrics:  # noqa: N802
        return _Metrics(self._metrics().horizontalAdvance(text))

    def fillText(self, text: str, x: float, y: float) -> None:  # noqa: N802
        if not text:
            return
        self._prepare()
        fm = self._metrics()
        w = fm.horizontalAdvance(text)
        align = self.textAlign
        if align == "start":
            align = "right" if self.direction == "rtl" else "left"
        elif align == "end":
            align = "left" if self.direction == "rtl" else "right"
        x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
        base = self.textBaseline
        y0 = y + (fm.ascent() - fm.descent()) / 2 if base == "middle" else y + fm.ascent() if base in ("top", "hanging") \
            else y - fm.descent() if base in ("bottom", "ideographic") else y
        self.p.setFont(_font(self.font))
        self.p.setLayoutDirection(Qt.LayoutDirection.RightToLeft if self.direction == "rtl"
                                  else Qt.LayoutDirection.LeftToRight)
        self.p.setPen(QPen(self._brush(self.fillStyle), 0))
        self.p.drawText(QPointF(x0, y0), text)


# ---------------------------------------------------------------- small helpers (share.js, the same names)
def _imul(a: int, b: int) -> int:
    return (a * b) & 0xFFFFFFFF


def rng(seed: int):
    a = [seed & 0xFFFFFFFF]

    def r() -> float:
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = a[0]
        t = _imul(t ^ (t >> 15), t | 1)
        t ^= (t + _imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


def _jsround(v: float) -> int:
    return math.floor(v + 0.5)


def _hex(c: str) -> list[int]:
    v = int(c[1:], 16)
    return [(v >> 16) & 255, (v >> 8) & 255, v & 255]


def mix(a: str, b: str, k: float) -> str:
    x, y = _hex(a), _hex(b)
    return "rgb(" + ",".join(str(_jsround(v + (y[i] - v) * k)) for i, v in enumerate(x)) + ")"


def rgba(c: str, al: float) -> str:
    x = _hex(c)
    return f"rgba({x[0]},{x[1]},{x[2]},{al})"


def vgrad(ctx, y0, y1, stops):
    g = ctx.createLinearGradient(0, y0, 0, y1)
    for o, c in stops:
        g.addColorStop(o, c)
    return g


def fill_all(ctx, W, H, style) -> None:
    ctx.fillStyle = style
    ctx.fillRect(0, 0, W, H)


def layer(W, H) -> Canvas:
    return Canvas(math.ceil(W), math.ceil(H))


def round_rect(ctx, x, y, w, h, r) -> None:
    ctx.roundRect(x, y, w, h, r)


def gold_fill(ctx, y0, y1):
    return vgrad(ctx, y0, y1, [[0, GOLD[0]], [0.5, GOLD[1]], [1, GOLD[2]]])


def star_path(ctx, x, y, n, r1, r2, rot) -> None:
    ctx.beginPath()
    for i in range(n * 2):
        r = r2 if i % 2 else r1
        a = rot + (i * PI) / n
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        if i:
            ctx.lineTo(px, py)
        else:
            ctx.moveTo(px, py)
    ctx.closePath()


def ridge(W, y0, amp, R, rough=None):
    waves = []
    for i in range(4):
        f = (0.6 + R() * 1.4) * (i + 1)
        p = R() * 6.28
        waves.append((f, p, amp / (i * 1.3 + 1)))
    pts = []
    n = 90
    for i in range(n + 1):
        x = (W * i) / n
        y = y0
        for f, p, a in waves:
            y -= a * math.sin((x / W) * f * PI + p)
        y += (R() - 0.5) * amp * (rough or 0.12)
        pts.append([x, y])
    return pts


def fill_ridge(ctx, pts, H, style) -> None:
    ctx.beginPath()
    ctx.moveTo(pts[0][0], H)
    for x, y in pts:
        ctx.lineTo(x, y)
    ctx.lineTo(pts[-1][0], H)
    ctx.closePath()
    ctx.fillStyle = style
    ctx.fill()


def stars(ctx, W, H, R, count, max_y) -> None:
    for _ in range(count):
        x = R() * W
        y = math.pow(R(), 1.4) * max_y
        r = 0.6 + R() * 1.4 if R() < 0.92 else 1.8 + R() * 1.6
        ctx.fillStyle = f"rgba(255,248,230,{0.35 + R() * 0.6})"
        ctx.beginPath()
        ctx.arc(x, y, r * (W / 1080), 0, 6.283)
        ctx.fill()
        if r > 2:
            g = ctx.createRadialGradient(x, y, 0, x, y, r * 6 * (W / 1080))
            g.addColorStop(0, "rgba(255,240,210,0.35)")
            g.addColorStop(1, "rgba(255,240,210,0)")
            ctx.fillStyle = g
            ctx.fillRect(x - 40, y - 40, 80, 80)


def crescent(ctx, x, y, r) -> None:
    g = ctx.createRadialGradient(x, y, r * 0.5, x, y, r * 4)
    g.addColorStop(0, "rgba(255,236,190,0.28)")
    g.addColorStop(1, "rgba(255,236,190,0)")
    ctx.fillStyle = g
    ctx.beginPath()
    ctx.arc(x, y, r * 4, 0, 6.283)
    ctx.fill()
    L = layer(math.ceil(r * 3), math.ceil(r * 3))
    c = L.getContext("2d")
    c.fillStyle = "#F7E7C1"
    c.beginPath()
    c.arc(r * 1.5, r * 1.5, r, 0, 6.283)
    c.fill()
    c.globalCompositeOperation = "destination-out"
    c.beginPath()
    c.arc(r * 1.5 + r * 0.42, r * 1.5 - r * 0.22, r * 0.86, 0, 6.283)
    c.fill()
    ctx.drawImage(L, x - r * 1.5, y - r * 1.5)


def glow(ctx, x, y, r, color, al) -> None:
    g = ctx.createRadialGradient(x, y, 0, x, y, r)
    g.addColorStop(0, rgba(color, al))
    g.addColorStop(1, rgba(color, 0))
    ctx.fillStyle = g
    ctx.beginPath()
    ctx.arc(x, y, r, 0, 6.283)
    ctx.fill()


def mist(ctx, W, y, h, color, al) -> None:
    ctx.fillStyle = vgrad(ctx, y - h, y + h, [[0, rgba(color, 0)], [0.5, rgba(color, al)], [1, rgba(color, 0)]])
    ctx.fillRect(0, y - h, W, h * 2)


def cloud(ctx, x, y, w, R, al) -> None:
    for _ in range(14):
        cx = x + (R() - 0.5) * w
        cy = y + (R() - 0.5) * w * 0.18
        r = w * (0.12 + R() * 0.16)
        glow(ctx, cx, cy, r, "#FFFFFF", al)


# ---------------------------------------------------------------- landscapes
def dawn(ctx, W, H, R) -> None:
    hz = H * 0.62
    fill_all(ctx, W, H, vgrad(ctx, 0, hz, [[0, "#2C3866"], [0.35, "#7B6497"], [0.72, "#EE9C7E"], [1, "#FBD7A2"]]))
    stars(ctx, W, H, R, 60, hz * 0.3)
    sx, sy, sr = W * 0.66, hz - H * 0.02, min(W, H) * 0.075
    glow(ctx, sx, sy, sr * 7, "#FFD9A0", 0.55)
    glow(ctx, sx, sy, sr * 2.2, "#FFF1C9", 0.8)
    ctx.fillStyle = "#FFF4D8"
    ctx.beginPath()
    ctx.arc(sx, sy, sr, 0, 6.283)
    ctx.fill()
    cloud(ctx, W * 0.25, hz * 0.42, W * 0.5, R, 0.1)
    for i, c in enumerate(["#C996A6", "#9C7598", "#6E5684", "#4A3B66", "#2B2343"]):
        y = hz + (H - hz) * (i * 0.17) - H * 0.03
        fill_ridge(ctx, ridge(W, y, H * (0.09 - i * 0.008), R, 0.2), H, c)
        if i < 3:
            mist(ctx, W, y + H * 0.03, H * 0.035, "#F6D2B8", 0.32 - i * 0.07)


def dunes(ctx, W, H, R) -> None:
    hz = H * 0.6
    fill_all(ctx, W, H, vgrad(ctx, 0, hz, [[0, "#3C2F5C"], [0.4, "#A1577A"], [0.75, "#F08A5D"], [1, "#FFD08A"]]))
    sx, sy, sr = W * 0.3, hz - H * 0.01, min(W, H) * 0.11
    glow(ctx, sx, sy, sr * 5, "#FFC37A", 0.6)
    ctx.fillStyle = "#FFE6B0"
    ctx.beginPath()
    ctx.arc(sx, sy, sr, PI, 0)
    ctx.fill()
    lit = ["#E9A869", "#D98F57", "#BE7247", "#93533A", "#6A3B2E"]
    shade = ["#C27F56", "#A9653F", "#8A4E35", "#653828", "#43251E"]
    for i, c in enumerate(lit):
        y = hz + (H - hz) * (i * 0.2) - H * 0.005
        pts = ridge(W, y, H * (0.035 + i * 0.012), R, 0.02)
        g = ctx.createLinearGradient(0, y - H * 0.06, W, y + H * 0.08)
        g.addColorStop(0, c)
        g.addColorStop(1, shade[i])
        fill_ridge(ctx, pts, H, g)
        # the wind's line along the crest
        ctx.strokeStyle = "rgba(255,226,170,0.35)"
        ctx.lineWidth = 1.5 * (W / 1080)
        ctx.beginPath()
        for k, (x, yy) in enumerate(pts):
            if k:
                ctx.lineTo(x, yy)
            else:
                ctx.moveTo(x, yy)
        ctx.stroke()


def sea(ctx, W, H, R) -> None:
    hz = H * 0.58
    fill_all(ctx, W, H, vgrad(ctx, 0, hz, [[0, "#8FB3D6"], [0.55, "#E9C9C8"], [1, "#FCE3BC"]]))
    cloud(ctx, W * 0.3, hz * 0.3, W * 0.6, R, 0.16)
    cloud(ctx, W * 0.75, hz * 0.55, W * 0.4, R, 0.12)
    sx, sr = W * 0.5, min(W, H) * 0.07
    glow(ctx, sx, hz, sr * 6, "#FFDCA8", 0.6)
    ctx.fillStyle = "#FFF0CC"
    ctx.beginPath()
    ctx.arc(sx, hz, sr, PI, 0)
    ctx.fill()
    # a headland on the left
    land = [[x, min(hz, y - (1 - x / (W * 0.42)) * H * 0.05)] for x, y in ridge(W * 0.42, hz, H * 0.03, R, 0.1)]
    land.append([W * 0.46, hz])
    fill_ridge(ctx, land, hz + 1, "#6F7E9A")
    ctx.fillStyle = vgrad(ctx, hz, H, [[0, "#8DA5C2"], [0.35, "#5D7C9F"], [1, "#253F5E"]])
    ctx.fillRect(0, hz, W, H - hz)
    # the sun's road on the water
    for _ in range(260):
        t = R()
        y = hz + math.pow(t, 1.6) * (H - hz)
        spread = sr * (0.6 + t * 3.2)
        x = sx + (R() - 0.5) * spread * 2
        w = (8 + R() * 30) * (0.4 + t) * (W / 1080)
        ctx.fillStyle = f"rgba(255,226,170,{(1 - t) * 0.7 * R() + 0.1})"
        ctx.fillRect(x - w / 2, y, w, 1.6 * (W / 1080) * (1 + t))
    for _ in range(160):
        t = R()
        y = hz + math.pow(t, 1.4) * (H - hz)
        x = R() * W
        w = (20 + R() * 60) * (0.3 + t) * (W / 1080)
        ctx.fillStyle = f"rgba(255,255,255,{0.05 + R() * 0.1})"
        ctx.fillRect(x, y, w, 1.2 * (W / 1080))


def mosque(ctx, x, base, s, R) -> None:
    """Domes and minarets on the skyline, drawn from simple shapes."""
    def dome(cx, w, h) -> None:
        ctx.beginPath()
        ctx.moveTo(cx - w / 2, base - h * 0.35)
        ctx.bezierCurveTo(cx - w / 2, base - h * 1.05, cx + w / 2, base - h * 1.05, cx + w / 2, base - h * 0.35)
        ctx.closePath()
        ctx.fill()
        ctx.fillRect(cx - w * 0.04, base - h * 1.15, w * 0.08, h * 0.22)
        ctx.fillRect(cx - w / 2 - w * 0.02, base - h * 0.36, w * 1.04, h * 0.36)

    def minaret(mx, h, w) -> None:
        ctx.fillRect(mx - w / 2, base - h, w, h)
        ctx.fillRect(mx - w * 0.9, base - h * 0.72, w * 1.8, w * 0.35)
        ctx.fillRect(mx - w * 0.9, base - h * 0.88, w * 1.8, w * 0.3)
        ctx.beginPath()
        ctx.moveTo(mx - w * 0.62, base - h)
        ctx.lineTo(mx, base - h - w * 4.2)
        ctx.lineTo(mx + w * 0.62, base - h)
        ctx.closePath()
        ctx.fill()
    ctx.fillRect(x - s * 0.95, base - s * 0.28, s * 1.9, s * 0.28)
    dome(x, s * 0.95, s * 0.75)
    dome(x - s * 0.62, s * 0.5, s * 0.42)
    dome(x + s * 0.62, s * 0.5, s * 0.42)
    dome(x - s * 0.92, s * 0.26, s * 0.3)
    dome(x + s * 0.92, s * 0.26, s * 0.3)
    mw = s * 0.055
    n = 2 if R() < 0.5 else 4
    minaret(x - s * 1.12, s * 1.35, mw)
    minaret(x + s * 1.12, s * 1.35, mw)
    if n == 4:
        minaret(x - s * 1.4, s * 1.05, mw * 0.9)
        minaret(x + s * 1.4, s * 1.05, mw * 0.9)


def night_city(ctx, W, H, R) -> None:
    hz = H * (0.86 if H > W * 1.3 else 0.7)
    fill_all(ctx, W, H, vgrad(ctx, 0, hz, [[0, "#070F26"], [0.5, "#16295A"], [0.85, "#3B4E86"], [1, "#6C6E9C"]]))
    stars(ctx, W, H, R, 340, hz * 0.85)
    crescent(ctx, W * 0.78, min(H * 0.13, W * 0.1), min(W, H) * 0.045)
    ink = "#0A1328"
    ctx.fillStyle = "#121F40"
    far = ridge(W, hz - H * 0.01, H * 0.012, R, 0.4)
    fill_ridge(ctx, far, hz + 2, "#1A2A52")
    ctx.fillStyle = "#13203F"
    s = min(W, H) * 0.09
    mosque(ctx, W * 0.18, hz, s * 0.7, R)
    mosque(ctx, W * 0.8, hz, s * 0.6, R)
    ctx.fillStyle = ink
    mosque(ctx, W * 0.5, hz, s * 1.15, R)
    # houses along the shore and their windows
    x = 0.0
    while x < W:
        w = (18 + R() * 40) * (W / 1080)
        h = (10 + R() * 34) * (H / 1920) * 1.6
        ctx.fillStyle = ink
        ctx.fillRect(x, hz - h, w + 1, h + 1)
        if R() < 0.55:
            ctx.fillStyle = f"rgba(255,205,130,{0.5 + R() * 0.4})"
            ctx.fillRect(x + w * 0.3, hz - h * 0.6, 2.5 * (W / 1080), 3 * (W / 1080))
        x += w
    ctx.fillStyle = vgrad(ctx, hz, H, [[0, "#1A2850"], [1, "#050A18"]])
    ctx.fillRect(0, hz, W, H - hz)
    for _ in range(220):
        t = R()
        y = hz + math.pow(t, 1.3) * (H - hz)
        x = R() * W
        w = (10 + R() * 50) * (0.3 + t) * (W / 1080)
        ctx.fillStyle = f"rgba(255,214,150,{(0.05 + R() * 0.25) * (1 - t)})"
        ctx.fillRect(x, y, w, 1.4 * (W / 1080))


def tulip_shape(ctx, x, y, s, color, R) -> None:
    ctx.strokeStyle = "#4E7A3A"
    ctx.lineWidth = max(1, s * 0.09)
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.lineTo(x + (R() - 0.5) * s * 0.3, y + s * 1.6)
    ctx.stroke()
    ctx.fillStyle = "#5E8C45"
    ctx.beginPath()
    ctx.ellipse(x - s * 0.25, y + s * 1.1, s * 0.14, s * 0.5, -0.4, 0, 6.283)
    ctx.fill()
    ctx.fillStyle = color
    ctx.beginPath()
    ctx.moveTo(x - s * 0.42, y - s * 0.55)
    ctx.quadraticCurveTo(x - s * 0.5, y + s * 0.2, x, y + s * 0.18)
    ctx.quadraticCurveTo(x + s * 0.5, y + s * 0.2, x + s * 0.42, y - s * 0.55)
    ctx.lineTo(x + s * 0.2, y - s * 0.3)
    ctx.lineTo(x, y - s * 0.62)
    ctx.lineTo(x - s * 0.2, y - s * 0.3)
    ctx.closePath()
    ctx.fill()
    ctx.fillStyle = "rgba(255,255,255,0.18)"
    ctx.beginPath()
    ctx.ellipse(x - s * 0.16, y - s * 0.12, s * 0.07, s * 0.22, 0.2, 0, 6.283)
    ctx.fill()


def tulips(ctx, W, H, R) -> None:
    hz = H * 0.5
    fill_all(ctx, W, H, vgrad(ctx, 0, hz, [[0, "#9CC3E4"], [0.7, "#DDEBF2"], [1, "#F6F2E4"]]))
    cloud(ctx, W * 0.28, hz * 0.3, W * 0.5, R, 0.32)
    cloud(ctx, W * 0.78, hz * 0.18, W * 0.38, R, 0.28)
    fill_ridge(ctx, ridge(W, hz, H * 0.03, R, 0.1), H, "#A9C79A")
    fill_ridge(ctx, ridge(W, hz + H * 0.025, H * 0.02, R, 0.1), H, "#86B27A")
    fy = hz + H * 0.05
    ctx.fillStyle = vgrad(ctx, fy, H, [[0, "#7FA86B"], [1, "#4F7A3E"]])
    ctx.fillRect(0, fy, W, H - fy)
    bands = ["#D9314A", "#F2A1B6", "#F4C430", "#E8603C", "#B84A9C", "#C9A6E0"]
    rows = []
    t = 0.0
    while t < 1.02:
        rows.append(t)
        t += 0.012 + t * 0.05
    for t in rows:
        y = fy + t * (H - fy)
        s = (4 + t * 34) * (W / 1080)
        band = bands[math.floor((t * 7 + 0.2) % len(bands))]
        x = -s
        while x < W + s:
            tulip_shape(ctx, x + (R() - 0.5) * s * 0.4, y + (R() - 0.5) * s * 0.3, s,
                        mix(band, "#FFFFFF", 0.3) if R() < 0.06 else band, R)
            x += s * (0.95 + R() * 0.3)
    mist(ctx, W, fy, H * 0.02, "#FFFFFF", 0.35)


def blossom_flower(ctx, x, y, r, R) -> None:
    petal = "#FFFFFF" if R() < 0.3 else "#FBD3DC" if R() < 0.6 else "#F5AFC0"
    rot = R() * 6.283
    for i in range(5):
        a = rot + (i * 6.283) / 5
        ctx.fillStyle = petal
        ctx.beginPath()
        ctx.ellipse(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.55, r * 0.42, a, 0, 6.283)
        ctx.fill()
    ctx.fillStyle = "#D9506E"
    ctx.beginPath()
    ctx.arc(x, y, r * 0.22, 0, 6.283)
    ctx.fill()
    ctx.fillStyle = "#F2C25B"
    for i in range(6):
        a = (i * 6.283) / 6 + rot
        ctx.beginPath()
        ctx.arc(x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3, r * 0.06, 0, 6.283)
        ctx.fill()


def blossom(ctx, W, H, R) -> None:
    fill_all(ctx, W, H, vgrad(ctx, 0, H, [[0, "#F5E9EC"], [0.6, "#EFE4E8"], [1, "#DCE8E4"]]))
    glow(ctx, W * 0.8, H * 0.15, max(W, H) * 0.5, "#FFFFFF", 0.6)
    flowers = []

    def branch(x, y, length, ang, w, depth) -> None:
        segs = 6
        px, py, a = x, y, ang
        for i in range(segs):
            a += (R() - 0.5) * 0.35
            nx, ny = px + math.cos(a) * (length / segs), py + math.sin(a) * (length / segs)
            ctx.strokeStyle = "#4A3832"
            ctx.lineCap = "round"
            ctx.lineWidth = max(1.2, w * (1 - i / (segs * 1.4)))
            ctx.beginPath()
            ctx.moveTo(px, py)
            ctx.lineTo(nx, ny)
            ctx.stroke()
            px, py = nx, ny
            if depth > 0 and R() < 0.5:
                branch(px, py, length * 0.55, a + (-1 if R() < 0.5 else 1) * (0.5 + R() * 0.5), w * 0.55, depth - 1)
            if depth < 2 or R() < 0.4:
                flowers.append([px + (R() - 0.5) * 30, py + (R() - 0.5) * 30])
    u = min(W, H)
    branch(-u * 0.05, H * 0.08, u * 0.95, 0.25, u * 0.028, 3)
    branch(W + u * 0.05, H * 0.92, u * 0.85, PI + 0.35, u * 0.024, 3)
    for x, y in flowers:
        for _ in range(2):
            blossom_flower(ctx, x + (R() - 0.5) * u * 0.06, y + (R() - 0.5) * u * 0.06, u * (0.016 + R() * 0.014), R)
    for _ in range(40):
        ctx.fillStyle = "rgba(245,175,192,0.7)" if R() < 0.5 else "rgba(255,255,255,0.85)"
        ctx.beginPath()
        ctx.ellipse(R() * W, R() * H, u * 0.008, u * 0.005, R() * 6.283, 0, 6.283)
        ctx.fill()


def pine(ctx, x, base, h, color) -> None:
    ctx.fillStyle = color
    for i in range(4):
        y, w = base - h * (0.25 + i * 0.22), h * (0.34 - i * 0.07)
        ctx.beginPath()
        ctx.moveTo(x - w, y + h * 0.18)
        ctx.lineTo(x, y - h * 0.22)
        ctx.lineTo(x + w, y + h * 0.18)
        ctx.closePath()
        ctx.fill()
    ctx.fillRect(x - h * 0.025, base - h * 0.25, h * 0.05, h * 0.25)


def valley(ctx, W, H, R) -> None:
    hz = H * 0.45
    fill_all(ctx, W, H, vgrad(ctx, 0, H, [[0, "#CFE2E3"], [0.45, "#F3EDDC"], [1, "#E8EDE0"]]))
    glow(ctx, W * 0.5, hz * 0.85, max(W, H) * 0.35, "#FFF6DC", 0.75)
    for i, c in enumerate(["#B5C9C2", "#94B1A6", "#6F9584", "#4D7564", "#2F5546"]):
        y = hz + (H - hz) * i * 0.2
        pts = ridge(W, y, H * (0.05 - i * 0.004), R, 0.2)
        fill_ridge(ctx, pts, H, c)
        if i >= 2:
            h = (14 + i * 14) * (H / 1080)
            k = 0
            while k < len(pts):
                if R() < 0.55:
                    pine(ctx, pts[k][0] + (R() - 0.5) * 10, pts[k][1] + h * 0.15, h * (0.7 + R() * 0.6), c)
                k += 1 + math.floor(R() * 2)
        mist(ctx, W, y + H * 0.04, H * 0.04, "#FFFFFF", 0.45 - i * 0.06)


# ---------------------------------------------------------------- patterns
def lattice(W, H, s, draw) -> None:
    y = -s
    while y < H + s:
        x = -s
        while x < W + s:
            draw(x, y)
            x += s
        y += s


def girih(ctx, W, H, _R=None) -> None:
    u = min(W, H)
    g = ctx.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H / 2, max(W, H) * 0.75)
    g.addColorStop(0, "#15604F")
    g.addColorStop(0.6, "#0B3D35")
    g.addColorStop(1, "#062520")
    fill_all(ctx, W, H, g)
    s = u / 6.5
    ctx.lineJoin = "miter"

    def one(x, y) -> None:
        cx, cy = x + s / 2, y + s / 2
        star_path(ctx, cx, cy, 8, s * 0.5, s * 0.33, PI / 8)
        ctx.fillStyle = "rgba(216,178,91,0.06)"
        ctx.fill()
        ctx.strokeStyle = "rgba(216,178,91,0.55)"
        ctx.lineWidth = s * 0.03
        ctx.stroke()
        ctx.strokeStyle = "#0B3D35"
        ctx.lineWidth = s * 0.01
        ctx.stroke()
        ctx.beginPath()
        ctx.arc(cx, cy, s * 0.12, 0, 6.283)
        ctx.strokeStyle = "rgba(216,178,91,0.4)"
        ctx.lineWidth = s * 0.012
        ctx.stroke()
    lattice(W, H, s, one)


def zellige(ctx, W, H, _R=None) -> None:
    fill_all(ctx, W, H, "#F3EEE1")
    u = min(W, H)
    s = u / 5.5
    fills = ["#1F5C8C", "#1E7A6B"]

    def one(x, y) -> None:
        i = _jsround(x / s + y / s) & 1
        star_path(ctx, x + s / 2, y + s / 2, 8, s * 0.47, s * 0.34, PI / 8)
        ctx.fillStyle = fills[i]
        ctx.fill()
        ctx.strokeStyle = "#FFFFFF"
        ctx.lineWidth = s * 0.035
        ctx.stroke()
        star_path(ctx, x + s / 2, y + s / 2, 8, s * 0.2, s * 0.13, PI / 8)
        ctx.fillStyle = "#E9C46A"
        ctx.fill()
        # the cross between four stars
        star_path(ctx, x, y, 4, s * 0.2, s * 0.1, PI / 4)
        ctx.fillStyle = "#C8553D"
        ctx.fill()
        ctx.strokeStyle = "#FFFFFF"
        ctx.lineWidth = s * 0.025
        ctx.stroke()
    lattice(W, H, s, one)


def rosette(ctx, W, H, _R=None) -> None:
    fill_all(ctx, W, H, vgrad(ctx, 0, H, [[0, "#F6F1E6"], [1, "#ECE3D0"]]))
    u = min(W, H)
    r = u / 9
    dx, dy = r, r * math.sqrt(3)
    ctx.strokeStyle = "rgba(164,123,42,0.55)"
    ctx.lineWidth = u * 0.0022

    def grid(each) -> None:
        row = -2
        while row * dy / 2 < H + r * 2:
            col = -2
            while col * dx < W + r * 2:
                each(col * dx + (dx / 2 if row & 1 else 0), (row * dy) / 2)
                col += 1
            row += 1

    def ring(x, y) -> None:
        ctx.beginPath()
        ctx.arc(x, y, r, 0, 6.283)
        ctx.stroke()

    def dot(x, y) -> None:
        ctx.beginPath()
        ctx.arc(x, y, u * 0.004, 0, 6.283)
        ctx.fill()
    grid(ring)
    ctx.fillStyle = "rgba(164,123,42,0.5)"
    grid(dot)


def iznik_tulip(ctx, x, y, s, rot) -> None:
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.fillStyle = "#2E8B57"
    ctx.beginPath()
    ctx.moveTo(0, s * 0.2)
    ctx.quadraticCurveTo(-s * 0.5, s * 0.1, -s * 0.55, -s * 0.25)
    ctx.quadraticCurveTo(-s * 0.2, -s * 0.05, 0, s * 0.2)
    ctx.moveTo(0, s * 0.2)
    ctx.quadraticCurveTo(s * 0.5, s * 0.1, s * 0.55, -s * 0.25)
    ctx.quadraticCurveTo(s * 0.2, -s * 0.05, 0, s * 0.2)
    ctx.fill()
    ctx.fillStyle = "#C8372D"
    ctx.beginPath()
    ctx.moveTo(-s * 0.22, -s * 0.05)
    ctx.quadraticCurveTo(-s * 0.3, -s * 0.5, -s * 0.12, -s * 0.78)
    ctx.lineTo(-s * 0.06, -s * 0.5)
    ctx.lineTo(0, -s * 0.85)
    ctx.lineTo(s * 0.06, -s * 0.5)
    ctx.lineTo(s * 0.12, -s * 0.78)
    ctx.quadraticCurveTo(s * 0.3, -s * 0.5, s * 0.22, -s * 0.05)
    ctx.closePath()
    ctx.fill()
    ctx.strokeStyle = "#1D3E8A"
    ctx.lineWidth = s * 0.03
    ctx.stroke()
    ctx.restore()


def iznik(ctx, W, H, _R=None) -> None:
    fill_all(ctx, W, H, "#FBF9F3")
    u = min(W, H)
    s = u / 3.2

    def one(x, y) -> None:
        cx, cy = x + s / 2, y + s / 2
        ctx.strokeStyle = "rgba(42,140,150,0.55)"
        ctx.lineWidth = s * 0.012
        ctx.strokeRect(x, y, s, s)
        # the rosette: eight lobes of cobalt, a coral heart
        for i in range(8):
            a = (i * PI) / 4
            ctx.fillStyle = "#1D3E8A"
            ctx.beginPath()
            ctx.ellipse(cx + math.cos(a) * s * 0.1, cy + math.sin(a) * s * 0.1, s * 0.085, s * 0.045, a, 0, 6.283)
            ctx.fill()
        ctx.fillStyle = "#C8372D"
        ctx.beginPath()
        ctx.arc(cx, cy, s * 0.055, 0, 6.283)
        ctx.fill()
        ctx.fillStyle = "#FBF9F3"
        ctx.beginPath()
        ctx.arc(cx, cy, s * 0.02, 0, 6.283)
        ctx.fill()
        for i in range(4):
            a = PI / 4 + (i * PI) / 2
            iznik_tulip(ctx, cx + math.cos(a) * s * 0.33, cy + math.sin(a) * s * 0.33, s * 0.24, a + PI / 2)
        for i in range(4):
            a = (i * PI) / 2
            ctx.fillStyle = "#2A8C96"
            star_path(ctx, cx + math.cos(a) * s * 0.36, cy + math.sin(a) * s * 0.36, 4, s * 0.05, s * 0.02, a)
            ctx.fill()
    lattice(W, H, s, one)


def plain(ctx, W, H, _R=None) -> None:
    fill_all(ctx, W, H, vgrad(ctx, 0, H, [[0, "#F5F3EC"], [1, "#E9E6DA"]]))
    u = min(W, H)
    m = u * 0.035
    ctx.strokeStyle = gold_fill(ctx, 0, H)
    ctx.lineWidth = u * 0.006
    ctx.strokeRect(m, m, W - 2 * m, H - 2 * m)
    ctx.lineWidth = u * 0.002
    ctx.strokeRect(m + u * 0.012, m + u * 0.012, W - 2 * m - u * 0.024, H - 2 * m - u * 0.024)
    for x, y in [[m, m], [W - m, m], [m, H - m], [W - m, H - m]]:
        star_path(ctx, x, y, 8, u * 0.022, u * 0.011, PI / 8)
        ctx.fillStyle = gold_fill(ctx, y - u * 0.03, y + u * 0.03)
        ctx.fill()


def emerald(ctx, W, H, _R=None) -> None:
    g = ctx.createRadialGradient(W * 0.5, H * 0.3, 0, W * 0.5, H * 0.5, max(W, H) * 0.8)
    g.addColorStop(0, "#1A6B5A")
    g.addColorStop(0.55, "#0B3D35")
    g.addColorStop(1, "#04201B")
    fill_all(ctx, W, H, g)
    u = min(W, H)
    s = u / 10

    def one(x, y) -> None:
        ctx.strokeStyle = "rgba(216,178,91,0.12)"
        ctx.lineWidth = u * 0.0015
        ctx.strokeRect(x + s * 0.27, y + s * 0.27, s * 0.46, s * 0.46)
        ctx.beginPath()
        ctx.moveTo(x + s / 2, y + s * 0.17)
        ctx.lineTo(x + s * 0.83, y + s / 2)
        ctx.lineTo(x + s / 2, y + s * 0.83)
        ctx.lineTo(x + s * 0.17, y + s / 2)
        ctx.closePath()
        ctx.stroke()
    lattice(W, H, s, one)
    m = u * 0.035
    ctx.strokeStyle = rgba("#D8B25B", 0.7)
    ctx.lineWidth = u * 0.003
    ctx.strokeRect(m, m, W - 2 * m, H - 2 * m)


# id, its words (an English key the window translates), how it is drawn, light or dark under the text
BACKGROUNDS = [
    {"id": "dawn", "name": N_("Dawn over the mountains"), "kind": "scene", "paint": dawn, "panel": "light"},
    {"id": "city", "name": N_("A night of domes"), "kind": "scene", "paint": night_city, "panel": "dark"},
    {"id": "sea", "name": N_("Evening by the sea"), "kind": "scene", "paint": sea, "panel": "light"},
    {"id": "tulips", "name": N_("Tulip field"), "kind": "scene", "paint": tulips, "panel": "light"},
    {"id": "blossom", "name": N_("Spring blossom"), "kind": "scene", "paint": blossom, "panel": "light"},
    {"id": "dunes", "name": N_("Desert at sunset"), "kind": "scene", "paint": dunes, "panel": "dark"},
    {"id": "valley", "name": N_("Misty valley"), "kind": "scene", "paint": valley, "panel": "light"},
    {"id": "girih", "name": N_("Girih"), "kind": "pattern", "paint": girih, "panel": "light"},
    {"id": "iznik", "name": N_("Iznik tile"), "kind": "pattern", "paint": iznik, "panel": "light"},
    {"id": "zellige", "name": N_("Zellige"), "kind": "pattern", "paint": zellige, "panel": "light"},
    {"id": "rosette", "name": N_("Rosettes"), "kind": "pattern", "paint": rosette, "panel": "light"},
    {"id": "emerald", "name": N_("Emerald"), "kind": "pattern", "paint": emerald, "panel": "dark"},
    {"id": "plain", "name": N_("Plain"), "kind": "pattern", "paint": plain, "panel": "none"},
]


def by_id(bid: str) -> dict:
    return next((b for b in BACKGROUNDS if b["id"] == bid), BACKGROUNDS[0])


INKS = {
    "light": {"panel": "rgba(255,253,248,0.9)", "solid": "rgba(255,253,248,0.97)", "edge": "rgba(164,123,42,0.55)",
              "ink": "#13211C", "arabic": "#0B3D35", "body": "#24332D", "meta": "#5E6E67", "gold": "#9A7427",
              "rule": "rgba(19,33,28,0.12)"},
    "dark": {"panel": "rgba(6,22,24,0.62)", "solid": "rgba(6,30,27,0.93)", "edge": "rgba(216,178,91,0.6)",
             "ink": "#F5F0E3", "arabic": "#FFF6DF", "body": "#EDE7D8", "meta": "#BAC6C0", "gold": "#E2C06E",
             "rule": "rgba(255,255,255,0.16)"},
}
INKS["none"] = INKS["light"]
# the critics' five tones (best … bad), as in the mobile app, and the old names for two of them
TONES = {"best": "#1D7A3E", "good": "#2D63B0", "fair": "#9A7300", "weak": "#C25A17", "bad": "#C62828", "none": "#7A8781"}
TONES["sound"] = TONES["best"]
TONES["rejected"] = TONES["bad"]

# ---------------------------------------------------------------- text
FONTS = {"arabic": '"Amiri", "Noto Naskh Arabic", serif',
         "body": '"isnady-saw", "Newsreader", "Source Serif 4", Georgia, serif',
         "ui": '"isnady-saw", "Public Sans", "Inter", system-ui, sans-serif'}


def wrap(ctx, text, width) -> list[str]:
    lines = []
    for para in re.split(r"\n+", str(text)):
        words = [w for w in para.split() if w]
        line = ""
        for w in words:
            try_line = f"{line} {w}" if line else w
            if ctx.measureText(try_line).width <= width or not line:
                line = try_line
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
    return lines


def clip_lines(lines, most):
    """As many lines as fit; the last ends with … when the text goes on."""
    if len(lines) <= most:
        return lines, False
    out = lines[:most]
    out[most - 1] = re.sub(r"[\s,.;:،]*\S*$", "", out[most - 1]) + " …"
    return out, True


def mark(ctx, x, y, s) -> None:
    """The isnady mark: four gilt squares turned about a medallion with إسنادي, as the app's icon."""
    ctx.save()
    g = ctx.createRadialGradient(x, y - s * 0.05, 0, x, y, s * 0.7)
    g.addColorStop(0, "#15604F")
    g.addColorStop(0.6, "#0B3D35")
    g.addColorStop(1, "#062520")
    round_rect(ctx, x - s / 2, y - s / 2, s, s, s * 0.22)
    ctx.fillStyle = g
    ctx.fill()
    gold = gold_fill(ctx, y - s / 2, y + s / 2)
    for a in (0, PI / 4, PI / 8, (3 * PI) / 8):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a)
        ctx.strokeStyle = gold
        ctx.lineWidth = s * 0.035
        ctx.strokeRect(-s * 0.2, -s * 0.2, s * 0.4, s * 0.4)
        ctx.restore()
    ctx.beginPath()
    ctx.arc(x, y, s * 0.17, 0, 6.283)
    ctx.fillStyle = "#0B3D35"
    ctx.fill()
    ctx.strokeStyle = gold
    ctx.lineWidth = s * 0.012
    ctx.stroke()
    ctx.fillStyle = gold
    ctx.font = f"700 {s * 0.112}px {FONTS['arabic']}"
    ctx.textAlign = "center"
    ctx.textBaseline = "middle"
    ctx.direction = "rtl"
    ctx.fillText("إسنادي", x, y - s * 0.004)
    ctx.restore()


def ornament(ctx, cx, y, w, ink) -> None:
    """A gilt rule with a small star at its middle."""
    ctx.save()
    ctx.strokeStyle = ink["gold"]
    ctx.globalAlpha = 0.8
    ctx.lineWidth = max(1, w * 0.006)
    ctx.beginPath()
    ctx.moveTo(cx - w / 2, y)
    ctx.lineTo(cx - w * 0.07, y)
    ctx.moveTo(cx + w * 0.07, y)
    ctx.lineTo(cx + w / 2, y)
    ctx.stroke()
    ctx.globalAlpha = 1
    star_path(ctx, cx, y, 8, w * 0.04, w * 0.02, PI / 8)
    ctx.fillStyle = ink["gold"]
    ctx.fill()
    ctx.restore()


_ARABIC = re.compile(r"[؀-ۿ]")


def is_arabic(s) -> bool:
    return bool(_ARABIC.search(s or ""))


def panel(ctx, bg, W, H, x, y, w, h, r, paint_bg) -> dict:
    """The panel the words sit on: frosted over a landscape, plain over a pattern."""
    ink = INKS[bg["panel"]]
    if bg["panel"] == "none":
        return ink
    fill = ink["solid"] if bg["kind"] == "pattern" else ink["panel"]
    ctx.save()
    ctx.shadowColor = "rgba(0,0,0,0.22)"
    ctx.shadowBlur = min(W, H) * 0.04
    ctx.shadowOffsetY = min(W, H) * 0.01
    round_rect(ctx, x, y, w, h, r)
    ctx.fillStyle = fill
    ctx.fill()
    ctx.restore()
    if bg["kind"] == "scene":
        ctx.save()
        round_rect(ctx, x, y, w, h, r)
        ctx.clip()
        ctx.filter = f"blur({round(min(W, H) * 0.025)}px)"
        paint_bg()
        ctx.filter = "none"
        ctx.fillStyle = ink["panel"]
        ctx.fillRect(x, y, w, h)
        ctx.restore()
    round_rect(ctx, x + r * 0.25, y + r * 0.25, w - r * 0.5, h - r * 0.5, r * 0.75)
    ctx.strokeStyle = ink["edge"]
    ctx.lineWidth = max(1, min(W, H) * 0.0018)
    ctx.stroke()
    return ink


# ---------------------------------------------------------------- the cards
_BASES: dict[tuple, Canvas] = {}


def _base(bg: dict, W: int, H: int, seed: int) -> Canvas:
    """The background alone, kept: changing the words or the length does not paint the landscape again."""
    key = (bg["id"], W, H, seed)
    c = _BASES.get(key)
    if c is None:
        if len(_BASES) > 6:
            _BASES.clear()
        c = layer(W, H)
        bg["paint"](c.getContext("2d"), W, H, rng(seed))
        c.done()
        _BASES[key] = c
    return c


def draw(spec: dict) -> QImage:
    """spec: {kind: hadith | chain | invite, size, bg, seed, hadith: {arabic, translation, source, grade: {label, tone},
    rtl}, chain: {book, links: [{name, sub, tone}], end}, invite: {title, line, points, store}, footer, more, title}"""
    W, H = SIZES.get(spec.get("size"), SIZES["square"])
    canvas = Canvas(W, H)
    ctx = canvas.getContext("2d")
    bg = by_id(spec.get("bg") or "")
    base = _base(bg, W, H, spec.get("seed") or 7)
    ctx.drawImage(base, 0, 0)

    def paint_bg() -> None:
        ctx.drawImage(base, 0, 0)
    u = min(W, H)
    tall, broad = H / W >= 1.45, W / H >= 1.5
    margin = u * 0.08 if tall else u * 0.075
    pw = min(W - 2 * margin, u * 1.3) if broad else W - 2 * margin
    px = (W - pw) / 2
    inner = pw * 0.07 if broad else pw * 0.085
    cw = pw - 2 * inner
    max_h = H * 0.66 if tall else H - 2 * margin
    kind = spec.get("kind")
    layout = chain_layout if kind == "chain" else invite_layout if kind == "invite" else hadith_layout
    plan = layout(ctx, spec, cw, max_h - inner * 1.6, u)
    ph = min(max_h, plan["height"] + inner * 1.6)
    # on a story the card sits a little high, leaving the foot of the landscape (its horizon, its city) in sight
    py = max(margin * 1.6, (H * 0.88 - ph) / 2) if tall else (H - ph) / 2
    ink = panel(ctx, bg, W, H, px, py, pw, ph, u * 0.035, paint_bg)
    plan["paint"](ink, px + inner, py + inner * 0.8, cw)
    return canvas.done()


def footer_height(u) -> float:
    return u * 0.075


def footer(ctx, ink, x, y, w, u, spec) -> None:
    ctx.strokeStyle = ink["rule"]
    ctx.lineWidth = max(1, u * 0.0015)
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.lineTo(x + w, y)
    ctx.stroke()
    s, cy = u * 0.05, y + u * 0.045
    mark(ctx, x + s / 2, cy, s)
    ctx.fillStyle = ink["ink"]
    ctx.textAlign = "left"
    ctx.textBaseline = "middle"
    ctx.direction = "ltr"
    ctx.font = f"600 {u * 0.03}px {FONTS['ui']}"
    ctx.fillText("isnady", x + s * 1.3, cy - u * 0.004)
    ctx.fillStyle = ink["meta"]
    ctx.font = f"400 {u * 0.021}px {FONTS['ui']}"
    ctx.textAlign = "right"
    ctx.fillText(spec.get("footer") or "isnady.net", x + w, cy)


def hadith_layout(ctx, spec, cw, max_h, u) -> dict:
    """The Prophet's words alone (0.8.60, as share.js; Bayram, 2027-01-02: "Paylaş da … bu kısımları test et … Bunu
    paylaşsın default olarak"): spec.hadith.said = {label, words, rtl} — under the star "The Prophet ﷺ said" in gold,
    then his words in larger type between quotation marks, the source and the footer as on every card."""
    h0 = spec.get("hadith") or {}
    said = h0.get("said") if (h0.get("said") or {}).get("words") else None
    h = dict(h0, arabic="", translation=(f"«{said['words']}»" if said.get("rtl") else f"“{said['words']}”"),
             rtl=bool(said.get("rtl"))) if said else h0
    has_ar = bool((h.get("arabic") or "").strip())
    has_tr = bool((h.get("translation") or "").strip())
    tr_rtl = is_arabic(h.get("translation")) or bool(h.get("rtl"))
    foot = footer_height(u)
    label = u * 0.055 if said else 0
    fixed = u * 0.05 + u * 0.06 + foot + u * 0.03 + label  # the star on top, the source line, the footer
    best: dict = {}
    k = 1.0
    while k >= 0.42:
        ar_size, tr_size = u * 0.05 * k, u * ((0.058 if tr_rtl else 0.05) if said else 0.038) * k
        ctx.font = f"400 {ar_size}px {FONTS['arabic']}"
        ctx.direction = "rtl"
        ar = wrap(ctx, h["arabic"], cw) if has_ar else []
        ctx.font = f"400 {tr_size}px {FONTS['arabic'] if tr_rtl else FONTS['body']}"
        ctx.direction = "rtl" if tr_rtl else "ltr"
        tr = wrap(ctx, h["translation"], cw) if has_tr else []
        ar_lh, tr_lh = ar_size * 1.75, tr_size * (1.7 if tr_rtl else 1.45)
        gap = u * 0.06 if has_ar and has_tr else 0
        height = fixed + len(ar) * ar_lh + len(tr) * tr_lh + gap
        best = {"arSize": ar_size, "trSize": tr_size, "ar": ar, "tr": tr, "arLh": ar_lh, "trLh": tr_lh, "gap": gap,
                "cut": False}
        if height <= max_h:
            break
        k -= 0.04
    # still too long at the smallest size: the translation (or the Arabic alone) is cut, and the card says so
    room = max_h - fixed - best["gap"] - (u * 0.04 if spec.get("more") else 0)
    if fixed + len(best["ar"]) * best["arLh"] + len(best["tr"]) * best["trLh"] + best["gap"] > max_h:
        best["cut"] = True
        ar_share = min(len(best["ar"]) * best["arLh"], room * 0.45) if has_tr else room
        best["ar"], _ = clip_lines(best["ar"], max(1 if has_ar else 0, math.floor(ar_share / best["arLh"])))
        best["tr"], _ = clip_lines(best["tr"], max(1 if has_tr else 0,
                                                   math.floor((room - len(best["ar"]) * best["arLh"]) / best["trLh"])))
    height = fixed + len(best["ar"]) * best["arLh"] + len(best["tr"]) * best["trLh"] + best["gap"] \
        + (u * 0.04 if best["cut"] and spec.get("more") else 0)

    def paint(ink, x, y, w) -> None:
        cx = x + w / 2
        yy = y + u * 0.015
        ornament(ctx, cx, yy, w * 0.5, ink)
        yy += u * 0.045
        ctx.textAlign = "center"
        ctx.textBaseline = "alphabetic"
        if said:
            said_y = yy + label
            rtl_label = is_arabic(said.get("label"))
            ctx.direction = "rtl" if rtl_label else "ltr"
            ctx.fillStyle = ink["gold"]
            ctx.font = f"600 {u * (0.036 if rtl_label else 0.03)}px {FONTS['arabic'] if rtl_label else FONTS['ui']}"
            ctx.fillText(said.get("label") or "", cx, said_y - label * 0.35)
            yy = said_y
        if best["ar"]:
            ctx.direction = "rtl"
            ctx.fillStyle = ink["arabic"]
            ctx.font = f"400 {best['arSize']}px {FONTS['arabic']}"
            for line in best["ar"]:
                yy += best["arLh"]
                ctx.fillText(line, cx, yy - best["arLh"] * 0.3)
        if best["gap"]:
            ornament(ctx, cx, yy + best["gap"] * 0.45, w * 0.18, ink)
            yy += best["gap"]
        if best["tr"]:
            ctx.direction = "rtl" if tr_rtl else "ltr"
            ctx.fillStyle = ink["body"]
            ctx.font = f"400 {best['trSize']}px {FONTS['arabic'] if tr_rtl else FONTS['body']}"
            for line in best["tr"]:
                yy += best["trLh"]
                ctx.fillText(line, cx, yy - best["trLh"] * 0.28)
        if best["cut"] and spec.get("more"):
            yy += u * 0.04
            ctx.direction = "ltr"
            ctx.font = f"italic 400 {u * 0.022}px {FONTS['body']}"
            ctx.fillStyle = ink["meta"]
            ctx.fillText(spec["more"], cx, yy - u * 0.01)
        # the source, and the grade as a coloured pill beside it
        yy += u * 0.06
        source_line(ctx, ink, cx, yy - u * 0.018, w, u, h.get("source"), h.get("grade"))
        footer(ctx, ink, x, yy + u * 0.02, w, u, spec)
    return {"height": height, "paint": paint}


def source_line(ctx, ink, cx, y, w, u, source, grade) -> None:
    ctx.direction = "rtl" if is_arabic(source) else "ltr"
    ctx.font = f"600 {u * 0.026}px {FONTS['ui']}"
    sw = ctx.measureText(source).width if source else 0
    gw, gl = 0.0, ""
    if grade and grade.get("label"):
        gl = grade["label"]
        ctx.font = f"600 {u * 0.021}px {FONTS['ui']}"
        gw = ctx.measureText(gl).width + u * 0.036
    gap = u * 0.02 if sw and gw else 0
    x = cx - (sw + gap + gw) / 2
    ctx.textAlign = "left"
    ctx.textBaseline = "middle"
    if sw:
        ctx.font = f"600 {u * 0.026}px {FONTS['ui']}"
        ctx.fillStyle = ink["gold"]
        ctx.direction = "ltr"
        ctx.fillText(source, x, y)
        x += sw + gap
    if gw:
        tone = TONES.get(grade.get("tone") or "", TONES["none"])
        round_rect(ctx, x, y - u * 0.019, gw, u * 0.038, u * 0.019)
        ctx.fillStyle = tone
        ctx.fill()
        ctx.fillStyle = "#FFFFFF"
        ctx.font = f"600 {u * 0.021}px {FONTS['ui']}"
        ctx.direction = "rtl" if is_arabic(gl) else "ltr"
        ctx.textAlign = "center"
        ctx.fillText(gl, x + gw / 2, y + u * 0.001)


def chain_layout(ctx, spec, cw, max_h, u) -> dict:
    """The chain: the book at the top, each narrator a knot on a gilt thread, the Prophet ﷺ at the end in gold."""
    c = spec.get("chain") or {"links": []}
    foot = footer_height(u)
    head = u * 0.11
    nodes = [{"name": c.get("book"), "sub": "", "book": True}] + list(c.get("links") or []) \
        + ([{"name": c["end"], "end": True}] if c.get("end") else [])
    step = u * 0.085
    avail = max_h - head - foot - u * 0.03
    shown = nodes
    if len(nodes) * step > avail:
        step = max(u * 0.058, avail / len(nodes))
        fit = math.floor(avail / step)
        if fit < len(nodes):
            skipped = len(nodes) - fit + 1
            shown = nodes[:math.ceil((fit - 1) / 2)] + [{"gap": skipped}] \
                + nodes[len(nodes) - math.floor((fit - 1) / 2):]
    height = head + len(shown) * step + foot + u * 0.03

    def paint(ink, x, y, w) -> None:
        cx = x + w / 2
        ctx.textAlign = "center"
        ctx.textBaseline = "alphabetic"
        ctx.direction = "ltr"
        ctx.fillStyle = ink["ink"]
        ctx.font = f"600 {u * 0.036}px {FONTS['body']}"
        ctx.fillText(spec.get("title") or "", cx, y + u * 0.045)
        ornament(ctx, cx, y + u * 0.075, w * 0.4, ink)
        yy = y + head
        tx = x + w * 0.16
        # the thread
        ctx.strokeStyle = ink["gold"]
        ctx.globalAlpha = 0.7
        ctx.lineWidth = u * 0.004
        ctx.beginPath()
        ctx.moveTo(tx, yy + step * 0.5)
        ctx.lineTo(tx, yy + step * (len(shown) - 0.5))
        ctx.stroke()
        ctx.globalAlpha = 1
        for nd in shown:
            ny = yy + step * 0.5
            if nd.get("gap"):
                ctx.fillStyle = ink["meta"]
                for k in (-1, 0, 1):
                    ctx.beginPath()
                    ctx.arc(tx, ny + k * step * 0.18, u * 0.004, 0, 6.283)
                    ctx.fill()
                ctx.textAlign = "left"
                ctx.font = f"italic 400 {u * 0.022}px {FONTS['body']}"
                ctx.fillText(nd.get("label") or f"+{nd['gap']}", tx + u * 0.04, ny + u * 0.008)
                yy += step
                continue
            r = u * 0.02 if nd.get("end") else u * 0.016 if nd.get("book") else u * 0.013
            ctx.beginPath()
            if nd.get("book"):
                round_rect(ctx, tx - r, ny - r, r * 2, r * 2, r * 0.3)
            else:
                ctx.arc(tx, ny, r, 0, 6.283)
            ctx.fillStyle = gold_fill(ctx, ny - r, ny + r) if nd.get("end") else ink["arabic"] if nd.get("book") \
                else TONES.get(nd.get("tone") or "", TONES["none"])
            ctx.fill()
            ctx.strokeStyle = "#0B1E1C" if ink["panel"] == INKS["dark"]["panel"] else "#FFFFFF"
            ctx.lineWidth = u * 0.004
            ctx.stroke()
            name = nd.get("name") or ""
            name_rtl = is_arabic(name)
            ctx.textAlign = "left"
            ctx.direction = "ltr"
            ctx.fillStyle = ink["gold"] if nd.get("end") else ink["ink"]
            size = u * 0.03 if nd.get("end") or nd.get("book") else u * 0.028
            ctx.font = f"{700 if nd.get('end') or nd.get('book') else 500} {size}px " \
                       f"{FONTS['arabic'] if name_rtl else FONTS['ui']}"
            nx = tx + u * 0.04
            label = name
            while ctx.measureText(label).width > w - (nx - x) and len(label) > 4:
                label = label[:-2]
            ctx.fillText(label if label == name else label + "…", nx, ny + (-u * 0.004 if nd.get("sub") else u * 0.01))
            if nd.get("sub"):
                # what the critics said can be a long Arabic line: as much of it as the card is wide
                ctx.fillStyle = ink["meta"]
                ctx.font = f"400 {u * 0.02}px {FONTS['ui']}"
                room = w - (nx - x)
                sub = nd["sub"]
                if ctx.measureText(sub).width > room:
                    while len(sub) > 4 and ctx.measureText(sub + "…").width > room:
                        sub = sub[:-1]
                    sub = sub.rstrip() + "…"
                ctx.fillText(sub, nx, ny + u * 0.026)
            yy += step
        footer(ctx, ink, x, yy + u * 0.02, w, u, spec)
    return {"height": height, "paint": paint}


def invite_layout(ctx, spec, cw, max_h, u) -> dict:
    v = spec.get("invite") or {}
    foot = footer_height(u)
    # in Arabic, Persian or Urdu the words run from the right, in their own letters
    rtl = is_arabic(v.get("line"))
    direction = "rtl" if rtl else "ltr"
    body_f, ui_f = (FONTS["arabic"], FONTS["arabic"]) if rtl else (FONTS["body"], FONTS["ui"])
    k = 1.12 if rtl else 1
    ctx.direction = direction
    ctx.font = f"400 {u * 0.034 * k}px {body_f}"
    line = wrap(ctx, v.get("line") or "", cw)
    pts = []
    for p in v.get("points") or []:
        ctx.font = f"400 {u * 0.027 * k}px {ui_f}"
        pts.append(wrap(ctx, p, cw - u * 0.06))
    lh = 1.25 if rtl else 1
    height = u * 0.2 + u * 0.075 + len(line) * u * 0.05 * lh + u * 0.04 \
        + sum(len(p) * u * 0.04 * lh + u * 0.022 for p in pts) + (u * 0.1 if v.get("store") else 0) + foot

    def paint(ink, x, y, w) -> None:
        cx = x + w / 2
        mark(ctx, cx, y + u * 0.09, u * 0.16)
        yy = y + u * 0.2 + u * 0.06
        ctx.textAlign = "center"
        ctx.textBaseline = "alphabetic"
        ctx.direction = "ltr"
        ctx.fillStyle = ink["ink"]
        ctx.font = f"700 {u * 0.06}px {FONTS['ui']}"
        ctx.fillText(v.get("title") or "isnady", cx, yy)
        yy += u * 0.015
        ctx.direction = direction
        ctx.fillStyle = ink["body"]
        ctx.font = f"400 {u * 0.034 * k}px {body_f}"
        for one in line:
            yy += u * 0.05 * lh
            ctx.fillText(one, cx, yy)
        yy += u * 0.04
        ornament(ctx, cx, yy - u * 0.01, w * 0.3, ink)
        ctx.textAlign = "right" if rtl else "left"
        ctx.font = f"400 {u * 0.027 * k}px {ui_f}"
        edge, step = (x + w * 0.92, -u * 0.03) if rtl else (x + w * 0.08, u * 0.03)
        for p in pts:
            yy += u * 0.022
            star_path(ctx, edge, yy + u * 0.028, 8, u * 0.011, u * 0.006, PI / 8)
            ctx.fillStyle = ink["gold"]
            ctx.fill()
            ctx.fillStyle = ink["body"]
            for one in p:
                yy += u * 0.04 * lh
                ctx.fillText(one, edge + step, yy)
        if v.get("store"):
            yy += u * 0.04
            ctx.font = f"600 {u * 0.026 * k}px {ui_f}"
            bw = ctx.measureText(v["store"]).width + u * 0.08
            round_rect(ctx, cx - bw / 2, yy, bw, u * 0.058, u * 0.029)
            dark = ink["panel"] == INKS["dark"]["panel"]
            ctx.fillStyle = GOLD[1] if dark else "#0D5C50"
            ctx.fill()
            ctx.fillStyle = "#0B2E28" if dark else "#FFFFFF"
            ctx.textAlign = "center"
            ctx.textBaseline = "middle"
            ctx.fillText(v["store"], cx, yy + u * 0.03)
            yy += u * 0.06
        ctx.direction = "ltr"
        footer(ctx, ink, x, yy + u * 0.02, w, u, spec)
    return {"height": height, "paint": paint}


def thumb(bid: str, side: int = 132) -> QImage:
    """A background alone, small, for the row the reader picks from."""
    k = 4
    big = layer(side * k, side * k)
    by_id(bid)["paint"](big.getContext("2d"), side * k, side * k, rng(7))
    return big.done().scaled(side, side, Qt.AspectRatioMode.IgnoreAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
