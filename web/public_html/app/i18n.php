<?php
// isnady.net — the interface in Turkish, English and Arabic (the words of isnady's own catalogs where it has them).
declare(strict_types=1);

const LANGS = ['tr' => ['Türkçe', '🇹🇷', 'ltr'], 'en' => ['English', '🇬🇧', 'ltr'], 'ar' => ['العربية', '🇸🇦', 'rtl']];

const T = [
    'other_texts' => ['tr' => '{n} dilde daha', 'en' => '{n} more languages', 'ar' => '{n} لغات أخرى'],
    'tagline' => ['tr' => 'Hadisler, senetleri ve râvileri — hadis ilminin kendi ölçüleriyle',
                  'en' => 'Hadith, their chains and their narrators — by the measures of hadith science itself',
                  'ar' => 'الأحاديث وأسانيدها ورواتها — بموازين علم الحديث نفسه'],
    'intro' => ['tr' => 'isnady, hadis kitaplarını olduğu gibi gösterir ve üzerlerinde çalışır: her hadisin senedini halka halka okur, râvileri ricâl eserlerinin kendi sözleriyle tanır (Sünnî yolda İbn Hacer\'in Takrîb\'i, Şiî yolda Necâşî, Tûsî ve Keşşî), aynı hadisin başka rivayetlerini bulur ve hepsini sayılarla gösterir. Masaüstü uygulaması, komut satırı ve bu site aynı veriden beslenir.',
                'en' => 'isnady shows the hadith books as they are and works on top of them: it reads each chain link by link, identifies the narrators by the rijal works\' own words (Ibn Hajar\'s Taqrib on the Sunni road; al-Najashi, al-Tusi and al-Kashshi on the Shia road), finds the other narrations of the same hadith and shows it all in numbers. The desktop app, the command line and this site read the same data.',
                'ar' => 'يعرض isnady كتب الحديث كما هي ويعمل عليها: يقرأ كل سند حلقةً حلقة، ويعرّف الرواة بألفاظ كتب الرجال نفسها (تقريب ابن حجر في الطريق السني، والنجاشي والطوسي والكشي في الطريق الشيعي)، ويجد روايات الحديث الأخرى، ويعرض ذلك كله بالأرقام. تطبيق سطح المكتب وسطر الأوامر وهذا الموقع يقرؤون البيانات نفسها.'],
    'home' => ['tr' => 'Ana sayfa', 'en' => 'Home', 'ar' => 'الرئيسية'],
    'books' => ['tr' => 'Kitaplar', 'en' => 'Books', 'ar' => 'الكتب'],
    'search' => ['tr' => 'Ara', 'en' => 'Search', 'ar' => 'بحث'],
    'narrators' => ['tr' => 'Râvîler', 'en' => 'Narrators', 'ar' => 'الرواة'],
    'narrator' => ['tr' => 'Râvî', 'en' => 'Narrator', 'ar' => 'الراوي'],
    'download' => ['tr' => 'İndir', 'en' => 'Download', 'ar' => 'تنزيل'],
    'hadith' => ['tr' => 'Hadis', 'en' => 'Hadith', 'ar' => 'الحديث'],
    'hadiths' => ['tr' => 'hadis', 'en' => 'hadith', 'ar' => 'حديث'],
    'texts' => ['tr' => 'metin', 'en' => 'texts', 'ar' => 'نص'],
    'chain' => ['tr' => 'Sened', 'en' => 'Chain', 'ar' => 'السند'],
    'chains' => ['tr' => 'Senetler', 'en' => 'Chains', 'ar' => 'الأسانيد'],
    'grades' => ['tr' => 'Hükümler', 'en' => 'Grades', 'ar' => 'الأحكام'],
    'sunni' => ['tr' => 'Sünnî kitaplar', 'en' => 'Sunni books', 'ar' => 'كتب أهل السنة'],
    'shia' => ['tr' => 'Şiî kitaplar', 'en' => 'Shia books', 'ar' => 'كتب الشيعة'],
    'sunni_short' => ['tr' => 'Sünnî', 'en' => 'Sunni', 'ar' => 'سني'],
    'shia_short' => ['tr' => 'Şiî', 'en' => 'Shia', 'ar' => 'شيعي'],
    'sections' => ['tr' => 'Bölümler', 'en' => 'Sections', 'ar' => 'الأبواب'],
    'section' => ['tr' => 'Bölüm', 'en' => 'Section', 'ar' => 'الباب'],
    'all_books' => ['tr' => 'Bütün kitaplar', 'en' => 'All books', 'ar' => 'كل الكتب'],
    'search_hadith' => ['tr' => 'Hadis metninde ara', 'en' => 'Search the hadith texts', 'ar' => 'ابحث في نصوص الأحاديث'],
    'search_narrator' => ['tr' => 'Râvî adında ara', 'en' => 'Search the narrators\' names', 'ar' => 'ابحث في أسماء الرواة'],
    'search_hint' => ['tr' => 'Arapça, Türkçe ya da İngilizce yazın; harekeler, elif ve hemze biçimleri, büyük-küçük harf fark etmez.',
                      'en' => 'Type in Arabic, Turkish or English; diacritics, alif and hamza forms and letter case do not matter.',
                      'ar' => 'اكتب بالعربية أو التركية أو الإنجليزية؛ لا فرق بين الحركات وصور الألف والهمزة.'],
    'results' => ['tr' => 'sonuç', 'en' => 'results', 'ar' => 'نتيجة'],
    'no_results' => ['tr' => 'Sonuç yok.', 'en' => 'No results.', 'ar' => 'لا نتائج.'],
    'more' => ['tr' => 'Sonraki', 'en' => 'Next', 'ar' => 'التالي'],
    'prev' => ['tr' => 'Önceki', 'en' => 'Previous', 'ar' => 'السابق'],
    'next_hadith' => ['tr' => 'Sonraki hadis', 'en' => 'Next hadith', 'ar' => 'الحديث التالي'],
    'prev_hadith' => ['tr' => 'Önceki hadis', 'en' => 'Previous hadith', 'ar' => 'الحديث السابق'],
    'unidentified' => ['tr' => 'tanınmadı', 'en' => 'not identified', 'ar' => 'لم يُعرَّف'],
    'reaches_prophet' => ['tr' => 'Resûlullah ﷺ\'e ulaşır', 'en' => 'reaches the Prophet ﷺ', 'ar' => 'يصل إلى النبي ﷺ'],
    'compiler_road' => ['tr' => 'derleyicinin kendi yolu (Meşyeha)', 'en' => 'the compiler\'s own road (Mashyakha)', 'ar' => 'طريق المصنف (المشيخة)'],
    'verdicts' => ['tr' => 'Ricâl eserlerinde', 'en' => 'In the rijal works', 'ar' => 'في كتب الرجال'],
    'names' => ['tr' => 'Adları', 'en' => 'Names', 'ar' => 'أسماؤه'],
    'died' => ['tr' => 'Vefatı', 'en' => 'Died', 'ar' => 'الوفاة'],
    'tabaqa' => ['tr' => 'Tabaka', 'en' => 'Generation (tabaqa)', 'ar' => 'الطبقة'],
    'kunya' => ['tr' => 'Künye', 'en' => 'Kunya', 'ar' => 'الكنية'],
    'nisba' => ['tr' => 'Nisbe', 'en' => 'Nisba', 'ar' => 'النسبة'],
    'tradition' => ['tr' => 'Yol', 'en' => 'Road', 'ar' => 'الطريق'],
    'in_chains' => ['tr' => 'Senetlerde', 'en' => 'In the chains', 'ar' => 'في الأسانيد'],
    'times_in_chains' => ['tr' => 'halkada, {h} hadiste', 'en' => 'links, in {h} hadith', 'ar' => 'حلقة، في {h} حديث'],
    'teachers' => ['tr' => 'Kimden rivayet eder', 'en' => 'Narrates from', 'ar' => 'يروي عن'],
    'students' => ['tr' => 'Kimler ondan rivayet eder', 'en' => 'Narrated from him by', 'ar' => 'روى عنه'],
    'in_books' => ['tr' => 'Kitaplara göre', 'en' => 'By book', 'ar' => 'حسب الكتب'],
    'some_hadith' => ['tr' => 'Rivayet ettiği hadislerden', 'en' => 'Some of his hadith', 'ar' => 'من أحاديثه'],
    'install' => ['tr' => 'Kurulum', 'en' => 'Install', 'ar' => 'التثبيت'],
    'portable' => ['tr' => 'Taşınabilir uygulamalar (kurulumsuz): Windows, Linux, macOS', 'en' => 'Portable apps (no setup): Windows, Linux, macOS', 'ar' => 'تطبيقات محمولة (بلا تثبيت): ويندوز ولينكس وماك'],
    'releases' => ['tr' => 'GitHub Releases', 'en' => 'GitHub Releases', 'ar' => 'إصدارات GitHub'],
    'ready_db' => ['tr' => 'Hazır veritabanı', 'en' => 'Ready database', 'ar' => 'قاعدة البيانات الجاهزة'],
    'ready_db_text' => ['tr' => 'isnady-data\'nın bütün kitapları, senetleri okunmuş ve râvileri tanınmış olarak tek dosyada (yalnız ricâl eserlerinin sözüyle, tahminsiz). Uygulama ilk açılışta bunu kendisi indirebilir.',
                        'en' => 'All the books of isnady-data in one file, their chains read and their narrators identified (by the rijal works\' words alone, no guesses). The app can download it itself on first start.',
                        'ar' => 'كل كتب isnady-data في ملف واحد، أسانيدها مقروءة ورواتها معرَّفون (بألفاظ كتب الرجال وحدها، بلا تخمين). يستطيع التطبيق تنزيله بنفسه عند أول تشغيل.'],
    'date' => ['tr' => 'Tarih', 'en' => 'Date', 'ar' => 'التاريخ'],
    'size' => ['tr' => 'Boyut', 'en' => 'Size', 'ar' => 'الحجم'],
    'or_in_app' => ['tr' => 'ya da uygulamadan', 'en' => 'or from the app', 'ar' => 'أو من التطبيق'],
    'source_code' => ['tr' => 'Kaynak kodu ve veri', 'en' => 'Source code and data', 'ar' => 'الشيفرة والبيانات'],
    'features' => ['tr' => 'Neler var', 'en' => 'What is in it', 'ar' => 'ما فيه'],
    'f_books' => ['tr' => 'Kitaplar kendi düzeninde: bölüm bölüm, Arapçası ve çevirileriyle.', 'en' => 'The books in their own order: section by section, in Arabic and in translation.', 'ar' => 'الكتب بترتيبها: بابًا بابًا، بالعربية وترجماتها.'],
    'f_chains' => ['tr' => 'Her hadisin senedi halka halka; rivayet lafzı (حدثنا، أخبرنا، عن) ve tanınan râvi.', 'en' => 'Every hadith\'s chain link by link; the word of transmission (haddathana, akhbarana, \'an) and the narrator identified.', 'ar' => 'سند كل حديث حلقةً حلقة؛ صيغة الأداء (حدثنا، أخبرنا، عن) والراوي المعرَّف.'],
    'f_narrators' => ['tr' => 'Râvi kartı: ricâl eserlerinin hükmü, tabakası, vefatı, hocaları ve talebeleri.', 'en' => 'The narrator\'s card: the rijal works\' verdict, his generation, death, teachers and students.', 'ar' => 'بطاقة الراوي: حكم كتب الرجال وطبقته ووفاته وشيوخه وتلاميذه.'],
    'f_two' => ['tr' => 'İki yol: Sünnî kitaplar Sünnî ricâl ile, Şiî kitaplar Şiî ricâl ile — karışmaz.', 'en' => 'Two roads: Sunni books with the Sunni rijal, Shia books with the Shia rijal — never mixed.', 'ar' => 'طريقان: كتب أهل السنة برجالهم، وكتب الشيعة برجالهم — لا يختلطان.'],
    'site_note' => ['tr' => 'Bu site isnady-data\'nın hazır veritabanını okur; kitaplar değiştirilmez. Daha fazlası (istatistikler, tahric, ortak halka, hayatlar) masaüstü uygulamasında.',
                    'en' => 'This site reads isnady-data\'s ready database; the books are not changed. More (statistics, takhrij, the common link, lives) is in the desktop app.',
                    'ar' => 'يقرأ هذا الموقع قاعدة بيانات isnady-data الجاهزة؛ ولا تُغيَّر الكتب. والمزيد (الإحصاءات والتخريج والمدار والتراجم) في تطبيق سطح المكتب.'],
    'not_ready' => ['tr' => 'Veritabanı henüz kurulmadı.', 'en' => 'The database is not installed yet.', 'ar' => 'لم تُثبَّت قاعدة البيانات بعد.'],
    'not_found' => ['tr' => 'Bulunamadı.', 'en' => 'Not found.', 'ar' => 'غير موجود.'],
    'theme' => ['tr' => 'Tema', 'en' => 'Theme', 'ar' => 'السمة'],
    'number' => ['tr' => 'No.', 'en' => 'No.', 'ar' => 'رقم'],
    'open' => ['tr' => 'Aç', 'en' => 'Open', 'ar' => 'افتح'],
];

