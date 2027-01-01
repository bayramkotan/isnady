<?php
// isnady.net — where the data is. The ready database of isnady-data (isnady.db) and the site's own small index
// (site.db, made by app/build_site_index.php) live OUTSIDE public_html, in isnady-db/ beside it, so nobody can
// download them from the web; the download page points to isnady-data's Releases instead. Beside public_html is
// ~/isnady-db on cPanel and ~/domains/isnady.net/isnady-db on Hostinger; ISNADY_WEB_DATA puts it anywhere else.
declare(strict_types=1);

define('ISNADY_DATA', getenv('ISNADY_WEB_DATA') ?: dirname(__DIR__, 2) . '/isnady-db');
define('ISNADY_DB', ISNADY_DATA . '/isnady.db');
define('SITE_DB', ISNADY_DATA . '/site.db');
define('DATABASE_JSON', ISNADY_DATA . '/database.json');
define('SITE_VERSION', '0.0.79');
// the site's clock in Istanbul's time: the year at the foot of every page turns at midnight there, not at 03:00
// (the server keeps UTC; Bayram 2027-01-01 00:08: "isnady.net'in sonundaki 2026 neden 2027 ye donmedi?")
date_default_timezone_set('Europe/Istanbul');
// isnady in Google Play (tech.kotan.isnady, production since 2026-12-31) and Kotan Tech's developer page there (0.0.77)
define('PLAY_URL', 'https://play.google.com/store/apps/details?id=tech.kotan.isnady');
define('PLAY_DEV_URL', 'https://play.google.com/store/apps/dev?id=8066040586028920085');
// the desktop editions' version when GitHub cannot be asked (app/lib.php latest_release reads the latest Release)
define('DESKTOP_VERSION', '0.8.58');
define('PAGE_SIZE', 50);
