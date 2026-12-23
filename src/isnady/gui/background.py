"""Reads beside the window (PERF5): a search, the weighing of a hadith's roads — anything that may read the
database for more than a moment — run on a reader thread with a connection of its own, and the page is drawn when
the answer comes back. The window keeps answering the mouse and the keyboard meanwhile.

Bayram (2026-12-23): "hala isnady mobile da cok kasilmalar oluyor … Bu desktopda da boyle. Hala fena kasiliyor"
— açılırken, kitap açılırken, aramada, isnad ağacı gösterirken. Measured on a cold disk: the isnad tree held
the window 12.6 s, a search 4.8 s.

    background.submit(work, done, alive)

work(conn) runs on the reader; done(result, error) is called in the window's thread with what it returned (error
None) or the exception it raised (result None). alive() is asked before the work starts and again before done: a
page that has moved on (another hadith, another search) says False and the answer is dropped. The reader takes the
jobs one after another; the database is read by SQLite without Python's lock, so the window does not wait for it.
"""

from __future__ import annotations

import os
import queue
import threading

from PySide6.QtCore import QObject, Signal

_JOBS: queue.Queue = queue.Queue()
_LOCK = threading.Lock()
_STATE: dict = {"relay": None, "thread": None}


class _Relay(QObject):
    """Lives in the window's thread: a signal emitted on the reader is delivered there (Qt's queued connection)."""

    answered = Signal(object, object, object, object)     # done, alive, result, error


def _deliver(done, alive, result, error) -> None:
    try:
        if alive():
            done(result, error)
    except RuntimeError:                  # the page's widgets are gone (closed while reading): nothing to draw
        pass


def _where() -> tuple:
    """The database file the reader should be reading (and which file it is: a ready database put in its place is a
    new file under the same name)."""
    from isnady.data.paths import db_path

    path = str(db_path())
    try:
        st = os.stat(path)
        return path, st.st_ino, st.st_dev
    except OSError:
        return path, None, None


def _loop() -> None:
    from isnady.data import db

    conn = None
    opened = None
    while True:
        work, done, alive = _JOBS.get()
        try:
            if not alive():
                continue
        except RuntimeError:
            continue
        relay = _STATE["relay"]
        try:
            where = _where()
            if conn is None or where != opened:
                if conn is not None:
                    conn.close()
                conn = db.connect()
                opened = where
            result = work(conn)
            relay.answered.emit(done, alive, result, None)
        except Exception as exc:  # noqa: BLE001 — handed to the page, which says it; the reader goes on
            relay.answered.emit(done, alive, None, exc)


def submit(work, done, alive=lambda: True) -> None:
    """work(conn) on the reader; done(result, error) back in the window's thread (see the module's words)."""
    with _LOCK:
        if _STATE["relay"] is None:
            relay = _Relay()
            relay.answered.connect(_deliver)
            _STATE["relay"] = relay
        if _STATE["thread"] is None:
            thread = threading.Thread(target=_loop, name="isnady-reader", daemon=True)
            _STATE["thread"] = thread
            thread.start()
    _JOBS.put((work, done, alive))


def read_ahead(conn, hids: list[int], languages: list[str], alive) -> None:
    """The rows the cards of these hadith will read (texts, chains, narrators, verdicts, grades, other narrations),
    read ahead on the reader so that the window finds them in the disk's cache (the Books page, the search). Plain
    SQL that only sums them: SQLite reads without Python's lock, so the window is not slowed while it draws."""
    del languages                     # every text of the hadith is read: the languages shown change, the pages not
    marks = ",".join("?" * len(hids))
    people = f"SELECT l.person_id FROM isnads i JOIN isnad_links l ON l.isnad_id = i.id WHERE i.hadith_id IN ({marks})"
    for sql, args in (
            (f"SELECT SUM(LENGTH(text)) FROM texts WHERE hadith_id IN ({marks})", hids),
            (f"SELECT SUM(LENGTH(i.raw_text)), SUM(LENGTH(l.raw_name)), SUM(l.person_id) FROM isnads i "
             f"JOIN isnad_links l ON l.isnad_id = i.id WHERE i.hadith_id IN ({marks})", hids),
            (f"SELECT SUM(LENGTH(name_ar)), SUM(death_year_ah) FROM persons WHERE id IN ({people})", hids),
            (f"SELECT SUM(LENGTH(phrase)) FROM verdicts WHERE person_id IN ({people})", hids),
            (f"SELECT SUM(LENGTH(name)) FROM person_names WHERE person_id IN ({people})", hids),
            (f"SELECT COUNT(*) FROM person_marks WHERE person_id IN ({people})", hids),
            (f"SELECT SUM(LENGTH(grade)) FROM grades WHERE hadith_id IN ({marks})", hids),
            (f"SELECT SUM(h.number_sort) FROM hadith_relations r JOIN hadiths h ON h.id = r.hadith_b "
             f"WHERE r.hadith_a IN ({marks})", hids),
            (f"SELECT SUM(h.number_sort) FROM hadith_relations r JOIN hadiths h ON h.id = r.hadith_a "
             f"WHERE r.hadith_b IN ({marks})", hids)):
        if not alive():
            return
        try:
            conn.execute(sql, args).fetchone()
        except Exception:  # noqa: BLE001 — a table an older database does not have: the card reads it itself
            pass
