#!/usr/bin/env bash
# isnady.net as the second download server of isnady-mobile (Settings, Download server): a copy of isnady-data's
# ready database in the site's public_html/data, with a database.json whose url names the zip beside it, and of its
# packs (tools/build_packs.py) in public_html/data/packs, with a packs.json whose base is that folder.
# update_db.sh runs it first (0.0.66: a new ready database of isnady-data reaches isnady.net's data/ by itself, the
# weekly Cron Job included); by hand on the server:
#
#     bash ~/isnady-web/deploy/mirror_data.sh
#
# (the same script as isnady's tools/mirror_isnady_net.sh, which runs it from a computer through ssh)
# Only a newer isnady-data date is downloaded again; the zip is checked against isnady-data's sha256 before it is
# offered, and the older zips are removed. update_site.sh copies files into public_html without deleting, so data/ stays.
set -euo pipefail

INFO_URL="${ISNADY_DB_INFO:-https://raw.githubusercontent.com/kotan-tech/isnady-data/main/database.json}"
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
OUT="$SITE/data"
PHP="${PHP:-php}"

mkdir -p "$OUT"
cd "$OUT"
curl -fsSL "$INFO_URL" -o database.json.src
field() { "$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); echo $d[$argv[2]] ?? "";' "$1" "$2"; }
url=$(field database.json.src url)
sha=$(field database.json.src sha256)
file=$(field database.json.src file)
date=$(field database.json.src date)
[ -n "$file" ] || file=$(basename "$url")

if [ -f "$file" ] && echo "$sha  $file" | sha256sum -c --quiet - >/dev/null 2>&1; then
    echo "isnady.net already has $file"
else
    echo "downloading $file from isnady-data"
    # a zip over GitHub's 2 GiB comes in parts (.001, .002 …): each fetched and checked, then joined into the whole
    # zip, which isnady.net keeps for every isnady (2026-12-21)
    "$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); foreach(($d["parts"] ?? []) as $p){ echo $p["url"]," ",$p["sha256"]," ",$p["file"],"\n"; }' database.json.src > parts.list
    if [ -s parts.list ]; then
        : > "$file.part"
        while read -r purl psha pfile; do
            curl -fL --retry 3 -C - "$purl" -o "$pfile"
            echo "$psha  $pfile" | sha256sum -c -
            cat "$pfile" >> "$file.part"
            rm -f "$pfile"
        done < parts.list
    else
        curl -fL --retry 3 -C - "$url" -o "$file.part"
    fi
    rm -f parts.list
    echo "$sha  $file.part" | sha256sum -c -
    mv -f "$file.part" "$file"
fi

# the same database.json, its url the zip beside it (isnady-core resolves it against the database.json's address)
"$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); $d["url"]=$argv[2]; $d["mirror"]="isnady.net"; unset($d["parts"]);
  file_put_contents($argv[3], json_encode($d, JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE)."\n");' \
  database.json.src "$file" database.json.new
mv -f database.json.new database.json
rm -f database.json.src
for old in isnady-db-*.zip; do
    [ "$old" = "$file" ] || rm -f "$old"
done
# no listing of the folder
[ -f index.html ] || : > index.html
echo "isnady.net serves the ready database of $date: https://isnady.net/data/database.json"

# ---- the packs: each file of packs.json, checked against its sha256; the ones no longer listed removed
PACKS_URL="${ISNADY_PACKS_INFO:-${INFO_URL%/database.json}/packs.json}"
if curl -fsSL "$PACKS_URL" -o packs.json.src; then
    mkdir -p packs
    [ -f packs/index.html ] || : > packs/index.html
    base=$(field packs.json.src base)
    "$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); $f=[$d["core"]];
      foreach($d["books"] as $b){ $f[]=$b; foreach($b["languages"] as $l){ $f[]=$l; } } if(!empty($d["takhrij"])){ $f[]=$d["takhrij"]; } if(!empty($d["counts"])){ $f[]=$d["counts"]; } if(!empty($d["ids"])){ $f[]=$d["ids"]; }
      foreach($f as $x){ echo $x["file"]," ",$x["sha256"],"\n"; }' packs.json.src > packs.list
    got=0
    while read -r name sum; do
        if [ -f "packs/$name" ] && echo "$sum  packs/$name" | sha256sum -c --quiet - >/dev/null 2>&1; then continue; fi
        curl -fsSL --retry 3 "$base$name" -o "packs/$name.part"
        echo "$sum  packs/$name.part" | sha256sum -c --quiet -
        mv -f "packs/$name.part" "packs/$name"
        got=$((got + 1))
    done < packs.list
    for old in packs/pack-*.zip; do
        [ -e "$old" ] || continue
        grep -q "^$(basename "$old") " packs.list || rm -f "$old"
    done
    "$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); $d["base"]="packs/"; $d["mirror"]="isnady.net";
      file_put_contents($argv[2], json_encode($d, JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE)."\n");' \
      packs.json.src packs.json.new
    mv -f packs.json.new packs.json
    rm -f packs.json.src packs.list
    echo "isnady.net serves $(ls packs/pack-*.zip | wc -l) packs ($got new): https://isnady.net/data/packs.json"
else
    echo "isnady-data has no packs.json yet"
fi
