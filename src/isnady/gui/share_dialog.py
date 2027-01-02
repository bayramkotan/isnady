"""Share a hadith as a picture (0.8.14; isnady-mobile 0.4.1–0.4.2).

Bayram, 2026-12-12: "İsnady paylaş butonu olsun ama şirin birşey, whatsapp sosyal medya da paylaşabilsin ama
profesyonel bir şekilde"; 2026-12-13: the share of the phone in the desktop isnady too. The dialog draws the card
(gui/share_card.py, the cards of the phone): the hadith, its chain or an invitation to isnady, in every size a platform
asks for, over a landscape or a pattern; the hadith whole, without its chain, or only the words the reader marks. The
picture is saved or copied (a copied picture is pasted straight into WhatsApp, Telegram or X on the desktop), and the
words can be copied with it.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QGuiApplication, QIcon, QImage, QPixmap
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QLabel, QPushButton, QScrollArea, QTextEdit, QToolButton, QVBoxLayout,
                               QWidget)

from isnady.core.i18n import N_, tr
from isnady.gui import share_card, theme

SITE = "https://isnady.net"
# the grade at the head of a hadith (core.grades codes) as the card's pill: its word and its tone
GRADE_OF = {"sahih": (N_("Sahih"), "best"), "hasan": (N_("Hasan"), "good"), "daif": (N_("Da'if"), "weak"),
            "very-weak": (N_("Very weak"), "bad"), "fabricated": (N_("Fabricated"), "bad"),
            "imami-sahih": (N_("Sahih"), "best"), "imami-hasan": (N_("Hasan"), "good"),
            "muwaththaq": (N_("Muwaththaq"), "fair"), "imami-daif": (N_("Da'if"), "weak")}
# a word isnady-rs's window says of this dialog and the Python one does not (kept in the catalogs for it)
N_("The picture could not be copied here: save it and send the file.")
# what was chosen last, for the next hadith shared in this session
_KEPT = {"kind": "card", "size": "square", "content": "both", "part": "all", "bg": "dawn", "lang": "", "link": True}


def _tone(person: dict | None) -> str:
    """A narrator's knot on the chain, in the colour of his critic's rank (Ibn Hajar's twelve, the Imami four)."""
    v = (person or {}).get("verdicts") or []
    if not v:
        return "none"
    rank = v[0].get("rank")
    if v[0].get("rank_scheme") == "shia":
        rank = {1: 2, 2: 4, 3: 5, 4: 9}.get(rank)
    if not rank:
        return "none"
    return "best" if rank <= 3 else "good" if rank == 4 else "fair" if rank <= 6 else "weak" if rank <= 9 else "bad"


def hadith_for_share(result, chains: list | None, people: dict | None, verdict: dict | None, book: str,
                     folded: list | None = None) -> dict:
    """What the dialog needs of a hadith card: its texts, the words of the hadith without the chain, its grade and its
    first chain with the narrators named as the interface reads them."""
    from isnady.core import i18n
    from isnady.core import isnad as core_isnad
    from isnady.core import repeats
    from isnady.core.names import latin

    texts = [{"language": x.language, "text": repeats.strip_bare(x.text) if x.language == "Turkish" else x.text,
              "rtl": x.direction == "rtl"} for x in list(result.texts) + list(folded or [])]
    seen, unique = set(), []
    for x in texts:
        if x["language"] not in seen:
            seen.add(x["language"])
            unique.append(x)
    drawn = [c for c in (chains or []) if c.get("links")]
    first = drawn[0] if drawn else None
    arabic = next((x["text"] for x in unique if x["language"] == "Arabic"), "")
    matn = ""
    if arabic and first and first.get("raw"):
        head, rest = core_isnad.split_text(arabic, first["raw"])
        if head and rest.strip():
            matn = rest.strip(" ،,:.؛")
    code = i18n.language()
    chain = None
    if first:
        links = []
        for link in first["links"]:
            p = (people or {}).get(link.get("person_id"))
            if p:
                name = p.get("display_name") or link["raw_name"]
                if code not in ("ar", "fa", "ur", "ps", "ug"):
                    name = latin(name, "tr" if code in ("tr", "az") else "en") or core_isnad.short_name(link["raw_name"])
                parts = [tr("d. {year} AH", year=p["death_year_ah"]) if p.get("death_year_ah") else ""]
                v = (p.get("verdicts") or [None])[0]
                if v and v.get("phrase"):
                    parts.append(v["phrase"])
                links.append({"name": name, "sub": " · ".join(x for x in parts if x), "tone": _tone(p)})
            else:
                links.append({"name": core_isnad.short_name(link["raw_name"]), "sub": tr("Not identified"),
                              "tone": "none"})
        end = core_isnad.end_label(first) if first.get("reaches_prophet") or first.get("ends_with") else ""
        chain = {"book": book, "links": links, "end": end}
    grade = None
    codes = (verdict or {}).get("codes") or []
    if codes and codes[0] in GRADE_OF:
        label, tone = GRADE_OF[codes[0]]
        grade = {"label": tr(label), "tone": tone}
    # the Prophet's words its text gives (core.said, 0.8.60): the dialog opens on them (Bayram, 2027-01-02: "Paylaş da (hem
    # desktop hem mobil) de bu kısımları test et. Hata çıkmasın. Çünkü paylaştı bu yoktu. Bunu paylaşsın default olarak")
    from isnady.core import said as core_said

    words = core_said.of(result.texts, code)
    said = {"text": words.text, "rtl": words.direction == "rtl"} if words else None
    return {"id": result.hadith_id, "key": result.collection_key, "number": result.number, "book": book,
            "texts": unique, "matn": matn, "grade": grade, "chain": chain, "said": said}


class _Seg(QWidget):
    """A row of choices, one of them on."""

    def __init__(self, options: list[tuple[str, str]], current: str, changed) -> None:
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for value, label in options:
            b = QPushButton(label)
            b.setObjectName("ShareChip")
            b.setCheckable(True)
            b.setChecked(value == current)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c=False, v=value: changed(v))
            self.group.addButton(b)
            row.addWidget(b)
        row.addStretch(1)


