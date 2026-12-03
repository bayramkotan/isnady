#!/usr/bin/env bash
# isnady.net — the password of /seyyid/review, where the seyyid lineages sent with their documents are looked at
# before they are published. Asked here (not shown, not kept in the shell's history); only its hash is written, to
# isnady-db/seyyid/admin.hash beside the site, outside the web root.
set -euo pipefail
PHP="${PHP:-php}"
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
DATA="${ISNADY_WEB_DATA:-$(dirname "$SITE")/isnady-db}"
mkdir -p "$DATA/seyyid"
read -r -s -p "Review password for isnady.net/seyyid/review: " one; echo
read -r -s -p "Again: " two; echo
[ -n "$one" ] && [ "$one" = "$two" ] || { echo "The two do not match (or it is empty); nothing written."; exit 1; }
[ "${#one}" -ge 10 ] || { echo "At least 10 characters; nothing written."; exit 1; }
printf '%s' "$one" | "$PHP" -r 'echo password_hash(stream_get_contents(STDIN), PASSWORD_DEFAULT);' > "$DATA/seyyid/admin.hash"
chmod 600 "$DATA/seyyid/admin.hash"
echo "Written: $DATA/seyyid/admin.hash — sign in at https://isnady.net/seyyid/review"
