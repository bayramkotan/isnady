"""Genealogies (GEN1): the family trees isnady draws — Qt-free; the Genealogies page and `iy tree` use it.

Bayram (2026-10-11): "Hani râvilerin, âlimlerin şecereleri? Peygamberlerin soy ağacı?"

Four trees:
1. **The prophets** — from Adam to Muhammad ﷺ, as the classical historians give it (Ibn Hisham, Ibn Sa'd,
   al-Tabari, Ibn Kathir); a link whose generations are not known is a *gap*, a report the sources differ on is
   *disputed*, each with a note (`assets/genealogy/trees.json`, written for isnady).
2. **Quraysh** — the Prophet's family ﷺ, the four caliphs' lineages joining his, the Umayyads, the Imams of the
   Shia (each tradition's figures shown as they are; nothing is weighed).
3. **A narrator's family** — read from the narrators' own names: "X b. Y b. Z" is the son of "Y b. Z" when exactly
   one narrator of the same tradition has that name and his generation is not later. A tree found this way is a
   reading of the names, said so on the page, not a genealogist's verdict.
4. **A narrator's line of learning** (al-silsila al-'ilmiyya) — his teachers above him and his students below,
   counted from the imported chains (the same relation as the Narrators page).
"""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass, field
from functools import lru_cache
from importlib import resources

from isnady.core import i18n
from isnady.core.normalize import normalize


@dataclass
class Node:
    id: str
    names: dict                     # en, tr, ar
    kind: str = "person"            # prophet, caliph, imam, person, narrator
    parent: str | None = None
    gap: bool = False               # generations between it and its parent not known (drawn dashed)
    disputed: dict | None = None    # a note: the reports differ
    note: dict | None = None
    person_id: int | None = None    # a narrator in the database
    count: int | None = None        # how often (teacher / student links)
    children: list[str] = field(default_factory=list)
    claim: bool = False             # a seyyid lineage's link with no document (SEY1): drawn dashed, never "proven"
    proofs: list | None = None      # a seyyid lineage's documents for the link to the parent (SEY1)
    lineage: str | None = None      # the seyyid lineage the node belongs to (SEY1)
    female: bool = False            # a woman (Maryam, Fatima …): "daughter of", and her son's "mother" (2026-12-21)

    def name(self, lang: str | None = None) -> str:
        code = lang or i18n.language()
        if code == "tr":
            return self.names.get("tr") or self.names.get("en") or ""
        if code in ("ar", "fa", "prs", "ps", "ur", "ug"):
            return self.names.get("ar") or self.names.get("en") or ""
        return self.names.get("en") or self.names.get("tr") or ""

    def text(self, which: str, lang: str | None = None) -> str:
        d = getattr(self, which) or {}
        code = lang or i18n.language()
        return d.get(code) or d.get("en") or ""


@dataclass
class Tree:
    key: str
    title: str
    root: str
    nodes: dict[str, Node]
    up: str | None = None           # for a line of learning: the root of the teachers' side (drawn above)

    def walk(self, start: str | None = None, depth: int = 0):
        """(node, depth) in order, the root first."""
        node = self.nodes[start or self.root]
        yield node, depth
        for c in node.children:
            yield from self.walk(c, depth + 1)


# ---------------------------------------------------------------------- the written trees
@lru_cache(maxsize=1)
def _data() -> dict:
    path = resources.files("isnady.assets").joinpath("genealogy", "trees.json")
    return json.loads(path.read_text(encoding="utf-8"))


WRITTEN = ("prophets", "quraysh")


def written(key: str, lang: str | None = None) -> Tree:
    d = _data()["trees"][key]
    code = lang or i18n.language()
    nodes = {}
    for x in d["nodes"]:
        nodes[x["id"]] = Node(x["id"], {"en": x["en"], "tr": x["tr"], "ar": x["ar"]}, x.get("kind", "person"),
                              x.get("parent"), bool(x.get("gap")), x.get("disputed"), x.get("note"),
                              female=bool(x.get("female")))
    for n in nodes.values():
        if n.parent:
            nodes[n.parent].children.append(n.id)
    title = d["title"].get(code) or d["title"]["en"]
    return Tree(key, title, d["root"], nodes)


