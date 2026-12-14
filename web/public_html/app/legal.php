<?php
// isnady.net — isnady's Terms of Service and Privacy Policy, in English and Turkish (the other languages show the English):
// the same words as the app's ui/legal.js in isnady-mobile; Kotan Tech also keeps them at kotan.tech/terms and /privacy.
declare(strict_types=1);

const LEGAL = [
    'en' => [
        'terms' => ['date' => 'Last updated: 14 December 2026', 'parts' => [
            ['isnady', 'These terms apply to isnady, the hadith app for Android published by Kotan Tech ("we"). By using the app you accept them. If you do not accept them, please do not use the app.'],
            ['The free version', 'isnady can be used free of charge, with no time limit and with no subscription. The free version has Sahih al-Bukhari and Sahih Muslim, five new searches a day, and the rest of the app that is not listed under the subscription below: reading the hadith with their Arabic and translations, their grades, saving them and writing notes, reading them aloud, sharing them, the Sira and the other pages of Explore.', 'The other books, the narrators and the Companions, the chains drawn and their roads, and the family trees come with the isnady subscription.'],
            ['The free trial and the subscription', 'The subscription is sold through Google Play. New subscribers get a free trial of the length shown in Google Play (ten days at present), with everything in the app open. When the trial ends, the yearly price shown in Google Play is charged, and the subscription renews every year until it is cancelled.', 'You can cancel at any time in Google Play (Payments and subscriptions → Subscriptions). Cancelled during the free trial, nothing is charged; cancelled later, the subscription stays on until the end of the year already paid. Refunds follow Google Play\'s refund policies.', 'When the free trial ends without a subscription, or the subscription ends (cancelled, expired, refunded or not paid), isnady does not stop: it goes on as the free version above. Nothing on your phone is deleted — the books you downloaded, the hadith you saved, your notes and your settings stay; the books and pages of the subscription open again when you subscribe.', 'isnady asks Google Play on your phone whether the subscription is on. When Google Play cannot be reached (for example with no connection), a subscription seen in the last seven days still counts.', 'We may change what the free version holds or the price of the subscription; a new price applies only from your next renewal, and Google Play tells you before it does.'],
            ['The books', 'isnady shows the hadith books, the rijal works and the Sira as their sources have them, without changing their texts. Translations are their translators\'; grades and verdicts are those of the scholars they are attributed to.', 'isnady is a tool for reading and study. It does not give religious rulings (fatwa); for those, please ask a qualified scholar.', 'The books are downloaded from isnady-data on GitHub, from isnady.net or from a server you add yourself. The rights in the books and translations remain with their owners.'],
            ['Using the app', 'isnady is licensed to you for personal, non-commercial use. Please do not copy, resell or redistribute the app, or circumvent the subscription.', 'The app and the books are provided "as is". We work to keep them correct and available, but we cannot promise that they are free of errors or always available, and, as far as the law allows, we are not liable for damages arising from their use.'],
            ['Changes and contact', 'We may update these terms; the date above shows the latest version. These terms are governed by the laws of the Republic of Türkiye.', 'Questions: info@kotan.tech'],
        ]],
        'privacy' => ['date' => 'Last updated: 14 December 2026', 'parts' => [
            ['In short', 'isnady has no accounts, no advertising and no analytics. What you do in the app stays on your phone. This is the same in the free version, during the free trial and with the subscription.'],
            ['What stays on your phone', 'The books you download, the hadith you save, your notes, your searches, the count of today\'s free searches and your settings are kept on your phone only. We never receive them. They stay when the free trial or the subscription ends. Removing the app (or its folder) removes them.'],
            ['The subscription', 'Payments are made through Google Play and handled by Google under Google\'s privacy policy; we never see your card or bank details.', 'On its first start isnady makes a random identifier that says nothing about you. It is passed to Google Play with a purchase (as the "obfuscated account id") so that the subscription can be matched to the app; it is not linked to your name or e-mail by us.', 'To know whether the subscription is on, isnady asks Google Play on your phone; the answer and its date are kept on the phone, so that the subscription still counts for seven days with no connection.', 'Google shares with us the details of an order that it shows to developers (such as the order number, date, country and amount). We use them only for accounting, refunds and support.'],
            ['Reading aloud and sharing', 'Read aloud uses your phone\'s own text-to-speech engine (for example Google\'s Speech Services, or another engine you have chosen in Android\'s settings): the text being read is given to that engine on your phone, which handles it under its own terms. isnady sends nothing to us.', 'The pictures and texts made by Share are made on your phone and go only where you choose to send them.'],
            ['Downloads', 'The books come from isnady-data on GitHub, from isnady.net, or from a server you add yourself. Like any web request, a download shows that server your IP address; GitHub handles it under its own privacy statement, and isnady.net keeps only the usual server logs for a limited time, for security and to keep the site running. We do not use them to identify you.'],
            ['Children', 'isnady is not directed at children under 13 and collects no personal data from anyone.'],
            ['Changes and contact', 'We may update this policy; the date above shows the latest version.', 'Kotan Tech · info@kotan.tech'],
        ]],
    ],
    'tr' => [
        'terms' => ['date' => 'Son güncelleme: 14 Aralık 2026', 'parts' => [
            ['isnady', 'Bu şartlar, Kotan Tech\'in ("biz") yayımladığı Android hadis uygulaması isnady için geçerlidir. Uygulamayı kullanarak bu şartları kabul etmiş olursunuz. Kabul etmiyorsanız lütfen uygulamayı kullanmayın.'],
            ['Ücretsiz sürüm', 'isnady süre sınırı olmadan ve abonelik gerekmeden ücretsiz kullanılabilir. Ücretsiz sürümde Sahîh-i Buhârî ve Sahîh-i Müslim, günde beş yeni arama ve aşağıda abonelikte sayılanların dışında uygulamanın geri kalanı vardır: hadisleri Arapçaları ve tercümeleriyle okumak, derecelerini görmek, kaydetmek ve not almak, sesli dinlemek, paylaşmak, Siyer ve Keşfet\'in diğer sayfaları.', 'Diğer kitaplar, râviler ve sahâbîler, çizilmiş senetler ve yolları, soy ağaçları isnady aboneliğiyle gelir.'],
            ['Ücretsiz deneme ve abonelik', 'Abonelik Google Play üzerinden satılır. Yeni abonelere Google Play\'de gösterilen süre kadar (şu an on gün) ücretsiz deneme verilir; bu sürede uygulamanın her şeyi açıktır. Deneme bitince Google Play\'de gösterilen yıllık ücret alınır ve abonelik iptal edilene kadar her yıl yenilenir.', 'Aboneliği istediğiniz zaman Google Play\'den (Ödemeler ve abonelikler → Abonelikler) iptal edebilirsiniz. Ücretsiz deneme içinde iptal edilirse hiçbir ücret alınmaz; daha sonra iptal edilirse ödenmiş yılın sonuna kadar açık kalır. İadeler Google Play\'in iade kurallarına tabidir.', 'Ücretsiz deneme abonelik olmadan biterse ya da abonelik sona ererse (iptal, süre dolması, iade veya ödenmemesi), isnady kapanmaz: yukarıdaki ücretsiz sürüm olarak çalışmaya devam eder. Telefonunuzdaki hiçbir şey silinmez — indirdiğiniz kitaplar, kaydettiğiniz hadisler, notlarınız ve ayarlarınız kalır; abonelikteki kitaplar ve sayfalar abone olduğunuzda yeniden açılır.', 'isnady aboneliğin açık olup olmadığını telefonunuzdaki Google Play\'e sorar. Google Play\'e ulaşılamadığında (örneğin internet yokken) son yedi gün içinde görülen abonelik geçerli sayılır.', 'Ücretsiz sürümün içeriğini veya abonelik ücretini değiştirebiliriz; yeni ücret ancak bir sonraki yenilemenizden itibaren geçerli olur ve Google Play bunu önceden size bildirir.'],
            ['Kitaplar', 'isnady hadis kitaplarını, ricâl eserlerini ve siyeri kaynaklarındaki gibi, metinlerini değiştirmeden gösterir. Tercümeler mütercimlerine; hükümler ve cerh-ta\'dîl sözleri, nispet edildikleri âlimlere aittir.', 'isnady okuma ve inceleme aracıdır; fetva vermez. Dinî hükümler için lütfen ehil bir âlime danışın.', 'Kitaplar GitHub\'daki isnady-data\'dan, isnady.net\'ten veya sizin eklediğiniz bir sunucudan indirilir. Kitaplar ve tercümeler üzerindeki haklar sahiplerinde kalır.'],
            ['Uygulamanın kullanımı', 'isnady size kişisel ve ticari olmayan kullanım için lisanslanır. Lütfen uygulamayı kopyalamayın, satmayın, dağıtmayın ve aboneliği aşmaya çalışmayın.', 'Uygulama ve kitaplar "olduğu gibi" sunulur. Doğru ve erişilebilir olmaları için çalışırız; ancak hatasız veya her zaman erişilebilir olacaklarını garanti edemeyiz ve yasaların izin verdiği ölçüde kullanımlarından doğan zararlardan sorumlu değiliz.'],
            ['Değişiklikler ve iletişim', 'Bu şartları güncelleyebiliriz; yukarıdaki tarih en son sürümü gösterir. Bu şartlar Türkiye Cumhuriyeti kanunlarına tabidir.', 'Sorularınız için: info@kotan.tech'],
        ]],
        'privacy' => ['date' => 'Son güncelleme: 14 Aralık 2026', 'parts' => [
            ['Kısaca', 'isnady\'de hesap, reklam ve analiz yoktur. Uygulamada yaptıklarınız telefonunuzda kalır. Bu; ücretsiz sürümde, ücretsiz deneme sırasında ve abonelikte aynıdır.'],
            ['Telefonunuzda kalanlar', 'İndirdiğiniz kitaplar, kaydettiğiniz hadisler, notlarınız, aramalarınız, günün ücretsiz arama sayısı ve ayarlarınız yalnızca telefonunuzda tutulur; bize hiçbir zaman ulaşmaz. Ücretsiz deneme veya abonelik bittiğinde de kalırlar. Uygulamayı (veya klasörünü) silmek bunları da siler.'],
            ['Abonelik', 'Ödemeler Google Play üzerinden yapılır ve Google\'ın gizlilik politikasına göre Google tarafından işlenir; kart veya banka bilgilerinizi hiçbir zaman görmeyiz.', 'isnady ilk açılışta sizin hakkınızda hiçbir şey söylemeyen rastgele bir kimlik üretir. Bu kimlik, aboneliğin uygulamayla eşleşebilmesi için satın almada Google Play\'e ("obfuscated account id" olarak) verilir; tarafımızdan adınız veya e-postanızla ilişkilendirilmez.', 'Aboneliğin açık olup olmadığını öğrenmek için isnady telefonunuzdaki Google Play\'e sorar; cevap ve tarihi telefonda tutulur, böylece abonelik internet olmadan da yedi gün geçerli sayılır.', 'Google, geliştiricilere gösterdiği sipariş bilgilerini (sipariş numarası, tarih, ülke ve tutar gibi) bizimle paylaşır. Bunları yalnızca muhasebe, iade ve destek için kullanırız.'],
            ['Sesli okuma ve paylaşma', 'Sesli okuma telefonunuzun kendi metin okuma motorunu kullanır (örneğin Google\'ın Konuşma Hizmetleri veya Android ayarlarında seçtiğiniz başka bir motor): okunan metin telefonunuzdaki o motora verilir ve motor onu kendi şartlarına göre işler. isnady bize hiçbir şey göndermez.', 'Paylaş ile yapılan resimler ve metinler telefonunuzda hazırlanır ve yalnızca sizin gönderdiğiniz yere gider.'],
            ['İndirmeler', 'Kitaplar GitHub\'daki isnady-data\'dan, isnady.net\'ten veya sizin eklediğiniz bir sunucudan gelir. Her internet isteğinde olduğu gibi indirme sırasında o sunucu IP adresinizi görür; GitHub bunu kendi gizlilik bildirimine göre işler, isnady.net ise güvenlik ve sitenin çalışması için yalnızca olağan sunucu kayıtlarını sınırlı bir süre tutar. Bunları sizi tanımak için kullanmayız.'],
            ['Çocuklar', 'isnady 13 yaşından küçük çocuklara yönelik değildir ve kimseden kişisel veri toplamaz.'],
            ['Değişiklikler ve iletişim', 'Bu politikayı güncelleyebiliriz; yukarıdaki tarih en son sürümü gösterir.', 'Kotan Tech · info@kotan.tech'],
        ]],
    ],
];

