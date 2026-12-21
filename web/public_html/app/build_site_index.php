<?php
// isnady.net — the site's own small index beside the ready database (run once after each new database):
//
//     php ~/public_html/app/build_site_index.php
//
// ~/isnady-db/site.db: the narrators' names normalised as isnady normalises them (for the name search), how often
// each narrator stands in the chains, the books' counts and the totals of the home page. The ready database itself
// is only read.
declare(strict_types=1);

if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require __DIR__ . '/config.php';
require __DIR__ . '/i18n.php';
require __DIR__ . '/lib.php';

if (!is_file(ISNADY_DB)) {
    fwrite(STDERR, "No database at " . ISNADY_DB . "\n");
    exit(1);
}
$tmp = SITE_DB . '.new';
@unlink($tmp);
$src = new PDO('sqlite:' . ISNADY_DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                                                   PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
$src->exec('PRAGMA query_only = 1');
$out = new PDO('sqlite:' . $tmp, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
$out->exec('PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF');
$out->exec('CREATE TABLE names (person_id INTEGER NOT NULL, norm TEXT NOT NULL, name TEXT NOT NULL)');
$out->exec('CREATE TABLE person_stats (person_id INTEGER PRIMARY KEY, links INTEGER NOT NULL, hadith INTEGER NOT NULL)');
$out->exec('CREATE TABLE book_stats (collection_id INTEGER PRIMARY KEY, hadith INTEGER NOT NULL, sections INTEGER NOT NULL)');
$out->exec('CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)');

$out->beginTransaction();
$ins = $out->prepare('INSERT INTO names VALUES (?, ?, ?)');
$seen = [];
foreach ($src->query("SELECT id AS person_id, name_ar AS name FROM persons WHERE name_ar IS NOT NULL
                      UNION ALL SELECT person_id, name FROM person_names") as $r) {
    $norm = trim(preg_replace('/\s+/u', ' ', normalize($r['name'])));
    $k = $r['person_id'] . '|' . $norm;
    if ($norm === '' || isset($seen[$k])) {
        continue;
    }
    $seen[$k] = true;
    $ins->execute([$r['person_id'], $norm, $r['name']]);
}
echo count($seen), " names\n";
$ins = $out->prepare('INSERT INTO person_stats VALUES (?, ?, ?)');
foreach ($src->query("SELECT l.person_id, count(*) AS links, count(DISTINCT i.hadith_id) AS hadith
                      FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
                      WHERE l.person_id IS NOT NULL GROUP BY l.person_id") as $r) {
    $ins->execute([$r['person_id'], $r['links'], $r['hadith']]);
}
$ins = $out->prepare('INSERT INTO book_stats VALUES (?, ?, ?)');
// a hadith is counted when it has a text: the source keeps a few numbers with no text in any language (their words are
// in the hadith before them), and the apps count what can be read (isnady 0.8.14, isnady-mobile 0.4.4)
foreach ($src->query("SELECT c.id, (SELECT count(*) FROM hadiths h WHERE h.collection_id = c.id
                                    AND EXISTS (SELECT 1 FROM texts t WHERE t.hadith_id = h.id)) AS hadith,
                             (SELECT count(*) FROM sections s WHERE s.collection_id = c.id) AS sections
                      FROM collections c") as $r) {
    $ins->execute([$r['id'], $r['hadith'], $r['sections']]);
}
// the hadith collections are counted as before; the works beyond them (tafsir, fiqh, zuhd …: collection_groups, isnady
// 2026-12-21) apart, as works and their reports
$groups = (bool) $src->query("SELECT count(*) FROM sqlite_master WHERE type = 'table' AND name = 'collection_groups'")->fetchColumn();
$hadith_book = $groups ? "NOT EXISTS (SELECT 1 FROM collection_groups g WHERE g.collection_id = c.id AND g.kind <> 'hadith')" : '1';
$work_book = $groups ? "EXISTS (SELECT 1 FROM collection_groups g WHERE g.collection_id = c.id AND g.kind <> 'hadith')" : '0';
$arabic = "EXISTS (SELECT 1 FROM texts t JOIN editions e ON e.id = t.edition_id WHERE t.hadith_id = h.id AND e.language = 'Arabic')";
$meta = [
    'books' => $src->query("SELECT count(*) FROM collections c WHERE $hadith_book AND EXISTS (SELECT 1 FROM hadiths h JOIN texts t
                                                                        ON t.hadith_id = h.id WHERE h.collection_id = c.id)")->fetchColumn(),
    // a hadith is the book's own Arabic text, as in the apps (240,726; a translation alone does not add one)
    'hadith' => $src->query("SELECT count(*) FROM hadiths h JOIN collections c ON c.id = h.collection_id
                             WHERE $hadith_book AND $arabic")->fetchColumn(),
    'works' => $src->query("SELECT count(*) FROM collections c WHERE $work_book")->fetchColumn(),
    'work_reports' => $src->query("SELECT count(*) FROM hadiths h JOIN collections c ON c.id = h.collection_id
                                   WHERE $work_book AND $arabic")->fetchColumn(),
    'texts' => $src->query('SELECT count(*) FROM texts')->fetchColumn(),
    'narrators' => $src->query('SELECT count(*) FROM persons')->fetchColumn(),
    'links' => $src->query('SELECT count(*) FROM isnad_links')->fetchColumn(),
    'identified' => $src->query('SELECT count(*) FROM isnad_links WHERE person_id IS NOT NULL')->fetchColumn(),
    'built' => gmdate('Y-m-d H:i'),
];
$ins = $out->prepare('INSERT INTO meta VALUES (?, ?)');
foreach ($meta as $k => $v) {
    $ins->execute([$k, (string) $v]);
}
$out->commit();
$out->exec('CREATE INDEX ix_names_norm ON names(norm)');
$out = null;
rename($tmp, SITE_DB);
echo "written ", SITE_DB, "\n";
