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
        // the hadith collections road by road, then the works beyond them shelf by shelf, each shelf choosable whole
        $groups = [];
        foreach (q("SELECT c.key, c.name, c.tradition, coalesce(g.kind, 'hadith') AS kind, coalesce(g.road, c.tradition) AS road
                    FROM collections c" . groups_join() . "
                    WHERE EXISTS (SELECT 1 FROM hadiths h WHERE h.collection_id = c.id) ORDER BY " . BOOK_ORDER) as $c) {
            $groups[$c['kind'] === 'hadith' ? 'road:' . $c['road'] : 'shelf:' . $c['kind']][] = $c;
        }
        $order = array_merge(array_map(fn ($r) => "road:$r", ROADS), ['road:other'], array_map(fn ($k) => "shelf:$k", SHELVES));
        foreach ($order as $gid) {
            if (empty($groups[$gid])) {
                continue;
            }
            [$what, $name] = explode(':', $gid, 2);
            $label = $what === 'road' ? t($name) : t('k_' . $name);
            $opts .= '<optgroup label="' . h($label) . '">';
            if ($what === 'shelf') {
                $opts .= '<option value="' . h($gid) . '"' . ($gid === $book ? ' selected' : '') . '>' . h(t('whole_shelf', ['shelf' => $label])) . '</option>';
            }
            foreach ($groups[$gid] as $c) {
                $sel = $c['key'] === $book ? ' selected' : '';
                $opts .= '<option value="' . h($c['key']) . '"' . $sel . '>' . h($c['name']) . '</option>';
            }
            $opts .= '</optgroup>';
        }
    }
    $words = (string) ($_GET['words'] ?? '');
    $wopts = '';
    foreach (['' => 'w_all', 'hadith' => 'w_hadith', 'athar' => 'w_athar'] as $v => $k) {
        $wopts .= '<option value="' . h($v) . '"' . ($v === $words ? ' selected' : '') . '>' . h(t($k)) . '</option>';
    }
    $m1 = $mode === 'hadith' ? ' checked' : '';
    $m2 = $mode === 'narrator' ? ' checked' : '';
    $cls = $big ? 'search big' : 'search';
    $icon = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    return '<form class="' . $cls . '" action="/search" method="get" role="search">'
         . '<div class="field">' . $icon . '<input type="search" name="q" value="' . h($q) . '" placeholder="' . h(t('search_hadith'))
         . '" aria-label="' . h(t('search')) . '"' . ($big ? '' : ' autofocus') . ' dir="auto"><button type="submit">' . h(t('search')) . '</button></div>'
         . '<div class="opts"><span class="seg"><label><input type="radio" name="mode" value="hadith"' . $m1 . '><span>' . h(t('hadith')) . '</span></label>'
         . '<label><input type="radio" name="mode" value="narrator"' . $m2 . '><span>' . h(t('narrators')) . '</span></label></span>'
         . '<select name="book" aria-label="' . h(t('books')) . '">' . $opts . '</select>'
         . (has_groups() ? '<select name="words" aria-label="' . h(t('w_label')) . '" title="' . h(t('w_hint')) . '">' . $wopts . '</select>' : '')
         . '</div>'
         . '<p class="hint">' . h(t('search_hint')) . '</p></form>';
}

