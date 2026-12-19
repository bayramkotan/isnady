#!/usr/bin/env bash
# isnady.net — the two-step sign-in of an account off (a lost phone, no recovery codes); its sessions end too.
#
#     bash ~/isnady-web/deploy/mfa_reset.sh bayram
set -euo pipefail
PHP="${PHP:-php}"
[ $# -eq 1 ] || { echo "usage: bash ~/isnady-web/deploy/mfa_reset.sh NAME"; exit 2; }
if [ -n "${ISNADY_WEB_ROOT:-}" ]; then SITE="$ISNADY_WEB_ROOT"
elif [ -d "$HOME/domains/isnady.net/public_html" ]; then SITE="$HOME/domains/isnady.net/public_html"
else SITE="$HOME/public_html"; fi
"$PHP" "$SITE/app/accounts.php" --reset-mfa "$1"
