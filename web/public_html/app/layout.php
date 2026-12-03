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
        $cls = $active === $key ? ' class="on"' : '';
        $nav .= '<a href="' . h($href) . '"' . $cls . '>' . h(t($key)) . '</a>';
    }
    $flags = '';
    $here = strtok($_SERVER['REQUEST_URI'] ?? '/', '?');
    $query = $_GET;
    foreach (LANGS as $code => [$name, $flag]) {
        $query['lang'] = $code;
        $cls = $code === $lang ? ' class="on"' : '';
        $flags .= '<a href="' . h($here . '?' . http_build_query($query)) . '" title="' . h($name) . '" lang="' . $code . '"'
                . $cls . '>' . $flag . '</a>';
    }
    $full = $title === '' ? 'isnady' : $title . ' — isnady';
    $year = date('Y');
    $version = SITE_VERSION;
    $search = h(t('search_hadith'));
    return <<<HTML
<!doctype html>
<html lang="{$lang}" dir="{$dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{$full}</title>
<meta name="description" content="{$search}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Inter:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={$version}">
<script>try{var m=localStorage.getItem('theme');if(m)document.documentElement.dataset.theme=m}catch(e){}</script>
</head>
<body>
<header class="top">
  <div class="wrap topbar">
    <a class="brand" href="/"><img src="/assets/icon.svg" alt="" width="30" height="30"><span>isnady</span></a>
    <nav class="nav">{$nav}</nav>
    <div class="tools">
      <span class="flags">{$flags}</span>
      <button class="theme" type="button" aria-label="theme" onclick="isnadyTheme()"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor"/></svg></button>
    </div>
  </div>
</header>
<main class="wrap">
{$body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© {$year} isnady · <a href="https://github.com/bayramkotan/isnady">GitHub</a> · <a href="https://github.com/bayramkotan/isnady-data">isnady-data</a> · <a href="https://pypi.org/project/isnady/">PyPI</a> · <a href="https://crates.io/crates/isnady-gui">crates.io</a></span>
    <span class="muted">isnady.net {$version}</span>
  </div>
</footer>
<script src="/assets/site.js?v={$version}"></script>
</body>
</html>
HTML;
}