def seyyid(lineages: list[dict], lang: str | None = None) -> Tree:
    """The seyyid lineages (SEY1) as one tree: the Prophet ﷺ, Fatima al-Zahra', al-Hasan and al-Husayn from the
    Quraysh tree, and under them each lineage from its first ancestor down to its descendant; a link with no
    document is a claim."""
    from isnady.core import seyyid as sey

    code = lang or i18n.language()
    q = {x["id"]: x for x in _data()["trees"]["quraysh"]["nodes"]}
    nodes: dict[str, Node] = {}
    for key, parent, kind in (("muhammad", None, "prophet"), ("fatima", "muhammad", "person"),
                              ("hasan", "fatima", "imam"), ("husayn", "fatima", "imam")):
        x = q[key]
        nodes[key] = Node(key, {"en": x["en"], "tr": x["tr"], "ar": x["ar"]}, kind, parent,
                          female=bool(x.get("female")))
    nodes["hasan"].note = nodes["husayn"].note = {
        "en": "Son of 'Ali b. Abi Talib and Fatima al-Zahra', daughter of the Prophet ﷺ.",
        "tr": "Ali b. Ebî Tâlib ile Hz. Peygamber'in ﷺ kızı Fâtımatü'z-Zehrâ'nın oğlu.",
        "ar": "ابن علي بن أبي طالب وفاطمة الزهراء بنت رسول الله ﷺ."}
    for lin in lineages:
        parent = lin["line"]
        people = lin["people"]
        for k in range(len(people) - 1, -1, -1):
            p = people[k]
            nid = f"s:{lin.get('id', '')}:{k}"
            good = [d for d in p.get("proofs") or [] if sey.proof_ok(d)]
            place, died = " ".join(str(p.get("place") or "").split()), " ".join(str(p.get("died") or "").split())
            note = {c: ", ".join(x for x in (place, (w + " " + died) if died else "") if x)
                    for c, w in (("en", "d."), ("tr", "v."), ("ar", "ت"))}
            nodes[nid] = Node(nid, {"en": sey.person_name(p, "en"), "tr": sey.person_name(p, "en"),
                                    "ar": " ".join(str(p.get("name_ar") or "").split())},
                              "person", parent, note=note if note["en"] else None,
                              claim=not good, proofs=good, lineage=lin.get("id"))
            parent = nid
    for n in nodes.values():
        if n.parent:
            nodes[n.parent].children.append(n.id)
    titles = {"en": "Seyyid lineages", "tr": "Seyyid şecereleri", "ar": "أنساب السادة"}
    return Tree("seyyid", titles.get(code, titles["en"]), "muhammad", nodes)


def sources() -> str:
    return _data()["_about"]


def path_to(tree: Tree, node_id: str) -> list[Node]:
    """The line from the root down to a node."""
    out, current = [], tree.nodes.get(node_id)
    while current:
        out.insert(0, current)
        current = tree.nodes.get(current.parent) if current.parent else None
    return out


def find(tree: Tree, text: str) -> list[Node]:
    words = normalize(text).casefold().split()
    out = []
    for n in tree.nodes.values():
        hay = normalize(" ".join(n.names.values())).casefold()
        if words and all(w in hay for w in words):
            out.append((len(hay), n))
    out.sort(key=lambda x: x[0])        # the closest name first: "Musa" is Moses before "'Imran, father of Musa"
    return [n for _l, n in out]


# ---------------------------------------------------------------------- narrators' families, from their names
_NAME_HEAD = ("عبد", "عبيد", "أبو", "أبي", "أبا", "أم")


def _segments(name: str) -> list[str]:
    """The names of a nasab: "يحيى بن سعيد بن قيس الأنصاري" → ["يحيى", "سعيد", "قيس"] (normalised; nisbas dropped)."""
    from isnady.core.rijal import display_name

    parts = re.split(r"\s+(?:بن|ابن|بنت)\s+", display_name(name).strip())
    out = []
    for p in parts:
        words = [w for w in p.split() if w]
        if not words:
            break
        take = 2 if len(words) > 1 and (words[0] in _NAME_HEAD or words[1] == "الله") else 1
        out.append(normalize(" ".join(words[:take])))
    return out


def _family_edges(conn: sqlite3.Connection) -> tuple[dict, dict]:
    """(father of, sons of): read from every narrator's name once per change of the database and kept
    (core.cache: in memory and cache/family-edges.json)."""
    from isnady.core import cache

    return cache.kept(conn, "family-edges", _family_edges_counted)


