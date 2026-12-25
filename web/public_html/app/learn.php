<?php
// isnady.net — /learn (0.0.31; 0.0.65 all of Learn): the hub (/learn), the nine articles (/learn/<article>) and the 81
// terms (/learn/term/<id>) in fifteen languages, with the interactive plates (assets/learnviz.js) and the figures —
// the same SVG files the desktop and isnady-rs draw (isnady's tools/build_learn_figures.py and build_learn_viz.py
// write them and app/learn/<lang>.json). No database: the numbers in the figures were counted once, on every book.
declare(strict_types=1);

/** The article in the reader's language: Arabic, Turkish or English (English for the other languages). */
function learn_lang(): string
{
    return in_array(lang(), ['ar', 'tr', 'en'], true) ? lang() : 'en';
}

function learn_say($value, string $code)
{
    if (is_array($value) && array_key_exists('en', $value)) {
        return $value[$code] ?? $value['en'];
    }
    return $value;
}

/** The languages of Learn (0.0.65): every page in fifteen; the site's other languages read it in English. */
const LEARN_LANGS = ['ar', 'tr', 'en', 'de', 'fr', 'es', 'pt', 'ru', 'id', 'ms', 'ur', 'bn', 'fa', 'az', 'uz'];
const LEARN_STAGES = [['sunnah', 'preservation', 'tadwin', 'writing'], ['kinds', 'method', 'booktypes'], ['weighing', 'numbers']];
const LEARN_CAT = ['grades' => '#2E7D5B', 'chain_kinds' => '#1D63A8', 'chain' => '#6A4C93', 'transmission' => '#0F7C8C',
    'critics' => '#A23B54', 'generations' => '#8A5A1E', 'names' => '#B5651D', 'shia' => '#7A6A12', 'books' => '#4E6A86',
    'measures' => '#C0392B'];
// the plates of each article (section → kind, preset) and of the terms: as learnviz.js's LV.PLATES and LV.TERM_PLATE
const LEARN_PLATES = [
    'preservation' => [2 => ['timeline', []]],
    'kinds' => [0 => ['count', []], 1 => ['gates', []], 2 => ['breaks', ['gaps' => [1]]], 3 => ['whose', []]],
    'booktypes' => [4 => ['whose', ['end' => 1]]],
    'weighing' => [3 => ['serial', []], 4 => ['serial', ['two' => 1]], 12 => ['count', ['n' => [1, 1, 2, 5]]],
                   13 => ['count', ['n' => [2, 4, 4, 5]]], 14 => ['count', ['n' => [3, 3, 4, 6]]]],
    'tadwin' => [6 => ['timeline', []]],
    'writing' => [0 => ['ways', []]],
    'method' => [1 => ['gates', []], 3 => ['count', ['n' => [10, 11, 12, 12]]]],
];
const LEARN_TERM_PLATES = ['muttasil', 'musnad', 'isnad', 'sanad', 'muallaq', 'mursal', 'munqati', 'mudal', 'mudallas',
    'mudallis', 'an', 'gharib', 'aziz', 'mashhur', 'mutawatir', 'ahad', 'tabaqa', 'sahih', 'hasan', 'daif', 'shadhdh',
    'muallal', 'mawdu', 'adala', 'dabt', 'marfu', 'mawquf', 'maqtu', 'sahabi', 'tabii', 'thiqa', 'thabt', 'hafiz', 'rank',
    'jarh_tadil', 'saduq', 'maqbul', 'mastur', 'majhul', 'daif_narrator', 'matruk', 'kadhdhab', 'tariq', 'mutabaa',
    'shahid', 'itibar', 'sama', 'haddathana', 'qiraa', 'akhbarana', 'ijaza', 'munawala', 'mukataba', 'wijada'];

function learn_code(): string
{
    return in_array(lang(), LEARN_LANGS, true) ? lang() : 'en';
}

/** Learn in the reader's language: app/learn/<lang>.json (isnady's tools/build_learn_viz.py writes it). */
function learn_data(): array
{
    static $d = null;
    if ($d === null) {
        $d = json_decode((string) file_get_contents(__DIR__ . '/learn/' . learn_code() . '.json'), true);
        $d['byId'] = array_column($d['terms'], null, 'id');
        $d['arts'] = array_column($d['articles'], null, 'id');
    }
    return $d;
}

/** A figure, light and dark, drawn in the page (it takes the page's fonts); the reader's language or English. */
function learn_svg(string $rel, string $title = ''): array
{
    $out = [];
    foreach (['light', 'dark'] as $theme) {
        $svg = '';
        foreach (array_unique([learn_code(), 'en']) as $code) {
            $file = __DIR__ . '/../assets/learn/' . $theme . '/' . $code . '/' . $rel . '.svg';
            if (is_file($file)) {
                $svg = (string) file_get_contents($file);
                break;
            }
        }
        if ($svg !== '' && $title !== '') {
            $svg = preg_replace('/^<svg /', '<svg role="img" aria-label="' . h($title) . '" ', $svg, 1);
        }
        $out[$theme] = $svg;
    }
    return $out;
}

