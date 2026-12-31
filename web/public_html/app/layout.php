<?php
// isnady.net — the page around every page: the language bar on top, the tabs (the phone app, the desktop editions,
// the library), and the footer.
declare(strict_types=1);

/** The links to this page in each language (the language bar and the footer). */
function lang_links(bool $long): string
{
    $out = '';
    $here = strtok($_SERVER['REQUEST_URI'] ?? '/', '?');
    $query = $_GET;
    foreach (LANGS as $code => [$name]) {
        $query['lang'] = $code;
        $cur = $code === lang() ? ' aria-current="true"' : '';
        $label = $long ? $name : strtoupper($code);
        $out .= '<a href="' . h($here . '?' . http_build_query($query)) . '" hreflang="' . $code . '" lang="' . $code . '"'
              . ' dir="' . LANGS[$code][2] . '"' . $cur . '>' . h($label) . '</a>';
    }
    return $out;
}

function layout(string $title, string $body, string $active = ''): string
{
    $lang = lang();
    $dir = LANGS[$lang][2];
    $tabs = '';
    $menu = ['/' => ['home', 'nav_app'], '/desktop' => ['desktop', 'nav_desktop'], '/cli' => ['cli', 'nav_cli'], '/books' => ['books', 'nav_library'],
             '/search' => ['search', 'search'], '/learn' => ['learn', 'nav_learn'], '/seyyid' => ['seyyid', 'seyyid'], '/download' => ['download', 'data']];
    if (!seyyid_open()) {
        unset($menu['/seyyid']);                    // closed until opened (app/seyyid.php)
    }
    foreach ($menu as $href => [$key, $label]) {
        $cls = $active === $key ? ' aria-current="page"' : '';
        $tabs .= '<a href="' . h($href) . '"' . $cls . '>' . h(t($label)) . '</a>';
    }
    $full = $title === '' ? 'isnady — ' . t('hero_title') : $title . ' — isnady';
    $year = date('Y');
    $version = SITE_VERSION;
    // the Kotan Tech family at the foot of every page (0.0.76), each with its stores as they come out (0.0.78, Bayram,
    // 2026-12-31: "zamanla hepsini de bu sekilde yapalim, google play ve apple store ... ciktikca"): add a 'play' or
    // 'apple' address to a row and its pill appears. Kotan Tech's own Google Play pill is its developer page; isnady's
    // store page is on top of the home page, so isnady is not in the row (as fiqhboard leaves itself out of its own)
    $family = foot_family([
        ['Kotan Tech', 'kotan.tech', 'kotan-tech', ['play' => PLAY_DEV_URL], 'fam-kt'],
        ['qurany', 'qurany.dev', 'qurany', []],
        ['openislamicrepo', 'openislamicrepo.com', 'openislamicrepo', [], 'fam-shape'],
        ['fiqhboard', 'fiqhboard.com', 'fiqhboard', []],
        ['lugaty', 'lugaty.app', 'lugaty', []],
        ['dictz', 'dictz.net', 'dictz', []],
    ]);
    // the asset's own fingerprint in its address: a changed file gets a new address, so no browser or Cloudflare keeps the old one
    $cssv = substr((string) @md5_file(__DIR__ . '/../assets/site.css'), 0, 10) ?: $version;
    $jsv = substr((string) @md5_file(__DIR__ . '/../assets/site.js'), 0, 10) ?: $version;
    $desc = h(t('hero_text') . ' ' . t('free_line'));
    $skip = h(t('skip'));
    $theme = h(t('theme'));
    $note = h(t('tagline'));
    $made = h(t('made_by'));
    $langbar = h(t('lang_bar'));
    $language = h(t('language'));
    $long = lang_links(true);
    $current = h(LANGS[$lang][0]);
    $alternates = '';
    foreach (array_keys(LANGS) as $code) {
        $alternates .= '<link rel="alternate" hreflang="' . $code . '" href="https://isnady.net/?lang=' . $code . "\">\n";
    }
    $alternates .= "<link rel=\"alternate\" hreflang=\"x-default\" href=\"https://isnady.net/\">\n";
    $get = h(t('get_app'));
    $acct = acc_masthead();
    $full = h($full);
    $c = fn (string $k) => h(t($k));
    $globe = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M3 12h18M12 3c2.6 2.8 3.8 5.8 3.8 9s-1.2 6.2-3.8 9c-2.6-2.8-3.8-5.8-3.8-9S9.4 5.8 12 3z" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
    return <<<HTML
<!doctype html>
<html lang="{$lang}" dir="{$dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{$full}</title>
<meta name="description" content="{$desc}">
<meta name="theme-color" content="#0b3d35">
<meta property="og:title" content="{$full}">
<meta property="og:description" content="{$desc}">
<meta property="og:image" content="https://isnady.net/assets/icon-192.png">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{$alternates}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={$cssv}">
<script>try{var m=localStorage.getItem('theme');if(m)document.documentElement.dataset.theme=m}catch(e){}</script>
</head>
<body>
<a class="skip" href="#main">{$skip}</a>
<div class="langbar">
  <div class="wrap langbar-in">
    <span class="langbar-label">{$globe}<span>{$langbar}</span></span>
    <details class="lang-pick">
      <summary aria-label="{$langbar}"><span lang="{$lang}" dir="{$dir}">{$current}</span><svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>
      <nav class="lang-switch" aria-label="{$langbar}">{$long}</nav>
    </details>
  </div>
</div>
<header class="masthead">
  <div class="wrap mast">
    <a class="brand" href="/" aria-label="isnady"><img src="/assets/logo.png" alt="" width="40" height="40"><span class="wm">isnady</span><span class="wm-ar" lang="ar">إسنادي</span></a>
    <nav class="tabs" aria-label="isnady">{$tabs}</nav>
    <div class="tools">
      <button class="theme" type="button" aria-label="{$theme}" title="{$theme}" onclick="isnadyTheme()"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor"/></svg></button>
      {$acct}<a class="get" href="/#store">{$get}</a>
    </div>
  </div>
</header>
<main id="main">
{$body}
</main>
<footer class="foot">
  <div class="wrap foot-grid">
    <div class="foot-about">
      <a class="brand" href="/"><img src="/assets/logo.png" alt="" width="36" height="36"><span class="wm">isnady</span><span class="wm-ar" lang="ar">إسنادي</span></a>
      <p>{$note}</p>
    </div>
    <div><h2>{$c('nav_app')}</h2><ul>
      <li><a href="/#screens">{$c('screens_title')}</a></li>
      <li><a href="/#store">{$c('store_title_live')}</a></li>
      <li><a href="/#faq">{$c('faq_title')}</a></li>
    </ul></div>
    <div><h2>{$c('nav_desktop')}</h2><ul>
      <li><a href="/desktop">{$c('desk_title')}</a></li>
      <li><a href="/cli">{$c('nav_cli')}</a></li>
      <li><a href="https://github.com/kotan-tech/isnady">isnady · Python</a></li>
      <li><a href="https://github.com/kotan-tech/isnady-rs">isnady-rs · Rust</a></li>
    </ul></div>
    <div><h2>{$c('nav_library')}</h2><ul>
      <li><a href="/books">{$c('books')}</a></li>
      <li><a href="/search">{$c('search')}</a></li>
      <li><a href="/download">{$c('data_ready')}</a></li>
      <li><a href="https://github.com/kotan-tech/isnady-data">isnady-data</a></li>
    </ul></div>
  </div>
  <div class="wrap">{$family}</div>
  <div class="wrap foot-base"><span>© {$year} <a href="https://kotan.tech">Kotan Tech</a></span><span class="legal-links"><a href="/privacy">{$c('privacy')}</a><a href="/terms">{$c('terms_of_service')}</a></span><span>isnady.net {$version}</span></div>
</footer>
<script src="/assets/site.js?v={$jsv}"></script>
</body>
</html>
HTML;
}

