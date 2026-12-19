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
    // 0.0.35: the panel made compact
    'a_announce' => ['tr' => 'Duyuru', 'en' => 'Announcement', 'ar' => 'إعلان'],
    'a_search_title' => ['tr' => 'Arama', 'en' => 'Search', 'ar' => 'بحث'],
    'a_find' => ['tr' => 'Kullanıcı, mesaj, meal ya da günlükte ara…', 'en' => 'Search users, messages, translations, the log…', 'ar' => 'ابحث في المستخدمين والرسائل والترجمات والسجل…'],
    'a_g_general' => ['tr' => 'Genel', 'en' => 'General', 'ar' => 'عام'],
    'a_g_people' => ['tr' => 'Kişiler', 'en' => 'People', 'ar' => 'الأشخاص'],
    'a_g_content' => ['tr' => 'İçerik', 'en' => 'Content', 'ar' => 'المحتوى'],
    'a_g_system' => ['tr' => 'Sistem', 'en' => 'System', 'ar' => 'النظام'],
    'a_bulk_done' => ['tr' => '{n} kullanıcıya uygulandı; {m} atlandı (yetki yok).', 'en' => 'Done for {n} users; {m} skipped (not allowed).', 'ar' => 'نُفّذ على {n}؛ وتُخطّي {m} (دون صلاحية).'],
    'a_an_need' => ['tr' => 'Konu ve mesaj yazın.', 'en' => 'Write a subject and a message.', 'ar' => 'اكتب الموضوع والرسالة.'],
    'a_an_sent' => ['tr' => 'Duyuru {n} kişiye gönderildi.', 'en' => 'The announcement went to {n} people.', 'ar' => 'أُرسل الإعلان إلى {n}.'],
    'a_an_all' => ['tr' => 'Herkes (doğrulanmış)', 'en' => 'Everyone (verified)', 'ar' => 'الجميع (المتحققون)'],
    'a_an_lang' => ['tr' => '{l} konuşanlar', 'en' => 'Who speak {l}', 'ar' => 'المتحدثون بـ{l}'],
    'a_an_lead' => ['tr' => 'Seçtiğiniz kullanıcıların Mesajlar kutusuna sizin adınızla gider; isterseniz e-postayla da haber verilir (bildirimi açık olanlara).', 'en' => 'Goes to the Messages of the users chosen, from you; if wanted, they are told by e-mail too (those who keep notices on).', 'ar' => 'تصل إلى رسائل المستخدمين المختارين باسمك، ويمكن إعلامهم بالبريد أيضًا (لمن فعّل التنبيه).'],
    'a_an_who' => ['tr' => 'Kime', 'en' => 'To', 'ar' => 'إلى'],
    'a_an_mail' => ['tr' => 'E-postayla da haber ver', 'en' => 'Tell them by e-mail too', 'ar' => 'أعلمهم بالبريد أيضًا'],
    'a_an_past' => ['tr' => 'Gönderilen duyurular', 'en' => 'Announcements sent', 'ar' => 'الإعلانات المرسلة'],
    'a_fails' => ['tr' => 'Son 24 saatte hatalı giriş', 'en' => 'Failed sign-ins, 24 h', 'ar' => 'دخول فاشل، 24 ساعة'],
    'a_todo' => ['tr' => 'Bekleyenler', 'en' => 'Waiting for you', 'ar' => 'بانتظارك'],
    'a_nothing' => ['tr' => 'Bekleyen bir şey yok.', 'en' => 'Nothing is waiting.', 'ar' => 'لا شيء بالانتظار.'],
    'a_newest' => ['tr' => 'En yeni üyeler', 'en' => 'Newest members', 'ar' => 'أحدث الأعضاء'],
    'a_sort_new' => ['tr' => 'En yeni', 'en' => 'Newest', 'ar' => 'الأحدث'],
    'a_sort_old' => ['tr' => 'En eski', 'en' => 'Oldest', 'ar' => 'الأقدم'],
    'a_sort_seen' => ['tr' => 'Son görülen', 'en' => 'Last seen', 'ar' => 'آخر ظهور'],
    'a_sort_name' => ['tr' => 'Ada göre', 'en' => 'By name', 'ar' => 'بالاسم'],
    'a_n_users' => ['tr' => '{n} kullanıcı', 'en' => '{n} users', 'ar' => '{n} مستخدم'],
    'a_ban7' => ['tr' => '7 gün yasakla', 'en' => 'Ban 7 days', 'ar' => 'احظر 7 أيام'],
    'a_verify' => ['tr' => 'Doğrulanmış say', 'en' => 'Mark verified', 'ar' => 'اعتبره متحققًا'],
    'a_delete_short' => ['tr' => 'Çöp kutusuna', 'en' => 'To the bin', 'ar' => 'إلى السلة'],
    'a_chosen' => ['tr' => 'seçili', 'en' => 'chosen', 'ar' => 'مختار'],
    'a_nobody' => ['tr' => 'Bu süzgece uyan kullanıcı yok.', 'en' => 'No user fits this filter.', 'ar' => 'لا مستخدم يطابق هذا التصفية.'],
    'a_purge_note' => ['tr' => 'Hesap, mesajları ve dosyaları şimdi tamamen silinir; geri alınamaz.', 'en' => 'The account, its messages and files are deleted now for good; this cannot be undone.', 'ar' => 'يُحذف الحساب ورسائله وملفاته الآن نهائيًا؛ لا رجعة فيه.'],
    'a_more' => ['tr' => 'Diğer', 'en' => 'More', 'ar' => 'المزيد'],
    'a_note_staff' => ['tr' => 'Ekip notu (yalnız ekip görür)', 'en' => 'Staff note (only the staff see it)', 'ar' => 'ملاحظة الفريق (يراها الفريق فقط)'],
    'a_note_hint' => ['tr' => 'Örn. "Mütercim, Buhârî Boşnakça mealini gönderdi"', 'en' => 'E.g. "Translator, sent the Bosnian al-Bukhari"', 'ar' => 'مثلًا: «مترجم، أرسل ترجمة البخاري البوسنية»'],
    'a_since' => ['tr' => 'açılış', 'en' => 'since', 'ar' => 'منذ'],
    'a_mark_read' => ['tr' => 'Hepsini okundu say', 'en' => 'Mark all read', 'ar' => 'اعتبر الكل مقروءًا'],
    'a_tr_open' => ['tr' => 'Bekleyen', 'en' => 'Waiting', 'ar' => 'بانتظار'],
    'a_tr_done' => ['tr' => 'Sonuçlanan', 'en' => 'Decided', 'ar' => 'محسومة'],
    'a_x_list_note' => ['tr' => 'Kullanıcılar sayfasındaki ⇩ CSV, o anki süzgeçle listeyi indirir.', 'en' => 'The ⇩ CSV on the Users page downloads the list as filtered.', 'ar' => 'زر ⇩ CSV في صفحة المستخدمين ينزّل القائمة بحسب التصفية.'],
    'a_x_range' => ['tr' => 'Numara aralığı', 'en' => 'Numbers', 'ar' => 'نطاق الأرقام'],
    'a_backup_how' => ['tr' => 'Günlük yedek ve geri yükleme nasıl yapılır', 'en' => 'Daily backups and restoring', 'ar' => 'النسخ اليومي والاسترجاع'],
    // 0.0.36: roles page, filters, choosing books
    'a_roles' => ['tr' => 'Roller', 'en' => 'Roles', 'ar' => 'الأدوار'],
    'a_role_all' => ['tr' => 'Bütün roller', 'en' => 'All roles', 'ar' => 'كل الأدوار'],
    'a_pick_all' => ['tr' => 'Hepsini seç', 'en' => 'Choose all', 'ar' => 'اختر الكل'],
    'a_pick_sunni' => ['tr' => 'Sünnî kitaplar', 'en' => 'Sunni books', 'ar' => 'كتب أهل السنة'],
    'a_pick_shia' => ['tr' => 'Şiî kitaplar', 'en' => 'Shia books', 'ar' => 'كتب الشيعة'],
    'a_pick_none' => ['tr' => 'Temizle', 'en' => 'Clear', 'ar' => 'امسح'],
    'a_roles_lead' => ['tr' => 'Her rolün neler yapabildiği. Sizin sütununuz vurgulu. Kimse kendi rolündeki ya da üstündeki birine işlem yapamaz.', 'en' => 'What each role may do; your column is marked. Nobody acts on someone of the same or a higher role.', 'ar' => 'ما يستطيعه كل دور؛ عمودك مميّز. لا يتصرف أحد في من هو في دوره أو أعلى.'],
    'a_cap_panel' => ['tr' => 'Yönetim panelini açmak', 'en' => 'Open the admin panel', 'ar' => 'فتح لوحة الإدارة'],
    'a_cap_users_see' => ['tr' => 'Kullanıcıları görmek, aramak', 'en' => 'See and search the users', 'ar' => 'رؤية المستخدمين والبحث فيهم'],
    'a_cap_users_limit' => ['tr' => 'Yasaklamak, devre dışı bırakmak, oturum kapatmak', 'en' => 'Ban, deactivate, sign out', 'ar' => 'الحظر والتعطيل وإنهاء الجلسات'],
    'a_cap_users_manage' => ['tr' => 'Ad, e-posta, şifre bağlantısı, silme, geri alma', 'en' => 'Rename, e-mail, reset link, delete, restore', 'ar' => 'الاسم والبريد ورابط كلمة المرور والحذف والاسترجاع'],
    'a_cap_announce' => ['tr' => 'Duyuru göndermek', 'en' => 'Send announcements', 'ar' => 'إرسال الإعلانات'],
    'a_cap_messages' => ['tr' => 'Ekibe gelen mesajlar', 'en' => 'Messages to the team', 'ar' => 'رسائل الفريق'],
    'a_cap_translations' => ['tr' => 'Meal başvurularını incelemek', 'en' => 'Review the translations sent', 'ar' => 'مراجعة الترجمات'],
    'a_cap_export' => ['tr' => 'Dışa aktarmak', 'en' => 'Export', 'ar' => 'التصدير'],
    'a_cap_reserved' => ['tr' => 'Ayrılmış adlar', 'en' => 'Reserved names', 'ar' => 'الأسماء المحجوزة'],
    'a_cap_mail' => ['tr' => 'E-posta ayarı ve kaydı', 'en' => 'E-mail setting and log', 'ar' => 'إعداد البريد وسجله'],
    'a_cap_log' => ['tr' => 'İşlem günlüğü', 'en' => 'The activity log', 'ar' => 'سجل الأعمال'],
    'a_cap_staff' => ['tr' => 'Ekip üyelerine işlem (yönetici, editör, moderatör)', 'en' => 'Act on staff (admins, editors, moderators)', 'ar' => 'التصرف في أعضاء الفريق'],
    'a_cap_roles' => ['tr' => 'Rol vermek ve almak', 'en' => 'Give and take roles', 'ar' => 'منح الأدوار وسحبها'],
    'a_cap_backups' => ['tr' => 'Yedek almak, indirmek, silmek', 'en' => 'Make, download and delete backups', 'ar' => 'النسخ الاحتياطي وتنزيله وحذفه'],
    'a_cap_mfa' => ['tr' => 'İki adımlı doğrulama zorunlu', 'en' => 'Two-step sign-in required', 'ar' => 'التحقق بخطوتين إلزامي'],
    'a_no_mfa' => ['tr' => 'İki adımlı doğrulamayı henüz kurmadı; panele giremez', 'en' => 'Has not set up the two-step sign-in yet; cannot open the panel', 'ar' => 'لم يُعدّ التحقق بخطوتين بعد؛ لا يدخل اللوحة'],
    'a_role_take' => ['tr' => 'Rolü al (kullanıcı yap)', 'en' => 'Take the role (make a user)', 'ar' => 'اسحب الدور'],
    'a_role_d_super' => ['tr' => 'Her şey; yalnız sunucudan atanır', 'en' => 'Everything; made only on the server', 'ar' => 'كل شيء؛ يُعيَّن من الخادم فقط'],
    'a_role_d_admin' => ['tr' => 'Kullanıcılar, mesajlar, mealler, duyuru, dışa aktarma', 'en' => 'Users, messages, translations, announcements, export', 'ar' => 'المستخدمون والرسائل والترجمات والإعلانات والتصدير'],
    'a_role_d_editor' => ['tr' => 'Yalnız meal başvuruları', 'en' => 'The translations only', 'ar' => 'الترجمات فقط'],
    'a_role_d_moderator' => ['tr' => 'Mesajlar; kullanıcıları yasaklar, devre dışı bırakır', 'en' => 'Messages; bans and deactivates users', 'ar' => 'الرسائل؛ يحظر المستخدمين ويعطّلهم'],
    // 0.0.37: the E-mail page
    'a_mail_via' => ['tr' => '{host} üzerinden gönderiliyor', 'en' => 'Sent through {host}', 'ar' => 'يُرسل عبر {host}'],
    'a_mail_sent24' => ['tr' => 'son 24 saatte gitti', 'en' => 'sent in 24 h', 'ar' => 'أُرسلت في 24 ساعة'],
    'a_mail_failed24' => ['tr' => 'gitmedi', 'en' => 'failed', 'ar' => 'لم تُرسل'],
    'a_mail_f_failed' => ['tr' => 'Gitmeyenler', 'en' => 'Failed', 'ar' => 'غير المرسلة'],
    'a_mk_mail_verify' => ['tr' => 'E-posta doğrulama', 'en' => 'E-mail verification', 'ar' => 'التحقق من البريد'],
    'a_mk_mail_login' => ['tr' => 'Giriş bağlantısı', 'en' => 'Sign-in link', 'ar' => 'رابط الدخول'],
    'a_mk_mail_reset' => ['tr' => 'Şifre yenileme', 'en' => 'Password reset', 'ar' => 'إعادة تعيين كلمة المرور'],
    'a_mk_mail_msg' => ['tr' => 'Mesaj bildirimi', 'en' => 'Message notice', 'ar' => 'تنبيه رسالة'],
    'a_mk_mail_tr' => ['tr' => 'Meal durumu', 'en' => 'Translation status', 'ar' => 'حالة الترجمة'],
    'a_mk_test' => ['tr' => 'Deneme', 'en' => 'Test', 'ar' => 'تجربة'],
    'a_mail_noacc' => ['tr' => 'hesabı yok (silinmiş ya da e-postası değişmiş)', 'en' => 'no account (deleted, or the e-mail changed)', 'ar' => 'لا حساب (محذوف أو تغيّر بريده)'],
    'a_mail_ok_s' => ['tr' => 'Gitti', 'en' => 'Sent', 'ar' => 'أُرسلت'],
    'a_mail_bad_s' => ['tr' => 'Gitmedi', 'en' => 'Failed', 'ar' => 'لم تُرسل'],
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