function learn_figure_x(string $id, string $cap): string
{
    $f = learn_svg(basename($id), $cap);
    if ($f['light'] === '') {
        return '';
    }
    return '<figure class="lx-fig"><div class="fl">' . $f['light'] . '</div><div class="fd">' . ($f['dark'] ?: $f['light']) . '</div>'
         . ($cap !== '' ? '<figcaption>' . h($cap) . '</figcaption>' : '') . '</figure>';
}

function learn_plate(string $kind, array $preset): string
{
    return '<div data-lv="' . h($kind) . '" data-preset="' . h(json_encode((object) $preset)) . '"></div>';
}

/** The diagrams of the articles, drawn in HTML: tree · flow · lanes · chains (learn_diagram.py draws the same). */
function learn_diagram(array $d): string
{
    $lane = ['#B7862A', '#2F6FBF', '#2E8B61', '#8B4A2B'];
    $h = '<div class="dgx">' . (!empty($d['title']) ? '<div class="dgx-t">' . h($d['title']) . '</div>' : '');
    $kind = $d['kind'] ?? '';
    if ($kind === 'tree') {
        $r = $d['root'] ?? [];
        $h .= '<div class="dgx-root">' . h($r['label'] ?? '') . (!empty($r['note']) ? ' <span style="opacity:.75;font-weight:400">' . h($r['note']) . '</span>' : '')
            . '</div><div class="dgx-kids">';
        foreach (($r['children'] ?? []) as $i => $k) {
            $h .= '<div class="dgx-kid" style="--c:' . $lane[$i % 4] . '"><b>' . h($k['label'] ?? '') . '</b>' . (!empty($k['note']) ? '<span>' . h($k['note']) . '</span>' : '');
            if (!empty($k['children'])) {
                $h .= '<div class="dgx-sub">';
                foreach ($k['children'] as $g) {
                    $h .= '<div><b>' . h($g['label'] ?? '') . '</b>' . (!empty($g['note']) ? ' — ' . h($g['note']) : '') . '</div>';
                }
                $h .= '</div>';
            }
            $h .= '</div>';
        }
        $h .= '</div>';
    } elseif ($kind === 'flow') {
        $h .= '<div class="dgx-flow">';
        foreach ($d['steps'] as $i => $st) {
            $h .= '<div class="dgx-step"><i>' . ($i + 1) . '</i><div><b>' . h($st['label'] ?? '') . '</b><span>' . h($st['note'] ?? '') . '</span></div>'
                . (!empty($st['fail']) ? '<div class="dgx-fail">' . h($st['fail']) . '</div>' : '<div></div>') . '</div>';
        }
        $h .= '</div>' . (!empty($d['end']) ? '<div class="dgx-end">✓ ' . h($d['end']) . '</div>' : '');
    } elseif ($kind === 'lanes') {
        $n = count($d['lanes']);
        $h .= '<div class="dgx-lanes"><div class="dgx-lrow" style="--n:' . $n . '"><b></b>';
        foreach ($d['lanes'] as $i => $l) {
            $h .= '<div class="dgx-lh" style="--c:' . $lane[$i % 4] . '">' . h($l['name']) . '</div>';
        }
        $h .= '</div>';
        foreach ($d['rows'] as $row) {
            $h .= '<div class="dgx-lrow" style="--n:' . $n . '"><b>' . h($row['when'] ?? '') . '</b>';
            foreach ($d['lanes'] as $i => $l) {
                $h .= '<div class="dgx-cell" style="--c:' . $lane[$i % 4] . '"><i>' . h($l['name']) . '</i>' . h($row['cells'][$l['key']] ?? '') . '</div>';
            }
            $h .= '</div>';
        }
        $h .= '</div>';
    } elseif ($kind === 'chains') {
        $h .= '<div class="dgx-chains">';
        foreach ($d['rows'] as $row) {
            $gaps = $row['gaps'] ?? [];
            $hid = $row['hidden'] ?? [];
            $h .= '<div class="dgx-cr"><b>' . h($row['label'] ?? '') . '</b><div class="dgx-ch">';
            foreach ($d['nodes'] as $i => $nd) {
                $g = in_array($i, $gaps, true);
                $x = in_array($i, $hid, true);
                if ($i) {
                    $br = $g || $x || in_array($i - 1, $gaps, true) || in_array($i - 1, $hid, true);
                    $h .= '<div class="dgx-l' . ($br ? ' br' : '') . '"></div>';
                }
                $h .= '<div class="dgx-n' . ($g ? ' gap' : ($x ? ' hid' : '')) . '" title="' . h($nd) . '">' . ($g ? '✗' : ($x ? '?' : ($i === 0 ? 'ﷺ' : (string) $i))) . '</div>';
            }
            $h .= '</div><span>' . h($row['note'] ?? '') . '</span></div>';
        }
        $h .= '</div>';
    }
    return $h . '</div>';
}

