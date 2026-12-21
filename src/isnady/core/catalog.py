"""Sources isnady knows about, and sources the user adds.

BUILT-IN entries come from the REPOSITORY chosen in Settings → Data sources (core.repositories): by default isnady's
own repository (bayramkotan/isnady-data), which lists every Sunni and Shia collection and rijal work isnady reads;
optionally one of the datasets others publish (fawazahmed0, Open Hadith Data, hadith-json, LK corpus, Hadith-Data-Sets,
Hugging Face meeAtif, Thaqalayn, OpenITI) or a repository the user adds. They are imported with one click (or
`iy catalog import ID`).

USER entries (User Resources) are kept in user_sources.json in the data
folder: a title, a format, a file or URL, a licence and the KIND of
authentication. Credentials are never stored; they are asked for at import.
"""

import json
import re
import sqlite3
import uuid
from dataclasses import asdict, dataclass, field

from isnady.core import packs
from isnady.core.imports import ImportRequest, finish, remove_source, run_import, run_many
from isnady.data import db
from isnady.data.fetch import Auth, ResourceError
from isnady.data.importers.base import ImportReport
from isnady.data.paths import data_dir
from isnady.core.i18n import N_, tr

FAWAZ_INDEX = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions.json"
FAWAZ_SOURCE = "fawazahmed0/hadith-api"
FAWAZ_KEY = "fawazahmed0-hadith-api"

LANGUAGE_NAMES = {"ara": N_("Arabic"), "tur": N_("Turkish"), "eng": N_("English"), "urd": N_("Urdu"), "ind": N_("Indonesian"),
                  "ben": N_("Bengali"), "fra": N_("French"), "rus": N_("Russian"), "tam": N_("Tamil")}
DEFAULT_LANGUAGES = ["ara", "tur", "eng"]
LIBRARY_KINDS = ("quran", "sahifa", "sira", "tabaqat")      # what is neither hadith nor rijal (LIB1, SHF1b)
# the shelves of the works beyond the hadith collections (isnady-data "works", 2026-12-21): books in isnady's own
# format like the hadith books, every report with its chain, on the shelf of their kind
WORK_KINDS = ("usul", "aqida", "fiqh", "tafsir", "ulum-al-quran", "tarikh", "zuhd", "adab")
KIND_ORDER = ("quran", "hadith", "sahifa", "sira", "tabaqat", "rijal", *WORK_KINDS)
KIND_LABELS = {"quran": N_("The Qur'an"), "hadith": N_("Hadith collections"), "sahifa": N_("Written sources"),
               "sira": N_("Sira"), "tabaqat": N_("Tabaqat"), "rijal": N_("Rijal"),
               "usul": N_("Sciences of hadith"), "aqida": N_("Belief ('aqida)"), "fiqh": N_("Fiqh"),
               "tafsir": N_("Tafsir"), "ulum-al-quran": N_("Sciences of the Qur'an"),
               "tarikh": N_("History and lives"), "zuhd": N_("Zuhd and akhlaq"), "adab": N_("Language and letters")}
# the genre of each book (catalog "genre": isnady-data's GENRES and WORK_GENRES) and its tags, any number ("tags":
# TAGS and WORK_TAGS), as the shelves, the book picker and the Learn page name them
GENRE_LABELS = {
    "sahih": N_("Sahih"), "mustakhraj": N_("Mustakhraj"), "mustadrak": N_("Mustadrak"), "sunan": N_("Sunan"),
    "jami": N_("Jami'"), "muwatta": N_("Muwatta'"), "musannaf": N_("Musannaf"), "musnad": N_("Musnad"),
    "zawaid": N_("Zawa'id"), "mujam": N_("Mu'jam"), "mashyakha": N_("Mashyakha"), "juz": N_("Juz'"),
    "fawaid": N_("Fawa'id"), "arbain": N_("Arba'un (forty)"), "amali": N_("Amali"),
    "ahkam": N_("Ahkam (hadith of the rulings)"), "selection": N_("Selection (muntakhab)"),
    "thematic": N_("Book on one subject"),
    "ulum-al-hadith": N_("Sciences of hadith"), "aqida": N_("'Aqida"), "fiqh": N_("Fiqh"), "tafsir": N_("Tafsir"),
    "ulum-al-quran": N_("Sciences of the Qur'an"), "sira": N_("Sira and Shama'il"),
    "tarajim": N_("Lives and histories"), "manaqib": N_("Virtues of the Companions"), "zuhd": N_("Zuhd and raqa'iq"),
    "akhlaq": N_("Akhlaq"), "mawduat": N_("Fabricated reports")}
