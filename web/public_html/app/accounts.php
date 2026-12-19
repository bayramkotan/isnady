<?php
// isnady.net — accounts (0.0.33): sign up with a username and an e-mail (the rest is optional), the e-mail verified by
// a link; sign in with a password or with a link sent to the e-mail; a profile with the languages one speaks; messages
// between users and to the team; translations shared for a book (whole or a part) that isnady does not have; and the
// admin panel that follows all of it. Bayram (2026-12-18): "isnady'ye admin panel, kullanıcı girişleri yapalım …".
//
// The accounts live OUTSIDE public_html, in isnady-db/accounts/ (users.db, the uploaded files, mail.json): the
// site's update (deploy/update_site.sh) never touches them. Mail goes out through no-reply@isnady.net over SMTP
// (deploy/mail_setup.sh writes mail.json with the password; it never comes into the repository). The first admins:
// deploy/admin_account.sh (php app/accounts.php --admin NAME EMAIL, the password asked on the terminal).
declare(strict_types=1);

if (!defined('ISNADY_DATA')) {
    require __DIR__ . '/config.php';
}
require_once __DIR__ . '/totp.php';

define('ACC_DIR', ISNADY_DATA . '/accounts');
define('ACC_ONLINE', 300);                      // seen in the last five minutes: online
define('ACC_UPLOAD_MAX', 50 * 1024 * 1024);
const ACC_RESERVED = ['admin', 'administrator', 'bayram', 'kotan', 'kotantech', 'kotan-tech', 'isnady', 'root', 'system',
                      'support', 'help', 'info', 'noreply', 'no-reply', 'moderator', 'mod', 'staff', 'team', 'official',
                      'webmaster', 'postmaster', 'abuse', 'security', 'api', 'www', 'mail', 'null', 'undefined'];
const ACC_FILE_TYPES = ['txt', 'md', 'csv', 'tsv', 'json', 'xml', 'html', 'htm', 'doc', 'docx', 'odt', 'rtf', 'pdf', 'epub',
                        'zip', '7z', 'xls', 'xlsx', 'ods'];
// 0.0.34 (2026-12-19: "admin atama, super admin…"): the roles and what each may do. The super admin is made only
// over SSH (deploy/admin_account.sh --super) and never from the panel; staff (every role but user) must use the
// two-step sign-in, and staff never sign in by an e-mailed link
const ACC_RANK = ['user' => 0, 'moderator' => 1, 'editor' => 1, 'admin' => 2, 'super' => 3];
const ACC_PERMS = [
    'super' => ['*'],
    'admin' => ['overview', 'users', 'users.manage', 'messages', 'translations', 'export', 'reserved', 'mail', 'log'],
    'editor' => ['overview', 'translations'],
    'moderator' => ['overview', 'users', 'users.limit', 'messages'],
];
// the languages a user may say he speaks: the site's nineteen and others the hadith are read in
const ACC_LANGS = [
    'ar' => 'العربية', 'tr' => 'Türkçe', 'en' => 'English', 'fr' => 'Français', 'de' => 'Deutsch', 'es' => 'Español',
    'it' => 'Italiano', 'pt' => 'Português', 'nl' => 'Nederlands', 'ru' => 'Русский', 'id' => 'Bahasa Indonesia',
    'ms' => 'Bahasa Melayu', 'kk' => 'Қазақша', 'tt' => 'Татарча', 'az' => 'Azərbaycan türkcəsi', 'uz' => 'Oʻzbekcha',
    'tk' => 'Türkmençe', 'ky' => 'Кыргызча', 'tg' => 'Тоҷикӣ', 'ug' => 'ئۇيغۇرچە', 'bs' => 'Bosanski', 'sq' => 'Shqip',
    'fa' => 'فارسی', 'ur' => 'اردو', 'ps' => 'پښتو', 'ku' => 'Kurdî', 'bn' => 'বাংলা', 'hi' => 'हिन्दी', 'ta' => 'தமிழ்',
    'ml' => 'മലയാളം', 'gu' => 'ગુજરાતી', 'sd' => 'سنڌي', 'pa' => 'ਪੰਜਾਬੀ', 'sw' => 'Kiswahili', 'ha' => 'Hausa',
    'so' => 'Soomaali', 'am' => 'አማርኛ', 'wo' => 'Wolof', 'ber' => 'Tamaziɣt', 'zh' => '中文', 'ja' => '日本語',
    'ko' => '한국어', 'pl' => 'Polski', 'ro' => 'Română', 'bg' => 'Български', 'el' => 'Ελληνικά', 'he' => 'עברית',
];

// ----------------------------------------------------------------------------------------------------- the words

