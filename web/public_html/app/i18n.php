<?php
// isnady.net — the interface in Turkish, English and Arabic (the words of isnady's own catalogs where it has them).
declare(strict_types=1);

const LANGS = ['tr' => ['Türkçe', '🇹🇷', 'ltr'], 'en' => ['English', '🇬🇧', 'ltr'], 'ar' => ['العربية', '🇸🇦', 'rtl']];

const T = [
    'sample_chain' => ['tr' => 'Bir senet, halka halka', 'en' => 'One chain, link by link', 'ar' => 'إسناد، حلقةً حلقة'],
    'read_hadith' => ['tr' => 'Hadisi oku', 'en' => 'Read the hadith', 'ar' => 'اقرأ الحديث'],
    'identified_share' => ['tr' => 'halkanın râvisi tanındı', 'en' => 'of the links name a known narrator', 'ar' => 'من الحلقات راويها معروف'],
    'how_title' => ['tr' => 'isnady ne yapar', 'en' => 'What isnady does', 'ar' => 'ماذا يصنع إسنادي'],
    'more_books' => ['tr' => '{n} kitap daha', 'en' => '{n} more books', 'ar' => '{n} كتب أخرى'],
    'n_books' => ['tr' => '{n} kitap', 'en' => '{n} books', 'ar' => '{n} كتابًا'],
    'n_hadith' => ['tr' => '{n} hadis', 'en' => '{n} hadith', 'ar' => '{n} حديثًا'],
    'copy' => ['tr' => 'Kopyala', 'en' => 'Copy', 'ar' => 'انسخ'],
    'copied' => ['tr' => 'Kopyalandı', 'en' => 'Copied', 'ar' => 'نُسخ'],
    'legend_good' => ['tr' => 'güvenilir', 'en' => 'reliable', 'ar' => 'مقبول'],
    'legend_fair' => ['tr' => 'orta', 'en' => 'middling', 'ar' => 'وسط'],
    'legend_weak' => ['tr' => 'zayıf', 'en' => 'weak', 'ar' => 'ضعيف'],
    'apps' => ['tr' => 'Uygulamalar', 'en' => 'Apps', 'ar' => 'التطبيقات'],
    'data' => ['tr' => 'Veri', 'en' => 'Data', 'ar' => 'البيانات'],
    'language' => ['tr' => 'Dil', 'en' => 'Language', 'ar' => 'اللغة'],
    'skip' => ['tr' => 'İçeriğe geç', 'en' => 'Skip to content', 'ar' => 'انتقل إلى المحتوى'],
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
    'seyyid' => ['tr' => "Seyyid şecereleri", 'en' => "Seyyid lineages", 'ar' => "أنساب السادة"],
    'sy_title' => ['tr' => "Seyyid şecereleri", 'en' => "Seyyid lineages", 'ar' => "أنساب السادة"],
    'sy_intro' => ['tr' => "Bir seyyidin soyu, kendisinden Hz. Hasan'a ya da Hz. Hüseyin'e, oradan Hz. Ali ile Hz. Fâtıma'ya ve Hz. Peygamber'e ﷺ kadar — her halkası arşivdeki bir belgeyle. Belgesi gösterilmeyen halka ispatlanmış sayılmaz, \"iddia\" diye ayrı işaretlenir.", 'en' => "A seyyid's lineage, from him up to al-Hasan or al-Husayn, and through 'Ali and Fatima to the Prophet ﷺ — each link with a document of the archives. A link whose document is not given is not counted as proven; it is marked a claim.", 'ar' => "نسب السيد منه إلى الحسن أو الحسين، ثم إلى علي وفاطمة والنبي ﷺ — كل حلقة بوثيقة من الأرشيف. والحلقة التي لم تُذكر وثيقتها لا تُعدّ ثابتة، بل تُعلَّم «دعوى»."],
    'sy_published' => ['tr' => "Yayımlananlar", 'en' => "Published", 'ar' => "المنشورة"],
    'sy_add' => ['tr' => "Şecere ekle", 'en' => "Add a lineage", 'ar' => "أضف نسبًا"],
    'sy_review' => ['tr' => "İnceleme", 'en' => "Review", 'ar' => "المراجعة"],
    'sy_proven' => ['tr' => "belgeyle ispatlı halka", 'en' => "a link proven by a document", 'ar' => "حلقة ثابتة بوثيقة"],
    'sy_claim' => ['tr' => "iddia: belge yok", 'en' => "a claim: no document", 'ar' => "دعوى: بلا وثيقة"],
    'sy_counts' => ['tr' => "{top} kolu · {g} nesil · {p} belgeli · {c} iddia", 'en' => "{g} generations to {top} · {p} proven · {c} claims", 'ar' => "{g} جيلًا إلى {top} · {p} ثابتة · {c} دعوى"],
    'sy_whole' => ['tr' => "Her halkası belgeli: Hz. Peygamber'e ﷺ belgeyle ulaşır", 'en' => "Every link proven: reaches the Prophet ﷺ by documents", 'ar' => "كل حلقة ثابتة: يتصل بالنبي ﷺ بالوثائق"],
    'sy_not_whole' => ['tr' => "{c} halkanın belgesi yok; şecere bu halkalarda iddiadır.", 'en' => "{c} link(s) have no document; there the lineage is a claim.", 'ar' => "{c} حلقة بلا وثيقة؛ فالنسب فيها دعوى."],
    'sy_none' => ['tr' => "Henüz yayımlanmış şecere yok. İlkini belgeleriyle siz ekleyin.", 'en' => "No lineage is published yet. Add the first, with its documents.", 'ar' => "لا نسب منشور بعد. أضف الأول بوثائقه."],
    'sy_how' => ['tr' => "isnady'de", 'en' => "In isnady", 'ar' => "في isnady"],
    'sy_how_text' => ['tr' => "Yayımlanan şecereler isnady'nin Şecereler sayfasında (Seyyid şecereleri) ve komut satırında görülür; buradan indirilir:", 'en' => "The published lineages are seen on isnady's Genealogies page (Seyyid lineages) and on the command line; they are downloaded from here:", 'ar' => "تُرى الأنساب المنشورة في صفحة الأنساب في isnady وفي سطر الأوامر؛ وتُنزَّل من هنا:"],
    'sy_hasan' => ['tr' => "Hz. Hasan b. Ali", 'en' => "al-Hasan b. 'Ali", 'ar' => "الحسن بن علي"],
    'sy_husayn' => ['tr' => "Hz. Hüseyin b. Ali", 'en' => "al-Husayn b. 'Ali", 'ar' => "الحسين بن علي"],
    'sy_son_of' => ['tr' => "Babası: {f}", 'en' => "son of {f}", 'ar' => "ابن {f}"],
    'sy_to_prophet' => ['tr' => "Hz. Ali ile Hz. Peygamber'in ﷺ kızı Hz. Fâtıma'nın oğlu", 'en' => "son of 'Ali and Fatima, daughter of the Prophet ﷺ", 'ar' => "ابن علي وفاطمة بنت رسول الله ﷺ"],
    'sy_no_doc' => ['tr' => "Bu halka için belge verilmedi: iddia.", 'en' => "No document was given for this link: a claim.", 'ar' => "لم تُذكر وثيقة لهذه الحلقة: دعوى."],
    'sy_see_doc' => ['tr' => "Belgeyi gör", 'en' => "See the document", 'ar' => "اعرض الوثيقة"],
    'sy_died_label' => ['tr' => "Vefatı", 'en' => "Died", 'ar' => "الوفاة"],
    'sy_died' => ['tr' => "vefatı", 'en' => "died", 'ar' => "توفي"],
    'sy_by' => ['tr' => "Ekleyen", 'en' => "Added by", 'ar' => "أضافه"],
    'sy_approved_on' => ['tr' => "yayım", 'en' => "published", 'ar' => "نُشر"],
    'sy_defter' => ['tr' => "defter", 'en' => "register", 'ar' => "دفتر"],
    'sy_page' => ['tr' => "s.", 'en' => "p.", 'ar' => "ص"],
    'sy_no' => ['tr' => "hüküm", 'en' => "no.", 'ar' => "رقم"],
    'sy_kind_nakib' => ['tr' => "Nakîbü'l-eşrâf kaydı", 'en' => "Register of the naqib al-ashraf", 'ar' => "سجل نقيب الأشراف"],
    'sy_kind_secere' => ['tr' => "Şecerename", 'en' => "Genealogy (şecerename)", 'ar' => "شجرة نسب"],
    'sy_kind_huccet' => ['tr' => "Hüccet / sicil", 'en' => "Court record (hüccet, sicil)", 'ar' => "حجة / سجل شرعي"],
    'sy_kind_defter' => ['tr' => "Defter kaydı", 'en' => "Register entry", 'ar' => "قيد دفتر"],
    'sy_kind_berat' => ['tr' => "Berat", 'en' => "Berat", 'ar' => "براءة"],
    'sy_kind_other' => ['tr' => "Başka bir belge", 'en' => "Another document", 'ar' => "وثيقة أخرى"],
    'sy_document' => ['tr' => "Belge", 'en' => "Document", 'ar' => "وثيقة"],
    'sy_archive' => ['tr' => "Arşiv", 'en' => "Archive", 'ar' => "الأرشيف"],
    'sy_kind' => ['tr' => "Belgenin türü", 'en' => "Kind of document", 'ar' => "نوع الوثيقة"],
    'sy_fond' => ['tr' => "Fon", 'en' => "Fond", 'ar' => "المجموعة"],
    'sy_dosya' => ['tr' => "Dosya", 'en' => "Dosya (file)", 'ar' => "الملف"],
    'sy_gomlek' => ['tr' => "Gömlek", 'en' => "Gömlek", 'ar' => "القميص"],
    'sy_image_url' => ['tr' => "Görüntünün adresi", 'en' => "The picture's address", 'ar' => "رابط الصورة"],
    'sy_upload' => ['tr' => "ya da görüntüyü yükleyin (JPG, PNG, WebP, PDF; en çok 8 MB)", 'en' => "or upload the picture (JPG, PNG, WebP, PDF; 8 MB at most)", 'ar' => "أو ارفع الصورة (JPG، PNG، WebP، PDF؛ 8 م.ب. على الأكثر)"],
    'sy_note' => ['tr' => "Not", 'en' => "Note", 'ar' => "ملاحظة"],
    'sy_person_first' => ['tr' => "Seyyid (en alttaki kişi)", 'en' => "The seyyid (the latest person)", 'ar' => "السيد (آخر الأشخاص)"],
    'sy_person_next' => ['tr' => "Babası", 'en' => "His father", 'ar' => "أبوه"],
    'sy_name' => ['tr' => "Adı", 'en' => "Name", 'ar' => "الاسم"],
    'sy_name_ar' => ['tr' => "Arapça / Osmanlıca yazılışı", 'en' => "In Arabic / Ottoman letters", 'ar' => "بالحروف العربية"],
    'sy_place' => ['tr' => "Yeri", 'en' => "Place", 'ar' => "المكان"],
    'sy_link_hint' => ['tr' => "Bu kişinin babasına (bir sonraki kişiye, sonuncusu için Hz. Hasan'a / Hz. Hüseyin'e) bağlandığını gösteren belge. Bulunabilmesi için: arşiv ve fon, dosya, gömlek — ya da defter ve sayfa — ya da görüntüsü.", 'en' => "The document that shows this person is the son of the next one (for the last, of al-Hasan / al-Husayn). So it can be found: the archive and fond, dosya, gömlek — or the register and page — or its picture.", 'ar' => "الوثيقة التي تثبت أنه ابن الشخص التالي (وللأخير: ابن الحسن أو الحسين). وليمكن الرجوع إليها: الأرشيف والمجموعة والملف والقميص — أو الدفتر والصفحة — أو صورتها."],
    'sy_add_doc' => ['tr' => "+ Bir belge daha", 'en' => "+ Another document", 'ar' => "+ وثيقة أخرى"],
    'sy_add_person' => ['tr' => "+ Babasını ekle", 'en' => "+ Add his father", 'ar' => "+ أضف أباه"],
    'sy_line' => ['tr' => "Hangi kola bağlanıyor?", 'en' => "Which line does it join?", 'ar' => "إلى أي فرع يتصل؟"],
    'sy_order_hint' => ['tr' => "Seyyidden başlayın ve yukarı çıkın: önce kendisi, sonra babası, dedesi … en sonda Hz. Hasan'ın / Hz. Hüseyin'in oğlu.", 'en' => "Begin with the seyyid and go up: first him, then his father, his grandfather … last, the son of al-Hasan / al-Husayn.", 'ar' => "ابدأ بالسيد ثم اصعد: هو، ثم أبوه، ثم جده … وآخرهم ابن الحسن أو الحسين."],
    'sy_you' => ['tr' => "Siz", 'en' => "You", 'ar' => "أنت"],
    'sy_email' => ['tr' => "E-posta (yayımlanmaz)", 'en' => "E-mail (not published)", 'ar' => "البريد (لا يُنشر)"],
    'sy_consent' => ['tr' => "Belgelerin gerçek olduğunu ve paylaşabileceğimi beyan ederim; şecere incelendikten sonra yayımlanır.", 'en' => "I declare the documents are real and that I may share them; the lineage is published after it is looked at.", 'ar' => "أقرّ بأن الوثائق صحيحة وأن لي نشرها؛ ويُنشر النسب بعد مراجعته."],
    'sy_send' => ['tr' => "Şecereyi gönder", 'en' => "Send the lineage", 'ar' => "أرسل النسب"],
    'sy_add_intro' => ['tr' => "Her halka için belgesini verin: Osmanlı Arşivi (BOA) fon, dosya ve gömlek numarası, nakîbü'l-eşrâf defteri, şecerename, hüccet — ya da görüntüsü. Belgesiz halka da eklenebilir; o halka iddia olarak görünür.", 'en' => "Give each link its document: the Ottoman Archive's (BOA) fond, dosya and gömlek, a register of the naqib al-ashraf, a şecerename, a court record — or its picture. A link may be added without one; it then shows as a claim.", 'ar' => "أعطِ كل حلقة وثيقتها: مجموعة الأرشيف العثماني وملفه وقميصه، أو سجل نقيب الأشراف، أو شجرة النسب، أو الحجة — أو صورتها. ويمكن إضافة حلقة بلا وثيقة فتظهر دعوى."],
    'sy_thanks' => ['tr' => "Şecere alındı", 'en' => "The lineage has come", 'ar' => "وصل النسب"],
    'sy_thanks_text' => ['tr' => "{g} nesil, {p} halkası belgeli. İncelendikten sonra yayımlanacak.", 'en' => "{g} generations, {p} links proven. It will be published once it is looked at.", 'ar' => "{g} جيلًا، {p} حلقة ثابتة. يُنشر بعد مراجعته."],
    'sy_err_form' => ['tr' => "Form süresi doldu; sayfayı yenileyip yeniden gönderin.", 'en' => "The form expired; reload the page and send it again.", 'ar' => "انتهت صلاحية النموذج؛ أعد تحميل الصفحة وأرسله."],
    'sy_err_rate' => ['tr' => "Bugün bu adresten yeterince şecere geldi; yarın yeniden deneyin.", 'en' => "Enough lineages came from this address today; try again tomorrow.", 'ar' => "وصل ما يكفي من هذا العنوان اليوم؛ حاول غدًا."],
    'sy_err_line' => ['tr' => "Hz. Hasan ya da Hz. Hüseyin kolunu seçin.", 'en' => "Choose the line of al-Hasan or of al-Husayn.", 'ar' => "اختر فرع الحسن أو الحسين."],
    'sy_err_people' => ['tr' => "En az bir kişi yazın.", 'en' => "Write at least one person.", 'ar' => "اكتب شخصًا واحدًا على الأقل."],
    'sy_err_consent' => ['tr' => "Beyanı işaretleyin.", 'en' => "Tick the declaration.", 'ar' => "ضع علامة على الإقرار."],
    'sy_err_file' => ['tr' => "{n}. kişinin dosyası yüklenemedi ya da 8 MB'tan büyük.", 'en' => "The file of person {n} could not be uploaded or is over 8 MB.", 'ar' => "تعذّر رفع ملف الشخص {n} أو حجمه فوق 8 م.ب."],
    'sy_err_type' => ['tr' => "{n}. kişinin dosyası JPG, PNG, WebP ya da PDF değil.", 'en' => "The file of person {n} is not JPG, PNG, WebP or PDF.", 'ar' => "ملف الشخص {n} ليس JPG أو PNG أو WebP أو PDF."],
    'sy_err_login' => ['tr' => "Parola yanlış.", 'en' => "Wrong password.", 'ar' => "كلمة المرور خاطئة."],
    'sy_no_password' => ['tr' => "İnceleme parolası kurulmamış (isnady-db/seyyid/admin.hash).", 'en' => "No review password is set (isnady-db/seyyid/admin.hash).", 'ar' => "لم تُضبط كلمة مرور المراجعة."],
    'sy_password' => ['tr' => "Parola", 'en' => "Password", 'ar' => "كلمة المرور"],
    'sy_login' => ['tr' => "Giriş", 'en' => "Sign in", 'ar' => "دخول"],
    'sy_logout' => ['tr' => "Çıkış", 'en' => "Sign out", 'ar' => "خروج"],
    'sy_waiting' => ['tr' => "İncelenmeyi bekleyenler", 'en' => "Waiting to be looked at", 'ar' => "بانتظار المراجعة"],
    'sy_approve' => ['tr' => "Yayımla", 'en' => "Publish", 'ar' => "انشر"],
    'sy_reject' => ['tr' => "Sil", 'en' => "Delete", 'ar' => "احذف"],
    'sy_withdraw' => ['tr' => "Yayından kaldır", 'en' => "Withdraw", 'ar' => "اسحب"],
    'sy_done_approve' => ['tr' => "Yayımlandı.", 'en' => "Published.", 'ar' => "نُشر."],
    'sy_done_reject' => ['tr' => "Silindi.", 'en' => "Deleted.", 'ar' => "حُذف."],
    'sy_done_withdraw' => ['tr' => "Yayından kaldırıldı; incelemede bekliyor.", 'en' => "Withdrawn; it waits in review.", 'ar' => "سُحب؛ ينتظر المراجعة."],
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
