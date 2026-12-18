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

define('ACC_DIR', ISNADY_DATA . '/accounts');
define('ACC_ONLINE', 300);                      // seen in the last five minutes: online
define('ACC_UPLOAD_MAX', 50 * 1024 * 1024);
const ACC_RESERVED = ['admin', 'administrator', 'bayram', 'kotan', 'kotantech', 'kotan-tech', 'isnady', 'root', 'system',
                      'support', 'help', 'info', 'noreply', 'no-reply', 'moderator', 'mod', 'staff', 'team', 'official',
                      'webmaster', 'postmaster', 'abuse', 'security', 'api', 'www', 'mail', 'null', 'undefined'];
const ACC_FILE_TYPES = ['txt', 'md', 'csv', 'tsv', 'json', 'xml', 'html', 'htm', 'doc', 'docx', 'odt', 'rtf', 'pdf', 'epub',
                        'zip', '7z', 'xls', 'xlsx', 'ods'];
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
    'privacy_text' => ['tr' => ["Hesap isteğe bağlıdır; isnady uygulamaları ve sitenin kitapları hesapsız çalışır.", "Hesap açınca kullanıcı adınızı ve e-postanızı, sizin yazdığınız profil bilgilerini (görünen ad, diller, ülke, şehir, hakkınızda, web sitesi), mesajlarınızı, gönderdiğiniz meal dosyalarını, son görülme zamanınızı ve şifre koyduysanız şifrenin özetini (şifrenin kendisini değil) saklarız. IP adresleri yalnız kötüye kullanımı sınırlamak için, özetlenerek ve kısa süre tutulur.", "E-posta adresiniz başka kullanıcılara gösterilmez; size e-postanızla yazılabilmesi için yalnız eşleştirmede kullanılır. E-postayı yalnız doğrulama, giriş bağlantısı, mesaj bildirimi (kapatılabilir) ve meal başvurunuzun durumu için göndeririz; reklam ve paylaşım yoktur.", "Veriler Kotan Tech'in isnady.net sunucusunda tutulur. Hesabınızı Hesabım sayfasından istediğiniz an silebilirsiniz; hesabınız, profiliniz ve mesajlarınız silinir. Sorular: info@kotan.tech"],
                       'en' => ["An account is optional; the isnady apps and the site's books work without one.", "With an account we keep your username and e-mail, the profile you write (display name, languages, country, city, about, website), your messages, the translation files you send, when you were last seen, and, if you set a password, its hash (never the password itself). IP addresses are kept only to limit abuse, hashed and for a short time.", "Your e-mail is not shown to other users; it is used only to find you when someone writes to your e-mail. We send e-mail only for verification, sign-in links, message notices (which you can turn off) and the status of a translation you sent; no advertising, no sharing.", "The data is kept on Kotan Tech's isnady.net server. You can delete your account at any time on My account; your account, profile and messages are deleted. Questions: info@kotan.tech"],
                       'ar' => ["الحساب اختياري؛ تطبيقات isnady وكتب الموقع تعمل دونه.", "عند فتح حساب نحفظ اسم المستخدم والبريد، وما تكتبه في ملفك (الاسم الظاهر، اللغات، البلد، المدينة، النبذة، الموقع)، ورسائلك، وملفات الترجمة التي ترسلها، ووقت آخر ظهور، وإن وضعت كلمة مرور فبصمتها (لا الكلمة نفسها). عناوين IP تُحفظ لمنع الإساءة فقط، مبصومة ولمدة قصيرة.", "لا يُعرض بريدك على المستخدمين الآخرين؛ يُستعمل فقط ليصل إليك من يكتب إلى بريدك. لا نرسل بريدًا إلا للتحقق وروابط الدخول وتنبيهات الرسائل (ويمكن إيقافها) وحالة ترجمتك؛ لا إعلان ولا مشاركة.", "تُحفظ البيانات على خادم isnady.net لدى Kotan Tech. يمكنك حذف حسابك متى شئت من صفحة حسابي؛ فيُحذف حسابك وملفك ورسائلك. للأسئلة: info@kotan.tech"]],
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
    $s = AC_T[$key][lang()] ?? AC_T[$key]['en'] ?? $key;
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
    if (!$id && isset($_COOKIE['isnady_keep']) && is_string($_COOKIE['isnady_keep'])) {
        $t = aq1("SELECT user_id FROM tokens WHERE hash = ? AND kind = 'keep' AND expires_at > ?",
                 [hash('sha256', $_COOKIE['isnady_keep']), time()]);
        if ($t) {
            $id = (int) $t['user_id'];
            session_regenerate_id(true);
            $_SESSION['uid'] = $id;
        }
    }
    if ($id) {
        $u = aq1('SELECT * FROM users WHERE id = ?', [$id]);
        if ($u && !$u['blocked']) {
            $me = $u;
            if (time() - (int) $u['last_seen'] > 60) {
                ax('UPDATE users SET last_seen = ? WHERE id = ?', [time(), $id]);
            }
        } else {
            unset($_SESSION['uid']);
        }
    }
    return $me;
}