def _family_edges_counted(conn: sqlite3.Connection) -> tuple[dict, dict]:
    people = conn.execute("SELECT id, name_ar, COALESCE(tradition, 'sunni'), tabaqa FROM persons").fetchall()
    segs = {pid: _segments(name or "") for pid, name, _t, _tb in people}
    info = {pid: (trad, tab) for pid, _n, trad, tab in people}
    index: dict = {}
    for pid, s in segs.items():
        for k in (2, 3):
            if len(s) >= k:
                index.setdefault((info[pid][0], tuple(s[:k])), []).append(pid)
    father: dict[int, int] = {}
    for pid, s in segs.items():
        if len(s) < 3:                                  # "X b. Y" alone names too many fathers
            continue
        want = tuple(s[1:4]) if len(s) >= 4 else tuple(s[1:3])
        found = [c for c in index.get((info[pid][0], want), []) if c != pid]
        ts = info[pid][1]
        # a father of a later generation than his son is not him; of two of the same name, the one who can be
        found = [c for c in found if not (info[c][1] and ts and info[c][1] > ts)]
        if len(found) > 1 and ts:
            earlier = [c for c in found if info[c][1] and info[c][1] < ts]
            found = earlier if len(earlier) == 1 else found
        if len(found) != 1:
            continue
        f = found[0]
        father[pid] = f
    sons: dict[int, list[int]] = {}
    for s, f in father.items():
        sons.setdefault(f, []).append(s)
    return father, sons


def family(conn: sqlite3.Connection, person_id: int) -> Tree | None:
    """A narrator's family as his and his kin's names give it: his forefathers (as far as they are narrators)
    and every descendant of the eldest of them. None when the names show no kin."""
    father, sons = _family_edges(conn)
    top = person_id
    seen = {top}
    while top in father and father[top] not in seen:
        top = father[top]
        seen.add(top)
    if top == person_id and person_id not in sons:
        return None
    nodes: dict[str, Node] = {}

    def add(pid: int, parent: str | None):
        node = _person_node(conn, pid, parent)
        nodes[node.id] = node
        if parent:
            nodes[parent].children.append(node.id)
        for s in sorted(sons.get(pid, [])):
            if f"p{s}" not in nodes:
                add(s, node.id)
    add(top, None)
    return Tree("family", i18n.t("Family"), f"p{top}", nodes)


def family_count(conn: sqlite3.Connection) -> int:
    father, _sons = _family_edges(conn)
    return len(father)


def _person_node(conn: sqlite3.Connection, pid: int, parent: str | None, count: int | None = None) -> Node:
    from isnady.core import narrators

    row = conn.execute("SELECT name_ar FROM persons WHERE id = ?", (pid,)).fetchone()
    reading, arabic = narrators.reading(conn, pid, row[0] if row else "")
    return Node(f"p{pid}", {"en": reading or arabic, "tr": reading or arabic, "ar": arabic}, "narrator", parent,
                person_id=pid, count=count)


# ---------------------------------------------------------------------- a narrator's line of learning
def learning(conn: sqlite3.Connection, person_id: int, depth: int = 2, width: int = 4) -> Tree:
    """His teachers (and theirs) above him, his students (and theirs) below — the most frequent `width` at each
    step, from the imported chains. Two trees joined at him: `up` is the teachers' side."""
    from isnady.core import narrators

    nodes: dict[str, Node] = {}
    root = _person_node(conn, person_id, None)
    nodes[root.id] = root
    used = {person_id}

    def grow(pid: int, node_id: str, side: str, level: int, prefix: str):
        if level >= depth:
            return
        rel = narrators.relations(conn, pid, limit=width * 3)[side]
        for r in [r for r in rel if r["id"] not in used][:width]:
            used.add(r["id"])
            child = _person_node(conn, r["id"], node_id, r["count"])
            child.id = f"{prefix}{r['id']}"
            nodes[child.id] = child
            nodes[node_id].children.append(child.id)
            grow(r["id"], child.id, side, level + 1, prefix)

    # the teachers hang from a copy of the root, so the two sides can be laid out apart and joined at him
    up = Node("up", root.names, "narrator", None, person_id=person_id)
    nodes["up"] = up
    grow(person_id, "up", "teachers", 0, "t")
    grow(person_id, root.id, "students", 0, "s")
    return Tree("learning", i18n.t("Line of learning"), root.id, nodes, up="up")


