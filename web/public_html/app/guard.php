<?php
// isnady.net — who asks how often (0.0.62). Hostinger restricted the site again on 24 December 2026 at 06:34 for an
// unusual number of requests in a short time, though the pages had become fast (0.0.61): too many at once, mostly
// crawlers. Before PHP opens the database:
//   - all the crawlers together get at most GUARD_BOTS pages a minute, one address at most GUARD_IP; past that 429 and
//     Retry-After, which Google, Bing and the others take as "come back more slowly";
//   - every request is written in one line to isnady-db/requests.log (at most 5 MB, the one before in requests.log.1),
//     as SSH shows no access log on Hostinger:  tail -n 100 ~/domains/isnady.net/isnady-db/requests.log
// The counters are small files in isnady-db/guard, one a minute for each address, the old ones swept away now and then.
declare(strict_types=1);

const GUARD_BOTS = 40;          // pages a minute for all the crawlers together
const GUARD_IP = 90;            // pages a minute for one address (a reader opens one page every few seconds)
const GUARD_BOT_AGENTS = '/bot|crawl|spider|slurp|scrap|fetch|python|curl|wget|httpclient|okhttp|java\/|go-http|axios|'
                       . 'node-fetch|headless|phantom|libwww|perl|ruby|scrapy|archiver|monitor|checker|preview/i';

/** One more request for a key this minute; whether it is still within the limit. */
function guard_count(string $key, int $limit): bool
{
    $dir = ISNADY_DATA . '/guard';
    if (!is_dir($dir) && !@mkdir($dir, 0700) && !is_dir($dir)) {
        return true;                                // nowhere to count: never shut a reader out for that
    }
    $minute = intdiv(time(), 60);
    $h = @fopen($dir . '/' . $key, 'c+');
    if ($h === false) {
        return true;
    }
    flock($h, LOCK_EX);
    [$at, $n] = array_map('intval', explode(' ', trim((string) stream_get_contents($h)) . ' 0 0'));
    $n = $at === $minute ? $n + 1 : 1;
    ftruncate($h, 0);
    rewind($h);
    fwrite($h, $minute . ' ' . $n);
    flock($h, LOCK_UN);
    fclose($h);
    if (mt_rand(1, 3000) === 1) {                   // the counters of addresses not seen for an hour
        foreach (glob($dir . '/ip-*') ?: [] as $f) {
            if (@filemtime($f) < time() - 3600) {
                @unlink($f);
            }
        }
    }
    return $n <= $limit;
}

/** Whether this request is from a crawler or a program rather than a reader's browser. */
function guard_is_bot(): bool
{
    $agent = (string) ($_SERVER['HTTP_USER_AGENT'] ?? '');
    return $agent === '' || preg_match(GUARD_BOT_AGENTS, $agent) === 1;
}

/** 429 and stop, before anything is read, when a crawler or an address asks too often. */
function guard_request(): void
{
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? '');
    $over = ($ip !== '' && !guard_count('ip-' . md5($ip), GUARD_IP)) || (guard_is_bot() && !guard_count('bots', GUARD_BOTS));
    if ($over) {
        http_response_code(429);
        header('Retry-After: 120');
        header('Cache-Control: no-store');
        header('Content-Type: text/plain; charset=utf-8');
        echo "Too many requests: please come back in a few minutes.\n";
        exit;
    }
}

/** The processor time of this PHP process so far (a process serves many requests one after another). */
function guard_cpu(): float
{
    $use = getrusage();
    return $use['ru_utime.tv_sec'] + $use['ru_utime.tv_usec'] / 1e6 + $use['ru_stime.tv_sec'] + $use['ru_stime.tv_usec'] / 1e6;
}

/** The line of this request in requests.log, and in slow.log when it took more than 2 seconds. */
function guard_log(float $started, float $cpu0): void
{
    if (!is_dir(ISNADY_DATA)) {
        return;
    }
    $took = microtime(true) - $started;
    $cpu = guard_cpu() - $cpu0;
    $agent = preg_replace('/\s+/', ' ', substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? '-'), 0, 160));
    $line = sprintf("%s %6.2fs cpu %5.2fs %d %s %s %s\n", gmdate('Y-m-d H:i:s'), $took, $cpu, http_response_code() ?: 200,
                    $_SERVER['REMOTE_ADDR'] ?? '-', substr((string) ($_SERVER['REQUEST_URI'] ?? ''), 0, 200), $agent);
    foreach (['requests.log' => 5, 'slow.log' => 2] as $name => $mb) {
        if ($name === 'slow.log' && $took < 2.0) {
            continue;
        }
        $log = ISNADY_DATA . '/' . $name;
        if (@filesize($log) > $mb * 1048576) {
            @rename($log, $log . '.1');
        }
        @file_put_contents($log, $line, FILE_APPEND | LOCK_EX);
    }
}