TAG_LABELS = {
    "kutub-sitta": N_("The Six Books"), "kutub-tisa": N_("The Nine Books"), "kutub-arbaa": N_("The Four Books (Shia)"),
    "qudsi": N_("Hadith qudsi"), "athar": N_("Much athar (Companions, Followers)"), "sahaba": N_("The Companions"),
    "awali": N_("High chains ('awali)"), "awail": N_("Firsts (awa'il)"), "gharaib": N_("Rare reports (ghara'ib)"),
    "ahkam": N_("Rulings"), "fiqh": N_("Fiqh"), "usul": N_("Principles (usul)"), "adab": N_("Adab"),
    "zuhd": N_("Zuhd"), "targhib": N_("Reward and warning (targhib)"), "aqida": N_("Belief ('aqida)"),
    "shamail": N_("Shama'il"), "sira": N_("Sira"), "fadail": N_("Virtues (fada'il)"), "akhbar": N_("Reports (akhbar)"),
    "ziyara": N_("Visiting (ziyara)"), "rijal": N_("Narrators (rijal)"), "selection": N_("Selection"),
    "gharib": N_("Rare words (gharib)"), "marasil": N_("Mursal reports"),
    "nasikh-mansukh": N_("Abrogating and abrogated"), "mukhtalif": N_("Reports that seem to differ"),
    "mubhamat": N_("Unnamed people (mubhamat)"), "dua": N_("Supplication"), "fitan": N_("Trials (fitan)"),
    "fadail-quran": N_("Virtues of the Qur'an"), "jihad": N_("Jihad and siyar"), "amwal": N_("Wealth and taxes"),
    "city": N_("History of a city"), "dalail": N_("Proofs of prophethood"), "akhira": N_("The hereafter"),
    "iman": N_("Faith (iman)"), "sunna": N_("The Sunna"), "tawhid": N_("Tawhid"), "qadar": N_("Decree (qadar)"),
    "salat": N_("Prayer"), "siyam": N_("Fasting"), "hajj": N_("Pilgrimage"), "tabaqat": N_("Tabaqat"),
    "tarikh": N_("History"), "ilal": N_("Hidden defects ('ilal)"), "asbab-al-nuzul": N_("Occasions of revelation"),
    "ilm": N_("Knowledge"), "zaydi": N_("Zaydi"), "ibadi": N_("Ibadi")}
# the roads of the books: the Sunni and the Shia (Imami) collections, and the hadith of two other roads (2026-12-21)
ROADS = ("sunni", "shia", "zaydi", "ibadi")
ROAD_LABELS = {"sunni": N_("Sunni"), "shia": N_("Shia"), "zaydi": N_("Zaydi"), "ibadi": N_("Ibadi")}


def genre_label(genre: str | None) -> str:
    """A genre's name in the interface language ("" for none)."""
    return tr(GENRE_LABELS[genre]) if genre in GENRE_LABELS else (genre or "")


def tag_label(tag: str) -> str:
    return tr(TAG_LABELS[tag]) if tag in TAG_LABELS else tag


def shelf_label(kind: str) -> str:
    return tr(KIND_LABELS[kind]) if kind in KIND_LABELS else kind


# whose word a report is (refs.type): the Prophet's ﷺ (a hadith, wherever it stands) or a Companion's or a Follower's
HADITH_TYPES = ("marfu", "qudsi")
ATHAR_TYPES = ("mawquf", "maqtu")


@dataclass
class Entry:
    id: str
    title: str
    kind: str                       # hadith | rijal | quran | sahifa | sira | tabaqat (the last four: the library)
    format_id: str
    location: str
    description: str
    license: str | None
    source_name: str
    source_key: str
    book: str | None = None
    languages: list[str] = field(default_factory=list)       # offered
    builtin: bool = True
    auth_kind: str = "none"
    key_name: str | None = None
    key_in: str = "header"
    # from a repository catalog
    title_ar: str = ""
    tradition: str = "sunni"        # sunni | shia | other
    repo: str = ""                  # the repository it is listed in
    mapping: dict | None = None     # a table's columns (format "table")
    parts: list | None = None       # a book in several files (chapters, volumes)
    fallback: dict | None = None    # {"format", "location"}: the origin, when the repository's copy cannot be read
    origin_name: str = ""
    origin_url: str = ""
    aliases: list[str] = field(default_factory=list)
    hadith: int | None = None       # how many, as the source says (before import)
    compiler: str = ""              # the library's works: who wrote it
    entries_work: str | None = None  # a work whose entries the written lives quote (core.source_entries)
    size: int | None = None         # bytes to download, as the catalog says
    translations: int | None = None  # the Qur'an: how many translations the repository keeps
    sha256: str | None = None       # the book's fingerprint in the repository: changed when its files change (UPD5)
    genre: str = ""                 # how the book is grouped (isnady-data, 2026-12-21): its genre …
    tags: list[str] = field(default_factory=list)            # … its tags …
    types: dict | None = None       # … how many of its reports are marfu, qudsi, mawquf, maqtu (when the source says)
    work: bool = False              # listed under "works": a book in isnady's format on a shelf beyond hadith

    @property
    def library(self) -> bool:
        return self.kind in LIBRARY_KINDS and not self.work


