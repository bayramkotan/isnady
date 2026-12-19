<?php
// isnady.net 0.0.34 — the admin panel (2026-12-19: "admin paneli admin hesaplar için daha güzel yapabilir miyiz? Mesela
// admin atama, super admin… db'yi nasıl yedekleyeceğiz bu arayüzden?"; "kullanıcı şifresini yenile, deaktive et,
// banla, adını değiştir, emailini değiştir…"; "kullanıcı silme, hadisleri bütün olarak, dil olarak, kitap olarak…
// export etme").
//
// Roles: super admin (made only over SSH), admin, editor (the translations), moderator (messages, bans of users);
// every staff account must use the two-step sign-in, and the weightiest actions ask the code again when the last one
// is older than twelve hours. Every action of the staff goes into the log.
declare(strict_types=1);

const ACC_FRESH = 12 * 3600;      // the code asked again after twelve hours before a weighty action
const ACC_BIN_DAYS = 30;          // a deleted account waits this long in the bin, then is gone
const ACC_BACKUPS_KEPT = 30;
// the library names its editions' languages in English words: their codes, for the export's columns and xml:lang
const ACC_LANG_CODE = ['Arabic' => 'ar', 'Turkish' => 'tr', 'English' => 'en', 'French' => 'fr', 'German' => 'de', 'Spanish' => 'es',
    'Indonesian' => 'id', 'Malay' => 'ms', 'Russian' => 'ru', 'Urdu' => 'ur', 'Bengali' => 'bn', 'Tamil' => 'ta', 'Persian' => 'fa',
    'Bosnian' => 'bs', 'Albanian' => 'sq', 'Azerbaijani' => 'az', 'Uzbek' => 'uz', 'Kazakh' => 'kk', 'Tatar' => 'tt', 'Chinese' => 'zh',
    'Hindi' => 'hi', 'Portuguese' => 'pt', 'Italian' => 'it', 'Dutch' => 'nl', 'Swahili' => 'sw', 'Hausa' => 'ha', 'Somali' => 'so'];

function acc_lang_code(string $name): string
{
    return ACC_LANG_CODE[$name] ?? strtolower(preg_replace('/[^A-Za-z]/', '', $name));
}

const AD_T = [
    'a_role' => ['tr' => 'Rol', 'en' => 'Role', 'ar' => 'الدور'],
    'r_user' => ['tr' => 'Kullanıcı', 'en' => 'User', 'ar' => 'مستخدم'],
    'r_moderator' => ['tr' => 'Moderatör', 'en' => 'Moderator', 'ar' => 'مشرف'],
    'r_editor' => ['tr' => 'Editör', 'en' => 'Editor', 'ar' => 'محرّر'],
    'r_admin' => ['tr' => 'Yönetici', 'en' => 'Admin', 'ar' => 'مدير'],
    'r_super' => ['tr' => 'Süper yönetici', 'en' => 'Super admin', 'ar' => 'المدير الأعلى'],
    'a_backups' => ['tr' => 'Yedekler', 'en' => 'Backups', 'ar' => 'النسخ الاحتياطية'],
    'a_export' => ['tr' => 'Dışa aktar', 'en' => 'Export', 'ar' => 'تصدير'],
    'a_log' => ['tr' => 'İşlem günlüğü', 'en' => 'Activity log', 'ar' => 'سجل الأعمال'],
    'a_all' => ['tr' => 'Hepsi', 'en' => 'All', 'ar' => 'الكل'],
    'a_staff' => ['tr' => 'Ekip', 'en' => 'Staff', 'ar' => 'الفريق'],
    'a_banned' => ['tr' => 'Yasaklı', 'en' => 'Banned', 'ar' => 'محظور'],
    'a_deactivated' => ['tr' => 'Devre dışı', 'en' => 'Deactivated', 'ar' => 'معطّل'],
    'a_bin' => ['tr' => 'Çöp kutusu', 'en' => 'Bin', 'ar' => 'سلة المحذوفات'],
    'a_unverified' => ['tr' => 'Doğrulanmamış', 'en' => 'Unverified', 'ar' => 'غير متحقق'],
    'a_active' => ['tr' => 'Etkin', 'en' => 'Active', 'ar' => 'نشط'],
    'a_open_user' => ['tr' => 'Aç', 'en' => 'Open', 'ar' => 'افتح'],
    'a_profile' => ['tr' => 'Profil', 'en' => 'Profile', 'ar' => 'الملف'],
    'a_actions' => ['tr' => 'İşlemler', 'en' => 'Actions', 'ar' => 'الإجراءات'],
    'a_reset_link' => ['tr' => 'Şifre yenileme bağlantısı gönder', 'en' => 'Send a password reset link', 'ar' => 'أرسل رابط إعادة تعيين كلمة المرور'],
    'a_reset_sent' => ['tr' => 'Şifre yenileme bağlantısı gönderildi.', 'en' => 'The reset link was sent.', 'ar' => 'أُرسل رابط إعادة التعيين.'],
    'a_deactivate' => ['tr' => 'Devre dışı bırak', 'en' => 'Deactivate', 'ar' => 'عطّل'],
    'a_activate' => ['tr' => 'Etkinleştir', 'en' => 'Activate', 'ar' => 'فعّل'],
    'a_ban' => ['tr' => 'Yasakla', 'en' => 'Ban', 'ar' => 'احظر'],
    'a_unban' => ['tr' => 'Yasağı kaldır', 'en' => 'Lift the ban', 'ar' => 'ارفع الحظر'],
    'a_ban_for' => ['tr' => 'Süre', 'en' => 'For', 'ar' => 'المدة'],
    'a_days' => ['tr' => '{n} gün', 'en' => '{n} days', 'ar' => '{n} يوم'],
    'a_forever' => ['tr' => 'Süresiz', 'en' => 'Until lifted', 'ar' => 'حتى يُرفع'],
    'a_reason' => ['tr' => 'Gerekçe (kullanıcı girişte görür)', 'en' => 'Reason (shown to the user at sign-in)', 'ar' => 'السبب (يراه المستخدم عند الدخول)'],
    'a_rename' => ['tr' => 'Kullanıcı adını değiştir', 'en' => 'Change the username', 'ar' => 'غيّر اسم المستخدم'],
    'a_rename_note' => ['tr' => 'Eski ad ayrılmış adlara eklenir; başkası alamaz.', 'en' => 'The old name is added to the reserved names; nobody else can take it.', 'ar' => 'يُضاف الاسم القديم إلى الأسماء المحجوزة فلا يأخذه غيره.'],
    'a_email' => ['tr' => 'E-postasını değiştir', 'en' => 'Change the e-mail', 'ar' => 'غيّر البريد'],
    'a_email_note' => ['tr' => 'Yeni adres doğrulanmamış sayılır; ona doğrulama bağlantısı gider.', 'en' => 'The new address counts as unverified; a verification link goes to it.', 'ar' => 'يُعدّ العنوان الجديد غير متحقق ويُرسل إليه رابط تحقق.'],
    'a_end_sessions' => ['tr' => 'Bütün oturumlarını kapat', 'en' => 'Sign out all devices', 'ar' => 'أنهِ كل الجلسات'],
    'a_mfa_reset' => ['tr' => 'İki adımlı doğrulamasını sıfırla', 'en' => 'Reset the two-step sign-in', 'ar' => 'أعد تعيين التحقق بخطوتين'],
    'a_delete' => ['tr' => 'Sil (çöp kutusuna)', 'en' => 'Delete (to the bin)', 'ar' => 'احذف (إلى السلة)'],
    'a_delete_note' => ['tr' => '{n} gün çöp kutusunda bekler, sonra hesabı, mesajları ve yüklediği dosyalar tamamen silinir.', 'en' => 'It waits {n} days in the bin, then the account, its messages and its files are gone for good.', 'ar' => 'ينتظر {n} يومًا في السلة، ثم يُحذف الحساب ورسائله وملفاته نهائيًا.'],
    'a_restore' => ['tr' => 'Geri al', 'en' => 'Restore', 'ar' => 'استرجع'],
    'a_purge' => ['tr' => 'Şimdi tamamen sil', 'en' => 'Delete for good now', 'ar' => 'احذف نهائيًا الآن'],
    'a_set_role' => ['tr' => 'Rolünü değiştir', 'en' => 'Change the role', 'ar' => 'غيّر الدور'],
    'a_role_note' => ['tr' => 'Süper yönetici yalnız sunucudan (SSH) atanır. Ekip rollerinde iki adımlı doğrulama zorunludur.', 'en' => 'A super admin is made only on the server (SSH). Staff roles must use the two-step sign-in.', 'ar' => 'يُعيَّن المدير الأعلى من الخادم فقط (SSH). أدوار الفريق تستلزم التحقق بخطوتين.'],
    'a_confirm' => ['tr' => 'Onaylamak için kullanıcı adını yazın', 'en' => 'Write the username to confirm', 'ar' => 'اكتب اسم المستخدم للتأكيد'],
    'a_cannot' => ['tr' => 'Bu kullanıcı üzerinde bu işleme yetkiniz yok.', 'en' => 'You may not do this to this user.', 'ar' => 'لا يحق لك هذا الإجراء على هذا المستخدم.'],
    'a_done' => ['tr' => 'Yapıldı.', 'en' => 'Done.', 'ar' => 'تم.'],
    'a_logins' => ['tr' => 'Giriş geçmişi', 'en' => 'Sign-in history', 'ar' => 'سجل الدخول'],
    'a_ok' => ['tr' => 'başarılı', 'en' => 'ok', 'ar' => 'ناجح'],
    'a_failed' => ['tr' => 'başarısız', 'en' => 'failed', 'ar' => 'فاشل'],
    'a_about_user' => ['tr' => 'Bu kullanıcıyla ilgili kayıtlar', 'en' => 'Entries about this user', 'ar' => 'سجلات تخص هذا المستخدم'],
    'a_counts' => ['tr' => '{m} mesaj · {t} meal', 'en' => '{m} messages · {t} translations', 'ar' => '{m} رسالة · {t} ترجمة'],
    'a_backup_now' => ['tr' => 'Şimdi yedek al', 'en' => 'Back up now', 'ar' => 'انسخ الآن'],
    'a_backup_lead' => ['tr' => 'Yedek, hesap veritabanının tutarlı bir kopyası ve yüklenen meal dosyalarıdır (tek zip). Hadis veritabanı yedeklenmez: her güncellemede isnady-data\'dan kurulur. E-posta şifresi (mail.json) yedeğe girmez. Yedekler site klasörünün dışında, isnady-db/accounts/backups içinde durur; son {n} tanesi saklanır.', 'en' => 'A backup is a consistent copy of the accounts database and the uploaded translation files (one zip). The hadith database is not backed up: every update builds it from isnady-data. The mail password (mail.json) is not in it. Backups stay outside the site folder, in isnady-db/accounts/backups; the last {n} are kept.', 'ar' => 'النسخة الاحتياطية نسخة متسقة من قاعدة الحسابات وملفات الترجمات المرفوعة (ملف zip واحد). لا تُنسخ قاعدة الأحاديث: تُبنى من isnady-data عند كل تحديث. لا تدخل كلمة مرور البريد (mail.json). تُحفظ خارج مجلد الموقع في isnady-db/accounts/backups، ويُبقى آخر {n}.'],
    'a_backup_auto' => ['tr' => 'Her gün kendiliğinden yedek için hPanel → Cron Jobs:', 'en' => 'For a backup every day by itself, hPanel → Cron Jobs:', 'ar' => 'لنسخة يومية تلقائية، hPanel → Cron Jobs:'],
    'a_backup_restore' => ['tr' => 'Geri yükleme güvenlik için yalnız sunucudan yapılır (önce o anki hâlin yedeği alınır):', 'en' => 'Restoring is done only on the server, for safety (the present state is backed up first):', 'ar' => 'الاسترجاع من الخادم فقط للأمان (تؤخذ نسخة من الحالة الحالية أولًا):'],
    'a_backup_made' => ['tr' => 'Yedek alındı: {f}', 'en' => 'Backed up: {f}', 'ar' => 'تم النسخ: {f}'],
    'a_size' => ['tr' => 'Boyut', 'en' => 'Size', 'ar' => 'الحجم'],
    'a_file' => ['tr' => 'Dosya', 'en' => 'File', 'ar' => 'الملف'],
    'a_x_users' => ['tr' => 'Kullanıcılar, mesajlar, mealler, günlük', 'en' => 'Users, messages, translations, the log', 'ar' => 'المستخدمون والرسائل والترجمات والسجل'],
    'a_x_what' => ['tr' => 'Ne', 'en' => 'What', 'ar' => 'ماذا'],
    'a_x_format' => ['tr' => 'Biçim', 'en' => 'Format', 'ar' => 'الصيغة'],
    'a_x_hadith' => ['tr' => 'Hadisler', 'en' => 'Hadith', 'ar' => 'الأحاديث'],
    'a_x_hadith_lead' => ['tr' => 'Bütün kütüphane, seçilen kitaplar ya da tek kitabın bir numara aralığı; Arapça metin ve seçilen meal dilleri; isteğe bağlı senetler, râviler ve hükümler. Hepsi tek zip olarak iner. Bütün kütüphane birkaç dakika sürebilir.', 'en' => 'The whole library, the books chosen, or a range of numbers in one book; the Arabic text and the languages chosen; chains, narrators and grades if wanted. All in one zip. The whole library can take a few minutes.', 'ar' => 'المكتبة كلها أو الكتب المختارة أو نطاق أرقام من كتاب واحد؛ النص العربي واللغات المختارة؛ والأسانيد والرواة والأحكام عند الطلب. الكل في ملف zip واحد. قد تستغرق المكتبة كلها بضع دقائق.'],
    'a_x_books' => ['tr' => 'Kitaplar (hiçbiri seçilmezse hepsi)', 'en' => 'Books (none chosen: all)', 'ar' => 'الكتب (إن لم يُختر شيء فالكل)'],
    'a_x_from' => ['tr' => 'Şu numaradan', 'en' => 'From number', 'ar' => 'من الرقم'],
    'a_x_to' => ['tr' => 'Şu numaraya', 'en' => 'To number', 'ar' => 'إلى الرقم'],
    'a_x_range_note' => ['tr' => 'Numara aralığı yalnız tek kitap seçilince kullanılır.', 'en' => 'The range is used only when one book is chosen.', 'ar' => 'يُستعمل النطاق عند اختيار كتاب واحد فقط.'],
    'a_x_langs' => ['tr' => 'Diller', 'en' => 'Languages', 'ar' => 'اللغات'],
    'a_x_include' => ['tr' => 'Ekle', 'en' => 'Include', 'ar' => 'أضف'],
    'a_x_chains' => ['tr' => 'Senetler ve râviler', 'en' => 'Chains and narrators', 'ar' => 'الأسانيد والرواة'],
    'a_x_grades' => ['tr' => 'Hükümler', 'en' => 'Grades', 'ar' => 'الأحكام'],
    'a_x_go' => ['tr' => 'Dışa aktar ve indir', 'en' => 'Export and download', 'ar' => 'صدّر ونزّل'],
    'a_x_nodb' => ['tr' => 'Hadis veritabanı bu sunucuda yok.', 'en' => 'The hadith database is not on this server.', 'ar' => 'قاعدة الأحاديث غير موجودة على هذا الخادم.'],
    'a_x_empty' => ['tr' => 'Seçime uyan hadis yok.', 'en' => 'No hadith fits the choice.', 'ar' => 'لا حديث يطابق الاختيار.'],
    'a_l_action' => ['tr' => 'İşlem', 'en' => 'Action', 'ar' => 'الإجراء'],
    'a_l_by' => ['tr' => 'Yapan', 'en' => 'By', 'ar' => 'المنفّذ'],
    'a_l_on' => ['tr' => 'Kime', 'en' => 'On', 'ar' => 'على'],
    'a_l_detail' => ['tr' => 'Ayrıntı', 'en' => 'Detail', 'ar' => 'التفاصيل'],
    'a_need_mfa' => ['tr' => 'Yönetim paneli için önce iki adımlı doğrulamayı kurun.', 'en' => 'Set up the two-step sign-in first to use the admin panel.', 'ar' => 'أعدّ التحقق بخطوتين أولًا لاستعمال لوحة الإدارة.'],
    'a_staff_n' => ['tr' => 'Ekip', 'en' => 'Staff', 'ar' => 'الفريق'],
    'a_banned_n' => ['tr' => 'Yasaklı / devre dışı', 'en' => 'Banned / deactivated', 'ar' => 'محظور / معطّل'],
    'a_bin_n' => ['tr' => 'Çöp kutusunda', 'en' => 'In the bin', 'ar' => 'في السلة'],
    'a_recent_log' => ['tr' => 'Son işlemler', 'en' => 'Latest actions', 'ar' => 'آخر الإجراءات'],
    'a_u_langs' => ['tr' => 'Diller', 'en' => 'Languages', 'ar' => 'اللغات'],
    'a_u_about' => ['tr' => 'Hakkında', 'en' => 'About', 'ar' => 'نبذة'],
    'a_u_unverified' => ['tr' => 'doğrulanmadı', 'en' => 'not verified', 'ar' => 'غير متحقق'],
    'a_signups' => ['tr' => 'Son 30 günde katılanlar', 'en' => 'Sign-ups in the last 30 days', 'ar' => 'المنضمّون في آخر 30 يومًا'],
];

