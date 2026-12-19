#!/usr/bin/env bash
# isnady.net — a backup of the accounts (users.db and the uploads) into isnady-db/accounts/backups; the last 30 kept;
# accounts in the bin for more than 30 days leave it. For every day, hPanel → Cron Jobs:
#     bash $HOME/isnady-web/deploy/accounts_backup.sh >/dev/null 2>&1
set -euo pipefail
PHP="${PHP:-php}"
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
"$PHP" "$SITE/app/accounts.php" --backup auto
