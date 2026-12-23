<?php
// isnady.net 0.0.30 — a hadith's page in four panes, as the phone and the desktop have them (2026-12-18: "Web
// sitesinde … yıllar, senet, yollar … görünmesi lazım"): Text, Chain (the thread, who gave it to whom, how often the two
// meet), Years (the chain on the years of their deaths), Roads (the strength of its roads — isnady-strength-1, the same
// figures as the apps —, its isnad tree coloured, the roads and their weakest men, the decisive narrators, gharib /
// aziz / mashhur). No JavaScript: the tabs are radio buttons.
declare(strict_types=1);

const ST_COLOR = [3 => '--good', 2 => '--brand', 1 => '--fair', 0 => '--weak'];

/** How many chains have `student` taking straight from `teacher` (hadith_panes.pair_count). */
function pair_count(?int $student, ?int $teacher): int
{
    if (!$student || !$teacher) {
        return 0;
    }
    // counted once for the whole library in site.db (build_site_index.php, isnady.net 0.0.61): a page no longer counts
    // all of a narrator's chains for each pair of its thread
    if (site_table('pair_n')) {
        $r = q1('SELECT n FROM site.pair_n WHERE s = ? AND t = ?', [$student, $teacher]);
        return (int) ($r['n'] ?? 0);
    }
    $r = q1('SELECT COUNT(*) AS n FROM isnad_links l JOIN isnad_links o ON o.isnad_id = l.isnad_id
             AND o.position = l.position + 1 WHERE l.person_id = ? AND o.person_id = ?', [$student, $teacher]);
    return (int) ($r['n'] ?? 0);
}

function panes_html(int $hid, string $road, string $text_html, string $key): string
{
    $tabs = [['text', t('tab_text')], ['chain', t('chain')], ['years', t('tab_years')], ['roads', t('tab_roads')]];
    $out = '<div class="panes">';
    foreach ($tabs as $i => [$k, $label]) {
        $out .= '<input type="radio" name="pane" id="pane-' . $k . '" class="pane-r"' . ($i === 0 ? ' checked' : '') . '>';
    }
    $out .= '<nav class="pane-tabs" role="tablist">';
    foreach ($tabs as [$k, $label]) {
        $out .= '<label for="pane-' . $k . '" class="pane-tab t-' . $k . '">' . h($label) . '</label>';
    }
    $out .= '</nav>';
    $out .= '<section class="pane p-text">' . $text_html . same_elsewhere($hid) . '</section>';
    $out .= '<section class="pane p-chain">' . chain_pane($hid, $road) . '</section>';
    $out .= '<section class="pane p-years">' . years_pane($hid, $road) . '</section>';
    $out .= '<section class="pane p-roads">' . roads_pane($hid, $key) . '</section>';
    return $out . '</div>';
}

function same_elsewhere(int $hid): string
{
    $rows = st_same($hid);
    if (!$rows) {
        return '';
    }
    $li = '';
    foreach ($rows as $r) {
        $li .= '<li><a href="' . h(url("hadith/{$r['key']}/{$r['number']}")) . '"><span>' . h($r['name']) . '</span><b>'
             . h($r['number']) . '</b></a></li>';
    }
    return '<section class="same"><h2>' . h(t('same_elsewhere')) . ' <span class="muted">' . count($rows) . '</span></h2><ul class="same-list">' . $li . '</ul></section>';
}

/** The thread, the Prophet ﷺ at the top: each narrator, the word of each road, who gave it to whom, how often they meet. */
function chain_pane(int $hid, string $road): string
{
    $out = '';
    $isnads = q('SELECT id, ordinal, reaches_prophet FROM isnads WHERE hadith_id = ? ORDER BY ordinal', [$hid]);
    foreach ($isnads as $is) {
        $links = q('SELECT l.position, l.raw_name, l.transmission, l.person_id, p.name_ar, p.death_year_ah
                    FROM isnad_links l LEFT JOIN persons p ON p.id = l.person_id WHERE l.isnad_id = ? ORDER BY l.position DESC', [$is['id']]);
        if (!$links) {
            continue;
        }
        $badges = verdict_badges(array_values(array_unique(array_filter(array_column($links, 'person_id')))), $road);
        $items = '';
        if ($is['reaches_prophet']) {
            $items .= '<li class="walk-node end"><span class="dot"></span><div class="who">النبي ﷺ</div></li>';
        }
        $prev = null;                                  // the one above, who gave it
        foreach ($links as $l) {
            if ($prev !== null) {
                // the word the one above passed it on with (his link's term), who gave it to whom, how often they meet
                $word = TRANSMISSION[$prev['transmission'] ?? ''] ?? '';
                $giver = $prev['raw_name'];
                $pair = pair_count($l['person_id'] ? (int) $l['person_id'] : null, $prev['person_id'] ? (int) $prev['person_id'] : null);
                $items .= '<li class="walk-road"><span class="w" dir="rtl">' . h($word) . '</span>'
                        . '<span class="tell" dir="rtl">↓ ' . h($giver) . ' ← ' . h($l['raw_name']) . '</span>'
                        . ($pair ? '<span class="pair" title="' . h(t('met_in', ['n' => n($pair)])) . '">' . h(t('met_in', ['n' => n($pair)])) . '</span>' : '')
                        . '</li>';
            }
            $tone = 'none';
            $meta = [];
            if ($l['person_id']) {
                $tone = 'plain';
                if (isset($badges[$l['person_id']])) {
                    [$scheme, $rank] = $badges[$l['person_id']];
                    $tone = rank_class($scheme, $rank) ?: 'plain';
                    $meta[] = '<span class="rank ' . $tone . '">' . h(rank_label($scheme, $rank)) . '</span>';
                }
                if ($l['death_year_ah']) {
                    $meta[] = '<span>† ' . (int) $l['death_year_ah'] . ' ' . h(t('ah')) . '</span>';
                }
                $who = '<a class="who" dir="rtl" href="' . h(url('narrator/' . $l['person_id'])) . '">' . h($l['raw_name']) . '</a>';
                if ($l['name_ar'] && $l['name_ar'] !== $l['raw_name']) {
                    $meta[] = '<span class="full" dir="rtl">' . h(mb_strimwidth($l['name_ar'], 0, 110, '…')) . '</span>';
                }
            } else {
                $who = '<span class="who" dir="rtl">' . h($l['raw_name']) . '</span>';
                $meta[] = '<span class="tag dim">' . h(t('unidentified')) . '</span>';
            }
            $items .= '<li class="walk-node ' . $tone . '"><span class="dot"></span>' . $who
                    . ($meta ? '<div class="meta">' . implode('', $meta) . '</div>' : '') . '</li>';
            $prev = $l;
        }
        $out .= (count($isnads) > 1 ? '<h3>' . h(t('chain')) . ' ' . (int) $is['ordinal'] . '</h3>' : '') . '<ol class="walk">' . $items . '</ol>';
    }
    return $out ?: '<p class="lead">' . h(t('no_chain_read')) . '</p>';
}

/** Each chain on the years: the order of the chain from the start, the height the year he died, the years between. */
function years_pane(int $hid, string $road): string
{
    $out = '';
    $isnads = q('SELECT id, ordinal, reaches_prophet FROM isnads WHERE hadith_id = ? ORDER BY ordinal', [$hid]);
    foreach ($isnads as $is) {
        $links = q('SELECT l.raw_name, l.person_id, p.death_year_ah FROM isnad_links l LEFT JOIN persons p ON p.id = l.person_id
                    WHERE l.isnad_id = ? ORDER BY l.position DESC', [$is['id']]);
        if (!$links) {
            continue;
        }
        $badges = verdict_badges(array_values(array_unique(array_filter(array_column($links, 'person_id')))), $road);
        $pts = [];
        if ($is['reaches_prophet']) {
            $pts[] = ['name' => 'النبي ﷺ', 'year' => 11, 'prophet' => true, 'pid' => null, 'tone' => 'gold', 'guess' => false];
        }
        foreach ($links as $l) {
            $tone = 'none';
            if ($l['person_id'] && isset($badges[$l['person_id']])) {
                [$scheme, $rank] = $badges[$l['person_id']];
                $tone = rank_class($scheme, $rank) ?: 'plain';
            } elseif ($l['person_id']) {
                $tone = 'plain';
            }
            $pts[] = ['name' => $l['raw_name'], 'year' => $l['death_year_ah'] ? (int) $l['death_year_ah'] : null,
                      'prophet' => false, 'pid' => $l['person_id'], 'tone' => $tone, 'guess' => false];
        }
        $n = count($pts);
        for ($k = 0; $k < $n; $k++) {
            if ($pts[$k]['year'] !== null) {
                continue;
            }
            for ($a = $k - 1; $a >= 0 && $pts[$a]['year'] === null; $a--);
            for ($b = $k + 1; $b < $n && $pts[$b]['year'] === null; $b++);
            $ya = $a >= 0 ? $pts[$a]['year'] : 11;
            $yb = $b < $n ? $pts[$b]['year'] : $ya + 40;
            $pts[$k]['year'] = (int) round($ya + ($yb - $ya) * ($k - $a) / ($b - $a));
            $pts[$k]['guess'] = true;
        }
        $out .= (count($isnads) > 1 ? '<h3>' . h(t('chain')) . ' ' . (int) $is['ordinal'] . '</h3>' : '') . '<div class="years-wrap">' . years_svg($pts) . '</div>';
    }
    if ($out === '') {
        return '<p class="lead">' . h(t('no_chain_read')) . '</p>';
    }
    return $out . '<p class="muted small">' . h(t('years_hint')) . '</p>';
}

function years_svg(array $pts): string
{
    $step = 124; $top = 62; $span = 150;
    $w = 140 + max(1, count($pts) - 1) * $step;
    $hgt = $top + $span + 70;
    $ys = array_column($pts, 'year');
    $y0 = min($ys);
    $sp = max(1, max($ys) - $y0);
    $rtl = LANGS[lang()][2] === 'rtl';
    $xy = [];
    foreach ($pts as $k => $p) {
        $x = 70 + $k * $step;
        $xy[] = [$rtl ? $w - $x : $x, $top + ($p['year'] - $y0) / $sp * $span];
    }
    $d = '';
    foreach ($xy as $k => [$x, $y]) {
        $d .= ($k ? 'L' : 'M') . round($x, 1) . ',' . round($y, 1) . ' ';
    }
    $s = '<svg class="years" viewBox="0 0 ' . $w . ' ' . $hgt . '" width="' . $w . '" height="' . $hgt . '" role="img"><path class="yl" d="' . trim($d) . '"/>';
    for ($k = 1; $k < count($pts); $k++) {
        $gap = $pts[$k]['year'] - $pts[$k - 1]['year'];
        if ($gap > 0) {
            $s .= '<text class="yg" x="' . round(($xy[$k - 1][0] + $xy[$k][0]) / 2, 1) . '" y="' . round(($xy[$k - 1][1] + $xy[$k][1]) / 2 - 10, 1) . '">'
                . h(t('n_years', ['n' => $gap])) . '</text>';
        }
    }
    foreach ($pts as $k => $p) {
        [$x, $y] = $xy[$k];
        $r = $p['prophet'] ? 11 : 9;
        $words = implode(' ', array_slice(preg_split('/\s+/u', trim($p['name'])), 0, 4));
        $dot = '<circle class="yd ' . $p['tone'] . ($p['guess'] ? ' guess' : '') . '" cx="' . round($x, 1) . '" cy="' . round($y, 1) . '" r="' . $r . '"/>'
             . '<text class="yy" x="' . round($x, 1) . '" y="' . round($y - $r - 10, 1) . '">' . ($p['guess'] ? '~' : '') . h(t('year_ah', ['y' => $p['year']])) . '</text>'
             . '<text class="yn" x="' . round($x, 1) . '" y="' . round($y + $r + 22, 1) . '">' . h($words) . '</text>';
        $s .= $p['pid'] ? '<a href="' . h(url('narrator/' . $p['pid'])) . '">' . $dot . '</a>' : $dot;
    }
    return $s . '</svg>';
}

/** The strength of its roads, in full as on the desktop; its tree; the roads; the decisive men; the count of the roads. */
function roads_pane(int $hid, string $key): string
{
    $a = st_analyse($hid);
    $tq = st_turuq($hid);
    $out = '';
    if ($a['reaches']) {
        $p = $a['percent'];
        $lv = $p >= 90 ? 3 : ($p >= 75 ? 2 : ($p >= 50 ? 1 : 0));
        $byid = [];
        foreach ($a['nodes'] as $n) {
            $byid[$n['id']] = $n;
        }
        $label = fn($id) => $byid[$id]['label'] ?? '';
        $best = null;
        foreach ($a['roads'] as $r) {
            if (!$r['cut'] && ($best === null || $r['r'] > $best['r'])) {
                $best = $r;
            }
        }
        $out .= '<section class="st card lv' . $lv . '"><div class="st-top"><div><div class="st-k">' . h(t('st_title')) . '</div>'
              . '<div class="st-word">' . h(t('st_' . $a['word'])) . '</div></div><div class="st-p">' . h(t('pct', ['p' => $p])) . '</div></div>'
              . '<div class="st-scale"><i class="b0"></i><i class="b1"></i><i class="b2"></i><i class="b3"></i>'
              . '<span class="st-range" style="inset-inline-start:' . $a['low'] . '%;width:' . max(1, $a['high'] - $a['low']) . '%"></span>'
              . '<span class="st-mark" style="inset-inline-start:' . $p . '%"></span></div>'
              . '<div class="st-ticks"><span>0</span><span style="inset-inline-start:50%">50</span><span style="inset-inline-start:75%">75</span><span style="inset-inline-start:90%">90</span><span style="inset-inline-start:100%">100</span></div>'
              . '<p class="st-line">' . h(t('st_range', ['low' => $a['low'], 'high' => $a['high']])) . ($a['uncertain'] ? ' · ' . h(t('st_uncertain')) : '') . '</p>';
        if ($best && $best['weakest'] !== null) {
            $out .= '<p class="st-line">' . h(t('st_weakest')) . ' <b dir="rtl">' . h($label($best['weakest'])) . '</b></p>';
        }
        if ($a['unknown']) {
            $out .= '<p class="st-line">' . h(t('st_unknown', ['n' => $a['unknown']])) . '</p>';
        }
        if ($a['trunk'] && $a['ceiling'] < 100 && count($a['roads']) > 1) {
            $out .= '<p class="st-line">' . h(t('st_trunk', ['name' => $label(end($a['trunk'])), 'p' => $a['ceiling']])) . '</p>';
        }
        $out .= '<p class="st-note">' . h(t('st_model')) . '</p></section>';
        $out .= '<section class="card"><h2>' . h(t('isnad_tree')) . '</h2><div class="tree-wrap">' . tree_svg($a) . '</div>'
              . '<p class="legend"><i class="good"></i>' . h(t('st_strong')) . '<i class="brand"></i>' . h(t('st_good')) . '<i class="fair"></i>'
              . h(t('st_weak')) . '<i class="weak"></i>' . h(t('st_very_weak')) . '<i class="none"></i>' . h(t('st_no_verdict')) . '</p></section>';
        $rl = '';
        foreach ($a['roads'] as $r) {
            $rl .= '<li><a href="' . h(url("hadith/{$r['key']}/{$r['number']}")) . '">' . h($r['book']) . '</a><b>' . h(t('pct', ['p' => $r['percent']])) . '</b>'
                 . ($r['cut'] ? '<span class="muted">' . h(t('st_cut')) . '</span>'
                    : ($r['weakest'] !== null ? '<span class="muted">' . h(t('st_road_weakest')) . ' <span dir="rtl">' . h($label($r['weakest'])) . '</span> (' . h(t('pct', ['p' => $byid[$r['weakest']]['percent']])) . ')</span>' : ''))
                 . '</li>';
        }
        $out .= '<section class="card"><h2>' . h(t('st_roads')) . '</h2><ul class="roads-list">' . $rl . '</ul>';
        if ($a['decisive']) {
            $dl = '';
            foreach ($a['decisive'] as $d) {
                $dl .= '<li><span dir="rtl">' . h($label($d['knot'])) . '</span><span class="sw"><i style="inset-inline-start:' . $d['low'] . '%;width:' . max(1, $d['high'] - $d['low'])
                     . '%"></i></span><b>' . $d['low'] . '–' . $d['high'] . '%</b></li>';
            }
            $out .= '<h3>' . h(t('st_decisive')) . '</h3><p class="muted small">' . h(t('st_decisive_note')) . '</p><ul class="decisive">' . $dl . '</ul>';
        }
        $out .= '</section>';
    }
    if ($tq['kind']) {
        $out .= '<section class="card turuq ' . $tq['kind'] . '"><h2>' . h(t('tq_' . $tq['kind'])) . '</h2><p>' . h(t('tq_' . $tq['kind'] . '_t')) . '</p>'
              . '<div class="figs"><div><b>' . $tq['narrations'] . '</b><span>' . h(t('tq_narrations')) . '</span></div><div><b>' . $tq['chains'] . '</b><span>'
              . h(t('tq_chains')) . '</span></div>' . ($tq['alone'] ? '<div><b>' . $tq['alone']['place'] . '.</b><span>' . h(t('tq_alone')) . ' <span dir="rtl">'
              . h($tq['alone']['name']) . '</span></span></div>' : '') . '</div>'
              . '<p class="muted small">' . h(t('tq_places', ['c' => implode(', ', array_map(fn($p) => $p['place'] . ': ' . $p['count'], $tq['places']))])) . '</p></section>';
    }
    if ($out === '') {
        return '<p class="lead">' . h(t('st_none')) . '</p>';
    }
    if ($a['reaches']) {
        $out .= '<details class="card method"><summary>' . h(t('st_how')) . '</summary><p>' . h(t('st_method')) . '</p>' . rank_table() . '<p><a href="' . h(url('learn')) . '">' . h(t('learn_how')) . '</a></p></details>';
    }
    return $out;
}

function rank_table(): string
{
    $rows = '';
    foreach (ST_RANKS as $rank => [$r, $lo, $hi]) {
        $rows .= '<tr><td>' . $rank . '</td><td>' . h(rank_label('ibn-hajar-taqrib', $rank)) . '</td><td>' . st_pct($r) . '%</td><td>'
               . rtrim(rtrim(number_format($lo * 100, 1), '0'), '.') . '–' . st_pct($hi) . '%</td></tr>';
    }
    return '<table class="ranks"><thead><tr><th>#</th><th>' . h(t('st_rank')) . '</th><th>r</th><th>' . h(t('st_range_h')) . '</th></tr></thead><tbody>' . $rows . '</tbody></table>';
}

/** The isnad tree from the top, each narrator coloured by his reliability (strength_card.TreeView). */
function tree_svg(array $a): string
{
    $W = 170; $H = 84; $PAD = 20;
    $nodes = $a['nodes'];
    $kids = [];
    $byid = [];
    foreach ($nodes as $n) {
        $kids[$n['parent']][] = $n['id'];
        $byid[$n['id']] = $n;
    }
    $root = null;
    foreach ($nodes as $n) {
        if ($n['kind'] === 'prophet') {
            $root = $n['id'];
            break;
        }
    }
    $x = [];
    $leaf = 0;
    $place = function (int $n) use (&$place, &$x, &$leaf, $kids, $W, $PAD): array {
        if (empty($kids[$n])) {
            $x[$n] = $PAD + $leaf++ * $W + intdiv($W, 2);
            return [$x[$n], $x[$n]];
        }
        $first = $last = 0;
        foreach ($kids[$n] as $i => $c) {
            [$lo, $hi] = $place($c);
            if ($i === 0) {
                $first = $lo;
            }
            $last = $hi;
        }
        $x[$n] = intdiv($first + $last, 2);
        return [$first, $last];
    };
    $place($root);
    $d0 = $byid[$root]['depth'];
    $depth = max(array_column($nodes, 'depth')) - $d0 + 1;
    $w = 2 * $PAD + max(1, $leaf) * $W;
    $h = 2 * $PAD + $depth * $H;
    $s = '<svg class="tree" viewBox="0 0 ' . $w . ' ' . $h . '" width="' . $w . '" height="' . $h . '" role="img">';
    foreach ($nodes as $n) {
        if (!isset($byid[$n['parent']])) {
            continue;
        }
        $px = $x[$n['parent']];
        $y1 = $PAD + ($byid[$n['parent']]['depth'] - $d0) * $H + 46;
        $y2 = $PAD + ($n['depth'] - $d0) * $H;
        $s .= '<path class="tl" d="M' . $px . ' ' . $y1 . ' C' . $px . ' ' . intdiv($y1 + $y2, 2) . ' ' . $x[$n['id']] . ' ' . intdiv($y1 + $y2, 2) . ' ' . $x[$n['id']] . ' ' . $y2 . '" style="stroke-width:' . (1 + min($n['chains'], 6)) . '"/>';
    }
    foreach ($nodes as $n) {
        $cx = $x[$n['id']];
        $y = $PAD + ($n['depth'] - $d0) * $H;
        $cls = $n['kind'];
        if ($n['kind'] === 'narrator' || $n['kind'] === 'unread') {
            $cls .= ' l' . st_level($n['r']) . ($n['known'] ? '' : ' unknown');
        }
        if ($n['kind'] === 'book' && $n['cut']) {
            $cls .= ' cut';
        }
        $text = $n['label'];
        if ($n['kind'] !== 'book') {
            $words = array_slice(preg_split('/\s+/u', trim($n['label'])), 0, 4);
            while (count($words) > 1 && in_array(end($words), ['بن', 'بنت', 'ابن', 'أبو', 'أبي', 'أم'], true)) {
                array_pop($words);
            }
            $text = implode(' ', $words);
        }
        $body = '<rect class="tn ' . $cls . '" x="' . ($cx - intdiv($W - 14, 2)) . '" y="' . $y . '" width="' . ($W - 14) . '" height="46" rx="10"/>'
              . '<text class="tt ' . ($n['kind'] === 'book' ? 'bk' : 'nm') . '" x="' . $cx . '" y="' . ($y + 21) . '">' . h(mb_strimwidth($text, 0, 26, '…')) . '</text>';
        if ($n['kind'] === 'narrator' || $n['kind'] === 'unread') {
            $body .= '<text class="tp" x="' . $cx . '" y="' . ($y + 38) . '">' . $n['percent'] . '%' . ($n['known'] ? '' : ' · ' . h(t('st_no_verdict_s'))) . '</text>';
        } elseif ($n['kind'] === 'book' && $n['cut']) {
            $body .= '<text class="tp" x="' . $cx . '" y="' . ($y + 38) . '">' . h(t('st_cut_s')) . '</text>';
        }
        if ($n['kind'] === 'narrator' && $n['person']) {
            $body = '<a href="' . h(url('narrator/' . $n['person'])) . '">' . $body . '</a>';
        } elseif ($n['kind'] === 'book' && !empty($n['key'])) {
            $body = '<a href="' . h(url("hadith/{$n['key']}/{$n['number']}")) . '">' . $body . '</a>';
        }
        $s .= $body;
    }
    return $s . '</svg>';
}