function acc_login(array $u, bool $keep = true): void
{
    acc_session();
    session_regenerate_id(true);
    $_SESSION['uid'] = (int) $u['id'];
    $_SESSION['token'] = bin2hex(random_bytes(16));
    if ($keep) {
        $raw = bin2hex(random_bytes(24));
        ax("INSERT INTO tokens(hash, user_id, kind, expires_at) VALUES (?, ?, 'keep', ?)",
           [hash('sha256', $raw), $u['id'], time() + 60 * 86400]);
        setcookie('isnady_keep', $raw, ['expires' => time() + 60 * 86400, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']),
                                        'httponly' => true, 'samesite' => 'Lax']);
    }
    ax('UPDATE users SET last_seen = ?, ui_lang = ? WHERE id = ?', [time(), lang(), $u['id']]);
}

function acc_logout(): void
{
    acc_session();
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
    return aq1('SELECT * FROM users WHERE username = ? OR email = ?', [ltrim($who, '@'), $who]);
}

/** @name, kept left to right inside Arabic text. */
function acc_at(string $name): string
{
    return '<bdi dir="ltr">@' . h($name) . '</bdi>';
}

function acc_name(array $u): string
{
    return $u['display_name'] !== '' ? $u['display_name'] : $u['username'];
}

function acc_admin(?array $u = null): bool
{
    $u ??= acc_user();
    return $u !== null && $u['role'] === 'admin';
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
function acc_mail(string $to, string $subject, string $text): bool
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
    ax('INSERT INTO mail_log(at, to_addr, subject, ok, error) VALUES (?, ?, ?, ?, ?)', [time(), $to, $subject, $ok ? 1 : 0, $error]);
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
    return acc_mail($u['email'], $subject, $body);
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
                if ($u && !$u['blocked']) {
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
                if ($u['blocked']) {
                    $err = at('blocked');
                } else {
                    if (password_needs_rehash($u['password_hash'], PASSWORD_DEFAULT)) {
                        ax('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash((string) $_POST['password'], PASSWORD_DEFAULT), $u['id']]);
                    }
                    acc_login($u, !empty($_POST['keep']));
                    $next = (string) ($_POST['next'] ?? '');
                    return acc_redirect(str_starts_with($next, '/') && !str_starts_with($next, '//') ? $next : '/account');
                }
            } else {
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
    if (!$t || !in_array($t['kind'], ['verify', 'login', 'email'], true)) {
        acc_flash(at('link_bad'), 'bad');
        return acc_redirect('/signin');
    }
    $u = aq1('SELECT * FROM users WHERE id = ?', [$t['user_id']]);
    ax('DELETE FROM tokens WHERE hash = ?', [$t['hash']]);
    if (!$u || $u['blocked']) {
        acc_flash(at('blocked'), 'bad');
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
    acc_login($u);
    acc_flash($t['kind'] === 'login' ? at('sign_in') . ' ✓' : at('verified'));
    return acc_redirect('/account');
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
            if (!empty($_POST['remove'])) {
                ax('UPDATE users SET password_hash = NULL WHERE id = ?', [$me['id']]);
                acc_flash(at('saved'));
            } elseif (mb_strlen($pw) < 10) {
                acc_flash(at('p_short'), 'bad');
            } else {
                ax('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash($pw, PASSWORD_DEFAULT), $me['id']]);
                ax("DELETE FROM tokens WHERE user_id = ? AND kind = 'keep'", [$me['id']]);
                acc_flash(at('saved'));
            }
        } elseif ($do === 'delete' && strtolower(trim((string) ($_POST['confirm'] ?? ''))) === strtolower($me['username'])
                  && $me['role'] !== 'admin') {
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
          . '<form class="acc-card" method="post" action="/account">' . acc_field() . '<input type="hidden" name="do" value="password">'
          . '<h2>' . h(at('set_password')) . '</h2>' . acc_input('password', at('password'), '', 'password', 'minlength="10" autocomplete="new-password"')
          . '<button class="acc-go">' . h(at('save')) . '</button>'
          . ($me['password_hash'] ? ' <button class="acc-link" name="remove" value="1" formnovalidate>' . h(at('remove_password')) . '</button>' : '')
          . '</form></div>';
    if ($me['role'] !== 'admin') {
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
            $peer = aq1("SELECT * FROM users WHERE role = 'admin' AND blocked = 0 ORDER BY id LIMIT 1");
        }
        $subject = mb_substr(trim((string) ($_POST['subject'] ?? '')), 0, 150);
        $body = mb_substr(trim((string) $_POST['body']), 0, 10000);
        if (!$me['verified_at']) {
            $err = at('need_verified');
        } elseif (!$peer || !$peer['verified_at'] || $peer['blocked'] || (int) $peer['id'] === (int) $me['id']) {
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

// ------------------------------------------------------------------------------------------------- the admin panel

function acc_page_admin(array $rest): array
{
    if ($r = acc_need_user()) {
        return $r;
    }
    $me = acc_user();
    if (!acc_admin($me)) {
        http_response_code(403);
        return acc_shell(at('admin'), '<p class="acc-note bad">' . h(at('a_only')) . '</p>', 'admin');
    }
    $sec = $rest[0] ?? '';
    // the file of a translation
    if ($sec === 'file' && isset($rest[1])) {
        $t = aq1('SELECT * FROM translations WHERE id = ?', [(int) $rest[1]]);
        $path = $t ? ACC_DIR . '/uploads/' . basename($t['file_path']) : '';
        if ($t && $t['file_path'] !== '' && is_file($path)) {
            header('Content-Type: application/octet-stream');
            header('Content-Length: ' . filesize($path));
            header('Content-Disposition: attachment; filename="' . str_replace(['"', "\r", "\n"], '', $t['file_name']) . '"');
            readfile($path);
            exit;
        }
        return acc_shell(at('admin'), '<p class="acc-note bad">404</p>', 'admin');
    }
    if (acc_post_ok()) {
        $do = (string) ($_POST['do'] ?? '');
        $id = (int) ($_POST['id'] ?? 0);
        if ($do === 'block' && $id !== (int) $me['id']) {
            ax('UPDATE users SET blocked = 1 - blocked WHERE id = ?', [$id]);
            ax("DELETE FROM tokens WHERE user_id = ? AND kind = 'keep'", [$id]);
        } elseif ($do === 'role' && $id !== (int) $me['id']) {
            ax("UPDATE users SET role = CASE role WHEN 'admin' THEN 'user' ELSE 'admin' END WHERE id = ?", [$id]);
        } elseif ($do === 'status') {
            $t = aq1('SELECT * FROM translations WHERE id = ?', [$id]);
            $st = (string) ($_POST['status'] ?? '');
            if ($t && in_array($st, ['received', 'reviewing', 'accepted', 'rejected'], true)) {
                $note = mb_substr(trim((string) ($_POST['note'] ?? '')), 0, 2000);
                ax('UPDATE translations SET status = ?, admin_note = ?, updated_at = ? WHERE id = ?', [$st, $note, time(), $id]);
                $u = aq1('SELECT * FROM users WHERE id = ?', [$t['user_id']]);
                if ($u && ($st !== $t['status'] || $note !== $t['admin_note'])) {
                    $GLOBALS['ACC_FORCE_LANG'] = in_array($u['ui_lang'], ['ar', 'tr', 'en'], true) ? $u['ui_lang'] : 'en';
                    $label = acc_say('st_' . $st, []);
                    unset($GLOBALS['ACC_FORCE_LANG']);
                    acc_mail_in($u, 'mail_tr', ['u' => $u['username'], 'book' => $t['book_title'], 'status' => $label,
                                                'note' => $note !== '' ? "\n" . $note . "\n" : '', 'link' => acc_abs('/translations')]);
                }
            }
        } elseif ($do === 'reserve') {
            $name = strtolower(trim((string) ($_POST['name'] ?? '')));
            if (acc_username_ok($name)) {
                ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$name]);
            }
        } elseif ($do === 'unreserve') {
            ax('DELETE FROM reserved WHERE name = ?', [(string) ($_POST['name'] ?? '')]);
        } elseif ($do === 'test') {
            $ok = acc_mail($me['email'], 'isnady: test', "Salam,\n\nThe e-mail of isnady.net works.\n\n" . date('r'));
            acc_flash($ok ? at('sent') : 'SMTP ✗', $ok ? 'ok' : 'bad');
        }
        return acc_redirect('/admin' . ($sec !== '' ? '/' . $sec : '') . (isset($_GET['q']) ? '?q=' . rawurlencode((string) $_GET['q']) : ''));
    }
    $tabs = ['' => at('a_overview'), 'users' => at('a_users'), 'messages' => at('a_messages'), 'translations' => at('a_translations'),
             'reserved' => at('a_reserved'), 'mail' => at('a_mail')];
    $nav = '<nav class="acc-tabs">';
    foreach ($tabs as $k => $label) {
        $nav .= '<a href="/admin' . ($k !== '' ? '/' . $k : '') . '"' . ($sec === $k ? ' aria-current="page"' : '') . '>' . h($label) . '</a>';
    }
    $nav .= '</nav>';
    $admins = array_column(aq("SELECT id FROM users WHERE role = 'admin'"), 'id');
    $in = $admins ? implode(',', array_map('intval', $admins)) : '0';
    $btn = fn (string $do, int $id, string $label, string $cls = '') => '<form method="post" class="inline">' . acc_field()
        . '<input type="hidden" name="do" value="' . $do . '"><input type="hidden" name="id" value="' . $id . '"><button class="acc-mini ' . $cls . '">' . h($label) . '</button></form>';

    $html = '<h1>' . h(at('admin')) . '</h1>' . $nav;
    if ($sec === '') {
        $n = fn (string $sql, array $p = []) => (int) (aq1($sql, $p)['n'] ?? 0);
        $cards = [
            [at('a_total'), $n('SELECT COUNT(*) AS n FROM users')],
            [at('a_verified'), $n('SELECT COUNT(*) AS n FROM users WHERE verified_at IS NOT NULL')],
            [at('a_online'), $n('SELECT COUNT(*) AS n FROM users WHERE last_seen > ?', [time() - ACC_ONLINE])],
            [at('a_week'), $n('SELECT COUNT(*) AS n FROM users WHERE created_at > ?', [time() - 7 * 86400])],
            [at('a_unread'), $n("SELECT COUNT(*) AS n FROM messages WHERE to_id IN ($in) AND read_at IS NULL")],
            [at('a_open'), $n("SELECT COUNT(*) AS n FROM translations WHERE status IN ('received', 'reviewing')")],
        ];
        $html .= '<div class="acc-stats">';
        foreach ($cards as [$label, $value]) {
            $html .= '<div class="acc-stat"><b>' . n($value) . '</b><span>' . h($label) . '</span></div>';
        }
        $html .= '</div>';
        // who is on the site now, and the languages the users speak
        $online = aq('SELECT username, last_seen FROM users WHERE last_seen > ? ORDER BY last_seen DESC LIMIT 50', [time() - ACC_ONLINE]);
        $html .= '<div class="acc-two"><section class="acc-card"><h2>' . h(at('a_online')) . '</h2>'
               . ($online ? '<p>' . implode(' ', array_map(fn ($u) => '<a class="acc-chip" href="/admin/users?q=' . h($u['username']) . '">' . acc_at($u['username']) . '</a>', $online)) . '</p>' : '<p>—</p>')
               . '</section><section class="acc-card"><h2>' . h(at('a_langs')) . '</h2>';
        $count = [];
        foreach (aq('SELECT languages FROM users') as $u) {
            foreach (json_decode($u['languages'], true) ?: [] as $l) {
                $count[$l] = ($count[$l] ?? 0) + 1;
            }
        }
        arsort($count);
        $max = $count ? max($count) : 1;
        foreach (array_slice($count, 0, 15, true) as $l => $c) {
            $html .= '<div class="acc-bar"><span>' . h(ACC_LANGS[$l] ?? $l) . '</span><i style="width:' . round(100 * $c / $max) . '%"></i><b>' . $c . '</b></div>';
        }
        $html .= ($count ? '' : '<p>—</p>') . '</section></div>';
    } elseif ($sec === 'users') {
        $q = trim((string) ($_GET['q'] ?? ''));
        $rows = $q === '' ? aq('SELECT * FROM users ORDER BY created_at DESC LIMIT 300')
            : aq('SELECT * FROM users WHERE username LIKE ? OR email LIKE ? OR display_name LIKE ? ORDER BY created_at DESC LIMIT 300',
                 array_fill(0, 3, '%' . $q . '%'));
        $html .= '<form class="acc-search" method="get" action="/admin/users"><input name="q" value="' . h($q) . '" placeholder="' . h(at('a_search')) . '"><button class="acc-mini">⌕</button></form>'
               . '<div class="acc-scroll"><table class="acc-table"><tr><th>' . h(at('username')) . '</th><th>' . h(at('email')) . '</th><th>'
               . h(at('languages')) . '</th><th>' . h(at('a_joined')) . '</th><th>' . h(at('a_last_seen')) . '</th><th></th></tr>';
        foreach ($rows as $u) {
            $langs = implode(', ', array_map(fn ($l) => ACC_LANGS[$l] ?? $l, json_decode($u['languages'], true) ?: []));
            $html .= '<tr' . ($u['blocked'] ? ' class="acc-off"' : '') . '><td><b>' . acc_at($u['username']) . '</b>' . (acc_online($u) ? ' <span class="acc-dot"></span>' : '')
                   . ($u['role'] === 'admin' ? ' <span class="acc-tag">admin</span>' : '') . ($u['display_name'] !== '' ? '<br><small>' . h($u['display_name']) . '</small>' : '')
                   . ($u['country'] . $u['city'] !== '' ? '<br><small>' . h(trim($u['city'] . ', ' . $u['country'], ', ')) . '</small>' : '') . '</td><td>' . h($u['email'])
                   . ($u['verified_at'] ? ' ✓' : ' <small>(' . h(at('not_verified')) . ')</small>') . '</td><td><small>' . h($langs) . '</small></td><td>'
                   . h(acc_when((int) $u['created_at'])) . '</td><td>' . h(acc_when((int) $u['last_seen'])) . '</td><td class="acc-acts">'
                   . '<a class="acc-mini" href="/messages/@' . h($u['username']) . '">' . h(at('a_message_user')) . '</a>'
                   . ((int) $u['id'] !== (int) $me['id'] ? $btn('block', (int) $u['id'], $u['blocked'] ? at('a_unblock') : at('a_block'), 'danger')
                       . $btn('role', (int) $u['id'], $u['role'] === 'admin' ? at('a_drop_admin') : at('a_make_admin')) : '') . '</td></tr>';
        }
        $html .= '</table></div>';
    } elseif ($sec === 'messages') {
        $rows = aq("SELECT m.*, f.username AS f_name, t.username AS t_name FROM messages m JOIN users f ON f.id = m.from_id
                    JOIN users t ON t.id = m.to_id WHERE m.to_id IN ($in) ORDER BY m.created_at DESC LIMIT 300");
        $html .= $rows ? '<ul class="acc-list">' : '<p class="acc-card acc-empty">' . h(at('no_messages')) . '</p>';
        foreach ($rows as $m) {
            $html .= '<li><a href="/messages/@' . h($m['f_name']) . '"><span class="acc-who">' . acc_at($m['f_name']) . ' → ' . acc_at($m['t_name'])
                   . '</span><span class="acc-subj">' . h($m['subject']) . ' — ' . h(mb_substr($m['body'], 0, 120)) . '</span><span class="acc-when">'
                   . h(acc_when((int) $m['created_at'])) . '</span>' . ($m['read_at'] ? '' : '<b class="acc-badge">•</b>') . '</a></li>';
        }
        $html .= $rows ? '</ul>' : '';
    } elseif ($sec === 'translations') {
        $rows = aq('SELECT t.*, u.username FROM translations t JOIN users u ON u.id = t.user_id ORDER BY
                    CASE t.status WHEN \'received\' THEN 0 WHEN \'reviewing\' THEN 1 ELSE 2 END, t.created_at DESC LIMIT 300');
        if (!$rows) {
            $html .= '<p class="acc-card acc-empty">—</p>';
        }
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
                   . '<form method="post" class="acc-tr-f">' . acc_field() . '<input type="hidden" name="do" value="status"><input type="hidden" name="id" value="' . (int) $t['id'] . '">'
                   . '<select name="status">' . $sel . '</select><input name="note" value="' . h($t['admin_note']) . '" placeholder="' . h(at('a_note')) . '">'
                   . '<button class="acc-mini">' . h(at('save')) . '</button></form></section>';
        }
    } elseif ($sec === 'reserved') {
        $html .= '<p class="acc-lead">' . h(at('a_reserved_note')) . '</p><form method="post" class="acc-search">' . acc_field()
               . '<input type="hidden" name="do" value="reserve"><input name="name" placeholder="' . h(at('username')) . '" required>'
               . '<button class="acc-mini">' . h(at('a_add')) . '</button></form><p>';
        foreach (aq('SELECT name FROM reserved ORDER BY name') as $r) {
            $html .= '<form method="post" class="inline acc-chip">' . acc_field() . '<input type="hidden" name="do" value="unreserve">'
                   . '<input type="hidden" name="name" value="' . h($r['name']) . '">' . h($r['name']) . ' <button title="' . h(at('a_remove')) . '">×</button></form>';
        }
        $html .= '</p>';
    } elseif ($sec === 'mail') {
        $c = acc_mail_config();
        $html .= '<p class="acc-note ' . ($c ? 'ok' : 'warn') . '">' . h($c ? at('a_mail_ok', ['from' => $c['from'] ?? $c['user'], 'host' => $c['host']]) : at('a_mail_none')) . '</p>'
               . '<form method="post">' . acc_field() . '<input type="hidden" name="do" value="test"><button class="acc-go">' . h(at('a_mail_test')) . '</button></form>'
               . '<h2>' . h(at('a_mail_log')) . '</h2><div class="acc-scroll"><table class="acc-table"><tr><th>' . h(at('date')) . '</th><th>' . h(at('email'))
               . '</th><th>' . h(at('subject')) . '</th><th></th></tr>';
        foreach (aq('SELECT * FROM mail_log ORDER BY id DESC LIMIT 100') as $m) {
            $html .= '<tr><td>' . h(acc_when((int) $m['at'])) . '</td><td>' . h($m['to_addr']) . '</td><td>' . h($m['subject']) . '</td><td>'
                   . ($m['ok'] ? '✓' : '✗ <small>' . h($m['error']) . '</small>') . '</td></tr>';
        }
        $html .= '</table></div>';
    }
    return acc_shell(at('admin'), $html, 'admin');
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

// php app/accounts.php --admin NAME EMAIL   (the password on standard input; deploy/admin_account.sh asks it)
if (PHP_SAPI === 'cli' && isset($argv[0]) && realpath($argv[0]) === __FILE__) {
    if (($argv[1] ?? '') !== '--admin' || count($argv) < 4) {
        fwrite(STDERR, "usage: php app/accounts.php --admin NAME EMAIL  (the password on standard input)\n");
        exit(2);
    }
    if (!function_exists('lang')) {
        function lang(): string
        {
            return 'en';
        }
    }
    $name = strtolower($argv[2]);
    $email = $argv[3];
    $pw = trim((string) stream_get_contents(STDIN));
    if (!acc_username_ok($name) || !filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($pw) < 10) {
        fwrite(STDERR, "a name of 3-24 small letters, digits, . _ -; a valid e-mail; a password of 10 characters or more\n");
        exit(1);
    }
    ax('INSERT OR IGNORE INTO reserved(name) VALUES (?)', [$name]);
    $u = aq1('SELECT * FROM users WHERE username = ? OR email = ?', [$name, $email]);
    if ($u) {
        ax("UPDATE users SET role = 'admin', password_hash = ?, verified_at = COALESCE(verified_at, ?), blocked = 0 WHERE id = ?",
           [password_hash($pw, PASSWORD_DEFAULT), time(), $u['id']]);
        echo "@{$u['username']} is an admin now (password set).\n";
    } else {
        ax("INSERT INTO users(username, email, verified_at, password_hash, role, created_at) VALUES (?, ?, ?, ?, 'admin', ?)",
           [$name, $email, time(), password_hash($pw, PASSWORD_DEFAULT), time()]);
        echo "@$name is opened as an admin.\n";
    }
    @chmod(ACC_DIR . '/users.db', 0600);
}
