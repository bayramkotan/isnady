"""Seyyid lineages, each link proven by a document of the archives (SEY1) — Qt-free; the Genealogies page, `iy seyyid`
and isnady.net use it.

Bayram (2026-11-28): "Bu çok önemli ---> seyyid şecereleri ---> Osmanlı arşivinden ispatla koyabilsin online
olarak!!!!" · (2026-12-02) "ok. yapsana".

A lineage (format isnady-seyyid-1) runs from a descendant up, person by person, to al-Hasan or al-Husayn b. 'Ali,
where the Quraysh tree takes it on to 'Ali, Fatima al-Zahra' and the Prophet ﷺ. Each person carries the documents
that prove his link to his father — the next person, or al-Hasan / al-Husayn for the last:

    {"format": "isnady-seyyid-1", "id": "…", "line": "husayn",
     "people": [{"name": "…", "name_ar": "…", "place": "…", "died": "…",
                 "proofs": [{"archive": "BOA", "fond": "C.ADL.", "dosya": "12", "gomlek": "345",
                             "defter": "", "sayfa": "", "hukum": "", "date": "1250", "kind": "nakib",
                             "image": "https://…", "note": ""}]}],
     "by": "…", "submitted": "2026-12-02", "approved": "2026-12-03", "note": ""}

A document proves a link only when it can be found again: the archive it is in, and its place there — a file
(fond, dosya, gömlek: the Ottoman Archive's way, BOA) or a register (defter and page) — or its picture. A link with
no such document is shown as a **claim**, never as proven; a lineage reaches the Prophet ﷺ "by documents" only when
every link of it is proven. isnady does not judge a document: it says what was given and where it can be seen.

Lineages are added on isnady.net (a form with the documents, looked at before they are published); the approved ones
are published at https://isnady.net/seyyid/export.json, which `iy seyyid update` and the Genealogies page download.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

# Closed until Bayram opens it (2026-12-03: "seyyid şecereleri şimdilik kapalı kalsın. Ben ne zaman açalım dersem
# açarız"): no Genealogies view, `iy seyyid` says so; isnady.net keeps /seyyid shut until isnady-db/seyyid/open exists.
OPEN = False

FORMAT = "isnady-seyyid-1"
EXPORT_URL = "https://isnady.net/seyyid/export.json"
LINES = ("hasan", "husayn")
KINDS = ("nakib", "secere", "huccet", "defter", "berat", "other")
KIND_NAMES = {"nakib": "a register of the naqib al-ashraf", "secere": "a genealogy (şecerename)",
              "huccet": "a court record (hüccet, sicil)", "defter": "a register (defter)",
              "berat": "a berat", "other": "another document"}
FIELDS = ("archive", "fond", "dosya", "gomlek", "defter", "sayfa", "hukum", "date", "kind", "image", "note")
_URL = re.compile(r"^https?://\S+$")


def _s(x) -> str:
    return " ".join(str(x or "").split())


def proof_ref(p: dict) -> str:
    """Where the document is, as one line: "BOA, C.ADL., 12/345" or "BOA, defter 1450, p. 23, no. 7"."""
    parts = [_s(p.get("archive"))]
    if _s(p.get("fond")) or _s(p.get("dosya")) or _s(p.get("gomlek")):
        parts.append(_s(p.get("fond")))
        parts.append("/".join(x for x in (_s(p.get("dosya")), _s(p.get("gomlek"))) if x))
    if _s(p.get("defter")):
        parts.append("defter " + _s(p.get("defter"))
                     + (", p. " + _s(p.get("sayfa")) if _s(p.get("sayfa")) else "")
                     + (", no. " + _s(p.get("hukum")) if _s(p.get("hukum")) else ""))
    return ", ".join(x for x in parts if x)


def proof_ok(p: dict) -> bool:
    """A document that can be found again: its archive, and its file (fond, dosya, gömlek), its register and page,
    or its picture."""
    if not isinstance(p, dict) or not _s(p.get("archive")):
        return False
    filed = all(_s(p.get(k)) for k in ("fond", "dosya", "gomlek"))
    registered = bool(_s(p.get("defter")) and _s(p.get("sayfa")))
    pictured = bool(_URL.match(_s(p.get("image"))))
    return filed or registered or pictured


def problems(lineage) -> list[str]:
    """What keeps a lineage from being read (empty when it can be): the format, its line, its people."""
    out = []
    if not isinstance(lineage, dict):
        return ["not a lineage (a JSON object)"]
    if lineage.get("format") != FORMAT:
        out.append(f"format is not {FORMAT}")
    if lineage.get("line") not in LINES:
        out.append("line is neither hasan nor husayn")
    people = lineage.get("people")
    if not isinstance(people, list) or not people:
        return out + ["no people"]
    for k, p in enumerate(people, 1):
        if not isinstance(p, dict) or not (_s(p.get("name")) or _s(p.get("name_ar"))):
            out.append(f"person {k} has no name")
            continue
        proofs = p.get("proofs", [])
        if not isinstance(proofs, list):
            out.append(f"person {k}: proofs is not a list")
            continue
        for j, d in enumerate(proofs, 1):
            if not isinstance(d, dict):
                out.append(f"person {k}, document {j}: not an object")
            elif d.get("kind") and d["kind"] not in KINDS:
                out.append(f"person {k}, document {j}: kind '{d['kind']}' is not one of {', '.join(KINDS)}")
            elif d.get("image") and not _URL.match(_s(d["image"])):
                out.append(f"person {k}, document {j}: the picture is not a web address")
    return out


def summary(lineage: dict) -> dict:
    """{generations, proven, claims, whole}: how many links, how many proven by a document, whether every one is."""
    links = [any(proof_ok(d) for d in p.get("proofs") or []) for p in lineage.get("people") or []]
    proven = sum(links)
    return {"generations": len(links), "proven": proven, "claims": len(links) - proven,
            "whole": bool(links) and proven == len(links)}


def person_name(p: dict, lang: str = "en") -> str:
    if lang in ("ar", "fa", "ur", "ps", "ug", "prs") and _s(p.get("name_ar")):
        return _s(p.get("name_ar"))
    return _s(p.get("name")) or _s(p.get("name_ar"))


# ---------------------------------------------------------------------- the lineages kept on this computer

def store_path() -> Path:
    from isnady.data.paths import data_dir

    return data_dir() / "seyyid.json"


def load(path: Path | None = None) -> list[dict]:
    """The lineages kept here (downloaded from isnady.net), the readable ones only, in their order."""
    p = path or store_path()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = data.get("lineages") if isinstance(data, dict) else data
    return [x for x in items or [] if not problems(x)]


def read_export(raw: bytes) -> list[dict]:
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or data.get("format") != FORMAT or not isinstance(data.get("lineages"), list):
        raise ValueError(f"not an {FORMAT} export")
    return [x for x in data["lineages"] if not problems(x)]


def update(url: str = EXPORT_URL) -> int:
    """Download the approved lineages from isnady.net and keep them; returns how many."""
    from isnady.data import fetch

    lineages = read_export(fetch.read_bytes(url))
    path = store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.part")
    tmp.write_text(json.dumps({"format": FORMAT, "source": url, "lineages": lineages}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    tmp.replace(path)
    return len(lineages)


def find(lineages: list[dict], key: str) -> dict | None:
    """A lineage by its id, or by a word of the descendant's name."""
    for x in lineages:
        if x.get("id") == key:
            return x
    low = key.casefold()
    for x in lineages:
        first = (x.get("people") or [{}])[0]
        if low in (_s(first.get("name")) + " " + _s(first.get("name_ar"))).casefold():
            return x
    return None