class ShareDialog(QDialog):
    def __init__(self, parent: QWidget | None, hadith: dict | None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Share"))
        self.h = hadith
        self.c = dict(_KEPT)
        others = [x for x in (hadith or {}).get("texts", []) if x["language"] != "Arabic"]
        self.others = others
        if not any(x["language"] == self.c["lang"] for x in others):
            # the translation in the interface's language when the hadith has it, else the first one the card shows
            from isnady.core import i18n

            own = (i18n.LANGUAGES.get(i18n.language()) or ("", "", False))[1]
            mine = next((x for x in others if x["language"] == own), None)
            self.c["lang"] = (mine or (others[0] if others else {})).get("language", "")
        if not hadith:
            self.c["kind"] = "invite"
        elif self.c["kind"] == "chain" and not hadith.get("chain"):
            self.c["kind"] = "card"
        if self.c["part"] in ("pick", "said"):
            self.c["part"] = "all"
        if hadith and hadith.get("said"):
            self.c["part"] = "said"
        self.pick = {"ar": "", "tr": ""}
        self.image: QImage | None = None
        self._redraw = QTimer(self, singleShot=True, interval=40)
        self._redraw.timeout.connect(self._draw)
        self._picked = QTimer(self, singleShot=True, interval=350)
        self._picked.timeout.connect(self._draw)
        self._style()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 16)
        outer.setSpacing(12)
        body = QHBoxLayout()
        body.setSpacing(20)
        stage = QFrame()
        stage.setObjectName("ShareStage")
        sbox = QVBoxLayout(stage)
        sbox.setContentsMargins(14, 14, 14, 14)
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setFixedSize(440, 460)
        sbox.addWidget(self.preview)
        body.addWidget(stage, 0, Qt.AlignmentFlag.AlignTop)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setMinimumWidth(480)
        body.addWidget(self.scroll, 1)
        outer.addLayout(body, 1)

        foot = QHBoxLayout()
        self.said = QLabel("")
        self.said.setObjectName("Caption")
        foot.addWidget(self.said, 1)
        copy_text = QPushButton(tr("Copy the text"))
        copy_text.clicked.connect(self._copy_text)
        self.copy_pic = QPushButton(tr("Copy the picture"))
        self.copy_pic.clicked.connect(self._copy_picture)
        self.save = QPushButton(tr("Save the picture…"))
        self.save.setDefault(True)
        self.save.clicked.connect(self._save)
        close = QPushButton(tr("Close"))
        close.clicked.connect(self.reject)
        for b in (copy_text, self.copy_pic, self.save, close):
            foot.addWidget(b)
        outer.addLayout(foot)
        self.resize(1020, 640)
        self._build()

    # ---------------------------------------------------------------- looks
    def _style(self) -> None:
        t = theme.current()
        self.setStyleSheet(f"""
            QFrame#ShareStage {{ background: {t.window}; border: 1px solid {t.border}; border-radius: 14px; }}
            QLabel#ShareLabel {{ color: {t.muted}; font-weight: 600; }}
            QPushButton#ShareChip {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                border-radius: 14px; padding: 5px 13px; }}
            QPushButton#ShareChip:hover {{ border-color: {t.lapis}; }}
            QPushButton#ShareChip:checked {{ background: {t.lapis_soft}; color: {t.lapis}; border: 1px solid {t.lapis};
                font-weight: 600; }}
            QToolButton#ShareBg {{ background: transparent; border: 2px solid transparent; border-radius: 12px;
                padding: 2px; }}
            QToolButton#ShareBg:hover {{ border-color: {t.border}; }}
            QToolButton#ShareBg:checked {{ border-color: {t.gold}; }}
            QTextEdit#SharePick {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 10px;
                padding: 6px; }}
        """)

    def _row(self, label: str, widget: QWidget, hint: str = "") -> None:
        box = QVBoxLayout()
        box.setSpacing(6)
        name = QLabel(label)
        name.setObjectName("ShareLabel")
        box.addWidget(name)
        box.addWidget(widget)
        if hint:
            h = QLabel(hint)
            h.setObjectName("Caption")
            h.setWordWrap(True)
            box.addWidget(h)
        self.form.addLayout(box)

    # ---------------------------------------------------------------- the choices
    def _set(self, key: str, value, rebuild: bool = True) -> None:
        self.c[key] = value
        _KEPT.update({k: v for k, v in self.c.items() if k != "part" or v not in ("pick", "said")})
        if rebuild:
            self._build()
        else:
            self._redraw.start()

    def _build(self) -> None:
        # the choices drawn again on a page of their own (the old one goes with setWidget)
        at = self.scroll.verticalScrollBar().value() if self.scroll.widget() else 0
        controls = QWidget()
        self.form = QVBoxLayout(controls)
        self.form.setContentsMargins(0, 0, 10, 0)
        self.form.setSpacing(14)
        h, c = self.h, self.c
        if h:
            kinds = [("card", tr("Picture"))] + ([("chain", tr("Chain"))] if h.get("chain") else []) \
                + [("invite", tr("Invite"))]
            self._row(tr("Share"), _Seg(kinds, c["kind"], lambda v: self._set("kind", v)))
        textual = bool(h) and c["kind"] == "card"
        if textual:
            parts = ([("said", tr("The Prophet's words"))] if h.get("said") else []) + [("all", tr("Whole"))] \
                + ([("matn", tr("Without the chain"))] if h.get("matn") else []) + [("pick", tr("A part I mark"))]
            if c["part"] not in [p for p, _ in parts]:
                c["part"] = "all"
            self._row(tr("Length"), _Seg(parts, c["part"], lambda v: self._set("part", v)))
            if c["part"] == "pick":
                self._pick_boxes()
            contents = [("both", tr("Arabic + translation")), ("tr", tr("Translation")), ("ar", tr("Arabic"))]
            if c["part"] != "said":
                self._row(tr("Show"), _Seg(contents, c["content"], lambda v: self._set("content", v)))
            if c["part"] != "said" and c["content"] != "ar" and len(self.others) > 1:
                combo = QComboBox()
                for x in self.others:
                    combo.addItem(tr(x["language"]), x["language"])
                combo.setCurrentIndex(max(0, combo.findData(c["lang"])))
                combo.currentIndexChanged.connect(lambda _i, cb=combo: self._set("lang", cb.currentData()))
                self._row(tr("Translation"), combo)
        sizes = QWidget()
        grid = QGridLayout(sizes)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(6)
        group = QButtonGroup(sizes)
        for i, (value, label, ratio, _fits) in enumerate(share_card.SIZE_NAMES):
            b = QPushButton(f"{tr(label)}  {ratio}")
            b.setObjectName("ShareChip")
            b.setCheckable(True)
            b.setChecked(value == c["size"])
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c=False, v=value: self._set("size", v))
            group.addButton(b)
            grid.addWidget(b, i // 3, i % 3)
        fits = next((f for v, _l, _r, f in share_card.SIZE_NAMES if v == c["size"]), "")
        self._row(tr("Size"), sizes, tr("Fits: {w}", w=fits))
        bgs = QWidget()
        g2 = QGridLayout(bgs)
        g2.setContentsMargins(0, 0, 0, 0)
        g2.setSpacing(4)
        group2 = QButtonGroup(bgs)
        self._bg_buttons = []
        for i, bg in enumerate(share_card.BACKGROUNDS):
            b = QToolButton()
            b.setObjectName("ShareBg")
            b.setCheckable(True)
            b.setChecked(bg["id"] == c["bg"])
            b.setToolTip(tr(bg["name"]))
            b.setIconSize(QSize(56, 56))
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c=False, v=bg["id"]: self._set("bg", v, rebuild=False))
            group2.addButton(b)
            g2.addWidget(b, i // 7, i % 7)
            self._bg_buttons.append((b, bg["id"]))
        self._row(tr("Background"), bgs)
        QTimer.singleShot(0, self._thumbs)
        if h:
            link = QCheckBox(tr("Add the link to isnady to the words"))
            link.setChecked(bool(c["link"]))
            link.toggled.connect(lambda on: self._set("link", on, rebuild=False))
            self.form.addWidget(link)
        self.form.addStretch(1)
        self.scroll.setWidget(controls)
        QTimer.singleShot(0, lambda: self.scroll.verticalScrollBar().setValue(at))
        self._redraw.start()

    def _thumbs(self) -> None:
        """The small backgrounds, drawn once a session."""
        cache = _THUMBS
        for b, bid in getattr(self, "_bg_buttons", []):
            try:
                if bid not in cache:
                    cache[bid] = QPixmap.fromImage(share_card.thumb(bid, 112))
                b.setIcon(QIcon(cache[bid]))
            except RuntimeError:        # the row was built again meanwhile
                return

    def _pick_boxes(self) -> None:
        h, c = self.h, self.c
        box = QWidget()
        lay = QVBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        hint = QLabel(tr("Mark the words you want to share: select them with the mouse."))
        hint.setObjectName("Caption")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        arabic = next((x["text"] for x in h["texts"] if x["language"] == "Arabic"), "")
        trans = next((x["text"] for x in self.others if x["language"] == c["lang"]), "")

        def editor(text: str, rtl: bool, which: str) -> QTextEdit:
            e = QTextEdit()
            e.setObjectName("SharePick")
            e.setReadOnly(True)
            e.setPlainText(text)
            e.setMinimumHeight(110)
            if rtl:
                e.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
                e.setFont(theme.script_font("arabic", factor=0.8))
                opt = e.document().defaultTextOption()
                opt.setTextDirection(Qt.LayoutDirection.RightToLeft)
                opt.setAlignment(Qt.AlignmentFlag.AlignRight)
                e.document().setDefaultTextOption(opt)

            def picked() -> None:
                words = e.textCursor().selectedText().replace(" ", "\n").strip()
                if words:
                    self.pick[which] = words
                    self._picked.start()
            e.selectionChanged.connect(picked)
            return e
        if arabic and c["content"] != "tr":
            lay.addWidget(editor(arabic, True, "ar"))
        if trans and c["content"] != "ar":
            lay.addWidget(editor(trans, False, "tr"))
        clear = QPushButton(tr("Clear the mark"))
        clear.setObjectName("Link")
        clear.clicked.connect(lambda: (self.pick.update(ar="", tr=""), self._build()))
        row = QHBoxLayout()
        row.addWidget(clear)
        row.addStretch(1)
        lay.addLayout(row)
        self.form.addWidget(box)

    # ---------------------------------------------------------------- the card and the words
    def _texts(self) -> dict:
        h, c = self.h, self.c
        arabic = next((x["text"] for x in h["texts"] if x["language"] == "Arabic"), "")
        tr_text = next((x for x in self.others if x["language"] == c["lang"]), self.others[0] if self.others else None)
        if c["part"] == "matn" and h.get("matn"):
            arabic = h["matn"]
        translation = tr_text["text"] if tr_text else ""
        if c["part"] == "pick" and (self.pick["ar"] or self.pick["tr"]):
            arabic, translation = self.pick["ar"], self.pick["tr"]
        return {"arabic": arabic if c["content"] != "tr" else "",
                "translation": translation if c["content"] != "ar" else "",
                "rtl": bool(tr_text and tr_text["rtl"])}

    def spec(self) -> dict:
        h, c = self.h, self.c
        kind = "chain" if c["kind"] == "chain" else "invite" if c["kind"] == "invite" else "hadith"
        spec = {"kind": kind, "size": c["size"], "bg": c["bg"], "seed": 7 + ((h or {}).get("id") or 0) % 97,
                "footer": "isnady.net", "more": tr("Read on in isnady")}
        if h:
            s = self._texts()
            spec["hadith"] = {"arabic": s["arabic"], "translation": s["translation"], "rtl": s["rtl"],
                              "source": f"{h['book']} {h['number']}", "grade": h.get("grade")}
            if kind == "hadith" and c["part"] == "said" and h.get("said"):
                spec["hadith"]["said"] = {"label": tr("The Prophet ﷺ said"), "words": h["said"]["text"],
                                          "rtl": h["said"]["rtl"]}
            if kind == "chain":
                spec["chain"] = h.get("chain")
                spec["title"] = tr("Chain")
        if kind == "invite":
            spec["invite"] = {"title": "isnady", "line": tr("Read the hadith with their chains and narrators."),
                              "points": [tr("The six books and more, in Arabic and in your language"),
                                         tr("What the critics said of every narrator"), tr("Works offline")],
                              "store": tr("Get it on Google Play")}
        return spec

    def message(self) -> str:
        h, c = self.h, self.c
        if not h or c["kind"] == "invite":
            return tr("isnady: the hadith with their chains and narrators, in Arabic and in your language. {u}", u=SITE)
        s = self._texts()
        w = h.get("said") if c["part"] == "said" else None
        if w:
            parts = [tr("The Prophet ﷺ said") + ":\n" + (f"«{w['text']}»" if w["rtl"] else f"“{w['text']}”")]
        else:
            parts = [x for x in (s["arabic"], s["translation"]) if x]
        g = h.get("grade")
        parts.append(f"— {h['book']} {h['number']}" + (f" ({g['label']})" if g else ""))
        if c["link"]:
            parts.append(tr("Read with its chain and narrators in isnady: {u}", u=SITE))
        return "\n\n".join(parts)

    def _draw(self) -> None:
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.image = share_card.draw(self.spec())
        finally:
            QGuiApplication.restoreOverrideCursor()
        box = self.preview.size()
        ratio = self.devicePixelRatioF()
        pix = QPixmap.fromImage(self.image.scaled(int(box.width() * ratio), int(box.height() * ratio),
                                                  Qt.AspectRatioMode.KeepAspectRatio,
                                                  Qt.TransformationMode.SmoothTransformation))
        pix.setDevicePixelRatio(ratio)
        self.preview.setPixmap(pix)

    def _name(self) -> str:
        h = self.h
        if not h:
            return "isnady.png"
        safe = "".join(ch for ch in str(h["key"]) if ch.isalnum() or ch in "_-")
        num = "".join(ch for ch in str(h["number"]) if ch.isalnum())
        return f"isnady-{safe}-{num}.png"

    def _copy_text(self) -> None:
        QGuiApplication.clipboard().setText(self.message())
        self.said.setText(tr("Copied."))

    def _copy_picture(self) -> None:
        if self.image is None:
            self._draw()
        QGuiApplication.clipboard().setImage(self.image)
        self.said.setText(tr("Copied."))

    def _save(self) -> None:
        if self.image is None:
            self._draw()
        path, _ = QFileDialog.getSaveFileName(self, tr("Save the picture…"), str(Path.home() / self._name()),
                                              "PNG (*.png)")
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        if self.image.save(path, "PNG"):
            self.said.setText(tr("Saved: {path}", path=path))
        else:
            self.said.setText(tr("Could not save: {e}", e=path))


_THUMBS: dict[str, QPixmap] = {}


def open_share(parent: QWidget | None, hadith: dict | None) -> None:
    ShareDialog(parent, hadith).exec()
