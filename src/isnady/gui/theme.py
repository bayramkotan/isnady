"""Visual identity of isnady.

Drawn from illuminated hadith manuscripts: lapis blue for structure, gold for
the one thing that matters on a result page — the matched words, which are
"gilded". Arabic and translations are set in Amiri (bundled, SIL OFL), a naskh
in the Bulaq press tradition; interface chrome keeps the system font.

Both a light and a dark theme are defined; the system colour scheme decides,
and a change of scheme while the app runs is followed.
"""

from dataclasses import dataclass, replace
from pathlib import Path

from isnady import config

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory
from isnady.core.i18n import N_

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT_DIR = ASSETS / "fonts"
ICON_DIR = ASSETS / "icons"
READING_FAMILY = "Amiri"


@dataclass(frozen=True)
class Tokens:
    dark: bool
    window: str        # app background
    surface: str       # cards, inputs
    border: str
    ink: str           # main text
    muted: str         # secondary text
    lapis: str         # primary
    lapis_soft: str    # hover / selected backgrounds
    gold: str          # accent
    gilt: str          # matched-word background
    sidebar: str
    sidebar_ink: str
    sidebar_muted: str
    sidebar_selected: str
    pill: str
    # the feel of a theme beside its colours (UI-FRESH, Bayram 2026-10-27: "cocuklarin bile guzel bulacagi temalar,
    # araliklar"): its typefaces, how round its corners are, how much room its buttons and boxes have, and whether
    # the sections of the sidebar carry a sign. Every theme has the same measures and signs (Bayram, 2026-10-27: "mevcut temalarina da ayni olculeri ve ikonlari"); the older ones keep their typefaces.
    ui_family: str = ""            # the interface's typeface ("": the system's)
    heading_family: str = ""       # titles and the reading of translations ("": Amiri)
    roundness: float = 1.0         # every corner radius × this
    room: float = 1.0              # every padding × this
    nav_signs: bool = False        # a sign before each section of the sidebar
    latin_family: str = ""         # translations in Latin letters, while the reader has not chosen his own ("": Amiri)


LIGHT = Tokens(
    dark=False, window="#EEF1F5", surface="#FFFFFF", border="#D9DFE7", ink="#18212C", muted="#5B6878",
    lapis="#1D4777", lapis_soft="#E3EBF5", gold="#A47E24", gilt="#F2E2B3",
    sidebar="#14304F", sidebar_ink="#F1F4F8", sidebar_muted="#9DB0C6", sidebar_selected="#22466F",
    pill="#EDF1F6",
    roundness=1.6, room=1.2, nav_signs=True
)
DARK = Tokens(
    dark=True, window="#10151C", surface="#18202A", border="#2A3542", ink="#E4E9EF", muted="#8E9BAA",
    lapis="#7FAEE0", lapis_soft="#1F2C3B", gold="#D6B25E", gilt="#4B3C17",
    sidebar="#0B1522", sidebar_ink="#E4E9EF", sidebar_muted="#7D8FA5", sidebar_selected="#1A2D45",
    pill="#222C38",
    roundness=1.6, room=1.2, nav_signs=True
)