/** An article's plates and figures: [plates, figures]. */
function learn_counts(array $a): array
{
    $f = 0;
    foreach ($a['sections'] as $s) {
        $f += (int) (preg_match('/^(figure|diagram):/', $s['b']) || $s['b'] === 'timeline');
    }
    return [count(LEARN_PLATES[$a['id']] ?? []), $f];
}

/** The small picture of a tile of the hub: what its plate does. */
function learn_mini(string $kind): string
{
    $g = 'var(--gold-l)';
    $b = 'var(--brand)';
    $w = 'var(--weak)';
    $m = 'var(--muted)';
    $x = '';
    if ($kind === 'breaks') {
        foreach (range(0, 5) as $i) {
            if ($i) {
                $br = $i === 2 || $i === 3;
                $x .= '<line x1="' . (30 + ($i - 1) * 36 + 12) . '" y1="59" x2="' . (30 + $i * 36 - 12) . '" y2="59" stroke="' . ($br ? $w : $b) . '" stroke-width="3"' . ($br ? ' stroke-dasharray="4 4"' : '') . '/>';
            }
            $x .= '<circle cx="' . (30 + $i * 36) . '" cy="59" r="12" fill="' . ($i === 2 ? 'none' : ($i === 0 ? $g : $b)) . '" stroke="' . ($i === 2 ? $w : 'none') . '" stroke-width="2" stroke-dasharray="4 3"/>';
        }
    } elseif ($kind === 'count') {
        foreach ([1, 2, 4, 6] as $r => $n) {
            for ($i = 0; $i < $n; $i++) {
                $x .= '<circle cx="' . (120 - ($n - 1) * 10 + $i * 20) . '" cy="' . (22 + $r * 25) . '" r="7" fill="' . ($n === 1 ? 'var(--fair)' : $b) . '"/>';
            }
        }
    } elseif ($kind === 'gates') {
        foreach (range(0, 4) as $i) {
            $x .= '<rect x="40" y="' . (12 + $i * 20) . '" width="160" height="14" rx="7" fill="' . ($i === 2 ? 'var(--fair)' : 'var(--good)') . '" opacity="' . ($i === 2 ? '0.9' : (string) (0.35 + $i * 0.1)) . '"/>';
        }
    } elseif ($kind === 'serial') {
        foreach ([1, 0.985, 0.96, 0.93, 0.85] as $i => $r) {
            $x .= '<rect x="30" y="' . (14 + $i * 19) . '" width="' . (180 * $r) . '" height="11" rx="5" fill="' . ($r > 0.9 ? 'var(--good)' : 'var(--brand)') . '"/>';
        }
    } elseif ($kind === 'ways') {
        $x = '<circle cx="70" cy="44" r="11" fill="' . $b . '"/><path d="M51 88q0-28 19-28t19 28z" fill="' . $b . '"/><circle cx="170" cy="44" r="11" fill="' . $m . '"/><path d="M151 88q0-28 19-28t19 28z" fill="' . $m . '"/>';
        foreach ([0, 1, 2] as $k) {
            $x .= '<path d="M' . (102 + $k * 14) . ' ' . (54 - $k * 6) . 'q10 ' . (10 + $k * 6) . ' 0 ' . (20 + $k * 12) . '" stroke="' . $g . '" stroke-width="2.4" fill="none"/>';
        }
    } else {
        $x = '<line x1="20" y1="70" x2="220" y2="70" stroke="' . $m . '" stroke-opacity=".5"/>';
        foreach ([24, 50, 70, 104, 120, 150, 175, 196] as $i => $px) {
            $y = $i % 2 ? 92 : 44;
            $x .= '<line x1="' . $px . '" y1="70" x2="' . $px . '" y2="' . $y . '" stroke="' . $m . '" stroke-opacity=".5"/><circle cx="' . $px . '" cy="' . $y . '" r="5" fill="' . ($i === 3 ? $g : $b) . '"/>';
        }
    }
    return '<svg viewBox="0 0 240 118" aria-hidden="true">' . $x . '</svg>';
}

