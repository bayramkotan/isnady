"""Regenerate the README screenshots in assets/screenshots/.

Needs a database imported from isnady-data with, at least, Sahih al-Bukhari, Sunan Abi Dawud (Arabic, Turkish,
English), al-Kafi of al-Kulayni, Ibn Hajar's Taqrib and al-Najashi's Rijal, and a few of the works beyond the hadith
collections (al-Du'a' of al-Tabarani on the shelf of zuhd). Run from the repository root:

    python tools/make_screenshots.py

On a machine without a display, set QT_QPA_PLATFORM=offscreen first.
"""

from pathlib import Path

from PySide6.QtCore import QEvent, QEventLoop, Qt, QTimer
from PySide6.QtWidgets import QApplication, QFrame, QPushButton, QTabWidget

app = QApplication([])
from isnady.core import log  # noqa: E402

log.setup("window")                                 # the log shown at the end (log.png) holds this run
from isnady.gui import theme  # noqa: E402

theme.load_fonts()
theme.apply(app, "light")
from isnady.core import language, repositories  # noqa: E402
from isnady.gui.main_window import MainWindow  # noqa: E402
from isnady.gui.preferences import PreferencesDialog  # noqa: E402

D = str(Path(__file__).resolve().parent.parent / "assets" / "screenshots") + "/"
language.set_content_languages([])
repositories.select(repositories.DEFAULT_ID)


def settle(ms=900):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()
    # a long page (166 books) laid out before it is grabbed: else its cards stand squeezed into thin lines (2026-12-22)
    QApplication.sendPostedEvents(None, QEvent.Type.LayoutRequest)
    QApplication.processEvents()


def wait_statistics(page):
    for _ in range(600):
        if page._thread is not None and not page._thread.isRunning():
            break
        settle(500)
    settle(1500)


def prefs(tab: str, name: str, size=(1000, 760), scroll_to: int = 0, kind: str = ""):
    d = PreferencesDialog(w)
    d.resize(*size)
    tabs = d.findChild(QTabWidget)
    tabs.setCurrentIndex([tabs.tabText(i) for i in range(tabs.count())].index(tab))
    d.show()
    settle(1200)
    if kind:                                        # Data sources: one kind (and road) of books in view (0.7.3)
        d.sources._go_to(kind)
        settle(1200)
    d.grab().save(D + name)
    d.close()


from isnady import config  # noqa: E402

# the recent searches shown on the start page: a few plain ones; the reader's own are put back at the end
kept_recent = config.state_get("search.recent", [])
config.state_set("search.recent", [{"text": t, "kind": "hadith"} for t in ("namaz", "الصلاة", "niyet", "إنما الأعمال بالنيات")])
w = MainWindow()
ROW = {k: i for i, k in enumerate(w._order)}       # the sidebar in the order chosen (Preferences → Sidebar)
w.resize(1400, 900)
w.show()
settle()
w.grab().save(D + "start.png")
p = w.search_page
p.book_combo._chosen = {"bukhari"}
p.book_combo._label()
p.search_for("النيات")
settle(9000)                                     # the result and its words in place before the grab (2027-01-02)
w.grab().save(D + "search-arabic.png")
p.book_combo._chosen = {"abudawud"}
p.book_combo._label()
p.search_for("niyet")
settle()
w.grab().save(D + "search-grades.png")
p.book_combo._chosen = None
p.book_combo._label()
p.book_combo._open()
settle(600)
popup = [x for x in app.topLevelWidgets() if isinstance(x, QFrame) and x.isVisible()
         and x.windowFlags() & Qt.WindowType.Popup][0]
popup.grab().save(D + "book-picker.png")
popup.close()
language.set_content_languages(["Arabic"])
p.book_combo._chosen = {"riyad", "nawawi"}
p.book_combo._label()
p.search_for("الصلاة")
settle(1500)
for b in p.body.findChildren(QPushButton):
    if b.text().startswith("▸"):
        b.click()
        settle(400)
        p.scroll.ensureWidgetVisible(b, 0, 260)
        break
settle(600)
w.grab().save(D + "search-folded.png")
# whose word (2026-12-21): the athar — the words of the Companions and the Followers — on the shelf of zuhd
from isnady.core import books as core_books  # noqa: E402

