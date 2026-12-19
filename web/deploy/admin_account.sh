#!/usr/bin/env bash
# isnady.net — an account of the team: opened as admin (or super admin with --super), or an existing account raised;
# the password is asked here (not shown, not kept in the shell's history). For an existing account an empty password
# (just Enter) keeps its own. The name is reserved at the same time. After signing in, set up the two-step sign-in.
#
#     bash ~/isnady-web/deploy/admin_account.sh bayram you@example.com --super
set -euo pipefail
PHP="${PHP:-php}"
[ $# -ge 2 ] || { echo "usage: bash ~/isnady-web/deploy/admin_account.sh NAME EMAIL [--super]"; exit 2; }
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
read -r -s -p "Password for @$1 (at least 10 characters; Enter keeps an existing account's): " one; echo
if [ -n "$one" ]; then
  read -r -s -p "Again: " two; echo
  [ "$one" = "$two" ] || { echo "The two do not match; nothing written."; exit 1; }
fi
printf '%s' "$one" | "$PHP" "$SITE/app/accounts.php" --admin "$@"
echo "The panel: https://isnady.net/admin"
