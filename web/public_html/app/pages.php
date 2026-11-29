<?php
// isnady.net — the pages. Each returns [title, html, active menu].
declare(strict_types=1);

function page_not_ready(): array
{
    return [t('not_ready'), '<section class="card"><h1>isnady</h1><p>' . h(t('not_ready')) . '</p></section>', ''];
}

function page_404(): array
{
    http_response_code(404);
    return [t('not_found'), '<section class="card"><h1>404</h1><p>' . h(t('not_found')) . '</p></section>', ''];
}

function meta_counts(): array
{
    if (!has_site_index()) {
        return [];
    }
    $out = [];
    foreach (q('SELECT key, value FROM site.meta') as $r) {
        $out[$r['key']] = $r['value'];
    }
    return $out;
}

function search_form(string $q = '', string $book = '', string $mode = 'hadith', bool $big = false): string
{
    $opts = '<option value="">' . h(t('all_books')) . '</option>';
    if (db()) {
        foreach (q("SELECT c.key, c.name, c.tradition FROM collections c
                    WHERE EXISTS (SELECT 1 FROM hadiths h WHERE h.collection_id = c.id) ORDER BY " . BOOK_ORDER) as $c) {
            $sel = $c['key'] === $book ? ' selected' : '';
            $opts .= '<option value="' . h($c['key']) . '"' . $sel . '>' . h($c['name']) . '</option>';
        }
    }
    $m1 = $mode === 'hadith' ? ' checked' : '';
    $m2 = $mode === 'narrator' ? ' checked' : '';
    $cls = $big ? 'search big' : 'search';
    return '<form class="' . $cls . '" action="/search" method="get">'
         . '<div class="row"><input type="search" name="q" value="' . h($q) . '" placeholder="' . h(t('search_hadith'))
         . '" autofocus dir="auto"><button type="submit">' . h(t('search')) . '</button></div>'
         . '<div class="row opts"><label><input type="radio" name="mode" value="hadith"' . $m1 . '> ' . h(t('hadith')) . '</label>'
         . '<label><input type="radio" name="mode" value="narrator"' . $m2 . '> ' . h(t('narrators')) . '</label>'
         . '<select name="book">' . $opts . '</select></div>'
         . '<p class="hint">' . h(t('search_hint')) . '</p></form>';
}

function page_home(): array
{
    $m = db() ? meta_counts() : [];
    $stats = '';
    foreach (['books' => t('books'), 'hadith' => t('hadiths'), 'texts' => t('texts'), 'narrators' => t('narrators')] as $k => $label) {
        if (isset($m[$k])) {
            $stats .= '<div class="stat"><b>' . n($m[$k]) . '</b><span>' . h($label) . '</span></div>';
        }
    }
    if (isset($m['links'], $m['identified']) && (int) $m['links'] > 0) {
        $pct = number_format(100 * (int) $m['identified'] / (int) $m['links'], 1, lang() === 'en' ? '.' : ',', '');
        $stats .= '<div class="stat"><b>%' . $pct . '</b><span>' . h(t('chains')) . ': ' . h(t('narrator')) . ' ✓</span></div>';
    }
    $features = '';
    foreach (['f_books' => '📚', 'f_chains' => '🔗', 'f_narrators' => '👤', 'f_two' => '⚖️'] as $k => $icon) {
        $features .= '<div class="feature"><span class="ico">' . $icon . '</span><p>' . h(t($k)) . '</p></div>';
    }
    $html = '<section class="hero">'
          . '<h1><span class="ar">إسنادي</span> isnady</h1>'
          . '<p class="tagline">' . h(t('tagline')) . '</p>'
          . search_form('', '', 'hadith', true)
          . ($stats ? '<div class="stats">' . $stats . '</div>' : '')
          . '</section>'
          . '<section class="card"><p class="lead">' . h(t('intro')) . '</p><div class="features">' . $features . '</div></section>'
          . install_block()
          . '<p class="note">' . h(t('site_note')) . '</p>';
    return ['', $html, 'home'];
}

function install_block(): string
{
    return '<section class="card"><h2>' . h(t('install')) . '</h2>'
         . '<div class="installs">'
         . '<div><h3>Python</h3><pre><code>pip install isnady</code></pre><p class="muted">isnady · iy</p></div>'
         . '<div><h3>Rust</h3><pre><code>cargo install isnady-gui</code></pre><p class="muted">isnady-rs · iy-rs</p></div>'
         . '<div><h3>npm</h3><pre><code>npm install isnady</code></pre><p class="muted">JavaScript</p></div>'
         . '</div>'
         . '<p>' . h(t('portable')) . ': <a href="https://github.com/bayramkotan/isnady/releases/latest">isnady</a> · '
         . '<a href="https://github.com/bayramkotan/isnady-rs/releases/latest">isnady-rs</a></p></section>';
}

function page_books(): array
{
    $rows = q("SELECT c.id, c.key, c.name, c.tradition, coalesce(b.hadith, 0) AS hadith
               FROM collections c " . (has_site_index() ? 'LEFT JOIN site.book_stats b ON b.collection_id = c.id' :
               'LEFT JOIN (SELECT collection_id, count(*) AS hadith FROM hadiths GROUP BY collection_id) b ON b.collection_id = c.id')
             . " ORDER BY " . BOOK_ORDER);
    $html = '<h1>' . h(t('books')) . '</h1>';
    foreach (['sunni', 'shia'] as $road) {
        $cards = '';
        foreach ($rows as $r) {
            if ($r['tradition'] !== $road || (int) $r['hadith'] === 0) {
                continue;
            }
            $cards .= '<a class="book ' . $road . '" href="' . h(url('book/' . $r['key'])) . '"><b>' . h($r['name']) . '</b>'
                    . '<span>' . n($r['hadith']) . ' ' . h(t('hadiths')) . '</span></a>';
        }
        if ($cards) {
            $html .= '<h2>' . h(t($road)) . '</h2><div class="books">' . $cards . '</div>';
        }
    }
    return [t('books'), $html, 'books'];
}

