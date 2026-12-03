<?php
// isnady.net — seyyid lineages, each link proven by a document of the archives (SEY1, the format of isnady's
// core/seyyid.py: isnady-seyyid-1). Bayram (2026-11-28): "seyyid şecereleri ---> Osmanlı arşivinden ispatla
// koyabilsin online olarak!!!!".
//
// Anyone may add a lineage with its documents (the archive and its place there — BOA fond, dosya, gömlek, or a
// register and its page — and/or the document's picture). It waits in isnady-db/seyyid/pending until it is looked at
// (/seyyid/review, with the password whose hash is in isnady-db/seyyid/admin.hash), and is then published: on the
// site, and at /seyyid/export.json, which isnady (iy seyyid update, the Genealogies page) downloads. A link with no
// document is a claim and is shown so; nothing here judges a document, it shows what was given and where it is.
declare(strict_types=1);

const SY_FORMAT = 'isnady-seyyid-1';
const SY_KINDS = ['nakib', 'secere', 'huccet', 'defter', 'berat', 'other'];
const SY_FIELDS = ['archive', 'fond', 'dosya', 'gomlek', 'defter', 'sayfa', 'hukum', 'date', 'kind', 'note'];
const SY_MAX_PEOPLE = 60;
const SY_MAX_PROOFS = 6;
const SY_MAX_FILE = 8 * 1048576;
const SY_TYPES = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp', 'application/pdf' => 'pdf'];
const SY_PER_DAY = 5;              // lineages one address may send in a day

function sy_dir(string $part = ''): string
{
    $d = ISNADY_DATA . '/seyyid' . ($part === '' ? '' : '/' . $part);
    if (!is_dir($d)) {
        @mkdir($d, 0750, true);
    }
    return $d;
}

function sy_clean($x, int $max = 300): string
{
    $s = trim(preg_replace('/\s+/u', ' ', (string) $x) ?? '');
    return mb_substr($s, 0, $max);
}

function sy_valid_id(string $id): bool
{
    return (bool) preg_match('/^s-\d{8}-[0-9a-f]{8}$/', $id);
}

function sy_read(string $state, string $id): ?array
{
    if (!sy_valid_id($id)) {
        return null;
    }
    $f = sy_dir($state) . "/$id.json";
    if (!is_file($f)) {
        return null;
    }
    $d = json_decode((string) file_get_contents($f), true);
    return is_array($d) ? $d : null;
}

function sy_all(string $state): array
{
    $out = [];
    foreach (glob(sy_dir($state) . '/s-*.json') ?: [] as $f) {
        $d = json_decode((string) file_get_contents($f), true);
        if (is_array($d)) {
            $out[] = $d;
        }
    }
    usort($out, fn ($a, $b) => strcmp($b[$state === 'approved' ? 'approved' : 'submitted'] ?? '',
                                      $a[$state === 'approved' ? 'approved' : 'submitted'] ?? ''));
    return $out;
}

function sy_write(string $state, array $lineage): void
{
    $f = sy_dir($state) . '/' . $lineage['id'] . '.json';
    file_put_contents("$f.part", json_encode($lineage, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT));
    rename("$f.part", $f);
}

// a document that can be found again: its archive and its file, its register and page, or its picture
function sy_proof_ok(array $p): bool
{
    if (sy_clean($p['archive'] ?? '') === '') {
        return false;
    }
    $filed = sy_clean($p['fond'] ?? '') !== '' && sy_clean($p['dosya'] ?? '') !== '' && sy_clean($p['gomlek'] ?? '') !== '';
    $registered = sy_clean($p['defter'] ?? '') !== '' && sy_clean($p['sayfa'] ?? '') !== '';
    $pictured = (bool) preg_match('~^https?://\S+$~', sy_clean($p['image'] ?? ''));
    return $filed || $registered || $pictured;
}

