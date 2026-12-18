#!/usr/bin/env bash
# isnady.net — an admin account of the team (admin, bayram, …): opened, or an existing account made admin, with a
# password asked here (not shown, not kept in the shell's history). The name is reserved at the same time.
#
#     bash ~/isnady-web/deploy/admin_account.sh bayram bayram@example.com
set -euo pipefail
PHP="${PHP:-php}"
[ $# -eq 2 ] || { echo "usage: bash ~/isnady-web/deploy/admin_account.sh NAME EMAIL"; exit 2; }
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
read -r -s -p "Password for @$1 (at least 10 characters): " one; echo
read -r -s -p "Again: " two; echo
[ -n "$one" ] && [ "$one" = "$two" ] || { echo "The two do not match (or it is empty); nothing written."; exit 1; }
printf '%s' "$one" | "$PHP" "$SITE/app/accounts.php" --admin "$1" "$2"
echo "Sign in at https://isnady.net/signin — the panel is https://isnady.net/admin"