# Named themes (UI5). "light" and "dark" keep their keys (saved settings) and are the Lapis pair that "system"
# follows; the others are chosen by name. The user's colour edits (Preferences → Colours) belong to the Lapis pair.
PAPER = Tokens(
    dark=False, window="#F3EEE4", surface="#FFFCF6", border="#E2D8C8", ink="#2B241C", muted="#776A59",
    lapis="#8A3B1F", lapis_soft="#F1E2D4", gold="#A8792A", gilt="#F3DFAE",
    sidebar="#3A2A1E", sidebar_ink="#F6EEE3", sidebar_muted="#BCAA93", sidebar_selected="#55402E",
    pill="#EFE6D8",
    roundness=1.6, room=1.2, nav_signs=True
)
SLATE = Tokens(
    dark=False, window="#F5F6F8", surface="#FFFFFF", border="#E2E5EA", ink="#111827", muted="#646B78",
    lapis="#4338CA", lapis_soft="#ECEDFE", gold="#C2700A", gilt="#FCE7C2",
    sidebar="#FFFFFF", sidebar_ink="#111827", sidebar_muted="#646B78", sidebar_selected="#ECEDFE",
    pill="#F0F2F5",
    roundness=1.6, room=1.2, nav_signs=True
)
EMERALD = Tokens(
    dark=False, window="#EFF5F2", surface="#FFFFFF", border="#D3E2DB", ink="#13241D", muted="#58706A",
    lapis="#0F6E66", lapis_soft="#DCF0EA", gold="#B0741C", gilt="#F6E1B2",
    sidebar="#0B3B33", sidebar_ink="#EAF6F2", sidebar_muted="#93BCB1", sidebar_selected="#14544A",
    pill="#E7F1ED",
    roundness=1.6, room=1.2, nav_signs=True
)
MIDNIGHT = Tokens(
    dark=True, window="#0D1117", surface="#161B22", border="#2A313C", ink="#E6EDF3", muted="#8B949E",
    lapis="#5CC8BC", lapis_soft="#16302E", gold="#E3B341", gilt="#4A3A12",
    sidebar="#090C10", sidebar_ink="#E6EDF3", sidebar_muted="#7D8590", sidebar_selected="#18242C",
    pill="#21262D",
    roundness=1.6, room=1.2, nav_signs=True
)
CONTRAST = Tokens(
    dark=True, window="#000000", surface="#0B0B0B", border="#BDBDBD", ink="#FFFFFF", muted="#D4D4D4",
    lapis="#FFD400", lapis_soft="#2E2A00", gold="#FFD400", gilt="#5C4D00",
    sidebar="#000000", sidebar_ink="#FFFFFF", sidebar_muted="#D4D4D4", sidebar_selected="#262626",
    pill="#1A1A1A",
    roundness=1.6, room=1.2, nav_signs=True
)
# Friendlier themes (UI-FRESH): soft colours, round corners, more room, typefaces made for reading on a screen —
# Nunito (round and warm), Baloo 2 (playful titles), Lexend (made for easy reading); Amiri stays for the Arabic.
GARDEN = Tokens(
    dark=False, window="#FFF7F2", surface="#FFFFFF", border="#F3DCD3", ink="#2E2433", muted="#7B6E80",
    lapis="#D6457A", lapis_soft="#FDE6EE", gold="#E79A2E", gilt="#FFE6B3",
    sidebar="#FFEFF3", sidebar_ink="#3B2A3F", sidebar_muted="#8C7590", sidebar_selected="#FFD9E5",
    pill="#FBEDE6", ui_family="Nunito", heading_family="Baloo 2", roundness=1.7, room=1.25, nav_signs=True,
    latin_family="Nunito",
)
SKY = Tokens(
    dark=False, window="#EEF5FF", surface="#FFFFFF", border="#D6E4F7", ink="#1C2B44", muted="#5F7190",
    lapis="#2F74D9", lapis_soft="#DDEBFF", gold="#F29F2E", gilt="#FFE9B8",
    sidebar="#2F6CCB", sidebar_ink="#FFFFFF", sidebar_muted="#D4E4FF", sidebar_selected="#4A86E3",
    pill="#E8F0FC", ui_family="Nunito", heading_family="Nunito ExtraBold", roundness=1.6, room=1.2, nav_signs=True,
    latin_family="Nunito",
)
STARRY = Tokens(
    dark=True, window="#1A1730", surface="#25213F", border="#3A3460", ink="#F1EEFF", muted="#B1A9D6",
    lapis="#A493FF", lapis_soft="#342D5E", gold="#FFC76B", gilt="#5C4720",
    sidebar="#131027", sidebar_ink="#F1EEFF", sidebar_muted="#9D95C4", sidebar_selected="#2C2652",
    pill="#2E2950", ui_family="Lexend", heading_family="Baloo 2", roundness=1.6, room=1.2, nav_signs=True,
    latin_family="Lexend",
)
THEMES = {   # key: (name, description, tokens)
    "sky": (N_("Sky"), N_("Bright sky blue with sunny gold"), SKY),
    "starry": (N_("Starry Night"), N_("A gentle dark of lavender and stars"), STARRY),
    "garden": (N_("Rose Garden"), N_("Soft rose and cream, round and roomy"), GARDEN),
    "light": (N_("Lapis"), N_("Lapis and gold of illuminated manuscripts"), LIGHT),
    "dark": (N_("Lapis Night"), N_("The same, by night"), DARK),
    "paper": (N_("Paper"), N_("Warm cream and ink, for long reading"), PAPER),
    "slate": (N_("Slate"), N_("Quiet and modern, a light sidebar"), SLATE),
    "emerald": (N_("Emerald"), N_("Green and gold"), EMERALD),
    "midnight": (N_("Midnight"), N_("Deep dark with teal"), MIDNIGHT),
    "contrast": (N_("High Contrast"), N_("Black, white and yellow, for low vision"), CONTRAST),
}

# the sign of each section of the sidebar, for the themes that show them (nav_signs)
NAV_SIGNS = {"search": "🔎", "books": "📚", "narrators": "👥", "chains": "🔗", "scholars": "🎓", "companions": "🌿",
             "sira": "🕌", "sahifa": "📜", "genealogy": "🌳",
             "statistics": "📊", "bookmarks": "⭐", "learn": "💡"}

_current: Tokens = LIGHT
_SYSTEM_UI_FONT: QFont | None = None     # the platform's own UI font, before any user choice