function sy_ref(array $p): string
{
    $parts = [sy_clean($p['archive'] ?? '')];
    if (sy_clean($p['fond'] ?? '') . sy_clean($p['dosya'] ?? '') . sy_clean($p['gomlek'] ?? '') !== '') {
        $parts[] = sy_clean($p['fond'] ?? '');
        $parts[] = implode('/', array_filter([sy_clean($p['dosya'] ?? ''), sy_clean($p['gomlek'] ?? '')], 'strlen'));
    }
    if (sy_clean($p['defter'] ?? '') !== '') {
        $parts[] = t('sy_defter') . ' ' . sy_clean($p['defter']) . (sy_clean($p['sayfa'] ?? '') !== '' ? ', ' . t('sy_page') . ' ' . sy_clean($p['sayfa']) : '')
                 . (sy_clean($p['hukum'] ?? '') !== '' ? ', ' . t('sy_no') . ' ' . sy_clean($p['hukum']) : '');
    }
    return implode(', ', array_filter($parts, 'strlen'));
}

function sy_summary(array $l): array
{
    $proven = 0;
    foreach ($l['people'] as $p) {
        foreach ($p['proofs'] ?? [] as $d) {
            if (sy_proof_ok($d)) {
                $proven++;
                break;
            }
        }
    }
    $n = count($l['people']);
    return ['generations' => $n, 'proven' => $proven, 'claims' => $n - $proven, 'whole' => $n > 0 && $proven === $n];
}

function sy_name(array $p): string
{
    if (lang() === 'ar' && sy_clean($p['name_ar'] ?? '') !== '') {
        return sy_clean($p['name_ar']);
    }
    return sy_clean($p['name'] ?? '') !== '' ? sy_clean($p['name']) : sy_clean($p['name_ar'] ?? '');
}

function sy_top(string $line): string
{
    return t($line === 'hasan' ? 'sy_hasan' : 'sy_husayn');
}

// ----------------------------------------------------------------- the session: the form's token, the reviewer

function sy_session(): void
{
    if (session_status() !== PHP_SESSION_ACTIVE) {
        session_name('isnady_sy');
        session_set_cookie_params(['lifetime' => 0, 'path' => '/seyyid', 'secure' => !empty($_SERVER['HTTPS']),
                                   'httponly' => true, 'samesite' => 'Strict']);
        session_start();
    }
    if (empty($_SESSION['token'])) {
        $_SESSION['token'] = bin2hex(random_bytes(16));
    }
}

function sy_token_field(): string
{
    sy_session();
    return '<input type="hidden" name="token" value="' . h($_SESSION['token']) . '">';
}

function sy_token_ok(): bool
{
    sy_session();
    return is_string($_POST['token'] ?? null) && hash_equals($_SESSION['token'], $_POST['token']);
}

function sy_reviewer(): bool
{
    sy_session();
    return !empty($_SESSION['reviewer']);
}

// ----------------------------------------------------------------- the pages

function sy_head(string $active): string
{
    $tabs = '';
    foreach (['seyyid' => t('sy_published'), 'seyyid/add' => t('sy_add'), 'seyyid/review' => t('sy_review')] as $href => $label) {
        if ($href === 'seyyid/review' && !sy_reviewer() && $active !== $href) {
            continue;
        }
        $tabs .= '<a href="/' . h($href) . '"' . ($href === $active ? ' class="on"' : '') . '>' . h($label) . '</a>';
    }
    return '<nav class="sy-tabs">' . $tabs . '</nav>';
}

function sy_legend(): string
{
    return '<p class="sy-legend"><span class="sy-key proven"></span>' . h(t('sy_proven')) . ' <span class="sy-key claim"></span>' . h(t('sy_claim')) . '</p>';
}