def entry_from_catalog(raw: dict, repo, base: str) -> Entry:
    """A catalog entry (schema isnady-catalog/1) of a repository, its locations made absolute."""
    from isnady.core.repositories import absolute

    parts = raw.get("parts")
    if parts:
        parts = [dict(p, location=absolute(base, p["location"])) if isinstance(p, dict) else absolute(base, p)
                 for p in parts]
    origin = raw.get("origin") or {}
    # the rijal works keep the database keys they always had, whatever repository lists them
    fixed = {"taqrib": ("openiti-taqrib", "Ibn Hajar, Taqrib al-Tahdhib"),
             "najashi": ("openiti-najashi", "al-Najashi, Rijal"),
             "tusi_rijal": ("openiti-tusi-rijal", "al-Tusi, Rijal"),
             "tusi_fihrist": ("openiti-tusi-fihrist", "al-Tusi, al-Fihrist"),
             "kashshi": ("openiti-kashshi", "al-Kashshi, Ikhtiyar Ma'rifat al-Rijal")}.get(raw["format"])
    if fixed and not raw.get("source_key"):
        raw = {**raw, "source_key": fixed[0], "source_name": raw.get("source_name") or fixed[1]}
    return Entry(
        id=raw["id"], title=raw["title"], kind=raw.get("kind", "hadith"), format_id=raw["format"],
        location=absolute(base, raw["location"]), description=raw.get("description", ""),
        license=raw.get("license"),
        source_name=raw.get("source_name") or (raw["title"] if raw.get("kind") in LIBRARY_KINDS else
                                               origin.get("name") or raw["title"]),
        source_key=raw.get("source_key") or raw["id"], book=raw.get("book"), languages=raw.get("languages", []),
        builtin=True, title_ar=raw.get("title_ar", ""), tradition=raw.get("tradition", "sunni"), repo=repo.id,
        mapping=raw.get("mapping"), parts=parts, fallback=raw.get("fallback"), origin_name=origin.get("name", ""),
        origin_url=origin.get("url", ""), aliases=raw.get("aliases", []), hadith=raw.get("hadith"),
        compiler=raw.get("compiler", ""), entries_work=raw.get("entries"), size=raw.get("size"),
        translations=raw.get("translations"), sha256=raw.get("sha256"), genre=raw.get("genre") or "",
        tags=list(raw.get("tags") or []), types=raw.get("types"), work=bool(raw.get("_work")))


def builtin_entries(repo_id: str | None = None) -> list[Entry]:
    """The sources of a repository: the one chosen in Settings → Data sources unless another is named."""
    from isnady.core import repositories

    repo = repositories.find(repo_id) if repo_id else repositories.selected()
    if repo is None:
        raise KeyError(f"No repository '{repo_id}'. See: iy repo list")
    return repositories.entries(repo)


# ------------------------------------------------------------------ user entries
def _user_file():
    return data_dir() / "user_sources.json"