const AC_T = [
    'sign_in' => ['tr' => 'Giriş', 'en' => 'Sign in', 'ar' => 'الدخول'],
    'sign_up' => ['tr' => 'Üye ol', 'en' => 'Sign up', 'ar' => 'إنشاء حساب'],
    'sign_out' => ['tr' => 'Çıkış', 'en' => 'Sign out', 'ar' => 'الخروج'],
    'account' => ['tr' => 'Hesabım', 'en' => 'My account', 'ar' => 'حسابي'],
    'messages' => ['tr' => 'Mesajlar', 'en' => 'Messages', 'ar' => 'الرسائل'],
    'translations' => ['tr' => 'Meal paylaş', 'en' => 'Share a translation', 'ar' => 'شارك ترجمة'],
    'admin' => ['tr' => 'Yönetim', 'en' => 'Admin', 'ar' => 'الإدارة'],
    'username' => ['tr' => 'Kullanıcı adı', 'en' => 'Username', 'ar' => 'اسم المستخدم'],
    'email' => ['tr' => 'E-posta', 'en' => 'E-mail', 'ar' => 'البريد الإلكتروني'],
    'password' => ['tr' => 'Şifre', 'en' => 'Password', 'ar' => 'كلمة المرور'],
    'password_opt' => ['tr' => 'Şifre (isteğe bağlı, en az 10 karakter)', 'en' => 'Password (optional, at least 10 characters)', 'ar' => 'كلمة المرور (اختيارية، 10 أحرف على الأقل)'],
    'password_none' => ['tr' => 'Şifre koymazsanız e-postanıza gelen bağlantıyla girersiniz.', 'en' => 'Without a password you sign in with a link sent to your e-mail.', 'ar' => 'دون كلمة مرور تدخل برابط يُرسل إلى بريدك.'],
    'user_or_email' => ['tr' => 'Kullanıcı adı ya da e-posta', 'en' => 'Username or e-mail', 'ar' => 'اسم المستخدم أو البريد'],
    'join_lead' => ['tr' => 'Zorunlu olan yalnız kullanıcı adı ve e-posta. E-postanıza bir doğrulama bağlantısı göndereceğiz.', 'en' => 'Only a username and an e-mail are required. We will send a verification link to your e-mail.', 'ar' => 'المطلوب اسم مستخدم وبريد إلكتروني فقط. سنرسل إلى بريدك رابط تحقق.'],
    'join_privacy' => ['tr' => 'Hesaplar ve verileriniz', 'en' => 'Accounts and your data', 'ar' => 'الحسابات وبياناتك'],
    'send_link' => ['tr' => 'Bana giriş bağlantısı gönder', 'en' => 'Send me a sign-in link', 'ar' => 'أرسل إليّ رابط الدخول'],
    'or' => ['tr' => 'ya da', 'en' => 'or', 'ar' => 'أو'],
    'no_account' => ['tr' => 'Hesabınız yok mu?', 'en' => 'No account yet?', 'ar' => 'ليس لديك حساب؟'],
    'have_account' => ['tr' => 'Hesabınız var mı?', 'en' => 'Already have an account?', 'ar' => 'لديك حساب؟'],
    'link_sent' => ['tr' => 'Bu adrese kayıtlı bir hesap varsa bağlantı gönderildi. Gelen kutunuza (ve istenmeyenlere) bakın; bağlantı {m} dakika geçerli.', 'en' => 'If an account has this address, a link is on its way. Look in your inbox (and spam); the link works for {m} minutes.', 'ar' => 'إن كان لهذا العنوان حساب فقد أُرسل الرابط. انظر في صندوق الوارد (والرسائل غير المرغوبة)؛ الرابط صالح {m} دقيقة.'],
    'joined_check' => ['tr' => 'Hesabınız açıldı. Doğrulamak için {email} adresine gönderdiğimiz bağlantıya tıklayın.', 'en' => 'Your account is open. To verify it, click the link we sent to {email}.', 'ar' => 'فُتح حسابك. للتحقق منه اضغط الرابط الذي أرسلناه إلى {email}.'],
    'verified' => ['tr' => 'E-postanız doğrulandı.', 'en' => 'Your e-mail is verified.', 'ar' => 'تم التحقق من بريدك.'],
    'not_verified' => ['tr' => 'E-postanız henüz doğrulanmadı.', 'en' => 'Your e-mail is not verified yet.', 'ar' => 'لم يُتحقق من بريدك بعد.'],
    'resend' => ['tr' => 'Doğrulama bağlantısını yeniden gönder', 'en' => 'Send the verification link again', 'ar' => 'أعد إرسال رابط التحقق'],
    'link_bad' => ['tr' => 'Bu bağlantı geçersiz ya da süresi dolmuş. Yenisini isteyin.', 'en' => 'This link is not valid or has expired. Ask for a new one.', 'ar' => 'هذا الرابط غير صالح أو انتهت مدته. اطلب رابطًا جديدًا.'],
    'wrong' => ['tr' => 'Kullanıcı adı, e-posta ya da şifre yanlış.', 'en' => 'The username, e-mail or password is wrong.', 'ar' => 'اسم المستخدم أو البريد أو كلمة المرور خطأ.'],
    'blocked' => ['tr' => 'Bu hesap durduruldu.', 'en' => 'This account is suspended.', 'ar' => 'هذا الحساب موقوف.'],
    'too_many' => ['tr' => 'Çok fazla deneme oldu; biraz sonra yeniden deneyin.', 'en' => 'Too many attempts; try again a little later.', 'ar' => 'محاولات كثيرة؛ أعد المحاولة بعد قليل.'],
    'bad_form' => ['tr' => 'Form yeniden gönderilmeli; sayfayı yenileyip tekrar deneyin.', 'en' => 'The form must be sent again; reload the page and try once more.', 'ar' => 'يجب إرسال النموذج من جديد؛ حدّث الصفحة وأعد المحاولة.'],
    'u_rule' => ['tr' => '3–24 karakter: küçük harf, rakam, nokta, tire, alt çizgi.', 'en' => '3–24 characters: small letters, digits, dot, dash, underscore.', 'ar' => 'من 3 إلى 24 حرفًا: حروف لاتينية صغيرة وأرقام ونقطة وشرطة وشرطة سفلية.'],
    'u_taken' => ['tr' => 'Bu kullanıcı adı alınmış ya da ayrılmış.', 'en' => 'This username is taken or reserved.', 'ar' => 'اسم المستخدم هذا مأخوذ أو محجوز.'],
    'e_bad' => ['tr' => 'Geçerli bir e-posta yazın.', 'en' => 'Write a valid e-mail.', 'ar' => 'اكتب بريدًا صحيحًا.'],
    'e_taken' => ['tr' => 'Bu e-posta ile bir hesap var; giriş yapın.', 'en' => 'An account already has this e-mail; sign in.', 'ar' => 'لهذا البريد حساب؛ ادخل.'],
    'p_short' => ['tr' => 'Şifre en az 10 karakter olmalı.', 'en' => 'The password needs at least 10 characters.', 'ar' => 'تحتاج كلمة المرور إلى 10 أحرف على الأقل.'],
    'profile' => ['tr' => 'Profil', 'en' => 'Profile', 'ar' => 'الملف الشخصي'],
    'display_name' => ['tr' => 'Görünen ad', 'en' => 'Display name', 'ar' => 'الاسم الظاهر'],
    'languages' => ['tr' => 'Konuştuğunuz diller', 'en' => 'Languages you speak', 'ar' => 'اللغات التي تتكلمها'],
    'country' => ['tr' => 'Ülke', 'en' => 'Country', 'ar' => 'البلد'],
    'city' => ['tr' => 'Şehir', 'en' => 'City', 'ar' => 'المدينة'],
    'about' => ['tr' => 'Hakkınızda', 'en' => 'About you', 'ar' => 'نبذة عنك'],
    'website' => ['tr' => 'Web sitesi', 'en' => 'Website', 'ar' => 'الموقع'],
    'notify' => ['tr' => 'Yeni mesajı e-postayla bildir', 'en' => 'Tell me of a new message by e-mail', 'ar' => 'أعلمني بالرسالة الجديدة بالبريد'],
    'save' => ['tr' => 'Kaydet', 'en' => 'Save', 'ar' => 'حفظ'],
    'saved' => ['tr' => 'Kaydedildi.', 'en' => 'Saved.', 'ar' => 'تم الحفظ.'],
    'change_email' => ['tr' => 'E-postayı değiştir', 'en' => 'Change the e-mail', 'ar' => 'غيّر البريد'],
    'email_change_sent' => ['tr' => 'Yeni adrese bir doğrulama bağlantısı gönderdik; tıklayınca adres değişir.', 'en' => 'We sent a verification link to the new address; it changes when you click it.', 'ar' => 'أرسلنا رابط تحقق إلى العنوان الجديد؛ يتغير حين تضغطه.'],
    'set_password' => ['tr' => 'Şifre koy / değiştir', 'en' => 'Set or change the password', 'ar' => 'ضع كلمة مرور أو غيّرها'],
    'remove_password' => ['tr' => 'Şifreyi kaldır (yalnız bağlantıyla gir)', 'en' => 'Remove the password (sign in by link only)', 'ar' => 'أزل كلمة المرور (الدخول بالرابط فقط)'],
    'delete_account' => ['tr' => 'Hesabımı sil', 'en' => 'Delete my account', 'ar' => 'احذف حسابي'],
    'delete_confirm' => ['tr' => 'Onaylamak için kullanıcı adınızı yazın', 'en' => 'Write your username to confirm', 'ar' => 'اكتب اسم المستخدم للتأكيد'],
    'deleted' => ['tr' => 'Hesabınız ve mesajlarınız silindi.', 'en' => 'Your account and your messages are deleted.', 'ar' => 'حُذف حسابك ورسائلك.'],
    'inbox' => ['tr' => 'Gelen', 'en' => 'Inbox', 'ar' => 'الوارد'],
    'new_message' => ['tr' => 'Yeni mesaj', 'en' => 'New message', 'ar' => 'رسالة جديدة'],
    'to' => ['tr' => 'Kime (kullanıcı adı ya da e-posta)', 'en' => 'To (username or e-mail)', 'ar' => 'إلى (اسم المستخدم أو البريد)'],
    'to_team' => ['tr' => 'isnady ekibine yazın: kime kısmına admin yazın.', 'en' => 'To write to the isnady team, put admin in To.', 'ar' => 'للكتابة إلى فريق isnady اكتب admin في خانة «إلى».'],
    'subject' => ['tr' => 'Konu', 'en' => 'Subject', 'ar' => 'الموضوع'],
    'message' => ['tr' => 'Mesaj', 'en' => 'Message', 'ar' => 'الرسالة'],
    'send' => ['tr' => 'Gönder', 'en' => 'Send', 'ar' => 'أرسل'],
    'sent' => ['tr' => 'Gönderildi.', 'en' => 'Sent.', 'ar' => 'أُرسلت.'],
    'reply' => ['tr' => 'Yanıtla', 'en' => 'Reply', 'ar' => 'ردّ'],
    'no_user' => ['tr' => 'Bu kullanıcı adı ya da e-postayla doğrulanmış bir kullanıcı yok.', 'en' => 'No verified user has this username or e-mail.', 'ar' => 'لا يوجد مستخدم متحقق بهذا الاسم أو البريد.'],
    'need_verified' => ['tr' => 'Mesaj göndermek ve meal paylaşmak için e-postanızı doğrulayın.', 'en' => 'Verify your e-mail to send messages and share translations.', 'ar' => 'تحقق من بريدك لإرسال الرسائل ومشاركة الترجمات.'],
    'no_messages' => ['tr' => 'Henüz mesaj yok.', 'en' => 'No messages yet.', 'ar' => 'لا رسائل بعد.'],
    'unread' => ['tr' => 'okunmamış', 'en' => 'unread', 'ar' => 'غير مقروءة'],
    'online' => ['tr' => 'çevrimiçi', 'en' => 'online', 'ar' => 'متصل'],
    'tr_lead' => ['tr' => 'isnady\'de olmayan bir meali — kendi çevirinizi ya da izinle paylaşabileceğiniz bir meali — bir kitabın tamamı ya da bir kısmı için gönderin. Ekip inceler, durumunu buradan ve e-postayla bildirir.', 'en' => 'Send a translation isnady does not have — your own, or one you may share with permission — for a whole book or a part of it. The team reviews it and tells you here and by e-mail.', 'ar' => 'أرسل ترجمة ليست في isnady — ترجمتك أو ترجمة يحق لك مشاركتها — لكتاب كامل أو جزء منه. يراجعها الفريق ويخبرك هنا وبالبريد.'],
    'book' => ['tr' => 'Kitap', 'en' => 'Book', 'ar' => 'الكتاب'],
    'book_other' => ['tr' => 'Listede yok — adını yazın', 'en' => 'Not in the list — write its name', 'ar' => 'ليس في القائمة — اكتب اسمه'],
    'scope' => ['tr' => 'Kapsam', 'en' => 'Scope', 'ar' => 'النطاق'],
    'scope_all' => ['tr' => 'Kitabın tamamı', 'en' => 'The whole book', 'ar' => 'الكتاب كله'],
    'scope_part' => ['tr' => 'Bir kısmı', 'en' => 'A part', 'ar' => 'جزء منه'],
    'part' => ['tr' => 'Hangi kısım (bölüm, hadis numaraları…)', 'en' => 'Which part (chapters, hadith numbers…)', 'ar' => 'أي جزء (أبواب، أرقام أحاديث…)'],
    'tr_language' => ['tr' => 'Mealin dili', 'en' => 'The translation\'s language', 'ar' => 'لغة الترجمة'],
    'translator' => ['tr' => 'Mütercim', 'en' => 'Translator', 'ar' => 'المترجم'],
    'rights' => ['tr' => 'Hak durumu (kendi çevirim / izinliyim / kamu malı…)', 'en' => 'Rights (my own / I have permission / public domain…)', 'ar' => 'الحقوق (ترجمتي / لدي إذن / ملك عام…)'],
    'file' => ['tr' => 'Dosya (en çok 50 MB: txt, docx, pdf, epub, zip…)', 'en' => 'File (up to 50 MB: txt, docx, pdf, epub, zip…)', 'ar' => 'ملف (حتى 50 م.ب: txt وdocx وpdf وepub وzip…)'],
    'link' => ['tr' => 'ya da bağlantı', 'en' => 'or a link', 'ar' => 'أو رابط'],
    'notes' => ['tr' => 'Notlar', 'en' => 'Notes', 'ar' => 'ملاحظات'],
    'my_translations' => ['tr' => 'Gönderdiklerim', 'en' => 'What I sent', 'ar' => 'ما أرسلته'],
    'tr_received' => ['tr' => 'Meal alındı; teşekkürler. Durumunu buradan izleyebilirsiniz.', 'en' => 'The translation is received; thank you. Follow it here.', 'ar' => 'وصلت الترجمة؛ شكرًا. تابعها هنا.'],
    'tr_need' => ['tr' => 'Bir dosya ya da bağlantı ekleyin.', 'en' => 'Add a file or a link.', 'ar' => 'أضف ملفًا أو رابطًا.'],
    'tr_file_bad' => ['tr' => 'Bu dosya alınamadı (türü ya da boyutu).', 'en' => 'This file cannot be taken (its type or size).', 'ar' => 'لا يمكن قبول هذا الملف (نوعه أو حجمه).'],
    'st_received' => ['tr' => 'Alındı', 'en' => 'Received', 'ar' => 'وصلت'],
    'st_reviewing' => ['tr' => 'İnceleniyor', 'en' => 'Being reviewed', 'ar' => 'قيد المراجعة'],
    'st_accepted' => ['tr' => 'Kabul edildi', 'en' => 'Accepted', 'ar' => 'مقبولة'],
    'st_rejected' => ['tr' => 'Kabul edilmedi', 'en' => 'Not accepted', 'ar' => 'غير مقبولة'],
    'status' => ['tr' => 'Durum', 'en' => 'Status', 'ar' => 'الحالة'],
    'date' => ['tr' => 'Tarih', 'en' => 'Date', 'ar' => 'التاريخ'],
    'mail_verify_subject' => ['tr' => 'isnady: e-postanızı doğrulayın', 'en' => 'isnady: verify your e-mail', 'ar' => 'isnady: تحقق من بريدك'],
    'mail_verify_body' => ['tr' => "Selâm {u},\n\nisnady.net hesabınızın e-postasını doğrulamak için bu bağlantıya tıklayın ({h} saat geçerli):\n\n{link}\n\nBu hesabı siz açmadıysanız bu e-postayı silebilirsiniz.\n\nisnady · Kotan Tech", 'en' => "Salam {u},\n\nClick this link to verify the e-mail of your isnady.net account (it works for {h} hours):\n\n{link}\n\nIf you did not open this account, you can delete this e-mail.\n\nisnady · Kotan Tech", 'ar' => "السلام عليكم يا {u}،\n\nاضغط هذا الرابط للتحقق من بريد حسابك في isnady.net (صالح {h} ساعة):\n\n{link}\n\nإن لم تفتح هذا الحساب فاحذف هذه الرسالة.\n\nisnady · Kotan Tech"],
    'mail_login_subject' => ['tr' => 'isnady: giriş bağlantınız', 'en' => 'isnady: your sign-in link', 'ar' => 'isnady: رابط دخولك'],
    'mail_login_body' => ['tr' => "Selâm {u},\n\nisnady.net'e girmek için bu bağlantıya tıklayın ({m} dakika geçerli, bir kez):\n\n{link}\n\nBunu siz istemediyseniz bu e-postayı silebilirsiniz; hesabınıza kimse giremez.\n\nisnady · Kotan Tech", 'en' => "Salam {u},\n\nClick this link to sign in to isnady.net (it works once, for {m} minutes):\n\n{link}\n\nIf you did not ask for it, delete this e-mail; nobody can enter your account.\n\nisnady · Kotan Tech", 'ar' => "السلام عليكم يا {u}،\n\nاضغط هذا الرابط للدخول إلى isnady.net (مرة واحدة، صالح {m} دقيقة):\n\n{link}\n\nإن لم تطلبه فاحذف الرسالة؛ لا يستطيع أحد دخول حسابك.\n\nisnady · Kotan Tech"],
    'mail_msg_subject' => ['tr' => 'isnady: {from} size bir mesaj gönderdi', 'en' => 'isnady: {from} sent you a message', 'ar' => 'isnady: أرسل إليك {from} رسالة'],
    'mail_msg_body' => ['tr' => "Selâm {u},\n\n{from} size isnady.net'te bir mesaj gönderdi: «{subject}»\n\nOkumak ve yanıtlamak için: {link}\n\n(Bu bildirimleri Hesabım sayfasından kapatabilirsiniz.)\n\nisnady · Kotan Tech", 'en' => "Salam {u},\n\n{from} sent you a message on isnady.net: “{subject}”\n\nRead and reply: {link}\n\n(You can turn these notices off on My account.)\n\nisnady · Kotan Tech", 'ar' => "السلام عليكم يا {u}،\n\nأرسل إليك {from} رسالة في isnady.net: «{subject}»\n\nللقراءة والرد: {link}\n\n(يمكنك إيقاف هذه التنبيهات من صفحة حسابي.)\n\nisnady · Kotan Tech"],
    'mail_tr_subject' => ['tr' => 'isnady: meal başvurunuz — {status}', 'en' => 'isnady: your translation — {status}', 'ar' => 'isnady: ترجمتك — {status}'],
    'mail_tr_body' => ['tr' => "Selâm {u},\n\nGönderdiğiniz meal ({book}) için durum: {status}\n{note}\nAyrıntı: {link}\n\nisnady · Kotan Tech", 'en' => "Salam {u},\n\nThe translation you sent ({book}) is now: {status}\n{note}\nDetails: {link}\n\nisnady · Kotan Tech", 'ar' => "السلام عليكم يا {u}،\n\nحالة الترجمة التي أرسلتها ({book}): {status}\n{note}\nالتفاصيل: {link}\n\nisnady · Kotan Tech"],
    'privacy_title' => ['tr' => 'isnady.net hesapları ve verileriniz', 'en' => 'isnady.net accounts and your data', 'ar' => 'حسابات isnady.net وبياناتك'],
    'privacy_text' => ['tr' => ["Hesap isteğe bağlıdır; isnady uygulamaları ve sitenin kitapları hesapsız çalışır.", "Hesap açınca kullanıcı adınızı ve e-postanızı, sizin yazdığınız profil bilgilerini (görünen ad, diller, ülke, şehir, hakkınızda, web sitesi), mesajlarınızı, gönderdiğiniz meal dosyalarını, son görülme zamanınızı ve şifre koyduysanız şifrenin özetini (şifrenin kendisini değil) saklarız. IP adresleri yalnız kötüye kullanımı sınırlamak için, özetlenerek tutulur. Giriş yaptığınız cihazların tarayıcı adını ve son 200 giriş denemenizi (tarih, başarılı/başarısız) saklarız; bunları Hesabım sayfasından görür ve kapatabilirsiniz. İki adımlı doğrulamayı açarsanız anahtarı ve kurtarma kodlarının özetini saklarız.", "E-posta adresiniz başka kullanıcılara gösterilmez; size e-postanızla yazılabilmesi için yalnız eşleştirmede kullanılır. E-postayı yalnız doğrulama, giriş bağlantısı, mesaj bildirimi (kapatılabilir) ve meal başvurunuzun durumu için göndeririz; reklam ve paylaşım yoktur.", "Veriler Kotan Tech'in isnady.net sunucusunda tutulur. Hesabınızı Hesabım sayfasından istediğiniz an silebilirsiniz; hesabınız, profiliniz ve mesajlarınız silinir. Sorular: info@kotan.tech"],
                       'en' => ["An account is optional; the isnady apps and the site's books work without one.", "With an account we keep your username and e-mail, the profile you write (display name, languages, country, city, about, website), your messages, the translation files you send, when you were last seen, and, if you set a password, its hash (never the password itself). IP addresses are kept only to limit abuse, and only hashed. We keep the browser name of the devices you are signed in on and your last 200 sign-in attempts (date, success or not); you see and end them on My account. With the two-step sign-in on, we keep its key and the hashes of your recovery codes.", "Your e-mail is not shown to other users; it is used only to find you when someone writes to your e-mail. We send e-mail only for verification, sign-in links, message notices (which you can turn off) and the status of a translation you sent; no advertising, no sharing.", "The data is kept on Kotan Tech's isnady.net server. You can delete your account at any time on My account; your account, profile and messages are deleted. Questions: info@kotan.tech"],
                       'ar' => ["الحساب اختياري؛ تطبيقات isnady وكتب الموقع تعمل دونه.", "عند فتح حساب نحفظ اسم المستخدم والبريد، وما تكتبه في ملفك (الاسم الظاهر، اللغات، البلد، المدينة، النبذة، الموقع)، ورسائلك، وملفات الترجمة التي ترسلها، ووقت آخر ظهور، وإن وضعت كلمة مرور فبصمتها (لا الكلمة نفسها). عناوين IP تُحفظ لمنع الإساءة فقط، مبصومة. نحفظ اسم متصفح الأجهزة التي دخلت منها وآخر 200 محاولة دخول (التاريخ، ونجاحها أو لا)؛ تراها وتنهيها من صفحة حسابي. عند تفعيل التحقق بخطوتين نحفظ مفتاحه وبصمات رموز الاسترداد.", "لا يُعرض بريدك على المستخدمين الآخرين؛ يُستعمل فقط ليصل إليك من يكتب إلى بريدك. لا نرسل بريدًا إلا للتحقق وروابط الدخول وتنبيهات الرسائل (ويمكن إيقافها) وحالة ترجمتك؛ لا إعلان ولا مشاركة.", "تُحفظ البيانات على خادم isnady.net لدى Kotan Tech. يمكنك حذف حسابك متى شئت من صفحة حسابي؛ فيُحذف حسابك وملفك ورسائلك. للأسئلة: info@kotan.tech"]],
    // 0.0.34: two-step sign-in, sessions, bans
    'banned_until' => ['tr' => 'Bu hesap şu tarihe kadar yasaklı: {d}', 'en' => 'This account is banned until {d}', 'ar' => 'هذا الحساب محظور حتى {d}'],
    'forever' => ['tr' => 'süresiz', 'en' => 'further notice', 'ar' => 'أجل غير مسمّى'],
    'staff_password' => ['tr' => 'Ekip hesapları bağlantıyla değil, şifre ve doğrulama koduyla girer.', 'en' => 'Staff accounts sign in with the password and the code, not by a link.', 'ar' => 'يدخل حساب الفريق بكلمة المرور والرمز، لا بالرابط.'],
    'reset_now' => ['tr' => 'Şimdi yeni bir şifre koyun.', 'en' => 'Now set a new password.', 'ar' => 'ضع الآن كلمة مرور جديدة.'],
    'mfa_title' => ['tr' => 'İki adımlı doğrulama', 'en' => 'Two-step sign-in', 'ar' => 'التحقق بخطوتين'],
    'mfa_lead' => ['tr' => 'Doğrulayıcı uygulamanızdaki 6 haneli kodu yazın.', 'en' => 'Write the six-digit code from your authenticator app.', 'ar' => 'اكتب الرمز المكوّن من ستة أرقام من تطبيق المصادقة.'],
    'mfa_again' => ['tr' => 'Bu işlem için kodunuzu bir kez daha yazın.', 'en' => 'Write your code once more for this action.', 'ar' => 'اكتب رمزك مرة أخرى لهذا الإجراء.'],
    'mfa_code' => ['tr' => 'Kod (ya da kurtarma kodu)', 'en' => 'Code (or a recovery code)', 'ar' => 'الرمز (أو رمز استرداد)'],
    'mfa_verify' => ['tr' => 'Doğrula', 'en' => 'Verify', 'ar' => 'تحقّق'],
    'mfa_lost' => ['tr' => 'Telefonunuz yoksa kurtarma kodlarınızdan birini yazın. Onlar da yoksa ekibe info@kotan.tech adresinden yazın.', 'en' => 'Without your phone, write one of your recovery codes. Without those, write to the team at info@kotan.tech.', 'ar' => 'إن لم يكن هاتفك معك فاكتب أحد رموز الاسترداد، وإلا فراسل الفريق على info@kotan.tech.'],
    'code_wrong' => ['tr' => 'Kod yanlış ya da süresi geçmiş.', 'en' => 'The code is wrong or has expired.', 'ar' => 'الرمز خطأ أو انتهت مدته.'],
    'recovery_used' => ['tr' => 'Bir kurtarma kodu kullanıldı; {n} kod kaldı.', 'en' => 'A recovery code was used; {n} are left.', 'ar' => 'استُعمل رمز استرداد؛ بقي {n}.'],
    'recovery_title' => ['tr' => 'Kurtarma kodlarınız', 'en' => 'Your recovery codes', 'ar' => 'رموز الاسترداد'],
    'recovery_lead' => ['tr' => 'Bunları bir yere kaydedin: telefonunuz yanınızda değilken her biri bir kez giriş açar. Bir daha gösterilmezler.', 'en' => 'Keep these somewhere safe: each opens one sign-in when your phone is not at hand. They are not shown again.', 'ar' => 'احفظها في مكان آمن: كل رمز يفتح دخولًا واحدًا حين لا يكون هاتفك معك. لن تُعرض مرة أخرى.'],
    'recovery_left' => ['tr' => '{n} kurtarma kodu kaldı', 'en' => '{n} recovery codes left', 'ar' => 'بقي {n} من رموز الاسترداد'],
    'recovery_new' => ['tr' => 'Yeni kurtarma kodları', 'en' => 'New recovery codes', 'ar' => 'رموز استرداد جديدة'],
    'copy' => ['tr' => 'Kopyala', 'en' => 'Copy', 'ar' => 'انسخ'],
    'mfa_is_on' => ['tr' => 'Açık: girişte şifreden sonra kod sorulur.', 'en' => 'On: a code is asked after the password.', 'ar' => 'مفعّل: يُطلب رمز بعد كلمة المرور.'],
    'mfa_is_off' => ['tr' => 'Kapalı. Açarsanız girişte telefonunuzdaki kod da sorulur.', 'en' => 'Off. Turned on, sign-in also asks for the code on your phone.', 'ar' => 'غير مفعّل. عند تفعيله يُطلب أيضًا الرمز من هاتفك.'],
    'mfa_required' => ['tr' => 'Ekip hesaplarında iki adımlı doğrulama zorunludur; kurulmadan yönetim paneli açılmaz.', 'en' => 'Two-step sign-in is required for staff accounts; the admin panel does not open without it.', 'ar' => 'التحقق بخطوتين إلزامي لحسابات الفريق؛ لا تُفتح لوحة الإدارة دونه.'],
    'mfa_off' => ['tr' => 'Kapat', 'en' => 'Turn off', 'ar' => 'إيقاف'],
    'mfa_on' => ['tr' => 'Aç', 'en' => 'Turn on', 'ar' => 'تفعيل'],
    'mfa_setup' => ['tr' => 'Kur', 'en' => 'Set up', 'ar' => 'إعداد'],
    'mfa_manage' => ['tr' => 'Yönet', 'en' => 'Manage', 'ar' => 'إدارة'],
    'mfa_s1' => ['tr' => 'Telefonunuza bir doğrulayıcı uygulama kurun (Google Authenticator, Microsoft Authenticator, Aegis…).', 'en' => 'Install an authenticator app on your phone (Google Authenticator, Microsoft Authenticator, Aegis…).', 'ar' => 'ثبّت تطبيق مصادقة على هاتفك (Google Authenticator أو Microsoft Authenticator أو Aegis…).'],
    'mfa_s2' => ['tr' => 'Uygulamada “Ekle”ye basıp bu QR kodu okutun.', 'en' => 'Tap Add in the app and scan this QR code.', 'ar' => 'اضغط «إضافة» في التطبيق وامسح رمز QR هذا.'],
    'mfa_s3' => ['tr' => 'Uygulamanın gösterdiği 6 haneli kodu yazıp Aç düğmesine basın.', 'en' => 'Write the six-digit code the app shows and press Turn on.', 'ar' => 'اكتب الرمز ذا الأرقام الستة الذي يظهر واضغط «تفعيل».'],
    'mfa_key' => ['tr' => 'QR okutamıyorsanız bu anahtarı elle girin:', 'en' => 'If you cannot scan it, enter this key by hand:', 'ar' => 'إن تعذّر المسح فأدخل هذا المفتاح يدويًا:'],
    'sessions' => ['tr' => 'Açık oturumlar', 'en' => 'Signed-in devices', 'ar' => 'الأجهزة المتصلة'],
    'this_device' => ['tr' => 'bu cihaz', 'en' => 'this device', 'ar' => 'هذا الجهاز'],
    'end' => ['tr' => 'Kapat', 'en' => 'Sign out', 'ar' => 'إنهاء'],
    'end_others' => ['tr' => 'Diğerlerini kapat', 'en' => 'Sign out the others', 'ar' => 'أنهِ الأخرى'],
    'mail_reset_subject' => ['tr' => 'isnady: şifrenizi yenileyin', 'en' => 'isnady: set a new password', 'ar' => 'isnady: ضع كلمة مرور جديدة'],
    'mail_reset_body' => ['tr' => "Selâm {u},\n\nisnady ekibi hesabınız için şifre yenileme bağlantısı gönderdi. Bağlantıya tıklayıp yeni şifrenizi koyun ({m} dakika geçerli, bir kez):\n\n{link}\n\nBunu beklemiyorsanız bu e-postayı silebilirsiniz.\n\nisnady · Kotan Tech", 'en' => "Salam {u},\n\nThe isnady team sent you a link to set a new password. Click it and set your new password (it works once, for {m} minutes):\n\n{link}\n\nIf you did not expect this, delete this e-mail.\n\nisnady · Kotan Tech", 'ar' => "السلام عليكم يا {u}،\n\nأرسل إليك فريق isnady رابطًا لوضع كلمة مرور جديدة. اضغطه وضع كلمة مرورك الجديدة (مرة واحدة، صالح {m} دقيقة):\n\n{link}\n\nإن لم تتوقع هذا فاحذف الرسالة.\n\nisnady · Kotan Tech"],
    // the admin panel
    'a_overview' => ['tr' => 'Genel bakış', 'en' => 'Overview', 'ar' => 'نظرة عامة'],
    'a_users' => ['tr' => 'Kullanıcılar', 'en' => 'Users', 'ar' => 'المستخدمون'],
    'a_messages' => ['tr' => 'Ekibe gelen mesajlar', 'en' => 'Messages to the team', 'ar' => 'رسائل إلى الفريق'],
    'a_translations' => ['tr' => 'Meal başvuruları', 'en' => 'Translations sent', 'ar' => 'الترجمات المرسلة'],
    'a_reserved' => ['tr' => 'Ayrılmış adlar', 'en' => 'Reserved names', 'ar' => 'الأسماء المحجوزة'],
    'a_mail' => ['tr' => 'E-posta', 'en' => 'E-mail', 'ar' => 'البريد'],
    'a_total' => ['tr' => 'Kullanıcı', 'en' => 'Users', 'ar' => 'المستخدمون'],
    'a_verified' => ['tr' => 'Doğrulanmış', 'en' => 'Verified', 'ar' => 'متحقق'],
    'a_online' => ['tr' => 'Çevrimiçi', 'en' => 'Online', 'ar' => 'متصل'],
    'a_week' => ['tr' => 'Son 7 günde katılan', 'en' => 'Joined in 7 days', 'ar' => 'انضموا في 7 أيام'],
    'a_open' => ['tr' => 'Bekleyen meal', 'en' => 'Translations waiting', 'ar' => 'ترجمات تنتظر'],
    'a_unread' => ['tr' => 'Okunmamış mesaj', 'en' => 'Unread messages', 'ar' => 'رسائل غير مقروءة'],
    'a_langs' => ['tr' => 'Kullanıcıların dilleri', 'en' => 'Languages the users speak', 'ar' => 'لغات المستخدمين'],
    'a_search' => ['tr' => 'Ara: kullanıcı adı, e-posta, ad', 'en' => 'Search: username, e-mail, name', 'ar' => 'ابحث: الاسم، البريد'],
    'a_block' => ['tr' => 'Durdur', 'en' => 'Suspend', 'ar' => 'أوقف'],
    'a_unblock' => ['tr' => 'Aç', 'en' => 'Restore', 'ar' => 'أعد'],
    'a_make_admin' => ['tr' => 'Yönetici yap', 'en' => 'Make admin', 'ar' => 'اجعله مديرًا'],
    'a_drop_admin' => ['tr' => 'Yöneticilikten çıkar', 'en' => 'Drop admin', 'ar' => 'أزل الإدارة'],
    'a_last_seen' => ['tr' => 'Son görülme', 'en' => 'Last seen', 'ar' => 'آخر ظهور'],
    'a_joined' => ['tr' => 'Katıldı', 'en' => 'Joined', 'ar' => 'انضم'],
    'a_note' => ['tr' => 'Kullanıcıya not (e-postayla da gider)', 'en' => 'Note to the user (sent by e-mail too)', 'ar' => 'ملاحظة للمستخدم (تُرسل بالبريد أيضًا)'],
    'a_download' => ['tr' => 'İndir', 'en' => 'Download', 'ar' => 'تنزيل'],
    'a_add' => ['tr' => 'Ekle', 'en' => 'Add', 'ar' => 'أضف'],
    'a_remove' => ['tr' => 'Kaldır', 'en' => 'Remove', 'ar' => 'أزل'],
    'a_mail_ok' => ['tr' => 'E-posta ayarlı: {from} ({host})', 'en' => 'E-mail is set up: {from} ({host})', 'ar' => 'البريد مضبوط: {from} ({host})'],
    'a_mail_none' => ['tr' => 'E-posta ayarlı değil: sunucuda bash ~/isnady-web/deploy/mail_setup.sh çalıştırın. O zamana kadar PHP mail() denenir.', 'en' => 'E-mail is not set up: run bash ~/isnady-web/deploy/mail_setup.sh on the server. Until then PHP mail() is tried.', 'ar' => 'البريد غير مضبوط: شغّل bash ~/isnady-web/deploy/mail_setup.sh على الخادم. وحتى ذلك يُجرَّب mail().'],
    'a_mail_test' => ['tr' => 'Kendime deneme e-postası gönder', 'en' => 'Send a test e-mail to myself', 'ar' => 'أرسل بريد تجربة إلى نفسي'],
    'a_mail_log' => ['tr' => 'Son gönderilenler', 'en' => 'Last sent', 'ar' => 'آخر المرسل'],
    'a_reserved_note' => ['tr' => 'Bu adlarla kimse üye olamaz; yöneticiler deploy/admin_account.sh ile bu adlarla hesap açar.', 'en' => 'Nobody can sign up with these names; admins open accounts with them through deploy/admin_account.sh.', 'ar' => 'لا يمكن لأحد التسجيل بهذه الأسماء؛ يفتح المديرون بها حسابات عبر deploy/admin_account.sh.'],
    'a_only' => ['tr' => 'Bu sayfa yalnız yöneticiler içindir.', 'en' => 'This page is for admins only.', 'ar' => 'هذه الصفحة للمديرين فقط.'],
    'a_message_user' => ['tr' => 'Mesaj yaz', 'en' => 'Write', 'ar' => 'اكتب'],
    'admin_label' => ['tr' => 'isnady ekibi', 'en' => 'isnady team', 'ar' => 'فريق isnady'],
];