function page_seyyid_list(): array
{
    $items = sy_all('approved');
    $cards = '';
    foreach ($items as $l) {
        $s = sy_summary($l);
        $first = $l['people'][0];
        $bar = '';
        foreach ($l['people'] as $p) {
            $ok = false;
            foreach ($p['proofs'] ?? [] as $d) {
                $ok = $ok || sy_proof_ok($d);
            }
            $bar .= '<i class="' . ($ok ? 'proven' : 'claim') . '"></i>';
        }
        $cards .= '<a class="sy-card" href="/seyyid/' . h($l['id']) . '">'
                . '<span class="sy-name">' . h(sy_name($first)) . '</span>'
                . (sy_clean($first['name_ar'] ?? '') !== '' && lang() !== 'ar' ? '<span class="ar">' . h($first['name_ar']) . '</span>' : '')
                . '<span class="sy-bar">' . $bar . '<i class="top"></i></span>'
                . '<span class="muted">' . h(t('sy_counts', ['g' => n($s['generations']), 'p' => n($s['proven']), 'c' => n($s['claims']), 'top' => sy_top($l['line'])])) . '</span>'
                . ($s['whole'] ? '<span class="sy-whole">' . h(t('sy_whole')) . '</span>' : '')
                . '</a>';
    }
    $html = '<section class="sy-hero"><h1>' . h(t('sy_title')) . '</h1><p class="lead">' . h(t('sy_intro')) . '</p>'
          . sy_head('seyyid') . '</section>'
          . ($cards ? sy_legend() . '<div class="sy-cards">' . $cards . '</div>'
                    : '<section class="card sy-empty"><p>' . h(t('sy_none')) . '</p><a class="button" href="/seyyid/add">' . h(t('sy_add')) . '</a></section>')
          . '<section class="card"><h2>' . h(t('sy_how')) . '</h2><p>' . h(t('sy_how_text')) . '</p>'
          . '<pre><code>iy seyyid update' . "\n" . 'iy seyyid</code></pre></section>';
    return [t('sy_title'), $html, 'seyyid'];
}

function sy_lineage_html(array $l, bool $review): string
{
    $s = sy_summary($l);
    $people = $l['people'];
    $rows = '';
    foreach ($people as $k => $p) {
        $father = isset($people[$k + 1]) ? sy_name($people[$k + 1]) : sy_top($l['line']);
        $proofs = '';
        foreach ($p['proofs'] ?? [] as $d) {
            if (!sy_proof_ok($d)) {
                continue;
            }
            $img = sy_clean($d['image'] ?? '');
            $kind = in_array($d['kind'] ?? '', SY_KINDS, true) ? t('sy_kind_' . $d['kind']) : '';
            $proofs .= '<li><b>' . h(sy_ref($d)) . '</b>'
                     . (sy_clean($d['date'] ?? '') !== '' ? ' <span class="muted">· ' . h(sy_clean($d['date'])) . '</span>' : '')
                     . ($kind ? '<span class="tag">' . h($kind) . '</span>' : '')
                     . (sy_clean($d['note'] ?? '') !== '' ? '<br><span class="muted">' . h(sy_clean($d['note'], 600)) . '</span>' : '')
                     . ($img !== '' ? '<br><a href="' . h($img) . '" target="_blank" rel="noopener">' . h(t('sy_see_doc')) . '</a>' : '')
                     . '</li>';
        }
        $facts = implode(' · ', array_filter([sy_clean($p['place'] ?? ''), sy_clean($p['died'] ?? '') !== '' ? t('sy_died') . ' ' . sy_clean($p['died']) : ''], 'strlen'));
        $rows .= '<li class="' . ($proofs ? 'proven' : 'claim') . '"><div class="sy-person">'
               . '<span class="sy-name">' . h(sy_name($p)) . '</span>'
               . (sy_clean($p['name_ar'] ?? '') !== '' && lang() !== 'ar' ? ' <span class="ar">' . h($p['name_ar']) . '</span>' : '')
               . ($facts ? '<span class="muted sy-facts">' . h($facts) . '</span>' : '') . '</div>'
               . '<div class="sy-link"><span class="sy-son">' . h(t('sy_son_of', ['f' => $father])) . '</span>'
               . ($proofs ? '<ul class="sy-proofs">' . $proofs . '</ul>' : '<p class="sy-noproof">' . h(t('sy_no_doc')) . '</p>') . '</div></li>';
    }
    $rows .= '<li class="top"><div class="sy-person"><span class="sy-name">' . h(sy_top($l['line'])) . '</span></div>'
           . '<div class="sy-link"><span class="sy-son">' . h(t('sy_to_prophet')) . '</span></div></li>';
    $badge = $s['whole'] ? '<p class="sy-whole big">' . h(t('sy_whole')) . '</p>'
                         : '<p class="muted">' . h(t('sy_not_whole', ['c' => n($s['claims'])])) . '</p>';
    $meta = [];
    if (sy_clean($l['by'] ?? '') !== '') {
        $meta[] = t('sy_by') . ' ' . sy_clean($l['by']);
    }
    if (!empty($l['approved'])) {
        $meta[] = t('sy_approved_on') . ' ' . $l['approved'];
    }
    if ($review && sy_clean($l['email'] ?? '') !== '') {
        $meta[] = sy_clean($l['email']);
    }
    return $badge . sy_legend() . '<ol class="sy-line">' . $rows . '</ol>'
         . (sy_clean($l['note'] ?? '') !== '' ? '<p>' . h(sy_clean($l['note'], 2000)) . '</p>' : '')
         . ($meta ? '<p class="muted">' . h(implode(' · ', $meta)) . '</p>' : '');
}

