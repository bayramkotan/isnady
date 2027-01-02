<?php
// isnady.net — the database, isnady's text normalisation (core/normalize.py) and small helpers.
declare(strict_types=1);

function db(): ?PDO
{
    static $pdo = false;
    if ($pdo === false) {
        $pdo = null;
        if (is_file(ISNADY_DB)) {
            // read only: the ready database is isnady-data's, never written here
            $pdo = new PDO('sqlite:' . ISNADY_DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                                                               PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
            $pdo->exec('PRAGMA query_only = 1');
            $pdo->exec('PRAGMA cache_size = -32000');
            if (is_file(SITE_DB)) {
                $pdo->exec("ATTACH DATABASE " . $pdo->quote(SITE_DB) . " AS site");
            }
        }
    }
    return $pdo;
}

function has_site_index(): bool
{
    return is_file(SITE_DB);
}

/** Whether site.db has a table (an older site.db, from before 0.0.61, has no book_prior or pair_n). */
function site_table(string $name): bool
{
    static $have = null;
    if ($have === null) {
        $have = [];
        if (has_site_index()) {
            foreach (q("SELECT name FROM site.sqlite_master WHERE type = 'table'") as $r) {
                $have[$r['name']] = true;
            }
        }
    }
    return isset($have[$name]);
}

function q(string $sql, array $params = []): array
{
    $st = db()->prepare($sql);
    $st->execute($params);
    return $st->fetchAll();
}

function q1(string $sql, array $params = [])
{
    $st = db()->prepare($sql);
    $st->execute($params);
    $row = $st->fetch();
    return $row === false ? null : $row;
}

function h($s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function url(string $path, array $query = []): string
{
    $parts = array_map(fn ($p) => rawurlencode((string) $p), array_filter(explode('/', trim($path, '/')), 'strlen'));
    $u = '/' . implode('/', $parts);
    if ($query) {
        $u .= '?' . http_build_query($query);
    }
    return $u;
}

function n($x): string
{
    $s = number_format((int) $x, 0, ',', '.');
    return lang() === 'en' ? str_replace('.', ',', $s) : $s;
}

// the books in isnady's order: Sunni first, each road in the order the books were added (core.books.order_sql)
const BOOK_ORDER = "CASE c.tradition WHEN 'sunni' THEN 0 ELSE 1 END, c.id";

// the shelves (isnady 2026-12-21): a database that knows them has collection_groups — each book's shelf (hadith, tafsir,
// fiqh, zuhd …), genre, tags and road (sunni, shia, zaydi, ibadi); an older one has none and every book is a hadith book
const SHELVES = ['hadith', 'usul', 'aqida', 'fiqh', 'tafsir', 'ulum-al-quran', 'sira', 'tarikh', 'zuhd', 'adab'];
const ROADS = ['sunni', 'shia', 'zaydi', 'ibadi'];

function has_groups(): bool
{
    static $has = null;
    if ($has === null) {
        $has = db() !== null && (bool) q1("SELECT 1 AS x FROM sqlite_master WHERE type = 'table' AND name = 'collection_groups'");
    }
    return $has;
}

/** The join that gives every collection c its shelf g.kind, genre g.genre and road g.road (NULL on an older database). */
function groups_join(): string
{
    return has_groups() ? ' LEFT JOIN collection_groups g ON g.collection_id = c.id '
                        : ' LEFT JOIN (SELECT NULL AS collection_id, NULL AS kind, NULL AS genre, NULL AS road) g ON 0 ';
}

// ----------------------------------------------------------------- normalisation (core/normalize.py, version 1)

function _fold_table(): array
{
    static $map = null;
    if ($map !== null) {
        return $map;
    }
    $map = [];
    foreach ([[0x0610, 0x061A], [0x064B, 0x065F], [0x06D6, 0x06DC], [0x06DF, 0x06E8], [0x06EA, 0x06ED]] as [$lo, $hi]) {
        for ($c = $lo; $c <= $hi; $c++) {
            $map[mb_chr($c)] = '';
        }
    }
    foreach ([0x0640, 0x0670, 0x27, 0x60, 0x2018, 0x2019, 0x02BF, 0x02BE, 0x02BC] as $c) {
        $map[mb_chr($c)] = '';
    }
    foreach (['أ' => 'ا', 'إ' => 'ا', 'آ' => 'ا', 'ٱ' => 'ا', 'ى' => 'ي', 'ئ' => 'ي', 'ی' => 'ي', 'ؤ' => 'و', 'ة' => 'ه',
              'ک' => 'ك', 'ı' => 'i'] as $a => $b) {
        $map[$a] = $b;
    }
    for ($d = 0; $d < 10; $d++) {
        $map[mb_chr(0x0660 + $d)] = (string) $d;
        $map[mb_chr(0x06F0 + $d)] = (string) $d;
    }
    return $map;
}

function _fold_char(string $ch): string
{
    static $seen = [];
    if (isset($seen[$ch])) {
        return $seen[$ch];
    }
    return $seen[$ch] = _fold_char_once($ch);
}

function _fold_char_once(string $ch): string
{
    $map = _fold_table();
    if (isset($map[$ch])) {
        return $map[$ch];
    }
    $cp = mb_ord($ch);
    if ($cp >= 0x0600 && $cp <= 0x06FF) {
        return $ch;
    }
    if ($cp < 0x80) {
        return strtolower($ch);
    }
    if (class_exists('Normalizer')) {
        $d = Normalizer::normalize($ch, Normalizer::FORM_KD);
        $d = preg_replace('/\p{Mn}+/u', '', (string) $d);
    } else {
        $d = strtr($ch, ['ç' => 'c', 'Ç' => 'c', 'ğ' => 'g', 'Ğ' => 'g', 'ö' => 'o', 'Ö' => 'o', 'ş' => 's', 'Ş' => 's',
                         'ü' => 'u', 'Ü' => 'u', 'İ' => 'i', 'â' => 'a', 'î' => 'i', 'û' => 'u', 'é' => 'e', 'è' => 'e']);
    }
    return str_replace('ı', 'i', mb_strtolower((string) $d));
}

function normalize(string $text): string
{
    $out = '';
    foreach (mb_str_split($text) as $ch) {
        $out .= _fold_char($ch);
    }
    return $out;
}

/** The text with the parts that match the normalised terms marked <mark>, escaped. */
function highlight(string $text, array $terms, int $around = 0): string
{
    $chars = mb_str_split($text);
    // the normalised text as bytes, each byte pointing back at the character it came from
    $flat = '';
    $map = [];
    foreach ($chars as $i => $ch) {
        $f = _fold_char($ch);
        $flat .= $f;
        for ($k = strlen($f); $k > 0; $k--) {
            $map[] = $i;
        }
    }
    $on = array_fill(0, count($chars), false);
    $first = null;
    foreach ($terms as $term) {
        $len = strlen($term);
        if ($len === 0) {
            continue;
        }
        $offset = 0;
        while (($pos = strpos($flat, $term, $offset)) !== false) {
            // every character from the first to the last matched one, and the marks that follow it
            $end = $map[$pos + $len - 1] + 1;
            while ($end < count($chars) && _fold_char($chars[$end]) === '') {
                $end++;
            }
            for ($k = $map[$pos]; $k < $end; $k++) {
                $on[$k] = true;
            }
            $first = $first === null ? $map[$pos] : min($first, $map[$pos]);
            $offset = $pos + $len;
        }
    }
    $from = 0;
    $to = count($chars);
    if ($around > 0 && $to > 2 * $around) {
        $centre = $first ?? 0;
        $from = max(0, $centre - $around);
        $to = min(count($chars), $from + 2 * $around);
    }
    $html = $from > 0 ? '… ' : '';
    $open = false;
    for ($i = $from; $i < $to; $i++) {
        if ($on[$i] && !$open) {
            $html .= '<mark>';
            $open = true;
        } elseif (!$on[$i] && $open) {
            $html .= '</mark>';
            $open = false;
        }
        $html .= h($chars[$i]);
    }
    if ($open) {
        $html .= '</mark>';
    }
    return $html . ($to < count($chars) ? ' …' : '');
}

function is_arabic(string $s): bool
{
    return (bool) preg_match('/\p{Arabic}/u', $s);
}

function database_info(): ?array
{
    if (!is_file(DATABASE_JSON)) {
        return null;
    }
    $d = json_decode((string) file_get_contents(DATABASE_JSON), true);
    return is_array($d) ? $d : null;
}


/** The version of the latest GitHub Release of a desktop edition (kotan-tech/isnady or kotan-tech/isnady-rs), "0.8.21":
 * asked of GitHub at most every six hours and kept beside the databases; DESKTOP_VERSION when GitHub cannot be asked. */
function latest_release(string $repo): string
{
    $cache = ISNADY_DATA . '/release-' . preg_replace('/[^a-z0-9-]/', '', $repo) . '.txt';
    $kept = is_file($cache) ? trim((string) @file_get_contents($cache)) : '';
    if ($kept !== '' && time() - (int) @filemtime($cache) < 6 * 3600) {
        return $kept;
    }
    $ctx = stream_context_create(['http' => ['timeout' => 4, 'ignore_errors' => true,
        'header' => "User-Agent: isnady.net\r\nAccept: application/vnd.github+json\r\n"]]);
    $raw = @file_get_contents('https://api.github.com/repos/kotan-tech/' . $repo . '/releases/latest', false, $ctx);
    $tag = $raw ? (json_decode($raw, true)['tag_name'] ?? '') : '';
    if (preg_match('/^v?(\d+\.\d+\.\d+)$/', (string) $tag, $m)) {
        @file_put_contents($cache, $m[1]);
        return $m[1];
    }
    if ($kept !== '') {
        @touch($cache);                  // asked again in six hours, not at every page
        return $kept;
    }
    return DESKTOP_VERSION;
}

// "" for a text to show; "empty" for one that is no text ("H15", "1.", "-", "[chapter=…]"); "arabic" for Arabic kept
// under another language's name (0.0.81, as isnady's core.search.stray_text)
function stray_text(string $language, ?string $text): string
{
    $t = trim((string) $text);
    $letters = preg_match_all('/\p{L}/u', $t);
    if ($letters < 2) {
        return 'empty';
    }
    if ($language === 'Arabic' && str_starts_with($t, '[chapter=')) {
        return 'empty';
    }
    if (!in_array($language, ['Arabic', 'Urdu', 'Persian'], true) && $letters > 20) {
        $arabic = preg_match_all('/[\x{0600}-\x{06FF}]/u', preg_replace('/[^\p{L}]/u', '', $t));
        if ($arabic > 0.6 * $letters) {
            return 'arabic';
        }
    }
    return '';
}

// a heading without the marks of OpenITI's text ("PARATEXT|", "EDITOR|", "### || CHECK"); only a mark: the introduction
// (0.0.81, as isnady's core.works.clean_title)
function clean_title(string $title): string
{
    if ($title === '') {
        return $title;
    }
    do {
        $before = $title;
        $title = preg_replace('/^(?:\s*(?:PARATEXT|EDITOR)\s*\|+|\s*#+\s*\|*\s*CHECK\b|\s*\|+)\s*/u', '', $title, 1);
    } while ($title !== $before);
    $title = trim($title);
    return $title === '' ? 'مقدمة' : $title;
}
