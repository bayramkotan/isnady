#!/usr/bin/env bash
# isnady.net — restore a backup of the accounts; the present state is backed up first, so this can be undone.
#     bash ~/isnady-web/deploy/accounts_restore.sh accounts-20261219-030000-auto.zip
set -euo pipefail
PHP="${PHP:-php}"
[ $# -eq 1 ] || { echo "usage: bash ~/isnady-web/deploy/accounts_restore.sh FILE (in isnady-db/accounts/backups, or a path)"; exit 2; }
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
read -r -p "Restore $1 over the present accounts? (yes/no) " ok
[ "$ok" = "yes" ] || { echo "Nothing changed."; exit 1; }
"$PHP" "$SITE/app/accounts.php" --restore "$1"