function page_seyyid_view(string $id): array
{
    $l = sy_read('approved', $id);
    if (!$l) {
        return page_404();
    }
    $first = sy_name($l['people'][0]);
    $html = '<p class="crumbs"><a href="/seyyid">' . h(t('sy_title')) . '</a></p><h1>' . h($first) . '</h1>'
          . '<section class="card">' . sy_lineage_html(sy_with_files($l, false), false) . '</section>';
    return [$first, $html, 'seyyid'];
}

function sy_proof_form(string $pk, string $dk): string
{
    $name = fn ($f) => "people[$pk][proofs][$dk][$f]";
    $kinds = '<option value="">—</option>';
    foreach (SY_KINDS as $k) {
        $kinds .= '<option value="' . $k . '">' . h(t('sy_kind_' . $k)) . '</option>';
    }
    $in = fn ($f, $label, $ph = '') => '<label><span>' . h($label) . '</span><input name="' . h($name($f)) . '" placeholder="' . h($ph) . '" maxlength="120"></label>';
    return '<fieldset class="sy-doc"><legend>' . h(t('sy_document')) . '</legend><div class="sy-grid">'
         . '<label><span>' . h(t('sy_archive')) . '</span><input name="' . h($name('archive')) . '" value="BOA" maxlength="120"></label>'
         . '<label><span>' . h(t('sy_kind')) . '</span><select name="' . h($name('kind')) . '">' . $kinds . '</select></label>'
         . $in('fond', t('sy_fond'), 'C.ADL.') . $in('dosya', t('sy_dosya'), '12') . $in('gomlek', t('sy_gomlek'), '345')
         . $in('defter', t('sy_defter'), '') . $in('sayfa', t('sy_page'), '') . $in('hukum', t('sy_no'), '')
         . $in('date', t('date'), '1250 / 1834') . '<label><span>' . h(t('sy_image_url')) . '</span><input type="url" name="' . h($name('image')) . '" placeholder="https://"></label>'
         . '<label class="wide"><span>' . h(t('sy_upload')) . '</span><input type="file" name="file_' . h($pk) . '_' . h($dk) . '" accept="image/jpeg,image/png,image/webp,application/pdf"></label>'
         . '<label class="wide"><span>' . h(t('sy_note')) . '</span><input name="' . h($name('note')) . '" maxlength="600"></label>'
         . '</div></fieldset>';
}

