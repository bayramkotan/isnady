<?php
// isnady.net — /cli: the command line on a page of its own, as fiqhboard.com/cli.html (Bayram, 2026-12-27:
// "https://fiqhboard.com/cli.html gibi bir sayfa hazirlayabilir misin isnady.net de isnady icin"). No database: the
// commands, what each does and an example to copy; the terminal on top shows what iy really answers (isnady 0.8.56,
// isnady-data of 2026-12-21). The words in Turkish, English and Arabic; the other languages read the English.
declare(strict_types=1);

const CLI_T = [
    'title' => ['tr' => 'Komut satırı', 'en' => 'The command line', 'ar' => 'سطر الأوامر'],
    'h1' => ['tr' => 'hadis, terminalde', 'en' => 'hadith in a terminal', 'ar' => 'الحديث في الطرفية'],
    'lead' => ['tr' => 'Pencerede ne varsa komut satırında da var, pencere olmadan: arama, senet, râvî, yolların gücü, kitaplar, istatistik. Bir sunucuda, SSH üzerinden ya da bir betikte çalışır. Python sürümünde iy, Rust sürümünde iy-rs yazılır; komutlar ve cevaplar aynıdır.',
               'en' => 'Everything in the window is on the command line too, without a window: search, chains, narrators, the strength of the roads, the books, the statistics. It runs on a server, over SSH or in a script. Type iy for the Python edition and iy-rs for the Rust one; the commands and the answers are the same.',
               'ar' => 'كل ما في النافذة موجود في سطر الأوامر أيضًا، بلا نافذة: البحث والأسانيد والرواة وقوة الطرق والكتب والإحصاءات. يعمل على خادم أو عبر SSH أو في سكربت. اكتب iy للنسخة بلغة بايثون وiy-rs لنسخة رست؛ الأوامر والأجوبة واحدة.'],
    'install' => ['tr' => 'Kurulum', 'en' => 'Install', 'ar' => 'التثبيت'],
    'portable' => ['tr' => 'Kurmadan çalışan sürümler: masaüstü sayfası', 'en' => 'Editions that run without installing: the desktop page', 'ar' => 'نسخ تعمل بلا تثبيت: صفحة سطح المكتب'],
    'term_note' => ['tr' => 'Gerçek çıktı, kısaltılmış: Sahîh-i Buhârî 1 ve yollarının gücü.', 'en' => 'Real output, shortened: Sahih al-Bukhari 1 and the strength of its roads.', 'ar' => 'مخرجات حقيقية مختصرة: صحيح البخاري 1 وقوة طرقه.'],
    'start' => ['tr' => 'Başlarken', 'en' => 'Getting started', 'ar' => 'البداية'],
    's1' => ['tr' => 'Kurun', 'en' => 'Install', 'ar' => 'ثبّت'],
    's1_t' => ['tr' => 'pip, pipx ya da cargo ile; iy ve iy-rs komutları gelir.', 'en' => 'With pip, pipx or cargo; the iy and iy-rs commands come with it.', 'ar' => 'عبر pip أو pipx أو cargo؛ يأتي معه الأمران iy وiy-rs.'],
    's2' => ['tr' => 'Verileri indirin', 'en' => 'Download the data', 'ar' => 'نزّل البيانات'],
    's2_t' => ['tr' => 'Hazır veritabanı tek dosyadır: bütün hadis kitapları, ricâl eserleri, senetler ve râvîler.', 'en' => 'The ready database is one file: every hadith book, the rijal works, the chains and the narrators.', 'ar' => 'قاعدة البيانات الجاهزة ملف واحد: كتب الحديث كلها وكتب الرجال والأسانيد والرواة.'],
    's3' => ['tr' => 'Sorun', 'en' => 'Ask', 'ar' => 'اسأل'],
    's3_t' => ['tr' => 'Bir kelime, bir hadis numarası ya da bir râvî adı.', 'en' => 'A word, a hadith number or a narrator\'s name.', 'ar' => 'كلمة أو رقم حديث أو اسم راوٍ.'],
    'cmds' => ['tr' => 'Komutlar', 'en' => 'The commands', 'ar' => 'الأوامر'],
    'cmds_t' => ['tr' => 'Her komutun bütün seçenekleri ve örnekleri: iy KOMUT --help.', 'en' => 'Every option of a command, with examples: iy COMMAND --help.', 'ar' => 'كل خيارات الأمر مع أمثلة: iy COMMAND --help.'],
    'g_read' => ['tr' => 'Arama ve okuma', 'en' => 'Search and read', 'ar' => 'البحث والقراءة'],
    'g_chain' => ['tr' => 'Senetler ve râvîler', 'en' => 'Chains and narrators', 'ar' => 'الأسانيد والرواة'],
    'g_books' => ['tr' => 'Kitaplar ve istatistik', 'en' => 'Books and statistics', 'ar' => 'الكتب والإحصاءات'],
    'g_learn' => ['tr' => 'Öğren', 'en' => 'Learn', 'ar' => 'تعلّم'],
    'g_data' => ['tr' => 'Veriler ve dışa aktarma', 'en' => 'Data and export', 'ar' => 'البيانات والتصدير'],
    'g_keep' => ['tr' => 'Bakım', 'en' => 'Upkeep', 'ar' => 'الصيانة'],
    'every' => ['tr' => 'Her komut için', 'en' => 'For every command', 'ar' => 'لكل أمر'],
    'e_help' => ['tr' => 'Bir komutun seçenekleri ve örnekleri; yanlış yazılan komuta en yakın olanlar önerilir.', 'en' => 'A command\'s options and examples; a mistyped command gets the nearest ones suggested.', 'ar' => 'خيارات الأمر وأمثلته؛ ويُقترح الأقرب لأمر كُتب خطأً.'],
    'e_window' => ['tr' => 'Komutsuz: pencere açılır.', 'en' => 'Without a command: the window opens.', 'ar' => 'بلا أمر: تُفتح النافذة.'],
    'e_lang' => ['tr' => 'Senedin sözle okunuşu, hayatlar, siyer ve terimler hangi dilde gelsin.', 'en' => 'The language of a chain in words, the lives, the sira and the terms.', 'ar' => 'لغة الإسناد بالكلمات والسير والسيرة والمصطلحات.'],
    'e_json' => ['tr' => 'Programlar için JSON: strength, compare, common-link, isnad-tree, tahric.', 'en' => 'JSON for programs: strength, compare, common-link, isnad-tree, tahric.', 'ar' => 'JSON للبرامج: strength وcompare وcommon-link وisnad-tree وtahric.'],
    'e_pipe' => ['tr' => 'Düz metin: başka komutlara aktarılır, dosyaya yazılır.', 'en' => 'Plain text: piped to other commands, written to a file.', 'ar' => 'نص عادي: يُمرَّر إلى أوامر أخرى أو يُكتب في ملف.'],
    'e_rs' => ['tr' => 'Rust sürümü: aynı komutlar, aynı veritabanı.', 'en' => 'The Rust edition: the same commands, the same database.', 'ar' => 'نسخة رست: الأوامر نفسها وقاعدة البيانات نفسها.'],
    'e_dir' => ['tr' => 'Veritabanının, ayarların ve kendi kaynaklarınızın klasörü.', 'en' => 'The folder of the database, the settings and your own sources.', 'ar' => 'مجلد قاعدة البيانات والإعدادات ومصادرك.'],
    // the commands
    'c_search' => ['tr' => 'Hadis metinlerinde, râvîlerde ya da âlimlerde arar; pencerenin arama motoru.', 'en' => 'Searches the hadith texts, the narrators or the scholars; the window\'s search engine.', 'ar' => 'يبحث في نصوص الحديث أو الرواة أو العلماء؛ محرك بحث النافذة.'],
    'c_phrase' => ['tr' => 'Tam ifade: kelimeler bu sırayla.', 'en' => 'The exact phrase: the words in this order.', 'ar' => 'العبارة بنصها: الكلمات بهذا الترتيب.'],
    'c_book' => ['tr' => 'Bir kitabı kendi sırasında okur: liste, bölümler, bir bölüm.', 'en' => 'Reads a book in its own order: the list, its chapters, a chapter.', 'ar' => 'يقرأ الكتاب بترتيبه: القائمة ثم الأبواب ثم الباب.'],
    'c_quran' => ['tr' => 'Kur\'an, tercümeleri ve âyeti anan hadisler.', 'en' => 'The Qur\'an, its translations and the hadith that name a verse.', 'ar' => 'القرآن وترجماته والأحاديث التي تذكر الآية.'],
    'c_term' => ['tr' => 'Hadis ilimlerinin terimleri sözlüğü.', 'en' => 'The glossary of the hadith sciences.', 'ar' => 'معجم مصطلحات علوم الحديث.'],
    'c_chain' => ['tr' => 'Bir hadisin senedi, halka halka: râvînin kimliği, tabakası, ölümü, hakkındaki söz.', 'en' => 'A hadith\'s chain link by link: who each narrator is, his tabaqa, death and verdict.', 'ar' => 'إسناد الحديث حلقة حلقة: من الراوي وطبقته ووفاته والحكم عليه.'],
    'c_narrator' => ['tr' => 'Bir râvî: hüküm, derece, tabaka, ölüm, kitaplar.', 'en' => 'A narrator: verdict, rank, tabaqa, death, books.', 'ar' => 'راوٍ: الحكم والمرتبة والطبقة والوفاة والكتب.'],
    'c_strength' => ['tr' => 'Sözlerin Hz. Peygamber\'den kitaplara en az bir yolla ulaşma ihtimali.', 'en' => 'How likely the words reached the books from the Prophet through at least one road.', 'ar' => 'احتمال وصول الكلام من النبي ﷺ إلى الكتب بطريق واحد على الأقل.'],
    'c_tahric' => ['tr' => 'Bir hadisin öteki rivayetleri (tahrîc).', 'en' => 'The other narrations of a hadith (takhrij).', 'ar' => 'الروايات الأخرى للحديث (التخريج).'],
    'c_cl' => ['tr' => 'Rivayetlerin senetlerinin buluştuğu yer: ortak râvî (medâr).', 'en' => 'Where the chains of the narrations meet: the common link (madar).', 'ar' => 'ملتقى أسانيد الروايات: المدار.'],
    'c_tree' => ['tr' => 'Bütün rivayetlerin senetleri tek ağaçta; SVG olarak da yazılır.', 'en' => 'The chains of every narration as one tree; also written as SVG.', 'ar' => 'أسانيد الروايات كلها شجرةً واحدة؛ وتُكتب SVG أيضًا.'],
    'c_turuq' => ['tr' => 'Yol sayısına göre garîb, azîz, meşhûr; mütevâtirlik.', 'en' => 'Gharib, aziz or mashhur by the count of the roads; mutawatir.', 'ar' => 'غريب أو عزيز أو مشهور بعدد الطرق؛ والتواتر.'],
    'c_gen' => ['tr' => 'Şecereler: peygamberler, Kureyş, bir râvînin ailesi, ilim silsilesi.', 'en' => 'Genealogies: the prophets, Quraysh, a narrator\'s family, his line of learning.', 'ar' => 'الأنساب: الأنبياء وقريش وأسرة الراوي وسلسلة العلم.'],
    'c_stats' => ['tr' => 'Veritabanında ne var: külliyat, râvîler, senetler, hükümler, kitaplar.', 'en' => 'What the database holds: corpus, narrators, chains, grades, books.', 'ar' => 'ما في قاعدة البيانات: المدونة والرواة والأسانيد والأحكام والكتب.'],
    'c_compare' => ['tr' => 'İki kitap yan yana: hadisleri, senetleri, ortak râvîleri.', 'en' => 'Two books side by side: their hadith, chains and shared narrators.', 'ar' => 'كتابان جنبًا إلى جنب: أحاديثهما وأسانيدهما ورواتهما المشتركون.'],
    'c_scholar' => ['tr' => 'Hadis âlimleri: musannifler, hüküm verenler, cerh ve ta\'dîl ehli.', 'en' => 'The hadith scholars: compilers, graders, critics.', 'ar' => 'علماء الحديث: المصنفون والمحكمون والنقاد.'],
    'c_sources' => ['tr' => 'Yüklü kaynaklar.', 'en' => 'The imported sources.', 'ar' => 'المصادر المستوردة.'],
    'c_learn' => ['tr' => 'Hadisin tarihi ve usulü: yazılışı, derlenişi, tartılışı.', 'en' => 'The history and method of hadith: how they were written, gathered and weighed.', 'ar' => 'تاريخ الحديث ومنهجه: كيف كُتب وجُمع ووُزن.'],
    'c_life' => ['tr' => 'Bir sahâbînin, râvînin ya da âlimin hayatı.', 'en' => 'The life of a Companion, a narrator or a scholar.', 'ar' => 'سيرة صحابي أو راوٍ أو عالم.'],
    'c_sira' => ['tr' => 'Siyer zaman çizelgesi: olaylar, tarihler, âyetler.', 'en' => 'The sira as a timeline: events, dates, verses.', 'ar' => 'السيرة خطًّا زمنيًّا: الأحداث والتواريخ والآيات.'],
    'c_group' => ['tr' => 'Aşere-i mübeşşere, ehl-i kisâ, müminlerin anneleri …', 'en' => 'The ten promised Paradise, the people of the cloak, the Mothers of the Believers …', 'ar' => 'العشرة المبشرون وأهل الكساء وأمهات المؤمنين …'],
    'c_db' => ['tr' => 'Hazır veritabanı: indir, bir dosyadan kullan, göster.', 'en' => 'The ready database: download it, use one from a file, show it.', 'ar' => 'قاعدة البيانات الجاهزة: نزّلها أو استعملها من ملف أو اعرضها.'],
    'c_catalog' => ['tr' => 'Kaynaklar tek tek: listele, yükle, güncelle, kaldır.', 'en' => 'The sources one by one: list, import, update, remove.', 'ar' => 'المصادر واحدًا واحدًا: اعرض واستورد وحدّث واحذف.'],
    'c_export' => ['tr' => 'Hadisler, kitaplar, arama sonuçları, yer imleri: PDF, Word, Excel, CSV, JSON …', 'en' => 'Hadith, books, search results, bookmarks: PDF, Word, Excel, CSV, JSON …', 'ar' => 'الأحاديث والكتب ونتائج البحث والعلامات: PDF وWord وExcel وCSV وJSON …'],
    'c_bm' => ['tr' => 'Klasörlerde yer imleri.', 'en' => 'Bookmarks in folders.', 'ar' => 'علامات مرجعية في مجلدات.'],
    'c_formats' => ['tr' => 'Kendi verinizi getirebileceğiniz biçimler.', 'en' => 'The formats your own data can come in.', 'ar' => 'الصيغ التي يمكن أن تأتي بها بياناتك.'],
    'c_update' => ['tr' => 'isnady\'nin kurulu her kopyasını günceller.', 'en' => 'Updates every installed copy of isnady.', 'ar' => 'يحدّث كل نسخة مثبتة من isnady.'],
    'c_doctor' => ['tr' => 'Kurulumlar, hangisinin çalıştığı ve eskiyen ne varsa.', 'en' => 'The installations, which one runs and what is out of date.', 'ar' => 'التثبيتات وأيها يعمل وما قدم منها.'],
    'c_log' => ['tr' => 'isnady\'nin günlüğü: son satırlar, yalnız hatalar.', 'en' => 'isnady\'s log: the last lines, errors only.', 'ar' => 'سجل isnady: الأسطر الأخيرة أو الأخطاء وحدها.'],
    'c_config' => ['tr' => 'Görünüm ve öteki ayarlar (Düzen → Tercihler ile aynı).', 'en' => 'Appearance and other settings (the same as Edit → Preferences).', 'ar' => 'المظهر والإعدادات الأخرى (مثل تحرير ← التفضيلات).'],
];

