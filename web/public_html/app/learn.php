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
          . '<ol class="ltoc">' . $toc . '</ol></header>' . $body
          . '<p class="lsrc"><b>' . h((string) learn_say($data['labels']['sources'], $code)) . '</b>: '
          . h((string) learn_say($a['sources'], $code)) . '</p></article>';
    return [$title, $html, 'learn'];
}