// Ibn Hajar's twelve ranks (core.rijal.RANK_LABELS) and the Shia four (core.shia_rijal.RANKS), in isnady's words
const RANKS = [
    'ibn-hajar-taqrib' => [
        1 => ['tr' => 'Sahâbî', 'en' => 'Companion', 'ar' => 'صحابي'],
        2 => ['tr' => 'övgüsü pekiştirilmiş (sika sika, sika hâfız)', 'en' => 'praise confirmed (thiqa thiqa, thiqa hafiz)', 'ar' => 'مؤكَّد المدح'],
        3 => ['tr' => 'güvenilir (sika)', 'en' => 'trustworthy (thiqa)', 'ar' => 'ثقة'],
        4 => ['tr' => 'doğru sözlü (sadûk)', 'en' => 'truthful (saduq)', 'ar' => 'صدوق'],
        5 => ['tr' => 'hata yapan doğru sözlü (sadûk yehim)', 'en' => 'truthful with lapses (saduq yahim)', 'ar' => 'صدوق يهم'],
        6 => ['tr' => 'makbûl (takip edilince)', 'en' => 'acceptable when followed (maqbul)', 'ar' => 'مقبول'],
        7 => ['tr' => 'hali bilinmeyen (mestûr)', 'en' => 'unestablished (mastur)', 'ar' => 'مستور'],
        8 => ['tr' => 'zayıf (da\'îf)', 'en' => 'weak (da\'if)', 'ar' => 'ضعيف'],
        9 => ['tr' => 'tanınmayan (mechûl)', 'en' => 'unknown (majhul)', 'ar' => 'مجهول'],
        10 => ['tr' => 'terk edilmiş (metrûk)', 'en' => 'abandoned (matruk)', 'ar' => 'متروك'],
        11 => ['tr' => 'yalancılıkla itham edilmiş', 'en' => 'accused of lying', 'ar' => 'متّهم بالكذب'],
        12 => ['tr' => 'yalancı, uyduran', 'en' => 'liar, fabricator', 'ar' => 'كذّاب'],
    ],
    'shia' => [
        1 => ['tr' => 'güvenilir (sika)', 'en' => 'trustworthy (thiqa)', 'ar' => 'ثقة'],
        2 => ['tr' => 'övülmüş (memdûh)', 'en' => 'praised (mamduh)', 'ar' => 'ممدوح'],
        3 => ['tr' => 'güvenilir ama İmâmî değil (muvessak)', 'en' => 'trustworthy, not Imami (muwaththaq)', 'ar' => 'موثّق'],
        4 => ['tr' => 'zayıf (da\'îf)', 'en' => 'weak (da\'if)', 'ar' => 'ضعيف'],
    ],
];