/** The page around Learn: its styles, its data and its scripts with the content. */
function learn_shell(string $inner, string $term = ''): string
{
    $d = learn_data();
    $v = SITE_VERSION;
    $viz = ['lang' => $d['lang'], 'T' => $d['T'], 'timeline' => $d['timeline'], 'terms' => []];
    foreach ($d['terms'] as $x) {
        $viz['terms'][$x['id']] = ['name' => $x['name'], 'ar' => $x['ar'], 'short' => $x['short']];
    }
    $dir = in_array($d['lang'], ['ar', 'fa', 'ur'], true) ? 'rtl' : 'ltr';
    $json = json_encode($viz, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP);
    return '<link rel="stylesheet" href="/assets/learn.css?v=' . h($v) . '"><link rel="stylesheet" href="/assets/learnviz.css?v=' . h($v) . '">'
         . '<div class="lx" lang="' . h($d['lang']) . '" dir="' . $dir . '"' . ($term !== '' ? ' data-term="' . h($term) . '"' : '') . '>' . $inner . '</div>'
         . '<script>window.LEARN_VIZ=' . $json . ';</script>'
         . '<script src="/assets/learnviz.js?v=' . h($v) . '"></script><script src="/assets/learnapp.js?v=' . h($v) . '"></script>';
}

function learn_upper(string $s, string $code): string
{
    $first = mb_substr($s, 0, 1);
    if (in_array($code, ['tr', 'az'], true) && $first === 'i') {
        $first = 'İ';
    }
    return mb_strtoupper($first) . mb_substr($s, 1);
}

/** isnady.net/learn (0.0.65): the hub — the roads, the reading path in three stages, the plates, the glossary. */
function page_learn(): array
{
    $d = learn_data();
    $T = $d['T'];
    $order = array_merge(...LEARN_STAGES);
    $plates = 0;
    $figs = count($d['terms']);
    foreach ($d['articles'] as $a) {
        [$p, $f] = learn_counts($a);
        $plates += $p;
        $figs += $f;
    }
    $h = '<section class="lx-hero"><div class="lx-hero-in"><div><h1>' . h($T['hub_title']) . '</h1><p>' . h($T['hub_sub']) . '</p>'
       . '<div class="lx-btns"><a class="lx-btn gilt" href="' . h(url('learn/' . $order[0])) . '">' . h($T['hub_read']) . '</a>'
       . '<a class="lx-btn ghost" href="#gloss">' . h($T['hub_gloss']) . '</a></div></div>'
       . '<div><svg class="lx-tree" id="lxTree" role="img" aria-label="' . h($T['hub_tree_cap']) . '"></svg><div class="lx-tree-cap">' . h($T['hub_tree_cap']) . '</div></div></div>'
       . '<div class="lx-hero-stats"><span><b>' . count($d['articles']) . '</b>' . h($T['st_articles']) . '</span><span><b>' . count($d['terms']) . '</b>' . h($T['st_terms']) . '</span>'
       . '<span><b>' . $plates . '</b>' . h($T['st_plates']) . '</span><span><b>' . $figs . '</b>' . h($T['st_figs']) . '</span></div></section>';
    $h .= '<section class="lx-sec"><h2>' . h($T['path_title']) . '</h2><p class="lx-sub">' . h($T['path_sub']) . '</p><div class="lx-path">';
    foreach (LEARN_STAGES as $si => $ids) {
        $h .= '<div class="lx-stage"><h3><i>' . ($si + 1) . '</i>' . h($T['stages'][$si]) . '</h3>';
        foreach ($ids as $id) {
            $a = $d['arts'][$id] ?? null;
            if (!$a) {
                continue;
            }
            [$p, $f] = learn_counts($a);
            $em = ($p ? '<span>' . h(str_replace('{n}', (string) $p, $T['n_plates'])) . '</span>' : '')
                . ($f ? '<span>' . h(str_replace('{n}', (string) $f, $T['n_figs'])) . '</span>' : '');
            $h .= '<a class="lx-art" href="' . h(url('learn/' . $id)) . '"><b>' . h($a['title']) . '</b><span>' . h($a['simple'] ?: $a['lead']) . '</span>'
                . ($em ? '<em>' . $em . '</em>' : '') . '</a>';
        }
        $h .= '</div>';
    }
    $h .= '</div></section>';
    $tiles = [['breaks', 'kinds', 2, 'br'], ['count', 'kinds', 0, 'ct'], ['gates', 'kinds', 1, 'gt'], ['serial', 'weighing', 3, 'se'],
              ['ways', 'writing', 0, 'wy'], ['timeline', 'tadwin', 6, 'tl']];
    $h .= '<section class="lx-sec"><h2>' . h($T['tiles_title']) . '</h2><p class="lx-sub">' . h($T['tiles_sub']) . '</p><div class="lx-tiles">';
    foreach ($tiles as [$k, $a, $s, $pre]) {
        $h .= '<a class="lx-tile" href="' . h(url('learn/' . $a)) . '#s' . $s . '">' . learn_mini($k) . '<div><b>' . h($T[$pre . '_title']) . '</b><span>'
            . h($d['arts'][$a]['title']) . '</span></div></a>';
    }
    $h .= '</div></section>';
    $chips = '<button class="lx-chip" data-cat="" aria-pressed="true">' . h($T['gloss_all']) . '</button>';
    foreach ($d['cats'] as $k => $v) {
        $chips .= '<button class="lx-chip" data-cat="' . h($k) . '" style="--c:' . (LEARN_CAT[$k] ?? '#4E6A86') . '" aria-pressed="false"><i></i>' . h($v) . '</button>';
    }
    $terms = '';
    foreach ($d['terms'] as $x) {
        $terms .= '<a class="lx-term" href="' . h(url('learn/term/' . $x['id'])) . '" style="--c:' . (LEARN_CAT[$x['cat']] ?? '#4E6A86') . '" data-cat="' . h($x['cat']) . '"'
                . ' data-find="' . h($x['name'] . ' ' . $x['short'] . ' ' . $x['id']) . '" data-ar="' . h($x['ar']) . '">'
                . '<b>' . h($x['name']) . '</b><span class="ar" lang="ar">' . h($x['ar']) . '</span><span>' . h($x['short']) . '</span></a>';
    }
    $h .= '<section class="lx-sec" id="gloss"><h2>' . h($T['gloss_title']) . '</h2><p class="lx-sub">' . h($T['gloss_sub']) . '</p>'
        . '<div class="lx-gloss-bar"><label class="lx-search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
        . '<input type="search" placeholder="' . h($T['gloss_search']) . '" aria-label="' . h($T['gloss_search']) . '"></label></div>'
        . '<div class="lx-chips">' . $chips . '</div><div class="lx-terms">' . $terms . '</div><div class="lx-empty" hidden>' . h($T['gloss_none']) . '</div></section>';
    return [$T['nav_learn'], learn_shell($h), 'learn'];
}

