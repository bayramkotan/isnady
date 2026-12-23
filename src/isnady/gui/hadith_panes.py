"""A hadith's chain, its years and its roads, each a pane of its card beside the text — as isnady-mobile has them
(Bayram, 2026-12-18: "isnady desktop da neden mobil (ki orada yollar, yıllar, zincir çok güzel) deki gibi yapmadın").

  Chain   the thread from the book to the Prophet ﷺ (or back): each narrator, the word of each road, who gave it to
          whom and how often the two meet in the chains of the books
  Years   the chain laid on the years: each narrator at the year he died, the years between each two
  Roads   the strength of its roads in full (core.strength), the number of its roads (turuq) and where the chains
          of its narrations meet (common_link)

The desktop shows each in full, as the academic criteria have it; the phone the same figures, simply (the rule of
2026-12-18). The Isnad Chains page draws its chain with the same draw_chain.
"""

from __future__ import annotations

import html

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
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
from isnady.core.i18n import tr, num
from isnady.gui import theme
from isnady.gui.chain_widgets import SHIA_COLOR, ChainNode, end_chip
from isnady.gui.widgets import expanding_width_policy


def _label(text: str = "", name: str = "", wrap: bool = False) -> QLabel:
    label = QLabel(text)
    if name:
        label.setObjectName(name)
    label.setWordWrap(wrap)
    if wrap:
        label.setSizePolicy(expanding_width_policy())
    return label


def pair_count(conn, student: int | None, teacher: int | None) -> int:
    """How many chains have `student` taking straight from `teacher` (the next link up; core.isnad.pair_count)."""
    return core_isnad.pair_count(conn, student, teacher)


def meeting_words(meeting: dict, links: list, i: int) -> str:
    before = core_isnad.short_name(links[i - 1]["raw_name"]) if i else ""
    here = core_isnad.short_name(links[i]["raw_name"])
    if meeting["said"]:
        return tr("The tahwil (ح): this road joins the others here — the text says they all narrate from {here} "
                  "(\u201cكلهم عن …\u201d), and {before} is found narrating from him in {n} other hadith.",
                  here=here, before=before, n=meeting["attested"])
    return tr("The tahwil (ح): the text does not say where this road joins the others; it goes on here because "
              "{before} is found narrating from {here} in {n} other hadith of these books, in chains read whole.",
              before=before, here=here, n=meeting["attested"])


