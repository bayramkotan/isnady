<?php
// isnady.net — a hadith's roads weighed, as isnady's core does it (core/isnad_tree.py, core/strength.py,
// core/turuq.py): the same tree, the same table, the same figures as the desktop and the phone (isnady-strength-1).
// Bayram (2026-12-18): "Web sitesinde hadis ve râvi arayabilecek ve yıllar, senet, yollar … görünmesi lazım".
declare(strict_types=1);

const ST_RANKS = [
    1 => [0.995, 0.99, 1.00], 2 => [0.99, 0.98, 0.997], 3 => [0.985, 0.97, 0.995], 4 => [0.96, 0.93, 0.98],
    5 => [0.92, 0.86, 0.96], 6 => [0.85, 0.75, 0.92], 7 => [0.75, 0.60, 0.88], 8 => [0.60, 0.45, 0.75],
    9 => [0.55, 0.30, 0.75], 10 => [0.30, 0.15, 0.45], 11 => [0.10, 0.03, 0.20], 12 => [0.02, 0.00, 0.05],
];
const ST_RANKS_SHIA = [1 => [0.985, 0.97, 0.995], 2 => [0.95, 0.90, 0.98], 3 => [0.97, 0.94, 0.99], 4 => [0.60, 0.40, 0.75]];
const ST_UNKNOWN = [0.75, 0.30, 0.99];
const ST_PRIOR_MIN = 30;
const ST_GAP = [0.55, 0.30, 0.75];          // rank 9: a road cut short, the men dropped as one unknown man
const ST_MIN_MEN = 2;
const ST_UNCERTAIN = 40;
const ST_DECISIVE = 5;

function st_pct(float $x): int
{
    return (int) floor($x * 100 + 0.5);
}

function st_word(int $p): string
{
    return $p >= 90 ? 'strong' : ($p >= 75 ? 'good' : ($p >= 50 ? 'weak' : 'very_weak'));
}

function st_level(float $r): int
{
    return $r >= 0.90 ? 3 : ($r >= 0.75 ? 2 : ($r >= 0.40 ? 1 : 0));
}

function st_table(?string $scheme): array
{
    return $scheme === 'shia' ? ST_RANKS_SHIA : ST_RANKS;
}