# ---------------------------------------------------------------------- text (the command line)
def as_text(tree: Tree, lang: str = "en") -> str:
    lines = [tree.title]
    if tree.up:
        lines.append("  " + i18n.t("teachers (above):"))
        for n, d in list(tree.walk(tree.up))[1:]:
            lines.append("    " + "  " * (d - 1) + "↑ " + _line(n, lang))
        lines.append("  " + i18n.t("students (below):"))
    for n, d in tree.walk():
        lines.append("  " + "  " * d + ("└ " if d else "") + _line(n, lang))
    return "\n".join(lines)


def _line(n: Node, lang: str) -> str:
    text = n.name(lang)
    if n.names.get("ar") and lang != "ar" and n.names["ar"] != text:
        text += f"  {n.names['ar']}"
    if n.count:
        text += f"  ({n.count})"
    if n.gap:
        text += "   [" + i18n.t("generations between not known") + "]"
    if n.disputed:
        text += "   [" + i18n.t("disputed") + "]"
    return text


# ------------------------------------------------------------------ the prophets in the hadith (GEN1-H, 2026-10-18)
# Bayram: "Peygamberlere şecere kısmında tıklayınca ilgili hadisler çıksın (daha sonra Kur'an'dan âyetlere
# yönlendirsin)". A prophet is found in the hadith texts by the words that can only mean him — his name with
# "عليه السلام", "نبي الله …", and the phrases the hadith use of him ("يونس بن متى", "ابن مريم", "خليل الرحمن") —
# never by his bare name, which is also the name of many narrators (Musa b. Isma'il, Abu Musa, Yunus b. Yazid), nor
# by "X b. Y" when a narrator bears it too (Ishaq b. Ibrahim, Sulayman b. Dawud, Yahya b. Zakariyya). A match that
# stands after "أبي الحسن", "بن" … is another man (on road B "أبي الحسن موسى عليه السلام" is Imam al-Kazim).
# on road B "موسى عليه السلام" is most often Imam Musa al-Kazim ("أبي إبراهيم موسى", "لابنها موسى"): there the prophet
# Musa is found only by the phrases that are his alone (موسى بن عمران, كليم الله, يا موسى …)
_ROAD_B_ONLY_OWN = {"musa"}
_NOT_HIM = re.compile(r"(?:^|\s)(?:بن|ابن|ابو|ابي|ابا|ام|عبد|الحسن|جعفر)\s+$")
_HONOURED = ("عليه السلام", "عليه الصلاة والسلام", "صلى الله عليه وسلم", "صلوات الله عليه")
PROPHET_WORDS: dict[str, tuple[str, tuple[str, ...]]] = {
    "adam": ("آدم", ("خلق الله آدم", "خلق آدم", "يا آدم", "احتج آدم", "فيأتون آدم", "أبو البشر", "أبونا آدم",
                     "آدم وموسى", "حاج آدم")),
    "shith": ("شيث", ()),
    "idris": ("إدريس", ("مرحبا بالنبي الصالح والأخ الصالح ثم مررت بإدريس", "بإدريس")),
    "nuh": ("نوح", ("يا نوح", "فيأتون نوحا", "أول الرسل", "قوم نوح", "نوحا")),
    "hud": ("هود", ("قوم هود", "عاد قوم هود")),
    "salih": ("صالح النبي", ("ناقة صالح", "قوم صالح", "نبي الله صالح")),
    "ibrahim": ("إبراهيم", ("خليل الرحمن", "خليل الله", "ملة إبراهيم", "آل إبراهيم", "فيأتون إبراهيم", "أبينا إبراهيم",
                            "اختتن إبراهيم", "إبراهيم خليل")),
    "lut": ("لوط", ("قوم لوط", "يرحم الله لوطا", "آل لوط")),
    "ismail": ("إسماعيل", ("أبيكم إسماعيل", "بني إسماعيل", "ولد إسماعيل", "أم إسماعيل")),
    "ishaq": ("إسحاق", ("بني إسحاق",)),
    "yaqub": ("يعقوب", ("إسرائيل يعقوب",)),
    "yusuf": ("يوسف", ("صواحب يوسف", "إخوة يوسف", "الكريم ابن الكريم ابن الكريم", "شطر الحسن")),
    "ayyub": ("أيوب", ("بينا أيوب", "أيوب يغتسل")),
    "shuayb": ("شعيب", ("قوم شعيب", "خطيب الأنبياء")),
    "dhulkifl": ("ذو الكفل", ("ذا الكفل", "ذي الكفل")),
    "musa": ("موسى", ("موسى بن عمران", "يا موسى", "فيأتون موسى", "نبي الله موسى", "كليم الله", "لقي آدم موسى",
                      "احتج آدم وموسى", "صلاة موسى", "صوم موسى", "نجى الله موسى")),
    "harun": ("هارون", ("هارون من موسى", "هارون أخي", "هارون أخو موسى")),
    "ilyas": ("إلياس", ()),
    "alyasa": ("اليسع", ()),
    "yunus": ("يونس", ("يونس بن متى", "ذا النون", "ذو النون", "دعوة ذي النون", "صاحب الحوت")),
    "dawud": ("داود", ("صيام داود", "صوم داود", "صلاة داود", "نبي الله داود", "آل داود", "مزامير آل داود",
                       "داود النبي", "زبور")),
    "sulayman": ("سليمان", ("نبي الله سليمان", "سليمان بن داود عليهما السلام")),
    "zakariyya": ("زكريا", ("كان زكريا نجارا", "زكريا نجارا")),
    "yahya": ("يحيى", ("يحيى بن زكريا عليهما السلام", "ابني الخالة")),
    "isa": ("عيسى", ("ابن مريم", "عيسى ابن مريم", "عيسى بن مريم", "المسيح ابن مريم", "روح الله", "فيأتون عيسى",
                     "ينزل عيسى", "نزول عيسى")),
}