// 0.0.35 (2026-12-19: "daha çok geliştirmemiz lazım, çok pratik gelmedi. Daha kolay yönetilmesini istiyorum";
// "compact değil. Daha fazla özellik olsun ama kolay ulaşılır olsun"): a side bar in groups with counts, one search
// over users, messages, translations and the log, dense tables, sorting and pages, a ⋯ menu on every row, choose
// many and act on them at once, the user's page as tabs with its actions in small windows, the staff's own notes on
// a user, and announcements to everyone or to a part of the users.

const ACC_PAGE = 50;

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
    $qs = !empty($_SERVER['QUERY_STRING']) ? '?' . $_SERVER['QUERY_STRING'] : '';
    $again = fn () => acc_redirect('/signin/code?again=1&next=' . rawurlencode($here . $qs));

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
    if ($sec === 'users' && ($rest[1] ?? '') === 'csv' && acc_can('export')) {
        if (!acc_fresh()) {
            return $again();
        }
        [$rows] = acc_users_query(10000, 0);
        $tmp = sys_get_temp_dir() . '/isnady-users-' . bin2hex(random_bytes(5)) . '.csv';
        $csv = "\xEF\xBB\xBF" . acc_csv_line(['id', 'username', 'email', 'verified', 'role', 'state', 'display_name', 'languages', 'country', 'city', 'joined', 'last_seen']);
        foreach ($rows as $u) {
            $csv .= acc_csv_line([$u['id'], $u['username'], $u['email'], $u['verified_at'] ? 'yes' : 'no', $u['role'], acc_state($u) ?: 'active', $u['display_name'],
                                  implode(' ', json_decode($u['languages'], true) ?: []), $u['country'], $u['city'], acc_when((int) $u['created_at']), acc_when((int) $u['last_seen'])]);
        }
        file_put_contents($tmp, $csv);
        acc_log('export.users_list', null, (string) count($rows));
        register_shutdown_function(fn () => @unlink($tmp));
        acc_send_file($tmp, 'isnady-users-' . date('Ymd') . '.csv', 'text/csv; charset=UTF-8');
    }

    if (acc_post_ok()) {
        $out = acc_admin_post($me, $sec, $rest);
        if ($out === 'again') {
            return $again();
        }
        if (is_array($out)) {
            return $out;
        }
        return acc_redirect($out ?: $here . $qs);
    }

    $nav = acc_admin_nav($me, $sec === 'user' ? 'users' : $sec);
    $sections = ['roles' => 'overview', 'users' => 'users', 'user' => 'users', 'messages' => 'messages', 'translations' => 'translations', 'announce' => 'users.manage',
                 'export' => 'export', 'backups' => '*', 'reserved' => 'reserved', 'mail' => 'mail', 'log' => 'log', 'search' => 'overview'];
    if ($sec !== '' && (!isset($sections[$sec]) || !acc_can($sections[$sec], $me))) {
        $sec = '';
    }
    [$title, $body] = match ($sec) {
        'users' => [at('a_users'), acc_admin_users($me)],
        'roles' => [at('a_roles'), acc_admin_roles($me)],
        'user' => ['', acc_admin_user($me, (int) ($rest[1] ?? 0))],
        'messages' => [at('a_messages'), acc_admin_messages()],
        'translations' => [at('a_translations'), acc_admin_translations()],
        'announce' => [at('a_announce'), acc_admin_announce()],
        'export' => [at('a_export'), acc_admin_export()],
        'backups' => [at('a_backups'), acc_admin_backups()],
        'reserved' => [at('a_reserved'), acc_admin_reserved()],
        'mail' => [at('a_mail'), acc_admin_mail()],
        'log' => [at('a_log'), acc_admin_log()],
        'search' => [at('a_search_title'), acc_admin_search($me)],
        default => [at('a_overview'), acc_admin_overview($me)],
    };
    $q = h((string) ($_GET['q'] ?? ''));
    $top = '<div class="adm-top"><a class="adm-site" href="/" title="isnady.net">←<span> isnady.net</span></a><form class="adm-find" method="get" action="/admin/search" role="search"><span aria-hidden="true">⌕</span>'
         . '<input name="q" value="' . ($sec === 'search' ? $q : '') . '" placeholder="' . h(at('a_find')) . '" aria-label="' . h(at('a_find')) . '"><kbd>/</kbd></form>'
         . '<a class="adm-me" href="/account">' . acc_at($me['username']) . ' <span class="acc-pill role-' . h($me['role']) . '">' . h(acc_role_name($me['role'])) . '</span></a></div>';
    $html = '<div class="adm">' . $nav . '<div class="adm-main">' . $top . ($title !== '' ? '<h1 class="adm-h">' . h($title) . '</h1>' : '') . acc_flash() . $body . '</div></div>'
          . '<script>' . acc_admin_js() . '</script>';
    return [at('admin'), '<div class="acc acc-wide">' . $html . '</div>', 'account'];
}

/** The side bar: groups, each page with its count of what waits. */
function acc_admin_nav(array $me, string $active): string
{
    $staff = "SELECT id FROM users WHERE role != 'user'";
    $c = fn (string $sql, array $p = []) => (int) (aq1($sql, $p)['n'] ?? 0);
    $unread = acc_can('messages') ? $c("SELECT COUNT(*) AS n FROM messages WHERE to_id IN ($staff) AND read_at IS NULL") : 0;
    $open = acc_can('translations') ? $c("SELECT COUNT(*) AS n FROM translations WHERE status IN ('received', 'reviewing')") : 0;
    $bin = acc_can('users') ? $c('SELECT COUNT(*) AS n FROM users WHERE deleted_at > 0') : 0;
    $users = acc_can('users') ? $c('SELECT COUNT(*) AS n FROM users WHERE deleted_at = 0') : 0;
    $groups = [
        'a_g_general' => [['', 'a_overview', 'overview', '◫', 0], ['log', 'a_log', 'log', '≡', 0]],
        'a_g_people' => [['users', 'a_users', 'users', '◉', $users], ['roles', 'a_roles', 'overview', '★', 0], ['users?s=banned', 'a_banned', 'users', '⊘', 0], ['users?s=bin', 'a_bin', 'users', '⌫', $bin]],
        'a_g_content' => [['messages', 'a_messages', 'messages', '✉', $unread], ['translations', 'a_translations', 'translations', '❡', $open], ['announce', 'a_announce', 'users.manage', '✦', 0]],
        'a_g_system' => [['export', 'a_export', 'export', '⇩', 0], ['backups', 'a_backups', '*', '⛁', 0], ['reserved', 'a_reserved', 'reserved', '#', 0], ['mail', 'a_mail', 'mail', '@', 0]],
    ];
    $s = (string) ($_GET['s'] ?? '');
    $html = '<nav class="adm-nav" aria-label="' . h(at('admin')) . '"><a class="adm-brand" href="/admin">' . h(at('admin')) . '</a>';
    foreach ($groups as $g => $items) {
        $links = '';
        foreach ($items as [$href, $label, $perm, $ico, $n]) {
            if (!acc_can($perm, $me)) {
                continue;
            }
            [$path, $query] = array_pad(explode('?s=', $href), 2, '');
            $on = $active === $path && ($path !== 'users' || $s === $query);
            $links .= '<a href="/admin' . ($href !== '' ? '/' . $href : '') . '"' . ($on ? ' aria-current="page"' : '') . '><i aria-hidden="true">' . $ico . '</i><span>' . h(at($label)) . '</span>'
                    . ($n ? '<b class="adm-n' . (in_array($href, ['messages', 'translations'], true) ? ' hot' : '') . '">' . n($n) . '</b>' : '') . '</a>';
        }
        if ($links !== '') {
            $html .= '<div class="adm-g"><span>' . h(at($g)) . '</span>' . $links . '</div>';
        }
    }
    return $html . '<a class="adm-out" href="/account">← ' . h(at('account')) . '</a></nav>';
}

/** A little script: "/" to the search, the ⋯ menus closing each other, "choose all", the bulk bar, dialogs. */
function acc_admin_js(): string
{
    return <<<'JS'
(function(){
document.addEventListener('keydown',function(e){if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){var f=document.querySelector('.adm-find input');if(f){e.preventDefault();f.focus();}}});
document.addEventListener('click',function(e){document.querySelectorAll('details.adm-menu[open]').forEach(function(d){if(!d.contains(e.target))d.removeAttribute('open');});
 var o=e.target.closest('[data-dialog]');if(o){var d=document.getElementById(o.dataset.dialog);if(d&&d.showModal){e.preventDefault();d.showModal();}}
 var c=e.target.closest('[data-close]');if(c){var dd=c.closest('dialog');if(dd)dd.close();}});
var all=document.querySelector('#adm-all'),bar=document.querySelector('.adm-bulk');
function sync(){if(!bar)return;var n=document.querySelectorAll('input[name="ids[]"]:checked').length;bar.hidden=!n;var k=bar.querySelector('.adm-bulk-n');if(k)k.textContent=n;}
if(all)all.addEventListener('change',function(){document.querySelectorAll('input[name="ids[]"]').forEach(function(x){x.checked=all.checked;});sync();});
document.addEventListener('change',function(e){if(e.target.name==='ids[]')sync();});
document.querySelectorAll('.adm-tabs a').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var id=a.getAttribute('href').slice(1);
 document.querySelectorAll('.adm-tabs a').forEach(function(x){x.toggleAttribute('aria-current',x===a);});document.querySelectorAll('.adm-pane').forEach(function(p){p.hidden=p.id!==id;});history.replaceState(null,'','#'+id);});});