function acc_fresh(): bool
{
    return (int) ($_SESSION['mfa_at'] ?? 0) > time() - ACC_FRESH;
}

function acc_role_name(string $r): string
{
    return at('r_' . (isset(ACC_RANK[$r]) ? $r : 'user'));
}

function acc_status_pill(array $u): string
{
    $st = acc_state($u);
    $txt = match ($st) { 'banned' => at('a_banned'), 'deactivated' => at('a_deactivated'), 'deleted' => at('a_bin'), default => '' };
    $out = $st !== '' ? '<span class="acc-pill ' . $st . '">' . h($txt) . '</span>' : '';
    if (!$u['verified_at'] && $st === '') {
        $out .= '<span class="acc-pill unverified">' . h(at('a_unverified')) . '</span>';
    }
    if ($u['role'] !== 'user') {
        $out .= '<span class="acc-pill role-' . h($u['role']) . '">' . h(acc_role_name($u['role'])) . '</span>';
    }
    return $out;
}

/** Accounts in the bin longer than thirty days: gone, with their files. */
function acc_purge_bin(?int $only = null): int
{
    $rows = $only !== null ? aq('SELECT id, username FROM users WHERE id = ? AND deleted_at > 0', [$only])
        : aq('SELECT id, username FROM users WHERE deleted_at > 0 AND deleted_at < ?', [time() - ACC_BIN_DAYS * 86400]);
    foreach ($rows as $u) {
        foreach (aq('SELECT file_path FROM translations WHERE user_id = ?', [$u['id']]) as $t) {
            if ($t['file_path'] !== '') {
                @unlink(ACC_DIR . '/uploads/' . basename($t['file_path']));
            }
        }
        ax('DELETE FROM users WHERE id = ?', [$u['id']]);
    }
    return count($rows);
}

// ------------------------------------------------------------------------------------------------- backups

function acc_backup_dir(): string
{
    $d = ACC_DIR . '/backups';
    if (!is_dir($d)) {
        @mkdir($d, 0700, true);
    }
    return $d;
}