function sy_person_form(string $pk, bool $first): string
{
    return '<fieldset class="sy-p" data-p="' . h($pk) . '"><legend>' . h($first ? t('sy_person_first') : t('sy_person_next')) . '</legend>'
         . '<div class="sy-grid">'
         . '<label><span>' . h(t('sy_name')) . '</span><input name="people[' . h($pk) . '][name]" maxlength="200"></label>'
         . '<label><span>' . h(t('sy_name_ar')) . '</span><input name="people[' . h($pk) . '][name_ar]" dir="rtl" maxlength="200"></label>'
         . '<label><span>' . h(t('sy_place')) . '</span><input name="people[' . h($pk) . '][place]" maxlength="120"></label>'
         . '<label><span>' . h(t('sy_died_label')) . '</span><input name="people[' . h($pk) . '][died]" maxlength="60"></label>'
         . '</div><p class="hint">' . h(t('sy_link_hint')) . '</p><div class="sy-docs">' . sy_proof_form($pk, '0') . '</div>'
         . '<button type="button" class="ghost" data-add-doc>' . h(t('sy_add_doc')) . '</button></fieldset>';
}

// the lineage sent by the form, its files kept beside it; [lineage, errors]
function sy_from_post(string $id): array
{
    $errors = [];
    $people = [];
    $files = [];
    $raw = is_array($_POST['people'] ?? null) ? array_slice($_POST['people'], 0, SY_MAX_PEOPLE, true) : [];
    foreach ($raw as $pk => $p) {
        if (!is_array($p)) {
            continue;
        }
        $person = ['name' => sy_clean($p['name'] ?? '', 200), 'name_ar' => sy_clean($p['name_ar'] ?? '', 200),
                   'place' => sy_clean($p['place'] ?? '', 120), 'died' => sy_clean($p['died'] ?? '', 60), 'proofs' => []];
        if ($person['name'] === '' && $person['name_ar'] === '') {
            continue;
        }
        $proofs = is_array($p['proofs'] ?? null) ? array_slice($p['proofs'], 0, SY_MAX_PROOFS, true) : [];
        foreach ($proofs as $dk => $d) {
            if (!is_array($d)) {
                continue;
            }
            $proof = [];
            foreach (SY_FIELDS as $f) {
                $proof[$f] = sy_clean($d[$f] ?? '', $f === 'note' ? 600 : 120);
            }
            if (!in_array($proof['kind'], SY_KINDS, true)) {
                $proof['kind'] = 'other';
            }
            $url = sy_clean($d['image'] ?? '', 500);
            $proof['image'] = preg_match('~^https?://\S+$~', $url) ? $url : '';
            $up = $_FILES['file_' . $pk . '_' . $dk] ?? null;
            if (is_array($up) && ($up['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) {
                if ($up['error'] !== UPLOAD_ERR_OK || $up['size'] > SY_MAX_FILE) {
                    $errors[] = t('sy_err_file', ['n' => count($people) + 1]);
                } else {
                    $type = (new finfo(FILEINFO_MIME_TYPE))->file($up['tmp_name']) ?: '';
                    if (!isset(SY_TYPES[$type])) {
                        $errors[] = t('sy_err_type', ['n' => count($people) + 1]);
                    } else {
                        $fname = bin2hex(random_bytes(8)) . '.' . SY_TYPES[$type];
                        $files[] = [$up['tmp_name'], $fname];
                        $proof['file'] = $fname;
                    }
                }
            }
            if (implode('', array_diff_key($proof, ['archive' => 1, 'kind' => 1])) === '') {
                continue;                                  // the empty document the form starts with
            }
            $person['proofs'][] = $proof;
        }
        $people[] = $person;
    }
    $line = in_array($_POST['line'] ?? '', ['hasan', 'husayn'], true) ? $_POST['line'] : '';
    if ($line === '') {
        $errors[] = t('sy_err_line');
    }
    if (!$people) {
        $errors[] = t('sy_err_people');
    }
    if (empty($_POST['consent'])) {
        $errors[] = t('sy_err_consent');
    }
    $lineage = ['format' => SY_FORMAT, 'id' => $id, 'line' => $line, 'people' => $people,
                'by' => sy_clean($_POST['by'] ?? '', 120), 'email' => sy_clean($_POST['email'] ?? '', 200),
                'note' => sy_clean($_POST['note'] ?? '', 2000), 'submitted' => gmdate('Y-m-d')];
    return [$lineage, $errors, $files];
}

function sy_rate_ok(): bool
{
    $key = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . gmdate('Y-m-d'));
    $f = sy_dir('rate') . "/$key";
    $n = is_file($f) ? (int) file_get_contents($f) : 0;
    if ($n >= SY_PER_DAY) {
        return false;
    }
    file_put_contents($f, (string) ($n + 1));
    foreach (glob(sy_dir('rate') . '/*') ?: [] as $old) {        // yesterday's counts
        if (filemtime($old) < time() - 2 * 86400) {
            @unlink($old);
        }
    }
    return true;
}

function page_seyyid_add(): array
{
    $msg = '';
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
        if (!sy_token_ok() || ($_POST['website'] ?? '') !== '') {
            $msg = '<p class="sy-err">' . h(t('sy_err_form')) . '</p>';
        } elseif (!sy_rate_ok()) {
            $msg = '<p class="sy-err">' . h(t('sy_err_rate')) . '</p>';
        } else {
            $id = 's-' . gmdate('Ymd') . '-' . bin2hex(random_bytes(4));
            [$lineage, $errors, $files] = sy_from_post($id);
            if ($errors) {
                $msg = '<ul class="sy-err">' . implode('', array_map(fn ($e) => '<li>' . h($e) . '</li>', $errors)) . '</ul>';
            } else {
                if ($files) {
                    $dir = sy_dir("files/$id");
                    foreach ($files as [$tmp, $fname]) {
                        move_uploaded_file($tmp, "$dir/$fname");
                    }
                }
                sy_write('pending', $lineage);
                $s = sy_summary($lineage);
                return [t('sy_add'), '<section class="sy-hero"><h1>' . h(t('sy_thanks')) . '</h1>'
                    . '<p class="lead">' . h(t('sy_thanks_text', ['g' => n($s['generations']), 'p' => n($s['proven'])])) . '</p>'
                    . '<p><a class="button" href="/seyyid">' . h(t('sy_published')) . '</a></p></section>', 'seyyid'];
            }
        }
    }
    $html = '<section class="sy-hero"><h1>' . h(t('sy_add')) . '</h1><p class="lead">' . h(t('sy_add_intro')) . '</p>' . sy_head('seyyid/add') . '</section>'
          . $msg
          . '<form class="sy-form card" method="post" enctype="multipart/form-data" action="/seyyid/add">' . sy_token_field()
          . '<input type="text" name="website" class="sy-trap" tabindex="-1" autocomplete="off" aria-hidden="true">'
          . '<fieldset><legend>' . h(t('sy_line')) . '</legend><div class="sy-choice">'
          . '<label><input type="radio" name="line" value="hasan"> ' . h(t('sy_hasan')) . '</label>'
          . '<label><input type="radio" name="line" value="husayn"> ' . h(t('sy_husayn')) . '</label></div>'
          . '<p class="hint">' . h(t('sy_order_hint')) . '</p></fieldset>'
          . '<div id="sy-people">' . sy_person_form('0', true) . '</div>'
          . '<button type="button" class="ghost" id="sy-add-person">' . h(t('sy_add_person')) . '</button>'
          . '<fieldset><legend>' . h(t('sy_you')) . '</legend><div class="sy-grid">'
          . '<label><span>' . h(t('sy_by')) . '</span><input name="by" maxlength="120"></label>'
          . '<label><span>' . h(t('sy_email')) . '</span><input type="email" name="email" maxlength="200"></label>'
          . '<label class="wide"><span>' . h(t('sy_note')) . '</span><textarea name="note" rows="3" maxlength="2000"></textarea></label></div>'
          . '<label class="sy-consent"><input type="checkbox" name="consent" value="1"> ' . h(t('sy_consent')) . '</label></fieldset>'
          . '<button type="submit">' . h(t('sy_send')) . '</button></form>'
          . '<template id="sy-person-t">' . sy_person_form('__P__', false) . '</template>'
          . '<template id="sy-doc-t">' . sy_proof_form('__P__', '__D__') . '</template>';
    return [t('sy_add'), $html, 'seyyid'];
}