/** isnady.net/learn/<article> (0.0.65): an article, its contents beside it, its plates, figures and diagrams. */
function page_learn_article(string $id): ?array
{
    $d = learn_data();
    $a = $d['arts'][$id] ?? null;
    if (!$a) {
        return null;
    }
    $T = $d['T'];
    $order = array_merge(...LEARN_STAGES);
    $i = array_search($id, $order, true);
    $prev = $i !== false && $i > 0 ? ($d['arts'][$order[$i - 1]] ?? null) : null;
    $next = $i !== false ? ($d['arts'][$order[$i + 1] ?? ''] ?? null) : null;
    $stage = 0;
    foreach (LEARN_STAGES as $si => $ids) {
        if (in_array($id, $ids, true)) {
            $stage = $si;
        }
    }
    $pl = LEARN_PLATES[$id] ?? [];
    $toc = '';
    $body = '';
    foreach ($a['sections'] as $k => $s) {
        $toc .= '<li><a href="#s' . $k . '">' . h($s['h']) . (isset($pl[$k]) ? '<span class="viz" title="' . h($T['try']) . '">✋</span>' : '') . '</a></li>';
        $body .= '<section class="lx-s" id="s' . $k . '"><h2>' . h($s['h']) . '</h2>';
        foreach ($s['p'] as $p) {
            $body .= '<p>' . h($p) . '</p>';
        }
        if (isset($pl[$k])) {
            $body .= learn_plate($pl[$k][0], $pl[$k][1]);
        }
        $b = $s['b'];
        if (str_starts_with($b, 'figure:')) {
            $body .= learn_figure_x(substr($b, 7), (string) ($d['figcap'][substr($b, 7)] ?? ''));
        } elseif (str_starts_with($b, 'diagram:') && isset($d['diagrams'][substr($b, 8)])) {
            $body .= learn_diagram($d['diagrams'][substr($b, 8)]);
        } elseif ($b !== '' && $b !== 'timeline') {
            $body .= '<div class="lx-later">' . h($T['later']) . '</div>';
        }
        $body .= '</section>';
    }
    $h = '<nav class="lx-crumb"><a href="' . h(url('learn')) . '">' . h($T['nav_learn']) . '</a><span>›</span><span>' . h($T['stages'][$stage]) . '</span></nav>'
       . '<header class="lx-head"><h1>' . h($a['title']) . '</h1><p class="lx-lead">' . h($a['lead']) . '</p></header>'
       . ($a['simple'] ? '<aside class="lx-simple"><div class="seal">≈</div><b>' . h($T['simple']) . '</b><p>' . h($a['simple']) . '</p></aside>' : '')
       . '<div class="lx-body"><nav class="lx-rail" aria-label="' . h($T['toc']) . '"><ol>' . $toc . '</ol></nav><div class="lx-main">' . $body
       . ($a['sources'] ? '<p class="lx-src"><b>' . h($T['sources']) . '</b>: ' . h($a['sources']) . '</p>' : '')
       . '<div class="lx-next">' . ($prev ? '<a href="' . h(url('learn/' . $prev['id'])) . '"><small>' . h($T['prev']) . '</small><b>' . h($prev['title']) . '</b></a>' : '<span></span>')
       . ($next ? '<a href="' . h(url('learn/' . $next['id'])) . '"><small>' . h($T['next']) . '</small><b>' . h($next['title']) . '</b></a>' : '') . '</div>'
       . ($id === 'weighing' || $id === 'numbers' ? learn_topics('weighing') : '')
       . '</div></div>';
    return [$a['title'], learn_shell($h), 'learn'];
}