function at(string $key, array $vars = []): string
{
    $row = AC_T[$key] ?? (defined('AD_T') ? (AD_T[$key] ?? null) : null);
    $s = $row[lang()] ?? $row['en'] ?? $key;
    if (is_array($s)) {
        $s = implode("\n", $s);
    }
    foreach ($vars as $k => $v) {
        $s = str_replace('{' . $k . '}', (string) $v, $s);
    }
    return $s;
}

// ----------------------------------------------------------------------------------------------------- the store

function acc_db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }
    if (!is_dir(ACC_DIR . '/uploads')) {
        @mkdir(ACC_DIR . '/uploads', 0700, true);
    }
    $pdo = new PDO('sqlite:' . ACC_DIR . '/users.db', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                                                                   PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    $pdo->exec('PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON; PRAGMA busy_timeout = 4000');
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            verified_at INTEGER, password_hash TEXT, role TEXT NOT NULL DEFAULT 'user', display_name TEXT NOT NULL DEFAULT '',
            languages TEXT NOT NULL DEFAULT '[]', country TEXT NOT NULL DEFAULT '', city TEXT NOT NULL DEFAULT '',
            about TEXT NOT NULL DEFAULT '', website TEXT NOT NULL DEFAULT '', ui_lang TEXT NOT NULL DEFAULT 'en',
            notify INTEGER NOT NULL DEFAULT 1, blocked INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL,
            last_seen INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS tokens (
            hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, kind TEXT NOT NULL,
            data TEXT NOT NULL DEFAULT '', expires_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY, from_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            to_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, subject TEXT NOT NULL, body TEXT NOT NULL,
            created_at INTEGER NOT NULL, read_at INTEGER);
        CREATE INDEX IF NOT EXISTS messages_to ON messages(to_id, read_at);
        CREATE INDEX IF NOT EXISTS messages_from ON messages(from_id);
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            book_key TEXT NOT NULL DEFAULT '', book_title TEXT NOT NULL, scope TEXT NOT NULL, part TEXT NOT NULL DEFAULT '',
            language TEXT NOT NULL, translator TEXT NOT NULL DEFAULT '', rights TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '', file_name TEXT NOT NULL DEFAULT '', file_path TEXT NOT NULL DEFAULT '',
            file_size INTEGER NOT NULL DEFAULT 0, link TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'received',
            admin_note TEXT NOT NULL DEFAULT '', created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS reserved (name TEXT PRIMARY KEY COLLATE NOCASE);
        CREATE TABLE IF NOT EXISTS attempts (ip TEXT NOT NULL, action TEXT NOT NULL, at INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS attempts_ip ON attempts(ip, action, at);
        CREATE TABLE IF NOT EXISTS mail_log (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, to_addr TEXT NOT NULL,
            subject TEXT NOT NULL, ok INTEGER NOT NULL, error TEXT NOT NULL DEFAULT '');
    ");
    // 0.0.34: two-step sign-in, bans, the bin, sessions, the sign-in history and the log of the staff's actions
    // 0.0.37: what kind of e-mail each one was, for the panel's E-mail page
    if (!in_array('kind', array_column($pdo->query('PRAGMA table_info(mail_log)')->fetchAll(), 'name'), true)) {
        $pdo->exec("ALTER TABLE mail_log ADD COLUMN kind TEXT NOT NULL DEFAULT ''");
    }
    $cols = array_column($pdo->query('PRAGMA table_info(users)')->fetchAll(), 'name');
    foreach (['totp_secret' => "TEXT NOT NULL DEFAULT ''", 'totp_on' => 'INTEGER NOT NULL DEFAULT 0',
              'totp_last' => 'INTEGER NOT NULL DEFAULT 0', 'recovery' => "TEXT NOT NULL DEFAULT '[]'",
              'banned_until' => 'INTEGER NOT NULL DEFAULT 0', 'ban_reason' => "TEXT NOT NULL DEFAULT ''",
              'deleted_at' => 'INTEGER NOT NULL DEFAULT 0', 'staff_note' => "TEXT NOT NULL DEFAULT ''"] as $col => $def) {
        if (!in_array($col, $cols, true)) {
            $pdo->exec("ALTER TABLE users ADD COLUMN $col $def");
        }
    }
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at INTEGER NOT NULL, last_seen INTEGER NOT NULL, agent TEXT NOT NULL DEFAULT '', ip TEXT NOT NULL DEFAULT '',
            keep_hash TEXT NOT NULL DEFAULT '');
        CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
        CREATE TABLE IF NOT EXISTS logins (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            at INTEGER NOT NULL, ok INTEGER NOT NULL, method TEXT NOT NULL, ip TEXT NOT NULL DEFAULT '', agent TEXT NOT NULL DEFAULT '');
        CREATE INDEX IF NOT EXISTS logins_user ON logins(user_id, at);
        CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, actor_id INTEGER, actor TEXT NOT NULL,
            action TEXT NOT NULL, target_id INTEGER, target TEXT NOT NULL DEFAULT '', detail TEXT NOT NULL DEFAULT '');
        CREATE INDEX IF NOT EXISTS audit_at ON audit(at);
    ");
    if (!(int) $pdo->query('SELECT COUNT(*) FROM reserved')->fetchColumn()) {
        $ins = $pdo->prepare('INSERT OR IGNORE INTO reserved(name) VALUES (?)');
        foreach (ACC_RESERVED as $name) {
            $ins->execute([$name]);
        }
    }
    return $pdo;
}

