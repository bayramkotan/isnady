"""Prepare this computer's isnady data for the isnady-data repository.

    python tools/publish_database.py ~/Github/isnady-data [--data DIR]

  * the database (isnady.db) is copied compactly (VACUUM INTO), without what was imported from your own files
    (User Resources never leave the computer) and without the books of other repositories (LK Hadith Corpus,
    fawazahmed0, Thaqalayn …: other people's editions of the same books, which the ready database must not
    carry beside isnady-data's own), then zipped: release/isnady-db-<date>.zip — too large for a git
    file (GitHub takes at most 100 MB a file), so it is published as a Release of isnady-data;
  * every saved computation (derived/*.json: statistics, models, laboratory …) is copied into derived/ of the
    repository, so they are kept with the data and never computed again for the same data;
  * database.json describes the zip: date, schema, size, sha256, books, hadith, texts, narrators;
  * the same database cut into packs (tools/build_packs.py): one for the narrators, one for each book, one for each
    translation of a book — the apps add a book's rows instead of reading the book again (Bayram, 2026-12-11:
    "o işlenmiş data serverda olsa her bir kitap için ve topyekûn toplam için ayrı bir data"); release/packs/ and
    packs.json, checked against the database before anything is zipped. The ready database carries the date of
    its packs (core_meta "pack_build"): a phone with it can add a book's translation as a pack. --no-packs leaves
    them out.
  * the narrations of the same hadith across the books (takhrij) are matched again on the copy, over exactly the
    books it carries, and go into the ready database and into pack-takhrij.zip: a phone takes them instead of
    comparing every text itself for minutes (Bayram, 2026-12-19: "Neden bu işlenmiş bilgiyi de çekmiyoruz?").
    It needs numpy and scipy (pip install "isnady[ai]"); without them, or with --no-takhrij, there is no
    takhrij pack and the phones match the books themselves, as before.

Every hadith book and rijal work of the catalog must be in the database first (Bayram, 2026-12-10: the ready
database of 2026-11-29 held 36 books, the catalog 43 and 5 rijal works, and the phone showed the others as
missing). The missing ones are named with the command that imports each; --allow-missing publishes without them.

Settings, window state and your list of sources and repositories are personal and are not copied.
"""

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _own_keys(repo: Path) -> set[str]:
    """The database keys of every source isnady-data's catalog lists (its books, rijal works and library)."""
    from isnady.core import repositories
    from isnady.core.catalog import entry_from_catalog

    cat = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
    own = repositories.find(repositories.DEFAULT_ID)
    # the works beyond the hadith collections too (2026-12-21): tafsir, fiqh, zuhd … on their shelves
    return {entry_from_catalog(raw, own, "").source_key
            for raw in cat.get("entries", []) + cat.get("library", []) + cat.get("works", [])}


def _missing(repo: Path, keys: set[str]) -> list[tuple[str, str]]:
    """The catalog's hadith books and rijal works not in this database: (catalog id, title)."""
    from isnady.core import repositories
    from isnady.core.catalog import entry_from_catalog

    cat = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
    own = repositories.find(repositories.DEFAULT_ID)
    out = []
    for raw in cat.get("entries", []):
        e = entry_from_catalog(raw, own, "")
        if e.kind in ("hadith", "rijal") and e.source_key not in keys:
            out.append((e.id, e.title))
    for raw in cat.get("works", []):                     # every work of every shelf too (2026-12-21)
        e = entry_from_catalog({**raw, "_work": True}, own, "")
        if e.source_key not in keys:
            out.append((e.id, e.title))
    return out


def _missing_languages(repo: Path, conn: sqlite3.Connection) -> dict[str, list[str]]:
    """The translations the catalog offers for each hadith book that this database lacks: {language code: [books]}.
    The packs carry only what the database has (2026-12-11: most books with three languages of nine)."""
    from isnady.core import repositories
    from isnady.core.catalog import code_for, entry_from_catalog

    cat = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
    own = repositories.find(repositories.DEFAULT_ID)
    out: dict[str, list[str]] = {}
    for raw in cat.get("entries", []):
        e = entry_from_catalog(raw, own, "")
        if e.kind != "hadith" or not e.book or not e.languages:
            continue
        have = {code_for(lang) for (lang,) in conn.execute(
            "SELECT DISTINCT e.language FROM editions e JOIN collections c ON c.id = e.collection_id "
            "JOIN sources s ON s.id = e.source_id WHERE c.key = ? AND s.key = ?", (e.book, e.source_key))}
        if not have:
            continue
        for code in e.languages:
            if code_for(code) not in have:
                out.setdefault(code, []).append(e.book)
    return out


