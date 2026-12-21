<?php
// isnady.net — /learn (0.0.31): "How isnady weighs a hadith", the Learn article of the desktop isnady with its
// figures — the same SVG files the desktop and isnady-rs draw (tools/build_learn_figures.py writes them and
// app/learn_weighing.json). No database: the numbers in the figures were counted once, on every book.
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

/** A figure, light and dark: the page shows the one of its theme (site.css .lfig). */
function learn_figure(string $id, string $code, string $title): string
{
    $out = '';
    foreach (['light', 'dark'] as $theme) {
        $file = __DIR__ . '/../assets/learn/' . $theme . '/' . $code . '/' . basename($id) . '.svg';
        if (is_file($file)) {
            $svg = (string) file_get_contents($file);
            $svg = preg_replace('/^<svg /', '<svg role="img" aria-label="' . h($title) . '" ', $svg, 1);
            $out .= '<div class="lf-' . $theme . '">' . $svg . '</div>';
        }
    }
    return '<figure class="lfig">' . $out . '<figcaption>' . h($title) . '</figcaption></figure>';
}

function page_learn(): array
{
    $data = json_decode((string) file_get_contents(__DIR__ . '/learn_weighing.json'), true);
    $a = $data['article'];
    $code = learn_lang();
    $dir = $code === 'ar' ? ' dir="rtl"' : '';
    $toc = '';
    $body = '';
    foreach ($a['sections'] as $i => $s) {
        $anchor = 's' . ($i + 1);
        $block = (string) ($s['block'] ?? '');
        if (str_starts_with($block, 'figure:')) {
            $anchor = substr($block, 7);
        }
        $head = (string) learn_say($s['heading'], $code);
        $toc .= '<li><a href="#' . h($anchor) . '">' . h($head) . '</a></li>';
        $body .= '<section class="lsec" id="' . h($anchor) . '"><h2>' . h($head) . '</h2>';
        foreach ((array) learn_say($s['text'], $code) as $p) {
            $body .= '<p>' . h($p) . '</p>';
        }
        if (str_starts_with($block, 'figure:')) {
            $id = substr($block, 7);
            $body .= learn_figure($id, $code, (string) learn_say($data['figures'][$id] ?? $id, $code));
        }
        $body .= '</section>';
    }
    $title = (string) learn_say($a['title'], $code);
    $html = '<article class="learn"' . $dir . '><header class="card lhead"><p class="rb-kicker">' . h(t('nav_learn')) . '</p>'
          . '<h1>' . h($title) . '</h1><p class="lead">' . h((string) learn_say($a['lead'], $code)) . '</p>'
          . '<ol class="ltoc">' . $toc . '</ol>' . learn_topics('weighing') . '</header>' . $body
          . '<p class="lsrc"><b>' . h((string) learn_say($data['labels']['sources'], $code)) . '</b>: '
          . h((string) learn_say($a['sources'], $code)) . '</p></article>';
    return [$title, $html, 'learn'];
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

/** A number as the reader's language writes it: 241.222 in Turkish, 241,222 otherwise. */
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