function book_row(string $key): ?array
{
    return q1('SELECT id, key, name, tradition FROM collections WHERE key = ?', [$key]);
}

/** The title of a section in the interface language when an edition gives it, else in English or Arabic. */
function section_titles(int $collection): array
{
    $want = ['tr' => 'Turkish', 'en' => 'English', 'ar' => 'Arabic'][lang()];
    $out = [];
    foreach (q("SELECT s.number, e.language, st.title FROM sections s JOIN section_titles st ON st.section_id = s.id
                JOIN editions e ON e.id = st.edition_id WHERE s.collection_id = ?", [$collection]) as $r) {
        $out[(int) $r['number']][$r['language']] = $r['title'];
    }
    $titles = [];
    foreach ($out as $num => $by) {
        $titles[$num] = [$by[$want] ?? $by['English'] ?? $by['Arabic'] ?? reset($by), $by['Arabic'] ?? null];
    }
    return $titles;
}

function page_book(string $key): array
{
    $b = book_row($key);
    if (!$b) {
        return page_404();
    }
    $titles = section_titles((int) $b['id']);
    $rows = q('SELECT section_number AS s, count(*) AS n, min(number_sort) AS first FROM hadiths WHERE collection_id = ?
               GROUP BY section_number ORDER BY first', [$b['id']]);
    $html = '<p class="crumbs"><a href="/books">' . h(t('books')) . '</a></p><h1>' . h($b['name']) . '</h1>';
    if (count($rows) <= 1) {
        return [$b['name'], $html . hadith_list((int) $b['id'], $key, null), 'books'];
    }
    $list = '';
    foreach ($rows as $r) {
        $num = $r['s'] === null ? 0 : (int) $r['s'];
        [$title, $ar] = $titles[$num] ?? [t('section') . ' ' . $num, null];
        $list .= '<a class="section" href="' . h(url("book/$key/$num")) . '"><span class="num">' . $num . '</span>'
               . '<span class="t">' . h($title) . ($ar && $ar !== $title ? '<span class="ar">' . h($ar) . '</span>' : '')
               . '</span><span class="cnt">' . n($r['n']) . '</span></a>';
    }
    return [$b['name'], $html . '<h2>' . h(t('sections')) . '</h2><div class="sections">' . $list . '</div>', 'books'];
}

function page_section(string $key, string $num): array
{
    $b = book_row($key);
    if (!$b || !ctype_digit($num)) {
        return page_404();
    }
    $titles = section_titles((int) $b['id']);
    [$title, $ar] = $titles[(int) $num] ?? [t('section') . ' ' . $num, null];
    $html = '<p class="crumbs"><a href="/books">' . h(t('books')) . '</a> › <a href="' . h(url("book/$key")) . '">'
          . h($b['name']) . '</a></p><h1>' . h($title) . '</h1>' . ($ar && $ar !== $title ? '<p class="ar big">' . h($ar) . '</p>' : '');
    return [$title, $html . hadith_list((int) $b['id'], $key, (int) $num), 'books'];
}

function hadith_list(int $collection, string $key, ?int $section): string
{
    $page = max(1, (int) ($_GET['page'] ?? 1));
    $where = 'h.collection_id = ?' . ($section === null ? '' : ($section === 0 ? ' AND h.section_number IS NULL' : ' AND h.section_number = ?'));
    $params = $section === null || $section === 0 ? [$collection] : [$collection, $section];
    $total = (int) q1("SELECT count(*) AS n FROM hadiths h WHERE $where", $params)['n'];
    $rows = q("SELECT h.id, h.number,
                      (SELECT t.text FROM texts t JOIN editions e ON e.id = t.edition_id WHERE t.hadith_id = h.id
                       ORDER BY e.language <> 'Arabic', e.id LIMIT 1) AS text
               FROM hadiths h WHERE $where ORDER BY h.number_sort, h.number LIMIT " . PAGE_SIZE . ' OFFSET ' . (($page - 1) * PAGE_SIZE), $params);
    $html = '<div class="hlist">';
    foreach ($rows as $r) {
        $text = (string) $r['text'];
        $short = mb_strlen($text) > 260 ? mb_substr($text, 0, 260) . ' …' : $text;
        $html .= '<a class="hitem" href="' . h(url("hadith/$key/{$r['number']}")) . '"><span class="num">' . h($r['number'])
               . '</span><span class="txt" dir="auto">' . h($short) . '</span></a>';
    }
    return $html . '</div>' . pager($page, $total);
}

function pager(int $page, int $total): string
{
    $pages = (int) ceil($total / PAGE_SIZE);
    if ($pages <= 1) {
        return '';
    }
    $q = $_GET;
    $out = '<nav class="pager">';
    if ($page > 1) {
        $q['page'] = $page - 1;
        $out .= '<a href="?' . h(http_build_query($q)) . '">‹ ' . h(t('prev')) . '</a>';
    }
    $out .= '<span>' . $page . ' / ' . $pages . '</span>';
    if ($page < $pages) {
        $q['page'] = $page + 1;
        $out .= '<a href="?' . h(http_build_query($q)) . '">' . h(t('more')) . ' ›</a>';
    }
    return $out . '</nav>';
}

/** The verdict that ranks a narrator on his book's road: Ibn Hajar's for the Sunni, the Shia critics' for the Shia. */
function verdict_badges(array $ids, string $road): array
{
    if (!$ids) {
        return [];
    }
    $scheme = $road === 'shia' ? 'shia' : 'ibn-hajar-taqrib';
    $in = implode(',', array_fill(0, count($ids), '?'));
    $out = [];
    foreach (q("SELECT person_id, rank, rank_scheme FROM verdicts WHERE person_id IN ($in) AND rank IS NOT NULL
                AND rank_scheme = ? ORDER BY id", array_merge($ids, [$scheme])) as $r) {
        $out[$r['person_id']] ??= [$r['rank_scheme'], (int) $r['rank']];
    }
    return $out;
}

function rank_class(string $scheme, int $rank): string
{
    if ($scheme === 'shia') {
        return ['', 'good', 'fair', 'fair', 'weak'][$rank] ?? '';
    }
    return $rank <= 3 ? 'good' : ($rank <= 6 ? 'fair' : 'weak');
}

function page_hadith(string $key, string $number): array
{
    $b = book_row($key);
    $hd = $b ? q1('SELECT id, number, number_sort, section_number FROM hadiths WHERE collection_id = ? AND number = ?', [$b['id'], $number]) : null;
    if (!$hd) {
        return page_404();
    }
    $want = ['tr' => 'Turkish', 'en' => 'English', 'ar' => 'Arabic'][lang()];
    $texts = q("SELECT t.text, e.language, e.direction, e.author FROM texts t JOIN editions e ON e.id = t.edition_id
                WHERE t.hadith_id = ? ORDER BY e.language <> 'Arabic', e.language <> ?, e.id", [$hd['id'], $want]);
    $titles = section_titles((int) $b['id']);
    $sec = $hd['section_number'] === null ? null : (int) $hd['section_number'];
    $crumb = '<p class="crumbs"><a href="/books">' . h(t('books')) . '</a> › <a href="' . h(url("book/$key")) . '">' . h($b['name']) . '</a>'
           . ($sec !== null && isset($titles[$sec]) ? ' › <a href="' . h(url("book/$key/$sec")) . '">' . h($titles[$sec][0]) . '</a>' : '') . '</p>';
    $html = $crumb . '<h1>' . h($b['name']) . ' · ' . h($hd['number']) . '</h1>';
    $shown = 0;
    $rest = '';
    foreach ($texts as $tx) {
        $dir = $tx['direction'] === 'rtl' || is_arabic($tx['text']) ? 'rtl' : 'ltr';
        $cls = $tx['language'] === 'Arabic' ? 'text ar' : 'text';
        $block = '<article class="' . $cls . '" dir="' . $dir . '"><div class="lang">' . h(language_name($tx['language']))
               . ($tx['author'] ? ' · ' . h($tx['author']) : '') . '</div><p>' . nl2br(h($tx['text'])) . '</p></article>';
        if ($shown < 2 && ($tx['language'] === 'Arabic' || $tx['language'] === $want)) {
            $html .= $block;
            $shown++;
        } else {
            $rest .= $block;
        }
    }
    if ($rest !== '') {
        $html .= '<details class="others"><summary>' . h(t('other_texts', ['n' => count($texts) - $shown])) . '</summary>' . $rest . '</details>';
    }
    $grades = q('SELECT grade, grader_name FROM grades WHERE hadith_id = ? ORDER BY id', [$hd['id']]);
    if ($grades) {
        $g = '';
        foreach ($grades as $r) {
            $g .= '<li><b>' . h($r['grade']) . '</b>' . ($r['grader_name'] ? ' — ' . h($r['grader_name']) : '') . '</li>';
        }
        $html .= '<section class="card"><h2>' . h(t('grades')) . '</h2><ul class="grades">' . $g . '</ul></section>';
    }
    $html .= chains_html((int) $hd['id'], $b['tradition']);
    $prev = q1('SELECT number FROM hadiths WHERE collection_id = ? AND (number_sort < ? OR (number_sort = ? AND number < ?))
                ORDER BY number_sort DESC, number DESC LIMIT 1', [$b['id'], $hd['number_sort'], $hd['number_sort'], $hd['number']]);
    $next = q1('SELECT number FROM hadiths WHERE collection_id = ? AND (number_sort > ? OR (number_sort = ? AND number > ?))
                ORDER BY number_sort, number LIMIT 1', [$b['id'], $hd['number_sort'], $hd['number_sort'], $hd['number']]);
    $html .= '<nav class="pager">' . ($prev ? '<a href="' . h(url("hadith/$key/{$prev['number']}")) . '">‹ ' . h(t('prev_hadith')) . '</a>' : '<span></span>')
           . ($next ? '<a href="' . h(url("hadith/$key/{$next['number']}")) . '">' . h(t('next_hadith')) . ' ›</a>' : '') . '</nav>';
    return [$b['name'] . ' ' . $hd['number'], $html, 'books'];
}

function chains_html(int $hadith, string $road): string
{
    $isnads = q('SELECT id, ordinal, reaches_prophet FROM isnads WHERE hadith_id = ? ORDER BY ordinal', [$hadith]);
    if (!$isnads) {
        return '';
    }
    $out = '<section class="card"><h2>' . h(count($isnads) > 1 ? t('chains') : t('chain')) . '</h2>';
    foreach ($isnads as $is) {
        $links = q('SELECT l.position, l.raw_name, l.transmission, l.person_id, p.name_ar, p.death_year_ah
                    FROM isnad_links l LEFT JOIN persons p ON p.id = l.person_id WHERE l.isnad_id = ? ORDER BY l.position', [$is['id']]);
        if (!$links) {
            continue;
        }
        $badges = verdict_badges(array_values(array_unique(array_filter(array_column($links, 'person_id')))), $road);
        $items = '';
        foreach ($links as $l) {
            $word = TRANSMISSION[$l['transmission']] ?? '';
            $road_mark = $l['transmission'] === 'rawaytuhu' ? ' <span class="tag">' . h(t('compiler_road')) . '</span>' : '';
            if ($l['person_id']) {
                $badge = '';
                if (isset($badges[$l['person_id']])) {
                    [$scheme, $rank] = $badges[$l['person_id']];
                    $badge = '<span class="rank ' . rank_class($scheme, $rank) . '">' . h(rank_label($scheme, $rank)) . '</span>';
                }
                $who = '<a href="' . h(url('narrator/' . $l['person_id'])) . '" class="who">' . h($l['raw_name']) . '</a>' . $badge
                     . ($l['name_ar'] && $l['name_ar'] !== $l['raw_name'] ? '<span class="full">' . h(mb_strimwidth($l['name_ar'], 0, 90, '…')) . '</span>' : '');
            } else {
                $who = '<span class="who none">' . h($l['raw_name']) . '</span><span class="tag dim">' . h(t('unidentified')) . '</span>';
            }
            $items .= '<li><span class="word">' . h($word) . '</span>' . $who . $road_mark . '</li>';
        }
        $end = $is['reaches_prophet'] ? '<li class="end"><span dir="' . LANGS[lang()][2] . '">' . h(t('reaches_prophet')) . '</span></li>' : '';
        $out .= (count($isnads) > 1 ? '<h3>' . h(t('chain')) . ' ' . (int) $is['ordinal'] . '</h3>' : '')
              . '<ol class="chain" dir="rtl">' . $items . $end . '</ol>';
    }
    return $out . '</section>';
}

function page_search(): array
{
    $qtext = trim((string) ($_GET['q'] ?? ''));
    $book = (string) ($_GET['book'] ?? '');
    $mode = ($_GET['mode'] ?? 'hadith') === 'narrator' ? 'narrator' : 'hadith';
    $html = '<h1>' . h(t('search')) . '</h1>' . search_form($qtext, $book, $mode);
    if ($qtext === '') {
        return [t('search'), $html, 'search'];
    }
    $html .= $mode === 'narrator' ? narrator_results($qtext) : hadith_results($qtext, $book);
    return [$qtext . ' — ' . t('search'), $html, 'search'];
}

function terms_of(string $qtext): array
{
    $terms = array_values(array_filter(preg_split('/\s+/u', normalize($qtext)), 'strlen'));
    return array_slice($terms, 0, 8);
}

function hadith_results(string $qtext, string $book): string
{
    $terms = terms_of($qtext);
    if (!$terms) {
        return '';
    }
    $page = max(1, (int) ($_GET['page'] ?? 1));
    $where = [];
    $params = [];
    $long = array_values(array_filter($terms, fn ($w) => mb_strlen($w) >= 3));
    if ($long) {
        // isnady's search index: FTS5 with trigrams over the normalised texts (core.search)
        $where[] = 'n.text_id IN (SELECT rowid FROM texts_fts WHERE texts_fts MATCH ?)';
        $params[] = implode(' AND ', array_map(fn ($w) => '"' . str_replace('"', '""', $w) . '"', $long));
    }
    foreach ($terms as $w) {
        if (mb_strlen($w) < 3) {
            $where[] = 'instr(n.norm, ?) > 0';
            $params[] = $w;
        }
    }
    if ($book !== '') {
        $where[] = 'c.key = ?';
        $params[] = $book;
    }
    $sql = 'FROM text_norm n JOIN texts t ON t.id = n.text_id JOIN hadiths h ON h.id = t.hadith_id
            JOIN collections c ON c.id = h.collection_id WHERE ' . implode(' AND ', $where);
    try {
        $total = (int) q1("SELECT count(DISTINCT t.hadith_id) AS n $sql", $params)['n'];
        $rows = q("SELECT t.hadith_id, min(t.id) AS tid, h.number, c.key, c.name $sql GROUP BY t.hadith_id
                   ORDER BY " . BOOK_ORDER . ', h.number_sort, h.number LIMIT ' . PAGE_SIZE . ' OFFSET ' . (($page - 1) * PAGE_SIZE), $params);
    } catch (PDOException $e) {
        return '<p class="note">' . h($e->getMessage()) . '</p>';
    }
    if (!$rows) {
        return '<p class="note">' . h(t('no_results')) . '</p>';
    }
    $texts = [];
    $ids = array_column($rows, 'tid');
    $in = implode(',', array_fill(0, count($ids), '?'));
    foreach (q("SELECT id, text FROM texts WHERE id IN ($in)", $ids) as $r) {
        $texts[$r['id']] = $r['text'];
    }
    $html = '<p class="count">' . n($total) . ' ' . h(t('results')) . '</p><div class="hlist">';
    foreach ($rows as $r) {
        $html .= '<a class="hitem" href="' . h(url("hadith/{$r['key']}/{$r['number']}")) . '"><span class="num">' . h($r['name'])
               . ' · ' . h($r['number']) . '</span><span class="txt" dir="auto">' . highlight($texts[$r['tid']] ?? '', $terms, 160) . '</span></a>';
    }
    return $html . '</div>' . pager($page, $total);
}

function narrator_results(string $qtext): string
{
    if (!has_site_index()) {
        return '<p class="note">' . h(t('not_ready')) . '</p>';
    }
    $norm = trim(preg_replace('/\s+/u', ' ', normalize($qtext)));
    $page = max(1, (int) ($_GET['page'] ?? 1));
    $like = '%' . str_replace(['%', '_'], ['\\%', '\\_'], $norm) . '%';
    $total = (int) q1("SELECT count(DISTINCT person_id) AS n FROM site.names WHERE norm LIKE ? ESCAPE '\\'", [$like])['n'];
    $rows = q("SELECT p.id, p.name_ar, p.death_year_ah, p.tradition, coalesce(s.links, 0) AS links, coalesce(s.hadith, 0) AS hadith
               FROM (SELECT DISTINCT person_id FROM site.names WHERE norm LIKE ? ESCAPE '\\') m JOIN persons p ON p.id = m.person_id
               LEFT JOIN site.person_stats s ON s.person_id = p.id
               ORDER BY coalesce(s.links, 0) DESC, p.id LIMIT " . PAGE_SIZE . ' OFFSET ' . (($page - 1) * PAGE_SIZE), [$like]);
    if (!$rows) {
        return '<p class="note">' . h(t('no_results')) . '</p>';
    }
    $html = '<p class="count">' . n($total) . ' ' . h(t('results')) . '</p><div class="plist">';
    foreach ($rows as $r) {
        $html .= '<a class="pitem ' . h($r['tradition']) . '" href="' . h(url('narrator/' . $r['id'])) . '"><span class="ar">'
               . h($r['name_ar']) . '</span><span class="meta">' . ($r['death_year_ah'] ? '† ' . (int) $r['death_year_ah'] . ' · ' : '')
               . h(t($r['tradition'] . '_short')) . ' · ' . n($r['hadith']) . ' ' . h(t('hadiths')) . '</span></a>';
    }
    return $html . '</div>' . pager($page, $total);
}

function page_narrator(string $id): array
{
    if (!ctype_digit($id)) {
        return page_404();
    }
    $p = q1('SELECT * FROM persons WHERE id = ?', [(int) $id]);
    if (!$p) {
        return page_404();
    }
    $pid = (int) $p['id'];
    $html = '<p class="crumbs"><a href="' . h(url('search', ['mode' => 'narrator'])) . '">' . h(t('narrators')) . '</a></p>'
          . '<h1 class="ar">' . h($p['name_ar']) . '</h1>';
    $facts = '';
    foreach (['kunya' => $p['kunya'], 'nisba' => $p['nisba'], 'died' => $p['death_year_ah'] ? $p['death_year_ah'] . ' AH' . ($p['death_year_note'] ? ' (' . $p['death_year_note'] . ')' : '') : null,
              'tabaqa' => $p['tabaqa'], 'tradition' => t($p['tradition'] . '_short')] as $k => $v) {
        if ($v !== null && $v !== '') {
            $facts .= '<div><dt>' . h(t($k)) . '</dt><dd>' . h($v) . '</dd></div>';
        }
    }
    $html .= '<dl class="facts">' . $facts . '</dl>';
    $verdicts = q('SELECT critic_name, work, phrase, rank_scheme, rank FROM verdicts WHERE person_id = ? ORDER BY id', [$pid]);
    if ($verdicts) {
        $v = '';
        foreach ($verdicts as $r) {
            $badge = $r['rank'] !== null ? '<span class="rank ' . rank_class((string) $r['rank_scheme'], (int) $r['rank']) . '">' . h(rank_label($r['rank_scheme'], $r['rank'])) . '</span>' : '';
            $v .= '<li><div class="who">' . h($r['critic_name']) . ($r['work'] ? ' · <i>' . h($r['work']) . '</i>' : '') . $badge . '</div>'
                . '<p class="ar" dir="rtl">' . h($r['phrase']) . '</p></li>';
        }
        $html .= '<section class="card"><h2>' . h(t('verdicts')) . '</h2><ul class="verdicts">' . $v . '</ul></section>';
    }
    $names = q('SELECT DISTINCT name FROM person_names WHERE person_id = ? AND name <> ? LIMIT 30', [$pid, (string) $p['name_ar']]);
    if ($names) {
        $html .= '<section class="card"><h2>' . h(t('names')) . '</h2><p class="ar names" dir="rtl">'
               . implode(' · ', array_map(fn ($r) => h($r['name']), $names)) . '</p></section>';
    }
    $stats = has_site_index() ? q1('SELECT links, hadith FROM site.person_stats WHERE person_id = ?', [$pid]) : null;
    if ($stats) {
        $html .= '<section class="card"><h2>' . h(t('in_chains')) . '</h2><p class="big">' . n($stats['links']) . ' '
               . h(t('times_in_chains', ['h' => n($stats['hadith'])])) . '</p>';
        $books = q('SELECT c.key, c.name, count(DISTINCT i.hadith_id) AS n FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
                    JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
                    WHERE l.person_id = ? GROUP BY c.id ORDER BY ' . BOOK_ORDER, [$pid]);
        if ($books) {
            $max = max(array_column($books, 'n'));
            $bars = '';
            foreach ($books as $r) {
                $w = max(2, (int) round(100 * $r['n'] / $max));
                $bars .= '<div class="barrow"><span class="l">' . h($r['name']) . '</span><span class="bar"><i style="width:' . $w . '%"></i></span><span class="v">' . n($r['n']) . '</span></div>';
            }
            $html .= '<h3>' . h(t('in_books')) . '</h3><div class="bars">' . $bars . '</div>';
        }
        $html .= '</section>' . neighbours($pid);
        $some = q('SELECT DISTINCT c.key, c.name, h.number FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
                   JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
                   WHERE l.person_id = ? ORDER BY ' . BOOK_ORDER . ', h.number_sort LIMIT 30', [$pid]);
        if ($some) {
            $links = implode(' ', array_map(fn ($r) => '<a class="chip" href="' . h(url("hadith/{$r['key']}/{$r['number']}")) . '">'
                                                    . h($r['name']) . ' ' . h($r['number']) . '</a>', $some));
            $html .= '<section class="card"><h2>' . h(t('some_hadith')) . '</h2><div class="chips">' . $links . '</div></section>';
        }
    }
    return [$p['name_ar'], $html, 'search'];
}

/** His teachers and students as the chains give them: the man after him and the man before him in a chain. */
function neighbours(int $pid): string
{
    $out = '<div class="two">';
    foreach (['teachers' => '+ 1', 'students' => '- 1'] as $label => $step) {
        $rows = q("SELECT o.person_id AS id, p.name_ar, count(*) AS n FROM isnad_links l
                   JOIN isnad_links o ON o.isnad_id = l.isnad_id AND o.position = l.position $step
                   JOIN persons p ON p.id = o.person_id WHERE l.person_id = ? AND o.person_id <> ?
                   GROUP BY o.person_id ORDER BY n DESC, o.person_id LIMIT 12", [$pid, $pid]);
        $list = '';
        foreach ($rows as $r) {
            $list .= '<li><a href="' . h(url('narrator/' . $r['id'])) . '" class="ar">' . h(mb_strimwidth((string) $r['name_ar'], 0, 70, '…'))
                   . '</a><span class="cnt">' . n($r['n']) . '</span></li>';
        }
        $out .= '<section class="card"><h2>' . h(t($label)) . '</h2>' . ($list ? '<ul class="nlist">' . $list . '</ul>' : '<p class="muted">—</p>') . '</section>';
    }
    return $out . '</div>';
}

function page_download(): array
{
    $d = database_info();
    $html = '<h1>' . h(t('download')) . '</h1>' . install_block()
          . '<section class="card"><h2>' . h(t('ready_db')) . '</h2><p>' . h(t('ready_db_text')) . '</p>';
    if ($d) {
        $mb = number_format(($d['size'] ?? 0) / 1048576, 0, ',', '.');
        $html .= '<dl class="facts"><div><dt>' . h(t('date')) . '</dt><dd>' . h($d['date'] ?? '') . '</dd></div>'
               . '<div><dt>' . h(t('size')) . '</dt><dd>' . $mb . ' MB</dd></div>'
               . '<div><dt>' . h(t('books')) . '</dt><dd>' . n($d['books'] ?? 0) . '</dd></div>'
               . '<div><dt>' . h(t('hadiths')) . '</dt><dd>' . n($d['hadith'] ?? 0) . '</dd></div>'
               . '<div><dt>' . h(t('narrators')) . '</dt><dd>' . n($d['narrators'] ?? 0) . '</dd></div></dl>'
               . '<p><a class="button" href="' . h($d['url'] ?? 'https://github.com/bayramkotan/isnady-data/releases') . '">⬇ ' . h($d['file'] ?? t('download')) . '</a></p>'
               . '<p class="muted mono">sha256 ' . h($d['sha256'] ?? '') . '</p>';
    } else {
        $html .= '<p><a class="button" href="https://github.com/bayramkotan/isnady-data/releases">⬇ isnady-data Releases</a></p>';
    }
    $html .= '<p>' . h(t('or_in_app')) . ':</p><pre><code>iy database download</code></pre></section>'
           . '<section class="card"><h2>' . h(t('source_code')) . '</h2><ul class="links">'
           . '<li><a href="https://github.com/bayramkotan/isnady">github.com/bayramkotan/isnady</a> — Python</li>'
           . '<li><a href="https://github.com/bayramkotan/isnady-rs">github.com/bayramkotan/isnady-rs</a> — Rust</li>'
           . '<li><a href="https://github.com/bayramkotan/isnady-data">github.com/bayramkotan/isnady-data</a> — data</li></ul></section>';
    return [t('download'), $html, 'download'];
}
