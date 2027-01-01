"""The long computations in a process of their own (PERF2, PERF4).

Bayram (2026-10-12): the first computation of Statistics on the full database (16 s) made the whole window slow while
it ran. It ran in a thread, but Python runs one thread at a time (the GIL): every click waited for the statistics.
Now a computation that is not already saved runs in a separate Python process (`python -m isnady.core.stats_jobs`);
it writes its results where they are always kept (`<data folder>/derived/*.json`) and the page reads them from
there. Its progress comes line by line. The window stays as fast as without it.

PERF4 (Bayram 2026-12-23, 0.8.44: "sürekli takılıyor… yeni kitaplar mahvetti"): with 448 books the other work done
beside the window ran for a minute and more in threads of the window's own process — the written sources counted
(every Arabic text read and folded again), the chains and narrators brought up to date after an update, the takhrij
of isnady-data, the Learn page's live numbers, the AI indexes. While one ran, every read of the database the window
made waited for Python's lock again after each row (a click on a prophet's line in Genealogies: 0.4 s alone, 57 s
beside such a thread), and every scroll and key waited too. They are TASKS now, run the same way in a process of
their own; the thread that started one only waits for it and passes its progress on.

Saved results are read at once, without a process. The packaged applications (exe, AppImage, macOS app) start
themselves again for a computation (`isnady --isnady-job …`, packaging/isnady_app.py); where no process can be
started at all, the computation runs in the thread, as before.

Qt-free: used by gui/statistics_page.py, gui/search_page.py, gui/sahifa_page.py, gui/learn_page.py and
gui/main_window.py.
"""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import threading
from pathlib import Path

JOB_FLAG = "--isnady-job"          # the packaged application's first argument when it runs a computation
RESULT = "\x1fisnady-result "       # the line a task's result comes on, after its progress


class NotSaved(Exception):
    """Raised by a stats module's cached(saved_only=True) when its results are not saved for this data."""


def corpus_and_models(conn, key, progress=None, recompute: bool = False, saved_only: bool = False) -> dict:
    """The analyses of the corpus sections: the descriptive one, the model, the laboratory. Each road on its own
    scale (SH1): road B (the Shia books) on al-Najashi's categories and the four Imami grades of al-Majlisi and
    al-Behbudi — never on Ibn Hajar's ranks or the Sunni grade groups (core.stats_corpus.Road)."""
    from isnady.core import stats_corpus as corpus
    from isnady.core import stats_lab as lab
    from isnady.core import stats_models as models

    return {"corpus": corpus.cached(conn, key, progress, recompute, saved_only=saved_only),
            "models": models.cached(conn, key, progress, recompute, saved_only=saved_only),
            "lab": lab.cached(conn, key, progress, recompute, saved_only=saved_only),
            "road": corpus.tradition_of_scope(conn, key)}


def graders(conn, key, progress=None, recompute: bool = False, saved_only: bool = False) -> dict:
    from isnady.core import stats_graders

    return stats_graders.cached(conn, key, progress, recompute, saved_only=saved_only)


JOBS = {"corpus": corpus_and_models, "graders": graders}


# ---------------------------------------------------------------------- the tasks (PERF4)
def _task_sahifa(conn, progress, *args):
    """The written sources counted (core.sahifa.counted), kept in cache/sahifa.json for the window."""
    from isnady.core import sahifa

    sahifa.counted(conn)


def _task_catchup(conn, progress, *args):
    """The search index, the chains, the narrators and the roads index (0.8.56) brought up to date (after an import
    or an update)."""
    from isnady.core import isnad as core_isnad
    from isnady.core import narrators as core_narrators
    from isnady.core import search as core_search
    from isnady.core import turuq

    core_search.ensure_index(conn, progress=progress)
    core_isnad.ensure_isnads(conn, progress=progress)
    core_narrators.link_narrators(conn, progress=progress)
    try:
        turuq.ensure_index(conn, progress=progress)
    except sqlite3.Error as e:          # the roads are read as before meanwhile: nothing else is held up by it
        from isnady.core import log

        log.get("roads").error("the roads index could not be made: %s", e)