function page_seyyid_review(): array
{
    sy_session();
    $hashfile = sy_dir() . '/admin.hash';
    $msg = '';
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && sy_token_ok()) {
        if (isset($_POST['password'])) {
            $hash = is_file($hashfile) ? trim((string) file_get_contents($hashfile)) : '';
            if ($hash !== '' && password_verify((string) $_POST['password'], $hash)) {
                session_regenerate_id(true);
                $_SESSION['reviewer'] = true;
            } else {
                sleep(2);
                $msg = '<p class="sy-err">' . h(t('sy_err_login')) . '</p>';
            }
        } elseif (sy_reviewer() && isset($_POST['id'], $_POST['do'])) {
            $id = (string) $_POST['id'];
            $l = sy_read('pending', $id);
            if ($l && $_POST['do'] === 'approve') {
                $l['approved'] = gmdate('Y-m-d');
                sy_write('approved', $l);
                @unlink(sy_dir('pending') . "/$id.json");
                $msg = '<p class="sy-ok">' . h(t('sy_done_approve')) . '</p>';
            } elseif ($l && $_POST['do'] === 'reject') {
                @unlink(sy_dir('pending') . "/$id.json");
                foreach (glob(sy_dir("files/$id") . '/*') ?: [] as $f) {
                    @unlink($f);
                }
                @rmdir(sy_dir("files/$id"));
                $msg = '<p class="sy-ok">' . h(t('sy_done_reject')) . '</p>';
            } elseif (sy_read('approved', $id) && $_POST['do'] === 'withdraw') {
                $a = sy_read('approved', $id);
                unset($a['approved']);
                sy_write('pending', $a);
                @unlink(sy_dir('approved') . "/$id.json");
                $msg = '<p class="sy-ok">' . h(t('sy_done_withdraw')) . '</p>';
            }
        } elseif (isset($_POST['logout'])) {
            $_SESSION = [];
            session_regenerate_id(true);
        }
    }
    $html = '<section class="sy-hero"><h1>' . h(t('sy_review')) . '</h1>' . sy_head('seyyid/review') . '</section>' . $msg;
    if (!sy_reviewer()) {
        if (!is_file($hashfile)) {
            return [t('sy_review'), $html . '<section class="card"><p>' . h(t('sy_no_password')) . '</p></section>', 'seyyid'];
        }
        $html .= '<form class="card sy-login" method="post" action="/seyyid/review">' . sy_token_field()
               . '<label><span>' . h(t('sy_password')) . '</span><input type="password" name="password" autocomplete="current-password" required></label>'
               . '<button type="submit">' . h(t('sy_login')) . '</button></form>';
        return [t('sy_review'), $html, 'seyyid'];
    }
    $act = fn ($id, $do, $label, $cls = '') => '<form method="post" action="/seyyid/review" class="inline">' . sy_token_field()
        . '<input type="hidden" name="id" value="' . h($id) . '"><input type="hidden" name="do" value="' . $do . '">'
        . '<button type="submit" class="' . $cls . '">' . h($label) . '</button></form>';
    $pending = sy_all('pending');
    $html .= '<h2>' . h(t('sy_waiting')) . ' <span class="count">' . n(count($pending)) . '</span></h2>';
    foreach ($pending as $l) {
        $html .= '<section class="card"><h3>' . h(sy_name($l['people'][0] ?? [])) . ' <span class="muted">' . h($l['id'] . ' · ' . ($l['submitted'] ?? '')) . '</span></h3>'
               . sy_lineage_html(sy_with_files($l, true), true)
               . '<div class="sy-actions">' . $act($l['id'], 'approve', t('sy_approve')) . $act($l['id'], 'reject', t('sy_reject'), 'ghost danger') . '</div></section>';
    }
    $published = sy_all('approved');
    if ($published) {
        $html .= '<h2>' . h(t('sy_published')) . '</h2><div class="sy-list">';
        foreach ($published as $l) {
            $html .= '<div><a href="/seyyid/' . h($l['id']) . '">' . h(sy_name($l['people'][0])) . '</a> <span class="muted">' . h($l['approved'] ?? '') . '</span>'
                   . $act($l['id'], 'withdraw', t('sy_withdraw'), 'ghost') . '</div>';
        }
        $html .= '</div>';
    }
    $html .= '<form method="post" action="/seyyid/review">' . sy_token_field() . '<button name="logout" value="1" class="ghost">' . h(t('sy_logout')) . '</button></form>';
    return [t('sy_review'), $html, 'seyyid'];
}