/** Bukhari 1 — or the first hadith with a chain — for the home page: one chain, link by link. */
function sample_chain(): string
{
    $hd = q1("SELECT h.id, h.number, c.key, c.name, c.tradition FROM hadiths h JOIN collections c ON c.id = h.collection_id
              WHERE c.key = 'bukhari' AND h.number = '1'")
        ?: q1('SELECT h.id, h.number, c.key, c.name, c.tradition FROM isnads i JOIN hadiths h ON h.id = i.hadith_id
               JOIN collections c ON c.id = h.collection_id ORDER BY i.id LIMIT 1');
    if (!$hd) {
        return '';
    }
    $is = q1('SELECT id, reaches_prophet FROM isnads WHERE hadith_id = ? ORDER BY ordinal LIMIT 1', [$hd['id']]);
    if (!$is) {
        return '';
    }
    $thread = thread_html((int) $is['id'], (bool) $is['reaches_prophet'], $hd['tradition'], false);
    if ($thread === '') {
        return '';
    }
    $href = h(url("hadith/{$hd['key']}/{$hd['number']}"));
    return '<aside class="specimen" aria-label="' . h(t('sample_chain')) . '">'
         . '<header><span>' . h(t('sample_chain')) . '</span><a href="' . $href . '">' . h($hd['name']) . ' ' . h($hd['number']) . '</a></header>'
         . $thread
         . '<footer><a class="go" href="' . $href . '">' . h(t('read_hadith')) . '</a></footer></aside>';
}

/** The site's own glyphs: drawn in the app icon's manner — a gilt eight-pointed star on deep green, a sign inside. */
const GLYPHS = [
    'share' => '<circle cx="30.5" cy="16" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="24" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="30.5" cy="32" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m20.4 22.3 7.2-4.6M20.4 25.7l7.2 4.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    'chain' => '<circle cx="24" cy="15" r="2.6" fill="currentColor"/><circle cx="24" cy="24" r="2.6" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="24" cy="33" r="2.6" fill="currentColor"/><path d="M24 17.6v3.8M24 26.6v3.8" stroke="currentColor" stroke-width="1.8"/>',
    'narrator' => '<circle cx="24" cy="20" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M16.5 32c1-4.4 4-6.8 7.5-6.8s6.5 2.4 7.5 6.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    'books' => '<path d="M16 15h5v18h-5zM22.5 15h5v18h-5zM29.4 15.6l4.2 1.1-4.6 16.6-4.2-1.1" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    'search' => '<circle cx="22.5" cy="22.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="m27.4 27.4 5.1 5.1" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>',
    'offline' => '<rect x="18" y="13" width="12" height="22" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m21 24 2.2 2.2L27.4 22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'private' => '<path d="M24 13.5 31.5 16v6.6c0 5-3.2 8.6-7.5 10.4-4.3-1.8-7.5-5.4-7.5-10.4V16z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    'untouched' => '<path d="M17 14.5h10l4 4V33.5H17z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M20.5 22h7M20.5 26h7M20.5 30h4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
    'open' => '<path d="M17 29.5c-2.6 0-4.5-1.9-4.5-4.4 0-2.3 1.7-4.1 3.9-4.4.6-3.3 3.4-5.7 6.7-5.7 2.8 0 5.2 1.7 6.2 4.2 3.1.1 5.6 2.6 5.6 5.6s-2.5 4.7-5.6 4.7" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M24 23v11m-3.2-3.2L24 34l3.2-3.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    'stats' => '<path d="M15 33h18M18 30v-6M23 30V16M28 30v-9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    'compare' => '<rect x="14" y="15" width="8.5" height="18" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.7"/><rect x="25.5" y="15" width="8.5" height="18" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M22.5 24h3" stroke="currentColor" stroke-width="1.7"/>',
    'tree' => '<circle cx="24" cy="14.5" r="2.4" fill="currentColor"/><circle cx="17" cy="33" r="2.4" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="24" cy="33" r="2.4" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="31" cy="33" r="2.4" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M24 17v6M17 30.6V26h14v4.6M24 23v7.6" fill="none" stroke="currentColor" stroke-width="1.6"/>',
    'lineage' => '<circle cx="24" cy="14.5" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="18" cy="24" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="30" cy="24" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="18" cy="33.5" r="2.6" fill="currentColor"/><path d="M22.6 16.7 19.4 21.8M25.4 16.7l3.2 5.1M18 26.6v4.3" stroke="currentColor" stroke-width="1.7"/>',
    'scroll' => '<path d="M16.5 15.5h13a2.5 2.5 0 0 1 2.5 2.5v12.5a3 3 0 0 1-3 3H19a2.5 2.5 0 0 1-2.5-2.5zM16.5 15.5a2.5 2.5 0 0 0-2.5 2.5v2h2.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M20.5 21h7.5M20.5 25h7.5M20.5 29h5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
    'terminal' => '<rect x="13.5" y="15" width="21" height="18" rx="2.4" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="m18 21 3.6 3-3.6 3M23.5 28h6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
];

/** A glyph as a tile: the star of the app icon behind, faint, the sign in gold. */
function glyph(string $name, int $size = 48): string
{
    $star = '<path d="M24 3.5 30 9.5h8.5V18L44.5 24 38.5 30v8.5H30L24 44.5 18 38.5H9.5V30L3.5 24 9.5 18V9.5H18z" fill="none" stroke="currentColor" stroke-width="1" opacity=".35"/>';
    return '<span class="glyph" aria-hidden="true"><svg viewBox="0 0 48 48" width="' . $size . '" height="' . $size . '">'
         . $star . (GLYPHS[$name] ?? '') . '</svg></span>';
}

/** The language of the books' translations that each interface language asks for first. */
const WANT_LANGUAGE = ['tr' => 'Turkish', 'en' => 'English', 'ar' => 'Arabic', 'fr' => 'French', 'de' => 'German',
    'es' => 'Spanish', 'id' => 'Indonesian', 'ms' => 'Malay', 'ru' => 'Russian', 'kk' => 'Kazakh', 'tt' => 'Tatar',
    'az' => 'Azerbaijani', 'uz' => 'Uzbek', 'bs' => 'Bosnian', 'sq' => 'Albanian', 'fa' => 'Persian', 'ur' => 'Urdu',
    'bn' => 'Bengali', 'ta' => 'Tamil'];

/** One phone screenshot in a phone's frame; the screens are the app's own, in the reader's language. */
function phone(string $page, string $scheme = 'light', string $cls = '', ?string $lang = null, bool $lazy = true): string
{
    $lang = $lang ?? lang();
    if (!in_array($lang, ['tr', 'en', 'ar'], true)) {
        $lang = LANGS[$lang][2] === 'rtl' ? 'ar' : 'en';     // the screens are shot in three of the nineteen
    }
    $src = "/assets/shots/m-$lang-$scheme-$page.webp?v=" . SITE_VERSION;
    $alt = 'isnady — ' . t('sc_' . $page);
    return '<span class="phone ' . h($cls) . '"><img src="' . h($src) . '" alt="' . h($alt) . '" width="390" height="844"'
         . ($lazy ? ' loading="lazy"' : ' fetchpriority="high"') . ' decoding="async"></span>';
}

/** A desktop screenshot in a window's frame (the Turkish window for Turkish readers, else the English one). */
function window_shot(string $page, string $caption = '', bool $lazy = true): string
{
    $lang = lang() === 'tr' ? 'tr' : 'en';
    $src = "/assets/shots/d-$lang-py-$page.webp?v=" . SITE_VERSION;
    return '<figure class="window"><span class="win-bar" aria-hidden="true"><b>isnady</b></span>'
         . '<img src="' . h($src) . '" alt="' . h($caption ?: 'isnady') . '" width="1440" height="900"' . ($lazy ? ' loading="lazy"' : '') . ' decoding="async">'
         . ($caption !== '' ? '<figcaption>' . h($caption) . '</figcaption>' : '') . '</figure>';
}

/** A card made with isnady's share sheet (isnady-mobile 0.4.1): the picture itself, as WhatsApp or Instagram shows it. */
function share_card(int $n, string $cls = '', bool $story = false): string
{
    $lang = in_array(lang(), ['tr', 'en', 'ar'], true) ? lang() : (LANGS[lang()][2] === 'rtl' ? 'ar' : 'en');
    [$w, $hgt] = $story ? [540, 960] : [640, 640];
    return '<img class="card-img ' . h($cls) . '" src="/assets/shots/c-' . $lang . '-' . $n . '.webp?v=' . SITE_VERSION . '" alt="' . h(t('sh_cards')) . '" width="' . $w
         . '" height="' . $hgt . '" loading="lazy" decoding="async">';
}

/** The two stores: Google Play a link to isnady's page there (0.0.77, in Google Play since 2026-12-31), the App Store
 * still "coming soon"; under them Kotan Tech's developer page in Google Play. Our own buttons, not the stores' badges. */
function store_buttons(): string
{
    $phone = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.5 18.5h3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>';
    $tablet = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M7 3.5h10l3 3v14H4v-17z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="m10 9.5 5 3-5 3z" fill="currentColor"/></svg>';
    $one = fn (string $icon, string $where, string $store) => '<span class="store" role="img" aria-label="' . h($store . ' — ' . t('soon')) . '">' . $icon
         . '<span><small>' . h(t('soon')) . '</small><b>' . h($store) . '</b></span></span>';
    $play = '<a class="store live" href="' . h(PLAY_URL) . '" target="_blank" rel="noopener" aria-label="' . h(t('play_get') . ' Google Play') . '">' . $tablet
          . '<span><small>' . h(t('play_get')) . '</small><b>Google Play</b></span></a>';
    return '<div class="stores">' . $play . $one($phone, 'on_appstore', 'App Store') . '</div>'
         . '<p class="store-dev"><a href="' . h(PLAY_DEV_URL) . '" target="_blank" rel="noopener">' . h(t('dev_play')) . '</a></p>';
}

function page_home(): array
{
    $m = db() ? meta_counts() : [];
    $figs = '';
    // the hadith first and large: the hadith, the hadith books, the narrators (0.0.47; Bayram, 2026-12-22: "önceliğimiz
    // hadis ve hadis kitapları … bunları büyük göstereceğiz. Ama diğer kaynakları küçükte olsa göstermemiz lazım")
    foreach (['hadith' => 'fig_hadith', 'books' => 'fig_hbooks', 'narrators' => 'fig_narrators'] as $k => $label) {
        if (isset($m[$k])) {
            $figs .= '<div><dd>' . n($m[$k]) . '</dd><dt>' . h(t($label)) . '</dt></div>';
        }
    }
    $figs .= '<div><dd>' . count(LANGS) . '</dd><dt>' . h(t('fig_langs')) . '</dt></div>';
    // the works beyond the hadith collections (isnady 2026-12-21) small, under them, with what they are and the totals
    $more = '';
    $works = (int) ($m['works'] ?? 0);
    if ($works > 0 && isset($m['books'], $m['hadith'])) {
        $reports = (int) ($m['work_reports'] ?? 0);
        $more = '<p class="figmore">' . h(t('fig_more', ['works' => n($works), 'reports' => n($reports),
                 'books' => n((int) $m['books'] + $works), 'texts' => n((int) $m['hadith'] + $reports)])) . '</p>';
    }
    $books = isset($m['books']) ? n($m['books']) : '166';

    $feature = function (string $glyph, string $title, string $text, string $shot, array $points = [], bool $flip = false): string {
        $li = '';
        foreach ($points as $p) {
            $li .= '<li>' . h(t($p)) . '</li>';
        }
        return '<section class="feature' . ($flip ? ' flip' : '') . '"><div class="wrap feature-in">'
             . '<div class="feature-copy">' . glyph($glyph, 56) . '<h2>' . h($title) . '</h2><p>' . h($text) . '</p>'
             . ($li ? '<ul class="ticks">' . $li . '</ul>' : '') . '</div>'
             . '<div class="feature-shot">' . $shot . '</div></div></section>';
    };

    // the gallery: every screen, light and dark
    $strip = function (string $scheme, array $pages): string {
        $out = '';
        foreach ($pages as $p) {
            $out .= '<figure>' . phone($p, $scheme, 'sm') . '<figcaption>' . h(t('sc_' . $p)) . '</figcaption></figure>';
        }
        return $out;
    };
    $light = ['home', 'results', 'hadith', 'chain', 'sheet', 'narrator', 'share', 'sharechain', 'books', 'book', 'data', 'stats',
              'explore', 'sira', 'companions', 'sources', 'learn', 'weighing', 'gharib', 'trees', 'settings'];
    $dark = ['home', 'hadith', 'chain', 'walk', 'roads', 'narrator', 'share', 'books', 'book', 'data', 'stats',
              'explore', 'sira', 'companions', 'sources', 'learn', 'weighing', 'gharib', 'trees', 'settings'];

    // sharing (isnady-mobile 0.4.1): the sheet on the phone, two cards fanned behind it, and a wall of cards under it
    $ticks = '';
    foreach (['sh_b0', 'sh_b1', 'sh_b2', 'sh_b3'] as $k) {
        $ticks .= '<li>' . h(t($k)) . '</li>';
    }
    $wall = '';
    foreach ([[1, false], [6, true], [3, false], [4, false], [5, false], [7, false]] as [$k, $story]) {
        $wall .= '<figure class="' . ($story ? 'tall' : '') . '">' . share_card($k, '', $story) . '</figure>';
    }
    $share = '<section class="share-sec" id="share"><div class="wrap feature-in">'
           . '<div class="feature-copy">' . glyph('share', 56) . '<h2>' . h(t('sh_title')) . '</h2><p>' . h(t('sh_text')) . '</p>'
           . '<ul class="ticks">' . $ticks . '</ul></div>'
           . '<div class="share-stage">' . share_card(2, 'fan l', true) . share_card(1, 'fan r') . phone('share') . '</div></div>'
           . '<div class="wrap"><h3 class="wall-title">' . h(t('sh_cards')) . '</h3></div><div class="card-wall">' . $wall . '</div></section>';

    $promise = '';
    foreach (['offline' => 'p_offline', 'private' => 'p_private', 'untouched' => 'p_books', 'open' => 'p_open'] as $g => $k) {
        $promise .= '<li>' . glyph($g, 40) . '<div><h3>' . h(t($k)) . '</h3><p>' . h(t($k . '_t')) . '</p></div></li>';
    }
    $faq = '';
    foreach (range(1, 6) as $i) {
        $faq .= '<details><summary>' . h(t("q$i")) . '</summary><p>' . h(t("a$i")) . '</p></details>';
    }
    $langs_row = '';
    $three = ['tr' => 'Türkçe', 'en' => 'English', 'ar' => 'العربية'];
    if (!isset($three[lang()])) {
        $shown = LANGS[lang()][2] === 'rtl' ? 'ar' : 'en';  // the reader's own language first, on that screen
        unset($three[$shown]);
        $three = [lang() => LANGS[lang()][0]] + $three;
    }
    foreach ($three as $code => $name) {
        $langs_row .= '<figure>' . phone('home', 'light', 'sm', $code) . '<figcaption lang="' . $code . '">' . h($name) . '</figcaption></figure>';
    }

    $html = '<section class="hero"><div class="wrap hero-in">'
          . '<div class="hero-copy">'
          . '<p class="mark" lang="ar" dir="rtl" aria-hidden="true">إسنادي</p>'
          . '<h1>' . h(t('hero_title')) . '</h1>'
          . '<p class="hero-text">' . h(t('hero_text')) . '</p>'
          . store_buttons()
          . '<p class="hero-free"><a href="#support">' . h(t('free_line')) . '</a></p>'
          . '<p class="hero-legal"><a href="/privacy">' . h(t('privacy')) . '</a><a href="/terms">' . h(t('terms_of_service')) . '</a></p>'
          . '<p class="hero-desk"><a href="/desktop">' . h(t('desktop_now')) . '</a></p>'
          . '</div>'
          . '<div class="hero-phones" aria-hidden="false">'
          . phone('narrator', 'light', 'back l', null, false) . phone('home', 'light', 'front', null, false) . phone('chain', 'dark', 'back r', null, false)
          . '</div></div></section>'
          . '<section class="figband"><div class="wrap"><dl class="figures">' . $figs . '</dl>' . $more . '</div></section>'
          . roads_band()
          . $feature('chain', t('f1_title'), t('f1_text'), phone('chain'), ['f1_b1', 'f1_b2', 'f1_b3'])
          . $feature('narrator', t('f2_title'), t('f2_text'), phone('sheet'), [], true)
          . $feature('books', t('f3_title', ['n' => $books]), t('f3_text'), phone('books'))
          . $feature('search', t('f4_title'), t('f4_text'), phone('results'), [], true)
          . '<section class="screens" id="screens"><div class="wrap">'
          . '<div class="sec-head"><div><h2>' . h(t('screens_title')) . '</h2><p>' . h(t('screens_text')) . '</p></div>'
          . '<div class="seg-tabs" role="tablist"><button type="button" role="tab" aria-selected="true" data-show="light">' . h(t('theme_light'))
          . '</button><button type="button" role="tab" aria-selected="false" data-show="dark">' . h(t('theme_dark')) . '</button></div></div></div>'
          . '<div class="strip" data-scheme="light">' . $strip('light', $light) . '</div>'
          . '<div class="strip" data-scheme="dark" hidden>' . $strip('dark', $dark) . '</div>'
          . '</section>'
          . '<section class="langs-sec"><div class="wrap langs-in"><div class="langs-copy"><h2>' . h(t('langs_title')) . '</h2><p>' . h(t('langs_text')) . '</p></div>'
          . '<div class="langs-phones">' . $langs_row . '</div></div></section>'
          . '<section class="promises"><div class="wrap"><ul>' . $promise . '</ul></div></section>'
          . '<section class="desk-teaser"><div class="wrap desk-in"><div class="desk-copy"><h2>' . h(t('dt_title')) . '</h2><p>' . h(t('dt_text')) . '</p><p>' . oss_badge() . '</p>' . pkg_box()
          . '<p><a class="btn" href="/desktop">' . h(t('dt_go')) . '</a></p></div>' . window_shot('stats') . '</div></section>'
          . $share
          . '<section class="store-sec" id="store"><div class="wrap store-in"><img src="/assets/icon-192.png" alt="" width="96" height="96" class="app-icon" loading="lazy">'
          . '<h2>' . h(t('store_title_live')) . '</h2><p>' . h(t('store_text_live')) . '</p>' . store_buttons() . '</div></section>'
          . support_band()
          . '<section class="faq" id="faq"><div class="wrap faq-in"><h2>' . h(t('faq_title')) . '</h2><div class="qa">' . $faq . '</div></div></section>';
    return ['', $html, 'home'];
}

/** The support band of the home page (0.0.82): a heart, the words of the app's support page and the button to the app
 * on Google Play, where the support is made; the App Store to come. */
function support_band(): string
{
    $tiers = '';
    foreach ([['✦', 'الدالّ على الخير'], ['✦✦', 'خدمةً للعلم'], ['✦✦✦', 'وفاءً للسنّة']] as [$gem, $ar]) {
        $tiers .= '<li><span class="sg">' . $gem . '</span><span lang="ar" dir="rtl">' . $ar . '</span></li>';
    }
    return '<section class="support-band" id="support"><div class="wrap"><div class="support-in">'
        . '<div class="sup-heart" aria-hidden="true"><svg viewBox="0 0 24 24" width="30" height="30"><path fill="currentColor" d="M12 20.5s-7.5-4.4-7.5-10.2A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.5 2.7c0 5.8-7.5 10.2-7.5 10.2z"/></svg></div>'
        . '<div class="sup-copy"><h2>' . h(t('sup_title')) . '</h2><p>' . h(t('sup_text')) . '</p>'
        . '<ul class="sup-tiers">' . $tiers . '</ul>'
        . '<p class="sup-acts"><a class="btn sup-btn" href="' . h(PLAY_URL) . '" target="_blank" rel="noopener">' . h(t('sup_btn')) . '</a>'
        . '<span class="sup-soon">' . h(t('sup_apple')) . '</span></p></div>'
        . '<span class="sup-ar" lang="ar" dir="rtl" aria-hidden="true">إسنادي</span></div></div></section>';
}

/** The band of the home page (0.0.30): the roads of a hadith weighed — Chain, Years, Roads and the isnad tree, four phones. */
function roads_band(): string
{
    $li = '';
    foreach (['rw_b1', 'rw_b2', 'rw_b3', 'rw_b4'] as $k) {
        $li .= '<li>' . h(t($k)) . '</li>';
    }
    $phones = '';
    foreach ([['walk', 'light'], ['years', 'light'], ['roads', 'dark'], ['tree', 'light']] as [$pg, $sc]) {
        $phones .= '<figure>' . phone($pg, $sc, 'sm') . '<figcaption>' . h(t('sc_' . $pg)) . '</figcaption></figure>';
    }
    return '<section class="roads-band" id="roads"><div class="wrap">'
         . '<div class="rb-copy"><p class="rb-kicker">' . h(t('rw_kicker')) . '</p><h2>' . h(t('rw_title')) . '</h2><p>' . h(t('rw_text')) . '</p>'
         . '<ul class="ticks">' . $li . '</ul>'
         . '<p>' . (db() ? '<a class="btn" href="' . h(url('hadith/bukhari/2945')) . '#pane-roads">' . h(t('rw_try')) . '</a> ' : '')
         . '<a class="rb-how" href="' . h(url('learn')) . '">' . h(t('learn_how')) . '</a></p></div>'
         . '<div class="rb-phones">' . $phones . '</div></div></section>';
}

/** The desktop page's band (0.0.30): a hadith's card with its Chain, Years and Roads in full. */
function desk_roads(): string
{
    $li = '';
    foreach (['rw_b1', 'rw_b2', 'rw_b3', 'dr_b4'] as $k) {
        $li .= '<li>' . h(t($k)) . '</li>';
    }
    return '<section class="roads-band desk"><div class="wrap"><div class="rb-copy"><p class="rb-kicker">' . h(t('rw_kicker')) . '</p><h2>' . h(t('rw_title')) . '</h2>'
         . '<p>' . h(t('dr_text')) . '</p><ul class="ticks">' . $li . '</ul><p><a class="rb-how" href="' . h(url('learn')) . '">' . h(t('learn_how')) . '</a></p></div>'
         . '<div class="rb-windows">' . window_shot('droads', t('sc_roads')) . window_shot('dchain', t('sc_walk')) . window_shot('dyears', t('sc_years')) . '</div></div></section>';
}

function page_desktop(): array
{
    $cmd = function (string $code): string {
        return '<div class="code"><code>' . h($code) . '</code><button type="button" class="copy" data-copy="' . h($code) . '" data-done="'
             . h(t('copied')) . '">' . h(t('copy')) . '</button></div>';
    };
    $edition = function (string $name, string $tech, string $text, string $install, string $repo, string $pkg, string $pkgName, array $files) use ($cmd): string {
        // the files of the latest GitHub Release, each a button with its system (2026-12-14: "portable exe, appimage,
        // macos… linkleri de verilmesi lazım; GitHub linki")
        $v = latest_release(basename($repo));
        $dl = '';
        foreach ($files as [$os, $label, $file]) {
            $href = $repo . '/releases/download/v' . $v . '/' . str_replace('{v}', $v, $file);
            $dl .= '<a class="dl" href="' . h($href) . '">' . os_icon($os) . '<span><b>' . h(['win' => 'Windows', 'linux' => 'Linux', 'mac' => 'macOS'][$os])
                 . '</b><small>' . h(t($label)) . '</small></span></a>';
        }
        return '<article class="edition"><header><h2>' . h($name) . '</h2><span class="tech">' . h($tech) . '</span><span class="free">' . OSI_MARK . h(t('free')) . ' · ' . h(t('open_source')) . ' · MIT</span></header>'
             . '<p>' . h($text) . '</p>'
             . '<h3>' . h(t('dl_now')) . ' <span class="dl-v">' . h(t('dl_version', ['v' => $v])) . '</span></h3><div class="dl-grid">' . $dl . '</div>'
             . '<h3>' . h(t('install_cmd')) . '</h3>' . $cmd($install)
             . '<ul class="ed-links"><li><a class="gh" href="' . h($repo) . '">' . GITHUB_MARK . 'GitHub</a></li>'
             . '<li><a href="' . h($repo) . '/releases/latest">' . h(t('dl_all')) . '</a></li><li><a href="' . h($pkg) . '">' . h($pkgName) . '</a></li></ul></article>';
    };
    $gallery = '';
    foreach (['stats' => 'ds_stats', 'books' => 'ds_books', 'gen' => 'ds_gen', 'companions' => 'ds_companions', 'sira' => 'ds_sira', 'learn' => 'ds_learn', 'home' => 'ds_home'] as $p => $k) {
        $gallery .= window_shot($p, t($k));
    }
    $more = '';
    foreach (['stats' => 'dk1', 'compare' => 'dk2', 'tree' => 'dk3', 'lineage' => 'dk4', 'scroll' => 'dk5', 'terminal' => 'dk6'] as $g => $k) {
        $more .= '<li>' . glyph($g, 40) . '<div><h3>' . h(t($k)) . '</h3><p>' . h(t($k . '_t')) . '</p></div></li>';
    }
    $html = '<section class="desk-hero"><div class="wrap"><div class="desk-head"><h1>' . h(t('desk_title')) . '</h1><p class="lead">' . h(t('desk_lead')) . '</p><p>' . oss_badge() . '</p>' . pkg_box('center') . '</div>'
          . window_shot('chain', t('ds_chain'), false) . '</div></section>'
          . '<section class="editions" id="editions"><div class="wrap ed-grid">'
          . $edition('isnady', 'Python · PySide6', t('ed_py'), 'pip install isnady', 'https://github.com/kotan-tech/isnady', 'https://pypi.org/project/isnady/', 'PyPI', [
                ['win', 'dl_win_portable', 'isnady-{v}-windows-portable.exe'],
                ['linux', 'dl_appimage', 'isnady-{v}-linux-x86_64.AppImage'],
                ['mac', 'dl_mac_any', 'isnady-{v}-macos-x86_64.zip']])
          . $edition('isnady-rs', 'Rust · Tauri', t('ed_rs'), 'cargo install isnady-gui', 'https://github.com/kotan-tech/isnady-rs', 'https://crates.io/crates/isnady-gui', 'crates.io', [
                ['win', 'dl_win_portable', 'isnady-rs-{v}-windows-x86_64-portable.exe'],
                ['win', 'dl_win_setup', 'isnady-rs-{v}-windows-x86_64-setup.exe'],
                ['linux', 'dl_appimage', 'isnady-rs-{v}-linux-x86_64.AppImage'],
                ['linux', 'dl_deb', 'isnady-rs-{v}-linux-amd64.deb'],
                ['mac', 'dl_mac_arm', 'isnady-rs-{v}-macos-arm64.dmg'],
                ['mac', 'dl_mac_intel', 'isnady-rs-{v}-macos-x86_64.dmg']])
          . '</div></section>'
          . cli_help()
          . desk_roads()
          . '<section class="promises desk-more"><div class="wrap"><h2>' . h(t('desk_more')) . '</h2><ul>' . $more . '</ul></div></section>'
          . '<section class="desk-gallery"><div class="wrap"><h2>' . h(t('desk_screens')) . '</h2><p class="muted">' . h(t('same_window')) . '</p>'
          . '<div class="wgrid">' . $gallery . '</div></div></section>'
          . '<section class="desk-data"><div class="wrap data-in">' . glyph('open') . '<div><h2>' . h(t('data_ready')) . '</h2><p>' . h(t('data_ready_t')) . '</p></div>'
          . '<a class="btn" href="/download">' . h(t('download')) . '</a></div></section>';
    return [t('desk_title'), $html, 'desktop'];
}

/** How to use the command line (2026-12-16): closed, opened when wanted; the same commands for iy and iy-rs. */
function cli_help(): string
{
    $l = lang();
    $word = $l === 'tr' ? 'komşu' : ($l === 'ar' ? 'جاره' : 'neighbour');
    $who = $l === 'tr' ? 'Ebu Hureyre' : 'Abu Hurayra';   // in Latin letters: a quoted Arabic name breaks the line's direction
    $lang3 = $l === 'tr' ? 'tur' : ($l === 'ar' ? 'ara' : 'eng');
    $data = [
        ['cli_db', 'iy database download'],
        ['cli_list', 'iy catalog list'],
        ['cli_one', 'iy catalog import sahih_al_bukhari --language ara --language ' . $lang3],
        ['cli_offline', 'iy database use isnady-db-2026-12-11.zip'],
        ['cli_datadir', 'iy datadir'],
        ['cli_own', 'iy formats'],
    ];
    $use = [
        ['cli_search', 'iy search ' . $word],
        ['cli_filter', 'iy search --book bukhari --grade sahih ' . $word],
        ['cli_chain', 'iy chain bukhari 1'],
        ['cli_narrator', 'iy narrator "' . $who . '"'],
        ['cli_book', 'iy book bukhari 1'],
        ['cli_stats', 'iy stats corpus'],
        ['cli_compare', 'iy compare bukhari muslim'],
        ['cli_export', 'iy export hadith bukhari:1-10 --format pdf --output bukhari.pdf'],
        ['cli_help', 'iy --help'],
    ];
    $list = function (array $rows): string {
        $out = '';
        foreach ($rows as [$k, $code]) {
            $out .= '<li><p>' . h(t($k)) . '</p><div class="code"><code dir="ltr">' . h($code) . '</code>'
                  . '<button type="button" class="copy" data-copy="' . h($code) . '" data-done="' . h(t('copied')) . '">' . h(t('copy')) . '</button></div></li>';
        }
        return '<ul class="cli-list">' . $out . '</ul>';
    };
    $rel = 'https://github.com/bayramkotan/isnady-data/releases/latest';
    return '<section class="desk-cli" id="cli"><div class="wrap"><details class="cli">'
         . '<summary>' . glyph('terminal', 40) . '<span><b>' . h(t('cli_title')) . '</b><small>iy · iy-rs</small></span>'
         . '<svg class="chev" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
         . '<div class="cli-body"><p class="cli-lead">' . h(t('cli_lead')) . '</p>'
         . '<h3 class="cli-step">' . h(t('cli_step1')) . '</h3><p class="cli-lead">' . h(t('cli_step1_t')) . '</p>'
         . '<p class="cli-src-h">' . h(t('cli_sources')) . '</p><ol class="cli-src">'
         . '<li><b>Kotan Tech</b><a href="https://github.com/kotan-tech/isnady-data/releases/latest">github.com/kotan-tech/isnady-data</a></li>'
         . '<li><b>GitHub</b><a href="' . $rel . '">github.com/bayramkotan/isnady-data</a></li>'
         . '<li><b>isnady.net</b><a href="https://isnady.net/data/">isnady.net/data</a></li></ol>'
         . $list($data)
         . '<h3 class="cli-step">' . h(t('cli_step2')) . '</h3>' . $list($use)
         . '<div class="cli-fmt"><h3>' . h(t('cli_fmt_h')) . '</h3><p>' . h(t('cli_fmt_t')) . '</p></div>'
         . '<p class="cli-lead cli-more"><a href="/cli">' . h(t('cli_all')) . '</a></p>'
         . '</div></details></div></section>';
}

// the open source keyhole, where isnady is said to be free and open source (as on kotan.tech, 2026-12-14)
const OSI_MARK = '<svg class="osi" viewBox="0 0 100 100" aria-hidden="true"><path d="M34 92.06A45 45 0 1 1 66 92.06L58.5 62.36A15 15 0 1 0 41.5 62.36Z" fill="#3da639" stroke="#1f5c1d" stroke-width="4.5" stroke-linejoin="round"/></svg>';

/** "Open source · MIT", with the keyhole, linked to the licence. */
function oss_badge(): string
{
    return '<a class="oss" href="https://opensource.org/license/mit">' . OSI_MARK . '<span>' . h(t('open_source')) . ' · MIT</span></a>';
}

// the GitHub mark, beside its links
const GITHUB_MARK = '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';

/** A small mark for a system: a four-paned window (Windows), a package (Linux), the command key (macOS). */
function os_icon(string $os): string
{
    $paths = [
        'win' => '<rect x="3" y="3" width="8" height="8" rx="1"/><rect x="13" y="3" width="8" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/>',
        'linux' => '<path d="M12 2.8 20.5 7.4v9.2L12 21.2 3.5 16.6V7.4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M3.8 7.6 12 12l8.2-4.4M12 12v9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
        'mac' => '<path d="M9 9V6.5A2.5 2.5 0 1 0 6.5 9H17.5A2.5 2.5 0 1 0 15 6.5V17.5A2.5 2.5 0 1 0 17.5 15H6.5A2.5 2.5 0 1 0 9 17.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    ];
    return '<span class="os" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">' . ($paths[$os] ?? '') . '</svg></span>';
}

/** pip, cargo and npm in one box with a tab for each, as on kotan.tech (2026-12-16). */
function pkg_box(string $cls = ''): string
{
    $tabs = $panes = '';
    foreach ([['pip', 'pip install isnady'], ['cargo', 'cargo install isnady-gui'], ['npm', 'npm install isnady']] as $i => [$tool, $code]) {
        $tabs .= '<button type="button" role="tab" aria-selected="' . ($i ? 'false' : 'true') . '" data-pkg="' . $i . '">' . $tool . '</button>';
        $panes .= '<div class="code" data-pkg-pane="' . $i . '"' . ($i ? ' hidden' : '') . '><code>' . h($code) . '</code>'
                . '<button type="button" class="copy" data-copy="' . h($code) . '" data-done="' . h(t('copied')) . '">' . h(t('copy')) . '</button></div>';
    }
    return '<div class="pkg ' . h($cls) . '"><div class="pkg-tabs" role="tablist" aria-label="' . h(t('install_cmd')) . '">' . $tabs . '</div>' . $panes . '</div>';
}

function install_block(): string
{
    $cmd = function (string $title, string $code, string $sub): string {
        return '<div class="cmd"><h3>' . h($title) . '</h3><div class="code"><code>' . h($code) . '</code>'
             . '<button type="button" class="copy" data-copy="' . h($code) . '" data-done="' . h(t('copied')) . '">' . h(t('copy')) . '</button></div>'
             . '<p>' . h($sub) . '</p></div>';
    };
    return '<section class="install"><div class="install-in"><h2>' . h(t('install')) . '</h2>'
         . '<div class="cmds">'
         . $cmd('Python', 'pip install isnady', 'isnady · iy')
         . $cmd('Rust', 'cargo install isnady-gui', 'isnady-rs · iy-rs')
         . $cmd('npm', 'npm install isnady', 'JavaScript')
         . '</div>'
         . '<p class="portable">' . h(t('portable')) . ': <a href="/desktop#editions">isnady</a> <a href="/desktop#editions">isnady-rs</a>'
         . ' · <a class="gh" href="https://github.com/kotan-tech/isnady">' . GITHUB_MARK . 'GitHub</a></p></div></section>';
}

/** The books of both roads as shelves: a row per book, its bar as long as its share of the road's largest. */
function shelves(int $limit = 0): string
{
    $rows = q("SELECT c.id, c.key, c.name, c.tradition, coalesce(b.hadith, 0) AS hadith, coalesce(g.kind, 'hadith') AS kind,
                      coalesce(g.road, c.tradition) AS road, g.genre
               FROM collections c " . (has_site_index() ? 'LEFT JOIN site.book_stats b ON b.collection_id = c.id' :
               'LEFT JOIN (SELECT collection_id, count(*) AS hadith FROM hadiths GROUP BY collection_id) b ON b.collection_id = c.id')
             . groups_join() . " ORDER BY " . BOOK_ORDER);
    $out = '<div class="shelves">';
    // the hadith collections road by road (the Zaydi and Ibadi hadith too); the works beyond them under works_shelves()
    foreach (ROADS as $road) {
        $mine = array_values(array_filter($rows, fn ($r) => $r['kind'] === 'hadith' && $r['road'] === $road && (int) $r['hadith'] > 0));
        if (!$mine) {
            continue;
        }
        $max = max(array_map(fn ($r) => (int) $r['hadith'], $mine));
        $total = array_sum(array_map(fn ($r) => (int) $r['hadith'], $mine));
        $list = '';
        foreach ($limit ? array_slice($mine, 0, $limit) : $mine as $r) {
            $w = max(1.5, round(100 * (int) $r['hadith'] / $max, 1));
            $list .= '<li><a href="' . h(url('book/' . $r['key'])) . '"><span class="nm">' . h($r['name']) . '</span>'
                   . '<span class="ct">' . n($r['hadith']) . '</span><span class="meter"><i style="width:' . $w . '%"></i></span></a></li>';
        }
        $more = $limit && count($mine) > $limit ? '<p class="more"><a href="/books">' . h(t('more_books', ['n' => count($mine) - $limit])) . '</a></p>' : '';
        $out .= '<section class="shelf ' . ($road === 'sunni' ? 'sunni' : 'shia') . '"><h3>' . h(t($road)) . '<span>' . h(t('n_books', ['n' => n(count($mine))])) . ', '
              . h(t('n_hadith', ['n' => n($total)])) . '</span></h3><ol>' . $list . '</ol>' . $more . '</section>';
    }
    $out .= '</div>';
    return $limit ? $out : $out . works_shelves($rows);
}

/** The works beyond the hadith collections, shelf by shelf (tafsir, fiqh, 'aqida, zuhd, history …), each book with its
 *  reports — the words of the Prophet ﷺ in them are hadith too, and the search finds them under Hadith. */
function works_shelves(array $rows): string
{
    $works = array_values(array_filter($rows, fn ($r) => $r['kind'] !== 'hadith' && (int) $r['hadith'] > 0));
    if (!$works) {
        return '';
    }
    $out = '<header class="page-head works-head"><h2>' . h(t('works_title')) . '</h2><p class="lead">' . h(t('works_lead')) . '</p></header>'
         . '<div class="shelves works">';
    foreach (SHELVES as $kind) {
        $mine = array_values(array_filter($works, fn ($r) => $r['kind'] === $kind));
        if (!$mine) {
            continue;
        }
        $max = max(array_map(fn ($r) => (int) $r['hadith'], $mine));
        $total = array_sum(array_map(fn ($r) => (int) $r['hadith'], $mine));
        $list = '';
        foreach ($mine as $r) {
            $w = max(1.5, round(100 * (int) $r['hadith'] / $max, 1));
            $list .= '<li><a href="' . h(url('book/' . $r['key'])) . '"><span class="nm">' . h($r['name']) . '</span>'
                   . '<span class="ct">' . n($r['hadith']) . '</span><span class="meter"><i style="width:' . $w . '%"></i></span></a></li>';
        }
        $out .= '<section class="shelf work"><h3>' . h(t('k_' . $kind)) . '<span>' . h(t('n_books', ['n' => n(count($mine))])) . ', '
              . h(t('n_reports', ['n' => n($total)])) . '</span></h3><ol>' . $list . '</ol></section>';
    }
    return $out . '</div>';
}

function page_books(): array
{
    return [t('books'), '<header class="page-head"><h1>' . h(t('books')) . '</h1><p class="lead">' . h(t('f_two')) . '</p></header>'
                       . shelves(), 'books'];
}

function book_row(string $key): ?array
{
    return q1("SELECT c.id, c.key, c.name, c.tradition, coalesce(g.kind, 'hadith') AS kind, coalesce(g.road, c.tradition) AS road
               FROM collections c" . groups_join() . "WHERE c.key = ?", [$key]);
}

/** The title of a section in the interface language when an edition gives it, else in English or Arabic. */
function section_titles(int $collection): array
{
    $want = WANT_LANGUAGE[lang()] ?? 'English';
    $out = [];
    foreach (q("SELECT s.number, e.language, st.title FROM sections s JOIN section_titles st ON st.section_id = s.id
                JOIN editions e ON e.id = st.edition_id WHERE s.collection_id = ?", [$collection]) as $r) {
        $out[(int) $r['number']][$r['language']] = clean_title((string) $r['title']);
    }
    $titles = [];
    foreach ($out as $num => $by) {
        $titles[$num] = [$by[$want] ?? $by['English'] ?? $by['Arabic'] ?? reset($by), $by['Arabic'] ?? null];
    }
    return $titles;
}

/** A book's work in openislamicrepo (0.0.79, isnady 0.8.58): its OIR ID and its page (app/oir.json, the same table as
 * isnady's assets/oir.json). */
function oir_of(string $key): ?string
{
    static $books = null;
    if ($books === null) {
        $j = json_decode((string) @file_get_contents(__DIR__ . '/oir.json'), true);
        $books = is_array($j['books'] ?? null) ? $j['books'] : [];
    }
    return $books[$key] ?? $books[str_replace('_', '-', $key)] ?? $books[str_replace('-', '_', $key)] ?? null;
}

function oir_chip(string $key): string
{
    $id = oir_of($key);
    return $id ? '<p class="oir-chip"><a href="https://openislamicrepo.com/' . h($id) . '" target="_blank" rel="noopener" title="openislamicrepo">'
               . '<span class="oir-mark" aria-hidden="true">OIR</span><span>' . h($id) . '</span></a></p>' : '';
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
    $html = '<header class="page-head"><p class="crumbs"><a href="/books">' . h(t('books')) . '</a></p><h1>' . h($b['name']) . '</h1>'
          . '<p class="lead">' . h(($b['kind'] !== 'hadith' ? t('k_' . $b['kind']) . ' · ' : '') . t($b['road'] . '_short')) . '</p>'
          . oir_chip($key) . '</header>';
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
    $want = WANT_LANGUAGE[lang()] ?? 'English';
    $texts = q("SELECT t.text, e.language, e.direction, e.author FROM texts t JOIN editions e ON e.id = t.edition_id
                WHERE t.hadith_id = ? ORDER BY e.language <> 'Arabic', e.language <> ?, e.id", [$hd['id'], $want]);
    $titles = section_titles((int) $b['id']);
    $sec = $hd['section_number'] === null ? null : (int) $hd['section_number'];
    $crumb = '<p class="crumbs"><a href="/books">' . h(t('books')) . '</a> › <a href="' . h(url("book/$key")) . '">' . h($b['name']) . '</a>'
           . ($sec !== null && isset($titles[$sec]) ? ' › <a href="' . h(url("book/$key/$sec")) . '">' . h($titles[$sec][0]) . '</a>' : '') . '</p>';
    // its isnady ID (0.0.44): the name that never changes, its own address, what it is one click away
    $iid = isnady_id_of((int) $hd['id']);
    $idline = $iid === '' ? '' : '<p class="hd-id"><a class="iid" href="' . h(url("h/$iid")) . '" title="' . h(t('iid_tip')) . '">'
            . h($iid) . '</a> <a class="iid-what" href="' . h(url('learn/isnady-id')) . '">' . h(t('iid_what')) . '</a></p>';
    $head = '<header class="hd-head">' . $crumb . '<h1><span class="no">' . h($hd['number']) . '</span><span class="bk">' . h($b['name']) . '</span></h1>' . $idline . '</header>';
    // the few texts of the sources that are no text (0.0.81): a translation that is only its number ("H15"), a dash
    // where the Arabic should be, a chapter's mark; an Arabic text under a translation's name is the Arabic when the
    // hadith has no other (as isnady, core.search.stray_text)
    $hasArabic = false;
    foreach ($texts as $tx) {
        if ($tx['language'] === 'Arabic' && stray_text('Arabic', $tx['text']) === '') {
            $hasArabic = true;
        }
    }
    $kept = [];
    foreach ($texts as $tx) {
        $kind = stray_text($tx['language'], $tx['text']);
        if ($kind === 'arabic' && !$hasArabic) {
            $tx['language'] = 'Arabic';
            $tx['direction'] = 'rtl';
            $hasArabic = true;
            array_unshift($kept, $tx);
        } elseif ($kind === '') {
            $kept[] = $tx;
        }
    }
    $texts = $kept;
    $main = '';
    $shown = 0;
    $rest = '';
    foreach ($texts as $tx) {
        $dir = $tx['direction'] === 'rtl' || is_arabic($tx['text']) ? 'rtl' : 'ltr';
        $cls = $tx['language'] === 'Arabic' ? 'text ar' : 'text';
        $block = '<article class="' . $cls . '" dir="' . $dir . '"><div class="lang">' . h(language_name($tx['language']))
               . ($tx['author'] ? ' · ' . h($tx['author']) : '') . '</div><p>' . nl2br(h($tx['text'])) . '</p></article>';
        if ($shown < 2 && ($tx['language'] === 'Arabic' || $tx['language'] === $want)) {
            $main .= $block;
            $shown++;
        } else {
            $rest .= $block;
        }
    }
    if ($rest !== '') {
        $main .= '<details class="others"><summary>' . h(t('other_texts', ['n' => count($texts) - $shown])) . '</summary>' . $rest . '</details>';
    }
    $grades = q('SELECT grade, grader_name FROM grades WHERE hadith_id = ? ORDER BY id', [$hd['id']]);
    if ($grades) {
        $g = '';
        foreach ($grades as $r) {
            $g .= '<li><b>' . h($r['grade']) . '</b>' . ($r['grader_name'] ? '<span>' . h($r['grader_name']) . '</span>' : '') . '</li>';
        }
        $main .= '<section class="grades-box"><h2>' . h(t('grades')) . '</h2><ul class="grades">' . $g . '</ul></section>';
    }
    $chains = chains_html((int) $hd['id'], $b['tradition']);
    $text = '<div class="hd-grid' . ($chains ? '' : ' solo') . '"><div class="hd-main">' . $main . '</div>'
          . ($chains ? '<aside class="hd-side">' . $chains . '</aside>' : '') . '</div>';
    // 0.0.30: Text, Chain, Years, Roads — as on the phone and the desktop (app/panes.php)
    $html = $head . ($chains ? panes_html((int) $hd['id'], $b['tradition'], $text, $key) : $text);
    $prev = q1('SELECT number FROM hadiths WHERE collection_id = ? AND (number_sort < ? OR (number_sort = ? AND number < ?))
                ORDER BY number_sort DESC, number DESC LIMIT 1', [$b['id'], $hd['number_sort'], $hd['number_sort'], $hd['number']]);
    $next = q1('SELECT number FROM hadiths WHERE collection_id = ? AND (number_sort > ? OR (number_sort = ? AND number > ?))
                ORDER BY number_sort, number LIMIT 1', [$b['id'], $hd['number_sort'], $hd['number_sort'], $hd['number']]);
    $html .= '<nav class="turn">'
           . ($prev ? '<a class="prev" href="' . h(url("hadith/$key/{$prev['number']}")) . '"><span>' . h(t('prev_hadith')) . '</span><b>' . h($prev['number']) . '</b></a>' : '<span></span>')
           . ($next ? '<a class="next" href="' . h(url("hadith/$key/{$next['number']}")) . '"><span>' . h(t('next_hadith')) . '</span><b>' . h($next['number']) . '</b></a>' : '')
           . '</nav>';
    return [$b['name'] . ' ' . $hd['number'], $html, 'books'];
}

/**
 * One chain as a thread of knots, from the compiler's teacher down to the Prophet ﷺ: each knot the word of
 * transmission, the narrator as the book names him, his death and the verdict of his road; an unknown name hollow.
 */
function thread_html(int $isnad, bool $reaches, string $road, bool $full = true): string
{
    $links = q('SELECT l.position, l.raw_name, l.transmission, l.person_id, p.name_ar, p.death_year_ah
                FROM isnad_links l LEFT JOIN persons p ON p.id = l.person_id WHERE l.isnad_id = ? ORDER BY l.position', [$isnad]);
    if (!$links) {
        return '';
    }
    $badges = verdict_badges(array_values(array_unique(array_filter(array_column($links, 'person_id')))), $road);
    $items = '';
    $k = 0;
    foreach ($links as $l) {
        $word = TRANSMISSION[$l['transmission']] ?? '';
        $road_mark = $l['transmission'] === 'rawaytuhu' ? '<span class="tag">' . h(t('compiler_road')) . '</span>' : '';
        $tone = 'none';
        $meta = [];
        if ($l['death_year_ah']) {
            $meta[] = '<span class="d">† ' . (int) $l['death_year_ah'] . '</span>';
        }
        if ($l['person_id']) {
            $tone = 'plain';
            if (isset($badges[$l['person_id']])) {
                [$scheme, $rank] = $badges[$l['person_id']];
                $tone = rank_class($scheme, $rank) ?: 'plain';
                $meta[] = '<span class="rank ' . $tone . '">' . h(rank_label($scheme, $rank)) . '</span>';
            }
            $who = '<a href="' . h(url('narrator/' . $l['person_id'])) . '" class="who">' . h($l['raw_name']) . '</a>';
            if ($full && $l['name_ar'] && $l['name_ar'] !== $l['raw_name']) {
                $meta[] = '<span class="full">' . h(mb_strimwidth($l['name_ar'], 0, 90, '…')) . '</span>';
            }
        } else {
            $who = '<span class="who">' . h($l['raw_name']) . '</span>';
            $meta[] = '<span class="tag dim">' . h(t('unidentified')) . '</span>';
        }
        $items .= '<li class="knot ' . $tone . '" style="--i:' . $k++ . '">' . ($word !== '' ? '<span class="word">' . h($word) . '</span>' : '')
                . $who . $road_mark . ($meta ? '<span class="meta">' . implode('', $meta) . '</span>' : '') . '</li>';
    }
    if ($reaches) {
        $items .= '<li class="knot end" style="--i:' . $k . '"><span class="who">النبي ﷺ</span>'
                . '<span class="meta"><span dir="' . LANGS[lang()][2] . '">' . h(t('reaches_prophet')) . '</span></span></li>';
    }
    return '<ol class="thread" dir="rtl">' . $items . '</ol>';
}

function chains_html(int $hadith, string $road): string
{
    $isnads = q('SELECT id, ordinal, reaches_prophet FROM isnads WHERE hadith_id = ? ORDER BY ordinal', [$hadith]);
    $out = '';
    foreach ($isnads as $is) {
        $thread = thread_html((int) $is['id'], (bool) $is['reaches_prophet'], $road);
        if ($thread !== '') {
            $out .= (count($isnads) > 1 ? '<h3>' . h(t('chain')) . ' ' . (int) $is['ordinal'] . '</h3>' : '') . $thread;
        }
    }
    if ($out === '') {
        return '';
    }
    $legend = '<p class="legend"><i class="good"></i>' . h(t('legend_good')) . '<i class="fair"></i>' . h(t('legend_fair'))
            . '<i class="weak"></i>' . h(t('legend_weak')) . '<i class="none"></i>' . h(t('unidentified')) . '</p>';
    return '<section class="chains"><h2>' . h(count($isnads) > 1 ? t('chains') : t('chain')) . '</h2>' . $out . $legend . '</section>';
}

function page_search(): array
{
    $qtext = trim((string) ($_GET['q'] ?? ''));
    $book = (string) ($_GET['book'] ?? '');
    $mode = ($_GET['mode'] ?? 'hadith') === 'narrator' ? 'narrator' : 'hadith';
    $html = '<header class="page-head"><h1>' . h(t('search')) . '</h1></header>' . search_form($qtext, $book, $mode);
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
    if (str_starts_with($book, 'shelf:') && has_groups()) {       // a whole shelf: every tafsir, every book of fiqh …
        $where[] = "coalesce(g.kind, 'hadith') = ?";
        $params[] = substr($book, 6);
    } elseif ($book !== '') {
        $where[] = 'c.key = ?';
        $params[] = $book;
    }
    // whose word (isnady 2026-12-21): the Prophet's ﷺ wherever it stands, or the Companions' and the Followers'
    $words = (string) ($_GET['words'] ?? '');
    if (in_array($words, ['hadith', 'athar'], true) && has_groups()) {
        $athar = "EXISTS (SELECT 1 FROM hadith_refs r WHERE r.hadith_id = h.id AND r.scheme = 'type' AND r.value IN ('mawquf', 'maqtu'))";
        $where[] = $words === 'athar' ? $athar : "NOT $athar";
    }
    $sql = 'FROM text_norm n JOIN texts t ON t.id = n.text_id JOIN hadiths h ON h.id = t.hadith_id
            JOIN collections c ON c.id = h.collection_id' . groups_join() . 'WHERE ' . implode(' AND ', $where);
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
        // each found hadith with its panes at hand (0.0.30): its chain, its years, the strength of its roads
        $u = url("hadith/{$r['key']}/{$r['number']}");
        $html .= '<div class="hwrap"><a class="hitem" href="' . h($u) . '"><span class="num">' . h($r['name'])
               . ' · ' . h($r['number']) . '</span><span class="txt" dir="auto">' . highlight($texts[$r['tid']] ?? '', $terms, 160) . '</span></a>'
               . '<nav class="hpanes"><a href="' . h($u) . '#pane-chain">' . h(t('chain')) . '</a><a href="' . h($u) . '#pane-years">'
               . h(t('tab_years')) . '</a><a href="' . h($u) . '#pane-roads">' . h(t('tab_roads')) . '</a></nav></div>';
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
    $html = '<header class="page-head person-head"><p class="crumbs"><a href="' . h(url('search', ['mode' => 'narrator'])) . '">' . h(t('narrators')) . '</a></p>'
          . '<h1 class="ar" dir="rtl">' . h($p['name_ar']) . '</h1>';
    $facts = '';
    foreach (['kunya' => $p['kunya'], 'nisba' => $p['nisba'], 'died' => $p['death_year_ah'] ? $p['death_year_ah'] . ' AH' . ($p['death_year_note'] ? ' (' . $p['death_year_note'] . ')' : '') : null,
              'tabaqa' => $p['tabaqa'], 'tradition' => t($p['tradition'] . '_short')] as $k => $v) {
        if ($v !== null && $v !== '') {
            $facts .= '<div><dt>' . h(t($k)) . '</dt><dd>' . h($v) . '</dd></div>';
        }
    }
    $html .= '<dl class="facts">' . $facts . '</dl></header>';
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
        // counted once in site.db (build_site_index.php, 0.0.61), else here
        $books = site_table('person_books')
            ? q('SELECT c.key, c.name, b.n FROM site.person_books b JOIN collections c ON c.id = b.collection_id
                 WHERE b.person_id = ? ORDER BY ' . BOOK_ORDER, [$pid])
            : q('SELECT c.key, c.name, count(DISTINCT i.hadith_id) AS n FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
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
    $ready = site_table('pair_n');               // the pairs counted once in site.db (0.0.61)
    foreach (['teachers' => '+ 1', 'students' => '- 1'] as $label => $step) {
        [$me, $other] = $label === 'teachers' ? ['s', 't'] : ['t', 's'];
        $rows = $ready ? q("SELECT x.$other AS id, p.name_ar, x.n FROM site.pair_n x JOIN persons p ON p.id = x.$other
                            WHERE x.$me = ? AND x.$other <> ? ORDER BY x.n DESC, x.$other LIMIT 12", [$pid, $pid]) : q("SELECT o.person_id AS id, p.name_ar, count(*) AS n FROM isnad_links l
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
    $html = '<header class="page-head"><h1>' . h(t('download')) . '</h1><p class="lead">' . h(t('portable')) . '</p></header>' . install_block()
          . data_downloads($d)
          . '<section class="card"><h2>' . h(t('source_code')) . '</h2><ul class="links">'
          . '<li><a href="https://github.com/kotan-tech/isnady">github.com/kotan-tech/isnady</a> — Python</li>'
          . '<li><a href="https://github.com/kotan-tech/isnady-rs">github.com/kotan-tech/isnady-rs</a> — Rust</li>'
          . '<li><a href="https://github.com/kotan-tech/isnady-data">github.com/kotan-tech/isnady-data</a> — data</li></ul></section>';
    return [t('download'), $html, 'download'];
}

/** The data of the download page (0.0.83; Bayram, 2027-01-02: "Butun datayi burada sunabilir miyiz? Github
 * (kotan-tech) ve HuggingFace deki linkleri (datalari) burada sunabilir miyiz?"): the ready database, the packs and
 * the whole repository, each from Kotan Tech's GitHub, Hugging Face and isnady.net — every address and size read
 * from the database.json and packs.json of the latest publication, so the page follows each new one by itself. */
function data_downloads(?array $d): string
{
    $hf = 'https://huggingface.co/datasets/isnady/isnady-data';
    $kt = 'https://github.com/kotan-tech/isnady-data';
    $mb = fn($bytes) => number_format($bytes / 1048576, 0, ',', '.') . ' MB';
    // each source with its own mark (Bayram, 2027-01-02: "github ikonu yok, huggingface ikonu yok, isnady ikonu yok")
    $marks = [
        'GitHub' => '<svg class="dl-ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M10.226 17.284c-2.965-.36-5.054-2.493-5.054-5.256 0-1.123.404-2.336 1.078-3.144-.292-.741-.247-2.314.09-2.965.898-.112 2.111.36 2.83 1.01.853-.269 1.752-.404 2.853-.404 1.1 0 1.999.135 2.807.382.696-.629 1.932-1.1 2.83-.988.315.606.36 2.179.067 2.942.72.854 1.101 2 1.101 3.167 0 2.763-2.089 4.852-5.098 5.234.763.494 1.28 1.572 1.28 2.807v2.336c0 .674.561 1.056 1.235.786 4.066-1.55 7.255-5.615 7.255-10.646C23.5 6.188 18.334 1 11.978 1 5.62 1 .5 6.188.5 12.545c0 4.986 3.167 9.12 7.435 10.669.606.225 1.19-.18 1.19-.786V20.63a2.9 2.9 0 0 1-1.078.224c-1.483 0-2.359-.808-2.987-2.313-.247-.607-.517-.966-1.034-1.033-.27-.023-.359-.135-.359-.27 0-.27.45-.471.898-.471.652 0 1.213.404 1.797 1.235.45.651.921.943 1.483.943.561 0 .92-.202 1.437-.719.382-.381.674-.718.944-.943"/></svg>',
        'Hugging Face' => '<img class="dl-ico" src="/assets/huggingface.svg" alt="" width="28" height="28">',
        'isnady.net' => '<img class="dl-ico" src="/assets/logo.png" alt="" width="28" height="28">',
    ];
    $src = function ($name, $href, $note = '') use ($marks) {
        $mark = '';
        foreach ($marks as $k => $m) {
            if (str_contains($name, $k)) {
                $mark = $m;
                break;
            }
        }
        return '<a class="dl-src" href="' . h($href) . '" rel="noopener">' . $mark . '<span class="dl-t"><b>' . h($name) . '</b>'
            . ($note !== '' ? '<span>' . h($note) . '</span>' : '') . '</span></a>';
    };
    $html = '<section class="card dl-data"><h2>' . h(t('dl_data')) . '</h2>';
    // the ready database
    $html .= '<div class="dl-item"><h3>' . h(t('ready_db')) . '</h3><p>' . h(t('dl_ready_sub')) . '</p>';
    if ($d) {
        $date = (string) ($d['date'] ?? '');
        $file = (string) ($d['file'] ?? '');
        $parts = $d['parts'] ?? [];
        $html .= '<dl class="facts"><div><dt>' . h(t('date')) . '</dt><dd>' . h($date) . '</dd></div>'
               . '<div><dt>' . h(t('size')) . '</dt><dd>' . $mb((int) ($d['size'] ?? 0)) . '</dd></div>'
               . '<div><dt>' . h(t('books')) . '</dt><dd>' . n($d['books'] ?? 0) . '</dd></div>'
               . '<div><dt>' . h(t('hadiths')) . '</dt><dd>' . n($d['hadith'] ?? 0) . '</dd></div>'
               . '<div><dt>' . h(t('narrators')) . '</dt><dd>' . n($d['narrators'] ?? 0) . '</dd></div></dl>';
        $rel = "$kt/releases/download/db-$date/";
        if ($parts) {
            // GitHub and Hugging Face keep the zip in parts (at most 2 GiB a file); isnady.net keeps it whole
            $html .= '<div class="dl-srcs">' . $src('isnady.net', "https://isnady.net/data/$file", $file) . '</div>'
                   . '<p class="muted">' . h(t('dl_parts')) . '</p><div class="dl-srcs">';
            foreach ($parts as $p) {
                $html .= $src('GitHub · ' . $p['file'], $rel . $p['file'], $mb((int) $p['size']))
                       . $src('Hugging Face · ' . $p['file'], "$hf/resolve/main/release/" . $p['file'], $mb((int) $p['size']));
            }
            $html .= '</div>';
        } else {
            $html .= '<div class="dl-srcs">' . $src('Kotan Tech GitHub', $rel . $file, $file)
                   . $src('Hugging Face', "$hf/resolve/main/release/$file", $file)
                   . $src('isnady.net', "https://isnady.net/data/$file", $file) . '</div>';
        }
        $html .= '<p class="muted mono">sha256 ' . h($d['sha256'] ?? '') . '</p>';
    } else {
        $html .= '<div class="dl-srcs">' . $src('Kotan Tech GitHub', "$kt/releases") . $src('Hugging Face', "$hf/tree/main/release") . '</div>';
    }
    $html .= '<p>' . h(t('or_in_app')) . ':</p><pre><code>iy database download</code></pre></div>';
    // the packs
    $packs = null;
    $pj = dirname(__DIR__) . '/data/packs.json';
    if (is_file($pj)) {
        $packs = json_decode((string) file_get_contents($pj), true);
    }
    $html .= '<div class="dl-item"><h3>' . h(t('dl_packs')) . '</h3><p>' . h(t('dl_packs_text')) . '</p>';
    if (is_array($packs) && isset($packs['books'])) {
        $count = 1;
        $size = (int) ($packs['core']['size'] ?? 0);
        foreach ($packs['books'] as $b) {
            $count += 1 + count($b['languages'] ?? []);
            $size += (int) ($b['size'] ?? 0);
            foreach (($b['languages'] ?? []) as $x) {
                $size += (int) ($x['size'] ?? 0);
            }
        }
        $html .= '<dl class="facts"><div><dt>' . h(t('date')) . '</dt><dd>' . h((string) ($packs['date'] ?? '')) . '</dd></div>'
               . '<div><dt>' . h(t('books')) . '</dt><dd>' . n(count($packs['books'])) . '</dd></div>'
               . '<div><dt>' . h(t('dl_packs')) . '</dt><dd>' . n($count) . '</dd></div>'
               . '<div><dt>' . h(t('size')) . '</dt><dd>' . $mb($size) . '</dd></div></dl>';
        $tag = 'db-' . ($packs['date'] ?? '');
        $html .= '<div class="dl-srcs">' . $src('Kotan Tech GitHub', "$kt/releases/tag/$tag", $tag)
               . $src('Hugging Face', "$hf/tree/main/release/packs", 'release/packs/')
               . $src('isnady.net', 'https://isnady.net/data/packs.json', 'packs.json') . '</div>';
    } else {
        $html .= '<div class="dl-srcs">' . $src('Kotan Tech GitHub', "$kt/releases") . $src('Hugging Face', "$hf/tree/main/release/packs") . '</div>';
    }
    $html .= '</div>';
    // the whole repository
    $html .= '<div class="dl-item"><h3>' . h(t('dl_whole')) . '</h3><p>' . h(t('dl_whole_text')) . '</p>'
           . '<div class="dl-srcs">' . $src('Kotan Tech GitHub', $kt, 'github.com/kotan-tech/isnady-data')
           . $src('Hugging Face', $hf, 'huggingface.co/datasets/isnady/isnady-data') . '</div>'
           . '<pre><code>git clone https://github.com/kotan-tech/isnady-data.git' . "\n"
           . 'huggingface-cli download isnady/isnady-data --repo-type dataset --local-dir isnady-data</code></pre></div>';
    return $html . '</section>';
}


// ------------------------------------------------------------------ isnady ID (0.0.44)
// Bayram, 2026-12-20: "kitaplara isnady ID vermemiz lazım. Yani DOI gibi bir şey" — "Bu isnady ID çok evrensel bir şey
// olmalı. Sonradan bir kitap eklediğimizde diğerlerini bozmayacak" — "websitesinde bunu açıklamamız lazım … Bunu bu
// şekilde yaptık çünkü şu bu… detay vereceğiz". The IDs are in the ready database (hadith_refs, scheme 'isnady').

function isnady_id_of(int $hadith_id): string
{
    try {
        $r = q1("SELECT value FROM hadith_refs WHERE hadith_id = ? AND scheme = 'isnady'", [$hadith_id]);
    } catch (Throwable $e) {
        return '';
    }
    return $r ? (string) $r['value'] : '';
}

/** isnady.net/h/MUS.1196.2 → the hadith's page (any case; "MUS 1196.2" too). */
function page_isnady_id(string $raw): array
{
    $id = strtoupper(preg_replace('/\s+/', '', preg_replace('/^([A-Za-z][A-Za-z0-9]{1,4})\s+(?=[0-9DMdm])/', '$1.', trim($raw))));
    if (!preg_match('/^(?:[A-Z][A-Z0-9]{1,4}(?:\.[A-Z]?[0-9]+)+|[A-Z][A-Z0-9]{1,4}\.M(?:\.[0-9]+)+)$/', $id)) {
        return page_404();
    }
    try {
        $r = q1("SELECT c.key, h.number FROM hadith_refs r JOIN hadiths h ON h.id = r.hadith_id
                 JOIN collections c ON c.id = h.collection_id WHERE r.scheme = 'isnady' AND r.value = ?", [$id]);
    } catch (Throwable $e) {
        $r = null;
    }
    if (!$r) {
        return page_404();
    }
    header('Location: ' . url("hadith/{$r['key']}/{$r['number']}"), true, 301);
    exit;
}