function aq(string $sql, array $params = []): array
{
    $st = acc_db()->prepare($sql);
    $st->execute($params);
    return $st->fetchAll();
}

function aq1(string $sql, array $params = [])
{
    $st = acc_db()->prepare($sql);
    $st->execute($params);
    $row = $st->fetch();
    return $row === false ? null : $row;
}

function ax(string $sql, array $params = []): int
{
    $st = acc_db()->prepare($sql);
    $st->execute($params);
    return (int) acc_db()->lastInsertId();
}

// ----------------------------------------------------------------------------------------------------- the session

function acc_session(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    session_name('isnady_acc');
    session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true,
                               'samesite' => 'Lax']);
    session_start();
    if (empty($_SESSION['token'])) {
        $_SESSION['token'] = bin2hex(random_bytes(16));
    }
}

/** Only pages of the accounts start a session; elsewhere the cookie is read only when the visitor has one. */
function acc_has_cookie(): bool
{
    return isset($_COOKIE['isnady_acc']) || isset($_COOKIE['isnady_keep']);
}

function acc_field(): string
{
    acc_session();
    return '<input type="hidden" name="token" value="' . h($_SESSION['token']) . '">';
}

function acc_post_ok(): bool
{
    acc_session();
    return ($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && is_string($_POST['token'] ?? null)
        && hash_equals($_SESSION['token'], $_POST['token']) && ($_POST['website_url'] ?? '') === '';
}

function acc_user(): ?array
{
    static $me = false;
    if ($me !== false) {
        return $me;
    }
    $me = null;
    if (!acc_has_cookie()) {
        return null;
    }
    acc_session();
    $id = (int) ($_SESSION['uid'] ?? 0);
    // a session ended from another device, or by the staff, is gone from the table: it ends here too (0.0.34)
    if ($id && !aq1('SELECT 1 FROM sessions WHERE id = ? AND user_id = ?', [(string) ($_SESSION['sid'] ?? ''), $id])) {
        $id = 0;
        unset($_SESSION['uid'], $_SESSION['sid'], $_SESSION['mfa_at']);
    }
    if (!$id && isset($_COOKIE['isnady_keep']) && is_string($_COOKIE['isnady_keep'])) {
        $kh = hash('sha256', $_COOKIE['isnady_keep']);
        $t = aq1("SELECT user_id FROM tokens WHERE hash = ? AND kind = 'keep' AND expires_at > ?", [$kh, time()]);
        if ($t) {
            $id = (int) $t['user_id'];
            session_regenerate_id(true);
            $_SESSION['uid'] = $id;
            $_SESSION['sid'] = acc_session_open($id, $kh);
        }
    }
    if ($id) {
        $u = aq1('SELECT * FROM users WHERE id = ?', [$id]);
        if ($u && acc_state($u) === '') {
            $me = $u;
            if (time() - (int) $u['last_seen'] > 60) {
                ax('UPDATE users SET last_seen = ? WHERE id = ?', [time(), $id]);
                ax('UPDATE sessions SET last_seen = ? WHERE id = ?', [time(), (string) $_SESSION['sid']]);
            }
        } else {
            unset($_SESSION['uid'], $_SESSION['sid']);
        }
    }
    return $me;
}

/** A session of its own for each sign-in: listed on My account and in the panel, and ended from there. */
function acc_session_open(int $uid, string $keepHash = ''): string
{
    $sid = bin2hex(random_bytes(16));
    ax('INSERT INTO sessions(id, user_id, created_at, last_seen, agent, ip, keep_hash) VALUES (?, ?, ?, ?, ?, ?, ?)',
       [$sid, $uid, time(), time(), mb_substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 250), acc_ip(), $keepHash]);
    return $sid;
}

/** End sessions: one, or all of a user's but one; their 'keep me signed in' goes with them. */
function acc_sessions_end(int $uid, ?string $only = null, ?string $except = null): void
{
    $rows = aq('SELECT id, keep_hash FROM sessions WHERE user_id = ?', [$uid]);
    foreach ($rows as $r) {
        if (($only !== null && $r['id'] !== $only) || ($except !== null && $r['id'] === $except)) {
            continue;
        }
        ax('DELETE FROM sessions WHERE id = ?', [$r['id']]);
        if ($r['keep_hash'] !== '') {
            ax('DELETE FROM tokens WHERE hash = ?', [$r['keep_hash']]);
        }
    }
    if ($only === null && $except === null) {
        ax("DELETE FROM tokens WHERE user_id = ? AND kind = 'keep'", [$uid]);
    }
}

function acc_login(array $u, bool $keep = true, string $method = 'password'): void
{
    acc_session();
    session_regenerate_id(true);
    unset($_SESSION['mfa_uid'], $_SESSION['mfa_keep'], $_SESSION['mfa_next'], $_SESSION['mfa_method']);
    $_SESSION['uid'] = (int) $u['id'];
    $_SESSION['token'] = bin2hex(random_bytes(16));
    if ((int) $u['totp_on']) {
        $_SESSION['mfa_at'] = time();
    }
    $kh = '';
    if ($keep) {
        $raw = bin2hex(random_bytes(24));
        $kh = hash('sha256', $raw);
        ax("INSERT INTO tokens(hash, user_id, kind, expires_at) VALUES (?, ?, 'keep', ?)", [$kh, $u['id'], time() + 60 * 86400]);
        setcookie('isnady_keep', $raw, ['expires' => time() + 60 * 86400, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']),
                                        'httponly' => true, 'samesite' => 'Lax']);
    }
    $_SESSION['sid'] = acc_session_open((int) $u['id'], $kh);
    acc_login_note((int) $u['id'], true, $method);
    ax('UPDATE users SET last_seen = ?, ui_lang = ? WHERE id = ?', [time(), lang(), $u['id']]);
}

function acc_login_note(int $uid, bool $ok, string $method): void
{
    ax('INSERT INTO logins(user_id, at, ok, method, ip, agent) VALUES (?, ?, ?, ?, ?, ?)',
       [$uid, time(), $ok ? 1 : 0, $method, acc_ip(), mb_substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 250)]);
    ax('DELETE FROM logins WHERE user_id = ? AND id <= (SELECT MAX(id) - 200 FROM logins WHERE user_id = ?)', [$uid, $uid]);
}

/** After the password (or a link): the code of the authenticator app, when the account has it on. */
function acc_login_or_code(array $u, bool $keep, string $next, string $method): array
{
    if ((int) $u['totp_on']) {
        acc_session();
        $_SESSION['mfa_uid'] = (int) $u['id'];
        $_SESSION['mfa_keep'] = $keep;
        $_SESSION['mfa_next'] = $next;
        $_SESSION['mfa_method'] = $method;
        return acc_redirect('/signin/code');
    }
    acc_login($u, $keep, $method);
    return acc_redirect($next);
}

function acc_logout(): void
{
    acc_session();
    if (!empty($_SESSION['sid'])) {
        ax('DELETE FROM sessions WHERE id = ?', [(string) $_SESSION['sid']]);
    }
    if (isset($_COOKIE['isnady_keep']) && is_string($_COOKIE['isnady_keep'])) {
        ax('DELETE FROM tokens WHERE hash = ?', [hash('sha256', $_COOKIE['isnady_keep'])]);
    }
    setcookie('isnady_keep', '', ['expires' => time() - 3600, 'path' => '/']);
    $_SESSION = [];
    session_regenerate_id(true);
}

function acc_redirect(string $to): array
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        session_write_close();
    }
    header('Location: ' . $to, true, 303);
    exit;
}

function acc_flash(?string $msg = null, string $kind = 'ok'): string
{
    acc_session();
    if ($msg !== null) {
        $_SESSION['flash'] = [$msg, $kind];
        return '';
    }
    if (empty($_SESSION['flash'])) {
        return '';
    }
    [$m, $k] = $_SESSION['flash'];
    unset($_SESSION['flash']);
    return '<p class="acc-note ' . h($k) . '">' . h($m) . '</p>';
}

// ----------------------------------------------------------------------------------------------------- rules

function acc_ip(): string
{
    return hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . ACC_DIR);
}

/** At most $max tries of an action from one address in $window seconds. */
function acc_limited(string $action, int $max, int $window): bool
{
    ax('DELETE FROM attempts WHERE at < ?', [time() - 86400]);
    $n = (int) (aq1('SELECT COUNT(*) AS n FROM attempts WHERE ip = ? AND action = ? AND at > ?',
                    [acc_ip(), $action, time() - $window])['n'] ?? 0);
    if ($n >= $max) {
        return true;
    }
    ax('INSERT INTO attempts(ip, action, at) VALUES (?, ?, ?)', [acc_ip(), $action, time()]);
    return false;
}

function acc_username_ok(string $u): bool
{
    return (bool) preg_match('/^[a-z0-9](?:[a-z0-9._-]{1,22})[a-z0-9]$/', $u);
}

function acc_reserved(string $u): bool
{
    return aq1('SELECT 1 FROM reserved WHERE name = ?', [$u]) !== null;
}

function acc_find(string $who): ?array
{
    $who = trim($who);
    if ($who === '') {
        return null;
    }
    return aq1('SELECT * FROM users WHERE (username = ? OR email = ?) AND deleted_at = 0', [ltrim($who, '@'), $who]);
}

/** '' when the account may be used; else why not: deleted (in the bin), deactivated, banned. */
function acc_state(array $u): string
{
    if ((int) $u['deleted_at']) {
        return 'deleted';
    }
    if ((int) $u['blocked']) {
        return 'deactivated';
    }
    $b = (int) $u['banned_until'];
    if ($b === -1 || $b > time()) {
        return 'banned';
    }
    return '';
}

/** Why the account cannot sign in, in words. */
function acc_state_text(array $u): string
{
    return match (acc_state($u)) {
        'banned' => at('banned_until', ['d' => (int) $u['banned_until'] === -1 ? at('forever') : date('Y-m-d H:i', (int) $u['banned_until'])])
                    . ($u['ban_reason'] !== '' ? ' — ' . $u['ban_reason'] : ''),
        'deleted' => at('wrong'),
        default => at('blocked'),
    };
}