# Ibn Hajar's twelve ranks, grouped for a small colour mark next to the verdict (the words themselves are
# always shown; the colour only helps the eye): Companions, praised, truthful, acceptable, weak, rejected.
RANK_COLORS = {
    "light": {1: "#A47E24", 2: "#2E7D4F", 3: "#2E7D4F", 4: "#1D4777", 5: "#1D4777", 6: "#8A6D1F", 7: "#8A6D1F",
              8: "#B4552D", 9: "#B4552D", 10: "#A33A3A", 11: "#A33A3A", 12: "#A33A3A"},
    "dark": {1: "#D6B25E", 2: "#6FC08F", 3: "#6FC08F", 4: "#7FAEE0", 5: "#7FAEE0", 6: "#D9B866", 7: "#D9B866",
             8: "#E08A64", 9: "#E08A64", 10: "#E07A7A", 11: "#E07A7A", 12: "#E07A7A"},
}


def rank_color(rank: int | None) -> str:
    return RANK_COLORS["dark" if _current.dark else "light"].get(rank or 0, _current.muted)


def current() -> Tokens:
    return _current


THEME_MODES = ("system",) + tuple(THEMES)
TEXT_SCALE_MIN, TEXT_SCALE_MAX, TEXT_SCALE_STEP = 0.8, 1.6, 0.1


def settings() -> QSettings:
    """Kept only to carry settings over from 0.0.4 and earlier (see migrate_qsettings)."""
    return QSettings("isnady", "isnady")


def migrate_qsettings() -> None:
    """0.0.4 and earlier kept theme and text size in QSettings; move them to settings.json once."""
    old = settings()
    for old_key, new_key in (("view/theme", "view.theme"), ("view/text_scale", "view.text_scale")):
        value = old.value(old_key)
        if value not in (None, "") and config.get(new_key) == config.DEFAULTS[new_key]:
            try:
                config.set(new_key, value)
            except config.ConfigError:
                pass
        old.remove(old_key)


def theme_mode() -> str:
    return config.get("view.theme")


def set_theme_mode(mode: str) -> None:
    config.set("view.theme", mode if mode in THEME_MODES else "system")


def text_scale() -> float:
    return float(config.get("view.text_scale"))


def set_text_scale(value: float) -> float:
    value = round(min(max(value, TEXT_SCALE_MIN), TEXT_SCALE_MAX), 2)
    config.set("view.text_scale", value)
    return value


# ------------------------------------------------------------ reading text by script
def script_font(script: str, bold: bool = False, factor: float = 1.0) -> QFont:
    """The reader's font for one script: family and size from the settings, times the text scale."""
    script = script if script in config.SCRIPTS else "latin"
    family = config.get(f"text.{script}.family")
    if script == "latin" and _current.latin_family and family == config.SCRIPTS["latin"][2]:
        family = _current.latin_family          # the theme's reading face while the default is untouched
    font = QFont(family) if family else QFont(QApplication.font())
    font.setPointSizeF(float(config.get(f"text.{script}.size")) * factor * text_scale())
    font.setBold(bold)
    return font


def font_css(font: QFont) -> str:
    """The font as style-sheet text. A widget with its own style sheet ignores setFont(),
    so any widget that also sets a colour through a style sheet must carry its font here."""
    weight = "700" if font.bold() else "400"
    return f"font-family: '{font.family()}'; font-size: {font.pointSizeF():.1f}pt; font-weight: {weight};"


def script_color(script: str) -> str:
    color = config.get(f"text.{script}.color") if script in config.SCRIPTS else ""
    return color or _current.ink


def script_line_height(script: str) -> int:
    return int(config.get(f"text.{script}.line_height")) if script in config.SCRIPTS else 115


def load_fonts() -> bool:
    """Every typeface bundled (SIL OFL): Amiri for the Arabic, and those the themes ask for."""
    ok = False
    for path in sorted(FONT_DIR.glob("*.ttf")):
        if QFontDatabase.addApplicationFont(str(path)) != -1:
            ok = ok or path.name.startswith("Amiri")
    return ok


def reading_font(point_size: float, bold: bool = False, scaled: bool = False) -> QFont:
    """The theme's heading face (Amiri by default) at the given size, Amiri still for any Arabic in it; scaled=True
    applies the reader's text size (View menu)."""
    font = QFont(READING_FAMILY)
    # always two families, the theme's face then Amiri: so a new theme can find these headings and change their face
    # (_refont), and never an Arabic text set in Amiri alone
    font.setFamilies([_current.heading_family or READING_FAMILY, READING_FAMILY])
    font.setPointSizeF(point_size * (text_scale() if scaled else 1.0))
    font.setBold(bold)
    return font


def _is_dark_scheme() -> bool:
    hints = QGuiApplication.styleHints()
    scheme = getattr(hints, "colorScheme", None)
    if scheme is not None:
        return hints.colorScheme() == Qt.ColorScheme.Dark
    return QGuiApplication.palette().color(QPalette.ColorRole.Window).lightness() < 128


