"""isnady IDs for every hadith of the isnady-data folder (isnady.core.ids): ids/books.json, the code of each book,
and ids/<CODE>.json, each ID with the book's number in isnady-data. The IDs given before are kept, new hadith get
theirs, none is lost or given twice; publish_database.py checks it and puts them into the ready database and the
packs. The books' own files (book.json, the translations) are not touched: their fingerprints stay as they are.

    python tools/isnady_ids.py ~/Github/isnady-data          # give the new ones, keep the rest
    python tools/isnady_ids.py ~/Github/isnady-data --check  # only check
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", help="the isnady-data folder")
    ap.add_argument("--check", action="store_true", help="only check ids/, change nothing")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    from isnady.core import ids

    repo = Path(a.repo).expanduser()
    if not a.check:
        try:
            got = ids.update(repo)
        except ValueError as e:
            print(f"isnady IDs: {e}", file=sys.stderr)
            return 2
        total = sum(v[0] for v in got.values())
        new = sum(v[1] for v in got.values())
        gone = sum(v[2] for v in got.values())
        print(f"isnady IDs: {total:,} hadith in {len(got)} books, {new:,} new, {gone:,} retired")
    wrong = ids.check(repo)
    for w in wrong:
        print(f"  {w}", file=sys.stderr)
    if wrong:
        return 1
    print("isnady IDs: every hadith has one")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
