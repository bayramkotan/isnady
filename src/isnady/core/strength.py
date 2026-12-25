"""The strength of a hadith's roads (0.8.33, 2026-12-18: "bu hadisin doğruluğunu bu grafik üzerinden en bilimsel nasıl
hesaplayabiliriz?"): how likely the words reached the books from the Prophet ﷺ through at least one road, on the tree of
its narrations (core.isnad_tree) — a model of the chains, not a verdict on the hadith.

The model, in four steps, the same in isnady, isnady-rs and isnady mobile:

1. Every narrator has a reliability r — the chance that he passed on what he heard as he heard it — with a range (lo,
   hi) of how sure that is. It comes from his critic's category (the first verdict: Ibn Hajar's twelve ranks in the
   Taqrib on the Sunni road, the Imami categories on the Shia road) through the table RANKS below: an assumption,
   written out and shown, not a measurement. A narrator identified without a verdict, or not identified at all, is
   given the narrators of his book (empirical Bayes): the mean of the identified narrators of that book's chains,
   Companions left out, and their range from the 10th percentile of their low ends to the 90th of their high ends — a man in al-Bukhari's chains is most
   likely of the kind al-Bukhari took from; a book with fewer than PRIOR_MIN ranked links gives the wide UNKNOWN range.
   The result names how many such narrators it rests on.
2. The tree: the Prophet ﷺ at the top, each narrator below, the books at the foot. The words reach the foot through
   a knot when its narrator passed them on (r) and at least one road below him carries them on:
       R(knot) = r · (1 − Π over the roads below (1 − R(road)))      (a book: R = 1)
   exact on a tree. Errors of different narrators are taken as independent — the assumption of every count of roads
   (mutaba'a, shahid): two narrators who err together count as one.
3. The range: R rises with every r, so all narrators at the foot of their range give the lowest R and all at the top
   the highest — the exact bounds over those ranges, no sampling: the same figure every time and in every program.
   A road on which fewer than MIN_MEN narrators are read is CUT SHORT (mu'allaq, or a second road that goes on from
   the chain before it): the narrators dropped between count as one unknown man (rank 9, majhul), as the classical
   rule takes the dropped narrator.
4. What it rests on: the TRUNK — the narrators every road passes through from the top (up to the common link):
   no number of roads below him makes the hadith stronger than the trunk (the classical tafarrud, gharib at that
   level); the WEAKEST narrator of each road (a road is as strong as its weakest link); and the narrators whose range
   moves the result the most (sensitivity: R with him at the foot and at the top of his range, the others in the
   middle) — where the result would change if he were known better.

The words: 90% and above "Strong", 75% "Good", 50% "Weak", below "Very weak"; "uncertain" when the range is 40 points or
wider. Percentages are whole numbers, rounded half up, the same in every program.
"""

from __future__ import annotations

import sqlite3

from isnady.core.i18n import N_

METHOD = "isnady-strength-1"

# rank → (reliability, low, high). Ibn Hajar, Taqrib al-Tahdhib, the twelve ranks of his introduction.
RANKS = {
    1: (0.995, 0.99, 1.00),    # the Companions
    2: (0.99, 0.98, 0.997),    # the highest praise: awthaq al-nas, thiqa thiqa, thiqa hafiz
    3: (0.985, 0.97, 0.995),   # thiqa, mutqin, thabt
    4: (0.96, 0.93, 0.98),     # saduq, la ba's bihi
    5: (0.92, 0.86, 0.96),     # saduq with lapses: yahim, sayyi' al-hifz, taghayyara
    6: (0.85, 0.75, 0.92),     # maqbul — accepted where followed, soft otherwise
    7: (0.75, 0.60, 0.88),     # mastur, majhul al-hal
    8: (0.60, 0.45, 0.75),     # da'if
    9: (0.55, 0.30, 0.75),     # majhul
    10: (0.30, 0.15, 0.45),    # matruk, wahi
    11: (0.10, 0.03, 0.20),    # accused of lying
    12: (0.02, 0.00, 0.05),    # liar, forger
}
# the Imami categories (core.shia_rijal): thiqa, praised (mamduh), muwaththaq (a thiqa of another school), weak
RANKS_SHIA = {
    1: (0.985, 0.97, 0.995),
    2: (0.95, 0.90, 0.98),
    3: (0.97, 0.94, 0.99),
    4: (0.60, 0.40, 0.75),
}
# Calibrated so that a connected chain of thiqat stays at or above 90% ("Strong", the level of a sahih chain) up to
# seven links, a saduq keeps it near the level of a hasan one (75–90%), and one da'if takes it below. One probability
# per link — that he passed THIS narration on as he heard it — not a judgement of the man.
UNKNOWN = (0.75, 0.30, 0.99)        # no book to learn from: anyone from a liar to a hafiz
PRIOR_MIN = 30                      # ranked links a book needs before its narrators stand for the unknown
SURE = (1.0, 1.0, 1.0)              # the Prophet ﷺ, and the book at the foot
GAP = RANKS[9]                      # a road cut short: the narrators dropped stand as one unknown man (majhul)
MIN_MEN = 2                         # fewer narrators than this read on a road: cut short (no compiler heard a
                                    # Companion; "وعن أبي هريرة" goes on from the chain before it)