/** isnady.net/learn/term/<id> (0.0.65): a term — in simple words with its picture, short, long, its plate. */
function page_learn_term(string $id): ?array
{
    $d = learn_data();
    $x = $d['byId'][$id] ?? null;
    if (!$x) {
        return null;
    }
    $T = $d['T'];
    $c = LEARN_CAT[$x['cat']] ?? '#4E6A86';
    $f = learn_svg('simple/' . basename($id), $x['name']);
    $fig = $f['light'] !== '' ? '<div class="fig"><div class="fl">' . $f['light'] . '</div><div class="fd">' . $f['dark'] . '</div></div>' : '';
    $chip = fn (array $y) => '<a class="lx-chip" href="' . h(url('learn/term/' . $y['id'])) . '" style="--c:' . (LEARN_CAT[$y['cat']] ?? '#4E6A86') . '"><i></i>' . h($y['name']) . '</a>';
    $rel = '';
    foreach ($x['rel'] as $r) {
        if (isset($d['byId'][$r])) {
            $rel .= $chip($d['byId'][$r]);
        }
    }
    $same = '';
    foreach ($d['terms'] as $y) {
        if ($y['cat'] === $x['cat'] && $y['id'] !== $id) {
            $same .= $chip($y);
        }
    }
    $plate = '';
    if (in_array($id, LEARN_TERM_PLATES, true)) {
        $plate = '<div class="lx-tblock" data-lv-term="' . h($id) . '"></div>';     // learnapp.js puts LV.TERM_PLATE's plate here
    }
    $cat = (string) ($d['cats'][$x['cat']] ?? '');
    $h = '<nav class="lx-crumb"><a href="' . h(url('learn')) . '">' . h($T['nav_learn']) . '</a><span>›</span><a href="' . h(url('learn')) . '#gloss">' . h($T['gloss_title']) . '</a><span>›</span><span>' . h($cat) . '</span></nav>'
       . '<div class="lx-tw" style="--c:' . $c . '"><div><div class="lx-thead"><span class="ar" lang="ar">' . h($x['ar']) . '</span><div><h1>' . h(learn_upper($x['name'], $d['lang'])) . '</h1>'
       . '<span class="cat"><i></i>' . h($cat) . '</span></div></div>'
       . '<aside class="lx-simple"><div class="seal">≈</div><b>' . h($T['simple']) . '</b><p>' . h($x['simple']) . '</p>' . $fig . '</aside>'
       . '<div class="lx-tblock"><h2>' . h($T['short']) . '</h2><p>' . h($x['short']) . '</p></div>'
       . '<div class="lx-tblock"><h2>' . h($T['long']) . '</h2><p>' . h($x['long']) . '</p></div>' . $plate . '</div>'
       . '<aside class="lx-side"><div class="box"><h3>' . h($T['related']) . '</h3><div class="lx-chips">' . $rel . '</div></div>'
       . '<div class="box"><h3>' . h($T['source']) . '</h3><p>' . h($x['src']) . '</p></div>'
       . '<div class="box"><h3>' . h($T['in_cat']) . '</h3><div class="lx-chips">' . $same . '</div></div></aside></div>';
    return [learn_upper($x['name'], $d['lang']), learn_shell($h, $id), 'learn'];
}


/** The Learn topics, a strip at the top of each article (0.0.44): How isnady weighs a hadith · isnady ID. */
function learn_topics(string $here): string
{
    $code = learn_lang();
    $w = json_decode((string) file_get_contents(__DIR__ . '/learn_weighing.json'), true);
    $i = json_decode((string) file_get_contents(__DIR__ . '/learn_ids.json'), true);
    $items = ['weighing' => [url('learn'), (string) learn_say($w['article']['title'], $code)],
              'isnady-id' => [url('learn/isnady-id'), (string) learn_say($i['article']['title'], $code)]];
    $out = '';
    foreach ($items as $k => [$href, $label]) {
        $out .= $k === $here ? '<li aria-current="page"><span>' . h($label) . '</span></li>'
                             : '<li><a href="' . h($href) . '">' . h($label) . '</a></li>';
    }
    return '<nav class="ltopics" aria-label="' . h((string) learn_say($i['article']['topics'], $code)) . '"><b>'
         . h((string) learn_say($i['article']['topics'], $code)) . '</b><ul>' . $out . '</ul></nav>';
}

