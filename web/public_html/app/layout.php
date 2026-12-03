<?php
// isnady.net — the page around every page.
declare(strict_types=1);

function layout(string $title, string $body, string $active = ''): string
{
    $lang = lang();
    $dir = LANGS[$lang][2];
    $nav = '';
    $menu = ['/' => 'home', '/books' => 'books', '/search' => 'search', '/seyyid' => 'seyyid', '/download' => 'download'];
    if (!seyyid_open()) {
        unset($menu['/seyyid']);                    // closed until opened (app/seyyid.php)
    }
    foreach ($menu as $href => $key) {
        $cls = $active === $key ? ' aria-current="page"' : '';
        $nav .= '<a href="' . h($href) . '"' . $cls . '>' . h(t($key)) . '</a>';
    }
    $langs = '';
    $here = strtok($_SERVER['REQUEST_URI'] ?? '/', '?');
    $query = $_GET;
    foreach (LANGS as $code => [$name]) {
        $query['lang'] = $code;
        $cur = $code === $lang ? ' aria-current="true"' : '';
        $langs .= '<a href="' . h($here . '?' . http_build_query($query)) . '" title="' . h($name) . '" lang="' . $code . '"'
                . $cur . '>' . strtoupper($code) . '</a>';
    }
    $full = $title === '' ? 'isnady — ' . t('tagline') : $title . ' — isnady';
    $year = date('Y');
    $version = SITE_VERSION;
    $desc = h(t('tagline'));
    $skip = h(t('skip'));
    $theme = h(t('theme'));
    $note = h(t('site_note'));
    $apps = h(t('apps'));
    $data = h(t('data'));
    $language = h(t('language'));
    $dl = h(t('download'));
    $books = h(t('books'));
    $full = h($full);
    return <<<HTML
<!doctype html>
<html lang="{$lang}" dir="{$dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{$full}</title>
<meta name="description" content="{$desc}">
<meta name="theme-color" content="#0d5c50">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Noto+Naskh+Arabic:wght@400;600&family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={$version}">
<script>try{var m=localStorage.getItem('theme');if(m)document.documentElement.dataset.theme=m}catch(e){}</script>
</head>
<body>
<a class="skip" href="#main">{$skip}</a>
<header class="masthead">
  <div class="wrap mast">
    <a class="brand" href="/" aria-label="isnady"><img src="/assets/icon.svg" alt="" width="32" height="32"><span class="wm">isnady</span><span class="wm-ar" lang="ar">إسنادي</span></a>
    <nav class="nav" aria-label="isnady">{$nav}</nav>
    <div class="tools">
      <span class="langs" aria-label="{$language}">{$langs}</span>
      <button class="theme" type="button" aria-label="{$theme}" title="{$theme}" onclick="isnadyTheme()"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor"/></svg></button>
    </div>
  </div>
</header>
<main id="main" class="wrap">
{$body}
</main>
<footer class="foot">
  <div class="wrap foot-grid">
    <div class="foot-about">
      <a class="brand" href="/"><img src="/assets/icon.svg" alt="" width="28" height="28"><span class="wm">isnady</span><span class="wm-ar" lang="ar">إسنادي</span></a>
      <p>{$note}</p>
    </div>
    <div><h2>{$apps}</h2><ul>
      <li><a href="https://github.com/bayramkotan/isnady">isnady · Python</a></li>
      <li><a href="https://github.com/bayramkotan/isnady-rs">isnady-rs · Rust</a></li>
      <li><a href="https://pypi.org/project/isnady/">PyPI</a></li>
      <li><a href="https://crates.io/crates/isnady-gui">crates.io</a></li>
    </ul></div>
    <div><h2>{$data}</h2><ul>
      <li><a href="/books">{$books}</a></li>
      <li><a href="/download">{$dl}</a></li>
      <li><a href="https://github.com/bayramkotan/isnady-data">isnady-data</a></li>
    </ul></div>
    <div><h2>{$language}</h2><p class="langs">{$langs}</p></div>
  </div>
  <div class="wrap foot-base"><span>© {$year} isnady</span><span>isnady.net {$version}</span></div>
</footer>
<script src="/assets/site.js?v={$version}"></script>
</body>
</html>
HTML;
}