function acc_staff(?array $u = null): bool
{
    $u ??= acc_user();
    return $u !== null && ($u['role'] ?? 'user') !== 'user';
}

function acc_can(string $perm, ?array $u = null): bool
{
    $u ??= acc_user();
    if (!$u) {
        return false;
    }
    $p = ACC_PERMS[$u['role']] ?? [];
    return in_array('*', $p, true) || in_array($perm, $p, true);
}

/** May the actor act on the target? Only on someone of a lower rank; never on himself; a super admin on anyone but
 *  another super admin (those are changed only over SSH). */
function acc_outranks(array $actor, array $target): bool
{
    if ((int) $actor['id'] === (int) $target['id']) {
        return false;
    }
    if ($actor['role'] === 'super') {
        return $target['role'] !== 'super';
    }
    return (ACC_RANK[$actor['role']] ?? 0) > (ACC_RANK[$target['role']] ?? 0);
}

/** The log of the staff's actions: who, when, what, on whom. */
function acc_log(string $action, ?array $target = null, string $detail = ''): void
{
    $me = acc_user();
    ax('INSERT INTO audit(at, actor_id, actor, action, target_id, target, detail) VALUES (?, ?, ?, ?, ?, ?, ?)',
       [time(), $me['id'] ?? null, $me ? $me['username'] : 'ssh', $action, $target['id'] ?? null, $target['username'] ?? '', mb_substr($detail, 0, 500)]);
}

/** @name, kept left to right inside Arabic text. */
function acc_at(string $name): string
{
    return '<bdi dir="ltr">@' . h($name) . '</bdi>';
}

/** A browser's name in a few words: "Chrome · Android", "Firefox · Linux". */
function acc_agent(string $ua): string
{
    $b = preg_match('~Edg/~', $ua) ? 'Edge' : (preg_match('~OPR/|Opera~', $ua) ? 'Opera' : (preg_match('~Firefox/~', $ua) ? 'Firefox'
       : (preg_match('~Chrome/~', $ua) ? 'Chrome' : (preg_match('~Safari/~', $ua) ? 'Safari' : (preg_match('~curl|python|php~i', $ua) ? 'Script' : '?')))));
    $o = preg_match('~Android~', $ua) ? 'Android' : (preg_match('~iPhone|iPad~', $ua) ? 'iOS' : (preg_match('~Windows~', $ua) ? 'Windows'
       : (preg_match('~Mac OS~', $ua) ? 'macOS' : (preg_match('~Linux~', $ua) ? 'Linux' : ''))));
    return $b . ($o !== '' ? ' · ' . $o : '');
}

function acc_name(array $u): string
{
    return $u['display_name'] !== '' ? $u['display_name'] : $u['username'];
}

function acc_admin(?array $u = null): bool
{
    return acc_staff($u);
}

function acc_when(int $t): string
{
    return $t ? date('Y-m-d H:i', $t) : '—';
}

function acc_online(array $u): bool
{
    return time() - (int) $u['last_seen'] < ACC_ONLINE;
}

/** A link of the site, absolute, for an e-mail. */
function acc_abs(string $path): string
{
    $host = $_SERVER['HTTP_HOST'] ?? 'isnady.net';
    $scheme = !empty($_SERVER['HTTPS']) || $host === 'isnady.net' ? 'https' : 'http';
    return $scheme . '://' . $host . $path;
}

/** A one-time link: its token kept hashed, so a copy of the database opens nothing. */
function acc_token(int $uid, string $kind, int $ttl, string $data = ''): string
{
    ax('DELETE FROM tokens WHERE expires_at < ?', [time()]);
    $raw = bin2hex(random_bytes(24));
    ax('INSERT INTO tokens(hash, user_id, kind, data, expires_at) VALUES (?, ?, ?, ?, ?)',
       [hash('sha256', $raw), $uid, $kind, $data, time() + $ttl]);
    return $raw;
}

// ----------------------------------------------------------------------------------------------------- mail

function acc_mail_config(): ?array
{
    $f = ACC_DIR . '/mail.json';
    if (!is_file($f)) {
        return null;
    }
    $c = json_decode((string) file_get_contents($f), true);
    return is_array($c) && !empty($c['host']) && !empty($c['user']) ? $c : null;
}

/** An e-mail in plain text, in UTF-8: over SMTP with no-reply@isnady.net (mail.json), else PHP's mail(). */
function acc_mail(string $to, string $subject, string $text, string $kind = ''): bool
{
    $c = acc_mail_config();
    $from = $c['from'] ?? 'no-reply@isnady.net';
    $name = $c['name'] ?? 'isnady';
    $headers = ['From' => '=?UTF-8?B?' . base64_encode($name) . '?= <' . $from . '>', 'To' => $to,
                'Subject' => '=?UTF-8?B?' . base64_encode($subject) . '?=', 'Date' => date('r'),
                'Message-ID' => '<' . bin2hex(random_bytes(12)) . '@isnady.net>', 'MIME-Version' => '1.0',
                'Content-Type' => 'text/plain; charset=UTF-8', 'Content-Transfer-Encoding' => 'base64',
                'Auto-Submitted' => 'auto-generated'];
    $body = chunk_split(base64_encode($text));
    $error = '';
    if ($c) {
        $ok = acc_smtp($c, $from, $to, $headers, $body, $error);
    } else {
        unset($headers['To'], $headers['Subject']);
        $hs = '';
        foreach ($headers as $k => $v) {
            $hs .= $k . ': ' . $v . "\r\n";
        }
        $ok = @mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, rtrim($hs), '-f' . $from);
        $error = $ok ? '' : 'mail() failed (no mail.json)';
    }
    ax('INSERT INTO mail_log(at, to_addr, subject, ok, error, kind) VALUES (?, ?, ?, ?, ?, ?)', [time(), $to, $subject, $ok ? 1 : 0, $error, $kind]);
    ax('DELETE FROM mail_log WHERE id <= (SELECT MAX(id) - 500 FROM mail_log)');
    return $ok;
}

function acc_smtp(array $c, string $from, string $to, array $headers, string $body, string &$error): bool
{
    $port = (int) ($c['port'] ?? 465);
    $host = ($port === 465 ? 'ssl://' : 'tcp://') . $c['host'];
    $s = @stream_socket_client($host . ':' . $port, $errno, $errstr, 15);
    if (!$s) {
        $error = "connect: $errstr";
        return false;
    }
    stream_set_timeout($s, 15);
    $read = function () use ($s): string {
        $out = '';
        while (($line = fgets($s, 1024)) !== false) {
            $out .= $line;
            if (strlen($line) < 4 || $line[3] === ' ') {
                break;
            }
        }
        return $out;
    };
    $say = function (string $cmd, array $want) use ($s, $read, &$error): bool {
        if ($cmd !== '') {
            fwrite($s, $cmd . "\r\n");
        }
        $r = $read();
        if (!in_array((int) substr($r, 0, 3), $want, true)) {
            $error = trim(($cmd !== '' && !str_starts_with($cmd, 'AUTH') ? $cmd . ' → ' : '') . $r);
            return false;
        }
        return true;
    };
    $ok = $say('', [220]) && $say('EHLO isnady.net', [250]);
    if ($ok && $port === 587) {
        $ok = $say('STARTTLS', [220]) && stream_socket_enable_crypto($s, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)
           && $say('EHLO isnady.net', [250]);
    }
    $ok = $ok && $say('AUTH LOGIN', [334]) && $say(base64_encode($c['user']), [334]) && $say(base64_encode($c['pass']), [235])
       && $say('MAIL FROM:<' . $from . '>', [250]) && $say('RCPT TO:<' . $to . '>', [250, 251]) && $say('DATA', [354]);
    if ($ok) {
        $data = '';
        foreach ($headers as $k => $v) {
            $data .= $k . ': ' . $v . "\r\n";
        }
        $data .= "\r\n" . str_replace("\n.", "\n..", $body) . "\r\n.";
        $ok = $say($data, [250]);
    }
    @fwrite($s, "QUIT\r\n");
    fclose($s);
    return $ok;
}

function acc_mail_in(array $u, string $key, array $vars): bool
{
    $GLOBALS['ACC_FORCE_LANG'] = in_array($u['ui_lang'], ['ar', 'tr', 'en'], true) ? $u['ui_lang'] : (in_array(lang(), ['ar', 'tr'], true) ? lang() : 'en');
    $subject = acc_say($key . '_subject', $vars);
    $body = acc_say($key . '_body', $vars);
    unset($GLOBALS['ACC_FORCE_LANG']);
    return acc_mail($u['email'], $subject, $body, $key);
}

/** The words of an e-mail in the language its reader used last on the site. */
function acc_say(string $key, array $vars): string
{
    $code = $GLOBALS['ACC_FORCE_LANG'] ?? lang();
    $s = AC_T[$key][$code] ?? AC_T[$key]['en'];
    foreach ($vars as $k => $v) {
        $s = str_replace('{' . $k . '}', (string) $v, $s);
    }
    return $s;
}

function acc_send_verify(array $u, string $email = '', string $kind = 'verify'): bool
{
    $raw = acc_token((int) $u['id'], $kind, 48 * 3600, $email);
    $to = $email !== '' ? array_merge($u, ['email' => $email]) : $u;
    return acc_mail_in($to, 'mail_verify', ['u' => $u['username'], 'h' => 48, 'link' => acc_abs('/auth/' . $raw)]);
}

// ----------------------------------------------------------------------------------------------------- the pages

function acc_route(array $parts): ?array
{
    $p0 = $parts[0] ?? '';
    if (!in_array($p0, ['join', 'signin', 'signout', 'auth', 'account', 'messages', 'translations', 'admin'], true)) {
        return null;
    }
    acc_session();
    acc_user();
    return match (true) {
        $parts === ['join'] => acc_page_join(),
        $parts === ['signin'] => acc_page_signin(),
        $parts === ['signin', 'code'] => acc_page_code(),
        $parts === ['account', 'mfa'] => acc_page_mfa(),
        $parts === ['signout'] => acc_page_signout(),
        count($parts) === 2 && $p0 === 'auth' => acc_page_auth($parts[1]),
        $parts === ['account'] => acc_page_account(),
        $parts === ['account', 'privacy'] => acc_page_privacy(),
        $p0 === 'messages' => acc_page_messages(array_slice($parts, 1)),
        $parts === ['translations'] => acc_page_translations(),
        $p0 === 'admin' => acc_page_admin(array_slice($parts, 1)),
        default => null,
    };
}

function acc_shell(string $title, string $inner, string $tab = ''): array
{
    $me = acc_user();
    $nav = '';
    if ($me) {
        $unread = (int) (aq1('SELECT COUNT(*) AS n FROM messages WHERE to_id = ? AND read_at IS NULL', [$me['id']])['n'] ?? 0);
        $links = ['account' => at('account'), 'messages' => at('messages') . ($unread ? ' <b class="acc-badge">' . $unread . '</b>' : ''),
                  'translations' => at('translations')];
        if (acc_admin($me)) {
            $links['admin'] = at('admin');
        }
        foreach ($links as $href => $label) {
            $nav .= '<a href="/' . $href . '"' . ($tab === $href ? ' aria-current="page"' : '') . '>' . $label . '</a>';
        }
        $nav .= '<form method="post" action="/signout" class="acc-out">' . acc_field() . '<button>' . h(at('sign_out')) . '</button></form>';
        $nav = '<nav class="acc-nav"><span class="acc-me">' . acc_at($me['username']) . '</span>' . $nav . '</nav>';
    }
    return [$title, '<div class="acc">' . $nav . acc_flash() . $inner . '</div>', 'account'];
}

function acc_input(string $name, string $label, string $value = '', string $type = 'text', string $extra = ''): string
{
    return '<label class="acc-f"><span>' . h($label) . '</span><input type="' . $type . '" name="' . $name . '" value="'
         . h($value) . '" ' . $extra . '></label>';
}

function acc_trap(): string
{
    // a field people never see: forms that fill it are robots
    return '<input class="acc-trap" type="text" name="website_url" tabindex="-1" autocomplete="off" aria-hidden="true">';
}

function acc_page_join(): array
{
    if (acc_user()) {
        return acc_redirect('/account');
    }
    $err = [];
    $u = strtolower(trim((string) ($_POST['username'] ?? '')));
    $e = trim((string) ($_POST['email'] ?? ''));
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
        if (!acc_post_ok()) {
            $err[] = at('bad_form');
        } elseif (acc_limited('join', 5, 3600)) {
            $err[] = at('too_many');
        } else {
            $pw = (string) ($_POST['password'] ?? '');
            if (!acc_username_ok($u)) {
                $err[] = at('u_rule');
            } elseif (acc_reserved($u) || aq1('SELECT 1 FROM users WHERE username = ?', [$u])) {
                $err[] = at('u_taken');
            }
            if (!filter_var($e, FILTER_VALIDATE_EMAIL) || strlen($e) > 190) {
                $err[] = at('e_bad');
            } elseif (aq1('SELECT 1 FROM users WHERE email = ?', [$e])) {
                $err[] = at('e_taken');
            }
            if ($pw !== '' && mb_strlen($pw) < 10) {
                $err[] = at('p_short');
            }
            if (!$err) {
                $id = ax('INSERT INTO users(username, email, password_hash, created_at, last_seen, ui_lang) VALUES (?, ?, ?, ?, ?, ?)',
                         [$u, $e, $pw !== '' ? password_hash($pw, PASSWORD_DEFAULT) : null, time(), time(), lang()]);
                $user = aq1('SELECT * FROM users WHERE id = ?', [$id]);
                acc_send_verify($user);
                acc_login($user);
                acc_flash(at('joined_check', ['email' => $e]));
                return acc_redirect('/account');
            }
        }
    }
    $form = '<form class="acc-card acc-narrow" method="post" action="/join">' . acc_field() . acc_trap()
          . '<h1>' . h(at('sign_up')) . '</h1><p class="acc-lead">' . h(at('join_lead')) . '</p>'
          . ($err ? '<p class="acc-note bad">' . implode('<br>', array_map('h', $err)) . '</p>' : '')
          . acc_input('username', at('username'), $u, 'text', 'required minlength="3" maxlength="24" pattern="[a-z0-9._\-]{3,24}" autocomplete="username" autocapitalize="none"')
          . '<p class="acc-hint">' . h(at('u_rule')) . '</p>'
          . acc_input('email', at('email'), $e, 'email', 'required maxlength="190" autocomplete="email"')
          . acc_input('password', at('password_opt'), '', 'password', 'minlength="10" autocomplete="new-password"')
          . '<p class="acc-hint">' . h(at('password_none')) . '</p>'
          . '<button class="acc-go">' . h(at('sign_up')) . '</button>'
          . '<p class="acc-small"><a href="/account/privacy">' . h(at('join_privacy')) . '</a> · ' . h(at('have_account'))
          . ' <a href="/signin">' . h(at('sign_in')) . '</a></p></form>';
    return acc_shell(at('sign_up'), $form);
}