/** /privacy and /terms: the page in the reader's language when it is written in it, else in English. */
function page_legal(string $doc): array
{
    $lang = isset(LEGAL[lang()]) ? lang() : 'en';
    $key = $doc === 'privacy' ? 'privacy' : 'terms_of_service';
    $title = T[$key][$lang] ?? T[$key]['en'];
    $d = LEGAL[$lang][$doc];
    $html = '<article class="legal" lang="' . $lang . '" dir="ltr"><h1>' . h($title) . '</h1><p class="legal-date">' . h($d['date']) . '</p>';
    foreach ($d['parts'] as $part) {
        $html .= '<section><h2>' . h(array_shift($part)) . '</h2>';
        foreach ($part as $p) {
            $p = h($p);
            $p = str_replace('info@kotan.tech', '<a href="mailto:info@kotan.tech">info@kotan.tech</a>', $p);
            $html .= '<p>' . $p . '</p>';
        }
        $html .= '</section>';
    }
    $other = $doc === 'privacy' ? ['terms', 'terms_of_service'] : ['privacy', 'privacy'];
    $html .= '<p class="legal-more"><a href="/' . $other[0] . '">' . h(T[$other[1]][$lang] ?? T[$other[1]]['en']) . '</a> · <a href="https://kotan.tech">Kotan Tech</a></p></article>';
    return [$title, $html, 'legal'];
}