def _takhrij(conn: sqlite3.Connection) -> None:
    """The same hadith matched across the books of the copy, once for every phone (isnady.core.takhrij)."""
    from isnady.core import takhrij

    print("Matching the same hadith across the books (takhrij), once for every phone …")

    def say(text: str) -> None:
        print(f"  {text}", end="\r" if text[:1].isdigit() or text.startswith("Compared") else "\n", flush=True)

    try:
        meta = takhrij.build(conn, say)
    except takhrij.NotAvailable as exc:
        conn.execute("DELETE FROM hadith_relations WHERE method LIKE 'isnady-takhrij%'")
        conn.commit()
        print(f"WARNING: no takhrij pack: {exc}", file=sys.stderr)
        return
    print(f"  {meta['same']:,} pairs of the same hadith, {meta['same_report']:,} probably the same report "
          f"({meta['seconds']} s)")


# a work beyond the hadith collections, over collection_groups g (2026-12-21)
WORK = "g.kind <> 'hadith'"
# the largest Release file: GitHub takes 2 GiB (2,147,483,648 bytes) at most
SPLIT_AT = 1_900_000_000


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            digest.update(block)
    return digest.hexdigest()


def split(path: Path, size: int) -> list[Path]:
    """The file cut into parts of at most size bytes beside it: name.001, name.002 … (joined again they are the file)."""
    parts = []
    with open(path, "rb") as f:
        n = 0
        while True:
            n += 1
            part = path.with_name(f"{path.name}.{n:03d}")
            written = 0
            with open(part, "wb") as out:
                while written < size:
                    block = f.read(min(1 << 24, size - written))
                    if not block:
                        break
                    out.write(block)
                    written += len(block)
            if not written:
                part.unlink()
                break
            parts.append(part)
    return parts


