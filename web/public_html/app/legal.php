<?php
// isnady.net — isnady's Terms of Service and Privacy Policy, in English and Turkish (the other languages show the English):
// the same words as the app's ui/legal.js in isnady-mobile; Kotan Tech also keeps them at kotan.tech/terms and /privacy.
declare(strict_types=1);

const LEGAL = [
    'en' => [
        'terms' => ['date' => 'Last updated: 8 December 2026', 'parts' => [
            ['isnady', 'These terms apply to isnady, the hadith app for Android published by Kotan Tech ("we"). By using the app you accept them. If you do not accept them, please do not use the app.'],
            ['The free version and the subscription', 'isnady can be used free of charge with Sahih al-Bukhari and Sahih Muslim and five searches a day. The other books, the narrators, the chains drawn and their family trees come with the isnady subscription.', 'The subscription is sold through Google Play. New subscribers get a free trial of the length shown in Google Play (ten days at present); after it the yearly price shown in Google Play is charged, and the subscription renews every year until it is cancelled.', 'You can cancel at any time in Google Play (Payments and subscriptions → Subscriptions). Cancelled during the free trial, nothing is charged; cancelled later, the subscription stays on until the end of the year already paid. Refunds follow Google Play\'s refund policies.', 'We may change what the free version holds or the price of the subscription; a new price applies only from your next renewal, and Google Play tells you before it does.'],
            ['The books', 'isnady shows the hadith books, the rijal works and the Sira as their sources have them, without changing their texts. Translations are their translators\'; grades and verdicts are those of the scholars they are attributed to.', 'isnady is a tool for reading and study. It does not give religious rulings (fatwa); for those, please ask a qualified scholar.', 'The books are downloaded from isnady-data on GitHub, from isnady.net or from a server you add yourself. The rights in the books and translations remain with their owners.'],
            ['Using the app', 'isnady is licensed to you for personal, non-commercial use. Please do not copy, resell or redistribute the app, or circumvent the subscription.', 'The app and the books are provided "as is". We work to keep them correct and available, but we cannot promise that they are free of errors or always available, and, as far as the law allows, we are not liable for damages arising from their use.'],
            ['Changes and contact', 'We may update these terms; the date above shows the latest version. These terms are governed by the laws of the Republic of Türkiye.', 'Questions: info@kotan.tech'],
        ]],
        'privacy' => ['date' => 'Last updated: 8 December 2026', 'parts' => [
            ['In short', 'isnady has no accounts, no advertising and no analytics. What you do in the app stays on your phone.'],
            ['What stays on your phone', 'The books you download, the hadith you save, your notes, your searches and your settings are kept on your phone only. We never receive them. Removing the app (or its folder) removes them.'],
            ['The subscription', 'Payments are made through Google Play and handled by Google under Google\'s privacy policy; we never see your card or bank details.', 'On its first start isnady makes a random identifier that says nothing about you. It is passed to Google Play with a purchase (as the "obfuscated account id") so that the subscription can be matched to the app; it is not linked to your name or e-mail by us.', 'Google shares with us the details of an order that it shows to developers (such as the order number, date, country and amount). We use them only for accounting, refunds and support.'],
            ['Downloads', 'The books come from isnady-data on GitHub, from isnady.net, or from a server you add yourself. Like any web request, a download shows that server your IP address; GitHub handles it under its own privacy statement, and isnady.net keeps only the usual server logs for a limited time, for security and to keep the site running. We do not use them to identify you.'],
            ['Children', 'isnady is not directed at children under 13 and collects no personal data from anyone.'],
            ['Changes and contact', 'We may update this policy; the date above shows the latest version.', 'Kotan Tech · info@kotan.tech'],
        ]],
    ],
    'tr' => [
        'terms' => ['date' => 'Son güncelleme: 8 Aralık 2026', 'parts' => [
            ['isnady', 'Bu şartlar, Kotan Tech\'in ("biz") yayımladığı Android hadis uygulaması isnady için geçerlidir. Uygulamayı kullanarak bu şartları kabul etmiş olursunuz. Kabul etmiyorsanız lütfen uygulamayı kullanmayın.'],
            ['Ücretsiz sürüm ve abonelik', 'isnady; Sahîh-i Buhârî ve Sahîh-i Müslim ile günde beş aramayla ücretsiz kullanılabilir. Diğer kitaplar, râviler, çizilmiş senetler ve soy ağaçları isnady aboneliğiyle gelir.', 'Abonelik Google Play üzerinden satılır. Yeni abonelere Google Play\'de gösterilen süre kadar (şu an on gün) ücretsiz deneme verilir; ardından Google Play\'de gösterilen yıllık ücret alınır ve abonelik iptal edilene kadar her yıl yenilenir.', 'Aboneliği istediğiniz zaman Google Play\'den (Ödemeler ve abonelikler → Abonelikler) iptal edebilirsiniz. Ücretsiz deneme içinde iptal edilirse hiçbir ücret alınmaz; daha sonra iptal edilirse ödenmiş yılın sonuna kadar açık kalır. İadeler Google Play\'in iade kurallarına tabidir.', 'Ücretsiz sürümün içeriğini veya abonelik ücretini değiştirebiliriz; yeni ücret ancak bir sonraki yenilemenizden itibaren geçerli olur ve Google Play bunu önceden size bildirir.'],
            ['Kitaplar', 'isnady hadis kitaplarını, ricâl eserlerini ve siyeri kaynaklarındaki gibi, metinlerini değiştirmeden gösterir. Tercümeler mütercimlerine; hükümler ve cerh-ta\'dîl sözleri, nispet edildikleri âlimlere aittir.', 'isnady okuma ve inceleme aracıdır; fetva vermez. Dinî hükümler için lütfen ehil bir âlime danışın.', 'Kitaplar GitHub\'daki isnady-data\'dan, isnady.net\'ten veya sizin eklediğiniz bir sunucudan indirilir. Kitaplar ve tercümeler üzerindeki haklar sahiplerinde kalır.'],
            ['Uygulamanın kullanımı', 'isnady size kişisel ve ticari olmayan kullanım için lisanslanır. Lütfen uygulamayı kopyalamayın, satmayın, dağıtmayın ve aboneliği aşmaya çalışmayın.', 'Uygulama ve kitaplar "olduğu gibi" sunulur. Doğru ve erişilebilir olmaları için çalışırız; ancak hatasız veya her zaman erişilebilir olacaklarını garanti edemeyiz ve yasaların izin verdiği ölçüde kullanımlarından doğan zararlardan sorumlu değiliz.'],
            ['Değişiklikler ve iletişim', 'Bu şartları güncelleyebiliriz; yukarıdaki tarih en son sürümü gösterir. Bu şartlar Türkiye Cumhuriyeti kanunlarına tabidir.', 'Sorularınız için: info@kotan.tech'],
        ]],
        'privacy' => ['date' => 'Son güncelleme: 8 Aralık 2026', 'parts' => [
            ['Kısaca', 'isnady\'de hesap, reklam ve analiz yoktur. Uygulamada yaptıklarınız telefonunuzda kalır.'],
            ['Telefonunuzda kalanlar', 'İndirdiğiniz kitaplar, kaydettiğiniz hadisler, notlarınız, aramalarınız ve ayarlarınız yalnızca telefonunuzda tutulur; bize hiçbir zaman ulaşmaz. Uygulamayı (veya klasörünü) silmek bunları da siler.'],
            ['Abonelik', 'Ödemeler Google Play üzerinden yapılır ve Google\'ın gizlilik politikasına göre Google tarafından işlenir; kart veya banka bilgilerinizi hiçbir zaman görmeyiz.', 'isnady ilk açılışta sizin hakkınızda hiçbir şey söylemeyen rastgele bir kimlik üretir. Bu kimlik, aboneliğin uygulamayla eşleşebilmesi için satın almada Google Play\'e ("obfuscated account id" olarak) verilir; tarafımızdan adınız veya e-postanızla ilişkilendirilmez.', 'Google, geliştiricilere gösterdiği sipariş bilgilerini (sipariş numarası, tarih, ülke ve tutar gibi) bizimle paylaşır. Bunları yalnızca muhasebe, iade ve destek için kullanırız.'],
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