/** A number as the reader's language writes it: 395.923 in Turkish, 395,923 otherwise. */
function learn_n(int $x, string $code): string
{
    return number_format($x, 0, ',', $code === 'tr' ? '.' : ',');
}

/** A table of the article: the head row and the rows, each cell plain text, an ID or a value in three languages. */
function learn_table(array $cols, array $rows, string $code, string $cls = ''): string
{
    $head = '';
    foreach ((array) learn_say($cols, $code) as $c) {
        $head .= '<th>' . h((string) $c) . '</th>';
    }
    $body = '';
    foreach ($rows as $r) {
        $body .= '<tr>';
        foreach ($r as $cell) {
            $v = (string) learn_say($cell, $code);
            $body .= preg_match('/^[A-Z][A-Z0-9]{1,4}\.[A-Z0-9.]+$/', $v) && is_string($cell)
                ? '<td><a href="' . h(url("h/$v")) . '"><code>' . h($v) . '</code></a></td>'
                : (preg_match('/^[A-Z][A-Z0-9]{0,4}$/', $v) && is_string($cell) ? '<td><code>' . h($v) . '</code></td>' : '<td>' . h($v) . '</td>');
        }
        $body .= '</tr>';
    }
    return '<div class="tablewrap"><table class="ltable ' . h($cls) . '"><thead><tr>' . $head . '</tr></thead><tbody>' . $body . '</tbody></table></div>';
}

/**
 * isnady.net/learn/isnady-id (0.0.44): what an isnady ID is, how to read it, what it corresponds to, why it is made
 * so, the rules that keep it, where it is used, how many there are and the code of every book with the numbering it
 * follows (app/learn_ids.json, from isnady-data's ids/books.json). The numbers come from the database when there is
 * one; isnady.net/ids leads here.
 */