def draw_chain(add, conn, chain: dict, info: dict, *, on_book=None, on_person=None, on_find=None, on_tree=None,
               pairs: bool = True) -> None:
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
                                   on_click=(lambda h=info["id"]: on_book(h)) if on_book else None,
                                   click_tip=tr("Click to read this hadith in its book, among the hadith of its "
                                                "chapter"))))
        links = chain["links"]
        from isnady.core import i18n as _i18n

        people = {link["person_id"]: core_narrators.describe(conn, link["person_id"])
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
                steps.append(("caption", "⤷ " + meeting_words(meeting, links, i)))
            person = people.get(link.get("person_id"))
            nxt = links[i + 1]["raw_name"] if i + 1 < len(links) else ""
            note = core_isnad.link_note(link["raw_name"], nxt)
            look = None
            if person is None and not note and link.get("candidates") and on_find is not None:
                look = (lambda n=core_isnad.short_name(link["raw_name"]): on_find(n))
            said = names[i] if i < len(names) and names[i] and not _i18n.rtl() else \
                core_isnad.short_name(link["raw_name"])
            roads.append((link["transmission"], said))
            steps.append(("node", dict(title=core_isnad.short_name(link["raw_name"]), full_name=link["raw_name"],
                                       person=person, candidates=link.get("candidates"),
                                       on_person=on_person, note=note,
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
                on_click=(lambda n=node: on_tree("quraysh", n)) if life and on_tree else None,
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
            add(_label(what, "Caption", wrap=True))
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
            # how often the two meet in the chains of the books (isnady-mobile): a pair met hundreds of times is a
            # well-trodden road, a pair met once is worth a look
            pair = 0
            if pairs and i is not None:
                a, b = (i, i + 1) if up else (i - 1, i)
                if 0 <= a and b < len(links):
                    pair = pair_count(conn, links[a].get("person_id"), links[b].get("person_id"))
            if pair:
                sentence += "  ·  " + tr("Met in {n} chains", n=f"{num(pair)}")
        add(ChainNode(args.pop("title"), args.pop("subtitle", ""), term, tell=sentence, **args))


def turuq_card(roads: dict) -> QFrame:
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


def common_link_card(conn, found: dict, parent: QWidget | None = None) -> QFrame:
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
    save.clicked.connect(lambda: save_tree(parent or card, conn, first["hadith_id"],
                                           f"{first['book']} {first['number']}"))
    row = QHBoxLayout()
    row.addWidget(save)
    row.addStretch(1)
    box.addLayout(row)
    return card


def save_tree(parent: QWidget, conn, hadith_id: int, title: str) -> None:
    """The isnad tree of the hadith as an SVG file (core.isnad_tree)."""
    from PySide6.QtWidgets import QFileDialog

    from isnady.core import isnad_tree

    safe = "".join(ch if ch.isalnum() else "-" for ch in title)
    path, _f = QFileDialog.getSaveFileName(parent, tr("Save the isnad tree (SVG)…"), f"isnad-tree-{safe}.svg",
                                           "SVG (*.svg)")
    if not path:
        return
    tree = isnad_tree.build(conn, hadith_id)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(isnad_tree.svg(tree, title))


# ------------------------------------------------------------------ the chain laid on the years
def _rank_of(person: dict | None) -> str:
    """The colour of a narrator's dot: his critic's rank, as the nodes of the chain colour it."""
    if not person:
        return theme.current().muted
    v = person["verdicts"][0] if person.get("verdicts") else None
    if not v or not v.get("rank"):
        return theme.current().muted
    if v.get("rank_scheme") == "shia":
        return theme.rank_color(SHIA_COLOR.get(v["rank"]))
    return theme.rank_color(v["rank"])


def year_points(chain: dict, people: dict, names: list[str]) -> list[dict]:
    """From whom the words are (the Prophet ﷺ at 11 AH) down to the compiler's teacher: each at the year he died; a
    death not known halfway between the two around it, marked as a guess (as isnady-mobile lays them)."""
    pts: list[dict] = []
    if chain.get("reaches_prophet") and (chain.get("ends_with") or "prophet") == "prophet":
        pts.append({"name": tr("the Prophet ﷺ"), "year": 11, "prophet": True, "person": None})
    links = chain["links"]
    for i in range(len(links) - 1, -1, -1):
        link = links[i]
        person = people.get(link.get("person_id"))
        name = names[i] if i < len(names) and names[i] else core_isnad.short_name(link["raw_name"])
        if person:
            view = person.get("name_view") or {}
            name = view.get("reading") or name
        pts.append({"name": name, "year": person.get("death_year_ah") if person else None, "person": person,
                    "guess": False})
    for k, p in enumerate(pts):
        if p["year"] is not None:
            continue
        a = k - 1
        while a >= 0 and pts[a]["year"] is None:
            a -= 1
        b = k + 1
        while b < len(pts) and pts[b]["year"] is None:
            b += 1
        ya = pts[a]["year"] if a >= 0 else 11
        yb = pts[b]["year"] if b < len(pts) else ya + 40
        p["year"] = int(round(ya + (yb - ya) * (k - a) / (b - a)))
        p["guess"] = True
    return pts


class Timeline(QWidget):
    """The chain on the years: from left to right the order of the chain, the height the year each died, the years
    between each two over the line; a click on a narrator opens him."""

    open_person = Signal(int)
    STEP, TOP, SPAN = 124, 62, 150

    def __init__(self, points: list[dict], parent=None) -> None:
        super().__init__(parent)
        self.points = points
        self.setMouseTracking(True)
        self._spots: list[tuple[QRectF, int]] = []
        w = 70 + max(1, len(points) - 1) * self.STEP + 70
        self.setMinimumSize(w, self.TOP + self.SPAN + 70)

    def sizeHint(self) -> QSize:  # noqa: N802
        return self.minimumSize()

    def _xy(self) -> list[QPointF]:
        ys = [p["year"] for p in self.points]
        y0, y1 = min(ys), max(ys)
        span = max(1, y1 - y0)
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        out = []
        for k, p in enumerate(self.points):
            x = 70 + k * self.STEP
            if rtl:
                x = self.width() - x
            out.append(QPointF(x, self.TOP + (p["year"] - y0) / span * self.SPAN))
        return out

    def paintEvent(self, _event) -> None:  # noqa: N802
        if not self.points:
            return
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        xy = self._xy()
        line = QPainterPath(xy[0])
        for pt in xy[1:]:
            line.lineTo(pt)
        p.setPen(QPen(QColor(t.border), 2.5))
        p.drawPath(line)
        small = QFont(theme.reading_font(10))
        small.setItalic(True)
        p.setFont(small)
        p.setPen(QColor(t.muted))
        for k in range(1, len(xy)):
            d = self.points[k]["year"] - self.points[k - 1]["year"]
            if d > 0:
                mid = (xy[k - 1] + xy[k]) / 2
                p.drawText(QRectF(mid.x() - 50, mid.y() - 24, 100, 18), Qt.AlignmentFlag.AlignCenter,
                           tr("{n} years", n=d))
        bold = QFont(theme.reading_font(10.5, bold=True))
        name_font = QFont(theme.reading_font(10.5))
        self._spots = []
        for k, (pt, point) in enumerate(zip(xy, self.points)):
            prophet = point.get("prophet")
            r = 11.0 if prophet else 9.0
            color = QColor(t.gold) if prophet else QColor(_rank_of(point["person"]))
            p.setPen(QPen(color, 2.0, Qt.PenStyle.DashLine if point.get("guess") else Qt.PenStyle.SolidLine))
            p.setBrush(QColor(t.surface) if point.get("guess") else color)
            p.drawEllipse(pt, r, r)
            p.setFont(bold)
            p.setPen(QColor(t.ink))
            year = ("~" if point.get("guess") else "") + tr("{year} AH", year=point["year"])
            p.drawText(QRectF(pt.x() - 60, pt.y() - r - 24, 120, 18), Qt.AlignmentFlag.AlignCenter, year)
            p.setFont(name_font)
            words = " ".join(str(point["name"]).split()[:4])
            box = QRectF(pt.x() - self.STEP / 2 + 4, pt.y() + r + 4, self.STEP - 8, 40)
            p.drawText(box, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
                       words)
            if point["person"]:
                self._spots.append((QRectF(pt.x() - self.STEP / 2, pt.y() - r - 26, self.STEP, 2 * r + 72),
                                    point["person"]["id"]))
        p.end()

    def _at(self, pos) -> int | None:
        for rect, pid in self._spots:
            if rect.contains(pos):
                return pid
        return None

    def mouseMoveEvent(self, e) -> None:  # noqa: N802
        self.setCursor(Qt.CursorShape.PointingHandCursor if self._at(e.position()) else Qt.CursorShape.ArrowCursor)

    def mouseReleaseEvent(self, e) -> None:  # noqa: N802
        if e.button() == Qt.MouseButton.LeftButton:
            pid = self._at(e.position())
            if pid:
                self.open_person.emit(pid)


# ------------------------------------------------------------------ the panes
def _drawn(conn, hid: int) -> tuple[dict | None, list]:
    info = core_isnad.describe(conn, hid)
    chains = core_isnad.chain(conn, hid) if info else []
    return info, [c for c in chains if c["links"] or c["problem"] == core_isnad.DIRECT]


def _pane() -> tuple[QWidget, QVBoxLayout]:
    pane = QWidget()
    box = QVBoxLayout(pane)
    box.setContentsMargins(0, 4, 0, 4)
    box.setSpacing(6)
    return pane, box


def chain_pane(conn, hid: int, on_book=None, on_person=None, on_find=None, on_tree=None) -> QWidget:
    """The thread of each chain, the Prophet ﷺ at the top (or the book: view.chain_order, the ⇅ button)."""
    from isnady import config

    pane, box = _pane()
    info, drawn = _drawn(conn, hid)
    if not drawn:
        box.addWidget(_label(tr("No chain could be read from this hadith's text, so there is nothing to draw."),
                             "Lead", wrap=True))
        return pane
    up = str(config.get("view.chain_order") or "prophet") == "prophet"
    flip = QPushButton("⇅  " + (tr("The Prophet ﷺ at the top") if up else tr("The book at the top")))
    flip.setObjectName("Quiet")
    flip.setCursor(Qt.CursorShape.PointingHandCursor)
    flip.setToolTip(tr("Chain order: the Prophet ﷺ at the top, or the book at the top"))
    holder = QWidget()
    inner = QVBoxLayout(holder)
    inner.setContentsMargins(0, 0, 0, 0)
    inner.setSpacing(0)

    def draw() -> None:
        while inner.count():
            item = inner.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        for i, c in enumerate(drawn, 1):
            if len(drawn) > 1:
                inner.addWidget(_label(tr("Chain {i}", i=i), "ChainSection"))
            draw_chain(inner.addWidget, conn, c, info, on_book=on_book, on_person=on_person, on_find=on_find,
                       on_tree=on_tree)
            inner.addSpacing(10)

    def flipped() -> None:
        now = str(config.get("view.chain_order") or "prophet")
        config.set("view.chain_order", "book" if now == "prophet" else "prophet")
        flip.setText("⇅  " + (tr("The book at the top") if now == "prophet" else tr("The Prophet ﷺ at the top")))
        draw()
    flip.clicked.connect(flipped)
    row = QHBoxLayout()
    row.addWidget(flip)
    row.addStretch(1)
    box.addLayout(row)
    box.addWidget(holder)
    draw()
    return pane


def years_pane(conn, hid: int, on_person=None) -> QWidget:
    """Each chain on the years, sideways when it is wider than the card."""
    from isnady.core import i18n

    pane, box = _pane()
    _info, drawn = _drawn(conn, hid)
    roads = [c for c in drawn if c["links"]]
    if not roads:
        box.addWidget(_label(tr("No chain could be read from this hadith's text, so there is nothing to draw."),
                             "Lead", wrap=True))
        return pane
    for i, c in enumerate(roads, 1):
        if len(roads) > 1:
            box.addWidget(_label(tr("Chain {i}", i=i), "ChainSection"))
        people = {link["person_id"]: core_narrators.describe(conn, link["person_id"])
                  for link in c["links"] if link.get("person_id")}
        names = core_isnad.chain_link_names(c, "tr" if i18n.language() == "tr" else "en", people)
        if i18n.rtl():
            names = []
        line = Timeline(year_points(c, people, names))
        if on_person is not None:
            line.open_person.connect(on_person)
        area = QScrollArea()
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(line)
        area.setWidgetResizable(False)
        area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setFixedHeight(line.minimumHeight() + 18)
        area.setStyleSheet("QScrollArea { background: transparent; } QScrollArea > QWidget > QWidget "
                           "{ background: transparent; }")
        box.addWidget(area)
    box.addWidget(_label(tr("Each narrator at the year he died (AH); ~ a year not known, set between the two around "
                            "it. Click one to open him."), "Caption", wrap=True))
    return pane


def roads_read(conn, hid: int) -> dict:
    """The weighing of a hadith's roads, the number of its roads and where its narrations meet: read on the reader
    beside the window (gui.background), the cards drawn from it after (PERF5)."""
    from isnady.core import common_link, turuq
    from isnady.gui import strength_card

    return {"strength": strength_card.data(conn, hid), "turuq": turuq.classify(conn, hid),
            "common": common_link.analyse(conn, hid)}


def roads_cards(conn, read: dict, parent: QWidget | None = None, strength_first: bool = True) -> list[QWidget]:
    """The cards of roads_read, in the order of the card's Roads pane (strength first) or of the isnad page."""
    from isnady.gui import strength_card

    cards: list[QWidget] = []
    weighed = strength_card.card(conn, 0, read["strength"]) if read["strength"] is not None else None
    roads = read["turuq"]
    counted = turuq_card(roads) if roads["mutawatir"] or roads["kind"] else None
    found = read["common"]
    met = common_link_card(conn, found, parent) if found["chains"] >= 2 else None
    order = (weighed, counted, met) if strength_first else (met, counted, weighed)
    cards += [c for c in order if c is not None]
    return cards


def roads_pane(conn, hid: int, parent: QWidget | None = None) -> QWidget:
    """The strength of its roads in full, the number of its roads and where the chains of its narrations meet —
    weighed on the reader; "Weighing its roads…" stands in the pane meanwhile."""
    from isnady.gui import background

    pane, box = _pane()
    waiting = _label(tr("Weighing its roads…"), "Caption")
    box.addWidget(waiting)

    def done(read, error) -> None:
        waiting.deleteLater()
        if error is not None:
            box.addWidget(_label(tr("The roads could not be weighed: {error}", error=str(error)), "Lead", wrap=True))
            return
        cards = roads_cards(conn, read, parent)
        for c in cards:
            box.addWidget(c)
        if not cards:
            box.addWidget(_label(tr("No road of this hadith reaches the Prophet ﷺ in the books here, so there is "
                                    "nothing to weigh."), "Lead", wrap=True))

    background.submit(lambda c: roads_read(c, hid), done, lambda: _alive(pane))
    return pane


def _alive(widget: QWidget) -> bool:
    """The widget still stands (not deleted by Qt while its answer was being read)."""
    try:
        from shiboken6 import isValid

        return isValid(widget)
    except ImportError:
        return True