p.words_combo.setCurrentIndex(p.words_combo.findData("athar"))
p.book_combo._chosen = {b["key"] for gid, _l, g in core_books.grouped(p.connection()) if gid == "zuhd" for b in g} or None
p.book_combo._label()
p.search_for("الدنيا")
settle(1500)
w.grab().save(D + "search-athar.png")
p.words_combo.setCurrentIndex(0)
p.book_combo._chosen = None
p.book_combo._label()
language.set_content_languages([])
p.book_combo._chosen = None
p.book_combo._label()
p.search_for("mus 1196.2")                          # an isnady ID typed into the search box opens that hadith (0.8.41)
settle(1500)
w.grab().save(D + "isnady-id.png")

w.nav.setCurrentRow(ROW["chains"])
w.isnad_page._current = None
w.isnad_page.refresh()
settle()
w.grab().save(D + "chains-overview.png")
hid = w.isnad_page.conn.execute("select h.id from hadiths h join collections c on c.id=h.collection_id "
                                "where c.key='bukhari' and h.number='1'").fetchone()[0]
w.isnad_page.show_hadith(hid)
settle()
w.grab().save(D + "chain.png")
w.isnad_page.body.grab().save(D + "chain-full.png")
w._set_theme("dark")
hid = w.isnad_page.conn.execute("select h.id from hadiths h join collections c on c.id=h.collection_id "
                                "where c.key='abudawud' and h.number='1500'").fetchone()[0]
w.isnad_page.show_hadith(hid)
settle()
w.grab().save(D + "chain-dark.png")
w.nav.setCurrentRow(ROW["search"])
p.search_for("namaz")
settle()
w.grab().save(D + "search-dark.png")
w._set_theme("light")

w.nav.setCurrentRow(w._row("narrators"))
w.narrators_page.set_tradition(None)
w.narrators_page.query.setText("Ibn Umar")
settle(1200)
w.narrators_page.list.setCurrentRow(0)
settle()
w.grab().save(D + "narrators.png")
w.nav.setCurrentRow(ROW["scholars"])
w.scholars_page.select("albani")
settle()
w.grab().save(D + "scholars.png")
w.nav.setCurrentRow(w._row("books"))
settle(1500)
w.books_page.select_work("bukhari")
settle()
w.books_page.open_chapter(w.books_page._order[1])
settle(1500)
w.grab().save(D + "books.png")
w.books_page.select_work("taqrib")
settle(1500)
w.grab().save(D + "books-taqrib.png")
w.books_page.select_work("al_sira_al_nabawiyya_ibn_hisham")
settle(1500)
w.grab().save(D + "books-sira.png")
w.books_page.select_work("sahifat_hammam_ibn_munabbih")
settle(1500)
w.grab().save(D + "books-sahifa.png")
# the shelves (2026-12-21): a work beyond the hadith collections, on the shelf of zuhd
w.books_page.select_work("al-dua-tabarani")
settle(1500)
w.grab().save(D + "books-shelves.png")
w.books_page.set_shelf_kind("hadith")
settle(800)
w._open_sira("badr")                                # the Sira timeline (SIY1) and the written sources (SHF1)
settle(2500)
w.grab().save(D + "sira.png")
w._open_sahifa("hammam")
for _ in range(60):                                 # counted once, then kept
    settle(500)
    if w.sahifa_page.list.count():
        break
settle(1500)
w.grab().save(D + "written-sources.png")
w.nav.setCurrentRow(w._row("narrators"))
w.narrators_page.set_tradition("shia")
w.narrators_page.query.setText("زرارة")
settle(1500)
w.narrators_page.list.setCurrentRow(0)
settle()
w.grab().save(D + "narrators-shia.png")
w.narrators_page.set_tradition(None)
w.narrators_page.query.setText("")
w.nav.setCurrentRow(ROW["chains"])
hid = w.isnad_page.conn.execute("select h.id from hadiths h join collections c on c.id=h.collection_id "
                                "where c.key='kafi' and h.number='5:1740'").fetchone()[0]
w.isnad_page.show_hadith(hid)
settle()
w.grab().save(D + "chain-shia.png")

st = w.statistics_page
w.nav.setCurrentRow(w._row("statistics"))
settle(1500)
wait_statistics(st)
keys = [st.rail.item(i).data(Qt.ItemDataRole.UserRole) for i in range(st.rail.count())]
st.rail.setCurrentRow(keys.index("narrators"))
settle(800)
w.grab().save(D + "statistics.png")
st.rail.setCurrentRow(keys.index("lab"))
settle(800)
from PySide6.QtWidgets import QComboBox  # noqa: E402

for combo in st.stack.currentWidget().findChildren(QComboBox):
    i = combo.findText("Sunan Abi Dawud")
    if i >= 0:
        combo.setCurrentIndex(i)
        settle(1200)
        break