def prophet_phrases(node_id: str) -> list[str]:
    """The phrases (normalized) that name this prophet in a hadith text; [] for one the hadith do not name."""
    entry = PROPHET_WORDS.get(node_id)
    if not entry:
        return []
    name, extra = entry
    out = [f"{name} {h}" for h in _HONOURED] + [f"نبي الله {name}"] + list(extra)
    seen, phrases = set(), []
    for p in out:
        n = " ".join(normalize(p).split())
        if len(n) >= 3 and n not in seen:
            seen.add(n)
            phrases.append(n)
    return phrases


def _names_him(norm: str, phrases: list[str], name: str) -> bool:
    """A phrase beginning with his name counts only where no "أبي الحسن", "بن" … stands just before it."""
    for p in phrases:
        start = norm.find(p)
        while start >= 0:
            if not p.startswith(name) or not _NOT_HIM.search(norm[max(0, start - 12):start]):
                return True
            start = norm.find(p, start + 1)
    return False


def _really_him(conn: sqlite3.Connection, hadith_id: int, phrases: list[str], name: str) -> bool:
    """Whether a text of this hadith names him (_names_him)."""
    if not phrases:
        return False
    return any(_names_him(norm, phrases, name) for (norm,) in conn.execute(
        "SELECT n.norm FROM text_norm n JOIN texts t ON t.id = n.text_id WHERE t.hadith_id = ?", (hadith_id,)))