WORDS = [(90, N_("Strong")), (75, N_("Good")), (50, N_("Weak")), (0, N_("Very weak"))]
UNCERTAIN = 40                      # a range this many points wide or wider is called uncertain
DECISIVE = 5                        # how many narrators the sensitivity lists


def pct(x: float) -> int:
    """A share as a whole percentage, rounded half up (the same in Rust: (x * 100 + 0.5).floor())."""
    return int(x * 100 + 0.5)


def word(p: int) -> str:
    return next(w for limit, w in WORDS if p >= limit)


def _table(scheme: str | None) -> dict:
    return RANKS_SHIA if scheme == "shia" else RANKS


def verdict(conn: sqlite3.Connection, person_id: int) -> tuple:
    """(scheme, rank, phrase) of a narrator's first verdict, or (None, None, None)."""
    row = conn.execute("SELECT rank_scheme, rank, phrase FROM verdicts WHERE person_id = ? ORDER BY id LIMIT 1",
                       (person_id,)).fetchone()
    return tuple(row) if row else (None, None, None)


def prior(conn: sqlite3.Connection, collection: str) -> tuple[float, float, float, int]:
    """(r, lo, hi, links) of a book: the reliability of the identified, ranked narrators of its chains (every link
    counted, the Companions left out) — the mean, the 10th and the 90th percentile; UNKNOWN below PRIOR_MIN links."""
    rows = conn.execute(
        "SELECT v.rank_scheme, v.rank, COUNT(*) FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id "
        "JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id "
        "JOIN verdicts v ON v.id = (SELECT MIN(id) FROM verdicts WHERE person_id = l.person_id) "
        "WHERE c.key = ? AND l.person_id IS NOT NULL AND v.rank IS NOT NULL GROUP BY v.rank_scheme, v.rank",
        (collection,)).fetchall()
    ranked = [(_table(scheme)[rank], n) for scheme, rank, n in rows
              if rank in _table(scheme) and not (scheme != "shia" and rank == 1)]
    total = sum(n for _v, n in ranked)
    if total < PRIOR_MIN:
        r, lo, hi = UNKNOWN
        return r, lo, hi, total

    def at(which: int, share: float) -> float:
        seen = 0
        values = sorted((v[which], n) for v, n in ranked)
        for x, n in values:
            seen += n
            if seen >= share * total:
                return x
        return values[-1][0]

    # the mean (added one by one, as in Rust: Python's sum() compensates), the 10th percentile of the low ends and the
    # 90th of the high ends
    weight = 0.0
    for v, n in ranked:
        weight += v[0] * n
    return weight / total, at(1, 0.10), at(2, 0.90), total


def prior_kept(conn: sqlite3.Connection, collection: str) -> tuple[float, float, float, int]:
    """prior(), kept while the database is unchanged (0.8.53, in memory; 0.8.54, cache.kept): it reads every link of a book
    (30–70 ms for Bukhari), and a hadith's roads run through a dozen books — the Roads pane spent nearly all its time
    here."""
    from isnady.core import cache

    # 0.8.54: kept beside the books too (cache.kept), so a new start does not read every link of a book again
    return tuple(cache.kept(conn, f"strength-prior-{collection}", lambda c: prior(c, collection)))