function acc_page_signin(): array
{
    if (acc_user()) {
        return acc_redirect('/account');
    }
    $err = '';
    $info = '';
    $who = trim((string) ($_POST['who'] ?? ''));
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
        if (!acc_post_ok()) {
            $err = at('bad_form');
        } elseif (isset($_POST['link'])) {
            if (acc_limited('link', 5, 3600)) {
                $err = at('too_many');
            } else {
                $u = acc_find($who);
                // staff sign in with the password and the code only, never by a link (0.0.34)
                if ($u && acc_state($u) === '' && !acc_staff($u)) {
                    $raw = acc_token((int) $u['id'], 'login', 20 * 60);
                    acc_mail_in($u, 'mail_login', ['u' => $u['username'], 'm' => 20, 'link' => acc_abs('/auth/' . $raw)]);
                }
                $info = at('link_sent', ['m' => 20]);          // the same words whether or not the account exists
            }
        } elseif (acc_limited('password', 10, 900)) {
            $err = at('too_many');
        } else {
            $u = acc_find($who);
            if ($u && $u['password_hash'] && password_verify((string) ($_POST['password'] ?? ''), $u['password_hash'])) {
                if (acc_state($u) !== '') {
                    $err = acc_state_text($u);
                    acc_login_note((int) $u['id'], false, 'password');
                } else {
                    if (password_needs_rehash($u['password_hash'], PASSWORD_DEFAULT)) {
                        ax('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash((string) $_POST['password'], PASSWORD_DEFAULT), $u['id']]);
                    }
                    $next = (string) ($_POST['next'] ?? '');
                    return acc_login_or_code($u, !empty($_POST['keep']), str_starts_with($next, '/') && !str_starts_with($next, '//') ? $next : '/account', 'password');
                }
            } else {
                if ($u) {
                    acc_login_note((int) $u['id'], false, 'password');
                }
                $err = at('wrong');
            }
        }
    }
    $next = (string) ($_GET['next'] ?? $_POST['next'] ?? '');
    $form = '<form class="acc-card acc-narrow" method="post" action="/signin">' . acc_field() . acc_trap()
          . '<input type="hidden" name="next" value="' . h($next) . '"><h1>' . h(at('sign_in')) . '</h1>'
          . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '') . ($info ? '<p class="acc-note ok">' . h($info) . '</p>' : '')
          . acc_input('who', at('user_or_email'), $who, 'text', 'required autocomplete="username" autocapitalize="none"')
          . acc_input('password', at('password'), '', 'password', 'autocomplete="current-password"')
          . '<label class="acc-check"><input type="checkbox" name="keep" value="1" checked> ' . h(lang() === 'tr' ? 'Beni hatırla' : (lang() === 'ar' ? 'تذكرني' : 'Keep me signed in')) . '</label>'
          . '<button class="acc-go">' . h(at('sign_in')) . '</button>'
          . '<div class="acc-or"><span>' . h(at('or')) . '</span></div>'
          . '<button class="acc-alt" name="link" value="1" formnovalidate>' . h(at('send_link')) . '</button>'
          . '<p class="acc-small">' . h(at('no_account')) . ' <a href="/join">' . h(at('sign_up')) . '</a></p></form>';
    return acc_shell(at('sign_in'), $form);
}

function acc_page_signout(): array
{
    if (acc_post_ok()) {
        acc_logout();
    }
    return acc_redirect('/');
}

function acc_page_auth(string $raw): array
{
    $t = aq1('SELECT * FROM tokens WHERE hash = ? AND expires_at > ?', [hash('sha256', $raw), time()]);
    if (!$t || !in_array($t['kind'], ['verify', 'login', 'email', 'reset'], true)) {
        acc_flash(at('link_bad'), 'bad');
        return acc_redirect('/signin');
    }
    $u = aq1('SELECT * FROM users WHERE id = ?', [$t['user_id']]);
    ax('DELETE FROM tokens WHERE hash = ?', [$t['hash']]);
    if (!$u || acc_state($u) !== '') {
        acc_flash($u ? acc_state_text($u) : at('link_bad'), 'bad');
        return acc_redirect('/signin');
    }
    if ($t['kind'] === 'login' && acc_staff($u)) {
        acc_flash(at('staff_password'), 'bad');
        return acc_redirect('/signin');
    }
    if ($t['kind'] === 'email' && $t['data'] !== '') {
        if (aq1('SELECT 1 FROM users WHERE email = ? AND id != ?', [$t['data'], $u['id']])) {
            acc_flash(at('e_taken'), 'bad');
            return acc_redirect('/account');
        }
        ax('UPDATE users SET email = ?, verified_at = ? WHERE id = ?', [$t['data'], time(), $u['id']]);
    } elseif (!$u['verified_at']) {
        ax('UPDATE users SET verified_at = ? WHERE id = ?', [time(), $u['id']]);   // a link that reached the inbox verifies it
    }
    acc_flash(match ($t['kind']) { 'login' => at('sign_in') . ' ✓', 'reset' => at('reset_now'), default => at('verified') });
    return acc_login_or_code($u, true, $t['kind'] === 'reset' ? '/account#password' : '/account', $t['kind'] === 'login' ? 'link' : $t['kind']);
}

/** The second step: the six digits of the authenticator app, or one of the recovery codes. Also asked again before
 *  the staff's weightiest actions when the last code is older than twelve hours (?again=1). */
function acc_page_code(): array
{
    $again = !empty($_GET['again']) || !empty($_POST['again']);
    $me = acc_user();
    $uid = $again && $me ? (int) $me['id'] : (int) ($_SESSION['mfa_uid'] ?? 0);
    $u = $uid ? aq1('SELECT * FROM users WHERE id = ?', [$uid]) : null;
    if (!$u || !(int) $u['totp_on']) {
        return acc_redirect($me ? '/account' : '/signin');
    }
    $next = (string) ($again ? ($_GET['next'] ?? $_POST['next'] ?? '/admin') : ($_SESSION['mfa_next'] ?? '/account'));
    if (!str_starts_with($next, '/') || str_starts_with($next, '//')) {
        $next = '/account';
    }
    $err = '';
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
        $code = trim((string) ($_POST['code'] ?? ''));
        if (!acc_post_ok()) {
            $err = at('bad_form');
        } elseif (acc_limited('code', 10, 900)) {
            $err = at('too_many');
        } elseif (($step = totp_check($u['totp_secret'], $code, (int) $u['totp_last'])) !== null) {
            ax('UPDATE users SET totp_last = ? WHERE id = ?', [$step, $u['id']]);
            if ($again) {
                $_SESSION['mfa_at'] = time();
                return acc_redirect($next);
            }
            acc_login($u, (bool) ($_SESSION['mfa_keep'] ?? true), (string) ($_SESSION['mfa_method'] ?? 'password') . '+code');
            return acc_redirect($next);
        } else {
            // a recovery code: each works once
            $left = json_decode($u['recovery'], true) ?: [];
            $hit = null;
            foreach ($left as $i => $hash) {
                if (password_verify(strtolower(str_replace(' ', '', $code)), $hash)) {
                    $hit = $i;
                    break;
                }
            }
            if ($hit !== null) {
                unset($left[$hit]);
                ax('UPDATE users SET recovery = ? WHERE id = ?', [json_encode(array_values($left)), $u['id']]);
                acc_flash(at('recovery_used', ['n' => count($left)]), 'warn');
                if ($again) {
                    $_SESSION['mfa_at'] = time();
                    return acc_redirect($next);
                }
                acc_login($u, (bool) ($_SESSION['mfa_keep'] ?? true), 'recovery');
                return acc_redirect($next);
            }
            acc_login_note((int) $u['id'], false, 'code');
            $err = at('code_wrong');
        }
    }
    $form = '<form class="acc-card acc-narrow" method="post" action="/signin/code">' . acc_field() . acc_trap()
          . ($again ? '<input type="hidden" name="again" value="1"><input type="hidden" name="next" value="' . h($next) . '">' : '')
          . '<h1>' . h(at('mfa_title')) . '</h1><p class="acc-lead">' . h(at($again ? 'mfa_again' : 'mfa_lead')) . '</p>'
          . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '')
          . '<label class="acc-f"><span>' . h(at('mfa_code')) . '</span><input class="acc-code" name="code" inputmode="numeric" autocomplete="one-time-code" required autofocus maxlength="20"></label>'
          . '<button class="acc-go">' . h(at('mfa_verify')) . '</button>'
          . '<p class="acc-small">' . h(at('mfa_lost')) . '</p></form>';
    return acc_shell(at('mfa_title'), $form);
}

/** Two-step sign-in on My account: set up with the QR code and a first code, then the ten recovery codes once. */
function acc_page_mfa(): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    $err = '';
    if (acc_post_ok()) {
        $do = (string) ($_POST['do'] ?? '');
        $code = (string) ($_POST['code'] ?? '');
        if ($do === 'enable' && !(int) $me['totp_on']) {
            $secret = (string) ($_SESSION['mfa_new'] ?? '');
            if ($secret !== '' && ($step = totp_check($secret, $code)) !== null) {
                $codes = totp_recovery();
                ax('UPDATE users SET totp_secret = ?, totp_on = 1, totp_last = ?, recovery = ? WHERE id = ?',
                   [$secret, $step, json_encode(array_map(fn ($c) => password_hash($c, PASSWORD_DEFAULT), $codes)), $me['id']]);
                unset($_SESSION['mfa_new']);
                $_SESSION['mfa_at'] = time();
                $_SESSION['mfa_codes'] = $codes;
                acc_log('mfa.on', $me);
                return acc_redirect('/account/mfa');
            }
            $err = at('code_wrong');
        } elseif (in_array($do, ['disable', 'codes'], true) && (int) $me['totp_on']) {
            if (($step = totp_check($me['totp_secret'], $code, (int) $me['totp_last'])) === null) {
                $err = at('code_wrong');
            } elseif ($do === 'disable' && acc_staff($me)) {
                $err = at('mfa_required');
            } elseif ($do === 'disable') {
                ax("UPDATE users SET totp_on = 0, totp_secret = '', recovery = '[]', totp_last = ? WHERE id = ?", [$step, $me['id']]);
                acc_log('mfa.off', $me);
                acc_flash(at('saved'));
                return acc_redirect('/account');
            } else {
                $codes = totp_recovery();
                ax('UPDATE users SET recovery = ?, totp_last = ? WHERE id = ?',
                   [json_encode(array_map(fn ($c) => password_hash($c, PASSWORD_DEFAULT), $codes)), $step, $me['id']]);
                $_SESSION['mfa_codes'] = $codes;
                return acc_redirect('/account/mfa');
            }
        }
    }
    $me = aq1('SELECT * FROM users WHERE id = ?', [$me['id']]);
    $html = '<h1>' . h(at('mfa_title')) . '</h1>';
    if (!empty($_SESSION['mfa_codes'])) {
        $codes = $_SESSION['mfa_codes'];
        unset($_SESSION['mfa_codes']);
        $html .= '<section class="acc-card"><h2>' . h(at('recovery_title')) . '</h2><p class="acc-lead">' . h(at('recovery_lead')) . '</p>'
               . '<ol class="acc-codes">' . implode('', array_map(fn ($c) => '<li><code>' . h($c) . '</code></li>', $codes)) . '</ol>'
               . '<button type="button" class="acc-alt" data-copy="' . h(implode(' ', $codes)) . '" onclick="navigator.clipboard&amp;&amp;navigator.clipboard.writeText(this.dataset.copy.split(&quot; &quot;).join(&quot;\\n&quot;));this.textContent=&quot;✓&quot;">' . h(at('copy')) . '</button></section>';
    }
    if ((int) $me['totp_on']) {
        $left = count(json_decode($me['recovery'], true) ?: []);
        $html .= '<p class="acc-note ok">' . h(at('mfa_is_on')) . ' · ' . h(at('recovery_left', ['n' => $left])) . '</p>'
               . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '')
               . '<form class="acc-card" method="post" action="/account/mfa">' . acc_field()
               . acc_input('code', at('mfa_code'), '', 'text', 'inputmode="numeric" autocomplete="one-time-code" required maxlength="6" class="acc-code"')
               . '<button class="acc-go" name="do" value="codes">' . h(at('recovery_new')) . '</button> '
               . (acc_staff($me) ? '<p class="acc-small">' . h(at('mfa_required')) . '</p>' : '<button class="acc-link" name="do" value="disable">' . h(at('mfa_off')) . '</button>')
               . '</form>';
    } else {
        if (empty($_SESSION['mfa_new'])) {
            $_SESSION['mfa_new'] = totp_secret();
        }
        $secret = $_SESSION['mfa_new'];
        $uri = totp_uri($secret, $me['username']);
        $html .= (acc_staff($me) ? '<p class="acc-note warn">' . h(at('mfa_required')) . '</p>' : '')
               . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '')
               . '<section class="acc-card acc-mfa"><div class="acc-qr" id="acc-qr" data-uri="' . h($uri) . '"></div><div>'
               . '<ol class="acc-steps"><li>' . h(at('mfa_s1')) . '</li><li>' . h(at('mfa_s2')) . '</li><li>' . h(at('mfa_s3')) . '</li></ol>'
               . '<p class="acc-small">' . h(at('mfa_key')) . '</p><p><code class="acc-secret">' . h(trim(chunk_split($secret, 4, ' '))) . '</code></p>'
               . '<form method="post" action="/account/mfa">' . acc_field() . '<input type="hidden" name="do" value="enable">'
               . acc_input('code', at('mfa_code'), '', 'text', 'inputmode="numeric" autocomplete="one-time-code" required maxlength="6" class="acc-code"')
               . '<button class="acc-go">' . h(at('mfa_on')) . '</button></form></div></section>'
               . '<script src="/assets/qrcode.js"></script><script>(function(){var e=document.getElementById("acc-qr");if(!e||!window.qrcode)return;'
               . 'var q=qrcode(0,"M");q.addData(e.dataset.uri);q.make();e.innerHTML=q.createSvgTag({cellSize:5,margin:2,scalable:true});})();</script>';
    }
    return acc_shell(at('mfa_title'), $html, 'account');
}