function page_learn_ids(): array
{
    $data = json_decode((string) file_get_contents(__DIR__ . '/learn_ids.json'), true);
    $a = $data['article'];
    $s = $a['s'];
    $code = learn_lang();
    $dir = $code === 'ar' ? ' dir="rtl"' : '';
    $say = fn ($v) => (string) learn_say($v, $code);
    $para = function (array $ps) use ($say): string {
        $o = '';
        foreach ($ps as $p) {
            $o .= '<p>' . h($say($p)) . '</p>';
        }
        return $o;
    };
    $sections = [];
    $sections['glance'] = $para($s['glance']['p']) . learn_table($s['glance']['cols'], array_map(
        fn ($r) => [$r[0], $r[1], 'isnady.net/h/' . $r[0]], $s['glance']['rows']), $code, 'lt-ex');
    $sections['read'] = $para($s['read']['p']) . learn_table($s['read']['cols'], $s['read']['rows'], $code);
    $sections['maps'] = $para($s['maps']['p']) . learn_table($s['maps']['cols'], $s['maps']['rows'], $code) . $para($s['maps']['after']);
    $sections['why'] = $para($s['why']['p']) . learn_table($s['why']['cols'], $s['why']['rows'], $code, 'lt-why');
    $li = '';
    foreach ($s['rules']['list'] as $r) {
        $li .= '<li>' . h($say($r)) . '</li>';
    }
    $sections['rules'] = '<ul class="lrules">' . $li . '</ul>';
    $sections['where'] = learn_table($s['where']['cols'], $s['where']['rows'], $code);

    // the numbers: database.json's "numbered" (every number isnady-data gives an ID) and the database's own counts
    $numbered = $rows = $arabic = 0;
    $byBook = [];
    $firsts = [];
    if (db()) {
        try {
            $info = is_file(DATABASE_JSON) ? json_decode((string) file_get_contents(DATABASE_JSON), true) : null;
            $numbered = (int) ($info['numbered'] ?? 0);
            // the hadith collections alone: the works beyond them (tafsir, fiqh, zuhd …) have no isnady ID (2026-12-21)
            $shelf = groups_join() . " WHERE COALESCE(g.kind, 'hadith') = 'hadith'";
            $rows = (int) (q1("SELECT count(*) AS n FROM hadiths h JOIN collections c ON c.id = h.collection_id $shelf")['n'] ?? 0);
            $noAr = q("SELECT c.key, count(*) AS n FROM hadiths h JOIN collections c ON c.id = h.collection_id $shelf
                       AND NOT EXISTS (SELECT 1 FROM texts t JOIN editions e ON e.id = t.edition_id
                                         WHERE t.hadith_id = h.id AND e.language = 'Arabic')
                       GROUP BY c.key ORDER BY n DESC");
            foreach ($noAr as $b) {
                $byBook[$b['key']] = (int) $b['n'];
            }
            $arabic = $rows - array_sum($byBook);
            $numbered = $numbered ?: (int) (q1("SELECT count(*) AS n FROM hadith_refs WHERE scheme = 'isnady'")['n'] ?? 0);
            foreach (q("SELECT c.key, (SELECT r.value FROM hadiths h JOIN hadith_refs r ON r.hadith_id = h.id AND r.scheme = 'isnady'
                                         WHERE h.collection_id = c.id AND r.value NOT LIKE '%.D%' AND r.value NOT LIKE '%.M.%'
                                           AND r.value NOT LIKE '%.0.%' ORDER BY h.number_sort LIMIT 1) AS first,
                               (SELECT count(*) FROM hadiths h JOIN hadith_refs r ON r.hadith_id = h.id AND r.scheme = 'isnady'
                                 WHERE h.collection_id = c.id) AS n FROM collections c") as $b) {
                $firsts[$b['key']] = [(string) $b['first'], (int) $b['n']];
            }
        } catch (Throwable $e) {
        }
    }
    $titleOf = function (string $key) use ($data, $code): string {
        foreach ($data['codes'] as $c) {
            if ($c['key'] === $key) {
                return $code === 'ar' ? $c['title_ar'] : $c['title'];
            }
        }
        return $key;
    };
    $c = $s['count'];
    if ($rows) {
        $parts = [];
        foreach ($byBook as $k => $n) {
            $parts[] = $titleOf($k) . ' ' . learn_n($n, $code);
        }
        $cnt = [[$c['arabic'], learn_n($arabic, $code)], [$c['trans'], learn_n($rows - $arabic, $code)]];
        if ($numbered > $rows) {
            $cnt[] = [$c['none'], learn_n($numbered - $rows, $code)];
        }
        $cnt[] = [$c['total'], learn_n(max($numbered, $rows), $code)];
        $sections['count'] = $para($c['p']) . learn_table($c['cols'], $cnt, $code, 'lt-count')
                           . ($parts ? '<p class="small">' . h($say($c['bybook'])) . ' ' . h(implode(' · ', $parts)) . '</p>' : '');
    }
    $tr = '';
    foreach (['sunni', 'shia', 'zaydi', 'ibadi'] as $trad) {
        if (!array_filter($data['codes'], fn ($b) => $b['tradition'] === $trad)) {
            continue;
        }
        $tr .= '<tr class="lt-group"><th colspan="5">' . h($say($s['codes'][$trad])) . '</th></tr>';
        foreach ($data['codes'] as $cc => $b) {
            if ($b['tradition'] !== $trad) {
                continue;
            }
            [$first, $n] = $firsts[$b['key']] ?? ['', 0];
            $tr .= '<tr><td><code>' . h($cc) . '</code></td><td><a href="' . h(url("book/{$b['key']}")) . '">'
                 . h($code === 'ar' ? $b['title_ar'] : $b['title']) . '</a></td><td>' . h($say($b['edition'])) . '</td>'
                 . '<td>' . ($first ? '<a href="' . h(url("h/$first")) . '"><code>' . h($first) . '</code></a>' : '') . '</td>'
                 . '<td class="num">' . ($n ? learn_n($n, $code) : '') . '</td></tr>';
        }
    }
    $head = '';
    foreach ((array) learn_say($s['codes']['cols'], $code) as $i => $col) {
        $head .= '<th' . ($i === 4 ? ' class="num"' : '') . '>' . h((string) $col) . '</th>';
    }
    $sections['codes'] = '<div class="tablewrap"><table class="ltable lt-codes"><thead><tr>' . $head . '</tr></thead><tbody>' . $tr . '</tbody></table></div>';

    $toc = '';
    $body = '';
    foreach ($sections as $k => $html) {
        $hd = $say($s[$k]['h']);
        $toc .= '<li><a href="#' . h($k) . '">' . h($hd) . '</a></li>';
        $body .= '<section class="lsec" id="' . h($k) . '"><h2>' . h($hd) . '</h2>' . $html . '</section>';
    }
    $title = $say($a['title']);
    $html = '<article class="learn lids"' . $dir . '><header class="card lhead"><p class="rb-kicker">' . h(t('nav_learn')) . '</p>'
          . '<h1>' . h($title) . '</h1><p class="lead">' . h($say($a['lead'])) . '</p>'
          . '<ol class="ltoc">' . $toc . '</ol>' . learn_topics('isnady-id') . '</header>' . $body
          . '<p class="lsrc"><b>' . h($say($a['label_sources'])) . '</b>: ' . h($say($a['sources'])) . '</p></article>';
    return [$title, $html, 'learn'];
}
