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
    seyyid/             the seyyid lineages sent from /seyyid/add: pending/, approved/, files/ (their documents'
                        pictures), admin.hash (the review password's hash)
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

## Seyyid lineages (/seyyid)

Anyone can send a seyyid's lineage from **/seyyid/add**: the people from him up to al-Hasan or al-Husayn, each with
the documents of his link to his father — the archive and its place there (the Ottoman Archive's fond, dosya and
gömlek, or a register and its page) and/or the document's picture (JPG, PNG, WebP or PDF, 8 MB at most). A link with
no document is published as a claim, never as proven. What is sent waits in `isnady-db/seyyid/pending/` until it is
looked at in **/seyyid/review**; published ones are on **/seyyid** and in **/seyyid/export.json** (isnady-seyyid-1),
which the apps download (`iy seyyid update`, Genealogies → Seyyid lineages). The submitter's e-mail is never published.

**Closed for now** (Bayram, 2026-12-03): /seyyid is a missing page and out of the menu until the file
`isnady-db/seyyid/open` exists — `touch ~/domains/isnady.net/isnady-db/seyyid/open` opens it, deleting the file
closes it again.

The review password is set once over SSH (asked, not shown; only its hash is kept):

```bash
bash ~/isnady-web/deploy/seyyid_password.sh
```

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