// the words of transmission as the chains have them (isnad_links.transmission)
const TRANSMISSION = [
    "'an" => 'عن', 'haddathana' => 'حدثنا', 'haddathani' => 'حدثني', 'akhbarana' => 'أخبرنا', 'akhbarani' => 'أخبرني',
    "anba'ana" => 'أنبأنا', "anba'ani" => 'أنبأني', 'anna' => 'أن', 'balagha' => 'بلغ', 'qala' => 'قال',
    "sami'a" => 'سمع', "sami'tu" => 'سمعت', "sa'ala" => 'سأل', "sa'altu" => 'سألت', "su'ila" => 'سئل',
    "qara'tu 'ala" => 'قرأت على', "quri'a 'ala" => 'قرئ على', 'kataba' => 'كتب', 'wajadtu' => 'وجدت',
    "za'ama" => 'زعم', 'rawaytuhu' => 'رويته عن', 'bare' => '',
];

// the editions' languages (editions.language) in the interface language
const LANGUAGES = [
    'Arabic' => ['tr' => 'Arapça', 'ar' => 'العربية'], 'English' => ['tr' => 'İngilizce', 'ar' => 'الإنجليزية'],
    'Turkish' => ['tr' => 'Türkçe', 'ar' => 'التركية'], 'Urdu' => ['tr' => 'Urduca', 'ar' => 'الأردية'],
    'Indonesian' => ['tr' => 'Endonezce', 'ar' => 'الإندونيسية'], 'Bengali' => ['tr' => 'Bengalce', 'ar' => 'البنغالية'],
    'French' => ['tr' => 'Fransızca', 'ar' => 'الفرنسية'], 'Russian' => ['tr' => 'Rusça', 'ar' => 'الروسية'],
    'Tamil' => ['tr' => 'Tamilce', 'ar' => 'التاميلية'],
];

