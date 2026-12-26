<?php
// isnady.net — one entry for every page (the paths come here through .htaccess).
declare(strict_types=1);

// php -S (local runs): the files under assets/ as they are; app/ stays closed as .htaccess keeps it on the server
if (PHP_SAPI === 'cli-server') {
    $file = __DIR__ . parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
    if (is_file($file) && !str_contains($file, '/app/') && !str_ends_with($file, '.php')) {
        return false;
    }
}

require __DIR__ . '/app/config.php';

// every request in requests.log, the slow ones in slow.log too, and the crawlers and the busiest addresses slowed down
// before anything is read (0.0.61, 0.0.62: Hostinger's restrictions; app/guard.php)
require __DIR__ . '/app/guard.php';
$started = microtime(true);
$cpu0 = guard_cpu();
register_shutdown_function(fn() => guard_log($started, $cpu0));
if (PHP_SAPI !== 'cli') {
    guard_request();
}
require __DIR__ . '/app/i18n.php';
require __DIR__ . '/app/lib.php';
require __DIR__ . '/app/layout.php';
require __DIR__ . '/app/pages.php';
require __DIR__ . '/app/strength.php';
require __DIR__ . '/app/panes.php';
require __DIR__ . '/app/seyyid.php';
require __DIR__ . '/app/legal.php';
require __DIR__ . '/app/learn.php';
require __DIR__ . '/app/cli.php';
require __DIR__ . '/app/accounts.php';
require __DIR__ . '/app/admin.php';

lang();
$path = trim(rawurldecode(strtok($_SERVER['REQUEST_URI'] ?? '/', '?')), '/');
$parts = $path === '' ? [] : explode('/', $path);
// a page that runs past 20 seconds of the processor is stopped (2026-12-23: Hostinger restricted isnady.net for using
// too much CPU): one search no longer holds the server; the accounts and the admin panel (its backups) keep their time
if (!in_array($parts[0] ?? '', ['admin', 'account', 'auth', 'seyyid'], true)) {
    set_time_limit(20);
}

try {
    $seyyid = seyyid_route($parts);          // the seyyid lineages need no database (app/seyyid.php)
    $account = $seyyid === null ? acc_route($parts) : null;   // the accounts and the admin panel (app/accounts.php)
    if ($seyyid !== null) {
        [$title, $body, $active] = $seyyid;
    } elseif ($account !== null) {
        [$title, $body, $active] = $account;
        header('Cache-Control: private, no-store');
        header('X-Frame-Options: DENY');
        header('X-Robots-Tag: noindex');
    } elseif (in_array($parts, [['privacy'], ['terms'], ['privacy.html'], ['terms.html']], true)) {
        [$title, $body, $active] = page_legal(str_starts_with($parts[0], 'privacy') ? 'privacy' : 'terms');   // no database
    } elseif ($parts === ['learn']) {
        [$title, $body, $active] = page_learn();          // Learn needs no database (app/learn.php, 0.0.65)
    } elseif (count($parts) === 3 && $parts[0] === 'learn' && $parts[1] === 'term') {
        [$title, $body, $active] = page_learn_term($parts[2]) ?? page_404();
    } elseif (count($parts) === 2 && $parts[0] === 'learn' && $parts[1] !== 'isnady-id') {
        [$title, $body, $active] = page_learn_article($parts[1]) ?? page_404();
    } elseif ($parts === ['learn', 'isnady-id']) {
        [$title, $body, $active] = page_learn_ids();      // the isnady ID, at length, with its tables (0.0.44)
    } elseif ($parts === ['ids']) {
        $q = $_SERVER['QUERY_STRING'] ?? '';             // 0.0.44's page: the Learn article says it all now (0.0.44)
        header('Location: ' . url('learn/isnady-id') . ($q !== '' ? '?' . $q : ''), true, 301);
        exit;
    } elseif ($parts === ['desktop']) {
        [$title, $body, $active] = page_desktop();        // the desktop editions need no database
    } elseif ($parts === ['cli'] || $parts === ['cli.html']) {
        [$title, $body, $active] = page_cli();            // the command line needs no database (app/cli.php, 0.0.72)
    } elseif (!db() && ($parts[0] ?? '') !== 'download') {
        [$title, $body, $active] = $parts ? page_not_ready() : page_home();
    } else {
        [$title, $body, $active] = match (true) {
            $parts === [] => page_home(),
            $parts === ['books'] => page_books(),
            count($parts) === 2 && $parts[0] === 'book' => page_book($parts[1]),
            count($parts) === 3 && $parts[0] === 'book' => page_section($parts[1], $parts[2]),
            count($parts) === 3 && $parts[0] === 'hadith' => page_hadith($parts[1], $parts[2]),
            count($parts) === 2 && $parts[0] === 'h' => page_isnady_id($parts[1]),
            count($parts) === 2 && $parts[0] === 'narrator' => page_narrator($parts[1]),
            $parts === ['search'] => page_search(),
            $parts === ['download'] => page_download(),
            default => page_404(),
        };
    }
} catch (Throwable $e) {
    http_response_code(500);
    error_log('isnady.net: ' . $e->getMessage() . ' @ ' . $e->getFile() . ':' . $e->getLine());
    [$title, $body, $active] = ['500', '<section class="card"><h1>500</h1><p>' . h(t('not_found')) . '</p></section>', ''];
}
header('Content-Type: text/html; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: strict-origin-when-cross-origin');
// the phone app's page and the desktop page run edge to edge; every other page sits in the column
if (!in_array($active, ['home', 'desktop', 'cli'], true)) {
    $body = '<div class="wrap page">' . $body . '</div>';
}
echo layout($title, $body, $active);