def _task_takhrij(conn, progress, *args):
    """isnady-data's takhrij and isnady IDs, once per date of the pack: the last thing said, or None."""
    from isnady.core import packs

    said: list[str] = []
    message = said[-1] if packs.takhrij(conn, said.append, again=False) and said else None
    packs.ids(conn, again=False)
    return message


def _task_learn(conn, progress, kind, lang):
    """One block of the Learn page's live numbers (kept with the other figures, core.cache)."""
    from isnady.core import learn_history

    return [list(r) for r in learn_history.block(conn, kind, lang)]


def _task_meaning(conn, progress, *args):
    """The AI indexes: meaning, then takhrij. Their two summaries."""
    from isnady.core import semantic, takhrij

    meta = semantic.build(conn, progress=progress)
    found = takhrij.build(conn, progress=progress)
    return {"documents": meta["documents"], "dims": meta["dims"], "same": found["same"],
            "same_report": found["same_report"]}


def _task_prophets(conn, progress, *args):
    """Every prophet's hadith in the Genealogies counted and kept (core.genealogy.count_prophets)."""
    from isnady.core import genealogy

    genealogy.count_prophets(conn)


def _task_pairs(conn, progress, *args):
    """How often each two narrators meet in the chains (core.isnad.pair_counts), kept for the isnad trees."""
    from isnady.core import isnad as core_isnad

    core_isnad.pair_counts(conn)


def _task_ready(conn, progress, *args):
    """What the pages count over the whole database (core.ready), kept in cache/ for the window (0.8.59)."""
    from isnady.core import packs, ready

    # the counts of the ready database first, when this database is that one (ready_counts never raises)
    packs.ready_counts(conn, progress)
    return ready.make(conn, progress)


TASKS = {"ready": _task_ready, "pairs": _task_pairs, "sahifa": _task_sahifa, "prophets": _task_prophets, "catchup": _task_catchup, "takhrij": _task_takhrij, "learn": _task_learn,
         "meaning": _task_meaning}


def task(name: str, *args: str, progress=None, in_thread: bool = False):
    """Run the task `name` (TASKS) with these arguments in a process of its own and return its result; in this
    thread when no process can be started (or in_thread). progress(text) is called with each step. Raises what the
    task raised (as RuntimeError when it ran in a process)."""
    if in_thread or not can_use_process():
        return _run_here(name, args, progress)
    found: list = []

    def lines(text: str) -> None:
        if text.startswith(RESULT):
            found.append(json.loads(text[len(RESULT):]))
        elif progress:
            progress(text)
    try:
        _start(["task", name, *args], lines)
    except _CouldNotStart:
        return _run_here(name, args, progress)
    return found[-1] if found else None


def _run_here(name: str, args, progress):
    from isnady.data import db

    conn = db.connect()
    try:
        return TASKS[name](conn, progress or (lambda _text: None), *args)
    finally:
        conn.close()
NONE = "-"                       # the key None (every Sunni book) on the command line

_LIVE: set[subprocess.Popen] = set()
_LOCK = threading.Lock()


def can_use_process() -> bool:
    """A separate process can be started: a Python (python -m isnady.core.stats_jobs) or, in a packaged
    application, the application itself (isnady --isnady-job, packaging/isnady_app.py). ISNADY_NO_PROCESS=1 keeps
    every computation in the window's process (a machine that does not allow it)."""
    if os.environ.get("ISNADY_NO_PROCESS") == "1" or not sys.executable:
        return False
    return Path(sys.executable).exists()


class _CouldNotStart(RuntimeError):
    """The process itself could not be started (not the computation failing in it)."""


def _forget_files(value):
    """What was just computed is shown as computed, not as read from the saved file."""
    if isinstance(value, dict):
        if "from_file" in value:
            value["from_file"] = None
        for v in value.values():
            if isinstance(v, dict) and "from_file" in v:
                v["from_file"] = None
    return value