if(location.hash){var t=document.querySelector('.adm-tabs a[href="'+location.hash+'"]');if(t)t.click();}
function picked(){var n=document.querySelectorAll('input[name="books[]"]:checked').length,t=document.querySelector('.adm-pick-n');if(t)t.textContent=n?n+' ✓':'';}
document.querySelectorAll('[data-pick]').forEach(function(b){b.addEventListener('click',function(){var k=b.dataset.pick;document.querySelectorAll('input[name="books[]"]').forEach(function(x){x.checked=k==='all'||x.dataset.trad===k;});picked();});});
document.addEventListener('change',function(e){if(e.target.name==='books[]')picked();});
document.querySelectorAll('form[data-confirm]').forEach(function(f){f.addEventListener('submit',function(e){if(!confirm(f.dataset.confirm))e.preventDefault();});});
})();
JS;
}

function acc_hidden(array $kv): string
{
    $s = acc_field();
    foreach ($kv as $k => $v) {
        $s .= '<input type="hidden" name="' . h($k) . '" value="' . h((string) $v) . '">';
    }
    return $s;
}

/** One action on one user, by the panel or in bulk: [done, message]. */
function acc_user_action(array $me, array $u, string $do, array $in): array
{
    $limit = ['deactivate', 'activate', 'ban', 'unban', 'end_sessions'];
    $ok = acc_outranks($me, $u) && (acc_can('users.manage', $me) || (acc_can('users.limit', $me) && in_array($do, $limit, true)));
    if (in_array($do, ['role', 'purge'], true)) {
        $ok = $me['role'] === 'super' && $u['role'] !== 'super' && (int) $u['id'] !== (int) $me['id'];
    }
    if ($do === 'mfa_reset' && $u['role'] !== 'user') {
        $ok = $ok && $me['role'] === 'super';
    }
    if ($do === 'note') {
        $ok = acc_can('users', $me);
    }
    if (!$ok) {
        return [false, at('a_cannot')];
    }
    switch ($do) {
        case 'reset':
            $raw = acc_token((int) $u['id'], 'reset', 60 * 60);
            acc_mail_in($u, 'mail_reset', ['u' => $u['username'], 'm' => 60, 'link' => acc_abs('/auth/' . $raw)]);
            acc_log('user.reset_link', $u);
            return [true, at('a_reset_sent')];
        case 'deactivate':
        case 'activate':
            ax('UPDATE users SET blocked = ? WHERE id = ?', [$do === 'deactivate' ? 1 : 0, $u['id']]);
            if ($do === 'deactivate') {
                acc_sessions_end((int) $u['id']);
            }
            acc_log('user.' . $do, $u);
            return [true, at('a_done')];
        case 'ban':
            $days = (int) ($in['days'] ?? 7);
            $until = $days <= 0 ? -1 : time() + $days * 86400;
            $why = mb_substr(trim((string) ($in['reason'] ?? '')), 0, 300);
            ax('UPDATE users SET banned_until = ?, ban_reason = ? WHERE id = ?', [$until, $why, $u['id']]);
            acc_sessions_end((int) $u['id']);
            acc_log('user.ban', $u, ($days <= 0 ? 'forever' : $days . ' days') . ($why !== '' ? ': ' . $why : ''));
            return [true, at('a_done')];
        case 'unban':
            ax("UPDATE users SET banned_until = 0, ban_reason = '' WHERE id = ?", [$u['id']]);
            acc_log('user.unban', $u);
            return [true, at('a_done')];
        case 'rename':
            $new = strtolower(trim((string) ($in['username'] ?? '')));
            if (!acc_username_ok($new)) {
                return [false, at('u_rule')];
            }
            if (acc_reserved($new) || aq1('SELECT 1 FROM users WHERE username = ? AND id != ?', [$new, $u['id']])) {
                return [false, at('u_taken')];
            }
            ax('UPDATE users SET username = ? WHERE id = ?', [$new, $u['id']]);
            ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$u['username']]);
            acc_log('user.rename', array_merge($u, ['username' => $new]), $u['username'] . ' → ' . $new);
            return [true, at('a_done')];
        case 'email':
            $e = trim((string) ($in['email'] ?? ''));
            if (!filter_var($e, FILTER_VALIDATE_EMAIL)) {
                return [false, at('e_bad')];
            }
            if (aq1('SELECT 1 FROM users WHERE email = ? AND id != ?', [$e, $u['id']])) {
                return [false, at('e_taken')];
            }
            ax('UPDATE users SET email = ?, verified_at = NULL WHERE id = ?', [$e, $u['id']]);
            acc_send_verify(array_merge($u, ['email' => $e]));
            acc_log('user.email', $u, $u['email'] . ' → ' . $e);
            return [true, at('a_done')];
        case 'verify':
            ax('UPDATE users SET verified_at = COALESCE(verified_at, ?) WHERE id = ?', [time(), $u['id']]);
            acc_log('user.verify', $u);
            return [true, at('a_done')];
        case 'end_sessions':
            acc_sessions_end((int) $u['id']);
            acc_log('user.sign_out', $u);
            return [true, at('a_done')];
        case 'mfa_reset':
            ax("UPDATE users SET totp_on = 0, totp_secret = '', recovery = '[]' WHERE id = ?", [$u['id']]);
            acc_sessions_end((int) $u['id']);
            acc_log('user.mfa_reset', $u);
            return [true, at('a_done')];
        case 'delete':
            ax('UPDATE users SET deleted_at = ? WHERE id = ? AND deleted_at = 0', [time(), $u['id']]);
            acc_sessions_end((int) $u['id']);
            acc_log('user.delete', $u);
            return [true, at('a_done')];
        case 'restore':
            ax('UPDATE users SET deleted_at = 0 WHERE id = ?', [$u['id']]);
            acc_log('user.restore', $u);
            return [true, at('a_done')];
        case 'purge':
            acc_log('user.purge', $u);
            acc_purge_bin((int) $u['id']);
            return [true, at('a_done')];
        case 'role':
            $role = (string) ($in['role'] ?? 'user');
            if (!in_array($role, ['user', 'moderator', 'editor', 'admin'], true)) {
                return [false, at('a_cannot')];
            }
            ax('UPDATE users SET role = ? WHERE id = ?', [$role, $u['id']]);
            acc_log('user.role', $u, $u['role'] . ' → ' . $role);
            return [true, at('a_done')];
        case 'note':
            ax('UPDATE users SET staff_note = ? WHERE id = ?', [mb_substr(trim((string) ($in['note'] ?? '')), 0, 4000), $u['id']]);
            acc_log('user.note', $u);
            return [true, at('saved')];
    }
    return [false, at('a_cannot')];
}

/** Every change made in the panel: returns where to go next, 'again' when the code must be asked again first, or a
 *  page (a download). */
function acc_admin_post(array $me, string $sec, array $rest)
{
    $do = (string) ($_POST['do'] ?? '');
    $act = (string) ($_POST['act'] ?? '');
    $weighty = ['role', 'role_by_name', 'purge', 'mfa_reset', 'backup', 'backup_del', 'export_accounts', 'export_hadith', 'announce'];
    if ((in_array($do, $weighty, true) || ($do === 'bulk' && in_array($act, ['role', 'purge'], true))) && !acc_fresh()) {
        return 'again';
    }
    $back = (string) ($_POST['back'] ?? '');
    $back = str_starts_with($back, '/admin') ? $back : '';
    // one user
    if (isset($_POST['uid'])) {
        $u = aq1('SELECT * FROM users WHERE id = ?', [(int) $_POST['uid']]);
        if (!$u) {
            return '/admin/users';
        }
        if (in_array($do, ['delete', 'purge'], true) && strtolower(trim((string) ($_POST['confirm'] ?? ''))) !== strtolower($u['username'])) {
            acc_flash(at('a_confirm'), 'bad');
            return $back ?: '/admin/user/' . $u['id'];
        }
        [$ok, $msg] = acc_user_action($me, $u, $do, $_POST);
        acc_flash($msg, $ok ? 'ok' : 'bad');
        return $do === 'purge' && $ok ? '/admin/users?s=bin' : ($back ?: '/admin/user/' . $u['id']);
    }
    // a role given by username, on the Roles page
    if ($do === 'role_by_name') {
        $u = aq1('SELECT * FROM users WHERE username = ? AND deleted_at = 0', [strtolower(ltrim(trim((string) ($_POST['username'] ?? '')), '@'))]);
        if (!$u) {
            acc_flash(at('no_user'), 'bad');
        } else {
            [$ok, $msg] = acc_user_action($me, $u, 'role', $_POST);
            acc_flash($ok ? '@' . $u['username'] . ' → ' . acc_role_name((string) $_POST['role']) : $msg, $ok ? 'ok' : 'bad');
        }
        return '/admin/roles';
    }
    // many users at once
    if ($do === 'bulk') {
        $ids = array_slice(array_map('intval', (array) ($_POST['ids'] ?? [])), 0, 500);
        $done = 0;
        $skipped = 0;
        foreach ($ids as $id) {
            $u = aq1('SELECT * FROM users WHERE id = ?', [$id]);
            if (!$u) {
                continue;
            }
            [$ok] = acc_user_action($me, $u, $act, $_POST);
            $ok ? $done++ : $skipped++;
        }
        acc_flash(at('a_bulk_done', ['n' => $done, 'm' => $skipped]), $skipped ? 'warn' : 'ok');
        return $back ?: '/admin/users';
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
                acc_flash(at('saved'));
            }
            break;
        case 'read':
            if (acc_can('messages', $me)) {
                ax("UPDATE messages SET read_at = ? WHERE read_at IS NULL AND to_id IN (SELECT id FROM users WHERE role != 'user')", [time()]);
                acc_flash(at('a_done'));
            }
            break;
        case 'announce':
            if (!acc_can('users.manage', $me)) {
                break;
            }
            $subject = mb_substr(trim((string) ($_POST['subject'] ?? '')), 0, 150);
            $body = mb_substr(trim((string) ($_POST['body'] ?? '')), 0, 10000);
            if ($subject === '' || $body === '') {
                acc_flash(at('a_an_need'), 'bad');
                return '/admin/announce';
            }
            $who = (string) ($_POST['who'] ?? 'all');
            $where = 'deleted_at = 0 AND blocked = 0 AND verified_at IS NOT NULL AND id != ?';
            $p = [$me['id']];
            if ($who === 'staff') {
                $where .= " AND role != 'user'";
            } elseif (str_starts_with($who, 'lang:')) {
                $where .= ' AND languages LIKE ?';
                $p[] = '%"' . substr($who, 5) . '"%';
            }
            $mail = !empty($_POST['mail']);
            $n = 0;
            foreach (aq("SELECT * FROM users WHERE $where", $p) as $u) {
                ax('INSERT INTO messages(from_id, to_id, subject, body, created_at) VALUES (?, ?, ?, ?, ?)', [$me['id'], $u['id'], $subject, $body, time()]);
                if ($mail && (int) $u['notify']) {
                    acc_mail_in($u, 'mail_msg', ['u' => $u['username'], 'from' => '@' . $me['username'], 'subject' => $subject, 'link' => acc_abs('/messages/@' . $me['username'])]);
                }
                $n++;
            }
            acc_log('announce', null, $who . ' · ' . $n . ' · ' . $subject);
            acc_flash(at('a_an_sent', ['n' => $n]));
            return '/admin/announce';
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
                $ok = acc_mail($me['email'], 'isnady: test', "Salam,\n\nThe e-mail of isnady.net works.\n\n" . date('r'), 'test');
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
                acc_session();
                if (!$n) {
                    @unlink($zip);
                    acc_flash(at('a_x_empty'), 'warn');
                    return '/admin/export';
                }
                acc_log('export.hadith', null, ($books ? implode(',', $books) : 'all') . ' · ' . implode(',', $langs) . ' · ' . $fmt . ' · ' . $n);
                register_shutdown_function(fn () => @unlink($zip));
                acc_send_file($zip, 'isnady-hadith-' . ($books && count($books) === 1 ? $books[0] : 'library') . '-' . $fmt . '.zip');
            }
            break;
    }
    return $back;
}