w.grab().save(D + "statistics-lab.png")
st.rail.setCurrentRow(keys.index("model"))
settle(800)
w.grab().save(D + "statistics-model.png")

w.nav.setCurrentRow(ROW["learn"])
w.learn_page.show_term("mursal")
settle()
w.grab().save(D + "learn.png")
w.learn_page.show_article("booktypes")              # Kinds of books: shelves, genres, tags (2026-12-21)
settle(4000)
w.grab().save(D + "learn-booktypes.png")

# Genealogies: the prophets around Ibrahim; a narrator's family (Salim b. 'Abdullah b. 'Umar)
genealogy = w.genealogy_page
w.nav.setCurrentRow(ROW["genealogy"])
settle(1500)
genealogy.show_view("prophets")
genealogy.find.setText("Ibrahim")
genealogy._find()
settle(800)
genealogy.view.centre("ibrahim")
settle(400)
w.grab().save(D + "genealogy.png")
conn = w.search_page.connection()
salim = conn.execute("SELECT id FROM persons WHERE name_ar LIKE 'سالم بن عبد الله بن عمر بن الخطاب%'").fetchone()
if salim:
    genealogy.find.clear()
    genealogy.show_view("family", salim[0])
    settle(1200)
    genealogy.view.centre(f"p{salim[0]}")
    settle(400)
    w.grab().save(D + "genealogy-family.png")

# Bookmarks: a few marked things in folders — the user's own bookmarks are put back afterwards
from isnady.core import bookmarks  # noqa: E402
from isnady.gui.bookmarks_page import HUB  # noqa: E402

kept = bookmarks.path().read_bytes() if bookmarks.path().exists() else None
store = bookmarks.Store()
first = conn.execute("""SELECT h.id FROM hadiths h JOIN collections c ON c.id = h.collection_id
                        WHERE c.key = 'bukhari' AND h.number = '1'""").fetchone()
intention = store.ensure_path("Intention/Deeds")
if first:
    store.add("hadith", *bookmarks.hadith_ref(conn, first[0]), folder=intention.id,
              note="Deeds are judged by intentions")
if salim:
    store.add("narrator", *bookmarks.narrator_ref(conn, salim[0]), folder=store.ensure_path("Families of narrators").id)
store.add("scholar", "bukhari", "al-Bukhari", "محمد بن إسماعيل البخاري")
store.add("term", "mursal", "mursal", "مرسل", folder=intention.id)
store.save()
HUB.changed.emit()
w.nav.setCurrentRow(ROW["bookmarks"])
settle(1200)
w.grab().save(D + "bookmarks.png")
if kept is None:
    bookmarks.path().unlink()
else:
    bookmarks.path().write_bytes(kept)
HUB.changed.emit()

prefs("Reading text", "preferences.png", (900, 660))
prefs("Data sources", "data-sources.png", (1100, 900), kind="hadith")
prefs("Data sources", "data-sources-sahifa.png", (1100, 900), kind="sahifa")
prefs("Data sources", "data-sources-quran.png", (1100, 900), kind="quran")
prefs("Data sources", "data-sources-works.png", (1100, 900), kind="zuhd")
prefs("Books and languages", "books-languages.png", (1000, 980))
prefs("Reset", "reset.png", (1000, 760))

# Export: every book as one EPUB, the dialog and the window's bottom bar while it runs; stopped, nothing kept
import tempfile  # noqa: E402

from PySide6.QtWidgets import QFileDialog  # noqa: E402

w.nav.setCurrentRow(w._row("books"))
settle(800)
w.export_dialog("book")
settle(800)
dialog = w._open_dialogs[-1]
dialog.books._pick(lambda _group: True)
dialog.format.setCurrentIndex(dialog.format.findData("epub"))
settle(400)
target = str(Path(tempfile.mkdtemp(prefix="isnady-shot-")) / "isnady_books.epub")
QFileDialog.getSaveFileName = staticmethod(lambda *_a, **_k: (target, ""))
dialog._export()
settle(9000)
dialog.grab().save(D + "export.png")
w.grab().save(D + "export-progress.png")
dialog._stop_job()
w.jobs.stop_all()
settle(800)
dialog.close()
for job_row in list(w.jobs._rows):
    w.jobs._remove(job_row)
settle(400)
# Help → Log: what this run did, followed live
w.show_log()
settle(1500)
w._log_viewer.resize(1100, 620)
settle(600)
w._log_viewer.grab().save(D + "log.png")
w._log_viewer.close()
theme.set_theme_mode("system")
config.state_set("search.recent", kept_recent)