def _prophet_found(conn: sqlite3.Connection, node_id: str) -> list[list]:
    """[road, book key, number, number_sort, hadith id] of every hadith whose texts name this prophet, in no order.

    PERF4 (2026-12-23): the texts the index finds come with their folded words in the same read, and each is looked
    at here — not one more read per hadith (1,950 of them for Adam on 448 books: 0.4 s alone, 40 s on a cold disk or
    beside the written sources' count). Kept per prophet until the database changes (core.cache)."""
    phrases = prophet_phrases(node_id)
    if not phrases:
        return []
    name = " ".join(normalize(PROPHET_WORDS[node_id][0]).split())
    honoured = {" ".join(normalize(f"{PROPHET_WORDS[node_id][0]} {h}").split()) for h in _HONOURED}
    road_b_own = [p for p in phrases if p not in honoured] if node_id in _ROAD_B_ONLY_OWN else phrases
    has_fts = conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'texts_fts'").fetchone() is not None
    if has_fts:
        match = " OR ".join('"' + p.replace('"', "") + '"' for p in phrases)
        rows = conn.execute(
            """SELECT t.hadith_id, c.key, h.number, h.number_sort, COALESCE(c.tradition, 'sunni'), n.norm
               FROM texts_fts f JOIN text_norm n ON n.text_id = f.rowid JOIN texts t ON t.id = f.rowid
               JOIN hadiths h ON h.id = t.hadith_id JOIN collections c ON c.id = h.collection_id
               WHERE texts_fts MATCH ?""", (match,))
    else:                                   # an SQLite without FTS5: the normalized texts, read one by one
        rows = conn.execute(
            """SELECT h.id, c.key, h.number, h.number_sort, COALESCE(c.tradition, 'sunni'), n.norm
               FROM text_norm n JOIN texts t ON t.id = n.text_id JOIN hadiths h ON h.id = t.hadith_id
               JOIN collections c ON c.id = h.collection_id""")
    found: dict[int, list] = {}
    for hid, key, number, sort, trad, norm in rows:
        if hid in found:
            continue
        own = road_b_own if trad == "shia" else phrases
        # a text without any phrase cannot name him: the cheap test first, then where each phrase stands
        if any(p in norm for p in own) and _names_him(norm, own, name):
            found[hid] = ["shia" if trad == "shia" else "sunni", key, number, sort or 0, hid]
    return list(found.values())


def prophets_counted(conn: sqlite3.Connection) -> bool:
    """Whether every prophet's hadith are kept for the database as it is now (core.cache)."""
    from isnady.core import cache

    return all(cache.ready(conn, f"prophet-hadith-{node}") is not None for node in PROPHET_WORDS)


def count_prophets(conn: sqlite3.Connection) -> None:
    """Every prophet's hadith counted and kept, so the Genealogies open at once (core.stats_jobs, PERF4)."""
    from isnady.core import cache

    for node in PROPHET_WORDS:
        cache.kept(conn, f"prophet-hadith-{node}", lambda c, n=node: _prophet_found(c, n))


def prophet_hadith(conn: sqlite3.Connection, node_id: str, limit: int = 60) -> dict:
    """The hadith whose texts name this prophet: {"total", "by_road": {"sunni": [...], "shia": [...]}}, each item
    {"hadith_id", "book", "number"} in the books' reading order — the two roads apart (SH1)."""
    from isnady.core import books as core_books
    from isnady.core import cache

    phrases = prophet_phrases(node_id)
    out = {"total": 0, "by_road": {"sunni": [], "shia": []}, "phrases": phrases, "counts": {"sunni": 0, "shia": 0}}
    if not phrases:
        return out
    found = cache.kept(conn, f"prophet-hadith-{node_id}", lambda c: _prophet_found(c, node_id))
    every = core_books.all_books(conn, include_inactive=True)
    order = {b["key"]: i for i, b in enumerate(every)}
    off = {b["key"] for b in every if not b["active"]}
    items = sorted((road, order.get(key, 999), sort, hid, key, number)
                   for road, key, number, sort, hid in found if key not in off)
    out["total"] = len(items)
    for road, _o, _s, hid, key, number in items:
        if len(out["by_road"][road]) < limit:
            out["by_road"][road].append({"hadith_id": hid, "book": key, "number": number})
    out["counts"] = {r: sum(1 for i in items if i[0] == r) for r in ("sunni", "shia")}
    return out


# ------------------------------------------------------------------ the written lives in the written trees (GEN1-L)
# A person with a written life (core.lives) who stands in a written tree: from his life to his place in the tree, and
# from his box in the tree to his life. The tree and the node id of each.
LIFE_NODES: dict[str, tuple[str, str]] = {
    "muhammad": ("quraysh", "muhammad"), "abu-bakr": ("quraysh", "abubakr"), "umar": ("quraysh", "umar"),
    "uthman": ("quraysh", "uthman"), "ali": ("quraysh", "ali"), "fatima": ("quraysh", "fatima"),
    "hasan-b-ali": ("quraysh", "hasan"), "husayn-b-ali": ("quraysh", "husayn"),
    "ibn-abbas": ("quraysh", "abdallah_ibnabbas"), "muawiya": ("quraysh", "muawiya"),
}


def node_life(tree_key: str, node_id: str) -> str | None:
    """The written life of the person in this box of this tree, or None."""
    return next((life for life, (t, n) in LIFE_NODES.items() if t == tree_key and n == node_id), None)