def narrator(conn: sqlite3.Connection, person_id: int | None, book_prior: tuple | None = None) -> dict:
    """{r, lo, hi, scheme, rank, phrase, known} of one narrator (his first verdict, as stats_corpus counts him);
    known False: no verdict to read — the book's narrators stand for him (book_prior, else UNKNOWN)."""
    scheme, rank, phrase = verdict(conn, person_id) if person_id is not None else (None, None, None)
    if rank is not None and rank in _table(scheme):
        r, lo, hi = _table(scheme)[rank]
        return {"r": r, "lo": lo, "hi": hi, "scheme": scheme, "rank": rank, "phrase": phrase, "known": True}
    r, lo, hi = (book_prior or UNKNOWN)[:3]
    return {"r": r, "lo": lo, "hi": hi, "scheme": scheme, "rank": rank, "phrase": phrase, "known": False}


def _reach(nodes: list[dict], kids: dict[int, list[int]], value: dict[int, float], n: int) -> float:
    """R of knot n: its narrator passed the words on, and at least one road below carries them."""
    below = kids.get(n, [])
    if not below:
        return value[n]
    lost = 1.0
    for c in below:
        lost *= 1.0 - _reach(nodes, kids, value, c)
    return value[n] * (1.0 - lost)


def _reach_all(kids: dict[int, list[int]], value: dict[int, float], n: int, out: dict[int, float]) -> float:
    """Every knot's reach under `value`, each counted as _reach counts it (0.8.54)."""
    below = kids.get(n, [])
    if not below:
        r = value[n]
    else:
        lost = 1.0
        for c in below:
            lost *= 1.0 - _reach_all(kids, value, c, out)
        r = value[n] * (1.0 - lost)
    out[n] = r
    return r


def _reach_with(kids: dict[int, list[int]], value: dict[int, float], every: dict[int, float],
                parent: dict[int, int], root: int, k: int, v: float) -> float:
    """The top's reach with one knot at another value: only the knots above it counted again, in the order and the
    way _reach counts them, so the figure is _reach's to the digit (0.8.54: the sensitivity counted the whole tree
    again for every narrator, twice — a road of 270 knots 145,000 times)."""
    below = kids.get(k, [])
    if not below:
        cur = v
    else:
        lost = 1.0
        for c in below:
            lost *= 1.0 - every[c]
        cur = v * (1.0 - lost)
    n = k
    while n != root:
        p = parent[n]
        lost = 1.0
        for c in kids[p]:
            lost *= 1.0 - (cur if c == n else every[c])
        cur = value[p] * (1.0 - lost)
        n = p
    return cur