def run(name: str, key, recompute: bool, progress) -> dict:
    """The job's result: saved results at once; otherwise computed in a separate process (in this thread when no
    process can be started). progress(text) is called with each step."""
    from isnady.data import db

    job = JOBS[name]
    conn = db.connect()                      # its own connection: SQLite connections stay in their thread
    try:
        if not recompute:
            try:
                return job(conn, key, progress, False, saved_only=True)
            except NotSaved:
                pass
        if not can_use_process():
            return job(conn, key, progress, recompute)
        _in_process(name, key, recompute, progress)
        try:
            return _forget_files(job(conn, key, progress, False, saved_only=True))
        except NotSaved:
            # the process could not save (a read-only data folder): compute here, as before
            return job(conn, key, progress, recompute)
    finally:
        conn.close()


def _in_process(name: str, key, recompute: bool, progress) -> None:
    try:
        _start([name, NONE if key is None else str(key), "1" if recompute else "0"], progress)
    except _CouldNotStart as exc:
        raise RuntimeError(str(exc)) from exc


def _start(job_args: list[str], progress) -> None:
    """Run `stats_jobs <job_args> <language>` in a process of its own, passing each line it prints to progress."""
    import isnady
    from isnady.core.i18n import language
    from isnady.data.paths import data_dir

    env = dict(os.environ)
    env["ISNADY_DATA_DIR"] = str(data_dir())
    env["PYTHONIOENCODING"] = "utf-8"
    if getattr(sys, "frozen", False):
        # the packaged application started again, as a computation (packaging/isnady_app.py)
        argv = [sys.executable, JOB_FLAG, *job_args, language()]
    else:
        # the same isnady as this window (not another copy found first on the path) and the same data folder
        package_root = str(Path(isnady.__file__).resolve().parent.parent)
        env["PYTHONPATH"] = package_root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        argv = [sys.executable, "-m", "isnady.core.stats_jobs", *job_args, language()]
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0      # no console window from the window app
    try:
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                                env=env, text=True, encoding="utf-8", errors="replace", creationflags=flags)
    except OSError as exc:
        raise _CouldNotStart(f"{type(exc).__name__}: {exc}") from exc
    with _LOCK:
        _LIVE.add(proc)
    try:
        err: list[str] = []
        reader = threading.Thread(target=lambda: err.extend(proc.stderr), daemon=True)
        reader.start()
        for line in proc.stdout:
            line = line.rstrip("\n")
            if line and progress:
                progress(line)
        code = proc.wait()
        reader.join(timeout=2)
    finally:
        with _LOCK:
            _LIVE.discard(proc)
    if code != 0:
        tail = "".join(err[-6:]).strip()
        raise RuntimeError(tail.splitlines()[-1] if tail else f"the computation ended with code {code}")


def stop_all() -> None:
    """End every computation still running (isnady is closing)."""
    with _LOCK:
        live = list(_LIVE)
    for proc in live:
        try:
            proc.kill()
            proc.wait(timeout=3)
        except (OSError, subprocess.SubprocessError):
            pass


def _main(argv: list[str]) -> int:
    from isnady.core.i18n import set_language
    from isnady.data import db

    if argv and argv[0] == "task":                 # task <name> <args…> <language> (PERF4)
        name, args, lang = argv[1], argv[2:-1], argv[-1]
        set_language(lang)
        from isnady.core import log

        log.setup("tasks", banner=False)            # its lines go to the same log as the window's (LOG1)
        conn = db.connect()
        try:
            result = TASKS[name](conn, lambda text: print(text, flush=True), *args)
        finally:
            conn.close()
        print(RESULT + json.dumps(result, ensure_ascii=False), flush=True)
        return 0
    name, key, recompute, lang = argv[0], argv[1], argv[2] == "1", argv[3] if len(argv) > 3 else "en"
    set_language(lang)
    from isnady.core import log

    log.setup("statistics", banner=False)           # its lines go to the same log as the window's (LOG1)
    conn = db.connect()
    try:
        JOBS[name](conn, None if key == NONE else key, lambda text: print(text, flush=True), recompute)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