/** A consistent copy of users.db (VACUUM INTO) and the uploads, in one zip; the oldest beyond thirty are deleted. */
function acc_backup_make(string $why = 'manual'): string
{
    $dir = acc_backup_dir();
    $name = 'accounts-' . date('Ymd-His') . ($why !== 'manual' ? '-' . $why : '') . '.zip';
    $tmp = $dir . '/.users-' . bin2hex(random_bytes(4)) . '.db';
    acc_db()->exec('VACUUM INTO ' . acc_db()->quote($tmp));
    $zip = new ZipArchive();
    if ($zip->open($dir . '/' . $name, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
        @unlink($tmp);
        throw new RuntimeException('zip');
    }
    $zip->addFile($tmp, 'users.db');
    foreach (glob(ACC_DIR . '/uploads/*') ?: [] as $f) {
        if (is_file($f)) {
            $zip->addFile($f, 'uploads/' . basename($f));
        }
    }
    $zip->addFromString('README.txt', "isnady.net accounts backup\n" . date('r') . "\nRestore on the server: bash ~/isnady-web/deploy/accounts_restore.sh " . $name . "\n");
    $zip->close();
    @unlink($tmp);
    @chmod($dir . '/' . $name, 0600);
    $all = glob($dir . '/accounts-*.zip') ?: [];
    usort($all, fn ($a, $b) => filemtime($b) <=> filemtime($a));
    foreach (array_slice($all, ACC_BACKUPS_KEPT) as $old) {
        @unlink($old);
    }
    return $name;
}

/** Restore a backup (the terminal only): the present state is backed up first. */
function acc_backup_restore(string $file): string
{
    $path = is_file($file) ? $file : acc_backup_dir() . '/' . basename($file);
    if (!is_file($path)) {
        throw new RuntimeException("no such backup: $file");
    }
    $before = acc_backup_make('before-restore');
    $zip = new ZipArchive();
    if ($zip->open($path) !== true || $zip->locateName('users.db') === false) {
        throw new RuntimeException('not an accounts backup');
    }
    $tmp = ACC_DIR . '/.restore-' . bin2hex(random_bytes(4));
    @mkdir($tmp, 0700);
    $zip->extractTo($tmp);
    $zip->close();
    foreach (['users.db-wal', 'users.db-shm'] as $f) {
        @unlink(ACC_DIR . '/' . $f);
    }
    rename($tmp . '/users.db', ACC_DIR . '/users.db');
    @chmod(ACC_DIR . '/users.db', 0600);
    foreach (glob($tmp . '/uploads/*') ?: [] as $f) {
        rename($f, ACC_DIR . '/uploads/' . basename($f));
    }
    @rmdir($tmp . '/uploads');
    @unlink($tmp . '/README.txt');
    @rmdir($tmp);
    return $before;
}

function acc_send_file(string $path, string $name, string $type = 'application/zip'): never
{
    while (ob_get_level()) {
        ob_end_clean();
    }
    header('Content-Type: ' . $type);
    header('Content-Length: ' . filesize($path));
    header('Content-Disposition: attachment; filename="' . str_replace(['"', "\r", "\n"], '', $name) . '"');
    header('Cache-Control: private, no-store');
    readfile($path);
    exit;
}

// ------------------------------------------------------------------------------------------------- exports

function acc_csv_line(array $row): string
{
    $out = [];
    foreach ($row as $v) {
        $v = (string) $v;
        $out[] = preg_match('/[",\r\n]/', $v) ? '"' . str_replace('"', '""', $v) . '"' : $v;
    }
    return implode(',', $out) . "\r\n";
}

/** Users, messages, translations and the log: CSV or JSON, one file each, in one zip. No password hashes, no secrets. */
function acc_export_accounts(string $format): string
{
    $sets = [
        'users' => 'SELECT id, username, email, verified_at, role, display_name, languages, country, city, about, website, ui_lang, notify,
                    blocked AS deactivated, banned_until, ban_reason, deleted_at, created_at, last_seen, totp_on FROM users ORDER BY id',
        'messages' => 'SELECT m.id, f.username AS from_user, t.username AS to_user, m.subject, m.body, m.created_at, m.read_at
                       FROM messages m JOIN users f ON f.id = m.from_id JOIN users t ON t.id = m.to_id ORDER BY m.id',
        'translations' => 'SELECT tr.id, u.username, tr.book_key, tr.book_title, tr.scope, tr.part, tr.language, tr.translator, tr.rights,
                           tr.notes, tr.file_name, tr.file_size, tr.link, tr.status, tr.admin_note, tr.created_at, tr.updated_at
                           FROM translations tr JOIN users u ON u.id = tr.user_id ORDER BY tr.id',
        'log' => 'SELECT id, at, actor, action, target, detail FROM audit ORDER BY id',
    ];
    $tmp = sys_get_temp_dir() . '/isnady-export-' . bin2hex(random_bytes(6)) . '.zip';
    $zip = new ZipArchive();
    $zip->open($tmp, ZipArchive::CREATE | ZipArchive::OVERWRITE);
    foreach ($sets as $name => $sql) {
        $rows = aq($sql);
        if ($format === 'json') {
            $zip->addFromString("$name.json", json_encode($rows, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
        } else {
            $csv = "\xEF\xBB\xBF" . ($rows ? acc_csv_line(array_keys($rows[0])) : '');
            foreach ($rows as $r) {
                $csv .= acc_csv_line($r);
            }
            $zip->addFromString("$name.csv", $csv);
        }
    }
    $zip->close();
    return $tmp;
}

/** The hadith of the library as chosen: each hadith with its texts in the languages asked, its chains and grades. */
function acc_hadith_rows(array $books, int $from, int $to, array $langs, bool $chains, bool $grades): Generator
{
    $cols = q('SELECT id, key, name FROM collections ORDER BY id');
    if ($books) {
        $cols = array_values(array_filter($cols, fn ($c) => in_array($c['key'], $books, true)));
    }
    $range = count($cols) === 1 && ($from > 0 || $to > 0);
    $in = implode(',', array_fill(0, count($langs), '?'));
    foreach ($cols as $c) {
        $where = 'h.collection_id = ?';
        $p = [$c['id']];
        if ($range) {
            if ($from > 0) {
                $where .= ' AND h.number_sort >= ?';
                $p[] = $from;
            }
            if ($to > 0) {
                $where .= ' AND h.number_sort < ?';
                $p[] = $to + 1;
            }
        }
        $texts = [];
        foreach (q("SELECT t.hadith_id, e.language, e.author, t.text FROM texts t JOIN editions e ON e.id = t.edition_id
                    JOIN hadiths h ON h.id = t.hadith_id WHERE $where AND e.language IN ($in) ORDER BY e.language = 'Arabic' DESC, e.id",
                   array_merge($p, $langs)) as $t) {
            $texts[$t['hadith_id']][] = ['lang' => acc_lang_code((string) $t['language']), 'author' => (string) $t['author'], 'text' => $t['text']];
        }
        $isn = [];
        if ($chains) {
            foreach (q("SELECT i.id, i.hadith_id, i.ordinal, i.raw_text, i.ends_with FROM isnads i JOIN hadiths h ON h.id = i.hadith_id
                        WHERE $where ORDER BY i.hadith_id, i.ordinal", $p) as $i) {
                $isn[$i['hadith_id']][$i['id']] = ['chain' => (string) $i['raw_text'], 'reaches' => (string) $i['ends_with'], 'narrators' => []];
            }
            foreach (q("SELECT i.hadith_id, l.isnad_id, l.position, l.raw_name, l.transmission, p.name_ar, p.name_latin, p.death_year_ah
                        FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id JOIN hadiths h ON h.id = i.hadith_id
                        LEFT JOIN persons p ON p.id = l.person_id WHERE $where ORDER BY l.isnad_id, l.position", $p) as $l) {
                if (isset($isn[$l['hadith_id']][$l['isnad_id']])) {
                    $isn[$l['hadith_id']][$l['isnad_id']]['narrators'][] = array_filter(['as_written' => $l['raw_name'],
                        'name' => $l['name_ar'], 'name_latin' => $l['name_latin'], 'died_ah' => $l['death_year_ah'], 'heard' => $l['transmission']],
                        fn ($v) => $v !== null && $v !== '');
                }
            }
        }
        $gr = [];
        if ($grades) {
            foreach (q("SELECT g.hadith_id, g.grader_name, g.grade FROM grades g JOIN hadiths h ON h.id = g.hadith_id WHERE $where", $p) as $g) {
                $gr[$g['hadith_id']][] = ['by' => $g['grader_name'], 'grade' => $g['grade']];
            }
        }
        foreach (q("SELECT h.id, h.number FROM hadiths h WHERE $where ORDER BY h.number_sort, h.id", $p) as $hd) {
            if (empty($texts[$hd['id']])) {
                continue;
            }
            $row = ['book' => $c['key'], 'book_name' => $c['name'], 'number' => $hd['number'], 'texts' => $texts[$hd['id']]];
            if ($chains) {
                $row['chains'] = array_values($isn[$hd['id']] ?? []);
            }
            if ($grades) {
                $row['grades'] = $gr[$hd['id']] ?? [];
            }
            yield $row;
        }
        unset($texts, $isn, $gr);
    }
}

function acc_flat(array $r, array $langs, bool $chains, bool $grades): array
{
    $out = ['book' => $r['book'], 'book_name' => $r['book_name'], 'number' => $r['number']];
    foreach ($langs as $name) {
        $l = acc_lang_code($name);
        $out['text_' . $l] = implode("\n\n", array_map(fn ($t) => $t['text'], array_filter($r['texts'], fn ($t) => $t['lang'] === $l)));
    }
    if ($chains) {
        $out['chains'] = implode("\n", array_map(fn ($c) => $c['chain'] !== '' ? $c['chain'] : implode(' ← ', array_map(fn ($n) => $n['as_written'], $c['narrators'])), $r['chains']));
    }
    if ($grades) {
        $out['grades'] = implode('; ', array_map(fn ($g) => $g['by'] . ': ' . $g['grade'], $r['grades']));
    }
    return $out;
}

function acc_xml(string $s): string
{
    return htmlspecialchars(preg_replace('/[^\x{9}\x{A}\x{D}\x{20}-\x{D7FF}\x{E000}-\x{FFFD}]/u', '', $s), ENT_XML1 | ENT_QUOTES, 'UTF-8');
}

function acc_xlsx_col(int $i): string
{
    $s = '';
    for ($i++; $i > 0; $i = intdiv($i - 1, 26)) {
        $s = chr(65 + ($i - 1) % 26) . $s;
    }
    return $s;
}

/** Write the export in the format asked; returns the zip's path and the number of hadith. */
function acc_export_hadith(array $books, int $from, int $to, array $langs, bool $chains, bool $grades, string $format): array
{
    @set_time_limit(0);
    @ini_set('memory_limit', '1024M');
    $base = sys_get_temp_dir() . '/isnady-hadith-' . bin2hex(random_bytes(6));
    $data = $base . '.' . ($format === 'sqlite' ? 'sqlite' : ($format === 'tei' ? 'xml' : $format));
    $n = 0;
    $rows = acc_hadith_rows($books, $from, $to, $langs, $chains, $grades);
    if ($format === 'sqlite') {
        $o = new PDO('sqlite:' . $data, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
        $o->exec('PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF;
            CREATE TABLE hadith (id INTEGER PRIMARY KEY, book TEXT, book_name TEXT, number TEXT);
            CREATE TABLE texts (hadith_id INTEGER, lang TEXT, author TEXT, text TEXT);
            CREATE TABLE chains (id INTEGER PRIMARY KEY, hadith_id INTEGER, chain TEXT, reaches TEXT);
            CREATE TABLE narrators (chain_id INTEGER, position INTEGER, as_written TEXT, name TEXT, name_latin TEXT, died_ah INTEGER, heard TEXT);
            CREATE TABLE grades (hadith_id INTEGER, grader TEXT, grade TEXT);');
        $o->beginTransaction();
        $ih = $o->prepare('INSERT INTO hadith(book, book_name, number) VALUES (?, ?, ?)');
        $it = $o->prepare('INSERT INTO texts VALUES (?, ?, ?, ?)');
        $ic = $o->prepare('INSERT INTO chains(hadith_id, chain, reaches) VALUES (?, ?, ?)');
        $in = $o->prepare('INSERT INTO narrators VALUES (?, ?, ?, ?, ?, ?, ?)');
        $ig = $o->prepare('INSERT INTO grades VALUES (?, ?, ?)');
        foreach ($rows as $r) {
            $ih->execute([$r['book'], $r['book_name'], $r['number']]);
            $hid = (int) $o->lastInsertId();
            foreach ($r['texts'] as $t) {
                $it->execute([$hid, $t['lang'], $t['author'], $t['text']]);
            }
            foreach ($r['chains'] ?? [] as $c) {
                $ic->execute([$hid, $c['chain'], $c['reaches']]);
                $cid = (int) $o->lastInsertId();
                foreach ($c['narrators'] as $i => $nr) {
                    $in->execute([$cid, $i + 1, $nr['as_written'] ?? '', $nr['name'] ?? null, $nr['name_latin'] ?? null, $nr['died_ah'] ?? null, $nr['heard'] ?? null]);
                }
            }
            foreach ($r['grades'] ?? [] as $g) {
                $ig->execute([$hid, $g['by'], $g['grade']]);
            }
            $n++;
        }
        $o->commit();
        $o = null;
    } elseif ($format === 'xlsx') {
        $sheet = $base . '.sheet.xml';
        $f = fopen($sheet, 'w');
        $head = null;
        $ri = 0;
        foreach ($rows as $r) {
            $flat = acc_flat($r, $langs, $chains, $grades);
            if ($head === null) {
                $head = array_keys($flat);
                fwrite($f, '<row r="1">');
                foreach ($head as $i => $k) {
                    fwrite($f, '<c r="' . acc_xlsx_col($i) . '1" t="inlineStr"><is><t>' . acc_xml($k) . '</t></is></c>');
                }
                fwrite($f, '</row>');
                $ri = 1;
            }
            $ri++;
            fwrite($f, '<row r="' . $ri . '">');
            foreach (array_values($flat) as $i => $v) {
                fwrite($f, '<c r="' . acc_xlsx_col($i) . $ri . '" t="inlineStr"><is><t xml:space="preserve">' . acc_xml(mb_substr((string) $v, 0, 32000)) . '</t></is></c>');
            }
            fwrite($f, '</row>');
            $n++;
            if ($ri >= 1048575) {
                break;
            }
        }
        fclose($f);
        $x = new ZipArchive();
        $x->open($data, ZipArchive::CREATE | ZipArchive::OVERWRITE);
        $x->addFromString('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>');
        $x->addFromString('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
        $x->addFromString('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="hadith" sheetId="1" r:id="rId1"/></sheets></workbook>');
        $x->addFromString('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>');
        $x->addFromString('xl/worksheets/sheet1.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' . file_get_contents($sheet) . '</sheetData></worksheet>');
        $x->close();
        @unlink($sheet);
    } else {
        $f = fopen($data, 'w');
        if ($format === 'json') {
            fwrite($f, "[\n");
        } elseif ($format === 'csv') {
            fwrite($f, "\xEF\xBB\xBF");
        } elseif ($format === 'tei') {
            fwrite($f, '<?xml version="1.0" encoding="UTF-8"?>' . "\n" . '<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><fileDesc><titleStmt><title>isnady — hadith</title></titleStmt>'
                . '<publicationStmt><publisher>Kotan Tech · isnady.net</publisher><date>' . date('Y-m-d') . '</date></publicationStmt>'
                . '<sourceDesc><p>Exported from the isnady library (isnady-data).</p></sourceDesc></fileDesc></teiHeader><text><body>' . "\n");
        }
        $book = null;
        foreach ($rows as $r) {
            if ($format === 'jsonl') {
                fwrite($f, json_encode($r, JSON_UNESCAPED_UNICODE) . "\n");
            } elseif ($format === 'json') {
                fwrite($f, ($n ? ",\n" : '') . json_encode($r, JSON_UNESCAPED_UNICODE));
            } elseif ($format === 'csv') {
                $flat = acc_flat($r, $langs, $chains, $grades);
                if (!$n) {
                    fwrite($f, acc_csv_line(array_keys($flat)));
                }
                fwrite($f, acc_csv_line($flat));
            } else {
                if ($book !== $r['book']) {
                    fwrite($f, ($book !== null ? "</div>\n" : '') . '<div type="book" n="' . acc_xml($r['book']) . '"><head>' . acc_xml($r['book_name']) . "</head>\n");
                    $book = $r['book'];
                }
                $x = '<div type="hadith" n="' . acc_xml($r['number']) . '">';
                foreach ($r['chains'] ?? [] as $c) {
                    $x .= '<note type="isnad">' . acc_xml($c['chain']);
                    foreach ($c['narrators'] as $nr) {
                        $x .= '<persName' . (isset($nr['name']) ? ' key="' . acc_xml($nr['name']) . '"' : '') . '>' . acc_xml($nr['as_written'] ?? '') . '</persName>';
                    }
                    $x .= '</note>';
                }
                foreach ($r['texts'] as $t) {
                    $x .= '<ab xml:lang="' . acc_xml($t['lang']) . '"' . ($t['author'] !== '' ? ' resp="' . acc_xml($t['author']) . '"' : '') . '>' . acc_xml($t['text']) . '</ab>';
                }
                foreach ($r['grades'] ?? [] as $g) {
                    $x .= '<note type="grade" resp="' . acc_xml($g['by']) . '">' . acc_xml($g['grade']) . '</note>';
                }
                fwrite($f, $x . "</div>\n");
            }
            $n++;
        }
        if ($format === 'json') {
            fwrite($f, "\n]\n");
        } elseif ($format === 'tei') {
            fwrite($f, ($book !== null ? "</div>\n" : '') . "</body></text></TEI>\n");
        }
        fclose($f);
    }
    $zipPath = $base . '.zip';
    $z = new ZipArchive();
    $z->open($zipPath, ZipArchive::CREATE | ZipArchive::OVERWRITE);
    $z->addFile($data, 'isnady-hadith.' . pathinfo($data, PATHINFO_EXTENSION));
    $z->addFromString('README.txt', "isnady — hadith export\n" . date('r') . "\nBooks: " . ($books ? implode(', ', $books) : 'all')
        . ($from || $to ? "\nNumbers: " . ($from ?: '…') . '–' . ($to ?: '…') : '') . "\nLanguages: " . implode(', ', $langs)
        . "\nChains: " . ($chains ? 'yes' : 'no') . "\nGrades: " . ($grades ? 'yes' : 'no') . "\nHadith: $n\n"
        . "\nSource: the isnady library (github.com/kotan-tech/isnady-data); each book's licence as in the apps (Licences).\n");
    $z->close();
    @unlink($data);
    return [$zipPath, $n];
}

// ------------------------------------------------------------------------------------------------- the panel

function acc_page_admin(array $rest): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    if (!acc_staff($me)) {
        http_response_code(403);
        return acc_shell(at('admin'), '<p class="acc-note bad">' . h(at('a_only')) . '</p>', 'admin');
    }
    // staff without the two-step sign-in: set it up first (0.0.34)
    if (!(int) $me['totp_on']) {
        acc_flash(at('a_need_mfa'), 'warn');
        return acc_redirect('/account/mfa');
    }
    acc_purge_bin();
    $sec = $rest[0] ?? '';
    $here = '/admin' . ($sec !== '' ? '/' . $sec : '') . (isset($rest[1]) ? '/' . $rest[1] : '');
    $again = fn () => acc_redirect('/signin/code?again=1&next=' . rawurlencode($here . (!empty($_SERVER['QUERY_STRING']) ? '?' . $_SERVER['QUERY_STRING'] : '')));

    // downloads
    if ($sec === 'file' && isset($rest[1]) && acc_can('translations')) {
        $t = aq1('SELECT * FROM translations WHERE id = ?', [(int) $rest[1]]);
        $path = $t ? ACC_DIR . '/uploads/' . basename($t['file_path']) : '';
        if ($t && $t['file_path'] !== '' && is_file($path)) {
            acc_send_file($path, $t['file_name'], 'application/octet-stream');
        }
        return acc_shell(at('admin'), '<p class="acc-note bad">404</p>', 'admin');
    }
    if ($sec === 'backups' && ($rest[1] ?? '') === 'get' && acc_can('*')) {
        if (!acc_fresh()) {
            return $again();
        }
        $f = basename((string) ($_GET['f'] ?? ''));
        $path = acc_backup_dir() . '/' . $f;
        if (preg_match('/^accounts-[\w-]+\.zip$/', $f) && is_file($path)) {
            acc_log('backup.download', null, $f);
            acc_send_file($path, $f);
        }
        return acc_redirect('/admin/backups');
    }

    if (acc_post_ok()) {
        $out = acc_admin_post($me, $sec, $rest);
        if ($out === 'again') {
            return $again();
        }
        if (is_array($out)) {
            return $out;
        }
        return acc_redirect($out ?: $here);
    }

    $tabs = ['' => ['a_overview', 'overview'], 'users' => ['a_users', 'users'], 'messages' => ['a_messages', 'messages'],
             'translations' => ['a_translations', 'translations'], 'export' => ['a_export', 'export'], 'backups' => ['a_backups', '*'],
             'reserved' => ['a_reserved', 'reserved'], 'mail' => ['a_mail', 'mail'], 'log' => ['a_log', 'log']];
    $active = $sec === 'user' ? 'users' : $sec;
    if (!isset($tabs[$active]) || !acc_can($tabs[$active][1], $me)) {
        $active = '';
        $sec = '';
    }
    $nav = '<nav class="acc-tabs">';
    foreach ($tabs as $k => [$label, $perm]) {
        if (acc_can($perm, $me)) {
            $nav .= '<a href="/admin' . ($k !== '' ? '/' . $k : '') . '"' . ($active === $k ? ' aria-current="page"' : '') . '>' . h(at($label)) . '</a>';
        }
    }
    $nav .= '</nav>';
    $head = '<div class="acc-adm-head"><h1>' . h(at('admin')) . '</h1><span class="acc-pill role-' . h($me['role']) . '">' . h(acc_role_name($me['role'])) . '</span></div>';
    $body = match ($sec) {
        'users' => acc_admin_users(),
        'user' => acc_admin_user($me, (int) ($rest[1] ?? 0)),
        'messages' => acc_admin_messages(),
        'translations' => acc_admin_translations(),
        'export' => acc_admin_export(),
        'backups' => acc_admin_backups(),
        'reserved' => acc_admin_reserved(),
        'mail' => acc_admin_mail(),
        'log' => acc_admin_log(),
        default => acc_admin_overview(),
    };
    return acc_shell(at('admin'), $head . $nav . $body, 'admin');
}

function acc_hidden(array $kv): string
{
    $s = acc_field();
    foreach ($kv as $k => $v) {
        $s .= '<input type="hidden" name="' . h($k) . '" value="' . h((string) $v) . '">';
    }
    return $s;
}

/** Every change made in the panel: returns where to go next, 'again' when the code must be asked again first, or a
 *  page (a download). */
function acc_admin_post(array $me, string $sec, array $rest)
{
    $do = (string) ($_POST['do'] ?? '');
    $weighty = ['role', 'purge', 'mfa_reset', 'backup', 'backup_del', 'export_accounts', 'export_hadith'];
    if (in_array($do, $weighty, true) && !acc_fresh()) {
        return 'again';
    }
    // actions on one user
    if (isset($_POST['uid'])) {
        $u = aq1('SELECT * FROM users WHERE id = ?', [(int) $_POST['uid']]);
        if (!$u) {
            return '/admin/users';
        }
        $back = '/admin/user/' . $u['id'];
        $limit = ['deactivate', 'activate', 'ban', 'unban', 'end_sessions'];
        $ok = acc_outranks($me, $u) && (acc_can('users.manage', $me) || (acc_can('users.limit', $me) && in_array($do, $limit, true)));
        if ($do === 'role' || $do === 'purge') {
            $ok = $me['role'] === 'super' && $u['role'] !== 'super' && (int) $u['id'] !== (int) $me['id'];
        }
        if ($do === 'mfa_reset' && $u['role'] !== 'user') {
            $ok = $ok && $me['role'] === 'super';
        }
        if (!$ok) {
            acc_flash(at('a_cannot'), 'bad');
            return $back;
        }
        switch ($do) {
            case 'reset':
                $raw = acc_token((int) $u['id'], 'reset', 60 * 60);
                acc_mail_in($u, 'mail_reset', ['u' => $u['username'], 'm' => 60, 'link' => acc_abs('/auth/' . $raw)]);
                acc_log('user.reset_link', $u);
                acc_flash(at('a_reset_sent'));
                break;
            case 'deactivate':
            case 'activate':
                ax('UPDATE users SET blocked = ? WHERE id = ?', [$do === 'deactivate' ? 1 : 0, $u['id']]);
                if ($do === 'deactivate') {
                    acc_sessions_end((int) $u['id']);
                }
                acc_log('user.' . $do, $u);
                acc_flash(at('a_done'));
                break;
            case 'ban':
                $days = (int) ($_POST['days'] ?? 7);
                $until = $days <= 0 ? -1 : time() + $days * 86400;
                $why = mb_substr(trim((string) ($_POST['reason'] ?? '')), 0, 300);
                ax('UPDATE users SET banned_until = ?, ban_reason = ? WHERE id = ?', [$until, $why, $u['id']]);
                acc_sessions_end((int) $u['id']);
                acc_log('user.ban', $u, ($days <= 0 ? 'forever' : $days . ' days') . ($why !== '' ? ': ' . $why : ''));
                acc_flash(at('a_done'));
                break;
            case 'unban':
                ax("UPDATE users SET banned_until = 0, ban_reason = '' WHERE id = ?", [$u['id']]);
                acc_log('user.unban', $u);
                acc_flash(at('a_done'));
                break;
            case 'rename':
                $new = strtolower(trim((string) ($_POST['username'] ?? '')));
                if (!acc_username_ok($new)) {
                    acc_flash(at('u_rule'), 'bad');
                } elseif (acc_reserved($new) || aq1('SELECT 1 FROM users WHERE username = ? AND id != ?', [$new, $u['id']])) {
                    acc_flash(at('u_taken'), 'bad');
                } else {
                    ax('UPDATE users SET username = ? WHERE id = ?', [$new, $u['id']]);
                    ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$u['username']]);
                    acc_log('user.rename', array_merge($u, ['username' => $new]), $u['username'] . ' → ' . $new);
                    acc_flash(at('a_done'));
                }
                break;
            case 'email':
                $e = trim((string) ($_POST['email'] ?? ''));
                if (!filter_var($e, FILTER_VALIDATE_EMAIL)) {
                    acc_flash(at('e_bad'), 'bad');
                } elseif (aq1('SELECT 1 FROM users WHERE email = ? AND id != ?', [$e, $u['id']])) {
                    acc_flash(at('e_taken'), 'bad');
                } else {
                    ax('UPDATE users SET email = ?, verified_at = NULL WHERE id = ?', [$e, $u['id']]);
                    acc_send_verify(array_merge($u, ['email' => $e]));
                    acc_log('user.email', $u, $u['email'] . ' → ' . $e);
                    acc_flash(at('a_done'));
                }
                break;
            case 'end_sessions':
                acc_sessions_end((int) $u['id']);
                acc_log('user.sign_out', $u);
                acc_flash(at('a_done'));
                break;
            case 'mfa_reset':
                ax("UPDATE users SET totp_on = 0, totp_secret = '', recovery = '[]' WHERE id = ?", [$u['id']]);
                acc_sessions_end((int) $u['id']);
                acc_log('user.mfa_reset', $u);
                acc_flash(at('a_done'));
                break;
            case 'delete':
                if (strtolower(trim((string) ($_POST['confirm'] ?? ''))) !== strtolower($u['username'])) {
                    acc_flash(at('a_confirm'), 'bad');
                    break;
                }
                ax('UPDATE users SET deleted_at = ? WHERE id = ?', [time(), $u['id']]);
                acc_sessions_end((int) $u['id']);
                acc_log('user.delete', $u);
                acc_flash(at('a_done'));
                break;
            case 'restore':
                ax('UPDATE users SET deleted_at = 0 WHERE id = ?', [$u['id']]);
                acc_log('user.restore', $u);
                acc_flash(at('a_done'));
                break;
            case 'purge':
                if (strtolower(trim((string) ($_POST['confirm'] ?? ''))) !== strtolower($u['username'])) {
                    acc_flash(at('a_confirm'), 'bad');
                    break;
                }
                acc_log('user.purge', $u);
                acc_purge_bin((int) $u['id']);
                acc_flash(at('a_done'));
                return '/admin/users?s=bin';
            case 'role':
                $role = (string) ($_POST['role'] ?? 'user');
                if (!in_array($role, ['user', 'moderator', 'editor', 'admin'], true)) {
                    break;
                }
                ax('UPDATE users SET role = ? WHERE id = ?', [$role, $u['id']]);
                acc_log('user.role', $u, $u['role'] . ' → ' . $role);
                acc_flash(at('a_done'));
                break;
        }
        return $back;
    }
    switch ($do) {
        case 'status':
            if (!acc_can('translations', $me)) {
                break;
            }
            $t = aq1('SELECT * FROM translations WHERE id = ?', [(int) ($_POST['id'] ?? 0)]);
            $st = (string) ($_POST['status'] ?? '');
            if ($t && in_array($st, ['received', 'reviewing', 'accepted', 'rejected'], true)) {
                $note = mb_substr(trim((string) ($_POST['note'] ?? '')), 0, 2000);
                ax('UPDATE translations SET status = ?, admin_note = ?, updated_at = ? WHERE id = ?', [$st, $note, time(), $t['id']]);
                $u = aq1('SELECT * FROM users WHERE id = ?', [$t['user_id']]);
                if ($u && ($st !== $t['status'] || $note !== $t['admin_note'])) {
                    $GLOBALS['ACC_FORCE_LANG'] = in_array($u['ui_lang'], ['ar', 'tr', 'en'], true) ? $u['ui_lang'] : 'en';
                    $label = acc_say('st_' . $st, []);
                    unset($GLOBALS['ACC_FORCE_LANG']);
                    acc_mail_in($u, 'mail_tr', ['u' => $u['username'], 'book' => $t['book_title'], 'status' => $label,
                                                'note' => $note !== '' ? "\n" . $note . "\n" : '', 'link' => acc_abs('/translations')]);
                    acc_log('translation.status', $u, $t['book_title'] . ': ' . $st);
                }
            }
            break;
        case 'reserve':
            $name = strtolower(trim((string) ($_POST['name'] ?? '')));
            if (acc_can('reserved', $me) && acc_username_ok($name)) {
                ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$name]);
                acc_log('reserved.add', null, $name);
            }
            break;
        case 'unreserve':
            if (acc_can('reserved', $me)) {
                ax('DELETE FROM reserved WHERE name = ?', [(string) ($_POST['name'] ?? '')]);
                acc_log('reserved.remove', null, (string) ($_POST['name'] ?? ''));
            }
            break;
        case 'test':
            if (acc_can('mail', $me)) {
                $ok = acc_mail($me['email'], 'isnady: test', "Salam,\n\nThe e-mail of isnady.net works.\n\n" . date('r'));
                acc_flash($ok ? at('sent') : 'SMTP ✗', $ok ? 'ok' : 'bad');
            }
            break;
        case 'backup':
            if (acc_can('*', $me)) {
                $f = acc_backup_make();
                acc_log('backup.make', null, $f);
                acc_flash(at('a_backup_made', ['f' => $f]));
            }
            break;
        case 'backup_del':
            $f = basename((string) ($_POST['f'] ?? ''));
            if (acc_can('*', $me) && preg_match('/^accounts-[\w-]+\.zip$/', $f)) {
                @unlink(acc_backup_dir() . '/' . $f);
                acc_log('backup.delete', null, $f);
            }
            break;
        case 'export_accounts':
            if (acc_can('export', $me)) {
                $fmt = ($_POST['format'] ?? '') === 'json' ? 'json' : 'csv';
                $tmp = acc_export_accounts($fmt);
                acc_log('export.accounts', null, $fmt);
                register_shutdown_function(fn () => @unlink($tmp));
                acc_send_file($tmp, 'isnady-accounts-' . date('Ymd') . '-' . $fmt . '.zip');
            }
            break;
        case 'export_hadith':
            if (acc_can('export', $me) && function_exists('db') && db()) {
                $books = array_values(array_filter((array) ($_POST['books'] ?? []), 'is_string'));
                $langs = array_values(array_filter((array) ($_POST['langs'] ?? ['Arabic']), fn ($l) => is_string($l) && preg_match('/^[A-Za-z ]{2,30}$/', $l)));
                if (!$langs) {
                    $langs = ['Arabic'];
                }
                $fmt = in_array($_POST['format'] ?? '', ['json', 'jsonl', 'csv', 'xlsx', 'sqlite', 'tei'], true) ? $_POST['format'] : 'jsonl';
                session_write_close();
                [$zip, $n] = acc_export_hadith($books, max(0, (int) ($_POST['from'] ?? 0)), max(0, (int) ($_POST['to'] ?? 0)), $langs,
                                               !empty($_POST['chains']), !empty($_POST['grades']), $fmt);
                if (!$n) {
                    @unlink($zip);
                    acc_session();
                    acc_flash(at('a_x_empty'), 'warn');
                    return '/admin/export';
                }
                acc_session();
                acc_log('export.hadith', null, ($books ? implode(',', $books) : 'all') . ' · ' . implode(',', $langs) . ' · ' . $fmt . ' · ' . $n);
                register_shutdown_function(fn () => @unlink($zip));
                acc_send_file($zip, 'isnady-hadith-' . ($books && count($books) === 1 ? $books[0] : 'library') . '-' . $fmt . '.zip');
            }
            break;
    }
    return '';
}

function acc_admin_overview(): string
{
    $n = fn (string $sql, array $p = []) => (int) (aq1($sql, $p)['n'] ?? 0);
    $staff = "SELECT id FROM users WHERE role != 'user'";
    $cards = [
        [at('a_total'), $n('SELECT COUNT(*) AS n FROM users WHERE deleted_at = 0'), '/admin/users'],
        [at('a_verified'), $n('SELECT COUNT(*) AS n FROM users WHERE verified_at IS NOT NULL AND deleted_at = 0'), '/admin/users'],
        [at('a_online'), $n('SELECT COUNT(*) AS n FROM users WHERE last_seen > ? AND deleted_at = 0', [time() - ACC_ONLINE]), '/admin/users'],
        [at('a_week'), $n('SELECT COUNT(*) AS n FROM users WHERE created_at > ?', [time() - 7 * 86400]), '/admin/users'],
        [at('a_unread'), $n("SELECT COUNT(*) AS n FROM messages WHERE to_id IN ($staff) AND read_at IS NULL"), acc_can('messages') ? '/admin/messages' : ''],
        [at('a_open'), $n("SELECT COUNT(*) AS n FROM translations WHERE status IN ('received', 'reviewing')"), acc_can('translations') ? '/admin/translations' : ''],
        [at('a_staff_n'), $n("SELECT COUNT(*) AS n FROM users WHERE role != 'user' AND deleted_at = 0"), '/admin/users?s=staff'],
        [at('a_banned_n'), $n('SELECT COUNT(*) AS n FROM users WHERE deleted_at = 0 AND (blocked = 1 OR banned_until = -1 OR banned_until > ?)', [time()]), '/admin/users?s=banned'],
        [at('a_bin_n'), $n('SELECT COUNT(*) AS n FROM users WHERE deleted_at > 0'), '/admin/users?s=bin'],
    ];
    $html = '<div class="acc-stats">';
    foreach ($cards as [$label, $value, $href]) {
        $inner = '<b>' . n($value) . '</b><span>' . h($label) . '</span>';
        $html .= $href !== '' && acc_can('users') ? '<a class="acc-stat" href="' . h($href) . '">' . $inner . '</a>' : '<div class="acc-stat">' . $inner . '</div>';
    }
    $html .= '</div>';
    // sign-ups, day by day, the last thirty days
    $days = [];
    for ($i = 29; $i >= 0; $i--) {
        $days[date('Y-m-d', time() - $i * 86400)] = 0;
    }
    foreach (aq('SELECT created_at FROM users WHERE created_at > ?', [time() - 30 * 86400]) as $r) {
        $d = date('Y-m-d', (int) $r['created_at']);
        if (isset($days[$d])) {
            $days[$d]++;
        }
    }
    $max = max(1, max($days));
    $bars = '';
    foreach ($days as $d => $c) {
        $bars .= '<i style="height:' . max(2, round(100 * $c / $max)) . '%" title="' . h($d . ': ' . $c) . '"></i>';
    }
    $html .= '<section class="acc-card"><h2>' . h(at('a_signups')) . '</h2><div class="acc-spark">' . $bars . '</div></section>';
    $online = aq('SELECT id, username FROM users WHERE last_seen > ? AND deleted_at = 0 ORDER BY last_seen DESC LIMIT 50', [time() - ACC_ONLINE]);
    $html .= '<div class="acc-two"><section class="acc-card"><h2>' . h(at('a_online')) . '</h2>'
           . ($online ? '<p>' . implode(' ', array_map(fn ($u) => '<a class="acc-chip" href="/admin/user/' . (int) $u['id'] . '">' . acc_at($u['username']) . '</a>', $online)) . '</p>' : '<p class="acc-small">—</p>')
           . '</section><section class="acc-card"><h2>' . h(at('a_langs')) . '</h2>';
    $count = [];
    foreach (aq('SELECT languages FROM users WHERE deleted_at = 0') as $u) {
        foreach (json_decode($u['languages'], true) ?: [] as $l) {
            $count[$l] = ($count[$l] ?? 0) + 1;
        }
    }
    arsort($count);
    $mx = $count ? max($count) : 1;
    foreach (array_slice($count, 0, 12, true) as $l => $c) {
        $html .= '<div class="acc-bar"><span>' . h(ACC_LANGS[$l] ?? $l) . '</span><i style="width:' . round(100 * $c / $mx) . '%"></i><b>' . $c . '</b></div>';
    }
    $html .= ($count ? '' : '<p class="acc-small">—</p>') . '</section></div>';
    if (acc_can('log')) {
        $html .= '<section class="acc-card"><div class="acc-head"><h2>' . h(at('a_recent_log')) . '</h2><a class="acc-mini" href="/admin/log">' . h(at('a_log')) . '</a></div>'
               . acc_log_table(aq('SELECT * FROM audit ORDER BY id DESC LIMIT 8')) . '</section>';
    }
    return $html;
}

function acc_admin_users(): string
{
    $q = trim((string) ($_GET['q'] ?? ''));
    $s = (string) ($_GET['s'] ?? '');
    $where = ['1 = 1'];
    $p = [];
    match ($s) {
        'staff' => $where[] = "role != 'user' AND deleted_at = 0",
        'banned' => [$where[] = 'deleted_at = 0 AND (banned_until = -1 OR banned_until > ?)', $p[] = time()],
        'deactivated' => $where[] = 'deleted_at = 0 AND blocked = 1',
        'bin' => $where[] = 'deleted_at > 0',
        'unverified' => $where[] = 'deleted_at = 0 AND verified_at IS NULL',
        default => $where[] = 'deleted_at = 0',
    };
    if ($q !== '') {
        $where[] = '(username LIKE ? OR email LIKE ? OR display_name LIKE ?)';
        array_push($p, "%$q%", "%$q%", "%$q%");
    }
    $rows = aq('SELECT * FROM users WHERE ' . implode(' AND ', $where) . ' ORDER BY created_at DESC LIMIT 300', $p);
    $filters = ['' => 'a_all', 'staff' => 'a_staff', 'banned' => 'a_banned', 'deactivated' => 'a_deactivated', 'unverified' => 'a_unverified', 'bin' => 'a_bin'];
    $html = '<div class="acc-toolbar"><form class="acc-search" method="get" action="/admin/users"><input type="hidden" name="s" value="' . h($s) . '"><input name="q" value="' . h($q) . '" placeholder="' . h(at('a_search')) . '"><button class="acc-mini">⌕</button></form><div class="acc-filters">';
    foreach ($filters as $k => $label) {
        $html .= '<a class="acc-chip' . ($s === $k ? ' on' : '') . '" href="/admin/users' . ($k !== '' ? '?s=' . $k : '') . '">' . h(at($label)) . '</a>';
    }
    $html .= '</div></div><div class="acc-scroll"><table class="acc-table acc-users"><tr><th>' . h(at('username')) . '</th><th>' . h(at('email')) . '</th><th>'
           . h(at('a_u_langs')) . '</th><th>' . h(at('a_joined')) . '</th><th>' . h(at('a_last_seen')) . '</th></tr>';
    foreach ($rows as $u) {
        $langs = implode(', ', array_map(fn ($l) => ACC_LANGS[$l] ?? $l, json_decode($u['languages'], true) ?: []));
        $html .= '<tr' . (acc_state($u) !== '' ? ' class="acc-off"' : '') . '><td><a class="acc-ulink" href="/admin/user/' . (int) $u['id'] . '"><b>' . acc_at($u['username']) . '</b></a>'
               . (acc_online($u) ? ' <span class="acc-dot"></span>' : '') . ' ' . acc_status_pill($u)
               . ($u['display_name'] !== '' ? '<br><small>' . h($u['display_name']) . '</small>' : '') . '</td><td>' . h($u['email']) . '</td><td><small>' . h($langs) . '</small></td><td>'
               . h(acc_when((int) $u['created_at'])) . '</td><td>' . h(acc_when((int) $u['last_seen'])) . '</td></tr>';
    }
    return $html . '</table></div>' . (!$rows ? '<p class="acc-card acc-empty">—</p>' : '');
}

function acc_admin_user(array $me, int $id): string
{
    $u = aq1('SELECT * FROM users WHERE id = ?', [$id]);
    if (!$u) {
        return '<p class="acc-note bad">404</p>';
    }
    $hid = fn (string $do, array $more = []) => acc_hidden(array_merge(['do' => $do, 'uid' => $u['id']], $more));
    $btn = fn (string $do, string $label, string $cls = '') => '<form method="post" class="inline">' . $hid($do) . '<button class="acc-mini ' . $cls . '">' . h($label) . '</button></form>';
    $can = acc_outranks($me, $u);
    $manage = $can && acc_can('users.manage', $me);
    $limit = $can && ($manage || acc_can('users.limit', $me));
    $super = $me['role'] === 'super' && $u['role'] !== 'super' && (int) $u['id'] !== (int) $me['id'];
    $langs = implode(', ', array_map(fn ($l) => ACC_LANGS[$l] ?? $l, json_decode($u['languages'], true) ?: []));
    $nm = (int) (aq1('SELECT COUNT(*) AS n FROM messages WHERE from_id = ? OR to_id = ?', [$u['id'], $u['id']])['n'] ?? 0);
    $nt = (int) (aq1('SELECT COUNT(*) AS n FROM translations WHERE user_id = ?', [$u['id']])['n'] ?? 0);
    $st = acc_state($u);
    $html = '<p class="acc-small"><a href="/admin/users">← ' . h(at('a_users')) . '</a></p>'
          . '<section class="acc-card acc-uhead"><div class="acc-avatar" aria-hidden="true">' . h(mb_strtoupper(mb_substr($u['username'], 0, 1))) . '</div><div><h2>'
          . acc_at($u['username']) . (acc_online($u) ? ' <span class="acc-dot"></span>' : '') . '</h2><p>' . acc_status_pill($u) . '</p>'
          . ($st === 'banned' ? '<p class="acc-small">' . h(acc_state_text($u)) . '</p>' : '')
          . ($st === 'deleted' ? '<p class="acc-small">' . h(at('a_delete_note', ['n' => ACC_BIN_DAYS])) . ' ' . h(acc_when((int) $u['deleted_at'] + ACC_BIN_DAYS * 86400)) . '</p>' : '')
          . '</div><div class="acc-uactions"><a class="acc-mini" href="/messages/@' . h($u['username']) . '">' . h(at('a_message_user')) . '</a></div></section>';
    $info = [[at('email'), h($u['email']) . ($u['verified_at'] ? ' ✓' : ' <small>(' . h(at('a_u_unverified')) . ')</small>')],
             [at('display_name'), h($u['display_name'])], [at('a_u_langs'), h($langs)], [at('country'), h(trim($u['city'] . ', ' . $u['country'], ', '))],
             [at('website'), $u['website'] !== '' ? '<a href="' . h($u['website']) . '" rel="noopener nofollow" target="_blank">' . h($u['website']) . '</a>' : ''],
             [at('a_u_about'), nl2br(h($u['about']))], [at('a_joined'), h(acc_when((int) $u['created_at']))], [at('a_last_seen'), h(acc_when((int) $u['last_seen']))],
             [at('mfa_title'), (int) $u['totp_on'] ? '✓' : '—'], [at('a_actions'), h(at('a_counts', ['m' => $nm, 't' => $nt]))]];
    $dl = '';
    foreach ($info as [$k, $v]) {
        if ($v !== '') {
            $dl .= '<dt>' . h($k) . '</dt><dd>' . $v . '</dd>';
        }
    }
    $html .= '<div class="acc-ugrid"><section class="acc-card"><h2>' . h(at('a_profile')) . '</h2><dl class="acc-dl">' . $dl . '</dl></section><div>';
    if ($limit || $super) {
        $html .= '<section class="acc-card acc-actions"><h2>' . h(at('a_actions')) . '</h2>';
        if ($st === 'deleted') {
            $html .= ($manage ? $btn('restore', at('a_restore')) : '')
                   . ($super ? '<form method="post" class="acc-act">' . $hid('purge') . acc_input('confirm', at('a_confirm'), '', 'text', 'required autocomplete="off"') . '<button class="acc-go danger">' . h(at('a_purge')) . '</button></form>' : '');
        } else {
            $html .= '<div class="acc-act-row">' . ($manage ? $btn('reset', at('a_reset_link')) : '') . $btn('end_sessions', at('a_end_sessions'))
                   . ((int) $u['blocked'] ? $btn('activate', at('a_activate')) : $btn('deactivate', at('a_deactivate'), 'danger'))
                   . ($manage && (int) $u['totp_on'] && ($u['role'] === 'user' || $me['role'] === 'super') ? $btn('mfa_reset', at('a_mfa_reset')) : '') . '</div>';
            // ban
            if ($st === 'banned') {
                $html .= '<div class="acc-act">' . $btn('unban', at('a_unban')) . '</div>';
            } else {
                $opts = '';
                foreach ([1, 7, 30, 90, 365, 0] as $d) {
                    $opts .= '<option value="' . $d . '"' . ($d === 7 ? ' selected' : '') . '>' . h($d ? at('a_days', ['n' => $d]) : at('a_forever')) . '</option>';
                }
                $html .= '<form method="post" class="acc-act"><h3>' . h(at('a_ban')) . '</h3>' . $hid('ban') . '<div class="acc-act-grid"><label class="acc-f"><span>' . h(at('a_ban_for')) . '</span><select name="days">' . $opts . '</select></label>'
                       . acc_input('reason', at('a_reason'), '', 'text', 'maxlength="300"') . '</div><button class="acc-go danger">' . h(at('a_ban')) . '</button></form>';
            }
            if ($manage) {
                $html .= '<form method="post" class="acc-act"><h3>' . h(at('a_rename')) . '</h3>' . $hid('rename') . acc_input('username', at('username'), $u['username'], 'text', 'required pattern="[a-z0-9._\-]{3,24}" autocapitalize="none"')
                       . '<p class="acc-hint">' . h(at('a_rename_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button></form>'
                       . '<form method="post" class="acc-act"><h3>' . h(at('a_email')) . '</h3>' . $hid('email') . acc_input('email', at('email'), $u['email'], 'email', 'required')
                       . '<p class="acc-hint">' . h(at('a_email_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button></form>';
            }
            if ($super) {
                $opts = '';
                foreach (['user', 'moderator', 'editor', 'admin'] as $r) {
                    $opts .= '<option value="' . $r . '"' . ($u['role'] === $r ? ' selected' : '') . '>' . h(acc_role_name($r)) . '</option>';
                }
                $html .= '<form method="post" class="acc-act"><h3>' . h(at('a_set_role')) . '</h3>' . $hid('role') . '<label class="acc-f"><span>' . h(at('a_role')) . '</span><select name="role">' . $opts . '</select></label>'
                       . '<p class="acc-hint">' . h(at('a_role_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button></form>';
            }
            if ($manage) {
                $html .= '<details class="acc-act acc-danger"><summary>' . h(at('a_delete')) . '</summary><form method="post">' . $hid('delete')
                       . '<p class="acc-hint">' . h(at('a_delete_note', ['n' => ACC_BIN_DAYS])) . '</p>' . acc_input('confirm', at('a_confirm'), '', 'text', 'required autocomplete="off"')
                       . '<button class="acc-go danger">' . h(at('a_delete')) . '</button></form></details>';
            }
        }
        $html .= '</section>';
    } else {
        $html .= '<p class="acc-note warn">' . h(at('a_cannot')) . '</p>';
    }
    $html .= '</div></div>';
    // sessions, sign-ins, the log about the user
    $se = aq('SELECT * FROM sessions WHERE user_id = ? ORDER BY last_seen DESC', [$u['id']]);
    $html .= '<div class="acc-two"><section class="acc-card"><h2>' . h(at('sessions')) . '</h2><ul class="acc-sess">';
    foreach ($se as $s) {
        $html .= '<li><span class="acc-who">' . h(acc_agent($s['agent'])) . '</span><span class="acc-when">' . h(acc_when((int) $s['last_seen'])) . '</span></li>';
    }
    $html .= ($se ? '' : '<li class="acc-small">—</li>') . '</ul></section><section class="acc-card"><h2>' . h(at('a_logins')) . '</h2><ul class="acc-sess">';
    $lg = aq('SELECT * FROM logins WHERE user_id = ? ORDER BY id DESC LIMIT 20', [$u['id']]);
    foreach ($lg as $l) {
        $html .= '<li><span class="acc-who"><span class="acc-pill ' . ($l['ok'] ? 'ok' : 'banned') . '">' . h($l['ok'] ? at('a_ok') : at('a_failed')) . '</span> ' . h($l['method']) . ' · ' . h(acc_agent($l['agent']))
               . '</span><span class="acc-when">' . h(acc_when((int) $l['at'])) . '</span></li>';
    }
    $html .= ($lg ? '' : '<li class="acc-small">—</li>') . '</ul></section></div>';
    if (acc_can('log', $me)) {
        $html .= '<section class="acc-card"><h2>' . h(at('a_about_user')) . '</h2>' . acc_log_table(aq('SELECT * FROM audit WHERE target_id = ? OR actor_id = ? ORDER BY id DESC LIMIT 30', [$u['id'], $u['id']])) . '</section>';
    }
    return $html;
}

function acc_admin_messages(): string
{
    $rows = aq("SELECT m.*, f.username AS f_name, t.username AS t_name FROM messages m JOIN users f ON f.id = m.from_id
                JOIN users t ON t.id = m.to_id WHERE m.to_id IN (SELECT id FROM users WHERE role != 'user') ORDER BY m.created_at DESC LIMIT 300");
    if (!$rows) {
        return '<p class="acc-card acc-empty">' . h(at('no_messages')) . '</p>';
    }
    $html = '<ul class="acc-list">';
    foreach ($rows as $m) {
        $html .= '<li><a href="/messages/@' . h($m['f_name']) . '"><span class="acc-who">' . acc_at($m['f_name']) . ' → ' . acc_at($m['t_name'])
               . '</span><span class="acc-subj">' . h($m['subject']) . ' — ' . h(mb_substr($m['body'], 0, 120)) . '</span><span class="acc-when">'
               . h(acc_when((int) $m['created_at'])) . '</span>' . ($m['read_at'] ? '' : '<b class="acc-badge">•</b>') . '</a></li>';
    }
    return $html . '</ul>';
}

function acc_admin_translations(): string
{
    $rows = aq("SELECT t.*, u.username FROM translations t JOIN users u ON u.id = t.user_id ORDER BY
                CASE t.status WHEN 'received' THEN 0 WHEN 'reviewing' THEN 1 ELSE 2 END, t.created_at DESC LIMIT 300");
    if (!$rows) {
        return '<p class="acc-card acc-empty">—</p>';
    }
    $html = '';
    foreach ($rows as $t) {
        $sel = '';
        foreach (['received', 'reviewing', 'accepted', 'rejected'] as $s) {
            $sel .= '<option value="' . $s . '"' . ($t['status'] === $s ? ' selected' : '') . '>' . h(acc_status($s)) . '</option>';
        }
        $html .= '<section class="acc-card acc-tr"><div class="acc-tr-h"><b>' . h($t['book_title']) . '</b> · ' . h(ACC_LANGS[$t['language']] ?? $t['language'])
               . ' · <span class="acc-st ' . h($t['status']) . '">' . h(acc_status($t['status'])) . '</span></div><p class="acc-small">'
               . acc_at($t['username']) . ' · ' . h(acc_when((int) $t['created_at'])) . ' · ' . h($t['scope'] === 'part' ? at('scope_part') . ': ' . $t['part'] : at('scope_all'))
               . ($t['translator'] !== '' ? ' · ' . h(at('translator')) . ': ' . h($t['translator']) : '') . '</p>'
               . ($t['rights'] !== '' ? '<p class="acc-small">' . h(at('rights')) . ': ' . h($t['rights']) . '</p>' : '')
               . ($t['notes'] !== '' ? '<p>' . nl2br(h($t['notes'])) . '</p>' : '')
               . '<p>' . ($t['file_path'] !== '' ? '<a class="acc-mini" href="/admin/file/' . (int) $t['id'] . '">' . h(at('a_download')) . ': ' . h($t['file_name'])
                   . ' (' . n(round($t['file_size'] / 1024)) . ' KB)</a>' : '') . ($t['link'] !== '' ? ' <a href="' . h($t['link']) . '" rel="noopener nofollow" target="_blank">' . h($t['link']) . '</a>' : '')
               . ' <a class="acc-mini" href="/messages/@' . h($t['username']) . '">' . h(at('a_message_user')) . '</a></p>'
               . '<form method="post" class="acc-tr-f">' . acc_hidden(['do' => 'status', 'id' => $t['id']])
               . '<select name="status">' . $sel . '</select><input name="note" value="' . h($t['admin_note']) . '" placeholder="' . h(at('a_note')) . '">'
               . '<button class="acc-mini">' . h(at('save')) . '</button></form></section>';
    }
    return $html;
}

function acc_admin_export(): string
{
    $html = '<section class="acc-card"><h2>' . h(at('a_x_users')) . '</h2><form method="post" class="acc-row">' . acc_hidden(['do' => 'export_accounts'])
          . '<label class="acc-f"><span>' . h(at('a_x_format')) . '</span><select name="format"><option value="csv">CSV</option><option value="json">JSON</option></select></label>'
          . '<button class="acc-go">' . h(at('a_x_go')) . '</button></form></section>';
    if (!function_exists('db') || !db()) {
        return $html . '<p class="acc-note warn">' . h(at('a_x_nodb')) . '</p>';
    }
    $books = '';
    foreach (q('SELECT key, name, tradition FROM collections ORDER BY tradition = \'sunni\' DESC, tradition = \'shia\' DESC, name') as $b) {
        $books .= '<label class="acc-lang"><input type="checkbox" name="books[]" value="' . h($b['key']) . '"> ' . h($b['name']) . '</label>';
    }
    $langs = '';
    $have = array_column(q("SELECT language, COUNT(*) AS c FROM editions WHERE language IS NOT NULL AND language != '' GROUP BY language
                            ORDER BY language = 'Arabic' DESC, language = 'Turkish' DESC, language = 'English' DESC, c DESC"), 'language');
    foreach ($have as $l) {
        $code = acc_lang_code($l);
        $langs .= '<label class="acc-lang"><input type="checkbox" name="langs[]" value="' . h($l) . '"' . (in_array($code, ['ar', lang()], true) ? ' checked' : '') . '> <span lang="' . h($code) . '">' . h(ACC_LANGS[$code] ?? $l) . '</span></label>';
    }
    $fmts = ['jsonl' => 'JSONL', 'json' => 'JSON', 'csv' => 'CSV', 'xlsx' => 'XLSX', 'sqlite' => 'SQLite', 'tei' => 'TEI XML'];
    $fo = '';
    foreach ($fmts as $k => $v) {
        $fo .= '<label class="acc-lang"><input type="radio" name="format" value="' . $k . '"' . ($k === 'jsonl' ? ' checked' : '') . '> ' . $v . '</label>';
    }
    return $html . '<form class="acc-card" method="post">' . acc_hidden(['do' => 'export_hadith']) . '<h2>' . h(at('a_x_hadith')) . '</h2><p class="acc-lead">' . h(at('a_x_hadith_lead')) . '</p>'
         . '<fieldset class="acc-langs acc-books"><legend>' . h(at('a_x_books')) . '</legend>' . $books . '</fieldset>'
         . '<div class="acc-grid">' . acc_input('from', at('a_x_from'), '', 'number', 'min="0"') . acc_input('to', at('a_x_to'), '', 'number', 'min="0"') . '</div><p class="acc-hint">' . h(at('a_x_range_note')) . '</p>'
         . '<fieldset class="acc-langs"><legend>' . h(at('a_x_langs')) . '</legend>' . $langs . '</fieldset>'
         . '<fieldset class="acc-langs"><legend>' . h(at('a_x_include')) . '</legend><label class="acc-lang"><input type="checkbox" name="chains" value="1" checked> ' . h(at('a_x_chains')) . '</label><label class="acc-lang"><input type="checkbox" name="grades" value="1" checked> ' . h(at('a_x_grades')) . '</label></fieldset>'
         . '<fieldset class="acc-langs"><legend>' . h(at('a_x_format')) . '</legend>' . $fo . '</fieldset>'
         . '<button class="acc-go">' . h(at('a_x_go')) . '</button></form>';
}

function acc_admin_backups(): string
{
    $files = glob(acc_backup_dir() . '/accounts-*.zip') ?: [];
    usort($files, fn ($a, $b) => filemtime($b) <=> filemtime($a));
    $html = '<section class="acc-card"><p class="acc-lead">' . h(at('a_backup_lead', ['n' => ACC_BACKUPS_KEPT])) . '</p><form method="post">' . acc_hidden(['do' => 'backup'])
          . '<button class="acc-go">' . h(at('a_backup_now')) . '</button></form></section>';
    $html .= '<div class="acc-scroll"><table class="acc-table"><tr><th>' . h(at('a_file')) . '</th><th>' . h(at('date')) . '</th><th>' . h(at('a_size')) . '</th><th></th></tr>';
    foreach ($files as $f) {
        $b = basename($f);
        $html .= '<tr><td><code>' . h($b) . '</code></td><td>' . h(acc_when((int) filemtime($f))) . '</td><td>' . h(n(round(filesize($f) / 1024))) . ' KB</td><td class="acc-acts">'
               . '<a class="acc-mini" href="/admin/backups/get?f=' . rawurlencode($b) . '">' . h(at('a_download')) . '</a>'
               . '<form method="post" class="inline">' . acc_hidden(['do' => 'backup_del', 'f' => $b]) . '<button class="acc-mini danger">' . h(at('a_remove')) . '</button></form></td></tr>';
    }
    $html .= '</table></div>' . (!$files ? '<p class="acc-card acc-empty">—</p>' : '');
    return $html . '<section class="acc-card"><p class="acc-small">' . h(at('a_backup_auto')) . '</p><pre class="acc-pre">bash $HOME/isnady-web/deploy/accounts_backup.sh >/dev/null 2>&1</pre>'
         . '<p class="acc-small">' . h(at('a_backup_restore')) . '</p><pre class="acc-pre">ssh -t -p 65002 u947586552@82.25.96.82 \'bash ~/isnady-web/deploy/accounts_restore.sh accounts-YYYYMMDD-HHMMSS.zip\'</pre></section>';
}

function acc_admin_reserved(): string
{
    $html = '<p class="acc-lead">' . h(at('a_reserved_note')) . '</p><form method="post" class="acc-search">' . acc_hidden(['do' => 'reserve'])
          . '<input name="name" placeholder="' . h(at('username')) . '" required><button class="acc-mini">' . h(at('a_add')) . '</button></form><p>';
    foreach (aq('SELECT name FROM reserved ORDER BY name') as $r) {
        $html .= '<form method="post" class="inline acc-chip">' . acc_hidden(['do' => 'unreserve', 'name' => $r['name']]) . h($r['name'])
               . ' <button title="' . h(at('a_remove')) . '">×</button></form>';
    }
    return $html . '</p>';
}

function acc_admin_mail(): string
{
    $c = acc_mail_config();
    $html = '<p class="acc-note ' . ($c ? 'ok' : 'warn') . '">' . h($c ? at('a_mail_ok', ['from' => $c['from'] ?? $c['user'], 'host' => $c['host']]) : at('a_mail_none')) . '</p>'
          . '<form method="post">' . acc_hidden(['do' => 'test']) . '<button class="acc-go">' . h(at('a_mail_test')) . '</button></form>'
          . '<h2>' . h(at('a_mail_log')) . '</h2><div class="acc-scroll"><table class="acc-table"><tr><th>' . h(at('date')) . '</th><th>' . h(at('email'))
          . '</th><th>' . h(at('subject')) . '</th><th></th></tr>';
    foreach (aq('SELECT * FROM mail_log ORDER BY id DESC LIMIT 100') as $m) {
        $html .= '<tr><td>' . h(acc_when((int) $m['at'])) . '</td><td>' . h($m['to_addr']) . '</td><td>' . h($m['subject']) . '</td><td>'
               . ($m['ok'] ? '✓' : '✗ <small>' . h($m['error']) . '</small>') . '</td></tr>';
    }
    return $html . '</table></div>';
}

function acc_log_table(array $rows): string
{
    if (!$rows) {
        return '<p class="acc-small">—</p>';
    }
    $html = '<div class="acc-scroll"><table class="acc-table"><tr><th>' . h(at('date')) . '</th><th>' . h(at('a_l_by')) . '</th><th>' . h(at('a_l_action'))
          . '</th><th>' . h(at('a_l_on')) . '</th><th>' . h(at('a_l_detail')) . '</th></tr>';
    foreach ($rows as $r) {
        $html .= '<tr><td>' . h(acc_when((int) $r['at'])) . '</td><td>' . acc_at($r['actor']) . '</td><td><code>' . h($r['action']) . '</code></td><td>'
               . ($r['target'] !== '' ? ($r['target_id'] ? '<a href="/admin/user/' . (int) $r['target_id'] . '">' . acc_at($r['target']) . '</a>' : acc_at($r['target'])) : '')
               . '</td><td><small>' . h($r['detail']) . '</small></td></tr>';
    }
    return $html . '</table></div>';
}

function acc_admin_log(): string
{
    $q = trim((string) ($_GET['q'] ?? ''));
    $rows = $q === '' ? aq('SELECT * FROM audit ORDER BY id DESC LIMIT 300')
        : aq('SELECT * FROM audit WHERE actor LIKE ? OR action LIKE ? OR target LIKE ? OR detail LIKE ? ORDER BY id DESC LIMIT 300', array_fill(0, 4, "%$q%"));
    return '<form class="acc-search" method="get" action="/admin/log"><input name="q" value="' . h($q) . '" placeholder="' . h(at('a_search')) . '"><button class="acc-mini">⌕</button></form>'
         . acc_log_table($rows);
}