def user_entries() -> list[Entry]:
    try:
        rows = json.loads(_user_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for r in rows if isinstance(rows, list) else []:
        try:
            out.append(Entry(**{**r, "builtin": False}))
        except TypeError:
            continue
    return out


def _save_user(entries: list[Entry]) -> None:
    rows = [{k: v for k, v in asdict(e).items() if k != "builtin"} for e in entries]
    path = _user_file()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def add_user_entry(title: str, format_id: str, location: str, license: str | None = None,
                   auth_kind: str = "none", key_name: str | None = None, key_in: str = "header",
                   book: str | None = None) -> Entry:
    from isnady.data.importers.base import get_importer, slugify

    get_importer(format_id)                      # raises KeyError for an unknown format
    if not title.strip() or not location.strip():
        raise ValueError("A user source needs a title and a file or URL.")
    if auth_kind not in ("none", "basic", "bearer", "apikey"):
        raise ValueError("Authentication must be none, basic, bearer or apikey.")
    entry = Entry(id=f"user-{uuid.uuid4().hex[:8]}", title=title.strip(), kind="hadith", format_id=format_id,
                  location=location.strip(), description="Added by you.", license=(license or None),
                  source_name=title.strip(), source_key=slugify(title.strip()), book=book, builtin=False,
                  auth_kind=auth_kind, key_name=key_name, key_in=key_in)
    entries = user_entries()
    entries.append(entry)
    _save_user(entries)
    return entry


def delete_user_entry(entry_id: str) -> bool:
    entries = user_entries()
    kept = [e for e in entries if e.id != entry_id]
    _save_user(kept)
    return len(kept) != len(entries)


def all_entries() -> list[Entry]:
    return builtin_entries() + user_entries()


def find(entry_id: str) -> Entry | None:
    """A source by its id: in the chosen repository first, then in every other; "repo/id" names the repository."""
    from isnady.core import repositories

    entry_id = (entry_id or "").strip()
    if entry_id.startswith("fawaz-"):                # the ids before repositories (iy catalog import fawaz-bukhari)
        entry_id = entry_id[len("fawaz-"):]
    if "/" in entry_id:
        rid, _, eid = entry_id.partition("/")
        return next((e for e in builtin_entries(rid) if eid in (e.id, *e.aliases, e.book or "")), None) \
            if repositories.find(rid) \
            else None
    order = [repositories.selected()] + [r for r in repositories.all_repositories()
                                         if r.id != repositories.selected().id]
    for repo in order:
        try:
            found = next((e for e in repositories.entries(repo) if entry_id in (e.id, *e.aliases, e.book or "")
                          or (e.kind == "rijal" and entry_id == e.source_key.removeprefix("openiti-"))), None)
        except ResourceError:
            continue
        if found:
            return found
    return next((e for e in user_entries() if e.id == entry_id), None)


# ------------------------------------------------------------------ status and actions
def status(conn: sqlite3.Connection, entry: Entry) -> dict:
    """What of this entry is in the database now."""
    if entry.kind == "quran":
        from isnady.core import quran

        if not quran.available():
            return {"imported": False, "languages": [], "when": None, "count": 0}
        eds = [e for e in quran.editions() if e["key"] != quran.ARABIC]
        return {"imported": True, "languages": [f"{e['language']} — {e['author']}" for e in eds], "when": None,
                "count": len(eds), "tier": None}
    src = conn.execute("SELECT id, imported_at, tier FROM sources WHERE key = ?", (entry.source_key,)).fetchone()
    if src is None:
        return {"imported": False, "languages": [], "when": None, "count": 0}
    if entry.kind in ("sira", "tabaqat", "sahifa"):
        count = conn.execute("SELECT COUNT(*) FROM work_nodes n JOIN works w ON w.id = n.work_id WHERE w.source_id = ? "
                             "AND n.kind IN ('entry', 'paragraph', 'hadith') AND (n.label IS NULL OR n.parent_id NOT IN "
                             "(SELECT id FROM work_nodes WHERE label LIKE 'par:%'))", (src["id"],)).fetchone()[0]
        return {"imported": count > 0, "languages": [], "when": src["imported_at"], "count": count, "tier": src["tier"]}
    if entry.book:
        langs = [r[0] for r in conn.execute(
            """SELECT DISTINCT e.language FROM editions e JOIN collections c ON c.id = e.collection_id
               WHERE e.source_id = ? AND c.key = ? ORDER BY e.language""", (src["id"], entry.book))]
        count = conn.execute(
            "SELECT COUNT(*) FROM hadiths h JOIN collections c ON c.id = h.collection_id WHERE c.key = ?",
            (entry.book,)).fetchone()[0]
        return {"imported": bool(langs), "languages": langs, "when": src["imported_at"], "count": count,
                "tier": src["tier"]}
    if entry.kind == "rijal":
        count = conn.execute("SELECT COUNT(*) FROM persons WHERE source_id = ?", (src["id"],)).fetchone()[0]

    else:
        count = conn.execute("SELECT COALESCE(SUM(text_count), 0) FROM editions WHERE source_id = ?",
                             (src["id"],)).fetchone()[0]
    return {"imported": True, "languages": [], "when": src["imported_at"], "count": count, "tier": src["tier"]}


def request_for(entry: Entry, languages: list[str] | None = None, auth: Auth | None = None,
                use_fallback: bool = False) -> ImportRequest:
    options: dict = {}
    format_id, location = entry.format_id, entry.location
    if use_fallback and entry.fallback:
        format_id, location = entry.fallback.get("format", format_id), entry.fallback["location"]
    if format_id == "openiti-work":
        options = {"book": entry.book or entry.id, "kind": entry.kind, "title": entry.title,
                   "title_ar": entry.title_ar, "entries": entry.entries_work}
    elif format_id == "table":
        options = {"mapping": entry.mapping or {}, "book": entry.book or entry.id, "title": entry.title,
                   "tradition": entry.tradition, "source_key": entry.source_key}
        if entry.parts and not use_fallback:
            options["parts"] = entry.parts
    elif entry.book and entry.builtin and entry.languages:
        chosen = [c for c in (languages or DEFAULT_LANGUAGES) if c in entry.languages] or ["ara"]
        options = {"books": [entry.book], "languages": chosen}
    elif entry.book:
        options = {"books": [entry.book], "languages": list(languages or [])}
    return ImportRequest(format_id=format_id, location=location, name=entry.source_name,
                         license=entry.license, origin="builtin" if entry.builtin else "user",
                         auth=auth or Auth(), options=options)


def _set_tradition(conn: sqlite3.Connection, entry: Entry) -> None:
    """The collection's tradition and name as the catalog gives them (Shia books apart from Sunni ones), and how it
    is grouped: its shelf, genre, tags and road (collection_groups)."""
    if entry.book and entry.builtin and (entry.kind == "hadith" or entry.work):
        road = entry.tradition if entry.tradition in ("sunni", "shia") else "other"
        with conn:
            conn.execute("UPDATE collections SET tradition = ? WHERE key = ?", (road, entry.book))
        set_groups(conn, [entry])


def set_groups(conn: sqlite3.Connection, entries: list[Entry]) -> int:
    """collection_groups of the collections these catalog entries stand for, those imported: their shelf, genre,
    tags and road as the catalog says them. Returns how many were written."""
    import json

    rows = [(e.kind, e.genre or None, json.dumps(e.tags, ensure_ascii=False), e.tradition, e.book)
            for e in entries if e.book and (e.kind == "hadith" or e.work)]
    with conn:
        before = conn.total_changes
        conn.executemany(
            """INSERT INTO collection_groups (collection_id, kind, genre, tags, road)
               SELECT c.id, ?, ?, ?, ? FROM collections c WHERE c.key = ?
               ON CONFLICT(collection_id) DO UPDATE SET kind = excluded.kind, genre = excluded.genre,
                   tags = excluded.tags, road = excluded.road""", rows)
        return conn.total_changes - before


def sync_groups(conn: sqlite3.Connection) -> int:
    """collection_groups of every built-in book imported, from the repository's catalog: the books imported before
    isnady grouped them get their shelf, genre and tags too."""
    try:
        return set_groups(conn, builtin_entries())
    except Exception:                         # no catalog at hand: the groups wait for the next time
        return 0


def import_all(conn: sqlite3.Connection, languages: dict[str, list[str]] | list[str] | None = None, progress=None):
    """Every built-in source: hadith collections first, then the rijal works that identify their narrators.

    languages: one list for every book, or {entry id: [codes]}; missing = the defaults.
    """
    everything = builtin_entries()
    entries = sorted([e for e in everything if e.kind != "quran"], key=lambda e: KIND_ORDER.index(e.kind)
                     if e.kind in KIND_ORDER else len(KIND_ORDER))
    def langs_of(e):
        return languages.get(e.id) if isinstance(languages, dict) else languages

    plans = [p for p in (packs.plan(e, langs_of(e)) for e in entries) if p is not None]
    imported, _failed_packs, core_added = packs.import_books(conn, plans, progress) if plans else ([], [], False)
    by_packs = {label for label, _r in imported}
    requests = []
    for e in entries:
        if e.title in by_packs:
            continue
        if core_added and e.kind != "hadith" and status(conn, e)["imported"]:
            imported.append((e.title, ImportReport(source_key=e.source_key)))     # it came with the narrators
            continue
        requests.append((e.title, request_for(e, langs_of(e))))
    if requests:
        more, failed, narrators = run_many(conn, requests, progress)
        imported += more
    else:
        failed, narrators = [], finish(conn, progress)
    # a repository's own copy not reachable (not published yet, offline mirror): the origin, once more
    by_title = {e.title: e for e in entries}
    retry = [(label, request_for(by_title[label], languages.get(by_title[label].id) if isinstance(languages, dict)
                                 else languages, use_fallback=True))
             for label, _why in failed if by_title.get(label) and by_title[label].fallback]
    if retry:
        again, _still, narrators = run_many(conn, retry, progress)
        done = {label for label, _r in again}
        imported += again
        failed = [f for f in failed if f[0] not in done]
    for e in entries:
        _set_tradition(conn, e)
    done_titles = {label for label, _r in imported}
    remember(conn, [e for e in entries if e.title in done_titles])
    for e in everything:                      # the Qur'an: the Arabic and a translation in the interface language
        if e.kind == "quran":
            try:
                report, _n = import_entry(conn, e, None, None, progress)
                imported.append((e.title, report))
            except Exception as exc:  # noqa: BLE001 — said with the others
                failed.append((e.title, str(exc)))
    return imported, failed, narrators


def import_entry(conn: sqlite3.Connection, entry: Entry, languages: list[str] | None = None,
                 auth: Auth | None = None, progress=None):
    if entry.kind == "quran":
        return _import_quran(languages, progress)
    plan = packs.plan(entry, languages)
    if plan is not None:                      # prepared on the publisher's computer (sources.fetch = packs)
        done, _failed, _core = packs.import_books(conn, [plan], progress)
        if done:
            narrators = finish(conn, progress)
            _set_tradition(conn, entry)
            remember(conn, [entry])
            return done[0][1], narrators
    # a user's own file: its language comes from the file itself, never from our defaults (request_for)
    try:
        try:
            result = run_import(conn, request_for(entry, languages, auth), progress)
        except ResourceError:
            moved = _moved(entry)            # the repository changed its layout since its catalog was read
            if moved is None:
                raise
            if progress:
                progress(tr("The repository has moved this book; reading it from its new place"))
            entry = moved
            result = run_import(conn, request_for(entry, languages, auth), progress)
    except ResourceError as exc:
        if not entry.fallback:
            raise
        if progress:
            progress(tr("The repository's copy could not be read ({exc}); reading the original", exc=exc))
        result = run_import(conn, request_for(entry, languages, auth, use_fallback=True), progress)
    _set_tradition(conn, entry)
    remember(conn, [entry])
    return result


def _moved(entry: Entry) -> Entry | None:
    """The same entry read from the repository's catalog again, when its location changed there (else None)."""
    if not entry.builtin or not entry.repo:
        return None
    from isnady.core import repositories

    repo = repositories.find(entry.repo)
    if repo is None or not repo.url:
        return None
    try:
        repositories.catalog(repo, refresh=True)
        fresh = next((e for e in repositories.entries(repo) if e.id == entry.id), None)
    except Exception:  # noqa: BLE001 — the first error is the one to report
        return None
    return fresh if fresh is not None and fresh.location != entry.location else None


def _import_quran(editions: list[str] | None = None, progress=None):
    """The Qur'an (Q1b): the Arabic and these translations (keys), else one in each language the reader reads (Q1d)."""
    from isnady.core import quran
    from isnady.data.importers import ImportReport

    wanted = [k for k in (editions or []) if "-" in k] or quran.default_editions()
    kept = quran.fetch(wanted, progress)
    report = ImportReport(source_key="quran", editions=kept, texts=len(quran.editions()))
    return report, {}


# ---------------------------------------------------------------------- what changed in the repository (UPD5)
# Bayram (2026-10-13): "Hepsini içe aktar yerine, değişiklikleri güncelle olabilir, sonradan eklenecekler için veya
# sonradan eklenecek diller için!" — and 2026-11-02, of importing: "bu işlem biraz uzun sürüyor". What was imported is
# kept in <data folder>/imported.json: each book's fingerprint and languages when it was imported, and the books the
# repository listed then. A book is offered again only when it is NEW to the repository, CHANGED there (another
# fingerprint), or has a NEW LANGUAGE there that the reader reads in other books.
# Bayram (2026-11-14), al-Tusi's two rijal works never offered: a book the repository lists and that is not here is
# offered until it is imported — "seen" once marked every listed book, so one that failed or came later was lost. Only
# a book the reader REMOVED himself is not offered again (until he imports it once more).
def _state_file():
    return data_dir() / "imported.json"


def _state() -> dict:
    try:
        return json.loads(_state_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_state(state: dict) -> None:
    try:
        path = _state_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)
    except OSError:
        pass


def _key(entry: Entry) -> str:
    return f"{entry.repo}:{entry.id}"


def _codes(st: dict) -> list[str]:
    return sorted({code_for(label) for label in st.get("languages", [])})


def remember(conn: sqlite3.Connection, entries: list[Entry], forget: bool = False) -> None:
    """Note these books as imported now, or as removed by the reader (forget)."""
    state = _state()
    state.pop("seen", None)                         # isnady before 0.7.9: every listed book, imported or not
    books = state.setdefault("books", {})
    removed = set(state.get("removed", []))
    for e in entries:
        if not e.builtin or e.kind == "quran":
            continue
        if forget:
            books.pop(_key(e), None)
            removed.add(_key(e))
        else:
            books[_key(e)] = {"sha256": e.sha256, "languages": _codes(status(conn, e)),
                              "offered": list(e.languages)}
            removed.discard(_key(e))
    state["removed"] = sorted(removed)
    _save_state(state)


def updates(conn: sqlite3.Connection, repo_id: str | None = None) -> list[dict]:
    """What the repository has that is not here yet: [{"entry", "why": "new"|"changed"|"languages", "languages"}].
    Every book that is not here is new, except one the reader removed himself."""
    from isnady.core import language

    entries = [e for e in builtin_entries(repo_id) if e.kind != "quran"]
    state = _state()
    books = state.setdefault("books", {})
    removed = set(state.get("removed", []))
    # the languages wanted: every one ("İçerik: bütün diller"), or those chosen for the texts
    chosen = {code_for(lang) for lang in language.content_languages()}
    rows = [(e, status(conn, e)) for e in entries]
    out, changed_state = [], False
    for e, st in rows:
        key = _key(e)
        if not st["imported"]:
            if key not in removed:
                out.append({"entry": e, "why": "new", "languages": []})
            continue
        rec = books.get(key)
        if rec is None or (e.sha256 and not rec.get("sha256")):
            books[key] = {"sha256": e.sha256, "languages": _codes(st), "offered": list(e.languages)}  # the start
            changed_state = True
            continue
        if e.sha256 and rec.get("sha256") != e.sha256:
            out.append({"entry": e, "why": "changed", "languages": _codes(st)})
            continue
        if e.kind == "hadith" and e.languages:
            # every language the repository has for this book and the reader has not, among those wanted — not only
            # those added since the import: a book that came in Arabic, Turkish and English never got its French,
            # Russian… (Bayram, 2026-12-19: "download yapmak istemiyorum. Bir sonraki seferde bütün diller olsun")
            have = _codes(st)
            extra = [c for c in e.languages if c not in have and (not chosen or c in chosen)]
            if extra:
                out.append({"entry": e, "why": "languages", "languages": sorted(set(_codes(st)) | set(extra)),
                            "new": extra})
    if changed_state:
        _save_state(state)
    return out


def update(conn: sqlite3.Connection, items: list[dict] | None = None, progress=None):
    """Import what updates() found, in one go: the derived tables brought up to date once at the end."""
    items = updates(conn) if items is None else items
    if not items:
        return [], [], {}
    # a new book, or a language added to one, from its pack like import_all (fast: its chains read and its narrators
    # identified by isnady-data); a changed book and one without a pack from its raw files (2026-12-17: a first start
    # read 240,739 chains here, the phone and Import all take minutes less)
    plans = [p for p in (packs.plan(i["entry"], i["languages"] or None) for i in items if i["why"] != "changed")
             if p is not None]
    imported, _failed_packs, core_added = packs.import_books(conn, plans, progress) if plans else ([], [], False)
    by_packs = {label for label, _r in imported}
    requests = []
    for i in items:
        e = i["entry"]
        if e.title in by_packs:
            continue
        if core_added and i["why"] == "new" and e.kind != "hadith" and status(conn, e)["imported"]:
            imported.append((e.title, ImportReport(source_key=e.source_key)))     # it came with the narrators
            continue
        requests.append((e.title, request_for(e, i["languages"] or None)))
    if requests:
        more, failed, narrators = run_many(conn, requests, progress)
        imported += more
    else:
        failed, narrators = [], finish(conn, progress)
    done = {label for label, _r in imported}
    entries = [i["entry"] for i in items]
    for e in entries:
        _set_tradition(conn, e)
    remember(conn, [e for e in entries if e.title in done])
    sync_groups(conn)                         # the books imported before isnady grouped them (2026-12-21)
    return imported, failed, narrators


def remove_entry(conn: sqlite3.Connection, entry: Entry) -> bool:
    """Remove what this entry imported (for one book of a shared source: that book only)."""
    if entry.builtin and entry.kind != "quran":
        remember(conn, [entry], forget=True)
    if entry.kind == "quran":
        from isnady.core import quran

        if not quran.path().exists():
            return False
        quran.path().unlink()
        quran._cached.cache_clear()
        return True
    if entry.kind in ("sira", "tabaqat", "sahifa"):
        src = conn.execute("SELECT id FROM sources WHERE key = ?", (entry.source_key,)).fetchone()
        if src is None:
            return False
        with conn:
            conn.execute("DELETE FROM works WHERE source_id = ?", (src["id"],))
            conn.execute("DELETE FROM sources WHERE id = ?", (src["id"],))
        return True
    src = conn.execute("SELECT id FROM sources WHERE key = ?", (entry.source_key,)).fetchone()
    if src is None:
        return False
    if entry.book:
        with conn:
            removed = conn.execute(
                """DELETE FROM editions WHERE source_id = ? AND collection_id IN
                   (SELECT id FROM collections WHERE key = ?)""", (src["id"], entry.book)).rowcount
            conn.execute("DELETE FROM grades WHERE source_id = ? AND hadith_id IN (SELECT h.id FROM hadiths h "
                         "JOIN collections c ON c.id = h.collection_id WHERE c.key = ?)", (src["id"], entry.book))
            conn.execute("DELETE FROM isnads WHERE source_id = ? AND hadith_id IN (SELECT h.id FROM hadiths h "
                         "JOIN collections c ON c.id = h.collection_id WHERE c.key = ?)", (src["id"], entry.book))
            if not conn.execute("SELECT 1 FROM editions WHERE source_id = ?", (src["id"],)).fetchone():
                conn.execute("DELETE FROM sources WHERE id = ?", (src["id"],))
        db.cleanup(conn)
        return bool(removed)
    return remove_source(conn, entry.source_key)


def language_label(code: str) -> str:
    return LANGUAGE_NAMES.get(code, code)


_TWO_LETTERS = {"ar": "ara", "tr": "tur", "en": "eng", "ur": "urd", "id": "ind", "bn": "ben", "fr": "fra", "ru": "rus",
                "ta": "tam"}


def code_for(language_name_or_code: str) -> str:
    v = language_name_or_code.strip().lower()
    if v in _TWO_LETTERS:
        return _TWO_LETTERS[v]
    return next((c for c, n in LANGUAGE_NAMES.items() if n.lower() == v), v if re.fullmatch(r"[a-z]{3}", v) else v)


# ---------------------------------------------------------------------- one language for every book (LANG2)
def language_overview(conn: sqlite3.Connection) -> list[dict]:
    """Every language the repository's books offer: {"code", "label", "offered", "imported"} — in how many books it
    is offered, and in how many of the imported books it is imported now (LANG2, 2026-10-18)."""
    books = [e for e in builtin_entries() if e.kind == "hadith" and e.book and e.languages]
    offered: dict[str, int] = {}
    for e in books:
        for code in e.languages:
            offered[code] = offered.get(code, 0) + 1
    have: dict[str, int] = {}
    for e in books:
        st = status(conn, e)
        for label in st["languages"]:
            code = code_for(label)
            have[code] = have.get(code, 0) + 1
    order = list(LANGUAGE_NAMES) + sorted(set(offered) - set(LANGUAGE_NAMES))
    return [{"code": c, "label": language_label(c), "offered": offered[c], "imported": have.get(c, 0)}
            for c in order if c in offered]


def add_languages(conn: sqlite3.Connection, codes: list[str], progress=None):
    """Import these languages in every imported book of the repository that offers them; the languages a book has
    stay. Returns run_many's (imported, failed, narrators)."""
    asked = []
    for e in builtin_entries():
        if e.kind != "hadith" or not e.book or not e.languages or not status(conn, e)["imported"]:
            continue
        wanted = [c for c in codes if c in e.languages]
        if wanted:
            asked.append((e, wanted))
    if not asked:
        return [], [], {}
    plans = [p for p in (packs.plan(e, w) for e, w in asked) if p is not None]
    imported, _f, _c = packs.import_books(conn, plans, progress) if plans else ([], [], False)
    by_packs = {label for label, _r in imported}
    requests = [(e.title, request_for(e, w)) for e, w in asked if e.title not in by_packs]
    if requests:
        more, failed, narrators = run_many(conn, requests, progress)
        imported += more
    else:
        failed, narrators = [], finish(conn, progress)
    for e in builtin_entries():
        _set_tradition(conn, e)
    return imported, failed, narrators


def remove_languages(conn: sqlite3.Connection, codes: list[str]) -> int:
    """Take these languages out of every book of the repository (Arabic stays: the chains are read from it).
    Returns how many editions were removed."""
    codes = [c for c in codes if c != "ara"]
    if not codes:
        return 0
    labels = [LANGUAGE_NAMES.get(c, c) for c in codes]
    keys = [e.source_key for e in builtin_entries() if e.kind == "hadith"]
    if not keys:
        return 0
    with conn:
        removed = conn.execute(
            f"""DELETE FROM editions WHERE language IN ({','.join('?' * len(labels))})
                AND source_id IN (SELECT id FROM sources WHERE key IN ({','.join('?' * len(keys))}))""",
            labels + keys).rowcount
    db.cleanup(conn)
    return removed