def _palette(t: Tokens) -> QPalette:
    p = QPalette()
    role = QPalette.ColorRole
    p.setColor(role.Window, QColor(t.window))
    p.setColor(role.WindowText, QColor(t.ink))
    p.setColor(role.Base, QColor(t.surface))
    p.setColor(role.AlternateBase, QColor(t.window))
    p.setColor(role.Text, QColor(t.ink))
    p.setColor(role.Button, QColor(t.surface))
    p.setColor(role.ButtonText, QColor(t.ink))
    p.setColor(role.Highlight, QColor(t.lapis))
    p.setColor(role.HighlightedText, QColor(t.surface if not t.dark else t.window))
    p.setColor(role.ToolTipBase, QColor(t.surface))
    p.setColor(role.ToolTipText, QColor(t.ink))
    p.setColor(role.PlaceholderText, QColor(t.muted))
    p.setColor(role.Link, QColor(t.lapis))
    for group in (QPalette.ColorGroup.Disabled,):
        p.setColor(group, role.Text, QColor(t.muted))
        p.setColor(group, role.WindowText, QColor(t.muted))
        p.setColor(group, role.ButtonText, QColor(t.muted))
    return p


def _icon(name: str, t: Tokens) -> str:
    return (ICON_DIR / f"{name}-{'dark' if t.dark else 'light'}.svg").as_posix()


def stylesheet(t: Tokens) -> str:
    sheet = _sheet(t)
    if t.nav_signs:              # the sections with their signs, a little larger
        sheet += "\n    QListWidget#Nav {{ font-size: 10.5pt; }}\n".replace("{{", "{").replace("}}", "}")
    if t.roundness == 1.0 and t.room == 1.0:
        return sheet
    import re

    def radius(m):
        # a radius larger than half the box is not drawn at all by Qt (the corners turn square): the pills (12px
        # and more, already half their height) keep theirs, the smaller ones grow up to 12px
        r = int(m.group(1))
        return f"border-radius: {max(0, min(round(r * t.roundness), max(r, 12)))}px"

    def padding(m):
        parts = [f"{round(int(n) * t.room)}px" for n in re.findall(r"(\d+)px", m.group(1))]
        return "padding: " + " ".join(parts) + ";"

    sheet = re.sub(r"border-radius:\s*(\d+)px", radius, sheet)
    return re.sub(r"padding:\s*((?:\d+px\s*)+);", padding, sheet)


def _mix(a: str, b: str, share: float) -> str:
    """Colour b laid over a at this share (0 … 1): the paper of the Arabic leaf, its edge (0.8.40)."""
    x, y = QColor(a), QColor(b)
    return QColor(round(x.red() + (y.red() - x.red()) * share), round(x.green() + (y.green() - x.green()) * share),
                  round(x.blue() + (y.blue() - x.blue()) * share)).name()


