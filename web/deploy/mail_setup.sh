#!/usr/bin/env bash
# isnady.net — the e-mail the accounts send (verification, sign-in links, message notices): no-reply@isnady.net over
# Hostinger's SMTP. The mailbox's password is asked here (not shown, not kept in the shell's history) and written only
# to isnady-db/accounts/mail.json beside the site, outside the web root, readable by this user alone.
set -euo pipefail
PHP="${PHP:-php}"
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
DATA="${ISNADY_WEB_DATA:-$(dirname "$SITE")/isnady-db}"
mkdir -p "$DATA/accounts"
chmod 700 "$DATA/accounts"
FROM="${MAIL_FROM:-no-reply@isnady.net}"
HOST="${MAIL_HOST:-smtp.hostinger.com}"
PORT="${MAIL_PORT:-465}"
read -r -s -p "Password of $FROM: " one; echo
[ -n "$one" ] || { echo "Empty; nothing written."; exit 1; }
printf '%s' "$one" | FROM="$FROM" HOST="$HOST" PORT="$PORT" "$PHP" -r '
  $c = ["host" => getenv("HOST"), "port" => (int) getenv("PORT"), "user" => getenv("FROM"), "pass" => stream_get_contents(STDIN),
        "from" => getenv("FROM"), "name" => "isnady"];
  echo json_encode($c, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), "\n";' > "$DATA/accounts/mail.json"
chmod 600 "$DATA/accounts/mail.json"
echo "Written: $DATA/accounts/mail.json ($FROM via $HOST:$PORT) — test it at https://isnady.net/admin/mail"
