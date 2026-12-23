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

// a page that takes more than 2 seconds is written down, with its address and the visitor's program (isnady.net 0.0.61,
// 2026-12-23: Hostinger's warnings, and SSH shows no access log): isnady-db/slow.log, at most 2 MB, the one before
// in slow.log.1; read it with  tail -n 50 ~/domains/isnady.net/isnady-db/slow.log
$started = microtime(true);
register_shutdown_function(function () use ($started): void {
    $took = microtime(true) - $started;
    if ($took < 2.0 || !is_dir(ISNADY_DATA)) {
        return;
    }
    $use = getrusage();
    $cpu = $use['ru_utime.tv_sec'] + $use['ru_utime.tv_usec'] / 1e6 + $use['ru_stime.tv_sec'] + $use['ru_stime.tv_usec'] / 1e6;
    $log = ISNADY_DATA . '/slow.log';
    if (@filesize($log) > 2 * 1048576) {
        @rename($log, $log . '.1');
    }
    $agent = preg_replace('/\s+/', ' ', substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? '-'), 0, 160));
    @file_put_contents($log, sprintf("%s %5.1fs cpu %5.1fs %s %s %s\n", gmdate('Y-m-d H:i:s'), $took, $cpu,
                                     $_SERVER['REMOTE_ADDR'] ?? '-', substr((string) ($_SERVER['REQUEST_URI'] ?? ''), 0, 200), $agent),
                       FILE_APPEND | LOCK_EX);
});
require __DIR__ . '/app/i18n.php';
require __DIR__ . '/app/lib.php';
require __DIR__ . '/app/layout.php';
require __DIR__ . '/app/pages.php';
require __DIR__ . '/app/strength.php';
require __DIR__ . '/app/panes.php';
require __DIR__ . '/app/seyyid.php';
require __DIR__ . '/app/legal.php';
require __DIR__ . '/app/learn.php';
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
        [$title, $body, $active] = page_learn();          // the figures need no database (app/learn.php)
    } elseif ($parts === ['learn', 'weighing']) {
        [$title, $body, $active] = page_learn();
    } elseif ($parts === ['learn', 'isnady-id']) {
        [$title, $body, $active] = page_learn_ids();      // the isnady ID, at length, with its tables (0.0.44)
    } elseif ($parts === ['ids']) {
        $q = $_SERVER['QUERY_STRING'] ?? '';             // 0.0.44's page: the Learn article says it all now (0.0.44)
        header('Location: ' . url('learn/isnady-id') . ($q !== '' ? '?' . $q : ''), true, 301);
        exit;
    } elseif ($parts === ['desktop']) {
        [$title, $body, $active] = page_desktop();        // the desktop editions need no database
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
if (!in_array($active, ['home', 'desktop'], true)) {
    $body = '<div class="wrap page">' . $body . '</div>';
}
echo layout($title, $body, $active);
