"""Copy isnady-data to Hugging Face, as openislamicrepo and openworldrepo are copied there.

    python tools/publish_hf.py ~/Github/isnady-data [--repo isnady/isnady-data] [--no-release] [--no-delete] [--dry-run]

Bayram (2027-01-01): "openislamicrepo ve openworldrepo da yaptigimiz gibi, isnady nin da datasini hugginface'e
koyabilir miyiz?" — GitHub (kotan-tech/isnady-data) stays the main place; huggingface.co/datasets/isnady/isnady-data
is its full copy, the same folders and files:

  * every file of the repository (catalog.json, the books, ids/, derived/ …), without .git;
  * release/: the ready database and the packs tools/publish_database.py made (too large for git, published as a
    Release on GitHub) — under the same names here; --no-release leaves them out;
  * README.md: the repository's own README with the dataset card Hugging Face reads above it (languages, tags,
    licence) and a table of every book with its licence and its work in openislamicrepo (OIR ID and link);
  * the files on Hugging Face that are no longer in the folder (an older release, a book removed) are deleted, so
    the two stay clones of each other; --no-delete keeps them.

Sign in once with the token of an account that may write to the organization (python -c "from huggingface_hub
import login; login()"); the upload is resumed where it stopped when it is run again. Needs huggingface_hub.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

REPO = "isnady/isnady-data"
KEEP = {"README.md", ".gitattributes"}
PART_MB = 400                                   # a part sent in one commit
PART_MINUTES = 25                               # at most, then the part is sent again
TRIES = 4          # on Hugging Face and never deleted: the card, the storage rules

# catalog languages → the codes of the dataset card
LANG = {"ara": "ar", "eng": "en", "tur": "tr", "urd": "ur", "ind": "id", "ben": "bn", "fra": "fr", "rus": "ru",
        "tam": "ta", "Albanian": "sq", "Azerbaijani": "az", "Bengali": "bn", "Bosnian": "bs", "English": "en",
        "French": "fr", "German": "de", "Indonesian": "id", "Kazakh": "kk", "Malay": "ms", "Persian": "fa",
        "Russian": "ru", "Spanish": "es", "Tamil": "ta", "Tatar": "tt", "Turkish": "tr", "Urdu": "ur",
        "Uzbek": "uz", "Arabic": "ar"}


def _books(repo: Path) -> list[dict]:
    cat = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
    out = []
    for shelf, items in (("hadith", cat.get("entries", [])), ("work", cat.get("works", [])),
                         ("library", cat.get("library", []))):
        for e in items:
            out.append({"shelf": shelf, **e})
    return out


def card(repo: Path) -> str:
    """The dataset card: the YAML Hugging Face reads, a short head, the table of books, then the repository's README."""
    from isnady.core import oir

    books = _books(repo)
    langs = sorted({LANG[x] for b in books for x in (b.get("languages") or []) if x in LANG} | {"ar"})
    hadith = sum(int(b.get("hadith") or 0) for b in books if b["shelf"] == "hadith")
    licences = sorted({b.get("license") or "as its source gives" for b in books})
    yaml = ["---", "pretty_name: isnady-data", "license: other",
            "license_name: each book under its own licence (see the table)", "language:"]
    yaml += [f"- {code}" for code in langs]
    yaml += ["tags:", "- hadith", "- isnad", "- rijal", "- islamic-studies", "- classical-arabic", "- arabic",
             "task_categories:", "- text-retrieval", "- translation", "size_categories:", "- 100K<n<1M",
             "viewer: false", "---", ""]
    head = [
        "# isnady-data",
        "",
        ("The data of [isnady](https://isnady.net): every hadith collection, work and rijal book it reads, Sunni and "
         "Shia, in one format — with the ready database and the per-book packs the apps download."),
        "",
        ("This is a full copy of the GitHub repository [kotan-tech/isnady-data](https://github.com/kotan-tech/isnady-data), "
         "the main place: the same folders and files, the ready database and the packs of its latest release under "
         "`release/`. Each work carries its permanent ID in [openislamicrepo](https://openislamicrepo.com), the open "
         "catalog of Islamic works."),
        "",
        (f"**{sum(1 for b in books if b['shelf'] == 'hadith')} hadith collections ({hadith:,} hadith), "
         f"{sum(1 for b in books if b['shelf'] == 'work')} works, {sum(1 for b in books if b['shelf'] == 'library')} "
         f"library items.** Licences: {', '.join(licences)} — each book's below."),
        "",
        "| Book | Key | openislamicrepo | Languages | Hadith | Licence |",
        "|---|---|---|---|---:|---|",
    ]
    for b in books:
        key = b.get("book") or b.get("id")
        oid = oir.of(key) or oir.of(b.get("id", ""))
        link = f"[{oid}](https://openislamicrepo.com/{oid})" if oid else "—"
        title = (b.get("title") or key).replace("|", "/")
        head.append(f"| {title} | `{b.get('id')}` | {link} | {', '.join(b.get('languages') or [])} | "
                    f"{b.get('hadith') or ''} | {b.get('license') or 'as its source gives'} |")
    readme = repo / "README.md"
    body = readme.read_text(encoding="utf-8") if readme.exists() else ""
    return "\n".join(yaml + head + ["", "---", "", body])


def local_files(repo: Path, release: bool) -> set[str]:
    """What is copied: the files git keeps in isnady-data (nothing it ignores, nothing of this computer's own) and,
    with release, release/ (ignored by git: the ready database and the packs of the latest publication)."""
    import subprocess

    listed = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], capture_output=True, check=True).stdout
    out = {f for f in listed.decode("utf-8").split("\0") if f and f != "README.md" and (repo / f).is_file()}
    if release and (repo / "release").is_dir():
        out |= {p.relative_to(repo).as_posix() for p in (repo / "release").rglob("*")
                if p.is_file() and not p.name.endswith((".part", ".tmp"))}
    return out


