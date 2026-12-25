"""Learn in every window (0.8.52): the interactive plates (tools/learnviz/learnviz.js and .css), their words in the
fifteen languages of Learn, and isnady.net's pages of Learn — written to isnady.net, isnady-rs and the phone.

Bayram (2026-12-24): "simdi senden cok cok cok guzel bir Ogen/Learn yapmani istiyorum hatta web'e de isnady nin her
learn/ogren yerinde cok guzel grafiklerle desteklenmis calismalar olsun lutfen"

    python tools/build_learn_viz.py                          # isnady.net and isnady-rs (../isnady-rs, when it is there)
    python tools/build_learn_viz.py --mobile ../isnady-mobile  # the phone too
    python tools/build_learn_viz.py --check [--mobile …]       # exit 1 when a written file is not what it would be

The sources: src/isnady/assets/learn/articles.json and terms.json (the texts), tools/learnviz/strings.json (the words
of the plates and of the site's pages, per language), tools/learnviz/*.js|css (the code, the same in every window).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "src" / "isnady" / "assets" / "learn"
SRC = ROOT / "tools" / "learnviz"
WEB = ROOT / "web" / "public_html"
RS = ROOT.parent / "isnady-rs" / "crates" / "isnady-gui" / "ui"
LANGS = ("ar", "tr", "en", "de", "fr", "es", "pt", "ru", "id", "ms", "ur", "bn", "fa", "az", "uz")


def say(value, lang: str):
    """A value in the language: {"en": …, "tr": …} → the language's, or the English; lists and dicts within too."""
    if isinstance(value, dict) and "en" in value:
        return value.get(lang) or value["en"]
    if isinstance(value, dict):
        return {k: say(v, lang) for k, v in value.items()}
    if isinstance(value, list):
        return [say(v, lang) for v in value]
    return value


def term_name(t: dict, lang: str) -> str:
    if lang in ("en", "tr"):
        return t[lang]
    if lang == "ar":
        return t["ar"] or t["en"]
    return (t.get("name") or {}).get(lang) or t["en"]


def page_data(lang: str) -> dict:
    """Everything isnady.net's pages of Learn show in one language (app/learn/<lang>.json)."""
    arts = json.loads((LEARN / "articles.json").read_text(encoding="utf-8"))
    terms = json.loads((LEARN / "terms.json").read_text(encoding="utf-8"))
    strings = json.loads((SRC / "strings.json").read_text(encoding="utf-8"))
    articles = []
    for a in arts["articles"]:
        secs = []
        for s in a["sections"]:
            text = say(s.get("text", []), lang)
            secs.append({"h": say(s["heading"], lang), "p": text if isinstance(text, list) else [text],
                         "b": s.get("block", "")})
        articles.append({"id": a["id"], "title": say(a["title"], lang), "lead": say(a["lead"], lang),
                         "simple": say(a.get("simple", ""), lang), "sources": say(a.get("sources", ""), lang),
                         "sections": secs})
    cats = {k: say(v, lang) for k, v in terms["categories"].items()}
    return {
        "lang": lang,
        "articles": articles,
        "terms": [{"id": t["id"], "cat": t["cat"], "ar": t["ar"], "name": term_name(t, lang),
                   "short": say(t["short"], lang), "simple": say(t["simple"], lang), "long": say(t["long"], lang),
                   "rel": t["related"], "src": t["source"]} for t in terms["terms"]],
        "cats": cats,
        "diagrams": say(arts["diagrams"], lang),
        "figcap": say(arts["figures"], lang),
        "timeline": [{"ah": x["ah"], "ce": x["ce"], "what": say(x["what"], lang)} for x in arts["timeline"]],
        "T": strings.get(lang) or strings["en"],
    }


def viz_data(page: dict) -> dict:
    """What the plates need (viz/<lang>.json): the words, the terms' names and the timeline."""
    return {"lang": page["lang"], "T": page["T"], "timeline": page["timeline"],
            "terms": {t["id"]: {"name": t["name"], "ar": t["ar"], "short": t["short"]} for t in page["terms"]}}


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"


def files(mobile: Path | None) -> dict[Path, str]:
    out: dict[Path, str] = {}
    code = {n: (SRC / n).read_text(encoding="utf-8") for n in ("learnviz.js", "learnviz.css", "learn.css", "learnapp.js")}
    pages = {lang: page_data(lang) for lang in LANGS}
    for lang, p in pages.items():
        out[WEB / "app" / "learn" / f"{lang}.json"] = dump(p)
    for n, text in code.items():
        out[WEB / "assets" / n] = text
    apps = [RS] if RS.parent.parent.exists() else []
    if mobile:
        apps.append(mobile / "ui")
    for ui in apps:
        out[ui / "learnviz.js"] = code["learnviz.js"]
        out[ui / "learnviz.css"] = code["learnviz.css"]
        for lang, p in pages.items():
            out[ui / "img" / "learn" / "viz" / f"{lang}.json"] = dump(viz_data(p))
    return out


def main() -> int:
    args = sys.argv[1:]
    mobile = Path(args[args.index("--mobile") + 1]).resolve() if "--mobile" in args else None
    bad = 0
    out = files(mobile)
    for p, text in out.items():
        if "--check" in args:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                print(f"not in step: {p}")
                bad += 1
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8", newline="\n")
    if "--check" in args:
        print("Learn's plates are in step" if not bad else f"{bad} files not in step: python tools/build_learn_viz.py")
        return 1 if bad else 0
    print(f"wrote {len(out)} files of Learn's plates and pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