function acc_need_user(): ?array
{
    if (acc_user()) {
        return null;
    }
    return acc_redirect('/signin?next=' . rawurlencode(strtok($_SERVER['REQUEST_URI'] ?? '/account', '#')));
}

function acc_page_account(): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    if (acc_post_ok()) {
        $do = (string) ($_POST['do'] ?? '');
        if ($do === 'profile') {
            $langs = array_values(array_intersect(array_keys(ACC_LANGS), (array) ($_POST['languages'] ?? [])));
            $site = trim((string) ($_POST['site'] ?? ''));
            if ($site !== '' && !preg_match('~^https?://~i', $site)) {
                $site = 'https://' . $site;
            }
            ax('UPDATE users SET display_name = ?, languages = ?, country = ?, city = ?, about = ?, website = ?, notify = ? WHERE id = ?',
               [mb_substr(trim((string) ($_POST['display_name'] ?? '')), 0, 80), json_encode($langs),
                mb_substr(trim((string) ($_POST['country'] ?? '')), 0, 80), mb_substr(trim((string) ($_POST['city'] ?? '')), 0, 80),
                mb_substr(trim((string) ($_POST['about'] ?? '')), 0, 2000),
                filter_var($site, FILTER_VALIDATE_URL) ? mb_substr($site, 0, 200) : '', empty($_POST['notify']) ? 0 : 1, $me['id']]);
            acc_flash(at('saved'));
        } elseif ($do === 'resend' && !$me['verified_at'] && !acc_limited('resend', 3, 3600)) {
            acc_send_verify($me);
            acc_flash(at('joined_check', ['email' => $me['email']]));
        } elseif ($do === 'email') {
            $e = trim((string) ($_POST['email'] ?? ''));
            if (!filter_var($e, FILTER_VALIDATE_EMAIL)) {
                acc_flash(at('e_bad'), 'bad');
            } elseif (aq1('SELECT 1 FROM users WHERE email = ? AND id != ?', [$e, $me['id']])) {
                acc_flash(at('e_taken'), 'bad');
            } elseif (!acc_limited('resend', 3, 3600)) {
                acc_send_verify($me, $e, 'email');
                acc_flash(at('email_change_sent'));
            } else {
                acc_flash(at('too_many'), 'bad');
            }
        } elseif ($do === 'password') {
            $pw = (string) ($_POST['password'] ?? '');
            if (!empty($_POST['remove']) && !acc_staff($me)) {
                ax('UPDATE users SET password_hash = NULL WHERE id = ?', [$me['id']]);
                acc_flash(at('saved'));
            } elseif (mb_strlen($pw) < 10) {
                acc_flash(at('p_short'), 'bad');
            } else {
                ax('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash($pw, PASSWORD_DEFAULT), $me['id']]);
                ax("DELETE FROM tokens WHERE user_id = ? AND kind = 'keep'", [$me['id']]);
                acc_flash(at('saved'));
            }
        } elseif ($do === 'end') {
            acc_sessions_end((int) $me['id'], (string) ($_POST['sid'] ?? ''));
            acc_flash(at('saved'));
        } elseif ($do === 'end_others') {
            acc_sessions_end((int) $me['id'], null, (string) ($_SESSION['sid'] ?? ''));
            acc_flash(at('saved'));
        } elseif ($do === 'delete' && strtolower(trim((string) ($_POST['confirm'] ?? ''))) === strtolower($me['username'])
                  && !acc_staff($me)) {
            foreach (aq('SELECT file_path FROM translations WHERE user_id = ?', [$me['id']]) as $row) {
                if ($row['file_path'] !== '') {
                    @unlink(ACC_DIR . '/uploads/' . basename($row['file_path']));
                }
            }
            ax('DELETE FROM users WHERE id = ?', [$me['id']]);
            acc_logout();
            acc_flash(at('deleted'));
            return acc_redirect('/');
        }
        return acc_redirect('/account');
    }
    $mine = json_decode($me['languages'], true) ?: [];
    $boxes = '';
    foreach (ACC_LANGS as $code => $name) {
        $boxes .= '<label class="acc-lang"><input type="checkbox" name="languages[]" value="' . $code . '"'
                . (in_array($code, $mine, true) ? ' checked' : '') . '> <span lang="' . $code . '">' . h($name) . '</span></label>';
    }
    $verify = $me['verified_at'] ? '<p class="acc-note ok">' . h(at('verified')) . ' · ' . h($me['email']) . '</p>'
        : '<form method="post" action="/account" class="acc-note warn">' . acc_field() . h(at('not_verified')) . ' (' . h($me['email']) . ') '
          . '<button name="do" value="resend" class="acc-link">' . h(at('resend')) . '</button></form>';
    $html = '<h1>' . h(at('account')) . '</h1>' . $verify
          . '<form class="acc-card" method="post" action="/account">' . acc_field() . '<input type="hidden" name="do" value="profile">'
          . '<h2>' . h(at('profile')) . '</h2><div class="acc-grid">'
          . acc_input('display_name', at('display_name'), $me['display_name'], 'text', 'maxlength="80"')
          . acc_input('country', at('country'), $me['country'], 'text', 'maxlength="80"')
          . acc_input('city', at('city'), $me['city'], 'text', 'maxlength="80"')
          . acc_input('site', at('website'), $me['website'], 'url', 'maxlength="200"') . '</div>'
          . '<fieldset class="acc-langs"><legend>' . h(at('languages')) . '</legend>' . $boxes . '</fieldset>'
          . '<label class="acc-f"><span>' . h(at('about')) . '</span><textarea name="about" rows="4" maxlength="2000">' . h($me['about']) . '</textarea></label>'
          . '<label class="acc-check"><input type="checkbox" name="notify" value="1"' . ($me['notify'] ? ' checked' : '') . '> ' . h(at('notify')) . '</label>'
          . '<button class="acc-go">' . h(at('save')) . '</button></form>'
          . '<div class="acc-two"><form class="acc-card" method="post" action="/account">' . acc_field() . '<input type="hidden" name="do" value="email">'
          . '<h2>' . h(at('change_email')) . '</h2>' . acc_input('email', at('email'), '', 'email', 'required') . '<button class="acc-go">' . h(at('save')) . '</button></form>'
          . '<form class="acc-card" id="password" method="post" action="/account">' . acc_field() . '<input type="hidden" name="do" value="password">'
          . '<h2>' . h(at('set_password')) . '</h2>' . acc_input('password', at('password'), '', 'password', 'minlength="10" autocomplete="new-password"')
          . '<button class="acc-go">' . h(at('save')) . '</button>'
          . ($me['password_hash'] && !acc_staff($me) ? ' <button class="acc-link" name="remove" value="1" formnovalidate>' . h(at('remove_password')) . '</button>' : '')
          . '</form></div>';
    // two-step sign-in and the sessions (0.0.34)
    $html .= '<section class="acc-card acc-row"><div><h2>' . h(at('mfa_title')) . '</h2><p class="acc-small">'
           . h((int) $me['totp_on'] ? at('mfa_is_on') : at('mfa_is_off')) . '</p></div><a class="acc-alt" href="/account/mfa">'
           . h((int) $me['totp_on'] ? at('mfa_manage') : at('mfa_setup')) . '</a></section>';
    $rows = '';
    foreach (aq('SELECT * FROM sessions WHERE user_id = ? ORDER BY last_seen DESC', [$me['id']]) as $se) {
        $this1 = $se['id'] === ($_SESSION['sid'] ?? '');
        $rows .= '<li><span class="acc-who">' . h(acc_agent($se['agent'])) . ($this1 ? ' <span class="acc-tag">' . h(at('this_device')) . '</span>' : '')
               . '</span><span class="acc-when">' . h(at('a_last_seen')) . ': ' . h(acc_when((int) $se['last_seen'])) . '</span>'
               . ($this1 ? '' : '<form method="post" action="/account" class="inline">' . acc_field() . '<input type="hidden" name="do" value="end"><input type="hidden" name="sid" value="' . h($se['id']) . '"><button class="acc-mini">' . h(at('end')) . '</button></form>') . '</li>';
    }
    $html .= '<section class="acc-card"><div class="acc-head"><h2>' . h(at('sessions')) . '</h2><form method="post" action="/account">' . acc_field()
           . '<input type="hidden" name="do" value="end_others"><button class="acc-mini">' . h(at('end_others')) . '</button></form></div>'
           . '<ul class="acc-sess">' . $rows . '</ul></section>';
    if (!acc_staff($me)) {
        $html .= '<details class="acc-card acc-danger"><summary>' . h(at('delete_account')) . '</summary><form method="post" action="/account">'
               . acc_field() . '<input type="hidden" name="do" value="delete">' . acc_input('confirm', at('delete_confirm'), '', 'text', 'required autocomplete="off"')
               . '<button class="acc-go danger">' . h(at('delete_account')) . '</button></form></details>';
    }
    $html .= '<p class="acc-small"><a href="/account/privacy">' . h(at('join_privacy')) . '</a></p>';
    return acc_shell(at('account'), $html, 'account');
}

function acc_page_privacy(): array
{
    $paras = AC_T['privacy_text'][lang()] ?? AC_T['privacy_text']['en'];
    $html = '<article class="acc-card"><h1>' . h(at('privacy_title')) . '</h1>';
    foreach ($paras as $p) {
        $html .= '<p>' . str_replace('info@kotan.tech', '<a href="mailto:info@kotan.tech">info@kotan.tech</a>', h($p)) . '</p>';
    }
    return acc_shell(at('privacy_title'), $html . '</article>');
}

// ------------------------------------------------------------------------------------------------- messages

function acc_page_messages(array $rest): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    $err = '';
    $to = (string) ($_GET['to'] ?? $_POST['to'] ?? '');
    if (acc_post_ok() && isset($_POST['body'])) {
        $peer = acc_find($to);
        if (!$peer && in_array(strtolower(ltrim(trim($to), '@')), ['admin', 'team', 'isnady', 'support', 'info'], true)) {
            // the team's names lead to the first admin when no account carries them; the panel shows every admin's mail
            $peer = aq1("SELECT * FROM users WHERE role IN ('super', 'admin') AND blocked = 0 AND deleted_at = 0 ORDER BY role = 'super' DESC, id LIMIT 1");
        }
        $subject = mb_substr(trim((string) ($_POST['subject'] ?? '')), 0, 150);
        $body = mb_substr(trim((string) $_POST['body']), 0, 10000);
        if (!$me['verified_at']) {
            $err = at('need_verified');
        } elseif (!$peer || !$peer['verified_at'] || acc_state($peer) !== '' || (int) $peer['id'] === (int) $me['id']) {
            $err = at('no_user');
        } elseif ($body === '') {
            $err = at('message');
        } elseif (!acc_admin($me) && acc_limited('message', 30, 3600)) {
            $err = at('too_many');
        } else {
            ax('INSERT INTO messages(from_id, to_id, subject, body, created_at) VALUES (?, ?, ?, ?, ?)',
               [$me['id'], $peer['id'], $subject !== '' ? $subject : '—', $body, time()]);
            if ($peer['notify'] && !acc_online($peer)) {
                acc_mail_in($peer, 'mail_msg', ['u' => $peer['username'], 'from' => '@' . $me['username'],
                                                'subject' => $subject !== '' ? $subject : '—',
                                                'link' => acc_abs('/messages/@' . $me['username'])]);
            }
            acc_flash(at('sent'));
            return acc_redirect('/messages/@' . $peer['username']);
        }
    }
    // a conversation with one user
    if (isset($rest[0]) && str_starts_with($rest[0], '@')) {
        $peer = aq1('SELECT * FROM users WHERE username = ?', [substr($rest[0], 1)]);
        if (!$peer) {
            return acc_shell(at('messages'), '<p class="acc-note bad">' . h(at('no_user')) . '</p>', 'messages');
        }
        ax('UPDATE messages SET read_at = ? WHERE to_id = ? AND from_id = ? AND read_at IS NULL', [time(), $me['id'], $peer['id']]);
        $rows = aq('SELECT * FROM messages WHERE (from_id = ? AND to_id = ?) OR (from_id = ? AND to_id = ?) ORDER BY created_at, id',
                   [$me['id'], $peer['id'], $peer['id'], $me['id']]);
        $html = '<h1>' . acc_at($peer['username']) . ($peer['role'] === 'admin' ? ' <span class="acc-tag">' . h(at('admin_label')) . '</span>' : '')
              . (acc_online($peer) ? ' <span class="acc-dot" title="' . h(at('online')) . '"></span>' : '') . '</h1><div class="acc-thread">';
        foreach ($rows as $m) {
            $mineMsg = (int) $m['from_id'] === (int) $me['id'];
            $html .= '<div class="acc-msg' . ($mineMsg ? ' me' : '') . '"><div class="acc-msg-h"><b>' . h($m['subject']) . '</b> · '
                   . h(acc_when((int) $m['created_at'])) . '</div><div class="acc-msg-b">' . nl2br(h($m['body'])) . '</div></div>';
        }
        $last = $rows ? end($rows)['subject'] : '';
        $re = $last !== '' && $last !== '—' ? (str_starts_with($last, 'Re: ') ? $last : 'Re: ' . $last) : '';
        $html .= '</div>' . acc_compose('@' . $peer['username'], $re, $err, true);
        return acc_shell('@' . $peer['username'], $html, 'messages');
    }
    if (($rest[0] ?? '') === 'new') {
        return acc_shell(at('new_message'), '<h1>' . h(at('new_message')) . '</h1>' . acc_compose($to, '', $err), 'messages');
    }
    // the list: one line for each person, the newest first
    $rows = aq('SELECT CASE WHEN from_id = :me THEN to_id ELSE from_id END AS peer, MAX(created_at) AS at,
                       SUM(CASE WHEN to_id = :me AND read_at IS NULL THEN 1 ELSE 0 END) AS unread, COUNT(*) AS n
                FROM messages WHERE from_id = :me OR to_id = :me GROUP BY peer ORDER BY at DESC LIMIT 200', ['me' => $me['id']]);
    $html = '<div class="acc-head"><h1>' . h(at('messages')) . '</h1><a class="acc-go" href="/messages/new">' . h(at('new_message')) . '</a></div>'
          . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '');
    if (!$rows) {
        $html .= '<p class="acc-card acc-empty">' . h(at('no_messages')) . '<br><span class="acc-hint">' . h(at('to_team')) . '</span></p>';
    } else {
        $html .= '<ul class="acc-list">';
        foreach ($rows as $r) {
            $p = aq1('SELECT username, display_name, role, last_seen FROM users WHERE id = ?', [$r['peer']]);
            if (!$p) {
                continue;
            }
            $html .= '<li><a href="/messages/@' . h($p['username']) . '"><span class="acc-who">' . acc_at($p['username'])
                   . (acc_online($p) ? ' <span class="acc-dot"></span>' : '') . ($p['role'] === 'admin' ? ' <span class="acc-tag">' . h(at('admin_label')) . '</span>' : '')
                   . '</span><span class="acc-when">' . h(acc_when((int) $r['at'])) . ' · ' . (int) $r['n'] . '</span>'
                   . ($r['unread'] ? '<b class="acc-badge">' . (int) $r['unread'] . '</b>' : '') . '</a></li>';
        }
        $html .= '</ul>';
    }
    return acc_shell(at('messages'), $html, 'messages');
}

