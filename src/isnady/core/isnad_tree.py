"""The isnad tree of a hadith (0.8.9, "isnady'nin 10 büyük problemi"; the plan's "İsnad ağacı / madar haritası"): every
narration of the same text — the hadith and those its takhrij finds with the same words (core.takhrij, kind "same") —
with its first chain, drawn as one tree from the top down: the Prophet ﷺ (when the chain reaches him), the Companion,
and each narrator below, a branch where the chains part, down to the book and its number at the foot of each.

The tree is the chains as they are read and identified here: two chains share a branch only as far as the same
identified narrators stand at the same places from the top; a narrator not identified is his own knot, the words of the
book written in it. Nothing is supposed. As SVG (`svg`) the same in isnady and isnady-rs, to the byte.
"""

from __future__ import annotations

import sqlite3

METHOD_ID = "isnady-isnad-tree-1"
_W, _H, _PAD = 170, 74, 24             # a leaf's width, a level's height, the margin (whole pixels: the same in Rust)
_PROPHET = "النبي ﷺ"


def _chain(conn: sqlite3.Connection, hadith_id: int, kept: bool = False) -> tuple[list[tuple[int | None, str]], bool]:
    """The first chain of a hadith from the top down: [(person id or None, the name as the book writes it)], and
    whether it reaches the Prophet ﷺ. kept: from the roads index (core.turuq, 0.8.56), the same chain in one small
    read (the written name only where the tree shows it)."""
    if kept:
        from isnady.core import turuq

        found = turuq.first_chain(conn, hadith_id)
        if found is not None:
            return found[2], found[0]
    row = conn.execute("SELECT id, reaches_prophet FROM isnads WHERE hadith_id = ? AND ordinal = 1",
                       (hadith_id,)).fetchone()
    if row is None:
        return [], False
    links = conn.execute("SELECT person_id, raw_name FROM isnad_links WHERE isnad_id = ? ORDER BY position DESC",
                         (row[0],)).fetchall()
    return [(pid, " ".join((raw or "").split())) for pid, raw in links], bool(row[1])


def build(conn: sqlite3.Connection, hadith_id: int) -> dict:
    """{method, narrations, nodes: [{id, parent, label, kind, chains, depth, x, person}], width, height} — the trie of
    the chains from the top; kind "prophet", "narrator" (identified), "unread" (not identified) or "book" (a leaf);
    person: the narrator's id (core.strength reads his verdict), None for the others; a book has its hadith's id
    (hadith)."""
    from isnady.core import common_link, takhrij, titles

    here = conn.execute("SELECT c.key, c.name, h.number FROM hadiths h JOIN collections c ON c.id = h.collection_id "
                        "WHERE h.id = ?", (hadith_id,)).fetchone()
    if here is None:
        return {"method": METHOD_ID, "narrations": [], "nodes": [], "width": 0, "height": 0}
    narrations = [(hadith_id, titles.book(here[0], here[1]), here[2])]
    narrations += [(r["hadith_id"], r["book_name"], r["number"]) for r in takhrij.related(conn, hadith_id)
                   if r["kind"] == "same"]
    nodes: list[dict] = []
    children: dict[int, list[int]] = {}
    index: dict[tuple[int, str], int] = {}          # (parent, key) → node

    def child(parent: int, key: str, label: str, kind: str, depth: int, person: int | None = None) -> int:
        found = index.get((parent, key))
        if found is not None:
            nodes[found]["chains"] += 1
            return found
        nodes.append({"id": len(nodes), "parent": parent, "label": label, "kind": kind, "chains": 1, "depth": depth,
                      "x": 0, "person": person, "hadith": None})
        index[(parent, key)] = len(nodes) - 1
        children.setdefault(parent, []).append(len(nodes) - 1)
        return len(nodes) - 1

    names: dict[int, str] = {}
    used = 0
    from isnady.core import turuq

    kept = turuq.index_ready(conn)
    for k, (hid, book_name, number) in enumerate(narrations):
        chain, reaches = _chain(conn, hid, kept)
        if not chain:
            continue
        used += 1
        at, depth = -1, 0
        if reaches:
            at = child(at, "prophet", _PROPHET, "prophet", depth)
            depth += 1
        for pos, (pid, raw) in enumerate(chain):
            if pid is not None:
                if pid not in names:
                    names[pid] = common_link._name(conn, pid) or raw
                at = child(at, f"p{pid}", names[pid], "narrator", depth, pid)
            else:
                at = child(at, f"r{k}:{pos}", raw, "unread", depth)
            depth += 1
        nodes[child(at, f"b{k}", f"{book_name} {number}", "book", depth)]["hadith"] = hid
    # leaves left to right in the order they were met; a knot over the middle of its first and last leaf
    leaf = 0

    def place(n: int) -> tuple[int, int]:
        nonlocal leaf
        kids = children.get(n, [])
        if not kids:
            x = _PAD + leaf * _W + _W // 2
            leaf += 1
            nodes[n]["x"] = x
            return x, x
        first = last = 0
        for i, c in enumerate(kids):
            lo, hi = place(c)
            if i == 0:
                first = lo
            last = hi
        nodes[n]["x"] = (first + last) // 2
        return first, last

    for root in children.get(-1, []):
        place(root)
    depth = max((n["depth"] for n in nodes), default=-1) + 1
    return {"method": METHOD_ID, "narrations": used, "nodes": nodes,
            "width": 2 * _PAD + max(leaf, 1) * _W, "height": 2 * _PAD + depth * _H}


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _short(label: str, words: int = 3) -> str:
    parts = label.split()
    return " ".join(parts[:words]) + ("…" if len(parts) > words else "")