def conn_numbered(repo: Path):
    """Every isnady ID given in isnady-data's ids/ (core.ids): what is numbered, with or without a text."""
    for f in sorted((repo / "ids").glob("*.json")):
        if f.name != "books.json":
            yield from json.loads(f.read_text(encoding="utf-8")).get("ids", {})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", help="the isnady-data folder (a git clone)")
    ap.add_argument("--data", help="isnady's data folder (default: the one isnady uses on this computer)")
    ap.add_argument("--allow-missing", action="store_true",
                    help="publish even when books or rijal works of the catalog are not in the database")
    ap.add_argument("--no-packs", action="store_true", help="the ready database alone, without the packs")
    ap.add_argument("--no-takhrij", action="store_true",
                    help="do not match the same hadith across the books (no takhrij in it, no pack-takhrij.zip)")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    from isnady.data import db
    from isnady.data.paths import data_dir

    data = Path(a.data).expanduser() if a.data else data_dir()
    repo = Path(a.repo).expanduser()
    source = data / "isnady.db"
    if not source.exists():
        print(f"No database in {data}", file=sys.stderr)
        return 1
    # every book of the catalog first: a ready database without some of them looks to the apps like a list with holes
    have = sqlite3.connect(source)
    keys = {k for (k,) in have.execute("SELECT key FROM sources")}
    have.close()
    gaps = _missing(repo, keys)
    if gaps and not a.allow_missing:
        print(f"{len(gaps)} source(s) of the catalog are not in {source}; import them first:", file=sys.stderr)
        for entry_id, title in gaps:
            print(f"  iy catalog import {entry_id}    # {title}", file=sys.stderr)
        print("or publish without them: --allow-missing", file=sys.stderr)
        return 3
    # the translations: published only when they are in the database (a warning, not a stop)
    have = sqlite3.connect(source)
    lacking = _missing_languages(repo, have)
    have.close()
    if lacking:
        n = sum(len(v) for v in lacking.values())
        print(f"WARNING: {n} translation(s) the catalog offers are not in {source}; the packs and the ready database "
              "will not have them. To add them first:", file=sys.stderr)
        print(f"  iy catalog languages add {' '.join(sorted(lacking))}", file=sys.stderr)
        for code in sorted(lacking):
            print(f"    {code}: {', '.join(lacking[code])}", file=sys.stderr)
    release = repo / "release"
    release.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    copy = release / "isnady.db"
    if copy.exists():
        copy.unlink()

    print(f"Copying {source} …")
    conn = sqlite3.connect(source)
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.execute("VACUUM INTO ?", (str(copy),))
    conn.close()

    conn = sqlite3.connect(copy)
    conn.execute("PRAGMA foreign_keys = ON")
    mine = [k for (k,) in conn.execute("SELECT key FROM sources WHERE origin = 'user'")]
    if mine:
        print("Leaving out your own sources: " + ", ".join(mine))
    own = _own_keys(repo)
    other = [k for (k,) in conn.execute("SELECT key FROM sources WHERE origin != 'user' ORDER BY key")
             if k not in own]
    if other:
        print("Leaving out the books of other repositories: " + ", ".join(other))
    if mine or other:
        conn.executemany("DELETE FROM sources WHERE key = ?", [(k,) for k in mine + other])
        conn.commit()
        db.cleanup(conn)
        conn.execute("VACUUM")
    # the years of death by the latest rule (core.rijal.DEATH_RULE, 2027-01-02: four of them a century off), on the
    # copy itself: this computer's isnady may be older than the code of this folder and not have read them again
    from isnady.core import rijal

    changed = rijal.fix_death_years(conn)
    if changed:
        print(f"years of death read again (rule {rijal.DEATH_RULE}): {changed:,} narrator(s)")
    # the isnady IDs (isnady.core.ids, 2026-12-20): the new hadith given theirs in isnady-data's ids/, none lost,
    # then every hadith's into the ready database (hadith_refs, 'isnady') and so into every pack cut from it
    from isnady.core import ids

    try:
        given = ids.update(repo)
    except ValueError as e:
        print(f"isnady IDs: {e}", file=sys.stderr)
        return 4
    wrong = ids.check(repo)
    if wrong:
        print("isnady IDs:\n  " + "\n  ".join(wrong), file=sys.stderr)
        return 4
    named = ids.apply(conn, repo)
    conn.commit()
    # the hadith collections are numbered; the works beyond them have no isnady ID yet (2026-12-21)
    unnamed = conn.execute("SELECT COUNT(*) FROM hadiths h WHERE NOT EXISTS (SELECT 1 FROM hadith_refs r "
                           "WHERE r.hadith_id = h.id AND r.scheme = 'isnady') AND NOT EXISTS (SELECT 1 FROM "
                           f"collection_groups g WHERE g.collection_id = h.collection_id AND {WORK}"
                           ")").fetchone()[0]
    print(f"isnady IDs: {named:,} hadith ({sum(v[1] for v in given.values()):,} new)")
    if unnamed:
        print(f"isnady IDs: {unnamed:,} hadith of the database are not in isnady-data's books as they are now; "
              "import the books again (iy catalog import …) and publish", file=sys.stderr)
        return 4
    if not a.no_takhrij:
        _takhrij(conn)
    one = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
    # books and hadith: the hadith collections; the works beyond them counted apart (2026-12-21)
    work = f"EXISTS (SELECT 1 FROM collection_groups g WHERE g.collection_id = {{}} AND {WORK})"
    info = {"date": stamp, "schema": one("PRAGMA user_version"),
            "books": one(f"SELECT COUNT(*) FROM collections c WHERE NOT {work.format('c.id')}"),
            "hadith": one(f"SELECT COUNT(*) FROM hadiths h WHERE NOT {work.format('h.collection_id')}"),
            "works": one(f"SELECT COUNT(*) FROM collections c WHERE {work.format('c.id')}"),
            "work_reports": one(f"SELECT COUNT(*) FROM hadiths h WHERE {work.format('h.collection_id')}"),
            "texts": one("SELECT COUNT(*) FROM texts"),
            "narrators": one("SELECT COUNT(*) FROM persons"), "grades": one("SELECT COUNT(*) FROM grades"),
            "sources": [k for (k,) in conn.execute("SELECT key FROM sources ORDER BY key")]}
    # the date of the packs cut from this database: they fit it, and only it
    conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES ('pack_build', ?)", (stamp,))
    conn.commit()
    conn.close()

    if not a.no_packs:
        sys.path.insert(0, str(ROOT / "tools"))
        import build_packs

        base = f"https://github.com/bayramkotan/isnady-data/releases/download/db-{stamp}/"
        print("Cutting it into packs …")
        packs = build_packs.build(copy, release / "packs", stamp, base)
        print("Checking the packs against the database …")
        first = next(iter(packs["books"]), None)
        if not build_packs.check(copy, release / "packs") or (first and not build_packs.check(copy, release / "packs",
                                                                                             [first])):
            print("The packs do not give the same database; nothing is published", file=sys.stderr)
            return 4
        packs["mirrors"] = {"kotan-tech": f"https://github.com/kotan-tech/isnady-data/releases/download/db-{stamp}/",
                            "isnady.net": "https://isnady.net/data/packs/"}
        (repo / "packs.json").write_text(json.dumps(packs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        size = packs["core"]["size"] + sum(b["size"] + sum(x["size"] for x in b["languages"].values())
                                           for b in packs["books"].values())
        print(f"packs: {1 + sum(1 + len(b['languages']) for b in packs['books'].values())} files, "
              f"{size / 1e6:,.0f} MB in all (release/packs/, packs.json)")

    # the library's own numbers (tools/library_counts.py: a hadith is the book's own Arabic text) beside the
    # database, the one place the apps, the READMEs and isnady.net take them from (0.8.41: 240,726 had stayed in
    # every copy since 2026-12-10)
    sys.path.insert(0, str(ROOT / "tools"))
    import library_counts

    library = library_counts.counts(copy)
    (repo / "library.json").write_text(json.dumps(library, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    info["library"] = {k: library[k] for k in ("books", "hadith", "narrators", "traditions", "works")}
    info["numbered"] = sum(1 for _ in conn_numbered(repo))
    print(f"library: {library['hadith']:,} hadith with their Arabic text, {info['numbered']:,} numbered (isnady IDs)")

    target = release / f"isnady-db-{stamp}.zip"
    print(f"Zipping {copy.stat().st_size / 1e6:,.0f} MB …")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(copy, "isnady.db")
    copy.unlink()
    digest = hashlib.sha256()
    with open(target, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            digest.update(block)
    info.update(file=target.name, size=target.stat().st_size, sha256=digest.hexdigest(),
                url=f"https://github.com/bayramkotan/isnady-data/releases/download/db-{stamp}/{target.name}")
    # GitHub takes at most 2 GiB a Release file: a larger zip goes in parts (.001, .002 …) that the apps join again
    # and check against the whole zip's sha256; isnady.net keeps the whole zip (tools/mirror_isnady_net.sh joins
    # them), and "url" names it there, so an isnady made before the parts still finds one file (2026-12-21)
    if target.stat().st_size > SPLIT_AT:
        parts = split(target, SPLIT_AT)
        target.unlink()
        info["parts"] = [{"file": p.name, "size": p.stat().st_size, "sha256": sha256_of(p),
                          "url": f"https://github.com/bayramkotan/isnady-data/releases/download/db-{stamp}/{p.name}"}
                         for p in parts]
        info["url"] = f"https://isnady.net/data/{target.name}"
        print(f"{target.name}: {info['size'] / 1e6:,.0f} MB in {len(parts)} parts of at most {SPLIT_AT / 1e9:.1f} GB")
    (repo / "database.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    derived = data / "derived"
    out = repo / "derived"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    from isnady.core import books as core_books

    # results kept under a book's short key by earlier versions are left behind: only the full names go out
    short = {k for k, v in core_books._full_names().items() if k != v}
    n = 0
    for f in sorted(derived.glob("*.json")) if derived.exists() else []:
        middle = f.stem.split("-", 1)[1] if "-" in f.stem else ""
        if middle in short:
            continue
        shutil.copy2(f, out / f.name)
        n += 1
    ignore = repo / ".gitignore"
    lines = ignore.read_text(encoding="utf-8").splitlines() if ignore.exists() else []
    if "release/" not in lines:
        ignore.write_text("\n".join(lines + ["release/"]) + "\n", encoding="utf-8")
    # the zip itself may be gone by now (cut into parts above): its size and sha256 are in info (0.8.42: the whole
    # run, takhrij and all, stopped here on digest[:12] after everything was written)
    print(f"{target.name} ({info['size'] / 1e6:,.0f} MB, sha256 {info['sha256'][:12]}…): {info['books']} books, "
          f"{info['hadith']:,} hadith, {info['texts']:,} texts, {info['narrators']:,} narrators; "
          f"{n} saved computations in derived/")
    print(f"tag db-{stamp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