function acc_compose(string $to, string $subject, string $err, bool $reply = false): string
{
    $me = acc_user();
    $warn = !$me['verified_at'] ? '<p class="acc-note warn">' . h(at('need_verified')) . '</p>' : '';
    return '<form class="acc-card" method="post" action="/messages' . ($reply ? '/' . h($to) : '') . '">' . acc_field() . acc_trap() . $warn
         . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '')
         . ($reply ? '<input type="hidden" name="to" value="' . h($to) . '"><h2>' . h(at('reply')) . '</h2>'
                   : acc_input('to', at('to'), $to, 'text', 'required autocapitalize="none" list="acc-team"')
                     . '<datalist id="acc-team"><option value="admin"></datalist><p class="acc-hint">' . h(at('to_team')) . '</p>')
         . acc_input('subject', at('subject'), $subject, 'text', 'maxlength="150"')
         . '<label class="acc-f"><span>' . h(at('message')) . '</span><textarea name="body" rows="6" required maxlength="10000"></textarea></label>'
         . '<button class="acc-go">' . h(at('send')) . '</button></form>';
}

// ------------------------------------------------------------------------------------------------- translations

/** The books for the form: the site's library when its database is here, each once. */
function acc_books(): array
{
    $out = [];
    if (function_exists('db') && db()) {
        foreach (q('SELECT key, name FROM collections ORDER BY name') as $b) {
            $out[$b['key']] = $b['name'];
        }
    }
    return $out;
}

function acc_status(string $s): string
{
    return at('st_' . (in_array($s, ['received', 'reviewing', 'accepted', 'rejected'], true) ? $s : 'received'));
}

function acc_page_translations(): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    $books = acc_books();
    $err = '';
    if (acc_post_ok()) {
        $key = (string) ($_POST['book'] ?? '');
        $title = trim((string) ($_POST['book_title'] ?? ''));
        if ($key !== '' && isset($books[$key])) {
            $title = $books[$key];
        } else {
            $key = '';
        }
        $link = trim((string) ($_POST['link'] ?? ''));
        $file = $_FILES['file'] ?? null;
        $hasFile = is_array($file) && ($file['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE;
        $ext = $hasFile ? strtolower(pathinfo((string) $file['name'], PATHINFO_EXTENSION)) : '';
        if (!$me['verified_at']) {
            $err = at('need_verified');
        } elseif ($title === '') {
            $err = at('book');
        } elseif (!$hasFile && !filter_var($link, FILTER_VALIDATE_URL)) {
            $err = at('tr_need');
        } elseif ($hasFile && ($file['error'] !== UPLOAD_ERR_OK || $file['size'] > ACC_UPLOAD_MAX || !in_array($ext, ACC_FILE_TYPES, true))) {
            $err = at('tr_file_bad');
        } elseif (acc_limited('translation', 10, 86400)) {
            $err = at('too_many');
        } else {
            $stored = '';
            if ($hasFile) {
                $stored = date('Ymd-His') . '-' . bin2hex(random_bytes(6)) . '.' . $ext;
                if (!move_uploaded_file($file['tmp_name'], ACC_DIR . '/uploads/' . $stored)) {
                    $stored = '';
                    $err = at('tr_file_bad');
                }
            }
            if ($err === '') {
                $lang = (string) ($_POST['language'] ?? '');
                ax('INSERT INTO translations(user_id, book_key, book_title, scope, part, language, translator, rights, notes,
                        file_name, file_path, file_size, link, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                   [$me['id'], $key, mb_substr($title, 0, 200), ($_POST['scope'] ?? '') === 'part' ? 'part' : 'all',
                    mb_substr(trim((string) ($_POST['part'] ?? '')), 0, 500), isset(ACC_LANGS[$lang]) ? $lang : 'other',
                    mb_substr(trim((string) ($_POST['translator'] ?? '')), 0, 200), mb_substr(trim((string) ($_POST['rights'] ?? '')), 0, 300),
                    mb_substr(trim((string) ($_POST['notes'] ?? '')), 0, 3000), $hasFile ? mb_substr(basename((string) $file['name']), 0, 200) : '',
                    $stored, $hasFile ? (int) $file['size'] : 0, $hasFile ? '' : mb_substr($link, 0, 500), time(), time()]);
                acc_flash(at('tr_received'));
                return acc_redirect('/translations');
            }
        }
    }
    $opts = '<option value="">—</option>';
    foreach ($books as $k => $name) {
        $opts .= '<option value="' . h($k) . '">' . h($name) . '</option>';
    }
    $langs = '';
    foreach (ACC_LANGS as $code => $name) {
        $langs .= '<option value="' . $code . '"' . ($code === lang() ? ' selected' : '') . '>' . h($name) . '</option>';
    }
    $html = '<h1>' . h(at('translations')) . '</h1><p class="acc-lead">' . h(at('tr_lead')) . '</p>'
          . '<form class="acc-card" method="post" action="/translations" enctype="multipart/form-data">' . acc_field() . acc_trap()
          . (!$me['verified_at'] ? '<p class="acc-note warn">' . h(at('need_verified')) . '</p>' : '')
          . ($err ? '<p class="acc-note bad">' . h($err) . '</p>' : '') . '<div class="acc-grid">'
          . ($books ? '<label class="acc-f"><span>' . h(at('book')) . '</span><select name="book">' . $opts . '</select></label>' : '')
          . acc_input('book_title', $books ? at('book_other') : at('book'), '', 'text', 'maxlength="200"')
          . '<label class="acc-f"><span>' . h(at('tr_language')) . '</span><select name="language">' . $langs . '</select></label>'
          . acc_input('translator', at('translator'), '', 'text', 'maxlength="200"') . '</div>'
          . '<fieldset class="acc-scope"><legend>' . h(at('scope')) . '</legend><label><input type="radio" name="scope" value="all" checked> '
          . h(at('scope_all')) . '</label><label><input type="radio" name="scope" value="part"> ' . h(at('scope_part')) . '</label></fieldset>'
          . acc_input('part', at('part'), '', 'text', 'maxlength="500"')
          . acc_input('rights', at('rights'), '', 'text', 'maxlength="300"')
          . '<div class="acc-grid">' . acc_input('file', at('file'), '', 'file', 'accept=".' . implode(',.', ACC_FILE_TYPES) . '"')
          . acc_input('link', at('link'), '', 'url', 'maxlength="500" placeholder="https://"') . '</div>'
          . '<label class="acc-f"><span>' . h(at('notes')) . '</span><textarea name="notes" rows="3" maxlength="3000"></textarea></label>'
          . '<button class="acc-go">' . h(at('send')) . '</button></form>';
    $rows = aq('SELECT * FROM translations WHERE user_id = ? ORDER BY created_at DESC', [$me['id']]);
    if ($rows) {
        $html .= '<h2>' . h(at('my_translations')) . '</h2><table class="acc-table"><tr><th>' . h(at('book')) . '</th><th>' . h(at('tr_language'))
               . '</th><th>' . h(at('status')) . '</th><th>' . h(at('date')) . '</th></tr>';
        foreach ($rows as $t) {
            $html .= '<tr><td>' . h($t['book_title']) . ($t['scope'] === 'part' ? '<br><small>' . h($t['part']) . '</small>' : '') . '</td><td>'
                   . h(ACC_LANGS[$t['language']] ?? $t['language']) . '</td><td><span class="acc-st ' . h($t['status']) . '">' . h(acc_status($t['status']))
                   . '</span>' . ($t['admin_note'] !== '' ? '<br><small>' . h($t['admin_note']) . '</small>' : '') . '</td><td>' . h(acc_when((int) $t['created_at'])) . '</td></tr>';
        }
        $html .= '</table>';
    }
    return acc_shell(at('translations'), $html, 'translations');
}

/** The masthead's link: Sign in, or the user's name with the count of unread messages. */
function acc_masthead(): string
{
    $me = acc_user();
    if (!$me) {
        return '<a class="acc-top" href="/signin">' . h(at('sign_in')) . '</a>';
    }
    $unread = (int) (aq1('SELECT COUNT(*) AS n FROM messages WHERE to_id = ? AND read_at IS NULL', [$me['id']])['n'] ?? 0);
    return '<a class="acc-top on" href="/account">' . acc_at($me['username']) . ($unread ? ' <b class="acc-badge">' . $unread . '</b>' : '') . '</a>';
}

// ------------------------------------------------------------------------------------------------- the terminal

// The terminal (deploy/*.sh run these over SSH):
//   php app/accounts.php --admin NAME EMAIL [--super]   open an admin (or super admin) or raise an account; the password
//                                                       on standard input (empty: an existing account keeps its own)
//   php app/accounts.php --role NAME ROLE               user, moderator, editor, admin, super
//   php app/accounts.php --reset-mfa NAME               the two-step sign-in off (a lost phone)
//   php app/accounts.php --backup [auto]                a backup of the accounts (the daily cron job)
//   php app/accounts.php --restore FILE                 restore a backup (the present state is backed up first)
if (PHP_SAPI === 'cli' && isset($argv[0]) && realpath($argv[0]) === __FILE__) {
    if (!function_exists('lang')) {
        function lang(): string
        {
            return 'en';
        }
    }
    if (!function_exists('h')) {
        function h($s): string
        {
            return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
        }
    }
    require_once __DIR__ . '/admin.php';
    $cmd = $argv[1] ?? '';
    $find = function (string $name): array {
        $u = aq1('SELECT * FROM users WHERE username = ?', [strtolower($name)]);
        if (!$u) {
            fwrite(STDERR, "no user @$name\n");
            exit(1);
        }
        return $u;
    };
    $log = fn (string $action, array $u, string $detail = '') => ax('INSERT INTO audit(at, actor_id, actor, action, target_id, target, detail) VALUES (?, NULL, ?, ?, ?, ?, ?)',
                                                                    [time(), 'ssh', $action, $u['id'], $u['username'], $detail]);
    switch ($cmd) {
        case '--admin':
            if (count($argv) < 4) {
                fwrite(STDERR, "usage: php app/accounts.php --admin NAME EMAIL [--super]\n");
                exit(2);
            }
            $name = strtolower($argv[2]);
            $email = $argv[3];
            $role = in_array('--super', $argv, true) ? 'super' : 'admin';
            $pw = trim((string) stream_get_contents(STDIN));
            $u = aq1('SELECT * FROM users WHERE username = ? OR email = ?', [$name, $email]);
            if (!acc_username_ok($name) || !filter_var($email, FILTER_VALIDATE_EMAIL) || ($pw !== '' && mb_strlen($pw) < 10) || (!$u && $pw === '')) {
                fwrite(STDERR, "a name of 3-24 small letters, digits, . _ -; a valid e-mail; a password of 10 characters or more\n");
                exit(1);
            }
            ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$name]);
            if ($u) {
                ax("UPDATE users SET role = ?, verified_at = COALESCE(verified_at, ?), blocked = 0, banned_until = 0, deleted_at = 0 WHERE id = ?", [$role, time(), $u['id']]);
                if ($pw !== '') {
                    ax('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash($pw, PASSWORD_DEFAULT), $u['id']]);
                }
                $log('user.role', $u, $u['role'] . ' → ' . $role);
                echo "@{$u['username']} is $role now" . ($pw !== '' ? ' (password set)' : '') . ".\n";
            } else {
                ax("INSERT INTO users(username, email, verified_at, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                   [$name, $email, time(), password_hash($pw, PASSWORD_DEFAULT), $role, time()]);
                $log('user.create', $find($name), $role);
                echo "@$name is opened as $role.\n";
            }
            echo "Sign in at https://isnady.net/signin, then set up the two-step sign-in (My account → Two-step sign-in).\n";
            break;
        case '--role':
            $u = $find($argv[2] ?? '');
            $role = $argv[3] ?? '';
            if (!isset(ACC_RANK[$role])) {
                fwrite(STDERR, "roles: " . implode(', ', array_keys(ACC_RANK)) . "\n");
                exit(2);
            }
            ax('UPDATE users SET role = ? WHERE id = ?', [$role, $u['id']]);
            $log('user.role', $u, $u['role'] . ' → ' . $role);
            echo "@{$u['username']}: {$u['role']} → $role\n";
            break;
        case '--reset-mfa':
            $u = $find($argv[2] ?? '');
            ax("UPDATE users SET totp_on = 0, totp_secret = '', recovery = '[]' WHERE id = ?", [$u['id']]);
            acc_sessions_end((int) $u['id']);
            $log('user.mfa_reset', $u);
            echo "@{$u['username']}: two-step sign-in is off; set it up again after signing in.\n";
            break;
        case '--backup':
            $purged = acc_purge_bin();
            $f = acc_backup_make(($argv[2] ?? '') === 'auto' ? 'auto' : 'manual');
            echo "backup: " . acc_backup_dir() . "/$f" . ($purged ? " ($purged accounts left the bin)" : '') . "\n";
            break;
        case '--restore':
            if (empty($argv[2])) {
                fwrite(STDERR, "usage: php app/accounts.php --restore FILE\n");
                exit(2);
            }
            $before = acc_backup_restore($argv[2]);
            echo "restored " . basename($argv[2]) . " (the state before it: $before)\n";
            break;
        default:
            fwrite(STDERR, "usage: php app/accounts.php --admin NAME EMAIL [--super] | --role NAME ROLE | --reset-mfa NAME | --backup | --restore FILE\n");
            exit(2);
    }
    @chmod(ACC_DIR . '/users.db', 0600);
}