def _book(label: str) -> str:
    """The book at a leaf: the first two words of its name and its number ("al-Mustadrak 'ala… 2104")."""
    parts = label.split()
    return _short(" ".join(parts[:-1]), 2) + " " + parts[-1] if len(parts) > 1 else label


def svg(tree: dict, title: str = "") -> str:
    """The tree as an SVG picture: the knots from the top down, each with the number of chains through it; the book
    and its number at the foot; the knots of the narrators not identified dashed."""
    w, h = tree["width"], tree["height"] + (28 if title else 0)
    top = 28 if title else 0
    out = [(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            'font-family="Amiri, \'Noto Naskh Arabic\', serif">'),
           f'<rect width="{w}" height="{h}" fill="#ffffff"/>']
    if title:
        out.append(f'<text x="{_PAD}" y="20" font-size="14" fill="#12201b" font-family="sans-serif">{_esc(title)}</text>')
    by_id = {n["id"]: n for n in tree["nodes"]}
    for n in tree["nodes"]:                                    # the lines first, under the knots
        p = by_id.get(n["parent"])
        if p is None:
            continue
        y1 = top + _PAD + p["depth"] * _H + 44
        y2 = top + _PAD + n["depth"] * _H
        stroke = 1 + min(n["chains"], 6)
        out.append(f'<path d="M{p["x"]} {y1} C{p["x"]} {(y1 + y2) // 2} {n["x"]} {(y1 + y2) // 2} {n["x"]} {y2}" '
                   f'fill="none" stroke="#b8963e" stroke-width="{stroke}" stroke-opacity="0.75"/>')
    fills = {"prophet": ("#946c1c", "#ffffff", ""), "narrator": ("#0d5c50", "#ffffff", ""),
             "unread": ("#ffffff", "#53625c", ' stroke="#8a9993" stroke-dasharray="4 3"'),
             "book": ("#e9eeeb", "#12201b", ' stroke="#d5ded9"')}
    for n in tree["nodes"]:
        fill, ink, extra = fills[n["kind"]]
        x, y = n["x"] - (_W - 14) // 2, top + _PAD + n["depth"] * _H
        out.append(f'<rect x="{x}" y="{y}" width="{_W - 14}" height="44" rx="10" fill="{fill}"{extra}/>')
        size = 13 if n["kind"] == "book" else 16
        font = ' font-family="sans-serif"' if n["kind"] == "book" else ' direction="rtl"'
        out.append(f'<text x="{n["x"]}" y="{y + 27}" font-size="{size}" fill="{ink}" text-anchor="middle"{font}>'
                   f'{_esc(_book(n["label"]) if n["kind"] == "book" else _short(n["label"]))}</text>')
        if n["kind"] != "book" and n["chains"] > 1:
            out.append(f'<text x="{x + _W - 22}" y="{y + 14}" font-size="10" fill="{ink}" text-anchor="end" '
                       f'font-family="sans-serif">×{n["chains"]}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
