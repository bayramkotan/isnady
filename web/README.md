# isnady.net

The web face of isnady: the books, every hadith with its chain read link by link, the narrators as the rijal works
describe them, a search over the texts and the narrators' names, and the downloads (the apps and the ready database).
It reads the same ready database the apps use (isnady-data's `isnady-db-<date>.zip`) and never writes to it.

- Plain PHP 8 (PDO SQLite with FTS5, mbstring, intl if present). No framework, no build step, no JavaScript needed.
- Turkish, English and Arabic interface (`?lang=tr|en|ar`, remembered in a cookie), light and dark theme.
- Search uses isnady's own normalisation (core/normalize.py) and the database's trigram index, so harakat, the forms
  of alif and hamza, and Latin case do not matter.

## Layout on the server

```
public_html/            the site (this folder's public_html/)
public_html/app/        the code, closed to the web (.htaccess)
isnady-db/              beside public_html, outside the web root
    isnady.db           the ready database (from isnady-data)
    database.json       its description (date, size, sha256, url)
    site.db             the site's small index (names, counts), built by app/build_site_index.php
~/isnady-web/deploy/    update_site.sh, update_db.sh
```

The scripts find the site's folder themselves: Hostinger's `~/domains/isnady.net/public_html` when there is one,
else cPanel's `~/public_html` (or `ISNADY_WEB_ROOT=...`). `ISNADY_WEB_DATA=...` moves isnady-db elsewhere.

## First install (Hostinger or cPanel, SSH)

1. PHP 8.1 or newer for the domain with `pdo_sqlite` (Hostinger: on by default; cPanel: MultiPHP Manager and
   Select PHP Version → Extensions).
2. Over SSH (Hostinger: hPanel → Advanced → SSH Access):

```bash
curl -fsSL https://raw.githubusercontent.com/bayramkotan/isnady/main/web/deploy/update_site.sh | bash
bash ~/isnady-web/deploy/update_db.sh
```

   If `php -v` over SSH is older than 8.1, give the scripts a newer PHP, e.g. on cPanel
   `PHP=/opt/cpanel/ea-php82/root/usr/bin/php bash ~/isnady-web/deploy/update_db.sh`.
3. HTTPS: Hostinger installs the certificate itself once the domain points there; on cPanel, SSL/TLS Status → AutoSSL.

## Updating

- New site files: `bash ~/isnady-web/deploy/update_site.sh`
- New ready database: `bash ~/isnady-web/deploy/update_db.sh` (does nothing when isnady.db is already the newest).
  A weekly Cron Job (hPanel or cPanel) can run it: `bash $HOME/isnady-web/deploy/update_db.sh >/dev/null 2>&1`

## Running it locally

```bash
mkdir -p /tmp/wdata && cp isnady.db /tmp/wdata/ && cp database.json /tmp/wdata/
ISNADY_WEB_DATA=/tmp/wdata php web/public_html/app/build_site_index.php
ISNADY_WEB_DATA=/tmp/wdata php -S 127.0.0.1:8099 -t web/public_html web/public_html/index.php
```
