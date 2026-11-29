#!/usr/bin/env bash
# isnady.net — fetch the newest ready database from isnady-data onto the server and rebuild the site's index.
#
#     bash ~/isnady-web/deploy/update_db.sh          # only when isnady-data has a newer one
#     bash ~/isnady-web/deploy/update_db.sh --force  # always
#
# Everything lives in isnady-db/ beside public_html (outside the web root): isnady.db, database.json, site.db.
set -euo pipefail

# the site's folder: ISNADY_WEB_ROOT, else Hostinger's ~/domains/isnady.net/public_html, else cPanel's ~/public_html;
# the data goes beside it in isnady-db/ (where app/config.php looks)
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
DATA="${ISNADY_WEB_DATA:-$(dirname "$SITE")/isnady-db}"
INFO_URL="${ISNADY_DB_INFO:-https://raw.githubusercontent.com/bayramkotan/isnady-data/main/database.json}"
PHP="${PHP:-php}"

mkdir -p "$DATA"
cd "$DATA"
curl -fsSL "$INFO_URL" -o database.json.new
field() { "$PHP" -r '$d=json_decode(file_get_contents($argv[1]),true); echo $d[$argv[2]] ?? "";' "$1" "$2"; }
new_date=$(field database.json.new date)
old_date=""
[ -f database.json ] && old_date=$(field database.json date)
if [ "${1:-}" != "--force" ] && [ -f isnady.db ] && [ "$new_date" = "$old_date" ]; then
    echo "isnady.db is already $old_date"
    rm -f database.json.new
    exit 0
fi

url=$(field database.json.new url)
sha=$(field database.json.new sha256)
file=$(field database.json.new file)
echo "downloading $file"
curl -fL --retry 3 -C - "$url" -o "$file.part"
echo "$sha  $file.part" | sha256sum -c -
rm -rf unpack && mkdir unpack
unzip -q "$file.part" isnady.db -d unpack
mv -f unpack/isnady.db isnady.db
rm -rf unpack "$file.part"
mv -f database.json.new database.json
"$PHP" "$SITE/app/build_site_index.php"
echo "isnady.net now serves the database of $new_date"