// ------------------------------------------------------------------------------------------------- the pages

function acc_admin_overview(array $me): string
{
    $n = fn (string $sql, array $p = []) => (int) (aq1($sql, $p)['n'] ?? 0);
    $staff = "SELECT id FROM users WHERE role != 'user'";
    $kpi = [
        [at('a_total'), $n('SELECT COUNT(*) AS n FROM users WHERE deleted_at = 0'), '/admin/users'],
        [at('a_online'), $n('SELECT COUNT(*) AS n FROM users WHERE last_seen > ? AND deleted_at = 0', [time() - ACC_ONLINE]), '/admin/users?sort=seen'],
        [at('a_week'), $n('SELECT COUNT(*) AS n FROM users WHERE created_at > ?', [time() - 7 * 86400]), '/admin/users?sort=new'],
        [at('a_unverified'), $n('SELECT COUNT(*) AS n FROM users WHERE verified_at IS NULL AND deleted_at = 0'), '/admin/users?s=unverified'],
        [at('a_unread'), $n("SELECT COUNT(*) AS n FROM messages WHERE to_id IN ($staff) AND read_at IS NULL"), '/admin/messages'],
        [at('a_open'), $n("SELECT COUNT(*) AS n FROM translations WHERE status IN ('received', 'reviewing')"), '/admin/translations'],
        [at('a_banned_n'), $n('SELECT COUNT(*) AS n FROM users WHERE deleted_at = 0 AND (blocked = 1 OR banned_until = -1 OR banned_until > ?)', [time()]), '/admin/users?s=banned'],
        [at('a_fails'), $n('SELECT COUNT(*) AS n FROM logins WHERE ok = 0 AND at > ?', [time() - 86400]), ''],
    ];
    $html = '<div class="adm-kpi">';
    foreach ($kpi as [$label, $value, $href]) {
        $in = '<b>' . n($value) . '</b><span>' . h($label) . '</span>';
        $html .= $href !== '' ? '<a href="' . h($href) . '">' . $in . '</a>' : '<div>' . $in . '</div>';
    }
    $html .= '</div>';
    // what waits for the team, then the sign-ups and the latest
    $todo = [];
    foreach (aq("SELECT t.id, t.book_title, u.username FROM translations t JOIN users u ON u.id = t.user_id WHERE t.status = 'received' ORDER BY t.created_at LIMIT 5") as $t) {
        $todo[] = '<a href="/admin/translations#tr' . (int) $t['id'] . '"><i>❡</i>' . h($t['book_title']) . ' <small>' . acc_at($t['username']) . '</small></a>';
    }
    foreach (aq("SELECT m.subject, f.username FROM messages m JOIN users f ON f.id = m.from_id WHERE m.to_id IN ($staff) AND m.read_at IS NULL ORDER BY m.created_at LIMIT 5") as $m) {
        $todo[] = '<a href="/messages/@' . h($m['username']) . '"><i>✉</i>' . h($m['subject']) . ' <small>' . acc_at($m['username']) . '</small></a>';
    }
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
        $bars .= '<i style="height:' . max(3, round(100 * $c / $max)) . '%" title="' . h($d . ': ' . $c) . '"></i>';
    }
    $html .= '<div class="adm-cols"><section class="adm-box"><h2>' . h(at('a_todo')) . '</h2>' . ($todo ? '<div class="adm-todo">' . implode('', $todo) . '</div>' : '<p class="acc-small">' . h(at('a_nothing')) . '</p>') . '</section>'
           . '<section class="adm-box"><h2>' . h(at('a_signups')) . '</h2><div class="acc-spark">' . $bars . '</div></section></div>';
    $newest = aq('SELECT * FROM users WHERE deleted_at = 0 ORDER BY created_at DESC LIMIT 6');
    $online = aq('SELECT * FROM users WHERE last_seen > ? AND deleted_at = 0 ORDER BY last_seen DESC LIMIT 12', [time() - ACC_ONLINE]);
    $mini = fn (array $rows, string $when) => $rows ? '<ul class="adm-mini">' . implode('', array_map(fn ($u) => '<li><a href="/admin/user/' . (int) $u['id'] . '">' . acc_at($u['username']) . '</a> ' . acc_status_pill($u)
        . '<span>' . h(acc_when((int) $u[$when])) . '</span></li>', $rows)) . '</ul>' : '<p class="acc-small">—</p>';
    $html .= '<div class="adm-cols"><section class="adm-box"><h2>' . h(at('a_newest')) . '</h2>' . $mini($newest, 'created_at') . '</section>'
           . '<section class="adm-box"><h2>' . h(at('a_online')) . '</h2>' . $mini($online, 'last_seen') . '</section></div>';
    if (acc_can('log', $me)) {
        $html .= '<section class="adm-box"><div class="adm-box-h"><h2>' . h(at('a_recent_log')) . '</h2><a class="acc-mini" href="/admin/log">' . h(at('a_all')) . '</a></div>'
               . acc_log_table(aq('SELECT * FROM audit ORDER BY id DESC LIMIT 8')) . '</section>';
    }
    return $html;
}

/** The users as filtered, sorted and paged by the query string: [rows, total]. */
function acc_users_query(int $limit, int $offset): array
{
    $q = trim((string) ($_GET['q'] ?? ''));
    $s = (string) ($_GET['s'] ?? '');
    $where = [];
    $p = [];
    switch ($s) {
        case 'staff': $where[] = "role != 'user' AND deleted_at = 0"; break;
        case 'banned': $where[] = 'deleted_at = 0 AND (blocked = 1 OR banned_until = -1 OR banned_until > ?)'; $p[] = time(); break;
        case 'bin': $where[] = 'deleted_at > 0'; break;
        case 'unverified': $where[] = 'deleted_at = 0 AND verified_at IS NULL'; break;
        case 'online': $where[] = 'deleted_at = 0 AND last_seen > ?'; $p[] = time() - ACC_ONLINE; break;
        default: $where[] = 'deleted_at = 0';
    }
    $role = (string) ($_GET['role'] ?? '');
    if (isset(ACC_RANK[$role])) {
        $where[] = 'role = ?';
        $p[] = $role;
    }
    if ($q !== '') {
        $where[] = '(username LIKE ? OR email LIKE ? OR display_name LIKE ? OR country LIKE ? OR city LIKE ?)';
        array_push($p, "%$q%", "%$q%", "%$q%", "%$q%", "%$q%");
    }
    $lang = (string) ($_GET['speaks'] ?? '');
    if ($lang !== '' && isset(ACC_LANGS[$lang])) {
        $where[] = 'languages LIKE ?';
        $p[] = '%"' . $lang . '"%';
    }
    $order = match ((string) ($_GET['sort'] ?? '')) {
        'name' => 'username COLLATE NOCASE',
        'seen' => 'last_seen DESC',
        'old' => 'created_at',
        default => 'created_at DESC',
    };
    $w = implode(' AND ', $where);
    $total = (int) (aq1("SELECT COUNT(*) AS n FROM users WHERE $w", $p)['n'] ?? 0);
    return [aq("SELECT * FROM users WHERE $w ORDER BY $order LIMIT $limit OFFSET $offset", $p), $total];
}

function acc_admin_users(array $me): string
{
    $page = max(1, (int) ($_GET['p'] ?? 1));
    [$rows, $total] = acc_users_query(ACC_PAGE, ($page - 1) * ACC_PAGE);
    $s = (string) ($_GET['s'] ?? '');
    $keep = fn (array $over) => '/admin/users?' . http_build_query(array_filter(array_merge(['s' => $s, 'q' => $_GET['q'] ?? '', 'sort' => $_GET['sort'] ?? '', 'speaks' => $_GET['speaks'] ?? '', 'role' => $_GET['role'] ?? ''], $over), fn ($v) => $v !== '' && $v !== null));
    $back = $keep(['p' => $page > 1 ? $page : '']);
    $filters = ['' => 'a_all', 'online' => 'a_online', 'staff' => 'a_staff', 'unverified' => 'a_unverified', 'banned' => 'a_banned', 'bin' => 'a_bin'];
    $chips = '';
    foreach ($filters as $k => $label) {
        $chips .= '<a class="acc-chip' . ($s === $k ? ' on' : '') . '" href="' . h($keep(['s' => $k, 'p' => ''])) . '">' . h(at($label)) . '</a>';
    }
    $langOpts = '<option value="">' . h(at('a_u_langs')) . '</option>';
    foreach (ACC_LANGS as $code => $name) {
        $langOpts .= '<option value="' . $code . '"' . (($_GET['speaks'] ?? '') === $code ? ' selected' : '') . '>' . h($name) . '</option>';
    }
    $roleOpts = '<option value="">' . h(at('a_role_all')) . '</option>';
    foreach (['super', 'admin', 'editor', 'moderator', 'user'] as $r) {
        $roleOpts .= '<option value="' . $r . '"' . (($_GET['role'] ?? '') === $r ? ' selected' : '') . '>' . h(acc_role_name($r)) . '</option>';
    }
    $sorts = ['' => 'a_sort_new', 'old' => 'a_sort_old', 'seen' => 'a_sort_seen', 'name' => 'a_sort_name'];
    $sortOpts = '';
    foreach ($sorts as $k => $label) {
        $sortOpts .= '<option value="' . $k . '"' . (($_GET['sort'] ?? '') === $k ? ' selected' : '') . '>' . h(at($label)) . '</option>';
    }
    $html = '<div class="adm-bar"><form class="adm-filter" method="get" action="/admin/users"><input type="hidden" name="s" value="' . h($s) . '">'
          . '<input name="q" value="' . h((string) ($_GET['q'] ?? '')) . '" placeholder="' . h(at('a_search')) . '"><select name="role" onchange="this.form.submit()">' . $roleOpts . '</select><select name="speaks" onchange="this.form.submit()">' . $langOpts . '</select>'
          . '<select name="sort" onchange="this.form.submit()">' . $sortOpts . '</select><button class="acc-mini">⌕</button></form>'
          . (acc_can('export', $me) ? '<a class="acc-mini" href="' . h(str_replace('/admin/users?', '/admin/users/csv?', $keep([]))) . '">⇩ CSV</a>' : '') . '</div>'
          . '<div class="adm-chips">' . $chips . '<span class="adm-count">' . h(at('a_n_users', ['n' => n($total)])) . '</span></div>';
    $canBulk = acc_can('users.limit', $me) || acc_can('users.manage', $me);
    $html .= '<form method="post" id="adm-bulk">' . acc_hidden(['do' => 'bulk', 'back' => $back]);
    if ($canBulk) {
        $acts = $s === 'bin' ? ['restore' => 'a_restore'] : ['ban' => 'a_ban7', 'unban' => 'a_unban', 'deactivate' => 'a_deactivate', 'activate' => 'a_activate', 'end_sessions' => 'a_end_sessions', 'verify' => 'a_verify', 'delete' => 'a_delete_short'];
        if ($me['role'] === 'super' && $s === 'bin') {
            $acts['purge'] = 'a_purge';
        }
        $btns = '';
        foreach ($acts as $a => $label) {
            $danger = in_array($a, ['ban', 'deactivate', 'delete', 'purge'], true);
            $btns .= '<button class="acc-mini' . ($danger ? ' danger' : '') . '" name="act" value="' . $a . '"' . ($danger ? ' onclick="return confirm(this.textContent+\'?\')"' : '') . '>' . h(at($label)) . '</button>';
        }
        if ($me['role'] === 'super' && $s !== 'bin') {
            $ro = '';
            foreach (['user', 'moderator', 'editor', 'admin'] as $r) {
                $ro .= '<option value="' . $r . '">' . h(acc_role_name($r)) . '</option>';
            }
            $btns .= '<span class="adm-role"><select name="role">' . $ro . '</select><button class="acc-mini" name="act" value="role">' . h(at('a_set_role')) . '</button></span>';
        }
        $html .= '<div class="adm-bulk" hidden><b><span class="adm-bulk-n">0</span> ' . h(at('a_chosen')) . '</b><input type="hidden" name="days" value="7">' . $btns . '</div>';
    }
    $html .= '<div class="acc-scroll"><table class="adm-table"><thead><tr>' . ($canBulk ? '<th class="adm-ck"><input type="checkbox" id="adm-all" aria-label="' . h(at('a_all')) . '"></th>' : '')
           . '<th>' . h(at('username')) . '</th><th>' . h(at('email')) . '</th><th>' . h(at('a_u_langs')) . '</th><th>' . h(at('a_joined')) . '</th><th>' . h(at('a_last_seen')) . '</th><th></th></tr></thead><tbody>';
    foreach ($rows as $u) {
        $langs = implode(', ', array_map(fn ($l) => ACC_LANGS[$l] ?? $l, array_slice(json_decode($u['languages'], true) ?: [], 0, 3)));
        $html .= '<tr' . (acc_state($u) !== '' ? ' class="acc-off"' : '') . '>' . ($canBulk ? '<td class="adm-ck">' . (acc_outranks($me, $u) ? '<input type="checkbox" name="ids[]" value="' . (int) $u['id'] . '">' : '') . '</td>' : '')
               . '<td><a class="adm-u" href="/admin/user/' . (int) $u['id'] . '"><span class="adm-av" aria-hidden="true">' . h(mb_strtoupper(mb_substr($u['username'], 0, 1))) . '</span><span><b>' . acc_at($u['username']) . '</b>'
               . (acc_online($u) ? ' <span class="acc-dot"></span>' : '') . ($u['display_name'] !== '' ? '<small>' . h($u['display_name']) . '</small>' : '') . '</span></a> ' . acc_status_pill($u) . '</td>'
               . '<td class="adm-mail">' . h($u['email']) . ($u['verified_at'] ? '' : ' <small class="adm-warn">!</small>') . '</td><td><small>' . h($langs) . '</small></td>'
               . '<td><small>' . h(acc_when((int) $u['created_at'])) . '</small></td><td><small>' . h(acc_when((int) $u['last_seen'])) . '</small></td><td class="adm-row-act">' . acc_row_menu($me, $u, $back) . '</td></tr>';
    }
    $html .= '</tbody></table></div></form>' . implode('', $GLOBALS['ACC_ROW_FORMS'] ?? []) . (!$rows ? '<p class="adm-empty">' . h(at('a_nobody')) . '</p>' : '');
    $pages = (int) ceil($total / ACC_PAGE);
    if ($pages > 1) {
        $html .= '<nav class="adm-pages">' . ($page > 1 ? '<a class="acc-mini" href="' . h($keep(['p' => $page - 1])) . '">‹</a>' : '') . '<span>' . $page . ' / ' . $pages . '</span>'
               . ($page < $pages ? '<a class="acc-mini" href="' . h($keep(['p' => $page + 1])) . '">›</a>' : '') . '</nav>';
    }
    return $html;
}

