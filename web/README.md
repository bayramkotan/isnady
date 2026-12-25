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
~/isnady-web/deploy/    update_site.sh, update_db.sh, mirror_data.sh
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

## Accounts and the admin panel (/join, /signin, /account, /messages, /translations, /admin)

Since isnady.net 0.0.33 visitors can open an account: only a **username and an e-mail** are required, the e-mail is
verified by a link sent to it, and a password is optional (without one, **/signin** sends a sign-in link to the
e-mail). The profile may carry the languages one speaks, a display name, country, city, a few words and a website.
Users write to each other and to the team by username or by e-mail (writing to `admin` reaches the team), see who is
online, and share a translation isnady does not have for a whole book or a part of it (a file up to 50 MB, or a
link). **/admin** shows the users (search, suspend, make admin), the messages to the team, the translations with
their status (received, being reviewed, accepted, not accepted — the user is told by e-mail), the reserved names
(admin, bayram, kotan, isnady, support, … — nobody can sign up with them) and the e-mail log.

Everything lives in `isnady-db/accounts/` beside the site (users.db, the uploaded files, mail.json), outside
public_html, so `update_site.sh` never touches it. Two things are done once over SSH:

```bash
# 1. the e-mail: open the mailbox no-reply@isnady.net in hPanel → Emails, then (its password asked, not shown)
bash ~/isnady-web/deploy/mail_setup.sh
# 2. the team's admin accounts (the password asked; the name is reserved at the same time)
bash ~/isnady-web/deploy/admin_account.sh bayram you@example.com
```

Hostinger's SMTP is `smtp.hostinger.com:465`; `MAIL_HOST`, `MAIL_PORT` and `MAIL_FROM` change it. /admin/mail sends a
test e-mail and shows what was sent.

### The admin panel (0.0.34)

- **Roles:** super admin (only over SSH: `admin_account.sh NAME EMAIL --super`), admin, editor (translations),
  moderator (messages, bans of users). Staff must turn on the two-step sign-in (My account → Two-step sign-in, an
  authenticator app and ten recovery codes) before /admin opens; staff never sign in by an e-mailed link.
- **Users:** a page for each, with a password reset link, deactivate, ban (days or until lifted, with a reason),
  rename, change the e-mail, sign out all devices, reset the two-step sign-in, delete (thirty days in the bin),
  restore, delete for good, role. Everything goes into the activity log.
- **Backups:** /admin/backups makes one (users.db + uploads, one zip in `isnady-db/accounts/backups`, the last 30
  kept). Daily, by an hPanel Cron Job: `bash $HOME/isnady-web/deploy/accounts_backup.sh >/dev/null 2>&1`. Restore over
  SSH only: `ssh -t … 'bash ~/isnady-web/deploy/accounts_restore.sh accounts-….zip'` (the present state is backed up
  first). To the computer: `scp -P 65002 u947586552@82.25.96.82:domains/isnady.net/isnady-db/accounts/backups/*.zip .`
- **Export:** /admin/export — the accounts as CSV/JSON; the hadith (library, books or a range; languages; chains,
  narrators, grades) as JSON, JSONL, CSV, XLSX, SQLite or TEI XML.
- **0.0.35:** a side bar in groups, one search ("/"), bulk actions on the users, a ⋯ menu on each row, user pages in tabs
  with staff notes, announcements (/admin/announce).
- **0.0.36:** a Roles page (what each role may do, who holds it; the super admin gives and takes roles there), a way
  back to the site, users filtered by role, and choose all / Sunni / Shia books in Export.
- **A lost phone:** `ssh -t … 'bash ~/isnady-web/deploy/mfa_reset.sh NAME'`.

## Updating

- New site files: `bash ~/isnady-web/deploy/update_site.sh`
- New ready database: `bash ~/isnady-web/deploy/update_db.sh` (does nothing when isnady.db is already the newest; it first runs mirror_data.sh, so public_html/data — the phones' isnady.net download server — has the newest zip and packs too).
  A weekly Cron Job (hPanel or cPanel) can run it: `bash $HOME/isnady-web/deploy/update_db.sh >/dev/null 2>&1`

## Running it locally

```bash
mkdir -p /tmp/wdata && cp isnady.db /tmp/wdata/ && cp database.json /tmp/wdata/
ISNADY_WEB_DATA=/tmp/wdata php web/public_html/app/build_site_index.php
ISNADY_WEB_DATA=/tmp/wdata php -S 127.0.0.1:8099 -t web/public_html web/public_html/index.php
```