def as_text(lineage: dict) -> str:
    """A lineage from the descendant up to the Prophet ﷺ, each link with its documents or marked a claim."""
    s = summary(lineage)
    people = lineage["people"]
    out = [f"{person_name(people[0])} — {s['generations']} generation(s) to al-{lineage['line'].capitalize()}, "
           f"{s['proven']} proven by a document, {s['claims']} claim(s)"
           + (" — every link proven: reaches the Prophet by documents" if s["whole"] else "")]
    for k, p in enumerate(people):
        father = person_name(people[k + 1]) if k + 1 < len(people) else f"al-{lineage['line'].capitalize()} b. 'Ali"
        name = person_name(p)
        extra = ", ".join(x for x in (_s(p.get("place")), ("d. " + _s(p.get("died"))) if _s(p.get("died")) else "") if x)
        out.append(f"  {name}" + (f" ({extra})" if extra else "") + f", son of {father}")
        good = [d for d in p.get("proofs") or [] if proof_ok(d)]
        if not good:
            out.append("      claim: no document given")
        for d in good:
            line = "      proof: " + proof_ref(d)
            if _s(d.get("date")):
                line += f", {_s(d.get('date'))}"
            if d.get("kind") in KIND_NAMES:
                line += f" — {KIND_NAMES[d['kind']]}"
            out.append(line)
            if _s(d.get("image")):
                out.append("      picture: " + _s(d["image"]))
    out.append(f"  al-{lineage['line'].capitalize()} b. 'Ali, son of 'Ali b. Abi Talib and Fatima al-Zahra', daughter "
               "of the Prophet Muhammad ﷺ (the Quraysh tree: iy tree quraysh)")
    return "\n".join(out)