// an uploaded document's picture as the address it is served at (for the reviewer even before it is published)
function sy_with_files(array $l, bool $absolute): array
{
    $base = $absolute ? 'https://' . ($_SERVER['HTTP_HOST'] ?? 'isnady.net') : '';
    foreach ($l['people'] as &$p) {
        foreach ($p['proofs'] as &$d) {
            if (!empty($d['file'])) {
                $d['image'] = $base . '/seyyid/file/' . $l['id'] . '/' . $d['file'];
            }
            unset($d['file']);
        }
    }
    unset($p, $d);
    return $l;
}

function seyyid_file(string $id, string $name): void
{
    $ok = sy_valid_id($id) && preg_match('/^[0-9a-f]{16}\.(jpg|png|webp|pdf)$/', $name)
        && (sy_read('approved', $id) || sy_reviewer());
    $f = sy_dir("files/$id") . "/$name";
    if (!$ok || !is_file($f)) {
        http_response_code(404);
        exit;
    }
    $type = array_search(pathinfo($name, PATHINFO_EXTENSION), SY_TYPES, true);
    header('Content-Type: ' . $type);
    header('X-Content-Type-Options: nosniff');
    header('Content-Disposition: inline; filename="' . $name . '"');
    header("Content-Security-Policy: default-src 'none'; img-src 'self'; style-src 'unsafe-inline'");
    header('Cache-Control: public, max-age=86400');
    header('Content-Length: ' . filesize($f));
    readfile($f);
    exit;
}