def _sheet(t: Tokens) -> str:
    chevron, check, up, down = _icon("chevron", t), _icon("check", t), _icon("up", t), _icon("down", t)
    return f"""
    QMainWindow, QWidget#Page {{ background: {t.window}; }}
    QMenuBar {{ background: {t.window}; color: {t.ink}; border-bottom: 1px solid {t.border}; padding: 2px 6px; }}
    QMenuBar::item {{ background: transparent; padding: 5px 10px; border-radius: 5px; }}
    QMenuBar::item:selected {{ background: {t.lapis_soft}; }}
    QMenu {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; padding: 6px 0; }}
    QMenu::item {{ padding: 6px 28px 6px 26px; }}
    QMenu::item:selected {{ background: {t.lapis_soft}; color: {t.ink}; }}
    QMenu::item:disabled {{ color: {t.muted}; }}
    QMenu::separator {{ height: 1px; background: {t.border}; margin: 5px 12px; }}
    QMenu::indicator {{ width: 14px; height: 14px; left: 7px; }}
    QDialog {{ background: {t.window}; }}
    QToolTip {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; padding: 4px 6px; }}

    /* sidebar */
    QFrame#Sidebar {{ background: {t.sidebar}; border: none; border-right: 1px solid {t.border if not t.dark and t.sidebar.upper() == t.surface.upper() else t.sidebar}; }}
    QLabel#Wordmark {{ color: {t.sidebar_ink}; }}
    QLabel#WordmarkArabic {{ color: {t.gold}; }}
    QLabel#SidebarFooter {{ color: {t.sidebar_muted}; font-size: 8.5pt; }}
    QPushButton#SidebarBrand {{ background: transparent; border: none; border-radius: 6px; color: {t.sidebar_muted};
                                font-size: 8.5pt; padding: 3px 6px; text-align: left; }}
    QPushButton#SidebarBrand:hover {{ background: {t.sidebar_selected}; color: {t.sidebar_ink}; }}
    QListWidget#Nav {{ background: transparent; border: none; outline: none; color: {t.sidebar_ink}; }}
    QListWidget#Nav::item {{ padding-left: 16px; margin: 2px 12px; border-radius: 8px; color: {t.sidebar_muted}; }}
    QListWidget#Nav::item:hover {{ background: {t.sidebar_selected}; color: {t.sidebar_ink}; }}
    QListWidget#Nav::item:selected {{ background: {t.sidebar_selected}; color: {t.sidebar_ink};
                                      border-left: 3px solid {t.gold}; }}

    /* inputs */
    QLineEdit#SearchField {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                             border-radius: 10px; padding: 10px 14px; font-size: 12.5pt; }}
    QLineEdit#SearchField:focus {{ border: 2px solid {t.lapis}; padding: 9px 13px; }}
    QComboBox#SearchKind {{ background: {t.lapis_soft}; color: {t.lapis}; border: 1px solid {t.lapis_soft};
                            border-radius: 10px; padding: 10px 14px; font-size: 11pt; font-weight: 600; }}
    QComboBox#SearchKind:hover {{ border-color: {t.lapis}; }}
    QComboBox#SearchKind::drop-down {{ border: none; width: 26px; }}
    QPushButton#Primary {{ background: {t.lapis}; color: {t.surface if not t.dark else t.window}; border: none;
                           border-radius: 10px; padding: 10px 22px; font-weight: 600; font-size: 11pt; }}
    QPushButton#Primary:hover {{ background: {t.gold}; }}
    QPushButton#Primary:disabled {{ background: {t.border}; color: {t.muted}; }}
    QCheckBox:disabled {{ color: {t.muted}; }}
    QListWidget#NarratorList {{ background: transparent; border: none; outline: none; }}
    QLabel#RowLatin {{ color: {t.lapis}; font-weight: 600; }}
    QPushButton#Chip {{ background: {t.lapis_soft}; color: {t.lapis}; border: none; border-radius: 13px;
                       padding: 5px 12px; font-weight: 600; }}
    QPushButton#Chip:hover {{ background: {t.lapis}; color: {t.surface}; }}
    QPushButton#Segment {{ background: {t.surface}; color: {t.muted}; border: 1.5px solid {t.border};
                          border-radius: 8px; padding: 5px 14px; font-weight: 600; }}
    QPushButton#Segment:checked {{ background: {t.lapis}; color: {t.surface}; border-color: {t.lapis}; }}
    QLabel#FilterTitle {{ color: {t.muted}; font-size: 8.5pt; font-weight: 600; letter-spacing: 0.3px; }}
    QComboBox#FilterCombo {{ background: {t.surface}; color: {t.ink}; border: 1.5px solid {t.muted};
                            border-radius: 9px; padding: 7px 12px; min-height: 22px; font-weight: 600; }}
    QComboBox#FilterCombo:hover {{ border-color: {t.lapis}; }}
    QComboBox#FilterCombo[active="true"] {{ background: {t.lapis_soft}; border: 1.5px solid {t.lapis}; color: {t.lapis}; }}
    QComboBox#FilterCombo::drop-down {{ border: none; width: 28px; }}
    QTreeWidget#Contents {{ background: transparent; border: none; outline: none; color: {t.ink}; }}
    QTreeWidget#Contents::item {{ padding: 4px 2px; }}
    QTreeWidget#Contents::item:selected {{ background: {t.lapis_soft}; color: {t.ink}; }}
    QLabel#RowTitle {{ color: {t.ink}; font-weight: 700; }}
    QFrame#Help {{ background: {t.lapis_soft}; border-radius: 10px; }}
    QListWidget#NarratorList::item {{ border-bottom: 1px solid {t.border}; }}
    QListWidget#NarratorList::item:selected {{ background: {t.lapis_soft}; }}
    QListWidget#NarratorList::item:hover {{ background: {t.lapis_soft}; }}
    QCheckBox::indicator:disabled {{ background: {t.window}; border-color: {t.border}; }}
    QPushButton#Quiet {{ background: {t.surface}; color: {t.lapis}; border: 1px solid {t.border};
                         border-radius: 8px; padding: 7px 16px; }}
    QPushButton#Quiet:hover {{ border-color: {t.lapis}; }}
    QPushButton#Example {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                           border-radius: 17px; padding: 0 16px; min-height: 34px; }}
    QPushButton#Example:hover {{ border-color: {t.gold}; color: {t.gold}; }}
    QComboBox {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 7px;
                 padding: 5px 10px; min-height: 18px; combobox-popup: 0; }}
    QComboBox:hover {{ border-color: {t.lapis}; }}
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QComboBox QAbstractItemView {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                                   selection-background-color: {t.lapis_soft}; selection-color: {t.ink}; outline: 0; }}
    QComboBox QAbstractItemView::item {{ padding: 5px 10px; }}
    QPushButton#BookPicker {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 7px;
                              padding: 5px 12px; min-height: 18px; text-align: left; font-weight: normal; }}
    QPushButton#BookPicker:hover {{ border-color: {t.lapis}; }}
    QPushButton#BookPicker[active="true"] {{ background: {t.lapis_soft}; border-color: {t.lapis}; color: {t.lapis}; }}
    QComboBox::down-arrow {{ image: url("{chevron}"); width: 12px; height: 12px; }}
    QComboBox QAbstractItemView {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                                   selection-background-color: {t.lapis_soft}; selection-color: {t.ink}; }}
    QCheckBox {{ color: {t.ink}; spacing: 7px; }}
    QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {t.border}; border-radius: 4px;
                            background: {t.surface}; }}
    QCheckBox::indicator:hover {{ border-color: {t.lapis}; }}
    QCheckBox::indicator:checked {{ background: {t.lapis}; border-color: {t.lapis}; image: url("{check}"); }}
    QLabel#FilterLabel {{ color: {t.muted}; }}
    QLabel#Summary {{ color: {t.muted}; }}

    /* results */
    QScrollArea#Results, QWidget#ResultsBody {{ background: {t.window}; border: none; }}
    QFrame#Card {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 18px; }}
    QFrame#PersonCard {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 18px; }}
    QFrame#ArabicLeaf {{ background: {_mix(t.surface, t.gold, 0.07)}; border: 1px solid {_mix(t.surface, t.gold, 0.28)};
                        border-radius: 12px; }}
    QFrame#PersonCard:hover {{ border: 1px solid {t.lapis}; background: {t.lapis_soft}; }}
    QFrame#PersonCard QLabel {{ background: transparent; }}
    QFrame#PersonCard QLabel#Tag {{ background: {t.lapis_soft}; color: {t.lapis}; border: 1px solid {t.lapis};
                                   border-radius: 8px; padding: 1px 9px; font-size: 8.5pt; font-weight: 600; }}
    QFrame#Card QLabel#Tag {{ background: {t.lapis_soft}; color: {t.lapis}; border: 1px solid {t.lapis};
                             border-radius: 8px; padding: 1px 9px; font-size: 8.5pt; font-weight: 600; }}
    QLabel#TagGold {{ background: transparent; color: {t.gold}; border: 1px solid {t.gold};
                      border-radius: 8px; padding: 1px 9px; font-size: 8.5pt; font-weight: 600; }}
    QLabel#TagMuted {{ background: transparent; color: {t.muted}; border: 1px solid {t.border};
                       border-radius: 8px; padding: 1px 9px; font-size: 8.5pt; }}
    QLabel#CardTitle {{ color: {t.ink}; }}
    QLabel#CardNumber {{ color: {t.muted}; }}
    QLabel#Pill {{ background: {t.pill}; color: {t.ink}; border: 1px solid {t.pill}; border-radius: 7px;
                   padding: 2px 10px; font-size: 8.5pt; }}
    QLabel#ArabicText {{ color: {t.ink}; }}
    QFrame#Translation {{ border: none; border-left: 3px solid {t.gold}; background: transparent; }}
    /* the Prophet's words at the head of a card (0.8.60): a gilt-washed leaf, a gold rule where the words start */
    QFrame#SaidPanel, QFrame#SaidPanelRtl {{ background: {_mix(t.surface, t.gold, 0.085)};
                        border: 1px solid {_mix(t.surface, t.gold, 0.22)}; border-radius: 14px; }}
    QFrame#SaidPanel {{ border-left: 4px solid {t.gold}; }}
    QFrame#SaidPanelRtl {{ border-right: 4px solid {t.gold}; }}
    QFrame#SaidPanel:hover, QFrame#SaidPanelRtl:hover {{ background: {_mix(t.surface, t.gold, 0.13)}; }}
    QFrame#SaidPanel QLabel, QFrame#SaidPanelRtl QLabel {{ background: transparent; border: none; }}
    QLabel#SaidWho {{ color: {t.gold}; }}
    QPushButton#SaidShare {{ color: {t.gold}; background: {_mix(t.surface, t.gold, 0.16)}; border: 1px solid {_mix(t.surface, t.gold, 0.32)};
                        border-radius: 14px; padding: 4px 14px; font-weight: 600; }}
    QPushButton#SaidShare:hover {{ background: {_mix(t.surface, t.gold, 0.26)}; }}
    QLabel#TranslationText {{ color: {t.ink}; }}
    QLabel#Caption {{ color: {t.muted}; font-size: 8.5pt; }}

    /* preferences */
    QTabWidget::pane {{ border: none; }}
    QTabBar::tab {{ background: transparent; color: {t.muted}; padding: 8px 16px; border: none;
                    border-bottom: 2px solid transparent; }}
    QTabBar::tab:selected {{ color: {t.ink}; border-bottom: 2px solid {t.gold}; }}
    QTabBar::tab:hover {{ color: {t.ink}; }}
    QSpinBox, QDoubleSpinBox, QFontComboBox {{ background: {t.surface}; color: {t.ink};
        border: 1px solid {t.border}; border-radius: 7px; padding: 4px 8px; min-height: 20px; }}
    QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {t.lapis}; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border; subcontrol-position: top right;
        width: 20px; border: none; background: transparent; }}
    QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border;
        subcontrol-position: bottom right; width: 20px; border: none; background: transparent; }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{up}"); width: 10px; height: 10px; }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{down}"); width: 10px; height: 10px; }}

    QProgressBar {{ background: {t.lapis_soft}; border: none; border-radius: 3px; }}
    QProgressBar::chunk {{ background: {t.gold}; border-radius: 3px; }}
    QLineEdit {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 7px;
                 padding: 5px 8px; }}
    QLineEdit:focus {{ border-color: {t.lapis}; }}
    QLineEdit#Find {{ border-radius: 10px; padding: 8px 12px; }}

    /* a table of books: the Chains' overview (PERF4) */
    QTableWidget#BookTable {{ background: {t.surface}; alternate-background-color: {t.window}; color: {t.ink};
                              border: 1px solid {t.border}; border-radius: 12px; padding: 4px; outline: 0;
                              selection-background-color: {t.lapis_soft}; selection-color: {t.ink}; }}
    QTableWidget#BookTable::item {{ padding: 0 12px; border: none; }}
    QTableWidget#BookTable::item:hover {{ background: {t.lapis_soft}; }}
    QTableWidget#BookTable QHeaderView::section {{ background: {t.surface}; color: {t.muted}; border: none;
                                                   border-bottom: 1px solid {t.border}; padding: 9px 12px;
                                                   font-weight: 600; }}

    /* chains */
    QLabel#ChainChip {{ background: {t.lapis_soft}; color: {t.ink}; border: 1px solid {t.lapis_soft};
                        border-radius: 8px; padding: 1px 9px; }}
    QLabel#ChainChipProphet {{ background: {t.gilt}; color: {t.ink}; border: 1px solid {t.gold};
                               border-radius: 8px; padding: 1px 9px; }}
    QLabel#ChainChipCompiler {{ background: transparent; color: {t.ink}; border: 1px solid {t.lapis};
                                border-radius: 8px; padding: 1px 9px; }}
    QLabel#ChainArrow {{ color: {t.muted}; padding: 0 1px; }}
    QPushButton#SidebarNotice {{ background: transparent; color: {t.gold}; border: 1px solid {t.gold};
        border-radius: 8px; padding: 6px 10px; margin: 0 18px 8px 18px; text-align: left; font-weight: 600; }}
    QPushButton#SidebarNotice:hover {{ background: {t.sidebar_selected}; }}
    QPushButton#SidebarLang {{ background: transparent; color: {t.sidebar_ink}; border: 1px solid {t.sidebar_selected};
        border-radius: 8px; padding: 5px 10px; text-align: left; font-size: 9pt; }}
    QPushButton#SidebarLang:hover {{ background: {t.sidebar_selected}; }}
    QFrame#Tile {{ background: {t.window}; border: none; border-radius: 10px; }}
    QListWidget#StatsRail {{ background: transparent; border: none; outline: none; }}
    QListWidget#StatsRail::item {{ color: {t.muted}; padding: 6px 12px; margin: 1px 0; border-radius: 9px;
                                   border-left: 3px solid transparent; }}
    QListWidget#StatsRail::item:hover {{ background: {t.lapis_soft}; color: {t.ink}; }}
    QListWidget#StatsRail::item:selected {{ background: {t.surface}; color: {t.ink}; border-left: 3px solid {t.gold}; }}
    /* no ::menu-indicator rule for SidebarLang: any such rule makes Qt drop the button's padding, and the text
       stood against the left edge (Bayram 2026-10-28: "butonlar tuhaf duruyor") */
    QLabel#ChainChipUnknown {{ background: transparent; color: {t.muted}; border: 1px dashed {t.border};
                               border-radius: 8px; padding: 1px 9px; }}
    QLabel#NodeFacts {{ color: {t.muted}; font-size: 9pt; }}
    QLabel#NodeVerdict {{ color: {t.ink}; }}
    QLabel#NodeUnknown {{ color: {t.muted}; font-size: 9pt; font-style: italic; }}
    QFrame#Node {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 10px; }}
    QFrame#NodeProphet {{ background: {t.gilt}; border: 1px solid {t.gold}; border-radius: 10px; }}
    QLabel#NodeTerm {{ color: {t.gold}; font-size: 9pt; }}
    QLabel#NodeTell {{ color: {t.muted}; font-size: 9pt; }}
    QLabel#NodeName {{ color: {t.ink}; }}
    QLabel#StatValue {{ color: {t.lapis}; font-size: 20pt; font-weight: 700; }}
    QPushButton#Link {{ background: transparent; color: {t.lapis}; border: none; padding: 2px 4px;
                        font-weight: 600; }}
    QPushButton#Link:hover {{ color: {t.gold}; }}
    QLineEdit#NumberField {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                             border-radius: 7px; padding: 5px 10px; }}
    QLineEdit#NumberField:focus {{ border-color: {t.lapis}; }}
    QPushButton#Quiet:disabled {{ color: {t.muted}; border-color: {t.border}; border-style: dashed; }}

    /* start and placeholder pages */
    QLabel#Hero {{ color: {t.ink}; }}
    QLabel#HeroArabic {{ color: {t.gold}; }}
    QLabel#Lead {{ color: {t.muted}; font-size: 11pt; }}
    QLabel#ChainCount {{ color: {t.lapis}; font-weight: 700; }}
    QLabel#ChainWords {{ color: {t.muted}; padding: 0 2px; }}
    QLabel#ChainWord {{ color: {t.muted}; font-size: 8.5pt; }}
    QLabel#ChainSection {{ color: {t.ink}; font-weight: 700; font-size: 11pt; margin-top: 4px; }}
    QLabel#PageTitle {{ color: {t.ink}; }}

    QScrollBar:vertical {{ background: transparent; width: 11px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {t.border}; border-radius: 4px; min-height: 36px; }}
    QScrollBar::handle:vertical:hover {{ background: {t.muted}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    QStatusBar {{ background: {t.window}; color: {t.muted}; }}
    """