/** The ⋯ menu of a row: the quick actions, each one press (buttons of the bulk form with this one user). */
function acc_row_menu(array $me, array $u, string $back): string
{
    $items = '<a href="/admin/user/' . (int) $u['id'] . '">' . h(at('a_open_user')) . '</a><a href="/messages/@' . h($u['username']) . '">' . h(at('a_message_user')) . '</a>';
    $can = acc_outranks($me, $u);
    $manage = $can && acc_can('users.manage', $me);
    $limit = $can && ($manage || acc_can('users.limit', $me));
    $one = fn (string $act, string $label, string $cls = '') => '<button form="adm-one-' . (int) $u['id'] . '" name="do" value="' . $act . '"' . ($cls ? ' class="' . $cls . '"' : '') . '>' . h($label) . '</button>';
    $st = acc_state($u);
    if ($st === 'deleted') {
        $items .= $manage ? $one('restore', at('a_restore')) : '';
    } else {
        if ($manage) {
            $items .= $one('reset', at('a_reset_link')) . (!$u['verified_at'] ? $one('verify', at('a_verify')) : '');
        }
        if ($limit) {
            $items .= $one('end_sessions', at('a_end_sessions'))
                    . ($st === 'banned' ? $one('unban', at('a_unban')) : $one('ban', at('a_ban7'), 'danger'))
                    . ((int) $u['blocked'] ? $one('activate', at('a_activate')) : $one('deactivate', at('a_deactivate'), 'danger'));
        }
    }
    // the form of the row stands outside the table's form (forms cannot nest): acc_row_forms() prints it
    if ($limit || $manage) {
        $GLOBALS['ACC_ROW_FORMS'][] = '<form method="post" id="adm-one-' . (int) $u['id'] . '" class="adm-hidden">' . acc_hidden(['uid' => $u['id'], 'days' => 7, 'back' => $back]) . '</form>';
    }
    return '<details class="adm-menu"><summary aria-label="' . h(at('a_actions')) . '">⋯</summary><div>' . $items . '</div></details>';
}