function seyyid_export(): void
{
    $lineages = [];
    foreach (sy_all('approved') as $l) {
        $l = sy_with_files($l, true);
        unset($l['email']);
        $lineages[] = $l;
    }
    header('Content-Type: application/json; charset=utf-8');
    header('Access-Control-Allow-Origin: *');
    header('Cache-Control: public, max-age=600');
    echo json_encode(['format' => SY_FORMAT, 'source' => 'https://isnady.net/seyyid', 'date' => gmdate('Y-m-d'),
                      'lineages' => $lineages], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT);
    exit;
}

// /seyyid…: the pages, the export and the documents' files; null when the path is not one of them
// closed until Bayram opens it (2026-12-03): /seyyid is a missing page and out of the menu until the file
// isnady-db/seyyid/open exists (touch it on the server to open, delete it to close again)
function seyyid_open(): bool
{
    return is_file(ISNADY_DATA . '/seyyid/open');
}

function seyyid_route(array $parts): ?array
{
    if (($parts[0] ?? '') !== 'seyyid' || !seyyid_open()) {
        return null;
    }
    $rest = array_slice($parts, 1);
    if ($rest === ['export.json']) {
        seyyid_export();
    }
    if (count($rest) === 3 && $rest[0] === 'file') {
        seyyid_file($rest[1], $rest[2]);
    }
    return match (true) {
        $rest === [] => page_seyyid_list(),
        $rest === ['add'] => page_seyyid_add(),
        $rest === ['review'] => page_seyyid_review(),
        count($rest) === 1 => page_seyyid_view($rest[0]),
        default => page_404(),
    };
}