def _same(remote, path: Path) -> bool:
    """Whether Hugging Face already has this content: a large file by its sha256, a small one by its git blob."""
    import hashlib

    if remote is None or remote.size != path.stat().st_size:
        return False
    lfs = getattr(remote, "lfs", None)
    if lfs:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        sha = lfs.get("sha256") if isinstance(lfs, dict) else getattr(lfs, "sha256", None)
        return h.hexdigest() == sha
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == remote.blob_id


def _send(repo_id: str, repo: Path, part: list[str], message: str) -> bool:
    """One part sent by a process of its own, stopped after PART_MINUTES (a connection that hangs never returns)."""
    import subprocess

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump({"repo_id": repo_id, "folder": str(repo), "files": part, "message": message}, fh)
    try:
        done = subprocess.run([sys.executable, __file__, "--part", fh.name], timeout=PART_MINUTES * 60, check=False)
        return done.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"    no answer for {PART_MINUTES} minutes: sent again", flush=True)
        return False
    finally:
        Path(fh.name).unlink(missing_ok=True)


def _part(spec: str) -> int:
    from huggingface_hub import HfApi

    job = json.loads(Path(spec).read_text(encoding="utf-8"))
    HfApi().upload_folder(repo_id=job["repo_id"], repo_type="dataset", folder_path=job["folder"],
                          allow_patterns=job["files"], commit_message=job["message"])
    return 0


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "--part":          # a part, in the process _send starts
        return _part(sys.argv[2])
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("repo", help="the isnady-data folder (its release/ made by tools/publish_database.py)")
    ap.add_argument("--repo-id", default=REPO, help=f"the dataset on Hugging Face (default {REPO})")
    ap.add_argument("--no-release", action="store_true", help="without release/ (the ready database and the packs)")
    ap.add_argument("--no-delete", action="store_true", help="keep the files Hugging Face has and the folder has not")
    ap.add_argument("--dry-run", action="store_true", help="say what would be done; change nothing")
    a = ap.parse_args()
    repo = Path(a.repo).expanduser().resolve()
    if not (repo / "catalog.json").exists():
        print(f"{repo} is not isnady-data (no catalog.json)", file=sys.stderr)
        return 2
    files = local_files(repo, not a.no_release)
    size = sum((repo / f).stat().st_size for f in files)
    print(f"{len(files):,} files, {size / 1e9:,.2f} GB → https://huggingface.co/datasets/{a.repo_id}")
    text = card(repo)
    if a.dry_run:
        print(text[:1500])
        return 0
    from huggingface_hub import CommitOperationDelete, HfApi

    api = HfApi()
    who = api.whoami()
    print(f"signed in as {who['name']}")
    api.create_repo(a.repo_id, repo_type="dataset", exist_ok=True, private=False)
    # only what differs from what Hugging Face has (the same content: the same git blob, or for a large file the
    # same sha256), sent in parts of about PART_MB each in a process of its own that may take PART_MINUTES at most:
    # a part sent is committed and kept, a connection that hangs (2027-01-01: release/ stood at 0 B/s for hours)
    # costs only that part, which is sent again, up to TRIES times
    remote = {f.path: f for f in api.list_repo_tree(a.repo_id, recursive=True, repo_type="dataset")
              if hasattr(f, "blob_id")}
    todo = [f for f in sorted(files) if not _same(remote.get(f), repo / f)]
    print(f"{len(files) - len(todo):,} files already there, {len(todo):,} to send "
          f"({sum((repo / f).stat().st_size for f in todo) / 1e9:,.2f} GB)", flush=True)
    parts, part, weight = [], [], 0
    for f in todo:
        size_f = (repo / f).stat().st_size
        if part and weight + size_f > PART_MB * 1_000_000:
            parts.append(part)
            part, weight = [], 0
        part.append(f)
        weight += size_f
    if part:
        parts.append(part)
    for n, part in enumerate(parts, 1):
        mb = sum((repo / f).stat().st_size for f in part) / 1e6
        for attempt in range(1, TRIES + 1):
            print(f"  part {n}/{len(parts)}: {len(part)} files, {mb:,.0f} MB (try {attempt})", flush=True)
            if _send(a.repo_id, repo, part, f"isnady-data, part {n} of {len(parts)}"):
                break
        else:
            print(f"part {n} could not be sent {TRIES} times: run it again later", file=sys.stderr)
            return 1
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "README.md"
        path.write_text(text, encoding="utf-8")
        api.upload_file(path_or_fileobj=str(path), path_in_repo="README.md", repo_id=a.repo_id, repo_type="dataset",
                        commit_message="The dataset card: the books, their licences and their OIR IDs")
    if not a.no_delete:
        # what Hugging Face has and isnady-data no longer has (an older release, a book removed)
        gone = sorted(f for f in set(remote) - files - KEEP if not (a.no_release and f.startswith("release/")))
        for i in range(0, len(gone), 500):
            chunk = gone[i:i + 500]
            api.create_commit(a.repo_id, repo_type="dataset", operations=[CommitOperationDelete(f) for f in chunk],
                              commit_message=f"Files no longer in isnady-data ({len(chunk)})")
        print(f"{len(gone)} files no longer in isnady-data deleted on Hugging Face")
    there = set(api.list_repo_files(a.repo_id, repo_type="dataset"))
    missing = files - there
    if missing:
        print(f"{len(missing)} files did not arrive, e.g. {sorted(missing)[:5]}: run it again", file=sys.stderr)
        return 1
    print(f"done: every file is on https://huggingface.co/datasets/{a.repo_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