/** One of this page's words in the language of the page; English where it has none. */
function cl(string $key): string
{
    $row = CLI_T[$key] ?? [];
    return $row[lang()] ?? $row['en'] ?? $key;
}

/** A command to copy: the code and its Copy button, as everywhere on the site. */
function cli_code(string $code): string
{
    return '<div class="code"><code dir="ltr">' . h($code) . '</code><button type="button" class="copy" data-copy="' . h($code)
         . '" data-done="' . h(t('copied')) . '">' . h(t('copy')) . '</button></div>';
}

function page_cli(): array
{
    $l = lang();
    $word = $l === 'tr' ? 'niyet' : ($l === 'ar' ? 'النية' : 'intention');
    $who = $l === 'tr' ? 'Ebu Hureyre' : 'Abu Hurayra';
    // the install box: pip, pipx and cargo, a tab each (site.js switches .pkg tabs)
    $tabs = $panes = '';
    foreach ([['pip', 'pip install isnady'], ['pipx', 'pipx install isnady'], ['cargo', 'cargo install isnady']] as $i => [$tool, $code]) {
        $tabs .= '<button type="button" role="tab" aria-selected="' . ($i ? 'false' : 'true') . '" data-pkg="' . $i . '">' . $tool . '</button>';
        $panes .= '<div class="code" data-pkg-pane="' . $i . '"' . ($i ? ' hidden' : '') . '><code>' . h($code) . '</code>'
                . '<button type="button" class="copy" data-copy="' . h($code) . '" data-done="' . h(t('copied')) . '">' . h(t('copy')) . '</button></div>';
    }
    $pkg = '<div class="pkg"><div class="pkg-tabs" role="tablist" aria-label="' . h(cl('install')) . '">' . $tabs . '</div>' . $panes . '</div>';

    // the terminal: what iy answers, shortened (isnady 0.8.56 on isnady-data of 2026-12-21)
    $p = '<span class="t-p">$</span> ';
    $dim = fn(string $s) => '<span class="t-dim">' . h($s) . '</span>';
    $ar = fn(string $s) => '<bdi class="t-ar" lang="ar" dir="rtl">' . h($s) . '</bdi>';
    $words = $l === 'tr'
        ? '[tr] El-Humeydî Abdullah b. ez-Zübeyr bize rivayet etti, Süfyân bize rivayet etti, … Ömer b. el-Hattâb\'ı (r.a.) işittim, Hz. Peygamber\'den (s.a.v.).'
        : '[en] Al-Humaydi Abdullah b. al-Zubayr narrated to us, Sufyan narrated to us, … I heard Umar b. al-Khattab (RA), from the Prophet ﷺ.';
    $term = '<figure class="term" aria-label="' . h(cl('term_note')) . '"><div class="term-bar" aria-hidden="true"><i></i><i></i><i></i><span>iy</span></div><pre dir="ltr">'
          . $p . '<b>iy chain bukhari 1</b>' . "\n"
          . '<span class="t-h">Sahih al-Bukhari 1</span>' . "\n"
          . '   1. ' . $ar('حدثنا') . ' ' . $dim('(narrated to us)') . '  ' . $ar('الْحُمَيْدِيُّ عَبْدُ اللَّهِ بْنُ الزُّبَيْرِ') . "\n"
          . '      ' . $dim('tabaqa 10; d. 219 AH; Ibn Hajar: ') . $ar('ثقة حافظ فقيه') . ' <span class="t-good">(rank 2)</span>' . "\n"
          . '   2. ' . $ar('حدثنا') . ' ' . $dim('(narrated to us)') . '  ' . $ar('سُفْيَانُ') . "\n"
          . '      ' . $dim('= not identified (5 possible narrators)') . "\n"
          . '   ' . $dim('…') . "\n"
          . '   6. ' . $ar('سمعت') . ' ' . $dim('(I heard)') . '  ' . $ar('عُمَرَ بْنَ الْخَطَّابِ') . "\n"
          . '      ' . $dim('tabaqa 1; d. 23 AH') . ' <span class="t-good">(rank 1)</span>' . "\n"
          . '      <span class="t-g">-&gt; the Prophet ﷺ</span>' . "\n"
          . '  ' . h($words) . "\n\n"
          . $p . '<b>iy strength bukhari 1</b>' . "\n"
          . $dim('19 narration(s); a model of the chains, not a verdict') . "\n"
          . 'Estimate: <span class="t-g">100%</span> (range 99%–100%) — <span class="t-good">Strong</span>' . "\n"
          . '  Sahih al-Bukhari 1: 94%   Musnad al-Humaydi 30: 88%   ' . $dim('…')
          . '</pre><figcaption>' . h(cl('term_note')) . '</figcaption></figure>';

    $hero = '<section class="cli-hero"><div class="wrap cli-hero-in"><div class="cli-hero-text">'
          . '<h1><span class="cli-cmd" dir="ltr"><span class="t-p">$</span> iy</span> <span class="cli-h1">' . h(cl('h1')) . '</span></h1>'
          . '<p class="lead">' . h(cl('lead')) . '</p>' . $pkg
          . '<p class="cli-port">' . oss_badge() . ' <a href="/desktop#editions">' . h(cl('portable')) . '</a></p></div>'
          . $term . '</div></section>';

    // getting started: a sequence, so numbered
    $steps = [
        ['s1', 's1_t', 'pip install isnady'],
        ['s2', 's2_t', 'iy database download'],
        ['s3', 's3_t', 'iy search ' . $word],
    ];
    $start = '';
    foreach ($steps as [$k, $kt, $code]) {
        $start .= '<li><h3>' . h(cl($k)) . '</h3><p>' . h(cl($kt)) . '</p>' . cli_code($code) . '</li>';
    }
    $start = '<section class="cli-sec"><div class="wrap"><h2>' . h(cl('start')) . '</h2><ol class="cli-steps">' . $start . '</ol></div></section>';

    // the commands, a group each
    $groups = [
        'g_read' => [
            ['search', 'c_search', 'iy search ' . $word],
            ['search --mode phrase', 'c_phrase', 'iy search --mode phrase "إنما الأعمال بالنيات"'],
            ['book', 'c_book', 'iy book bukhari 1'],
            ['quran', 'c_quran', 'iy quran 2:255 --hadith'],
            ['term', 'c_term', 'iy term mursal'],
        ],
        'g_chain' => [
            ['chain', 'c_chain', 'iy chain bukhari 1'],
            ['narrator', 'c_narrator', 'iy narrator "' . $who . '"'],
            ['strength', 'c_strength', 'iy strength bukhari 1'],
            ['tahric', 'c_tahric', 'iy tahric bukhari 1'],
            ['common-link', 'c_cl', 'iy common-link bukhari 1'],
            ['isnad-tree', 'c_tree', 'iy isnad-tree bukhari 1 -o tree.svg'],
            ['turuq', 'c_turuq', 'iy turuq bukhari 1'],
            ['tree', 'c_gen', 'iy tree prophets'],
        ],
        'g_books' => [
            ['stats', 'c_stats', 'iy stats corpus'],
            ['compare', 'c_compare', 'iy compare bukhari muslim'],
            ['scholar', 'c_scholar', 'iy scholar --huffaz'],
            ['sources', 'c_sources', 'iy sources'],
        ],
        'g_learn' => [
            ['learn', 'c_learn', 'iy learn'],
            ['life', 'c_life', 'iy life "' . $who . '"'],
            ['sira', 'c_sira', 'iy sira'],
            ['group', 'c_group', 'iy group'],
        ],
        'g_data' => [
            ['database', 'c_db', 'iy database download'],
            ['catalog', 'c_catalog', 'iy catalog list'],
            ['export', 'c_export', 'iy export hadith bukhari:1-10 --format pdf --output bukhari.pdf'],
            ['bookmark', 'c_bm', 'iy bookmark list'],
            ['formats', 'c_formats', 'iy formats'],
        ],
        'g_keep' => [
            ['update', 'c_update', 'iy update'],
            ['doctor', 'c_doctor', 'iy doctor'],
            ['config', 'c_config', 'iy config'],
            ['log', 'c_log', 'iy log'],
        ],
    ];
    $jump = $ref = '';
    foreach ($groups as $g => $rows) {
        $jump .= '<a href="#' . h($g) . '">' . h(cl($g)) . '</a>';
        $items = '';
        foreach ($rows as [$name, $k, $code]) {
            $items .= '<li><div class="cli-name"><code dir="ltr">' . h($name) . '</code><p>' . h(cl($k)) . '</p></div>' . cli_code($code) . '</li>';
        }
        $ref .= '<section class="cli-group" id="' . h($g) . '"><h3>' . h(cl($g)) . '</h3><ul class="cli-ref">' . $items . '</ul></section>';
    }
    $cmds = '<section class="cli-sec cli-cmds"><div class="wrap"><h2>' . h(cl('cmds')) . '</h2><p class="muted">' . h(cl('cmds_t')) . '</p>'
          . '<nav class="cli-jump" aria-label="' . h(cl('cmds')) . '">' . $jump . '</nav>' . $ref . '</div></section>';

    // for every command
    $every = [
        ['iy COMMAND --help', 'e_help'],
        ['iy', 'e_window'],
        ['--lang tr,en', 'e_lang'],
        ['--json', 'e_json'],
        ['iy … | less', 'e_pipe'],
        ['iy-rs COMMAND', 'e_rs'],
        ['iy datadir', 'e_dir'],
    ];
    $ev = '';
    foreach ($every as [$code, $k]) {
        $ev .= '<li><code dir="ltr">' . h($code) . '</code><span>' . h(cl($k)) . '</span></li>';
    }
    $every = '<section class="cli-sec"><div class="wrap"><h2>' . h(cl('every')) . '</h2><ul class="cli-every">' . $ev . '</ul>'
           . '<p class="cli-links"><a class="gh" href="https://github.com/kotan-tech/isnady">' . GITHUB_MARK . 'GitHub</a>'
           . '<a href="https://pypi.org/project/isnady/">PyPI</a><a href="https://crates.io/crates/isnady">crates.io</a>'
           . '<a href="/download">' . h(t('data_ready')) . '</a></p></div></section>';

    return [cl('title'), $hero . $start . $cmds . $every, 'cli'];
}