def chosen(mode: str | None = None) -> Tokens:
    """The colours the saved settings ask for, not applied (default: the saved theme)."""
    mode = mode or theme_mode()
    if mode in THEMES:
        base = THEMES[mode][2]
    else:                               # "Follow system": Sky by day, Starry Night by night (UI-FRESH)
        base = STARRY if _is_dark_scheme() else SKY
    if base in (LIGHT, DARK):           # the user's own colours belong to the Lapis pair
        which = "dark" if base.dark else "light"
        overrides = {token: config.get(f"colors.{which}.{token}") for token in config.COLOR_TOKENS}
        return replace(base, **{k: v for k, v in overrides.items() if v})
    return base


def restyles(app: QApplication) -> bool:
    """Would applying the saved settings give the application another style sheet (every widget styled again)?"""
    return app.styleSheet() != stylesheet(chosen())


def apply(app: QApplication, mode: str | None = None) -> Tokens:
    """Apply the chosen theme (system, light or dark; default: the saved choice)."""
    global _current, _SYSTEM_UI_FONT
    if _SYSTEM_UI_FONT is None:
        _SYSTEM_UI_FONT = QFont(app.font())
    if "Fusion" in QStyleFactory.keys() and app.style().name().lower() != "fusion":
        app.setStyle("Fusion")          # once: setting a style again restyles every widget (UI5-P)
    _current = chosen(mode)
    family, size = config.get("ui.family"), float(config.get("ui.size"))
    family = family or _current.ui_family            # the user's own choice first, then the theme's face
    ui_font = QFont(family) if family else QFont(_SYSTEM_UI_FONT or app.font())
    if family and not size:
        ui_font.setPointSizeF((_SYSTEM_UI_FONT or app.font()).pointSizeF() + 0.5)
    if size:
        ui_font.setPointSizeF(size)
    if app.font() != ui_font:
        app.setFont(ui_font)
    # only what changed (2026-12-17: "çok yavaş … ayarları çekerken bir şey değiştirirken"): a new style sheet makes
    # Qt style every widget again, the Preferences window's hundreds too (3–4 s); a reading-text size, a voice or a
    # language leaves the sheet as it was
    palette = _palette(_current)
    if app.palette() != palette:
        app.setPalette(palette)
    sheet = stylesheet(_current)
    if app.styleSheet() != sheet:
        app.setStyleSheet(sheet)
    _refont(app)
    return _current


def _refont(app: QApplication) -> None:
    """The headings drawn before a change of theme take the new theme's face (Bayram 2026-10-28: "Temalar
    calismiyor" — the wordmark, the titles and the example words kept the old face until isnady was opened again).
    A heading is a font of reading_font(): two families, the second Amiri."""
    face = _current.heading_family or READING_FAMILY
    for w in app.allWidgets():
        if not w.testAttribute(Qt.WidgetAttribute.WA_SetFont):
            continue                    # it takes its parent's font; the parent is changed
        f = w.font()
        families = f.families()
        if len(families) == 2 and families[1] == READING_FAMILY and families[0] != face:
            f.setFamilies([face, READING_FAMILY])
            w.setFont(f)
