#!/usr/bin/env bash
# isnady.net — bring the site's files from the isnady repository (web/public_html) into the site's public_html (Hostinger or cPanel).
#
#     bash ~/isnady-web/deploy/update_site.sh
#
# The repository is kept as a small sparse clone in ~/isnady-src (only web/); files that are not the site's
# (cgi-bin, .well-known, …) are left alone in public_html, but the host's placeholder page (default.php) goes.
set -euo pipefail

SRC="${ISNADY_WEB_SRC:-$HOME/isnady-src}"
# the site's folder: ISNADY_WEB_ROOT, else Hostinger's ~/domains/isnady.net/public_html, else cPanel's ~/public_html;
# the data goes beside it in isnady-db/ (where app/config.php looks)
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
REPO="https://github.com/bayramkotan/isnady.git"

if [ ! -d "$SRC/.git" ]; then
    git clone --depth 1 --filter=blob:none --sparse "$REPO" "$SRC"
    git -C "$SRC" sparse-checkout set web
else
    git -C "$SRC" fetch --depth 1 origin main
    git -C "$SRC" reset --hard origin/main
fi
mkdir -p "$SITE"
cp -rf "$SRC/web/public_html/." "$SITE/"
rm -f "$SITE/default.php"
rm -rf "$HOME/isnady-web"
cp -rf "$SRC/web" "$HOME/isnady-web"
echo "isnady.net files are up to date in $SITE ($(git -C "$SRC" log -1 --format=%h))"
# the site's index (site.db: the figures, the books' counts, the narrators' names) built again when the code that
# builds it changed, over the database already here (update_db.sh fetches a newer one)
DATA="${ISNADY_WEB_DATA:-$(dirname "$SITE")/isnady-db}"
BUILD="$SITE/app/build_site_index.php"
if [ -f "$DATA/isnady.db" ] && [ -f "$BUILD" ]; then
    now=$(sha256sum "$BUILD" | cut -d' ' -f1)
    if [ "$now" != "$(cat "$DATA/site_index.sha" 2>/dev/null)" ]; then
        "${PHP:-php}" "$BUILD" && echo "$now" > "$DATA/site_index.sha"
        echo "the site's index is built again"
    fi
fi