function acc_admin_user(array $me, int $id): string
{
    $u = aq1('SELECT * FROM users WHERE id = ?', [$id]);
    if (!$u) {
        return '<p class="acc-note bad">404</p>';
    }
    $hid = fn (string $do, array $more = []) => acc_hidden(array_merge(['do' => $do, 'uid' => $u['id']], $more));
    $can = acc_outranks($me, $u);
    $manage = $can && acc_can('users.manage', $me);
    $limit = $can && ($manage || acc_can('users.limit', $me));
    $super = $me['role'] === 'super' && $u['role'] !== 'super' && (int) $u['id'] !== (int) $me['id'];
    $st = acc_state($u);
    $btn = fn (string $do, string $label, string $cls = '') => '<form method="post" class="inline">' . $hid($do) . '<button class="adm-btn ' . $cls . '">' . h($label) . '</button></form>';
    $dlg = fn (string $id, string $label, string $cls = '') => '<button type="button" class="adm-btn ' . $cls . '" data-dialog="' . $id . '">' . h($label) . '</button>';
    // the head: who, state, and the actions in one row
    $acts = '<a class="adm-btn" href="/messages/@' . h($u['username']) . '">✉ ' . h(at('a_message_user')) . '</a>';
    $dialogs = '';
    $box = fn (string $id, string $title, string $inner) => '<dialog id="' . $id . '" class="adm-dlg"><form method="post"><div class="adm-dlg-h"><h3>' . h($title) . '</h3><button type="button" class="adm-x" data-close aria-label="×">×</button></div>' . $inner . '</form></dialog>';
    if ($st === 'deleted') {
        $acts .= $manage ? $btn('restore', at('a_restore')) : '';
        if ($super) {
            $acts .= $dlg('d-purge', at('a_purge'), 'danger');
            $dialogs .= $box('d-purge', at('a_purge'), $hid('purge') . '<p class="acc-hint">' . h(at('a_purge_note')) . '</p>' . acc_input('confirm', at('a_confirm'), '', 'text', 'required autocomplete="off"') . '<button class="acc-go danger">' . h(at('a_purge')) . '</button>');
        }
    } else {
        if ($manage) {
            $acts .= $btn('reset', at('a_reset_link')) . (!$u['verified_at'] ? $btn('verify', at('a_verify')) : '');
        }
        if ($limit) {
            $acts .= $btn('end_sessions', at('a_end_sessions'))
                   . ($st === 'banned' ? $btn('unban', at('a_unban')) : $dlg('d-ban', at('a_ban'), 'danger'))
                   . ((int) $u['blocked'] ? $btn('activate', at('a_activate')) : $btn('deactivate', at('a_deactivate'), 'danger'));
            $opts = '';
            foreach ([1, 7, 30, 90, 365, 0] as $d) {
                $opts .= '<option value="' . $d . '"' . ($d === 7 ? ' selected' : '') . '>' . h($d ? at('a_days', ['n' => $d]) : at('a_forever')) . '</option>';
            }
            $dialogs .= $box('d-ban', at('a_ban'), $hid('ban') . '<label class="acc-f"><span>' . h(at('a_ban_for')) . '</span><select name="days">' . $opts . '</select></label>'
                      . acc_input('reason', at('a_reason'), '', 'text', 'maxlength="300"') . '<button class="acc-go danger">' . h(at('a_ban')) . '</button>');
        }
        $more = '';
        if ($manage) {
            $more .= '<button type="button" data-dialog="d-rename">' . h(at('a_rename')) . '</button><button type="button" data-dialog="d-email">' . h(at('a_email')) . '</button>';
            $dialogs .= $box('d-rename', at('a_rename'), $hid('rename') . acc_input('username', at('username'), $u['username'], 'text', 'required pattern="[a-z0-9._\-]{3,24}" autocapitalize="none"')
                      . '<p class="acc-hint">' . h(at('a_rename_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button>')
                      . $box('d-email', at('a_email'), $hid('email') . acc_input('email', at('email'), $u['email'], 'email', 'required') . '<p class="acc-hint">' . h(at('a_email_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button>');
            if ((int) $u['totp_on'] && ($u['role'] === 'user' || $me['role'] === 'super')) {
                $more .= '<button form="f-mfa">' . h(at('a_mfa_reset')) . '</button>';
                $dialogs .= '<form method="post" id="f-mfa" class="adm-hidden" data-confirm="' . h(at('a_mfa_reset')) . '?">' . $hid('mfa_reset') . '</form>';
            }
        }
        if ($super) {
            $more .= '<button type="button" data-dialog="d-role">' . h(at('a_set_role')) . '</button>';
            $ro = '';
            foreach (['user', 'moderator', 'editor', 'admin'] as $r) {
                $ro .= '<option value="' . $r . '"' . ($u['role'] === $r ? ' selected' : '') . '>' . h(acc_role_name($r)) . '</option>';
            }
            $dialogs .= $box('d-role', at('a_set_role'), $hid('role') . '<label class="acc-f"><span>' . h(at('a_role')) . '</span><select name="role">' . $ro . '</select></label><p class="acc-hint">' . h(at('a_role_note')) . '</p><button class="acc-go">' . h(at('save')) . '</button>');
        }
        if ($manage) {
            $more .= '<button type="button" class="danger" data-dialog="d-delete">' . h(at('a_delete')) . '</button>';
            $dialogs .= $box('d-delete', at('a_delete'), $hid('delete') . '<p class="acc-hint">' . h(at('a_delete_note', ['n' => ACC_BIN_DAYS])) . '</p>' . acc_input('confirm', at('a_confirm'), '', 'text', 'required autocomplete="off"') . '<button class="acc-go danger">' . h(at('a_delete')) . '</button>');
        }
        if ($more !== '') {
            $acts .= '<details class="adm-menu adm-more"><summary class="adm-btn">' . h(at('a_more')) . ' ▾</summary><div>' . $more . '</div></details>';
        }
    }
    $nm = (int) (aq1('SELECT COUNT(*) AS n FROM messages WHERE from_id = ? OR to_id = ?', [$u['id'], $u['id']])['n'] ?? 0);
    $nt = (int) (aq1('SELECT COUNT(*) AS n FROM translations WHERE user_id = ?', [$u['id']])['n'] ?? 0);
    $html = '<a class="adm-back" href="/admin/users">← ' . h(at('a_users')) . '</a>'
          . '<header class="adm-uh"><span class="adm-av big" aria-hidden="true">' . h(mb_strtoupper(mb_substr($u['username'], 0, 1))) . '</span><div class="adm-uh-t"><h1>' . acc_at($u['username'])
          . (acc_online($u) ? ' <span class="acc-dot"></span>' : '') . '</h1><p>' . acc_status_pill($u) . ' <span class="acc-small">' . h($u['email']) . ' · ' . h(at('a_joined')) . ' ' . h(acc_when((int) $u['created_at'])) . '</span></p>'
          . ($st === 'banned' ? '<p class="adm-warnline">' . h(acc_state_text($u)) . '</p>' : '')
          . ($st === 'deleted' ? '<p class="adm-warnline">' . h(at('a_delete_note', ['n' => ACC_BIN_DAYS])) . ' ' . h(acc_when((int) $u['deleted_at'] + ACC_BIN_DAYS * 86400)) . '</p>' : '')
          . '</div></header><div class="adm-acts">' . $acts . '</div>' . $dialogs;
    if (!$limit && !$super) {
        $html .= '<p class="acc-small">' . h(at('a_cannot')) . '</p>';
    }
    // the tabs
    $langs = implode(', ', array_map(fn ($l) => ACC_LANGS[$l] ?? $l, json_decode($u['languages'], true) ?: []));
    $info = [[at('display_name'), h($u['display_name'])], [at('a_u_langs'), h($langs)], [at('country'), h(trim($u['city'] . ', ' . $u['country'], ', '))],
             [at('website'), $u['website'] !== '' ? '<a href="' . h($u['website']) . '" rel="noopener nofollow" target="_blank">' . h($u['website']) . '</a>' : ''],
             [at('a_u_about'), nl2br(h($u['about']))], [at('email'), h($u['email']) . ($u['verified_at'] ? ' ✓' : ' <small>(' . h(at('a_u_unverified')) . ')</small>')],
             [at('a_last_seen'), h(acc_when((int) $u['last_seen']))], [at('mfa_title'), (int) $u['totp_on'] ? '✓' : '—'], [at('a_role'), h(acc_role_name($u['role']))]];
    $dl = '';
    foreach ($info as [$k, $v]) {
        if ($v !== '') {
            $dl .= '<dt>' . h($k) . '</dt><dd>' . $v . '</dd>';
        }
    }
    $se = aq('SELECT * FROM sessions WHERE user_id = ? ORDER BY last_seen DESC', [$u['id']]);
    $lg = aq('SELECT * FROM logins WHERE user_id = ? ORDER BY id DESC LIMIT 30', [$u['id']]);
    $ms = aq('SELECT m.*, f.username AS f_name, t.username AS t_name FROM messages m JOIN users f ON f.id = m.from_id JOIN users t ON t.id = m.to_id WHERE m.from_id = ? OR m.to_id = ? ORDER BY m.id DESC LIMIT 30', [$u['id'], $u['id']]);
    $tr = aq('SELECT * FROM translations WHERE user_id = ? ORDER BY id DESC', [$u['id']]);
    $tabs = ['t-profile' => at('a_profile'), 't-sessions' => at('sessions') . ' · ' . count($se), 't-logins' => at('a_logins'), 't-messages' => at('messages') . ' · ' . $nm,
             't-translations' => at('a_translations') . ' · ' . $nt];
    if (acc_can('log', $me)) {
        $tabs['t-log'] = at('a_log');
    }
    $html .= '<nav class="adm-tabs">';
    $first = true;
    foreach ($tabs as $k => $label) {
        $html .= '<a href="#' . $k . '"' . ($first ? ' aria-current="page"' : '') . '>' . h($label) . '</a>';
        $first = false;
    }
    $html .= '</nav>';
    $html .= '<section class="adm-pane" id="t-profile"><div class="adm-cols"><div class="adm-box"><dl class="acc-dl">' . $dl . '</dl></div><form class="adm-box" method="post">' . $hid('note')
           . '<label class="acc-f"><span>' . h(at('a_note_staff')) . '</span><textarea name="note" rows="6" maxlength="4000" placeholder="' . h(at('a_note_hint')) . '">' . h((string) ($u['staff_note'] ?? '')) . '</textarea></label>'
           . '<button class="acc-mini">' . h(at('save')) . '</button></form></div></section>';
    $list = fn (array $items) => $items ? '<ul class="acc-sess">' . implode('', $items) . '</ul>' : '<p class="adm-empty">—</p>';
    $html .= '<section class="adm-pane adm-box" id="t-sessions" hidden>' . $list(array_map(fn ($s) => '<li><span class="acc-who">' . h(acc_agent($s['agent'])) . '</span><span class="acc-when">'
           . h(at('a_since')) . ' ' . h(acc_when((int) $s['created_at'])) . ' · ' . h(acc_when((int) $s['last_seen'])) . '</span></li>', $se)) . '</section>';
    $html .= '<section class="adm-pane adm-box" id="t-logins" hidden>' . $list(array_map(fn ($l) => '<li><span class="acc-who"><span class="acc-pill ' . ($l['ok'] ? 'ok' : 'banned') . '">' . h($l['ok'] ? at('a_ok') : at('a_failed')) . '</span> '
           . h($l['method']) . ' · ' . h(acc_agent($l['agent'])) . '</span><span class="acc-when">' . h(acc_when((int) $l['at'])) . '</span></li>', $lg)) . '</section>';
    $html .= '<section class="adm-pane adm-box" id="t-messages" hidden>' . $list(array_map(fn ($m) => '<li><span class="acc-who">' . acc_at($m['f_name']) . ' → ' . acc_at($m['t_name']) . '</span><span class="acc-subj">'
           . h($m['subject']) . '</span><span class="acc-when">' . h(acc_when((int) $m['created_at'])) . '</span></li>', $ms)) . '</section>';
    $html .= '<section class="adm-pane adm-box" id="t-translations" hidden>' . $list(array_map(fn ($t) => '<li><span class="acc-who">' . h($t['book_title']) . '</span><span class="acc-st ' . h($t['status']) . '">'
           . h(acc_status($t['status'])) . '</span><span class="acc-when">' . h(acc_when((int) $t['created_at'])) . '</span></li>', $tr)) . '</section>';
    if (acc_can('log', $me)) {
        $html .= '<section class="adm-pane adm-box" id="t-log" hidden>' . acc_log_table(aq('SELECT * FROM audit WHERE target_id = ? OR actor_id = ? ORDER BY id DESC LIMIT 50', [$u['id'], $u['id']])) . '</section>';
    }
    return $html;
}

/** The roles: what each may do (a table every staff member sees) and who holds each; the super admin gives and
 *  takes them here (2026-12-19: "roller nerede? … diğer kullanıcılar da benzer bir tablo görse iyi olurdu"). */
function acc_admin_roles(array $me): string
{
    $cols = ['super', 'admin', 'editor', 'moderator', 'user'];
    $rows = [
        ['a_cap_panel', fn ($r) => $r !== 'user'],
        ['a_cap_users_see', fn ($r) => acc_can('users', ['role' => $r, 'id' => 0])],
        ['a_cap_users_limit', fn ($r) => acc_can('users.limit', ['role' => $r, 'id' => 0]) || acc_can('users.manage', ['role' => $r, 'id' => 0])],
        ['a_cap_users_manage', fn ($r) => acc_can('users.manage', ['role' => $r, 'id' => 0])],
        ['a_cap_announce', fn ($r) => acc_can('users.manage', ['role' => $r, 'id' => 0])],
        ['a_cap_messages', fn ($r) => acc_can('messages', ['role' => $r, 'id' => 0])],
        ['a_cap_translations', fn ($r) => acc_can('translations', ['role' => $r, 'id' => 0])],
        ['a_cap_export', fn ($r) => acc_can('export', ['role' => $r, 'id' => 0])],
        ['a_cap_reserved', fn ($r) => acc_can('reserved', ['role' => $r, 'id' => 0])],
        ['a_cap_mail', fn ($r) => acc_can('mail', ['role' => $r, 'id' => 0])],
        ['a_cap_log', fn ($r) => acc_can('log', ['role' => $r, 'id' => 0])],
        ['a_cap_staff', fn ($r) => $r === 'super'],
        ['a_cap_roles', fn ($r) => $r === 'super'],
        ['a_cap_backups', fn ($r) => $r === 'super'],
        ['a_cap_mfa', fn ($r) => $r !== 'user'],
    ];
    $count = [];
    foreach (aq('SELECT role, COUNT(*) AS n FROM users WHERE deleted_at = 0 GROUP BY role') as $c) {
        $count[$c['role']] = (int) $c['n'];
    }
    $html = '<p class="acc-small">' . h(at('a_roles_lead')) . '</p><div class="acc-scroll"><table class="adm-table adm-matrix"><thead><tr><th></th>';
    foreach ($cols as $r) {
        $html .= '<th class="' . ($r === $me['role'] ? 'me' : '') . '"><span class="acc-pill role-' . $r . '">' . h(acc_role_name($r)) . '</span><small>' . h(at('a_n_users', ['n' => n($count[$r] ?? 0)])) . '</small></th>';
    }
    $html .= '</tr></thead><tbody>';
    foreach ($rows as [$label, $has]) {
        $html .= '<tr><td>' . h(at($label)) . '</td>';
        foreach ($cols as $r) {
            $html .= '<td class="' . ($r === $me['role'] ? 'me' : '') . '">' . ($has($r) ? '<span class="adm-yes" aria-label="✓">✓</span>' : '<span class="adm-no" aria-label="—">—</span>') . '</td>';
        }
        $html .= '</tr>';
    }
    $html .= '</tbody></table></div>';
    // who holds each staff role
    $super = $me['role'] === 'super';
    $html .= '<div class="adm-roles">';
    foreach (['super', 'admin', 'editor', 'moderator'] as $r) {
        $people = aq('SELECT * FROM users WHERE role = ? AND deleted_at = 0 ORDER BY username', [$r]);
        $chips = '';
        foreach ($people as $u) {
            $chips .= '<span class="acc-chip">' . (acc_can('users', $me) ? '<a href="/admin/user/' . (int) $u['id'] . '">' . acc_at($u['username']) . '</a>' : acc_at($u['username']))
                    . ((int) $u['totp_on'] ? '' : ' <small class="adm-warn" title="' . h(at('a_no_mfa')) . '">!</small>')
                    . ($super && $r !== 'super' ? '<form method="post" class="inline">' . acc_hidden(['do' => 'role_by_name', 'username' => $u['username'], 'role' => 'user']) . '<button title="' . h(at('a_role_take')) . '">×</button></form>' : '') . '</span>';
        }
        $add = $super && $r !== 'super' ? '<form method="post" class="adm-inline adm-add">' . acc_hidden(['do' => 'role_by_name', 'role' => $r]) . '<input name="username" placeholder="' . h(at('username')) . '" required list="adm-names"><button class="acc-mini">' . h(at('a_add')) . '</button></form>' : '';
        $html .= '<section class="adm-box"><div class="adm-box-h"><h2><span class="acc-pill role-' . $r . '">' . h(acc_role_name($r)) . '</span></h2><small class="acc-small">' . h(at('a_role_d_' . $r)) . '</small></div>'
               . '<div class="adm-chiprow">' . ($chips !== '' ? $chips : '<span class="acc-small">—</span>') . '</div>' . $add . ($r === 'super' ? '<p class="acc-small">' . h(at('a_role_note')) . '</p>' : '') . '</section>';
    }
    if ($super) {
        $names = aq("SELECT username FROM users WHERE role = 'user' AND deleted_at = 0 AND verified_at IS NOT NULL ORDER BY last_seen DESC LIMIT 200");
        $html .= '<datalist id="adm-names">' . implode('', array_map(fn ($n) => '<option value="' . h($n['username']) . '">', $names)) . '</datalist>';
    }
    return $html . '</div>';
}

function acc_admin_search(array $me): string
{
    $q = trim((string) ($_GET['q'] ?? ''));
    if ($q === '') {
        return '<p class="adm-empty">' . h(at('a_find')) . '</p>';
    }
    $like = "%$q%";
    $html = '';
    if (acc_can('users', $me)) {
        $us = aq('SELECT * FROM users WHERE username LIKE ? OR email LIKE ? OR display_name LIKE ? ORDER BY deleted_at, created_at DESC LIMIT 20', [$like, $like, $like]);
        $html .= '<section class="adm-box"><h2>' . h(at('a_users')) . ' · ' . count($us) . '</h2>' . ($us ? '<ul class="adm-mini">' . implode('', array_map(fn ($u) => '<li><a href="/admin/user/' . (int) $u['id'] . '">' . acc_at($u['username'])
               . '</a> ' . acc_status_pill($u) . '<span>' . h($u['email']) . '</span></li>', $us)) . '</ul>' : '<p class="acc-small">—</p>') . '</section>';
    }
    if (acc_can('messages', $me)) {
        $ms = aq("SELECT m.*, f.username AS f_name FROM messages m JOIN users f ON f.id = m.from_id WHERE (m.subject LIKE ? OR m.body LIKE ?) AND m.to_id IN (SELECT id FROM users WHERE role != 'user') ORDER BY m.id DESC LIMIT 20", [$like, $like]);
        $html .= '<section class="adm-box"><h2>' . h(at('a_messages')) . ' · ' . count($ms) . '</h2>' . ($ms ? '<ul class="adm-mini">' . implode('', array_map(fn ($m) => '<li><a href="/messages/@' . h($m['f_name']) . '">' . h($m['subject'])
               . '</a><span>' . acc_at($m['f_name']) . ' · ' . h(acc_when((int) $m['created_at'])) . '</span></li>', $ms)) . '</ul>' : '<p class="acc-small">—</p>') . '</section>';
    }
    if (acc_can('translations', $me)) {
        $ts = aq('SELECT t.*, u.username FROM translations t JOIN users u ON u.id = t.user_id WHERE t.book_title LIKE ? OR t.translator LIKE ? OR t.notes LIKE ? ORDER BY t.id DESC LIMIT 20', [$like, $like, $like]);
        $html .= '<section class="adm-box"><h2>' . h(at('a_translations')) . ' · ' . count($ts) . '</h2>' . ($ts ? '<ul class="adm-mini">' . implode('', array_map(fn ($t) => '<li><a href="/admin/translations#tr' . (int) $t['id'] . '">' . h($t['book_title'])
               . '</a><span>' . acc_at($t['username']) . ' · ' . h(acc_status($t['status'])) . '</span></li>', $ts)) . '</ul>' : '<p class="acc-small">—</p>') . '</section>';
    }
    if (acc_can('log', $me)) {
        $html .= '<section class="adm-box"><h2>' . h(at('a_log')) . '</h2>' . acc_log_table(aq('SELECT * FROM audit WHERE actor LIKE ? OR action LIKE ? OR target LIKE ? OR detail LIKE ? ORDER BY id DESC LIMIT 20', [$like, $like, $like, $like])) . '</section>';
    }
    return $html;
}

function acc_admin_messages(): string
{
    $rows = aq("SELECT m.*, f.username AS f_name, t.username AS t_name FROM messages m JOIN users f ON f.id = m.from_id
                JOIN users t ON t.id = m.to_id WHERE m.to_id IN (SELECT id FROM users WHERE role != 'user') ORDER BY m.read_at IS NOT NULL, m.created_at DESC LIMIT 300");
    if (!$rows) {
        return '<p class="adm-empty">' . h(at('no_messages')) . '</p>';
    }
    $html = '<div class="adm-bar"><span></span><form method="post">' . acc_hidden(['do' => 'read']) . '<button class="acc-mini">' . h(at('a_mark_read')) . '</button></form></div><div class="adm-box adm-flush"><ul class="adm-inbox">';
    foreach ($rows as $m) {
        $html .= '<li class="' . ($m['read_at'] ? '' : 'unread') . '"><a href="/messages/@' . h($m['f_name']) . '"><span class="adm-av" aria-hidden="true">' . h(mb_strtoupper(mb_substr($m['f_name'], 0, 1))) . '</span>'
               . '<span class="adm-in-t"><b>' . acc_at($m['f_name']) . ' <small>→ ' . acc_at($m['t_name']) . '</small></b><span>' . h($m['subject']) . ' — ' . h(mb_substr($m['body'], 0, 140)) . '</span></span>'
               . '<span class="acc-when">' . h(acc_when((int) $m['created_at'])) . '</span></a></li>';
    }
    return $html . '</ul></div>';
}

function acc_admin_translations(): string
{
    $f = (string) ($_GET['f'] ?? 'open');
    $where = $f === 'all' ? '1 = 1' : ($f === 'done' ? "t.status IN ('accepted', 'rejected')" : "t.status IN ('received', 'reviewing')");
    $rows = aq("SELECT t.*, u.username FROM translations t JOIN users u ON u.id = t.user_id WHERE $where ORDER BY
                CASE t.status WHEN 'received' THEN 0 WHEN 'reviewing' THEN 1 ELSE 2 END, t.created_at DESC LIMIT 300");
    $chips = '';
    foreach (['open' => 'a_tr_open', 'done' => 'a_tr_done', 'all' => 'a_all'] as $k => $label) {
        $chips .= '<a class="acc-chip' . ($f === $k ? ' on' : '') . '" href="/admin/translations?f=' . $k . '">' . h(at($label)) . '</a>';
    }
    $html = '<div class="adm-chips">' . $chips . '</div>';
    if (!$rows) {
        return $html . '<p class="adm-empty">' . h(at('a_nothing')) . '</p>';
    }
    $html .= '<div class="acc-scroll"><table class="adm-table"><thead><tr><th>' . h(at('book')) . '</th><th>' . h(at('tr_language')) . '</th><th>' . h(at('a_l_by')) . '</th><th>' . h(at('a_file'))
           . '</th><th>' . h(at('status')) . '</th></tr></thead><tbody>';
    foreach ($rows as $t) {
        $sel = '';
        foreach (['received', 'reviewing', 'accepted', 'rejected'] as $s) {
            $sel .= '<option value="' . $s . '"' . ($t['status'] === $s ? ' selected' : '') . '>' . h(acc_status($s)) . '</option>';
        }
        $html .= '<tr id="tr' . (int) $t['id'] . '"><td><b>' . h($t['book_title']) . '</b><small>' . h($t['scope'] === 'part' ? at('scope_part') . ': ' . $t['part'] : at('scope_all'))
               . ($t['translator'] !== '' ? ' · ' . h($t['translator']) : '') . ($t['rights'] !== '' ? ' · ' . h($t['rights']) : '') . '</small>' . ($t['notes'] !== '' ? '<small class="adm-note">' . h(mb_substr($t['notes'], 0, 300)) . '</small>' : '') . '</td>'
               . '<td><small>' . h(ACC_LANGS[$t['language']] ?? $t['language']) . '</small></td><td><a href="/admin/search?q=' . rawurlencode($t['username']) . '">' . acc_at($t['username']) . '</a><small>' . h(acc_when((int) $t['created_at'])) . '</small></td>'
               . '<td>' . ($t['file_path'] !== '' ? '<a class="acc-mini" href="/admin/file/' . (int) $t['id'] . '">⇩ ' . h(mb_substr($t['file_name'], 0, 24)) . '</a>' : '') . ($t['link'] !== '' ? '<a class="acc-mini" href="' . h($t['link']) . '" rel="noopener nofollow" target="_blank">↗</a>' : '') . '</td>'
               . '<td><form method="post" class="adm-trf">' . acc_hidden(['do' => 'status', 'id' => $t['id'], 'back' => '/admin/translations?f=' . $f]) . '<select name="status" onchange="this.form.querySelector(\'button\').hidden=false">' . $sel . '</select>'
               . '<input name="note" value="' . h($t['admin_note']) . '" placeholder="' . h(at('a_note')) . '" oninput="this.form.querySelector(\'button\').hidden=false"><button class="acc-mini" hidden>' . h(at('save')) . '</button></form></td></tr>';
    }
    return $html . '</tbody></table></div>';
}

function acc_admin_announce(): string
{
    $opts = '<option value="all">' . h(at('a_an_all')) . '</option><option value="staff">' . h(at('a_staff')) . '</option>';
    foreach (ACC_LANGS as $code => $name) {
        $opts .= '<option value="lang:' . $code . '">' . h(at('a_an_lang', ['l' => $name])) . '</option>';
    }
    $past = aq("SELECT * FROM audit WHERE action = 'announce' ORDER BY id DESC LIMIT 10");
    return '<form class="adm-box" method="post">' . acc_hidden(['do' => 'announce']) . '<p class="acc-lead">' . h(at('a_an_lead')) . '</p>'
         . '<div class="acc-grid"><label class="acc-f"><span>' . h(at('a_an_who')) . '</span><select name="who">' . $opts . '</select></label>' . acc_input('subject', at('subject'), '', 'text', 'required maxlength="150"') . '</div>'
         . '<label class="acc-f"><span>' . h(at('message')) . '</span><textarea name="body" rows="7" required maxlength="10000"></textarea></label>'
         . '<label class="acc-check"><input type="checkbox" name="mail" value="1"> ' . h(at('a_an_mail')) . '</label><button class="acc-go">' . h(at('send')) . '</button></form>'
         . ($past ? '<section class="adm-box"><h2>' . h(at('a_an_past')) . '</h2>' . acc_log_table($past) . '</section>' : '');
}

function acc_admin_export(): string
{
    $html = '<div class="adm-cols"><section class="adm-box"><h2>' . h(at('a_x_users')) . '</h2><form method="post" class="adm-inline">' . acc_hidden(['do' => 'export_accounts'])
          . '<select name="format"><option value="csv">CSV</option><option value="json">JSON</option></select><button class="acc-go">' . h(at('a_x_go')) . '</button></form>'
          . '<p class="acc-small">' . h(at('a_x_list_note')) . '</p></section>';
    if (!function_exists('db') || !db()) {
        return $html . '</div><p class="acc-note warn">' . h(at('a_x_nodb')) . '</p>';
    }
    $html .= '<section class="adm-box"><h2>' . h(at('a_x_hadith')) . '</h2><p class="acc-small">' . h(at('a_x_hadith_lead')) . '</p></section></div>';
    $books = '';
    $grp = '';
    foreach (q('SELECT key, name, tradition FROM collections ORDER BY tradition = \'sunni\' DESC, tradition = \'shia\' DESC, name') as $b) {
        if ($grp !== $b['tradition']) {
            $grp = $b['tradition'];
            $books .= '<b class="adm-grp">' . h(ucfirst($grp)) . '</b>';
        }
        $books .= '<label class="acc-lang"><input type="checkbox" name="books[]" value="' . h($b['key']) . '" data-trad="' . h($b['tradition']) . '"> ' . h($b['name']) . '</label>';
    }
    $langs = '';
    $have = array_column(q("SELECT language, COUNT(*) AS c FROM editions WHERE language IS NOT NULL AND language != '' GROUP BY language
                            ORDER BY language = 'Arabic' DESC, language = 'Turkish' DESC, language = 'English' DESC, c DESC"), 'language');
    foreach ($have as $l) {
        $code = acc_lang_code($l);
        $langs .= '<label class="acc-lang"><input type="checkbox" name="langs[]" value="' . h($l) . '"' . (in_array($code, ['ar', lang()], true) ? ' checked' : '') . '> <span lang="' . h($code) . '">' . h(ACC_LANGS[$code] ?? $l) . '</span></label>';
    }
    $fo = '';
    foreach (['jsonl' => 'JSONL', 'json' => 'JSON', 'csv' => 'CSV', 'xlsx' => 'XLSX', 'sqlite' => 'SQLite', 'tei' => 'TEI XML'] as $k => $v) {
        $fo .= '<label class="acc-lang"><input type="radio" name="format" value="' . $k . '"' . ($k === 'jsonl' ? ' checked' : '') . '> ' . $v . '</label>';
    }
    return $html . '<form class="adm-box adm-xp" method="post">' . acc_hidden(['do' => 'export_hadith'])
         . '<div class="adm-x-row"><h3>' . h(at('a_x_books')) . '</h3><div><div class="adm-pick">'
         . '<button type="button" class="acc-mini" data-pick="all">' . h(at('a_pick_all')) . '</button><button type="button" class="acc-mini" data-pick="sunni">' . h(at('a_pick_sunni')) . '</button>'
         . '<button type="button" class="acc-mini" data-pick="shia">' . h(at('a_pick_shia')) . '</button><button type="button" class="acc-mini" data-pick="none">' . h(at('a_pick_none')) . '</button>'
         . '<span class="adm-pick-n" aria-live="polite"></span></div><div class="adm-x-books">' . $books . '</div></div></div>'
         . '<div class="adm-x-row"><h3>' . h(at('a_x_range')) . '</h3><div class="adm-inline"><input type="number" name="from" min="0" placeholder="' . h(at('a_x_from')) . '"><span>–</span><input type="number" name="to" min="0" placeholder="' . h(at('a_x_to')) . '"><small>' . h(at('a_x_range_note')) . '</small></div></div>'
         . '<div class="adm-x-row"><h3>' . h(at('a_x_langs')) . '</h3><div>' . $langs . '</div></div>'
         . '<div class="adm-x-row"><h3>' . h(at('a_x_include')) . '</h3><div><label class="acc-lang"><input type="checkbox" name="chains" value="1" checked> ' . h(at('a_x_chains')) . '</label><label class="acc-lang"><input type="checkbox" name="grades" value="1" checked> ' . h(at('a_x_grades')) . '</label></div></div>'
         . '<div class="adm-x-row"><h3>' . h(at('a_x_format')) . '</h3><div>' . $fo . '</div></div>'
         . '<div class="adm-x-go"><button class="acc-go">⇩ ' . h(at('a_x_go')) . '</button></div></form>';
}

function acc_admin_backups(): string
{
    $files = glob(acc_backup_dir() . '/accounts-*.zip') ?: [];
    usort($files, fn ($a, $b) => filemtime($b) <=> filemtime($a));
    $html = '<div class="adm-bar"><p class="acc-small">' . h(at('a_backup_lead', ['n' => ACC_BACKUPS_KEPT])) . '</p><form method="post">' . acc_hidden(['do' => 'backup'])
          . '<button class="acc-go">⛁ ' . h(at('a_backup_now')) . '</button></form></div>';
    $html .= '<div class="acc-scroll"><table class="adm-table"><thead><tr><th>' . h(at('a_file')) . '</th><th>' . h(at('date')) . '</th><th>' . h(at('a_size')) . '</th><th></th></tr></thead><tbody>';
    foreach ($files as $f) {
        $b = basename($f);
        $html .= '<tr><td><code>' . h($b) . '</code></td><td><small>' . h(acc_when((int) filemtime($f))) . '</small></td><td><small>' . h(n(round(filesize($f) / 1024))) . ' KB</small></td><td class="adm-row-act">'
               . '<a class="acc-mini" href="/admin/backups/get?f=' . rawurlencode($b) . '">⇩</a>'
               . '<form method="post" class="inline" data-confirm="' . h(at('a_remove')) . ': ' . h($b) . '?">' . acc_hidden(['do' => 'backup_del', 'f' => $b]) . '<button class="acc-mini danger">×</button></form></td></tr>';
    }
    $html .= '</tbody></table></div>' . (!$files ? '<p class="adm-empty">—</p>' : '');
    return $html . '<details class="adm-box adm-help"><summary>' . h(at('a_backup_how')) . '</summary><p class="acc-small">' . h(at('a_backup_auto')) . '</p><pre class="acc-pre">bash $HOME/isnady-web/deploy/accounts_backup.sh >/dev/null 2>&1</pre>'
         . '<p class="acc-small">' . h(at('a_backup_restore')) . '</p><pre class="acc-pre">ssh -t -p 65002 u947586552@82.25.96.82 \'bash ~/isnady-web/deploy/accounts_restore.sh accounts-YYYYMMDD-HHMMSS.zip\'</pre></details>';
}

function acc_admin_reserved(): string
{
    $html = '<div class="adm-bar"><p class="acc-small">' . h(at('a_reserved_note')) . '</p><form method="post" class="adm-inline">' . acc_hidden(['do' => 'reserve'])
          . '<input name="name" placeholder="' . h(at('username')) . '" required><button class="acc-mini">' . h(at('a_add')) . '</button></form></div><div class="adm-box adm-roles-chips">';
    foreach (aq('SELECT name FROM reserved ORDER BY name') as $r) {
        $html .= '<form method="post" class="inline acc-chip">' . acc_hidden(['do' => 'unreserve', 'name' => $r['name']]) . h($r['name']) . ' <button title="' . h(at('a_remove')) . '">×</button></form>';
    }
    return $html . '</div>';
}

/** What an e-mail was: from its kind, or (older lines) from its subject in any of the three languages. */
function acc_mail_kind(array $m): string
{
    $kinds = ['mail_verify', 'mail_login', 'mail_reset', 'mail_msg', 'mail_tr'];
    if (in_array($m['kind'] ?? '', $kinds, true)) {
        return $m['kind'];
    }
    if (str_contains($m['subject'], ': test')) {
        return 'test';
    }
    foreach ($kinds as $k) {
        foreach (AC_T[$k . '_subject'] as $subj) {
            $head = trim(explode('{', $subj)[0]);
            if ($head !== '' && str_starts_with($m['subject'], $head)) {
                return $k;
            }
        }
    }
    return '';
}

/** The E-mail page, simple (2026-12-19: "E-posta kısmında sadece e-postalar var. Adı soyadı, kullanıcı adı yok, olsa da
 *  tıklasan o hesaba gitse. Daha çok basitleştirmen, kolaylaştırman lazım"): who it went to, by name, one click to
 *  the account; what it was in words; sent or not, and why not. */
function acc_admin_mail(): string
{
    $c = acc_mail_config();
    $f = (string) ($_GET['f'] ?? '');
    $n = fn (string $sql, array $p = []) => (int) (aq1($sql, $p)['n'] ?? 0);
    $day = time() - 86400;
    $html = '<div class="adm-mailhead"><div><b>' . h($c ? ($c['from'] ?? $c['user']) : 'mail()') . '</b><span class="acc-small">' . h($c ? at('a_mail_via', ['host' => $c['host']]) : at('a_mail_none')) . '</span></div>'
          . '<div class="adm-mailnums"><span><b>' . n($n('SELECT COUNT(*) AS n FROM mail_log WHERE at > ? AND ok = 1', [$day])) . '</b>' . h(at('a_mail_sent24')) . '</span>'
          . '<span class="' . ($n('SELECT COUNT(*) AS n FROM mail_log WHERE at > ? AND ok = 0', [$day]) ? 'bad' : '') . '"><b>' . n($n('SELECT COUNT(*) AS n FROM mail_log WHERE at > ? AND ok = 0', [$day])) . '</b>' . h(at('a_mail_failed24')) . '</span></div>'
          . '<form method="post">' . acc_hidden(['do' => 'test']) . '<button class="adm-btn">' . h(at('a_mail_test')) . '</button></form></div>';
    $chips = '';
    foreach (['' => 'a_all', 'failed' => 'a_mail_f_failed', 'mail_verify' => 'a_mk_mail_verify', 'mail_login' => 'a_mk_mail_login', 'mail_reset' => 'a_mk_mail_reset', 'mail_msg' => 'a_mk_mail_msg', 'mail_tr' => 'a_mk_mail_tr'] as $k => $label) {
        $chips .= '<a class="acc-chip' . ($f === $k ? ' on' : '') . '" href="/admin/mail' . ($k !== '' ? '?f=' . $k : '') . '">' . h(at($label)) . '</a>';
    }
    $html .= '<div class="adm-chips">' . $chips . '</div>';
    $rows = aq('SELECT m.*, u.id AS uid, u.username, u.display_name FROM mail_log m LEFT JOIN users u ON u.email = m.to_addr COLLATE NOCASE'
             . ($f === 'failed' ? ' WHERE m.ok = 0' : '') . ' ORDER BY m.id DESC LIMIT 300');
    if ($f !== '' && $f !== 'failed') {
        $rows = array_values(array_filter($rows, fn ($m) => acc_mail_kind($m) === $f));
    }
    if (!$rows) {
        return $html . '<p class="adm-empty">' . h(at('a_nothing')) . '</p>';
    }
    $html .= '<div class="adm-box adm-flush"><ul class="adm-inbox adm-maillist">';
    foreach (array_slice($rows, 0, 150) as $m) {
        $kind = acc_mail_kind($m);
        $who = $m['uid']
            ? '<a class="adm-u" href="/admin/user/' . (int) $m['uid'] . '"><span class="adm-av" aria-hidden="true">' . h(mb_strtoupper(mb_substr($m['username'], 0, 1))) . '</span><span><b>'
              . h($m['display_name'] !== '' ? $m['display_name'] : '@' . $m['username']) . '</b><small>' . ($m['display_name'] !== '' ? acc_at($m['username']) . ' · ' : '') . h($m['to_addr']) . '</small></span></a>'
            : '<span class="adm-u"><span class="adm-av muted" aria-hidden="true">@</span><span><b>' . h($m['to_addr']) . '</b><small>' . h(at('a_mail_noacc')) . '</small></span></span>';
        $html .= '<li class="adm-mailrow">' . $who . '<span class="adm-mk">' . h($kind !== '' ? at('a_mk_' . $kind) : $m['subject']) . '</span>'
               . '<span class="acc-when">' . h(acc_when((int) $m['at'])) . '</span>'
               . ($m['ok'] ? '<span class="acc-pill ok">' . h(at('a_mail_ok_s')) . '</span>' : '<span class="acc-pill banned" title="' . h($m['error']) . '">' . h(at('a_mail_bad_s')) . '</span>')
               . (!$m['ok'] && $m['error'] !== '' ? '<small class="adm-mailerr">' . h(mb_substr($m['error'], 0, 200)) . '</small>' : '') . '</li>';
    }
    return $html . '</ul></div>';
}

function acc_log_table(array $rows): string
{
    if (!$rows) {
        return '<p class="adm-empty">—</p>';
    }
    $html = '<div class="acc-scroll"><table class="adm-table"><thead><tr><th>' . h(at('date')) . '</th><th>' . h(at('a_l_by')) . '</th><th>' . h(at('a_l_action'))
          . '</th><th>' . h(at('a_l_on')) . '</th><th>' . h(at('a_l_detail')) . '</th></tr></thead><tbody>';
    foreach ($rows as $r) {
        $html .= '<tr><td><small>' . h(acc_when((int) $r['at'])) . '</small></td><td>' . acc_at($r['actor']) . '</td><td><code class="adm-act-' . h(strtok($r['action'], '.')) . '">' . h($r['action']) . '</code></td><td>'
               . ($r['target'] !== '' ? ($r['target_id'] ? '<a href="/admin/user/' . (int) $r['target_id'] . '">' . acc_at($r['target']) . '</a>' : acc_at($r['target'])) : '')
               . '</td><td><small>' . h($r['detail']) . '</small></td></tr>';
    }
    return $html . '</tbody></table></div>';
}

function acc_admin_log(): string
{
    $q = trim((string) ($_GET['q'] ?? ''));
    $act = (string) ($_GET['a'] ?? '');
    $where = ['1 = 1'];
    $p = [];
    if ($q !== '') {
        $where[] = '(actor LIKE ? OR target LIKE ? OR detail LIKE ?)';
        array_push($p, "%$q%", "%$q%", "%$q%");
    }
    if ($act !== '') {
        $where[] = 'action LIKE ?';
        $p[] = $act . '%';
    }
    $chips = '';
    foreach (['' => 'a_all', 'user' => 'a_users', 'backup' => 'a_backups', 'export' => 'a_export', 'translation' => 'a_translations', 'mfa' => 'mfa_title', 'announce' => 'a_announce'] as $k => $label) {
        $chips .= '<a class="acc-chip' . ($act === $k ? ' on' : '') . '" href="/admin/log?' . http_build_query(array_filter(['a' => $k, 'q' => $q])) . '">' . h(at($label)) . '</a>';
    }
    return '<div class="adm-bar"><form class="adm-filter" method="get" action="/admin/log"><input type="hidden" name="a" value="' . h($act) . '"><input name="q" value="' . h($q) . '" placeholder="' . h(at('a_search')) . '"><button class="acc-mini">⌕</button></form></div>'
         . '<div class="adm-chips">' . $chips . '</div>' . acc_log_table(aq('SELECT * FROM audit WHERE ' . implode(' AND ', $where) . ' ORDER BY id DESC LIMIT 300', $p));
}
