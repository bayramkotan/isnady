"""The name card (NM1): a person shown by the name he is known by, with every part of his name laid out — one
clean design for narrators (both traditions) and scholars. Built from core.name_parts.present()."""

import html

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from isnady.core.name_parts import PART_LABELS
from isnady.core.i18n import N_, tr
from isnady.gui import theme

SPELLED = N_("A word of this name is not in isnady's list of names yet, so it is spelled letter by letter from the "
             "Arabic: the consonants are right, the short vowels (not written in Arabic) are a guess.")

EXPLAIN = N_("An Arabic name is made of parts: the <b>name</b> (ism), the <b>lineage</b> (nasab — b. means son of), "
           "the <b>kunya</b> (Abu … , father of …), a <b>by-name</b> (laqab) and <b>nisbas</b> telling where a man "
           "was from, his tribe or his trade. A narrator is usually known by one of them — marked ★.")


def _arabic(text: str, factor: float, bold: bool = False, color: str | None = None) -> QLabel:
    label = QLabel(text)
    label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignAbsolute)
    label.setStyleSheet(f"color: {color or theme.script_color('arabic')}; "
                        f"{theme.font_css(theme.script_font('arabic', bold=bold, factor=factor))}")
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


class NameCard(QFrame):
    """[known-as: Arabic | reading]  [full name · known by …]  [ the parts, one per row ]  [what the parts mean]"""

    def __init__(self, view: dict, extra: str = "", parent: QWidget | None = None, star: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        t = theme.current()
        box = QVBoxLayout(self)
        box.setContentsMargins(24, 18, 24, 16)
        box.setSpacing(4)

        # the name he is known by: reading on the left, Arabic on the right
        top = QHBoxLayout()
        reading = QLabel(view["reading"] or view["full_reading"] or "")      # plain text: no HTML escaping
        reading.setTextFormat(Qt.TextFormat.PlainText)
        reading.setFont(theme.reading_font(26, bold=True))
        reading.setStyleSheet(f"color: {t.ink};")
        reading.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if view.get("spelled"):
            reading.setToolTip(tr(SPELLED))
        top.addWidget(reading, 1, Qt.AlignmentFlag.AlignVCenter)
        # the Arabic name wraps on its own side rather than pushing the reading into a narrow strip (0.8.58)
        big = _arabic(view["arabic"], 1.25, bold=True)
        big.setWordWrap(True)
        top.addWidget(big, 1, Qt.AlignmentFlag.AlignVCenter)
        if star is not None:                          # ☆: bookmark (BM1)
            top.addWidget(star, 0, Qt.AlignmentFlag.AlignTop)
        box.addLayout(top)

        sub = []
        if view["full_reading"] and view["full_reading"] != view["reading"]:
            sub.append(html.escape(view["full_reading"]))
        if view["how"]:
            sub.append(f"<span style='color:{t.gold}'>★</span> " + tr("known by {how}", how=html.escape(tr(view["how"]))))
        if view.get("spelled"):
            sub.append(f"<span style='color:{t.muted}'>"
                       + html.escape(tr("Latin letters spelled from the Arabic")) + "</span>")
        if extra:
            sub.append(extra)
        if sub:
            line = QLabel(" &nbsp;·&nbsp; ".join(sub))
            line.setObjectName("Lead")
            line.setTextFormat(Qt.TextFormat.RichText)
            line.setWordWrap(True)
            if view.get("spelled"):
                line.setToolTip(tr(SPELLED))
            box.addWidget(line)

        if view["rows"]:
            rule = QFrame()
            rule.setFixedHeight(1)
            rule.setStyleSheet(f"background: {t.border};")
            box.addSpacing(8)
            box.addWidget(rule)
            box.addSpacing(6)
            grid = QGridLayout()
            grid.setHorizontalSpacing(18)
            grid.setVerticalSpacing(7)
            # the readings and the Arabic share the width equally, and each wraps: a long lineage (nasab) in Arabic
            # squeezed the readings into a narrow column and was cut off (0.8.58, in the TODO since 0.8.56)
            grid.setColumnStretch(1, 1)
            grid.setColumnStretch(2, 1)
            for row, (key, values, star) in enumerate(view["rows"]):
                title, term, arabic_term, meaning = PART_LABELS[key]
                head = QLabel(f"<span style='color:{t.gold}'>{'★' if star else '&nbsp;&nbsp;'}</span> <b>{tr(title)}</b>"
                              + (f"<br><span style='color:{t.muted}; font-size:small'>{term} · {arabic_term}</span>"
                                 if term else ""))
                head.setTextFormat(Qt.TextFormat.RichText)
                head.setToolTip(tr(meaning))
                head.setMinimumWidth(130)
                readings = QLabel(" &nbsp;·&nbsp; ".join(html.escape(r).replace(" ", "&nbsp;") if r
                                                         else "<span style='color:gray'>—</span>" for _a, r in values))
                readings.setTextFormat(Qt.TextFormat.RichText)
                readings.setWordWrap(True)
                readings.setStyleSheet(f"color: {t.ink};" + ("font-weight: 600;" if star else ""))
                readings.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                grid.addWidget(head, row, 0, Qt.AlignmentFlag.AlignTop)
                grid.addWidget(readings, row, 1, Qt.AlignmentFlag.AlignVCenter)
                # each part kept whole on its line ("بن إسماعيل"), the lines broken only between the parts
                parts = _arabic("  ·  ".join(a.replace(" ", "\u00a0") for a, _r in values), 0.72)
                parts.setWordWrap(True)
                grid.addWidget(parts, row, 2, Qt.AlignmentFlag.AlignVCenter)
            box.addLayout(grid)
            note = QLabel(tr(EXPLAIN))
            note.setObjectName("Caption")
            note.setTextFormat(Qt.TextFormat.RichText)
            note.setWordWrap(True)
            box.addSpacing(6)
            box.addWidget(note)