/** The family row of the footer: a card (logo, name, address) and, beside it, a pill for each store it is in. */
function foot_family(array $rows): string
{
    $play = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg>';
    $apple = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M16.4 12.6c0-2.3 1.9-3.4 2-3.5-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.1-2.8.9-3.5.9s-1.8-.8-3-.8c-1.5 0-3 .9-3.8 2.3-1.6 2.8-.4 7 1.2 9.3.8 1.1 1.7 2.4 2.9 2.3 1.2 0 1.6-.7 3-.7s1.8.7 3 .7c1.3 0 2.1-1.1 2.8-2.3.9-1.3 1.3-2.6 1.3-2.6s-2.5-1-2.5-3.8zM14.1 5.8c.6-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.4-.6.7-1.1 1.8-1 2.9 1.1.1 2.1-.6 2.8-1.3z" fill="currentColor"/></svg>';
    $v = SITE_VERSION;
    $out = '';
    foreach ($rows as $r) {
        [$name, $host, $logo, $stores] = $r;
        $cls = $r[4] ?? '';
        $pills = '';
        if (!empty($stores['play'])) {
            $pills .= '<a class="fam-store" href="' . h($stores['play']) . '" target="_blank" rel="noopener" aria-label="' . h($name . ' — Google Play') . '">' . $play . '<span>Google Play</span></a>';
        }
        if (!empty($stores['apple'])) {
            $pills .= '<a class="fam-store" href="' . h($stores['apple']) . '" target="_blank" rel="noopener" aria-label="' . h($name . ' — App Store') . '">' . $apple . '<span>App Store</span></a>';
        }
        $out .= '<li' . ($cls ? ' class="' . $cls . '"' : '') . '><a class="fam-card" href="https://' . h($host) . '" target="_blank" rel="noopener">'
              . '<img src="/assets/fam/' . h($logo) . '.webp?v=' . $v . '" alt="" width="48" height="48"><span><b>' . h($name) . '</b><small>' . h($host) . '</small></span></a>'
              . $pills . '</li>';
    }
    return '<ul class="foot-family" aria-label="Kotan Tech">' . $out . '</ul>';
}