/** The narrations of the same words (takhrij, kind "same"), in core.takhrij.related's order. */
function st_same(int $hid): array
{
    static $cache = [];
    if (isset($cache[$hid])) {
        return $cache[$hid];
    }
    return $cache[$hid] = q("SELECT CASE WHEN r.hadith_a = ? THEN r.hadith_b ELSE r.hadith_a END AS other, c.key, c.name, h.number
              FROM hadith_relations r
              JOIN hadiths h ON h.id = CASE WHEN r.hadith_a = ? THEN r.hadith_b ELSE r.hadith_a END
              JOIN collections c ON c.id = h.collection_id
              WHERE (r.hadith_a = ? OR r.hadith_b = ?) AND r.kind = 'same'
              ORDER BY c.key, h.number_sort", [$hid, $hid, $hid, $hid]);
}

/** A narrator's name as his entry begins it, at most five words (common_link._name). */
function st_name(int $pid): string
{
    static $cache = [];
    if (!isset($cache[$pid])) {
        $row = q1('SELECT name_ar FROM persons WHERE id = ?', [$pid]);
        $words = preg_split('/\s+/u', trim((string) ($row['name_ar'] ?? '')), -1, PREG_SPLIT_NO_EMPTY);
        $words = array_slice($words, 0, 5);
        while ($words && in_array(end($words), ['بن', 'بنت', 'ابن', 'أبو', 'أبي', 'أم'], true)) {
            array_pop($words);
        }
        $cache[$pid] = implode(' ', $words);
    }
    return $cache[$pid];
}

/** The isnad tree from the top (isnad_tree.build): nodes [{id, parent, label, kind, chains, depth, person, hadith, key}]. */
function st_tree(int $hid): array
{
    $here = q1('SELECT c.key, c.name, h.number FROM hadiths h JOIN collections c ON c.id = h.collection_id WHERE h.id = ?', [$hid]);
    if (!$here) {
        return ['narrations' => 0, 'nodes' => []];
    }
    $narr = [[$hid, $here['key'], $here['name'], $here['number']]];
    foreach (st_same($hid) as $r) {
        $narr[] = [(int) $r['other'], $r['key'], $r['name'], $r['number']];
    }
    $nodes = [];
    $index = [];
    $child = function (int $parent, string $key, string $label, string $kind, int $depth, ?int $person = null) use (&$nodes, &$index): int {
        if (isset($index["$parent|$key"])) {
            $nodes[$index["$parent|$key"]]['chains']++;
            return $index["$parent|$key"];
        }
        $id = count($nodes);
        $nodes[] = ['id' => $id, 'parent' => $parent, 'label' => $label, 'kind' => $kind, 'chains' => 1,
                    'depth' => $depth, 'person' => $person, 'hadith' => null, 'key' => null];
        $index["$parent|$key"] = $id;
        return $id;
    };
    $used = 0;
    foreach ($narr as $k => [$h, $bkey, $bname, $number]) {
        $is = q1('SELECT id, reaches_prophet FROM isnads WHERE hadith_id = ? AND ordinal = 1', [$h]);
        if (!$is) {
            continue;
        }
        $links = q('SELECT person_id, raw_name FROM isnad_links WHERE isnad_id = ? ORDER BY position DESC', [$is['id']]);
        if (!$links) {
            continue;
        }
        $used++;
        $at = -1;
        $depth = 0;
        if ($is['reaches_prophet']) {
            $at = $child($at, 'prophet', 'النبي ﷺ', 'prophet', $depth++);
        }
        foreach ($links as $pos => $l) {
            $raw = trim(preg_replace('/\s+/u', ' ', (string) $l['raw_name']));
            if ($l['person_id'] !== null) {
                $pid = (int) $l['person_id'];
                $at = $child($at, "p$pid", st_name($pid) ?: $raw, 'narrator', $depth++, $pid);
            } else {
                $at = $child($at, "r$k:$pos", $raw, 'unread', $depth++);
            }
        }
        $leaf = $child($at, "b$k", "$bname $number", 'book', $depth);
        $nodes[$leaf]['hadith'] = $h;
        $nodes[$leaf]['key'] = $bkey;
        $nodes[$leaf]['number'] = $number;
    }
    return ['narrations' => $used, 'nodes' => $nodes];
}

/** (r, lo, hi, links) of a book: the mean of its ranked links, the 10th percentile of the lows, the 90th of the highs. */
function st_prior(string $key): array
{
    static $cache = [];
    if (isset($cache[$key])) {
        return $cache[$key];
    }
    // reckoned once for every book in site.db (build_site_index.php, isnady.net 0.0.61): a page no longer reads all the
    // chains of each book its roads pass through
    if (site_table('book_prior')) {
        $r = q1('SELECT r, lo, hi, links FROM site.book_prior WHERE key = ?', [$key]);
        if ($r) {
            return $cache[$key] = [(float) $r['r'], (float) $r['lo'], (float) $r['hi'], (int) $r['links']];
        }
        return $cache[$key] = [ST_UNKNOWN[0], ST_UNKNOWN[1], ST_UNKNOWN[2], 0];
    }
    $rows = q('SELECT v.rank_scheme, v.rank, COUNT(*) AS n FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
               JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
               JOIN verdicts v ON v.id = (SELECT MIN(id) FROM verdicts WHERE person_id = l.person_id)
               WHERE c.key = ? AND l.person_id IS NOT NULL AND v.rank IS NOT NULL GROUP BY v.rank_scheme, v.rank', [$key]);
    return $cache[$key] = st_prior_of($rows);
}

/** st_prior from a book's ranked links counted by (rank_scheme, rank, n). */
function st_prior_of(array $rows): array
{
    $ranked = [];
    $total = 0;
    foreach ($rows as $r) {
        $table = st_table($r['rank_scheme']);
        $rank = (int) $r['rank'];
        if (!isset($table[$rank]) || ($r['rank_scheme'] !== 'shia' && $rank === 1)) {
            continue;
        }
        $ranked[] = [$table[$rank], (int) $r['n']];
        $total += (int) $r['n'];
    }
    if ($total < ST_PRIOR_MIN) {
        return [ST_UNKNOWN[0], ST_UNKNOWN[1], ST_UNKNOWN[2], $total];
    }
    $at = function (int $which, float $share) use ($ranked, $total): float {
        $values = array_map(fn($x) => [$x[0][$which], $x[1]], $ranked);
        usort($values, fn($a, $b) => $a[0] <=> $b[0] ?: $a[1] <=> $b[1]);
        $seen = 0;
        foreach ($values as [$x, $n]) {
            $seen += $n;
            if ($seen >= $share * $total) {
                return $x;
            }
        }
        return end($values)[0];
    };
    $weight = 0.0;
    foreach ($ranked as [$v, $n]) {
        $weight += $v[0] * $n;
    }
    return [$weight / $total, $at(1, 0.10), $at(2, 0.90), $total];
}

function st_reach(array $kids, array $value, int $n): float
{
    if (empty($kids[$n])) {
        return $value[$n];
    }
    $lost = 1.0;
    foreach ($kids[$n] as $c) {
        $lost *= 1.0 - st_reach($kids, $value, $c);
    }
    return $value[$n] * (1.0 - $lost);
}

/** strength.analyse: the same keys, the same figures. */
function st_analyse(int $hid): array
{
    $tree = st_tree($hid);
    $nodes = $tree['nodes'];
    $out = ['reaches' => false, 'narrations' => $tree['narrations'], 'nodes' => []];
    $root = null;
    foreach ($nodes as $n) {
        if ($n['parent'] === -1 && $n['kind'] === 'prophet') {
            $root = $n['id'];
            break;
        }
    }
    if ($root === null) {
        return $out;
    }
    $kids = [];
    foreach ($nodes as $n) {
        $kids[$n['parent']][] = $n['id'];
    }
    $inside = [];
    $stack = [$root];
    while ($stack) {
        $n = array_pop($stack);
        $inside[$n] = true;
        foreach ($kids[$n] ?? [] as $c) {
            $stack[] = $c;
        }
    }
    $first_book = function (int $n) use ($kids): int {
        while (!empty($kids[$n])) {
            $n = $kids[$n][0];
        }
        return $n;
    };
    $priors = [];
    $info = [];
    foreach ($nodes as $n) {
        $id = $n['id'];
        if (!isset($inside[$id])) {
            continue;
        }
        if ($n['kind'] === 'prophet' || $n['kind'] === 'book') {
            [$r, $lo, $hi] = [1.0, 1.0, 1.0];
            $gap = false;
            if ($n['kind'] === 'book') {
                $men = 0;
                for ($at = $n['parent']; $at !== -1; $at = $nodes[$at]['parent']) {
                    $men += in_array($nodes[$at]['kind'], ['narrator', 'unread'], true) ? 1 : 0;
                }
                if ($men < ST_MIN_MEN) {
                    [$r, $lo, $hi] = ST_GAP;
                    $gap = true;
                }
            }
            $info[$id] = ['r' => $r, 'lo' => $lo, 'hi' => $hi, 'scheme' => null, 'rank' => null, 'known' => true, 'gap' => $gap];
            continue;
        }
        $key = (string) ($nodes[$first_book($id)]['key'] ?? '');
        $priors[$key] ??= st_prior($key);
        $scheme = $rank = null;
        if ($n['kind'] === 'narrator') {
            $v = q1('SELECT rank_scheme, rank FROM verdicts WHERE person_id = ? ORDER BY id LIMIT 1', [$n['person']]);
            if ($v) {
                [$scheme, $rank] = [$v['rank_scheme'], $v['rank'] === null ? null : (int) $v['rank']];
            }
        }
        $table = st_table($scheme);
        if ($rank !== null && isset($table[$rank])) {
            [$r, $lo, $hi] = $table[$rank];
            $known = true;
        } else {
            [$r, $lo, $hi] = $priors[$key];
            $known = false;
        }
        $info[$id] = ['r' => (float) $r, 'lo' => (float) $lo, 'hi' => (float) $hi, 'scheme' => $scheme, 'rank' => $rank,
                      'known' => $known, 'gap' => false];
    }
    $mid = array_map(fn($v) => $v['r'], $info);
    $low = array_map(fn($v) => $v['lo'], $info);
    $high = array_map(fn($v) => $v['hi'], $info);
    $r = st_reach($kids, $mid, $root);
    $lo = st_reach($kids, $low, $root);
    $hi = st_reach($kids, $high, $root);
    $trunk = [];
    $at = $root;
    while (count($kids[$at] ?? []) === 1 && $nodes[$kids[$at][0]]['kind'] !== 'book') {
        $at = $kids[$at][0];
        $trunk[] = $at;
    }
    $ceiling = 1.0;
    foreach ($trunk as $k) {
        $ceiling *= $mid[$k];
    }
    $roads = [];
    foreach ($nodes as $n) {
        if (!isset($inside[$n['id']]) || $n['kind'] !== 'book') {
            continue;
        }
        $path = [];
        for ($at = $n['parent']; $at !== -1; $at = $nodes[$at]['parent']) {
            $path[] = $at;
        }
        $path = array_reverse($path);
        $men = array_values(array_filter($path, fn($k) => in_array($nodes[$k]['kind'], ['narrator', 'unread'], true)));
        $product = $mid[$n['id']];
        $weakest = null;
        foreach ($men as $k) {
            $product *= $mid[$k];
            if ($weakest === null || $mid[$k] < $mid[$weakest]) {
                $weakest = $k;
            }
        }
        $roads[] = ['book' => $n['label'], 'key' => $n['key'], 'number' => $n['number'] ?? '', 'knots' => $men,
                    'r' => $product, 'percent' => st_pct($product), 'weakest' => $weakest, 'cut' => $info[$n['id']]['gap']];
    }
    $swings = [];
    $ids = array_keys($inside);
    sort($ids);
    foreach ($ids as $k) {
        if (!in_array($nodes[$k]['kind'], ['narrator', 'unread'], true)) {
            continue;
        }
        $a = $mid;
        $a[$k] = $low[$k];
        $b = $mid;
        $b[$k] = $high[$k];
        $pl = st_pct(st_reach($kids, $a, $root));
        $ph = st_pct(st_reach($kids, $b, $root));
        $swings[] = ['knot' => $k, 'low' => $pl, 'high' => $ph, 'swing' => $ph - $pl];
    }
    usort($swings, fn($x, $y) => [$y['swing'], $x['knot']] <=> [$x['swing'], $y['knot']]);
    $p = st_pct($r);
    $pl = st_pct($lo);
    $ph = st_pct($hi);
    $unknown = 0;
    $shown = [];
    foreach ($ids as $k) {
        if (in_array($nodes[$k]['kind'], ['narrator', 'unread'], true) && !$info[$k]['known']) {
            $unknown++;
        }
        $shown[] = $nodes[$k] + ['r' => $info[$k]['r'], 'percent' => st_pct($info[$k]['r']), 'known' => $info[$k]['known'],
                                 'scheme' => $info[$k]['scheme'], 'rank' => $info[$k]['rank'], 'cut' => $info[$k]['gap']];
    }
    ksort($priors);
    return ['reaches' => true, 'narrations' => $tree['narrations'], 'r' => $r, 'percent' => $p, 'low' => $pl, 'high' => $ph,
            'word' => st_word($p), 'uncertain' => $ph - $pl >= ST_UNCERTAIN, 'trunk' => $trunk, 'ceiling' => st_pct($ceiling),
            'roads' => $roads, 'decisive' => array_slice(array_values(array_filter($swings, fn($s) => $s['swing'] > 0)), 0, ST_DECISIVE),
            'unknown' => $unknown,
            'priors' => array_map(fn($v) => ['r' => st_pct($v[0]), 'low' => st_pct($v[1]), 'high' => st_pct($v[2]), 'links' => $v[3]], $priors),
            'nodes' => $shown];
}

/** turuq.classify without al-Kattani: gharib, aziz or mashhur by the fewest narrators at a place of the chain. */
function st_turuq(int $hid): array
{
    $narr = array_merge([$hid], array_map(fn($r) => (int) $r['other'], st_same($hid)));
    $paths = [];
    foreach ($narr as $h) {
        foreach (q('SELECT id FROM isnads WHERE hadith_id = ? AND problem IS NULL ORDER BY ordinal', [$h]) as $is) {
            $path = [];
            foreach (q('SELECT person_id FROM isnad_links WHERE isnad_id = ? ORDER BY position DESC', [$is['id']]) as $l) {
                if ($l['person_id'] === null) {
                    break;
                }
                $pid = (int) $l['person_id'];
                if (!$path || end($path) !== $pid) {
                    $path[] = $pid;
                }
            }
            if ($path) {
                $paths[] = $path;
            }
        }
    }
    $out = ['narrations' => count($narr), 'chains' => count($paths), 'places' => [], 'kind' => null, 'alone' => null];
    if (!$paths || !q1('SELECT 1 AS x FROM hadith_relations LIMIT 1')) {
        return $out;
    }
    $depth = min(array_map('count', $paths));
    $fewest = null;
    for ($k = 0; $k < $depth; $k++) {
        $who = [];
        foreach ($paths as $p) {
            if (!in_array($p[$k], $who, true)) {
                $who[] = $p[$k];
            }
        }
        $out['places'][] = ['place' => $k + 1, 'count' => count($who), 'who' => array_slice($who, 0, 12)];
        if ($fewest === null || count($who) < $fewest[1]) {
            $fewest = [$k, count($who), $who];
        }
    }
    if ($fewest !== null) {
        [$k, $count, $who] = $fewest;
        $out['kind'] = ['gharib', 'aziz', 'mashhur'][min($count, 3) - 1];
        if ($count === 1) {
            $out['alone'] = ['place' => $k + 1, 'id' => $who[0], 'name' => st_name($who[0])];
        }
    }
    return $out;
}