def analyse(conn: sqlite3.Connection, hadith_id: int) -> dict:
    """{method, reaches, narrations, r, lo, hi, percent, low, high, word, uncertain, trunk, ceiling, roads, decisive,
    unknown, priors, nodes} — see the module's words. `reaches` False (no road reaches the Prophet ﷺ): nothing is computed."""
    from isnady.core import isnad_tree

    tree = isnad_tree.build(conn, hadith_id)
    nodes = tree["nodes"]
    out = {"method": METHOD, "reaches": False, "narrations": tree["narrations"], "nodes": []}
    top = [n for n in nodes if n["parent"] == -1 and n["kind"] == "prophet"]
    if not top:
        return out
    root = top[0]["id"]
    kids: dict[int, list[int]] = {}
    for n in nodes:
        kids.setdefault(n["parent"], []).append(n["id"])
    # only the subtree under the Prophet ﷺ
    inside, stack = set(), [root]
    while stack:
        n = stack.pop()
        inside.add(n)
        stack.extend(kids.get(n, []))
    # each knot's book: the first book below it (its leftmost leaf); a book's narrators stand for its unknown men
    def first_book(n: int) -> int:
        while kids.get(n):
            n = kids[n][0]
        return n

    priors: dict[str, tuple] = {}
    info: dict[int, dict] = {}
    for n in nodes:
        if n["id"] not in inside:
            continue
        if n["kind"] in ("prophet", "book"):
            r, lo, hi = SURE
            gap = False
            if n["kind"] == "book":
                men, at = 0, n["parent"]
                while at != -1:
                    men += nodes[at]["kind"] in ("narrator", "unread")
                    at = nodes[at]["parent"]
                if men < MIN_MEN:
                    (r, lo, hi), gap = GAP, True
            info[n["id"]] = {"r": r, "lo": lo, "hi": hi, "scheme": None, "rank": None, "phrase": None, "known": True,
                             "gap": gap}
            continue
        hid = nodes[first_book(n["id"])].get("hadith")
        key = conn.execute("SELECT c.key FROM hadiths h JOIN collections c ON c.id = h.collection_id WHERE h.id = ?",
                           (hid,)).fetchone()
        key = key[0] if key else ""
        if key not in priors:
            priors[key] = prior_kept(conn, key)
        info[n["id"]] = narrator(conn, n.get("person") if n["kind"] == "narrator" else None, priors[key])
    mid = {k: v["r"] for k, v in info.items()}
    low = {k: v["lo"] for k, v in info.items()}
    high = {k: v["hi"] for k, v in info.items()}
    r = _reach(nodes, kids, mid, root)
    lo = _reach(nodes, kids, low, root)
    hi = _reach(nodes, kids, high, root)
    # the trunk: from the top while a knot has one road below it (the common link is its last narrator)
    trunk, at = [], root
    while len(kids.get(at, [])) == 1 and nodes[kids[at][0]]["kind"] != "book":
        at = kids[at][0]
        trunk.append(at)
    ceiling = 1.0
    for k in trunk:
        ceiling *= mid[k]
    # every road from the top to a book: its product and its weakest narrator
    roads = []
    for n in nodes:
        if n["id"] not in inside or n["kind"] != "book":
            continue
        path, at = [], n["parent"]
        while at != -1:
            path.append(at)
            at = nodes[at]["parent"]
        path.reverse()
        men = [k for k in path if nodes[k]["kind"] in ("narrator", "unread")]
        product = mid[n["id"]]
        for k in men:
            product *= mid[k]
        weakest = min(men, key=lambda k: (mid[k], men.index(k))) if men else None
        roads.append({"book": n["label"], "knots": men, "r": product, "percent": pct(product),
                      "weakest": weakest, "cut": info[n["id"]]["gap"]})
    # sensitivity: each narrator at the foot and at the top of his range, the others in the middle
    swings = []
    every: dict[int, float] = {}
    _reach_all(kids, mid, root, every)
    parent = {c: p for p, cs in kids.items() for c in cs}
    for k in sorted(inside):
        if nodes[k]["kind"] not in ("narrator", "unread"):
            continue
        r_lo = _reach_with(kids, mid, every, parent, root, k, low[k])
        r_hi = _reach_with(kids, mid, every, parent, root, k, high[k])
        swings.append({"knot": k, "low": pct(r_lo), "high": pct(r_hi), "swing": pct(r_hi) - pct(r_lo)})
    swings.sort(key=lambda s: (-s["swing"], s["knot"]))
    p, pl, ph = pct(r), pct(lo), pct(hi)
    out.update({
        "reaches": True, "r": r, "lo": lo, "hi": hi, "percent": p, "low": pl, "high": ph, "word": word(p),
        "uncertain": ph - pl >= UNCERTAIN, "trunk": trunk, "ceiling": pct(ceiling), "roads": roads,
        "decisive": [s for s in swings if s["swing"] > 0][:DECISIVE],
        "unknown": sum(1 for k in inside if nodes[k]["kind"] in ("narrator", "unread") and not info[k]["known"]),
        "priors": {k: {"r": pct(v[0]), "low": pct(v[1]), "high": pct(v[2]), "links": v[3]}
                   for k, v in sorted(priors.items())},
        "nodes": [dict(nodes[k], **{kk: info[k][kk] for kk in ("r", "lo", "hi", "scheme", "rank", "phrase", "known")},
                       percent=pct(info[k]["r"]), cut=info[k].get("gap", False)) for k in sorted(inside)],
    })
    return out


def level(r: float) -> int:
    """A narrator's colour step: 3 sure (≥ 0.90), 2 good (≥ 0.75), 1 weak (≥ 0.40), 0 very weak; the shared steps of
    every picture of it (desktop, mobile)."""
    return 3 if r >= 0.90 else 2 if r >= 0.75 else 1 if r >= 0.40 else 0