function language_name(string $language): string
{
    return LANGUAGES[$language][lang()] ?? $language;
}

function lang(): string
{
    static $lang = null;
    if ($lang !== null) {
        return $lang;
    }
    $ask = $_GET['lang'] ?? $_COOKIE['lang'] ?? '';
    if (!isset(LANGS[$ask])) {
        $accept = strtolower(substr($_SERVER['HTTP_ACCEPT_LANGUAGE'] ?? 'tr', 0, 2));
        $ask = isset(LANGS[$accept]) ? $accept : 'tr';
    }
    if (isset($_GET['lang']) && isset(LANGS[$_GET['lang']]) && !headers_sent()) {
        setcookie('lang', $ask, ['expires' => time() + 365 * 86400, 'path' => '/', 'samesite' => 'Lax']);
    }
    return $lang = $ask;
}

function t(string $key, array $vars = []): string
{
    $s = T[$key][lang()] ?? T[$key]['en'] ?? $key;
    foreach ($vars as $k => $v) {
        $s = str_replace('{' . $k . '}', (string) $v, $s);
    }
    return $s;
}

function rank_label(?string $scheme, $rank): string
{
    if ($scheme === null || $rank === null) {
        return '';
    }
    return RANKS[$scheme][(int) $rank][lang()] ?? '';
}
