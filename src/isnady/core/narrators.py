"""Who is who in a chain: linking the names read from a chain to narrators
imported from a rijal work (today Ibn Hajar's Taqrib al-Tahdhib).

Evidence, in order; nothing is guessed:
  1. NAME — the words of the name in the chain appear, in order, in one of the
     person's names (full name, kunya, or a name the rijal work gives as
     pointing to him). Names written exactly as a known name are preferred.
  2. BOOK — the person has hadith in this collection (Ibn Hajar's marks:
     a narrator of al-Bukhari carries خ, خت or ع).
  3. ORDER — going towards the Prophet the tabaqa never grows; the last link
     before the Prophet is a Companion (tabaqa 1); the compiler's own teacher
     is from tabaqa 9 or later.
  4. RELATIVES — "عن أبيه", "عن جده" are read from the previous narrator's
     name (the father of Hisham b. 'Urwa is 'Urwa).
  5. TEACHER AND STUDENT (NR-ID1, 2026-10-18) — a name left with several
     candidates ("نافع", "أنس", "إبراهيم", "أبي إسحاق") is the one candidate who
     is seen, in the chains already identified, taking from the identified
     narrator after him or giving to the one before him ("مالك عن نافع عن ابن
     عمر": Nafi' the client of Ibn 'Umar, whom the chains that name him in full
     show between Malik and Ibn 'Umar). Only a clear lead decides (at least
     twice, three times the next candidate; both neighbours must be known and
     he must be seen with both — the last link, the Companion, by the narrator
     before him, three times); confidence 0.6.
  6. CLIENT — "نافع عن ابن عمر": of the candidates, the one whose entry calls
     him the client of the next narrator ("مولى ابن عمر", "مولى ابن عباس").
  7. THE BARE NAME (al-muhmal) — a short hand-written table of names the chains
     leave bare and the neighbours that show which narrator is meant ("إبراهيم
     عن علقمة" is al-Nakha'i, "أبي إسحاق عن البراء" al-Sabi'i, "قتادة عن الحسن"
     al-Basri, "إبراهيم عن علقمة عن عبد الله" 'Alqama b. Qays; NR-ID2: the two Sufyans,
     the two Hammads and the three Hishams by the students and teachers that show each —
     "الحميدي عن سفيان" Ibn 'Uyayna, "أبو نعيم عن سفيان" al-Thawri, "هشام عن أبيه" Ibn
     'Urwa; decided only when the neighbours point to one of them alone).

  8. THE UNNAMED ARE NOBODY (NR-ID2, 2026-10-18) — the Taqrib's mubhamat ("عطاء بن
     يسار عن بعض الصحابة … هو أبو هريرة") are never a candidate: the names in them
     belong to the men around the unnamed one. Names the chains use and the Taqrib
     does not list are added ("ابن شهاب" al-Zuhri, "ابن مسعود", "ابن نمير" father
     and son). The Muwatta's chains begin with Malik himself; a chain of one link
     reaching the Prophet (Mishkat, Riyad al-Salihin) is the Companion, not the
     compiler's teacher. "عن أبيه" is read again once the narrator before it is known.
  9. THE FAMOUS ONE (NR-ID2) — last, a bare name still open is the famous narrator of
     that name when every other evidence left him among its candidates ("أنس" Anas b.
     Malik al-Ansari, "مالك" Malik b. Anas, "ابن عمر" 'Abd Allah b. 'Umar, "شعبة",
     "الزهري" …; confidence 0.5). Names two famous men share (Sufyan, Hammad, Hisham,
     Humayd, Jabir) are left to their neighbours.

A Companion whose Taqrib entry gives no tabaqa (Anas b. Malik: "خادم رسول الله
… مشهور", Ubayy b. Ka'b) is read as tabaqa 1 when the entry says so in other
words (صحابي, له صحبة, خادم رسول الله, بدري …). A name the rijal work gives as
"X عن أمه" (how a woman is named in some chains) is not a name of hers by
itself: "أنس بن مالك عن أمه" made Umm Sulaym a candidate for every "أنس بن مالك".

Last of all (isnady-narrators-12), two neighbours that cannot both be right
are not left so: a narrator his own teacher, a teacher four tabaqat after his
student or six before him, or who died eighty years after him — the less
certain of the two is left unidentified (drop_impossible). The Prophet ﷺ named
by his kunya is never looked up; "عائشة، زوج النبي ﷺ" is read as "عائشة";
"حدثني عمي" is no al-'Ammi; "عن جده عبد الله بن الزبير" is the man named.

When more than one person remains, the link stays unidentified and the number
of candidates is stored, so the interface can say so. MATCHER_ID changes when
these rules change; links are then matched again.
"""

import re
import sqlite3
import zlib
from collections import defaultdict
from typing import Callable

from isnady.core import narrator_rules
from isnady.core.i18n import t, tr
from isnady.core.normalize import normalize
from isnady.core.rijal import COLLECTION_MARKS

MATCHER_ID = "isnady-narrators-24"
_HONORIFIC = re.compile(r"\s*(?:رضي الله (?:تعالي )?عن(?:ه|ها|هما|هم)|رحمه الله|عليه السلام|صلي الله عليه وسلم|"
                        r"(?<!\S)(?:ره|رض)(?!\S)).*$")   # "حدثنا أبي ره": رحمه الله, abbreviated (al-Saduq's books)
# "عائشة، زوج النبي ﷺ", "ثوبان مولى رسول الله ﷺ", "عائشة أم المؤمنين": who she is, not her name (2026-10-18: the
# chains read since name her so, and her links had stayed unknown)
_OF_PROPHET = re.compile(r"[،,]?\s*(?:(?:زوج|زوجه|مولي|مولاه|صاحب|خادم|ابنه|بنت|ابن عم|ربيب|ربيبه|حب|كاتب|موذن)\s+"
                         r"(?:النبي|رسول الله|نبي الله)|ام المومنين)(?!\w).*$")
# what the narrator does after his name: "عائشة أنها قالت", "ابن عمر حدثه", "أبا هريرة يحدث"
_SAYS = re.compile(r"(?:\s+(?:انه|انها|انهما|انهم|اخبر\w*|حدث\w*|يحدث\w*|يخبر\w*|قال|قالت|تقول|يقول|سمع|سمعه|سمعها|سمعته|يرفعه|رفعه|"
                   r"يزعم|زعم))+\s*$")
_CLARIFY = re.compile(r"[،,]?\s*-?\s*(?:يعني|هو)\s+([^-]+?)\s*-?\s*$")
_RELATIVE = {"ابيه": "father", "ابوه": "father", "جده": "grandfather", "امه": "mother", "عمه": "uncle"}
_RELATIVE_WORDS = {"ابيه", "ابوه", "جده"}
_KIN_FIRST_PERSON = {"عمي", "خالي", "اخي", "امي", "جدتي", "عمتي", "خالتي", "اختي", "مولاي", "ابوي", "عماي", "ابني"}
# a Taqrib entry without "من الثالثة" … that still says its man is a Companion (normalized spelling)
_COMPANION = re.compile(r"صحابي|له صحبه|لها صحبه|من الصحابه|خادم رسول الله|مولي رسول الله|مولي النبي|بدري|"
                        r"شهد بدرا|ام المومنين|زوج النبي|بنت رسول الله|بنت النبي|من كبار الصحابه")
_UNSURE = re.compile(r"مختلف في صحبته|يقال له صحبه|قيل له صحبه|لا تصح صحبته|ذكر في الصحابه|ارسل")
# the ways of identifying that are isnady's own inference (narrator_rules.RULES, group "guess")
_GUESS_RULES = frozenset(key for key, group, _sw, _p in narrator_rules.RULES if group == "guess")
# the Taqrib's "mubhamat", the men and the women left unnamed ("عطاء بن يسار عن بعض الصحابة … هو أبو هريرة", "حميد
# بن عبد الرحمن عن رجل صحب النبي"): an entry there is nobody's name — the names in it belong to the men around the
# unnamed one, so none of them is matched to him (NR-ID2). Their places in the Taqrib, men and women:
_MUBHAMAT = ((8503, 8524), (8787, 8826))

# Evidence 7: names the chains leave bare ("المهمل") that the scholars of the field read by the narrators around
# them (tamyiz al-muhmal): the narrator meant, the bare names, and the teachers or students that show him. Only
# neighbours that point to him alone are listed ("الأعمش عن إبراهيم" alone could be al-Nakha'i or al-Taymi;
# "إبراهيم عن علقمة" is al-Nakha'i). Road A (Taqrib keys) only.
_MUHMAL = [
    ("taqrib:270", ("إبراهيم",),                                       # Ibrahim b. Yazid al-Nakha'i
     ("الأسود", "الأسود بن يزيد", "علقمة", "علقمة بن قيس", "عبد الرحمن بن يزيد", "عبيدة", "عبيدة السلماني",
      "همام", "همام بن الحارث", "مسروق", "عابس بن ربيعة", "عبيد بن نضيلة", "أبي عبد الله الجدلي", "شريح",
      "سويد بن غفلة", "خالد بن سعد"), ()),
    ("taqrib:5065", ("أبي إسحاق", "أبو إسحاق"),                        # 'Amr b. 'Abd Allah, Abu Ishaq al-Sabi'i
     ("البراء", "البراء بن عازب", "الأسود", "الأسود بن يزيد", "أبي الأحوص", "الحارث", "الحارث الأعور",
      "عاصم بن ضمرة", "عمرو بن ميمون", "أبي عبيدة", "عبد الرحمن بن يزيد", "حارثة بن مضرب", "حارثة بن وهب",
      "عبد الرحمن بن الأسود", "هانئ بن هانئ", "هبيرة", "هبيرة بن يريم", "أبي حية", "زيد بن أرقم",
      "صلة بن زفر", "عبد الله بن يزيد", "شريح بن النعمان", "ناجية بن كعب"),
     ("إسرائيل", "يونس بن أبي إسحاق", "عمار بن رزيق")),
    ("taqrib:1227", ("الحسن",),                                         # al-Hasan al-Basri
     ("سمرة", "سمرة بن جندب", "أبي بكرة", "عمران بن حصين", "عبد الله بن مغفل", "عبد الرحمن بن سمرة",
      "عمرو بن تغلب", "معقل بن يسار", "الأحنف بن قيس", "عائذ بن عمرو", "الأسود بن سريع", "سعد بن هشام"),
     ("قتادة", "يونس بن عبيد", "يونس", "حميد", "حميد الطويل", "عوف", "أشعث", "المبارك", "المبارك بن فضالة",
      "علي بن زيد", "جرير بن حازم", "ابن عون", "هشام بن حسان", "منصور بن زاذان", "قرة", "الربيع بن صبيح",
      "أبو الأشهب", "زياد الأعلم", "خالد الحذاء", "سعيد بن أبي عروبة")),
    ("taqrib:4681", ("علقمة",),                                         # 'Alqama b. Qays al-Nakha'i
     ("عبد الله", "ابن مسعود", "عبد الله بن مسعود", "أبي مسعود", "أبي الدرداء"),
     ("إبراهيم", "إبراهيم النخعي", "عبد الرحمن بن يزيد", "الشعبي", "هني بن نويرة", "عبد الرحمن بن الأسود")),
    # NR-ID2: the two Sufyans, the two Hammads and the three Hishams, by the students and teachers the scholars of
    # the field name as showing each (a link is decided only when the neighbours point to one of them alone)
    ("taqrib:2451", ("سفيان",),                                         # Sufyan b. 'Uyayna
     (), ("الحميدي", "قتيبة", "قتيبة بن سعيد", "ابن أبي عمر", "محمد بن أبي عمر", "عمرو الناقد",
          "سعيد بن عبد الرحمن المخزومي", "محمد بن عبد الله بن يزيد", "عبد الله بن محمد الزهري")),
    ("taqrib:2445", ("سفيان",),                                         # Sufyan al-Thawri
     ("سلمة بن كهيل", "حبيب بن أبي ثابت", "أبي إسحاق", "أبو إسحاق"),
     ("محمد بن يوسف", "أبو نعيم", "قبيصة", "محمد بن كثير", "أبو أحمد", "أبو أحمد الزبيري", "عبيد الله الأشجعي",
      "الأشجعي", "مؤمل", "مؤمل بن إسماعيل", "خلاد بن يحيى", "أبو حذيفة", "الفريابي")),
    ("taqrib:1498", ("حماد",),                                          # Hammad b. Zayd
     ("أيوب", "عمرو بن دينار"),
     ("سليمان بن حرب", "عارم", "أبو النعمان", "أبو الربيع", "أبو الربيع الزهراني", "مسدد", "قتيبة",
      "قتيبة بن سعيد", "يحيى بن حبيب")),
    ("taqrib:1499", ("حماد",),                                          # Hammad b. Salama
     ("ثابت", "ثابت البناني", "حميد", "حميد الطويل", "سماك بن حرب", "علي بن زيد"),
     ("موسى بن إسماعيل", "يزيد بن هارون", "أبو سلمة", "بهز", "روح")),
    ("taqrib:7302", ("هشام",), ("أبيه", "عروة"), ()),                   # Hisham b. 'Urwa
    ("taqrib:7299", ("هشام",),                                          # Hisham al-Dastuwa'i
     ("قتادة", "يحيى بن أبي كثير", "يحيى"), ("معاذ بن هشام",)),
    ("taqrib:7289", ("هشام",), ("محمد", "ابن سيرين", "محمد بن سيرين", "الحسن"), ()),   # Hisham b. Hassan
    # 2026-10-26: "أبو معاوية" bare in the six books is Muhammad b. Khazim al-Darir — Hushaym b. Bashir shares the
    # kunya but the chains call him "هشيم"; his name had been given to 190 of al-Darir's links (al-A'mash's student).
    # Each by the teachers only he narrates from (students both share: Ahmad, Abu Kurayb, Sa'id b. Mansur …)
    ("taqrib:5841", ("أبو معاوية", "أبي معاوية"),
     ("الأعمش", "هشام بن عروة", "هشام", "عاصم الأحول", "عاصم", "إسماعيل بن أبي خالد", "عبيد الله بن عمر",
      "عبيد الله", "الشيباني", "أبي مالك الأشجعي", "ليث", "حجاج", "موسى الجهني", "يزيد بن زياد"), ()),
    ("taqrib:7312", ("أبو معاوية", "أبي معاوية"),
     ("حصين", "مغيرة", "المغيرة", "أبي بشر", "أبو بشر", "يونس بن عبيد", "خالد الحذاء", "منصور بن زاذان",
      "يعلى بن عطاء", "داود بن أبي هند", "سيار", "العوام", "إسماعيل بن سالم"), ()),
    # 0.7.7: the bare names left most often open, each by the neighbours that are his alone — read from the chains
    # (which teachers and students stand around the name) and from the books of tamyiz al-muhmal. A neighbour both
    # namesakes share is left out: the link stays open rather than be guessed.
    ("taqrib:5787", ("محمد بن جعفر",),                                  # Ghundar, Shu'ba's student
     ("شعبة", "سعيد بن أبي عروبة", "سعيد", "عوف", "عوف بن أبي جميلة", "معمر", "كهمس", "حسين المعلم"),
     ("محمد بن المثنى", "ابن المثنى", "محمد بن بشار", "ابن بشار", "بندار", "محمد بن الوليد", "بشر بن خالد",
      "أبو بكر بن أبي شيبة", "أحمد بن عبد الله بن الحكم", "عمرو بن علي", "أحمد بن حنبل", "أبو بكر بن نافع",
      "عبيد الله بن عمر القواريري")),
    ("taqrib:5784", ("محمد بن جعفر",),                                  # Muhammad b. Ja'far b. Abi Kathir
     ("زيد بن أسلم", "أبي حازم", "العلاء بن عبد الرحمن", "العلاء", "موسى بن عقبة", "محمد بن عمرو بن حلحلة",
      "شريك بن عبد الله بن أبي نمر", "عمرو بن أبي عمرو", "يزيد بن خصيفة"),
     ("سعيد بن أبي مريم", "ابن أبي مريم", "عبد العزيز بن عبد الله", "خالد بن مخلد", "إسماعيل بن أبي أويس")),
    ("taqrib:7557", ("يحيى بن سعيد", "يحيى"),                           # Yahya b. Sa'id al-Qattan
     ("شعبة", "سفيان", "ابن جريج", "هشام", "هشام بن عروة", "عبيد الله", "عبيد الله بن عمر", "إسماعيل",
      "إسماعيل بن أبي خالد", "التيمي", "سليمان التيمي", "حميد", "حميد الطويل", "ابن عجلان", "عوف",
      "ابن أبي عروبة", "سعيد بن أبي عروبة", "عبد الملك", "عبد الملك بن أبي سليمان", "ابن أبي ذئب",
      "عبيد الله بن الأخنس", "جعفر بن محمد", "ابن عون", "قرة"),
     ("محمد بن المثنى", "ابن المثنى", "محمد بن بشار", "ابن بشار", "بندار", "عمرو بن علي", "مسدد",
      "أحمد بن حنبل", "علي بن عبد الله", "عبيد الله بن سعيد", "محمد بن حاتم", "يعقوب بن إبراهيم",
      "يحيى بن حكيم", "زهير بن حرب", "عبيد الله بن عمر القواريري", "صدقة بن الفضل")),
    ("taqrib:7559", ("يحيى بن سعيد",),                                  # Yahya b. Sa'id al-Ansari, the qadi
     ("سعيد بن المسيب", "عمرة", "محمد بن يحيى بن حبان", "بشير بن يسار", "القاسم بن محمد", "سليمان بن يسار",
      "محمد بن إبراهيم", "محمد بن إبراهيم التيمي", "عمرو بن شعيب", "أبي بكر بن محمد بن عمرو بن حزم",
      "أبي بكر بن محمد", "أنس بن مالك", "أنس", "عدي بن ثابت", "عمر بن كثير بن أفلح", "عبد الله بن دينار",
      "أبي أمامة بن سهل", "عمر بن الحكم", "عباد بن تميم", "حميد بن نافع", "يوسف بن مسعود"),
     ("مالك", "سفيان", "سفيان بن عيينة", "عبد الوهاب", "عبد الوهاب الثقفي", "الليث", "الليث بن سعد",
      "يزيد بن هارون", "حماد بن زيد", "حماد", "سليمان بن بلال", "هشيم", "أبو معاوية", "أبو خالد الأحمر",
      "جرير", "يحيى بن سعيد القطان")),
    ("taqrib:7632", ("يحيى",),                                         # Yahya b. Abi Kathir
     ("أبي سلمة", "أبو سلمة", "عبد الله بن أبي قتادة", "أبي قلابة", "عكرمة", "عياض", "زيد بن سلام",
      "أبي سلام", "عمران بن حطان", "ضمضم", "هلال بن أبي ميمونة", "أبي جعفر", "أبي كثير"),
     ("شيبان", "حرب", "حرب بن شداد", "همام", "علي بن المبارك", "الأوزاعي", "هشام الدستوائي", "أبان", "معمر")),
    ("taqrib:416", ("إسماعيل",),                                         # Isma'il b. 'Ulayya
     ("أيوب", "يونس", "الجريري", "خالد الحذاء", "خالد", "ابن عون", "هشام الدستوائي", "عبد العزيز",
      "عبد العزيز بن صهيب", "روح بن القاسم", "ابن أبي نجيح"),
     ("مسدد", "عمرو بن زرارة", "مؤمل بن هشام", "يعقوب بن إبراهيم", "زهير بن حرب", "أحمد بن حنبل",
      "عمرو الناقد", "زياد بن أيوب")),
    ("taqrib:438", ("إسماعيل",),                                         # Isma'il b. Abi Khalid
     ("قيس", "قيس بن أبي حازم", "عامر", "الشعبي", "عبد الله بن أبي أوفى", "ابن أبي أوفى", "أبيه"),
     ("يحيى", "يحيى بن سعيد", "أبو أسامة", "وكيع", "محمد بن عبيد", "ابن نمير", "عبد الله بن نمير", "هشيم",
      "يعلى بن عبيد", "محمد بن بشر")),
    ("taqrib:431", ("إسماعيل",),                                         # Isma'il b. Ja'far
     ("العلاء", "العلاء بن عبد الرحمن", "عبد الله بن دينار", "ربيعة", "عمرو بن أبي عمرو",
      "شريك بن عبد الله بن أبي نمر", "محمد بن عمرو", "أبي سهيل"),
     ("يحيى بن يحيى", "سعيد بن سليمان", "قتيبة", "قتيبة بن سعيد")),
    ("taqrib:460", ("إسماعيل",),                                         # Isma'il b. Abi Uways, Malik's nephew
     ("مالك", "مالك بن أنس", "أخي", "سليمان بن بلال"), ()),
    ("taqrib:871", ("جابر",),                                            # Jabir b. 'Abd Allah al-Ansari
     (), ("أبي سفيان", "أبو سفيان", "عطاء", "عمرو", "عمرو بن دينار", "أبي الزبير", "أبو الزبير",
          "محمد بن المنكدر", "ابن المنكدر", "سالم بن أبي الجعد", "مجاهد", "سليمان اليشكري", "وهب بن كيسان")),
    ("taqrib:878", ("جابر",),                                            # Jabir b. Yazid al-Ju'fi
     ("عامر", "الشعبي", "عكرمة", "أبي الضحى", "القاسم بن عبد الرحمن", "أبي الطفيل"),
     ("شعبة", "إسرائيل", "شريك", "سفيان", "زهير", "معمر", "أبو عوانة", "حفص بن غياث")),
    ("taqrib:916", ("جرير",),                                            # Jarir b. 'Abd al-Hamid
     ("منصور", "الأعمش", "مغيرة", "المغيرة", "عمارة بن القعقاع", "سليمان التيمي", "مطرف", "هشام بن عروة",
      "عبد العزيز بن رفيع", "قابوس", "سهيل", "سهيل بن أبي صالح", "عبد الملك بن عمير", "الحسن بن عبيد الله",
      "ليث", "عطاء بن السائب", "حصين", "الأعمش"),
     ("إسحاق بن إبراهيم", "إسحاق بن إبراهيم الحنظلي", "إسحاق", "محمد بن قدامة", "قتيبة بن سعيد", "قتيبة",
      "عثمان", "عثمان بن أبي شيبة", "عثمان بن محمد", "زهير بن حرب", "أبو بكر بن أبي شيبة", "يحيى بن يحيى",
      "يوسف بن موسى", "محمد بن الصباح", "علي بن حجر", "عبد الرحمن بن هلال", "يحيى بن معين", "ابن حميد")),
    ("taqrib:915", ("جرير",),                                            # Jarir b. 'Abd Allah al-Bajali
     (), ("قيس", "قيس بن أبي حازم", "الشعبي", "أبي زرعة", "المنذر بن جرير", "زياد بن علاقة")),
    ("taqrib:4591", ("عطاء",),                                           # 'Ata' b. Abi Rabah
     ("صفوان بن يعلى", "عبيد بن عمير", "يعلى بن أمية", "عبد الله بن السائب", "حبيبة بنت ميسرة",
      "أبي صالح الزيات", "صفوان بن عبد الله"),
     ("ابن جريج", "عبد الملك", "عبد الملك بن أبي سليمان", "عمرو", "عمرو بن دينار", "حجاج", "الحجاج",
      "حجاج بن أرطاة", "ابن أبي ليلى", "سلمة بن كهيل", "ابن أبي نجيح", "الأوزاعي", "عبد الكريم",
      "ليث", "خصيف", "قيس بن سعد", "حبيب بن أبي ثابت", "طلحة بن عمرو", "أبو الزبير", "عسل")),
    ("taqrib:1135", ("حجاج",),                                           # Hajjaj b. Muhammad al-A'war
     ("ابن جريج", "ليث", "ليث بن سعد", "ابن أبي ذئب", "يونس بن أبي إسحاق"), ()),
    ("taqrib:1137", ("حجاج",),                                           # Hajjaj b. Minhal
     ("حماد", "حماد بن سلمة", "همام", "عبد الله بن عمر النميري", "جرير بن حازم", "أبو عوانة"), ()),
    ("taqrib:1119", ("حجاج",),                                           # Hajjaj b. Artat
     ("عطاء", "عمرو بن شعيب", "مكحول", "الحكم", "عون بن أبي جحيفة"),
     ("أبو معاوية", "أبو خالد الأحمر", "ابن نمير", "عبد الله بن نمير", "عباد بن العوام", "هشيم",
      "محمد بن فضيل", "يزيد بن هارون", "حفص بن غياث", "عبد الرحيم بن سليمان")),
    ("taqrib:2051", ("زهير",),                                           # Zuhayr b. Mu'awiya
     ("أبو الزبير", "أبي الزبير", "أبي إسحاق", "أبو إسحاق", "سماك", "سماك بن حرب", "منصور", "الأعمش", "حميد",
      "الأسود بن قيس", "سليمان التيمي", "مطرف", "عبد الله بن عيسى", "عاصم الأحول", "بيان", "أبي خالد"),
     ("أحمد بن يونس", "أحمد بن عبد الله بن يونس", "يحيى بن آدم", "أبو نعيم", "حسن", "حسن بن موسى",
      "الحسن بن موسى", "النفيلي", "عبد الله بن محمد النفيلي", "ابن نفيل", "عمرو بن خالد", "مالك بن إسماعيل",
      "هاشم", "هاشم بن القاسم", "الحسن بن أعين", "الأسود بن عامر", "أسود بن عامر", "أبو غسان", "يحيى بن يحيى")),
    ("taqrib:2451", ("سفيان",),                                          # Sufyan b. 'Uyayna, more students
     ("الزهري", "أيوب بن موسى"),
     ("علي بن عبد الله", "محمد بن منصور", "مسدد", "عبد الله بن محمد", "إسحاق بن إبراهيم")),
    ("taqrib:2445", ("سفيان",),                                          # al-Thawri, more students
     (), ("يحيى بن سعيد", "يحيى بن آدم", "عبد الله بن الوليد", "أبو داود الحفري")),
]


# NR-ID2: names the chains use that the Taqrib does not give as names of these men — "ابن شهاب" is al-Zuhri,
# "ابن نمير" 'Abd Allah b. Numayr or his son Muhammad. Added to their names; the other rules still choose between
# several (written in the chains' normalized spelling: tokens()).
_KNOWN_AS = {
    "بن شهاب": ("taqrib:6296",), "بن شهاب الزهري": ("taqrib:6296",), "بن اخي بن شهاب": ("taqrib:6049",),
    "بن مسعود": ("taqrib:3613",), "بن نمير": ("taqrib:3668", "taqrib:6053"),
    "بن ابو ليلي": ("taqrib:3993", "taqrib:6081"), "بن ابو نجيح": ("taqrib:3662",), "بن ابو نعم": ("taqrib:4028",),
    "بن بريده": ("taqrib:3227", "taqrib:2538"), "بن ابو مريم": ("taqrib:2286",),
    "بن ابو زايده": ("taqrib:7548", "taqrib:2022"), "بن مبارك": ("taqrib:3570",), "بن المبارك": ("taqrib:3570",),
    "بن بشار": ("taqrib:5754",), "بن المثني": ("taqrib:6264",),
    # 'Abd al-Malik b. Habib, known by his kunya — not the later Baghdadi of that name (Taqrib 8277, "متأخر")
    "ابو عمران الجوني": ("taqrib:4172",),
    # FS1: famous Companions whose entry does not begin with the name the chains give them — Abu Bakr's begins with
    # 'Abd Allah b. 'Uthman, Abu Umama's with Sudayy b. 'Ajlan
    "ابو بكر الصديق": ("taqrib:3467",), "ابو امامه الباهلي": ("taqrib:2923",),
    "ابو امامه صدي بن عجلان": ("taqrib:2923",), "ابو امامه صدي بن عجلان الباهلي": ("taqrib:2923",),
    # Zuhayr b. Harb, Muslim's teacher: the Taqrib's text spells his kunya "أبو خثيمة" (2026-10-24, Muslim 93); the
    # other Abu Khaythama is Zuhayr b. Mu'awiya, their generations tell them apart
    "ابو خيثمه": ("taqrib:2042", "taqrib:2051"), "ابو خيثمه زهير بن حرب": ("taqrib:2042",),
    "زهير ابو خيثمه": ("taqrib:2042", "taqrib:2051"),
    # 0.7.7: a laqab and a grandfather the chains call them by — "غندر" Muhammad b. Ja'far al-Hudhali (or the later
    # Ghundar of Baghdad, the generations decide), "أحمد بن يونس" Ahmad b. 'Abd Allah b. Yunus al-Yarbu'i
    "غندر": ("taqrib:5787", "taqrib:5862"), "احمد بن يونس": ("taqrib:63",),
}
# NR-ID2, the famous one: a bare name the scholars read as the famous narrator of that name unless something says
# otherwise ("أنس" is Anas b. Malik al-Ansari, "مالك" Malik b. Anas, "ابن عمر" 'Abd Allah b. 'Umar). Applied last,
# only when every other evidence left him among the candidates (the book's mark, the generations in order, the
# teacher and student); confidence 0.5. Names whose bare form is shared by two famous men (Sufyan: al-Thawri and Ibn
# 'Uyayna; Hammad; Hisham; Humayd; Salim; Jabir; Hammam; Jarir; 'Ata') are NOT here: their neighbours decide.
_FAMOUS = {
    "ابو هريره": "taqrib:8426", "انس": "taqrib:565", "عايشه": "taqrib:8633", "بن عمر": "taqrib:3490",
    "بن عباس": "taqrib:3409", "بن مسعود": "taqrib:3613", "بن الزبير": "taqrib:3319",
    "الزهري": "taqrib:6296", "بن شهاب": "taqrib:6296", "شعبه": "taqrib:2790", "قتاده": "taqrib:5518",
    "مالك": "taqrib:6425", "معمر": "taqrib:6809", "ايوب": "taqrib:605", "الليث": "taqrib:5684",
    "منصور": "taqrib:6908", "وكيع": "taqrib:7414", "عروه": "taqrib:4561", "ثابت": "taqrib:810",
    "نافع": "taqrib:7086", "اسراييل": "taqrib:401", "عبد الرزاق": "taqrib:4064", "الاوزاعي": "taqrib:3967",
    "بن جريج": "taqrib:4193", "بن وهب": "taqrib:3694", "انس بن مالك": "taqrib:565",
    # FS1: the Mother of the Believers (Asma' bt. Yazid is called Umm Salama too, but the chains name her Asma'),
    # and Abu Umama al-Bahili (Abu Umama b. Sahl is named with his father)
    "ام سلمه": "taqrib:8694", "ابو امامه": "taqrib:2923",
    # 2026-10-26: the kunyas by which the six books call these men alone ("أبو عوانة" al-Waddah al-Yashkuri, "أبو
    # نعيم" al-Fadl b. Dukayn, "أبو أسامة" Hammad b. Usama, "أبو الزناد" 'Abd Allah b. Dhakwan, "أبو عاصم" al-Dahhak
    # b. Makhlad al-Nabil, "أبو قلابة" 'Abd Allah b. Zayd al-Jarmi, "أبو معاوية" Muhammad b. Khazim al-Darir) — each
    # had hundreds of links left unidentified among the namesakes of that kunya
    "ابو عوانه": "taqrib:7407", "ابو نعيم": "taqrib:5401", "ابو اسامه": "taqrib:1487", "ابو الزناد": "taqrib:3302",
    "ابو عاصم": "taqrib:2977", "ابو قلابه": "taqrib:3333", "ابو معاويه": "taqrib:5841",
}
# Road B (al-Najashi's keys), the same three helps, from the Imami scholars' own tamyiz (2026-10-18): the nisbas and
# kunyas the chains of al-Kafi use alone ("السكوني" Isma'il b. Abi Ziyad, "النوفلي" al-Husayn b. Yazid, "أبو بصير"
# al-Asadi or al-Muradi, "الحلبي" 'Ubayd Allah or Muhammad), al-Kulayni's own teachers named short ("علي بن إبراهيم"
# b. Hashim al-Qummi, "محمد بن يحيى" al-'Attar), and the bare names their neighbours tell apart.
_KNOWN_AS_SHIA = {
    "السكوني": ("najashi:47",), "النوفلي": ("najashi:77",), "بن فضال": ("najashi:72", "najashi:676"),
    "ابو بصير": ("najashi:1187", "najashi:876"), "الحلبي": ("najashi:612", "najashi:885"),
}
_FAMOUS_SHIA = {
    "علي بن ابراهيم": "najashi:680", "محمد بن يحيي": "najashi:946", "صفوان": "najashi:524",
    "بن مسكان": "najashi:559", "السكوني": "najashi:47", "النوفلي": "najashi:77",
}
_MUHMAL_SHIA = [
    ("najashi:198", ("أحمد بن محمد",),                                  # Ahmad b. Muhammad b. 'Isa al-Ash'ari
     ("الحسين بن سعيد", "ابن محبوب", "الحسن بن محبوب", "ابن فضال", "علي بن الحكم"),
     ("محمد بن يحيى", "عدة من أصحابنا", "سعد بن عبد الله")),
    ("najashi:896", ("محمد بن عيسى",), ("يونس", "يونس بن عبد الرحمن"),   # Muhammad b. 'Isa b. 'Ubayd al-Yaqtini
     ("علي بن إبراهيم",)),
    ("najashi:1208", ("يونس",), (), ("محمد بن عيسى", "إسماعيل بن مرار")),   # Yunus b. 'Abd al-Rahman
    ("najashi:371", ("حماد",), ("الحلبي",), ()),                          # Hammad b. 'Uthman
    ("najashi:370", ("حماد",), ("حريز",), ()),                            # Hammad b. 'Isa
    ("najashi:612", ("الحلبي",), (), ("حماد", "حماد بن عثمان")),          # 'Ubayd Allah b. 'Ali al-Halabi
    ("najashi:1187", ("أبو بصير", "أبي بصير"), (), ("علي بن أبي حمزة",)),  # Abu Basir Yahya b. al-Qasim al-Asadi
    ("najashi:72", ("ابن فضال",), ("ابن بكير",), ("أحمد بن محمد",)),       # al-Hasan b. 'Ali b. Faddal
]

# the Shia rijal works after al-Najashi, in the order a name is looked up in them (Index.tier; al-Najashi is 0).
# 0.8.1: al-Kashshi last — a man of his headings is looked up only when al-Najashi and al-Tusi do not have the name,
# and only when the heading gives him a father ("زرارة بن أعين"): a bare heading ("عمار", "حذيفة", "أبى المقدام")
# says whom that section is about, never who a bare name of a chain is (it stays his, in the book and on his page)
_SHIA_TIERS = {"tusi_fihrist": 1, "tusi_rijal": 2, "kashshi": 3}

# books whose chains begin with the compiler himself, as the book is transmitted ("مالك عن نافع" in Yahya's Muwatta)
_AUTHORS = {"malik": "taqrib:6425"}


def tokens(name: str) -> list[str]:
    # (a comma some editions put inside a name — "ابن، جريج", "زهير، بن حرب" — is no part of it)
    words = normalize(name).replace("،", " ").replace(",", " ").replace("ابن ", "بن ").split()
    return [re.sub(r"^(ابا|ابي)$", "ابو", w) for w in words]


# 0.7.6: Ibn Hajar writes how a name is spelt inside it ("سماك بكسر أوله وتخفيف الميم بن حرب", "البراد بموحدة وراء
# ثقيلة", "مصغرا"): 1,952 names of the Taqrib, and with those words between the ism and "بن" the chains' "سماك بن حرب"
# was nobody's name. They are left out of the names looked up here (the entry keeps them). The spelling's words: the
# letters, with or without the article, after "و" or "ب" or "بال"; their marks and places; and what opens it.
_LETTERS = ("همزه", "الف", "باء", "موحده", "موحدتين", "تاء", "مثناه", "مثناتين", "فوقانيه", "فوقانيتين", "ثاء", "مثلثه",
            "جيم", "حاء", "مهمله", "مهملتين", "خاء", "معجمه", "معجمتين", "دال", "ذال", "راء", "زاي", "سين", "شين", "صاد",
            "ضاد", "طاء", "ظاء", "عين", "غين", "فاء", "قاف", "كاف", "لام", "ميم", "نون", "نونين", "هاء", "واو", "ياء",
            "تحتانيه", "تحتانيتين", "مد", "همز", "قصر")
_MARKS = ("فتح", "ضم", "كسر", "سكون", "تخفيف", "تشديد", "تصغير")
_SPELLING_START = frozenset([f"ب{w}" for w in _LETTERS + _MARKS] + [f"بال{w}" for w in _LETTERS + _MARKS]
                            + ["مصغر", "مصغرا", "مثقلا", "مخففا", "بغير"])
_SPELLING = _SPELLING_START | frozenset(
    [w for x in _LETTERS + _MARKS for w in (x, "ال" + x, "و" + x, "وال" + x)]
    + ["اوله", "ثانيه", "ثالثه", "رابعه", "اخره", "واخره", "بعدها", "بعده", "قبلها", "قبله", "ثم", "بينهما",
       "ساكنه", "مفتوحه", "مضمومه", "مكسوره", "مشدده", "مخففه", "ثقيله", "خفيفه", "الساكنه", "المفتوحه",
       "المضمومه", "المكسوره", "المشدده", "المخففه", "الثقيله", "الخفيفه", "الاولي", "الثانيه", "مفتوحتين",
       "مضمومتين", "مكسورتين", "ساكنتين", "ممدود", "مقصور", "مصغر", "مصغرا", "مثقلا", "مخففا", "اضافه"])


def without_spelling(toks: list[str]) -> list[str]:
    """A rijal entry's name without the words that tell how it is spelt ("سماك بكسر اوله وتخفيف الميم بن حرب" is
    "سماك بن حرب"): from a word that opens such words, every word of them that follows."""
    out, inside = [], False
    for w in toks:
        if w in _SPELLING_START:
            inside = True
            continue
        if inside and w in _SPELLING:
            continue
        inside = False
        out.append(w)
    return out


def _is_subsequence(short: list[str], long: list[str]) -> bool:
    it = iter(long)
    return all(any(w == x for x in it) for w in short)


class Index:
    """Every person's names as tokens, with tabaqa and book marks, for fast lookup."""

    def __init__(self, conn: sqlite3.Connection, tradition: str = "sunni", guess: bool = False,
                 rules: dict | None = None) -> None:
        self.tradition = tradition
        # 0.8.0: every way of identifying, each with its parameters (core/narrator_rules.py; Tools → Narrator
        # Identification), and how many links each decided
        self.rules = rules or narrator_rules.defaults()
        self.counts: dict[str, int] = defaultdict(int)
        # 0.7.8: isnady's own inference (Tools → Narrator guesses) — the bare names by isnady's lists of who narrates
        # from whom (_MUHMAL), the names it knows them by (_KNOWN_AS), a name looked up inside the entries
        # (_elsewhere), the famous one of a name (_FAMOUS) — only when asked for; the links it decides are marked
        self.guess = guess
        self.guessed_keys: set[tuple] = set()      # names whose candidates came from _elsewhere
        self.tiered: set[tuple] = set()            # names left one narrator by the order of the Shia rijal works
        self.known_as_added: dict[str, set[int]] = {}   # names isnady's list gives a narrator the rijal work does not
        self.tabaqa, self.marks, self.full = {}, defaultdict(set), {}
        self.muhmal: dict[tuple, list[tuple[int, set, set]]] = defaultdict(list)
        self.names: dict[str, list[tuple[int, list[str], bool]]] = defaultdict(list)   # first token -> entries
        self.exact: dict[str, set[int]] = defaultdict(set)
        self._found: dict[tuple, frozenset] = {}         # a name written in a chain → its candidates (asked again and
        #                                                  again: the same narrators carry thousands of chains)
        # only narrators of the chains' own tradition (SH1, the two roads): a Sunni book's chains are read in the
        # Sunni rijal works, a Shia book's in the Shia ones — a narrator of the other tradition with the same name
        # is another source's judgment, never a candidate for these links
        unnamed: set[int] = set()
        kashshi: set[int] = set()                   # al-Kashshi's men (0.8.1): never by their father alone
        self.death: dict[int, int] = {}
        # the Shia rijal works one above the other (0.7.6): a name is looked up in al-Najashi first, then in al-Tusi's
        # Fihrist, then in his Rijal — a man found in an earlier book is that book's entry, and the later books only
        # add the men it does not have (al-Hasan b. Mahbub, al-Husayn b. Sa'id …). The same man written the same way
        # in several parts of al-Tusi's Rijal (a companion of two Imams) is one man: his first entry.
        self.tier: dict[int, int] = {}
        repeated: set[int] = set()
        seen_in: dict[tuple, int] = {}
        for pid, tabaqa, name, key, died in conn.execute(
                "SELECT id, tabaqa, name_ar, key, death_year_ah FROM persons WHERE COALESCE(tradition, 'sunni') = ? "
                "ORDER BY id", (tradition,)):
            prefix = (key or "").split(":", 1)[0]
            self.tier[pid] = _SHIA_TIERS.get(prefix, 0)
            if prefix == "kashshi":
                kashshi.add(pid)
                if "بن" not in tokens(name or "")[1:]:
                    unnamed.add(pid)                # a heading without his own name and his father's: no chain's
                    #                                 name is his ("عمار", "ابن فضال": above)
            if prefix in _SHIA_TIERS:
                same = (prefix, tuple(tokens(name or "")))
                if same in seen_in:
                    repeated.add(pid)
                else:
                    seen_in[same] = pid
            if died:
                self.death[pid] = died
            if tabaqa is None and tradition == "sunni" and name:
                plain = normalize(name)
                if _COMPANION.search(plain) and not _UNSURE.search(plain):
                    tabaqa = 1                      # a Companion in other words (Anas b. Malik, Ubayy b. Ka'b)
            self.tabaqa[pid] = tabaqa
            self.full[pid] = without_spelling(tokens(name))
            if key and key.startswith("taqrib:") and key[7:].isdigit() and any(
                    lo <= int(key[7:]) <= hi for lo, hi in _MUBHAMAT):
                unnamed.add(pid)
        keys = dict(conn.execute("SELECT key, id FROM persons WHERE COALESCE(tradition, 'sunni') = ?", (tradition,)))
        if self.on("muhmal"):
            for key, names, teachers, students in (_MUHMAL if tradition == "sunni" else _MUHMAL_SHIA):
                if key in keys:
                    for name in names:
                        self.muhmal[tuple(tokens(name))].append(
                            (keys[key], {tuple(tokens(x)) for x in teachers}, {tuple(tokens(x)) for x in students}))
        for pid, mark in conn.execute("SELECT person_id, mark FROM person_marks"):
            self.marks[pid].add(mark)
        self.hidden = unnamed | repeated              # never a candidate (_elsewhere reads self.full)
        for pid, name, kind in conn.execute("SELECT n.person_id, n.name, n.kind FROM person_names n JOIN persons p ON p.id = n.person_id "
                                            "WHERE COALESCE(p.tradition, 'sunni') = ?", (tradition,)):
            if pid in unnamed or pid in repeated:
                continue                            # an unnamed man: no name in the chains is his; a repeated entry
            toks = without_spelling(tokens(name))
            if kind != "full" and "عن" in toks[1:]:
                continue                            # "أنس بن مالك عن أمه": how a chain reaches her, not her name
            if toks:
                self.names[toks[0]].append((pid, toks, kind != "full"))
                self.exact[" ".join(toks)].add(pid)
                if tradition == "shia" and kind == "full" and "بن" in toks[1:] and pid not in kashshi:
                    # the Shia chains call many by their father alone: "ابن أبي عمير" is Muhammad b. Abi 'Umayr
                    i = toks.index("بن", 1)
                    self.names["بن"].append((pid, toks[i:], True))
        self.famous: dict[str, int] = {}
        self.authors: dict[str, int] = {}
        sunni = tradition == "sunni"
        for written, owners in ((_KNOWN_AS if sunni else _KNOWN_AS_SHIA).items() if self.on("known_as") else ()):
            for key in owners:
                if key in keys and keys[key] not in self.exact[written]:
                    self.exact[written].add(keys[key])
                    self.known_as_added.setdefault(written, set()).add(keys[key])
        self.famous = {written: keys[key] for written, key in (_FAMOUS if sunni else _FAMOUS_SHIA).items()
                       if key in keys} if self.on("famous") else {}
        self.authors = {book: keys[key] for book, key in _AUTHORS.items() if key in keys} if sunni else {}

    def on(self, key: str) -> bool:
        """Whether this way of identifying is used: turned on, and — a guess — only with Narrator Guesses."""
        return self.rules[key]["on"] and (self.guess or key not in _GUESS_RULES)

    def p(self, key: str, name: str):
        """A parameter of a way (core/narrator_rules.py)."""
        return self.rules[key][name]

    def candidates(self, toks: list[str]) -> set[int]:
        """Persons whose name can be the one written in the chain.

        Written exactly as one of the person's names: those persons. Otherwise the ism and the father
        must match without a gap ("محمد بن عوف" is Muhammad whose FATHER is 'Awf, not whose fourth
        ancestor is), and the remaining words (grandfather, nisba) must follow in order.
        """
        if not toks:
            return frozenset()
        key = tuple(toks)
        hit = self._found.get(key)
        if hit is not None:
            return hit
        hit = self._found[key] = frozenset(self._candidates(toks))
        return hit

    def _candidates(self, toks: list[str]) -> set[int]:
        # names written exactly AND names that fit the rule, together: a shortcut to the exact ones alone
        # dropped Abu Dharr al-Ghifari (entry "أبو ذر الغفاري ...") in favour of 'Umar b. Dharr, kunya Abu Dharr
        found = set(self.exact.get(" ".join(toks), ()))
        for variant in _article_variants(toks):             # "الأشعث" in a chain is "أشعث" in the Taqrib
            found |= self._rule_matches(variant)
        if not found and any(len(w) > 3 and w.endswith("ا") for w in toks):
            # "سمعت أنسا", "سمعت جابرا": the name after a verb, with the alif of the accusative (0.7.6)
            bare = [w[:-1] if len(w) > 3 and w.endswith("ا") else w for w in toks]
            found = set(self.exact.get(" ".join(bare), ()))
            for variant in _article_variants(bare):
                found |= self._rule_matches(variant)
        if not found and "بن" not in toks and 1 <= len(toks) <= 4 and self.on("elsewhere"):
            found = self._elsewhere(toks)
            if found:
                self.guessed_keys.add(tuple(toks))
        if len(found) > 1 and self.on("shia_order"):
            first = min(self.tier.get(p, 0) for p in found)
            found = {p for p in found if self.tier.get(p, 0) == first}     # the earliest rijal work that has him
            if len(found) == 1:
                self.tiered.add(tuple(toks))
        return found

    def _elsewhere(self, toks: list[str]) -> set[int]:
        """0.7.6: a name the chains give without "بن" that begins no entry — a kunya, a nisba, an ism with his nisba
        ("أبي الصباح الكناني", "الوشاء", "عمرو الناقد", "خالد الحذاء") — found inside the entries' names: the kunya
        as written, then the other words in order ("إبراهيم بن نعيم العبدي أبو الصباح الكناني"); a lone nisba as a
        word of the name; an ism as its first word and the nisba after it. Only when nothing else was found."""
        if toks[0] in ("ابو", "ام"):
            if len(toks) < 2:
                return set()
            lead, rest = toks[:2], toks[2:]
        elif len(toks) == 1:
            if not (toks[0].startswith("ال") and len(toks[0]) > 4):
                return set()
            lead, rest = [], toks
        else:
            lead, rest = None, toks[1:]
        found = set()
        for pid, name in self.full.items():
            if pid in self.hidden:
                continue
            if lead is None:
                if name[:1] == toks[:1] and _is_subsequence(rest, name[1:]):
                    found.add(pid)
            elif lead:
                for i in range(len(name) - 1):
                    if name[i] == lead[0] and name[i + 1] == lead[1] and _is_subsequence(rest, name[i + 2:]):
                        found.add(pid)
                        break
            elif _is_subsequence(rest, name[1:]):
                found.add(pid)
        return found

    def _rule_matches(self, toks: list[str]) -> set[int]:
        found = set(self.exact.get(" ".join(toks), ()))
        head = toks
        if "بن" in toks:
            i = toks.index("بن")
            head = toks[: i + 2]                       # ism (may be two words) + بن + father
        for pid, name, _alias in self.names.get(toks[0], []):
            if name[: len(head)] == head and _is_subsequence(toks[len(head):], name[len(head):]):
                found.add(pid)
        return found


def _article_variants(toks: list[str]) -> list[list[str]]:
    """The name as written; with the article on its first word added or removed; and with a nisba
    written first moved to the end ("الحميدي عبد الله بن الزبير" is "عبد الله بن الزبير ... الحميدي")."""
    out = [toks]
    if len(toks) > 3 and toks[0].startswith("ال") and "بن" in toks[1:]:
        out.append(toks[1:] + [toks[0]])
    if len(toks) > 4 and toks[0] in ("ابو", "ام") and "بن" in toks[2:]:
        out.append(toks[2:] + toks[:2])                  # "أبو اليمان الحكم بن نافع" is "الحكم بن نافع ... أبو اليمان"
    first = toks[0]
    if first.startswith("ال") and len(first) > 4:
        out.append([first[2:]] + toks[1:])
    elif not first.startswith("ال") and first not in ("ابو", "ام", "بن", "عبد") and len(first) > 2:
        out.append(["ال" + first] + toks[1:])
    return out


def name_tokens(raw_name: str, previous: list[str] | None, after_father: bool = False) -> tuple[list[str], str]:
    """Tokens to look up for one link, and how they were formed. after_father: the link before was "عن أبيه" read as
    the father of the one before it — then "عن جده" is that narrator's grandfather, the father's father."""
    text = _HONORIFIC.sub("", _OF_PROPHET.sub("", normalize(raw_name))).strip(" ،,-")
    text = _SAYS.sub("", text).strip(" ،,-")
    clarification = _CLARIFY.search(text)
    base = text[: clarification.start()].strip(" ،,-") if clarification else text
    # "حدثني أبي" / "حدثنا أبي": my father — tokens() reads a lone "أبي" as the kunya "Abu" (698 candidates; Muslim 93's
    # second road gave the father of 'Ubayd Allah b. Mu'adh to al-Mu'tamir, 2026-10-25)
    toks = ["ابيه"] if base in ("ابي", "ابوي") else (["جده"] if base == "جدي" else tokens(base))
    how = "name"
    if clarification:
        extra = tokens(clarification.group(1))
        toks = toks + extra if extra[:1] == ["بن"] else (extra if len(extra) >= 2 else toks + extra)
        how = "name + clarification"
    if toks == ["ابي"]:
        toks = ["ابيه"]                               # "حدثنا عبد الله، حدثني أبي": the father of the one before
    elif toks == ["جدي"]:
        toks = ["جده"]
    elif len(toks) == 1 and toks[0] in _KIN_FIRST_PERSON:
        return [], "relative that cannot be read"     # "حدثني عمي" is not al-'Ammi (2026-10-18: it had become 'Uqba b. Mukram)
    if toks and toks[0] in _RELATIVE and len(toks) >= 3:
        # "عن جده عبد الله بن الزبير", "عن أمه فاطمة بنت حسين": the chain names him — read the name, not the nasab
        # (2026-10-18: "جده" had been taken from the nasab before and given al-Zubayr himself)
        return toks[1:], "relative named in the chain"
    if toks == ["جده"] and after_father:
        toks = ["ابيه"]                               # "عن أبيه، عن جده": the father's father
    if toks and toks[0] in _RELATIVE and previous:
        relation = _RELATIVE[toks[0]]
        if relation == "father" and "بن" in previous:
            i = previous.index("بن")
            toks, how = previous[i + 1:], "father of the previous narrator"
            if len(toks) == 1:
                # "أحمد بن محمد عن أبيه": a father with his ism alone ("محمد") is any Muhammad — the neighbours would
                # pick a teacher, not the father; read later from the son's full name (by_relatives)
                return [], "relative that cannot be read"
            if toks[:1] == ["ابو"]:
                # "أحمد بن أبي عبد الله": the father named by his kunya alone — any Abu 'Abd Allah would do (al-Barqi's
                # father is Muhammad b. Khalid, not Ibn Batta); read later from the son's full name (by_relatives)
                return [], "relative that cannot be read"
        elif relation == "grandfather" and previous.count("بن") >= 2:
            i = previous.index("بن")
            j = previous.index("بن", i + 1)
            toks, how = previous[j + 1:], "grandfather of the previous narrator"
        else:
            return [], "relative that cannot be read"
    return toks, how


def _is_prophet(raw: str) -> bool:
    """A link that names the Prophet ﷺ ("أبا القاسم ﷺ", "الصادق المصدوق", "خليلي"): a chain read before 2026-10-18 could
    hold one, and Abu al-Qasim had been taken for Muhammad b. Abi Bakr al-Siddiq."""
    from isnady.core import isnad as core_isnad

    name = normalize(raw or "").strip(" ،,")
    return bool(core_isnad._PROPHET_NAME_RE.fullmatch(name) or core_isnad._PROPHET_RE.fullmatch(name))


def match_chain(index: Index, links: list[dict], collection: str, reaches_prophet: bool,
                left: list | None = None, names: list | None = None) -> list[tuple]:
    """For each link: (person_id or None, confidence or None, number of candidates). left, when given, receives
    the candidates left for each link (for the teacher-and-student evidence, `by_neighbours`)."""
    from isnady.core import traditions

    allowed_marks = COLLECTION_MARKS.get(collection) if index.on("marks") else None
    cands: list[set[int]] = []
    written: list[list[str]] = []
    by: list[str | None] = []                       # the way that left each link one narrator (index.counts)
    previous: list[str] | None = None
    after_father = False
    for link in links:
        if index.tradition == "shia" and traditions.link_kind(link["raw_name"]) != "person":
            cands.append(set())                    # a group, "عنه", "عن رجل": no one to look up
            written.append([])
            by.append(None)
            previous = None
            after_father = False
            continue
        if index.tradition != "shia" and _is_prophet(link["raw_name"]):
            cands.append(set())                    # the Prophet ﷺ by his kunya or an epithet is no narrator
            written.append([])
            by.append(None)
            previous = None
            after_father = False
            continue
        toks, _how = name_tokens(link["raw_name"], previous, after_father)
        after_father = _how == "father of the previous narrator"
        if link["position"] == 1 and (index.tradition == "shia" or collection in traditions.COMPILER_TEACHERS):
            fuller = traditions.teacher_name(collection, link["raw_name"])
            if fuller:
                toks = tokens(fuller)                  # the compiler's own teacher, as the rijal works name him
        found = index.candidates(toks)
        how = ("shia_order" if tuple(toks) in index.tiered else "name") if len(found) == 1 else None
        if allowed_marks and found:
            in_book = {p for p in found if index.marks[p] & allowed_marks}
            if len(in_book) == 1 and len(found) > 1:
                how = "marks"
            found = in_book                        # a narrator of this book must carry its mark
        cands.append(found)
        written.append(toks)
        by.append(how)
        previous = index.full[next(iter(found))] if len(found) == 1 else toks

    first_counts = [len(c) for c in cands]
    n = len(cands)
    guessed = [False] * n                           # decided by isnady's own inference (Index.guess)
    author = index.authors.get(collection) if index.on("teacher") else None
    lowest_teacher = index.p("teacher", "min_tabaqa")

    def narrowed(i, keep, way):
        """cands[i] made keep by a way: the way noted when it leaves one narrator of several."""
        if len(keep) == 1 and len(cands[i]) > 1:
            by[i] = way
        cands[i] = keep

    if n and author is not None and author in cands[0]:
        narrowed(0, {author}, "teacher")            # the Muwatta's chains begin with Malik himself (NR-ID2)
    elif n and cands[0] and not (n == 1 and reaches_prophet) and index.on("teacher"):
        # (one link reaching the Prophet — "عن أبي هريرة" in Mishkat, Riyad al-Salihin, Bulugh al-Maram — is the
        # Companion, not the compiler's teacher: those books give no chains, only the Companion)
        teachers = {p for p in cands[0] if index.tabaqa.get(p) is None or index.tabaqa[p] >= lowest_teacher}
        if teachers:
            narrowed(0, teachers, "teacher")
    if reaches_prophet and n and cands[-1] and index.on("companion"):
        companions = {p for p in cands[-1] if index.tabaqa.get(p) in (1, None)}
        if companions:
            narrowed(n - 1, companions, "companion")

    t = index.tabaqa.get

    def lowest(group):
        """The smallest tabaqa in the group, or None when one of them has none."""
        values = [t(q) for q in group]
        return None if None in values else min(values)

    def highest(group):
        values = [t(q) for q in group]
        return None if None in values else max(values)

    changed = index.on("order")
    while changed:                                  # the tabaqa never grows towards the Prophet
        changed = False
        for i in range(n):
            keep = set(cands[i])
            later = next((cands[j] for j in range(i + 1, n) if cands[j]), None)
            earlier = next((cands[j] for j in range(i - 1, -1, -1) if cands[j]), None)
            # "some later narrator's tabaqa ≤ p's" is "the smallest later tabaqa ≤ p's" (and ≥ for the earlier
            # ones): the same test without comparing every pair (82 million comparisons on the full data)
            low = lowest(later) if later else None
            if low is not None:
                keep = {p for p in keep if t(p) is None or low <= t(p)}
            high = highest(earlier) if earlier else None
            if high is not None:
                keep = {p for p in keep if t(p) is None or high >= t(p)}
            if keep and keep != cands[i]:
                narrowed(i, keep, "order")
                changed = True

    # evidence 6: "نافع عن ابن عمر" — of the Nafi's, the one whose entry calls him "مولى ابن عمر"
    for i in range(n - 1 if index.on("mawla") else 0):
        if len(cands[i]) > 1 and written[i + 1]:
            after = written[i + 1]
            forms = {" ".join(after)}
            if "بن" in after[1:]:
                forms.add(" ".join(after[after.index("بن", 1):]))      # "عبد الله بن عمر" → "بن عمر"
            marks = [" مولي " + f + " " for f in forms] + [" مولي " + f for f in forms]
            hits = {p for p in cands[i]
                    if any(m in " " + " ".join(index.full.get(p, [])) + " " for m in marks)}
            if len(hits) == 1:
                narrowed(i, hits, "mawla")
                first_counts[i] = max(first_counts[i], 2)      # not the name alone: confidence 0.8
    # evidence 7: a bare name read by its neighbours (_MUHMAL)
    for i in range(n):
        if len(cands[i]) > 1 and tuple(written[i]) in index.muhmal:
            after = tuple(written[i + 1] or tokens(_HONORIFIC.sub("", normalize(links[i + 1]["raw_name"]))))\
                if i + 1 < n else ()                  # "هشام عن أبيه": the word itself when the father is not read
            before = tuple(written[i - 1]) if i > 0 else ()
            # a student may be written with more of his name ("الحميدي عبد الله بن الزبير"): his first words count
            hits = {pid for pid, teachers, students in index.muhmal[tuple(written[i])]
                    if pid in cands[i] and (after in teachers or any(before[:len(x)] == x for x in students))}
            if len(hits) == 1:                      # the neighbours point to one alone; two: left open
                narrowed(i, hits, "muhmal")
                first_counts[i] = max(first_counts[i], 2)
                guessed[i] = True                   # isnady's list, not the rijal work's words
    if left is not None:
        left.extend(cands)
    if names is not None:
        for link, w in zip(links, written):
            bare_name = _HONORIFIC.sub("", normalize(link["raw_name"])).strip(" ،,-")
            plain = ["ابيه"] if bare_name in ("ابي", "ابوي") else tokens(bare_name)
            # a relative ("عن أبيه") is kept as written, for by_relatives to read once the son is known
            names.append(plain[0] if plain and plain[0] in _RELATIVE else " ".join(w))
    out = []
    for i, c in enumerate(cands):
        if len(c) == 1:
            who = next(iter(c))
            confidence = 1.0 if first_counts[i] == 1 else 0.8
            way = by[i] or "name"
            if tuple(written[i]) in index.guessed_keys:
                way = "elsewhere"
            elif who in index.known_as_added.get(" ".join(written[i]), ()):
                way = "known_as"
            if guessed[i] or way in ("elsewhere", "known_as"):
                confidence = index.p("confidence", "guess")
            index.counts[way] += 1
            out.append((who, confidence, first_counts[i]))
        else:
            out.append((None, None, len(c)))
    return out


def by_neighbours(chains: list[tuple[list, list]], rules: dict | None = None) -> int:
    """Evidence 5: [(results, candidates)] per chain, results changed in place where the narrators around a link
    decide between its candidates. Returns how many links were identified this way."""
    rules = rules or narrator_rules.defaults()
    trust, edge_confidence = rules["confidence"]["trust"], rules["confidence"]["neighbours"]
    least, lead = rules["neighbours"]["min_chains"], rules["neighbours"]["lead"]
    found = 0
    for _ in range(rules["neighbours"]["rounds"]):
        edges: dict[tuple[int, int], int] = defaultdict(int)       # (student, teacher) → how many chains show it
        for results, _c, *_rest in chains:
            for i in range(len(results) - 1):
                a, b = results[i][0], results[i + 1][0]
                if a is not None and b is not None and results[i][1] and results[i][1] >= trust \
                        and results[i + 1][1] and results[i + 1][1] >= trust:
                    edges[(a, b)] += 1
        if not edges:
            break
        changed = 0
        for results, cands, *_rest in chains:
            for i, (pid, _conf, count) in enumerate(results):
                if pid is not None or len(cands[i]) < 2:
                    continue
                student = results[i - 1][0] if i > 0 else None
                teacher = results[i + 1][0] if i + 1 < len(results) else None
                last = i + 1 == len(results)        # the last link: the Prophet ﷺ or the end of the chain above him
                if student is None or (teacher is None and not last):
                    continue                        # one side alone favours the one named in full elsewhere
                rows = []
                for p in cands[i]:
                    below = edges.get((student, p), 0) if student else 0
                    above = edges.get((p, teacher), 0) if teacher else 0
                    # he must be seen with both: a narrator often named in full is not the one a bare name
                    # means just because they share a student ("الأعمش عن إبراهيم" is not al-Taymi)
                    rows.append((below if last else min(below, above), p))
                rows.sort()
                best, who = rows[-1]
                second = rows[-2][0]
                floor = least + 1 if last else least
                if best >= floor and best >= lead * second and best > second:
                    results[i] = (who, edge_confidence, count)
                    changed += 1
        found += changed
        if not changed:
            break
    return found


def by_one_side(chains: list[tuple[list, list]], rules: dict | None = None) -> int:
    """NR-ID3 (2026-10-25): a bare name ("سفيان", "يحيى", "محمد بن جعفر") whose neighbour on ONE side only is known —
    the other is itself a bare name, or the end of the chain: the critics' tamyiz al-muhmal by the teacher or by the
    student alone. Kept only when the known neighbour is seen with one candidate far more often than with any other
    (at least six chains, five times the next) in the chains read whole. Returns how many links."""
    rules = rules or narrator_rules.defaults()
    trust, edge_confidence = rules["confidence"]["trust"], rules["confidence"]["neighbours"]
    famous_confidence = rules["confidence"]["famous"]
    one_min, one_lead = rules["one_side"]["min_chains"], rules["one_side"]["lead"]
    edges: dict[tuple[int, int], int] = defaultdict(int)
    for results, _c, *_rest in chains:
        for i in range(len(results) - 1):
            a, b = results[i][0], results[i + 1][0]
            if a is not None and b is not None and (results[i][1] or 0) >= trust and (results[i + 1][1] or 0) >= trust:
                edges[(a, b)] += 1
    found = 0
    for results, cands, *_rest in chains:
        for i, (pid, _conf, count) in enumerate(results):
            if pid is not None or len(cands[i]) < 2:
                continue
            student = results[i - 1][0] if i > 0 else None
            teacher = results[i + 1][0] if i + 1 < len(results) else None
            if student is not None and teacher is not None:
                # both known, one of them only as the famous bearer of a bare name (0.5): the other side decides
                weak_s = (results[i - 1][1] or 0) <= famous_confidence
                weak_t = (results[i + 1][1] or 0) <= famous_confidence
                if weak_s != weak_t:
                    student, teacher = (None, teacher) if weak_s else (student, None)
            if student is None and teacher is None:
                continue
            if student is not None and teacher is not None:
                # both known, the two-sided rule could not decide (the student newly known, 0.7.7: "جرير، عاصم، عبد
                # الله بن سرجس"): the teacher alone, as when the student was not known — and the student must not
                # have been seen with another of them more
                rows = sorted((edges.get((p, teacher), 0), p) for p in cands[i])
                best, who = rows[-1]
                if best >= one_min and best >= one_lead * max(rows[-2][0], 1) and \
                        edges.get((student, who), 0) >= max(edges.get((student, p), 0) for p in cands[i]):
                    results[i] = (who, edge_confidence, count)
                    found += 1
                continue
            rows = sorted(((edges.get((student, p), 0) if student else edges.get((p, teacher), 0)), p) for p in cands[i])
            best, who = rows[-1]
            second = rows[-2][0]
            if best >= one_min and best >= one_lead * max(second, 1):
                results[i] = (who, edge_confidence, count)
                found += 1
    return found


def by_famous(chains: list[tuple[list, list, list]], famous: dict[str, int], rules: dict | None = None) -> int:
    """NR-ID2: a bare name still open after every other evidence is the famous narrator of that name, when he is
    among its candidates (_FAMOUS). Returns how many links."""
    confidence = (rules or narrator_rules.defaults())["confidence"]["famous"]
    found = 0
    for results, cands, names in chains:
        for i, (pid, _conf, count) in enumerate(results):
            if pid is None and i < len(names):
                who = famous.get(names[i])
                if who is not None and who in cands[i]:
                    results[i] = (who, confidence, count)
                    found += 1
    return found


# "مولى أبي قتادة", "زوج عبد الله بن أبي قتادة", "يروي عن أبي الشعثاء": another man's kunya in an entry
_NOT_HIS_KUNYA = {"بن", "ابن", "بنت", "مولي", "عن", "زوج", "زوجه", "اخو", "اخت", "ام", "والد", "والده", "جد", "عم",
                  "صاحب", "خال", "ابنه", "مولاه", "حفيد", "سبط", "ولد", "يروي", "ال", "امراه", "جاريه", "غلام"}
# a city or a land: many men's nisba, half the evidence of a tribe's
_CITY_NISBAS = {"الكوفي", "البصري", "المدني", "المكي", "الشامي", "المصري", "البغدادي", "الواسطي", "الحمصي", "الدمشقي",
                "الرازي", "المروزي", "الخراساني", "اليماني", "الصنعاني", "الطايفي", "الجزري", "الموصلي", "البلخي",
                "النيسابوري", "الحراني", "الرقي", "الاصبهاني", "الهروي", "الانطاكي", "العسقلاني", "الايلي", "الحجازي",
                "العراقي", "الفلسطيني", "الاردني", "اليمامي", "البخاري", "الترمذي", "الطوسي", "القمي", "المقدسي"}
# the letters without their dots: "الخصيب" and "الحصيب" are one name copied two ways
_RASM_FROM, _RASM_TO = "بتثنيجخذزشضظغقة", "ٮٮٮٮٮححدرسصطعفه"
_RASM = str.maketrans(_RASM_FROM, _RASM_TO)
# a father up to six tabaqat before his son (Mu'tamir 9, his father Sulayman al-Taymi 4): father_nasab.gap


def _kunya_index(index: "Index") -> dict[str, set[int]]:
    """Every narrator by the kunya his entry gives him anywhere in his name ("وهب بن عبد الله السوائي … أبو
    جحيفة"), once per index."""
    found = getattr(index, "_kunyas", None)
    if found is None:
        found = defaultdict(set)
        for pid, toks in index.full.items():
            if pid in index.hidden:
                continue
            for k in range(len(toks) - 1):
                if toks[k] == "ابو" and (k == 0 or toks[k - 1] not in _NOT_HIS_KUNYA):
                    found[" ".join(_compound(toks, k + 1))].add(pid)
        index._kunyas = found
    return found


def _compound(toks: list[str], k: int) -> tuple:
    """The name that starts at toks[k]: two words for "عبد الله", "عبيد الله", one otherwise."""
    return tuple(toks[k:k + 2]) if toks[k:k + 1] in (["عبد"], ["عبيد"]) and k + 1 < len(toks) else tuple(toks[k:k + 1])


def _lineage(toks: list[str]) -> list[tuple]:
    """The names of a nasab one after the other: "محمد بن عيسى بن عبد الله بن سعد الأشعري" → محمد, عيسى, عبد الله,
    سعد (a kunya in it, "بن أبي وهب", is one name). It stops at the first word that is no "بن"."""
    out, k = [], 0
    while k < len(toks):
        if toks[k] in ("ابو", "ابي") and k + 1 < len(toks):
            name = ("ابو",) + _compound(toks, k + 1)
        else:
            name = _compound(toks, k)
        out.append(name)
        k += len(name)
        if k >= len(toks) or toks[k] != "بن":
            break
        k += 1
    return out


def _patrons(toks: list[str]) -> set[tuple]:
    """Whose freedman an entry calls him: "مولى عمر", "مولى بني ليث", "مولى أبي قتادة"."""
    out = set()
    for k in range(len(toks) - 1):
        if toks[k] == "مولي":
            n = 2 if toks[k + 1] in ("عبد", "عبيد", "ابو", "ابن", "بني", "ال", "ام") else 1
            out.add(tuple(toks[k + 1:k + 1 + n]))
    return out


def _father_by_nasab(index: "Index", son: int) -> int | None:
    """The father of a narrator, read from the son's own nasab in the rijal work and found as an entry of his own
    (NR-ID3, 2026-10-25; 0.7.7): "سهيل بن أبي صالح ذكوان السمان" → "ذكوان أبو صالح السمان", "عبد الله بن أبي قتادة
    الأنصاري" → "أبو قتادة الأنصاري هو الحارث …", "عمر بن حفص بن غياث" → "حفص بن غياث …", "عطاء بن السائب" →
    "السائب بن مالك … والد عطاء". An entry bearing the father's name (his ism, or his kunya anywhere in it) is weighed
    by what else of the son's nasab it carries: the grandfather (2, its letters without their dots: "الخصيب" is
    "الحصيب"; another grandfather rules him out), the kunya (1), the ism beside the kunya (1), the name the son's
    entry gives his father ("اسم أبيه معاذ", 1), a tribe (1) or a city (½), the same patron ("مولى عمر", 1), the son
    named in it ("والد عطاء" 3, "أبو المعتمر" 1); of the son's generation or up to six before it. The heaviest is
    taken when he weighs two or more and more than any other — or, alone in weighing anything, when he carries
    something of his own (a grandfather, the kunya, the patron, "والد"), or bears a name no other entry bears
    ("نسي الكندي")."""
    son_toks = index.full.get(son) or []
    if not son_toks or "بن" not in son_toks:
        return None
    i = son_toks.index("بن")
    seg = son_toks[i + 1:]
    for k, w in enumerate(seg):
        if w in ("او", "ويقال", "وقيل", "قيل", "يقال"):
            seg = seg[:k]                           # "يسير بن عمرو أو بن جابر": another father, not a grandfather
            break
    kunya = None                                    # ("قتاده",), ("عبد", "الله"): what follows "أبي"
    if seg[:1] in (["ابي"], ["ابو"]) and len(seg) >= 2:
        kunya = _compound(seg, 1)
        seg = seg[1 + len(kunya):]
    first = seg[0] if seg else None
    ism = None                                      # ("سليمان",), ("عبد", "الله")
    if first and first not in ("بن", "ابن", "مولي", "ابو", "ابي") and (
            not first.startswith("ال") or (first not in ("الله", "الرحمن") and not first.endswith(("ي", "يه")) and any(
                not alias for _p, _t, alias in index.names.get(first, [])))):
        ism = _compound(seg, 0)                     # "السائب", "المسيب": a name with the article (not "المحاربي")
    # the father's own ancestors as the son's nasab gives them: "أحمد بن محمد بن عيسى بن عبد الله" → عيسى, عبد الله
    above = _lineage(seg)[1:] if ism else (_lineage(seg[1:]) if seg[:1] == ["بن"] else [])
    grand = above[0] if above else None
    told = None                                     # "أبو بكر بن أبي زهير الثقفي اسم أبيه معاذ"
    for k in range(len(son_toks) - 2):
        if son_toks[k:k + 2] == ["اسم", "ابيه"]:
            told = son_toks[k + 2]
            break
    skip = _NOT_HIS_KUNYA | {"وكيل", "من", "نزيل", "يروي", "اسمه", "قيل", "وقيل", "يقال", "ويقال", "هو", "او"}
    nisbas = {t for k, t in enumerate(son_toks) if t.startswith("ال") and len(t) > 3 and t not in ("الله", "الرحمن")
              and (k == 0 or son_toks[k - 1] not in skip)}
    nisbas -= set(ism or ()) | set(kunya or ())     # the father's own name is no nisba ("أبي الشعثاء")
    patrons = _patrons(son_toks)
    if not ism and not kunya:
        return None
    low = index.tabaqa.get(son)
    son_ism = son_toks[:2] if son_toks[0] in ("عبد", "عبيد", "ابو") and len(son_toks) > 1 else son_toks[:1]
    son_art = ["ال" + son_ism[0]] + son_ism[1:] if not son_ism[0].startswith("ال") else [son_ism[0][2:]] + son_ism[1:]
    pool = set()
    bearers = []
    if ism:
        bearers = [pid for pid, toks, alias in index.names.get(ism[0], [])
                   if not alias and pid not in index.hidden and tuple(toks[:len(ism)]) == ism]
        pool |= set(bearers)
    if kunya:
        pool |= _kunya_index(index).get(" ".join(kunya), set())
    def rasm(words):
        return [x.translate(_RASM) for x in words]

    scored = []
    for pid in pool:
        if pid == son or pid in index.hidden:
            continue
        toks = index.full.get(pid) or []
        has_kunya = bool(kunya) and any(toks[k] == "ابو" and _compound(toks, k + 1) == kunya
                                        and (k == 0 or toks[k - 1] not in _NOT_HIS_KUNYA) for k in range(len(toks) - 1))
        first_is = bool(ism) and tuple(toks[:len(ism)]) == ism
        has_ism = first_is or (bool(ism) and len(ism) == 1 and ism[0] in toks[:3])
        if not (has_ism or has_kunya):
            continue
        more = 0.0
        own = False                                 # a thing of his own: a grandfather, a kunya, a patron, "والد"
        if grand and first_is:
            theirs = _lineage(toks)[1:]
            same = 0
            for mine, his in zip(above, theirs):
                if rasm(mine) != rasm(his):
                    break
                same += 1
            if same < min(len(above), len(theirs)):
                continue                            # "يحيى بن عبد الرحمن" is not the father of "محمد بن يحيى بن حبان"
            if same:
                more += 1 + same                    # the grandfather 2, each ancestor above him one more
                own = True
        elif grand:
            head = toks[:8]
            if any(head[k] == "بن" and rasm(head[k + 1:k + 1 + len(grand)]) == rasm(list(grand))
                   for k in range(len(head) - 1)):
                more += 2
                own = True
        if has_kunya:
            more += 1
            own = True
            if first_is:
                more += 1                           # "يسار المكي أبو نجيح": the ism and the kunya the son's nasab gives
        if told and told in toks:
            more += 1
        for n in nisbas & set(toks):
            more += 0.5 if n in _CITY_NISBAS else 1
        if patrons & _patrons(toks):
            more += 1
            own = True                              # "زيد بن أسلم العدوي مولى عمر" → "أسلم العدوي مولى عمر"
        for k in range(len(toks) - len(son_ism)):
            if toks[k] in ("والد", "ابو") and toks[k + 1:k + 1 + len(son_ism)] in (son_ism, son_art):
                more += 3 if toks[k] == "والد" else 1   # "والد عطاء"; "أبو المعتمر" (a kunya alone is common)
                own = own or toks[k] == "والد"
                break
        if not more:
            continue
        t = index.tabaqa.get(pid)
        if low is not None and t is not None and not (low - index.p("father_nasab", "gap") <= t <= low):
            continue                                # a father of a later generation than his son, or far before him
        scored.append((more, -index.tier.get(pid, 0), pid, own))
    if not scored:
        return None
    scored.sort(reverse=True)
    best, tier, who, own = scored[0]
    # of the Shia rijal works, the earlier book's entry when two weigh the same (al-Najashi before al-Tusi's)
    second = max((m for m, t, _p, _o in scored[1:] if t == tier), default=0)
    if any(m > best for m, t, _p, _o in scored[1:]):
        second = best
    alone = bearers == [who]                        # the one entry of that name ("نسي الكندي الشامي")
    if best > second and (best >= 2 or (not second and (own or alone))):
        return who
    return None


def by_relatives(chains: list[tuple[list, list, list]], index: "Index") -> int:
    """Evidence 4 again, once the narrators around are known: "هشام عن أبيه" where Hisham was identified only by
    his neighbours — his father is read from his full name, and kept when one narrator of that name fits the
    generations (NR-ID2). Returns how many links."""
    found = 0
    t = index.tabaqa.get
    for results, cands, names in chains:
        for i, (pid, _conf, count) in enumerate(results):
            if pid is not None or i == 0 or i >= len(names) or names[i] not in _RELATIVE_WORDS:
                continue
            student = results[i - 1][0]
            if student is None:
                continue
            toks, how = name_tokens(names[i], index.full.get(student))
            unreadable = not toks or how == "relative that cannot be read"
            found_here = set() if unreadable else set(index.candidates(toks))
            if not found_here and not unreadable and "بن" in toks:
                # "علي بن إبراهيم بن هاشم أبو الحسن القمي": the father is "إبراهيم بن هاشم" — the son's kunya and
                # nisba are not his
                last = len(toks) - 1 - toks[::-1].index("بن")
                cut = last + 3 if last + 1 < len(toks) and toks[last + 1] in ("عبد", "عبيد", "ابو") else last + 2
                found_here = set(index.candidates(toks[:cut]))
            low = t(student)
            if low is not None:
                found_here = {p for p in found_here if t(p) is None or t(p) <= low}
            teacher = results[i + 1][0] if i + 1 < len(results) else None
            if teacher is not None and t(teacher) is not None:
                found_here = {p for p in found_here if t(p) is None or t(p) >= t(teacher)}
            weighed = False
            if len(found_here) != 1 and names[i] in ("ابيه", "ابوه") and index.on("father_nasab"):
                # the father not found by his name as the chain reads it: as the son's own nasab gives him (NR-ID3),
                # weighed by isnady's rules — a guess
                father = _father_by_nasab(index, student)
                if father is not None and (teacher is None or t(teacher) is None or t(father) is None
                                           or t(father) >= t(teacher)):
                    found_here = {father}
                    weighed = True
            if len(found_here) == 1:
                who = next(iter(found_here))
                # his name, read from the son's: as evidence 4 — a guess when the son himself was one
                sure = not weighed and (results[i - 1][1] or 0) >= 0.8
                results[i] = (who, 0.8 if sure else index.p("confidence", "guess"), count or 1)
                cands[i] = {who}
                index.counts["father_nasab" if weighed else "father"] += 1
                found += 1
    return found


def _father_of(index: "Index", son: int) -> int | None:
    """The one father a narrator's entry gives him, as by_relatives reads it: his nasab looked up as a name, else
    _father_by_nasab. Asked once per narrator."""
    cache = getattr(index, "_fathers", None)
    if cache is None:
        cache = index._fathers = {}
    if son in cache:
        return cache[son]
    t = index.tabaqa.get
    found: set[int] = set()
    toks, how = name_tokens("ابيه", index.full.get(son))
    if toks and how == "father of the previous narrator":
        found = set(index.candidates(toks))
        if not found and "بن" in toks:
            last = len(toks) - 1 - toks[::-1].index("بن")
            cut = last + 3 if last + 1 < len(toks) and toks[last + 1] in ("عبد", "عبيد", "ابو") else last + 2
            found = set(index.candidates(toks[:cut]))
        low = t(son)
        found = {p for p in found if p != son and (low is None or t(p) is None or t(p) <= low)}
    if len(found) != 1:
        father = _father_by_nasab(index, son) if index.on("father_nasab") else None
        found = {father} if father is not None else set()
    cache[son] = next(iter(found)) if found else None
    return cache[son]


def by_father_pair(chains: list[tuple[list, list, list]], index: "Index") -> int:
    """0.7.7: "سالم عن أبيه", "حدثنا يعقوب حدثنا أبي" — a son open between several namesakes, and his father with
    him. Of the son's candidates, only those whose entry gives a father of his own (_father_of) can be followed by
    "عن أبيه"; the father must be of the generation of, or before, the teacher he reports from. The one pair the
    chains have seen — the student with the son, or the father with his teacher, in the chains read whole — far more
    than any other is taken: both links. Returns how many links."""
    trust, edge_confidence = index.p("confidence", "trust"), index.p("confidence", "neighbours")
    pair_min, pair_few, lead = index.p("father_pair", "min_chains"), index.p("father_pair", "few"), \
        index.p("neighbours", "lead")
    edges: dict[tuple[int, int], int] = defaultdict(int)
    for results, _c, *_rest in chains:
        for i in range(len(results) - 1):
            a, b = results[i][0], results[i + 1][0]
            if a is not None and b is not None and (results[i][1] or 0) >= trust and (results[i + 1][1] or 0) >= trust:
                edges[(a, b)] += 1
    t = index.tabaqa.get
    found = 0
    for results, cands, names in chains:
        n = len(results)
        for i in range(n - 1):
            if results[i][0] is not None or len(cands[i]) < 2 or results[i + 1][0] is not None \
                    or i + 1 >= len(names) or names[i + 1] not in ("ابيه", "ابوه"):
                continue
            student = results[i - 1][0] if i > 0 else None
            teacher = results[i + 2][0] if i + 2 < n else None
            rows = []
            for c in cands[i]:
                f = _father_of(index, c)
                if f is None:
                    continue
                if teacher is not None and t(teacher) is not None and t(f) is not None and t(teacher) > t(f):
                    continue                        # the father cannot report from a man after him
                score = (edges.get((student, c), 0) if student else 0) + (edges.get((f, teacher), 0) if teacher else 0)
                rows.append((score, c, f))
            if not rows:
                continue
            rows.sort()
            best, c, f = rows[-1]
            second = rows[-2][0] if len(rows) > 1 else 0
            # one namesake alone with a father of his own, among a few ("ابن نمير": the father or the son), or the
            # pair the chains have seen far more than any other
            alone = len(rows) == 1 and len(cands[i]) <= pair_few and (student is not None or teacher is not None)
            if alone or (best >= pair_min and best >= lead * second and best > second):
                results[i] = (c, edge_confidence, results[i][2])
                results[i + 1] = (f, edge_confidence, results[i + 1][2] or 1)
                cands[i], cands[i + 1] = {c}, {f}
                found += 2
    return found


# impossible.after: a teacher four tabaqat after his student; impossible.before: six tabaqat before him (five
# happens: Makki b. Ibrahim from Yazid b. Abi 'Ubayd); impossible.death_years: who died eighty years after him


def drop_impossible(results: list, index: "Index") -> int:
    """Identifications that make a narrator his own teacher, the student of a man of four generations after him (or
    who died eighty years after him), or of a man six generations before him, cannot all be right: the less certain of the two is left unidentified — on
    a tie the teacher, except at the first link (the compiler's own teacher, taken for an early namesake). Takrib's
    tabaqat are approximate, so a gap of three is let stand. Returns how many were dropped (2026-10-18: "أبو عمران
    الجوني" had been the later Baghdadi of that name, "حيوة" the Himsi, "حدثني عمي" al-'Ammi)."""
    gap_after, gap_older, gap_death = (index.p("impossible", k) for k in ("after", "before", "death_years"))
    dropped = 0
    for _ in range(len(results)):
        bad = None
        for i in range(len(results) - 1):
            s, t = results[i][0], results[i + 1][0]
            if s is None or t is None:
                continue
            ts, tt = index.tabaqa.get(s), index.tabaqa.get(t)
            ds, dt = index.death.get(s), index.death.get(t)
            older = ts is not None and tt is not None and ts - tt >= gap_older
            if s == t or older or (ts is not None and tt is not None and tt - ts >= gap_after) \
                    or (ds and dt and dt - ds >= gap_death):
                cs, ct = results[i][1] or 0, results[i + 1][1] or 0
                # (a teacher far too old is the namesake of an earlier generation: "حماد عن ثابت" is al-Bunani)
                bad = i if cs < ct or (cs == ct and i == 0 and s != t and not older) else i + 1
                break
        if bad is None:
            break
        results[bad] = (None, None, results[bad][2])
        dropped += 1
    return dropped


def links_ready(conn: sqlite3.Connection) -> bool:
    """Every link looked up by this matcher, on these narrators and these chains — known from the small indexes
    alone, as link_narrators decides it is up to date (PERF-START: the window opens at once when it is)."""
    from isnady.core import rijal
    from isnady.core.isnad import PARSER_ID

    try:
        if conn.execute("SELECT COUNT(*) FROM persons").fetchone()[0] == 0:
            return True
        death = conn.execute("SELECT value FROM core_meta WHERE key = 'death_rule'").fetchone()
        if death is None or death[0] != rijal.DEATH_RULE:
            return False
        row = conn.execute("SELECT value FROM core_meta WHERE key = 'narrator_matcher'").fetchone()
        if row is None or row[0] != _stamp(conn, PARSER_ID):
            return False
        return not conn.execute("SELECT EXISTS (SELECT 1 FROM isnad_links WHERE candidates IS NULL)").fetchone()[0]
    except sqlite3.OperationalError:
        return False


def _stamp(conn: sqlite3.Connection, parser_id: str) -> str:
    """What the links were identified by: this matcher, these narrators, this parser, the guesses on or off, the
    rules changed from their defaults (Tools → Narrator Identification) — the links are identified again when it
    changes."""
    persons_now = str(tuple(conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM persons").fetchone()))
    rules = narrator_rules.stored(conn)
    return f"{MATCHER_ID}|{persons_now}|{parser_id}" + ("|guess" if guesses_on(conn) else "") + \
        (f"|rules:{rules}" if rules else "")


def set_rules(conn: sqlite3.Connection, rules: dict, progress: Callable[[str], None] | None = None) -> dict:
    """Keep the ways of identifying and their parameters (Tools → Narrator Identification, iy narrator-rules) and
    identify every chain's narrators again."""
    narrator_rules.save(conn, rules)
    return link_narrators(conn, progress, rebuild=True)


def guesses_on(conn: sqlite3.Connection) -> bool:
    """Whether isnady's own inference identifies narrators in this database (Tools → Narrator guesses; off unless
    turned on)."""
    try:
        row = conn.execute("SELECT value FROM core_meta WHERE key = 'narrator_guess'").fetchone()
    except sqlite3.OperationalError:
        return False
    return bool(row) and row[0] == "on"


def set_guesses(conn: sqlite3.Connection, on: bool, progress: Callable[[str], None] | None = None) -> dict:
    """Turn isnady's own inference on or off and identify every chain's narrators again (Tools → Narrator
    guesses, iy guess on|off)."""
    conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES ('narrator_guess', ?)", ("on" if on else "off",))
    conn.commit()
    return link_narrators(conn, progress, rebuild=True)


def _evidence(pairs: list, index: Index, rules: dict) -> None:
    """The evidence drawn from all the chains of one road together, in this order; each way counted in index.counts.
    Without the guesses: the rijal works' words alone — a father read from a son identified by them."""
    counts = index.counts

    def neighbours() -> None:
        if index.on("neighbours"):
            counts["neighbours"] += by_neighbours(pairs, rules)     # the lists of results are changed in place

    def relatives() -> int:
        return by_relatives(pairs, index) if index.on("father") else 0      # (counted inside)

    if not index.guess:
        relatives()
        return
    neighbours()
    if index.famous:
        n = by_famous(pairs, index.famous, rules)
        counts["famous"] += n
        if n:
            neighbours()                            # the famous ones now known, their neighbours may decide more
    if relatives():
        neighbours()
    n = by_one_side(pairs, rules) if index.on("one_side") else 0
    counts["one_side"] += n
    if n:                                           # NR-ID3: the bare names known by one neighbour alone
        neighbours()
        if relatives():
            neighbours()
    n = by_father_pair(pairs, index) if index.on("father_pair") else 0
    counts["father_pair"] += n
    if n:                                           # 0.7.7: a son open between namesakes, and his father
        neighbours()
        if relatives():
            neighbours()


def link_narrators(conn: sqlite3.Connection, progress: Callable[[str], None] | None = None,
                   rebuild: bool = False) -> dict:
    """Identify the narrators of every chain read from the texts: by the rijal works' own words, and — when turned
    on (guesses_on) — by isnady's own inference too, marked as such."""
    say = progress or (lambda _m: None)
    if conn.execute("SELECT COUNT(*) FROM persons").fetchone()[0] == 0:
        return {"chains": 0, "links": 0, "identified": 0, "note": "no rijal work imported"}
    from isnady.core import rijal

    rijal.fix_death_years(conn)          # a database read before a better rule for the years of death
    conn.execute("CREATE TABLE IF NOT EXISTS core_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    from isnady.core.isnad import PARSER_ID

    # the chains read again by a new parser are matched again whole, with the evidence of all of them (2026-10-24:
    # matched only as "new", without the neighbours' evidence, a database read anew by isnady-isnad-9 had 54.7% of
    # its Sunni links identified instead of 68%)
    guess = guesses_on(conn)
    rules = narrator_rules.load(conn)
    stamp = _stamp(conn, PARSER_ID)
    row = conn.execute("SELECT value FROM core_meta WHERE key = 'narrator_matcher'").fetchone()
    pending = conn.execute(
        "SELECT EXISTS (SELECT 1 FROM isnad_links WHERE candidates IS NULL)"
    ).fetchone()[0]
    if not rebuild and row is not None and row[0] == stamp and pending == 0:
        return {"chains": 0, "links": 0, "identified": 0, "note": "up to date"}

    say(tr("Identifying narrators"))
    from isnady.core import tahwil_meet

    tahwil_meet.undo(conn)            # the roads joined last time are taken apart: joined again below, on the new names
    indexes: dict[str, Index] = {}
    # the same matcher and the same narrators, and only a few chains not looked up yet (a small book added): those
    # alone. Many — a large book, chains read again — and every chain is matched again: the evidence of the
    # neighbours, the famous ones and the relatives is drawn from all the chains together
    only_new = not rebuild and row is not None and row[0] == stamp
    if only_new:
        all_chains = conn.execute("SELECT COUNT(DISTINCT isnad_id) FROM isnad_links").fetchone()[0]
        new_chains = conn.execute("SELECT COUNT(DISTINCT isnad_id) FROM isnad_links WHERE candidates IS NULL") \
            .fetchone()[0]
        only_new = new_chains * 50 < all_chains
    chains = conn.execute(
        """SELECT i.id, i.reaches_prophet AND COALESCE(i.ends_with, 'prophet') = 'prophet', c.key,
                  COALESCE(c.tradition, 'sunni') FROM isnads i
           JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
           WHERE EXISTS (SELECT 1 FROM isnad_links y WHERE y.isnad_id = i.id)""" + (" AND EXISTS (SELECT 1 FROM isnad_links x WHERE x.isnad_id = i.id "
                                         "AND x.candidates IS NULL)" if only_new else "")
    ).fetchall()
    total = identified = 0
    # every link read at once (not one query per chain), the answers written together
    links_of: dict[int, list[dict]] = defaultdict(list)
    for isnad_id, position, raw_name in conn.execute(
            "SELECT isnad_id, position, raw_name FROM isnad_links ORDER BY isnad_id, position"):
        links_of[isnad_id].append({"position": position, "raw_name": raw_name})
    updates = []
    done: dict[str, list] = defaultdict(list)          # road → [(results, candidates)], for evidence 5
    order = []
    for isnad_id, reaches, collection, tradition in chains:
        # road A or road B: each book's chains are identified in its own tradition's rijal works
        road = "shia" if tradition == "shia" else "sunni"
        if road not in indexes:
            indexes[road] = Index(conn, road, guess, rules)
        links = links_of.get(isnad_id, [])
        kept: list = []
        written: list = []
        results = match_chain(indexes[road], links, collection, bool(reaches), kept, written)
        done[road].append((results, kept, written))
        order.append((isnad_id, links, results, road))
    for road, pairs in done.items():
        _evidence(pairs, indexes[road], rules)
    for isnad_id, links, results, road in order:
        if indexes[road].on("impossible"):
            indexes[road].counts["impossible"] += drop_impossible(results, indexes[road])
        for link, (pid, confidence, count) in zip(links, results):
            updates.append((pid, confidence, count, isnad_id, link["position"]))
            total += 1
            identified += pid is not None
    conn.executemany("UPDATE isnad_links SET person_id = ?, match_confidence = ?, candidates = ? "
                     "WHERE isnad_id = ? AND position = ?", updates)
    # a tahwil whose meeting the text does not name: joined where the narrators attest it (ISN-TAH, v0.5.3)
    met = tahwil_meet.join(conn)
    conn.execute("INSERT OR REPLACE INTO core_meta (key, value) VALUES ('narrator_matcher', ?)", (stamp,))
    if not only_new:
        # how many links each way decided (Tools → Narrator Identification): the whole database identified now
        narrator_rules.save_counts(conn, {road: {k: n for k, n in sorted(ix.counts.items()) if n}
                                          for road, ix in sorted(indexes.items())})
    conn.commit()
    from isnady.core import log

    log.get("narrators").info("✔ narrators identified by %s: %s of %s links in %s chains; %s tahwil roads joined "
                              "where the narrators attest the meeting (of %s)", MATCHER_ID, f"{identified:,}",
                              f"{total:,}", f"{len(chains):,}", f"{met['joined']:,}", f"{met['looked']:,}")
    return {"chains": len(chains), "links": total, "identified": identified}


# ------------------------------------------------------------------ reading
_alias_cache: dict = {}


def _count_aliases(conn: sqlite3.Connection) -> dict:
    """person id → the aliases that name him by himself (known_aliases)."""
    uses = dict(conn.execute("SELECT person_id, COUNT(*) FROM isnad_links WHERE person_id IS NOT NULL "
                             "GROUP BY person_id").fetchall())
    owners: dict = {}
    for pid, name in conn.execute("SELECT person_id, name FROM person_names WHERE kind = 'variant'"):
        owners.setdefault(name, []).append(pid)
    allowed: dict = {}
    for name, pids in owners.items():
        pids = sorted(set(pids), key=lambda p: -uses.get(p, 0))
        if len(pids) == 1:
            allowed.setdefault(pids[0], []).append(name)
        else:
            first, second = uses.get(pids[0], 0), uses.get(pids[1], 0)
            if first >= 10 and first >= 2 * second:
                allowed.setdefault(pids[0], []).append(name)
    return allowed


def known_aliases(conn: sqlite3.Connection, person_id: int) -> list[str]:
    """The aliases that may name this person by themselves. An alias of one narrator is his; an alias shared by
    several (التيمي: 7, بن عمر: 7) only for the one the chains cite most, at least twice as often as the next —
    "Ibn 'Umar" is the Companion, as the classical usage has it; the others are shown by their own names."""
    # nothing written since the last call, by this connection (total_changes) or another (data_version): the
    # answer stands, without counting the chains again — 200 rows of the Narrators list asked it 200 times (UI5-P)
    quick = (id(conn), conn.total_changes, conn.execute("PRAGMA data_version").fetchone()[0])
    if _alias_cache.get("quick") == quick and "allowed" in _alias_cache:
        return _alias_cache["allowed"].get(person_id, [])
    from isnady.core import cache

    # the database's stamp (core.cache: the chains' links and narrators among it, read once for every page) and the
    # names' — not a count of the 3.8 million links of its own each time (PERF4)
    stamp = tuple(conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM person_names").fetchone()) + \
        tuple(cache.stamp(conn))
    _alias_cache["quick"] = quick
    if _alias_cache.get("stamp") != stamp:
        # kept on disk too (PERF5): the count of every narrator's links held the window 0.8 s at each start
        allowed = cache.kept(conn, f"known-aliases-{stamp[0]}-{stamp[1]}", _count_aliases)
        _alias_cache.update(stamp=stamp, allowed=allowed)
    return _alias_cache["allowed"].get(person_id, [])


def reading(conn: sqlite3.Connection, person_id: int, name_ar: str) -> tuple[str, str]:
    """(reading, Arabic) of the name a narrator is known by, in the interface language (L1): ("Musaddad b.
    Musarhad", "مسدد بن مسرهد"). The reading is "" when isnady cannot read the name yet — then show the Arabic."""
    from isnady.core import cache, i18n

    return cache.memo(conn, "reading", (person_id, name_ar, i18n.language()),
                      lambda: _reading_counted(conn, person_id, name_ar))


def _reading_counted(conn: sqlite3.Connection, person_id: int, name_ar: str) -> tuple[str, str]:
    from isnady.core import name_parts
    from isnady.core.rijal import display_name

    shown = display_name(name_ar)
    row = conn.execute("SELECT kunya FROM persons WHERE id = ?", (person_id,)).fetchone()
    view = name_parts.present(name_parts.parse(shown, row[0] if row else None, known_aliases(conn, person_id), name_ar))
    return view["reading"] or view["full_reading"] or "", view["arabic"] or shown


def describe(conn: sqlite3.Connection, person_id: int) -> dict | None:
    """Everything the rijal works say about one person, for display."""
    from isnady.core.rijal import BOOK_MARKS, RANK_LABELS, TABAQA_LABELS

    p = conn.execute(
        """SELECT p.id, p.key, p.name_ar, p.kunya, p.tabaqa, p.generation, p.death_year_ah, p.death_year_note,
                  p.tradition, s.name AS source FROM persons p LEFT JOIN sources s ON s.id = p.source_id WHERE p.id = ?""",
        (person_id,),
    ).fetchone()
    if p is None:
        return None
    verdicts = [dict(v) for v in conn.execute(
        "SELECT critic_name, work, phrase, rank_scheme, rank, tradition, madhhab FROM verdicts WHERE person_id = ? ORDER BY id",
        (person_id,))]
    from isnady.core import shia_rijal

    for v in verdicts:
        if v["rank_scheme"] == "shia":
            v["rank_label"] = t(shia_rijal.RANKS[v["rank"]][1]) if v["rank"] else ""
            v["madhhab_label"] = t(shia_rijal.MADHHAB_LABELS.get(v["madhhab"] or "", ""))
        else:
            v["rank_label"] = t(RANK_LABELS.get(v["rank"], ("", ""))[1]) if v["rank"] else ""
            v["madhhab_label"] = ""
    marks = [m[0] for m in conn.execute("SELECT mark FROM person_marks WHERE person_id = ?", (person_id,))]
    names = [n[0] for n in conn.execute(
        "SELECT name FROM person_names WHERE person_id = ? AND kind != 'full' ORDER BY kind, name", (person_id,))]
    narrations = conn.execute("SELECT COUNT(*) FROM isnad_links WHERE person_id = ?", (person_id,)).fetchone()[0]
    from isnady.core.rijal import display_name

    from isnady.core.names import latin

    shown = display_name(p["name_ar"])
    from isnady.core import name_parts

    view = name_parts.present(name_parts.parse(shown, p["kunya"], known_aliases(conn, person_id), p["name_ar"]))
    return {**dict(p), "display_name": shown, "latin_tr": latin(shown, "tr"), "latin_en": latin(shown, "en"),
            "name_view": view,
            "tabaqa_label": t(TABAQA_LABELS.get(p["tabaqa"], "")), "verdicts": verdicts,
            "marks": [(m, t(BOOK_MARKS.get(m, m))) for m in marks], "other_names": names,
            "in_chains": narrations}


def _nasab(name: str) -> list[str]:
    """The man and his fathers as a rijal work begins his entry: "زرارة بن أعين بن سنسن مولى …" → [زرارة, أعين, سنسن]."""
    words = normalize(name or "").replace("،", " ").replace(",", " ").replace(".", " ").split()
    if not words:
        return []
    first = 2 if words[0] in ("ابي", "ابو", "ابا", "ام", "عبد") and len(words) > 1 else 1
    out, i = [" ".join(words[:first])], first
    while i + 1 < len(words) and words[i] in ("بن", "ابن"):
        # "بن أبي سارة", "بن عبد الله": a father named by his kunya or a compound name is one name
        if words[i + 1] in ("ابي", "ابو", "ابا", "ام", "عبد") and i + 2 < len(words):
            out.append(words[i + 1] + " " + words[i + 2])
            i += 3
        else:
            out.append(words[i + 1])
            i += 2
    return out


def _same_nasab(a: list[str], b: list[str]) -> bool:
    """One name: the same man and the same father, and the same grandfather when both give him."""
    if len(a) < 2 or len(b) < 2:
        return False
    return all(x == y for x, y in zip(a, b))


def same_name_elsewhere(conn: sqlite3.Connection, person_id: int) -> list[dict]:
    """SR4: the entries of the other Shia rijal works (al-Najashi, al-Tusi's Rijal and Fihrist, al-Kashshi) that bear
    the same name as this one — the man and his father, and his grandfather when both entries give him — so the works'
    words stand side by side. isnady's match by name, not the works' own words: nothing in a chain is identified by
    it. An entry another man of this work's own (of a different name) also bears is left out."""
    row = conn.execute("SELECT name_ar, tradition, source_id FROM persons WHERE id = ?", (person_id,)).fetchone()
    if row is None or row["tradition"] != "shia" or row["source_id"] is None:
        return []
    mine = _nasab(row["name_ar"])
    if len(mine) < 2:
        return []
    rows = [r for r in conn.execute("SELECT id, name_ar, source_id FROM persons WHERE tradition = 'shia' "
                                    "AND source_id IS NOT NULL ORDER BY source_id, id") if _nasab(r["name_ar"])[:1] == mine[:1]]
    own = [_nasab(r["name_ar"]) for r in rows if r["source_id"] == row["source_id"] and r["id"] != person_id]
    out = []
    for r in rows:
        if r["source_id"] == row["source_id"]:
            continue
        theirs = _nasab(r["name_ar"])
        if not _same_nasab(mine, theirs):
            continue
        if any(n != mine and _same_nasab(n, theirs) for n in own):
            continue
        who = describe(conn, r["id"])
        if who:
            out.append({"id": r["id"], "source": who["source"], "display_name": who["display_name"],
                        "verdicts": who["verdicts"]})
    return out


# Latin letters → the consonant skeleton of an Arabic name, so "Abu Hurayra" finds أبو هريرة (b·hrr) and
# "Bukhari" finds البخاري (bkhr). Vowels, long vowels (ا و ي), hamza, ʿayn and tā' marbūṭa are left out on
# both sides; letters a Latin spelling does not tell apart are merged (ح ه → h, ص س → s, ط ت → t, ض د → d,
# ظ ز → z, ق ك → k).
_AR_SKELETON = {"ب": "b", "ت": "t", "ط": "t", "ث": "th", "ج": "j", "ح": "h", "ه": "h", "خ": "kh", "د": "d",
                "ض": "d", "ذ": "dh", "ر": "r", "ز": "z", "ظ": "z", "س": "s", "ص": "s", "ش": "sh", "غ": "gh",
                "ف": "f", "ق": "k", "ك": "k", "ل": "l", "م": "m", "ن": "n"}
_LATIN_DIGRAPHS = (("th", "\x01"), ("kh", "\x02"), ("dh", "\x03"), ("sh", "\x04"), ("gh", "\x05"))
_ARABIC_LETTER = re.compile(r"[\u0600-\u06FF]")


def arabic_skeleton(word: str) -> str:
    """Consonants of an Arabic word. Long-vowel letters (ا, medial و ي) carry no consonant, EXCEPT a word-initial
    ي/و (يعمر Ya'mar is not عمر Umar) and a final ي, the nisba ending (الزهري zhry, not زهير zhr). A final ى
    (يحيى) and the tā' marbūṭa (هريرة) add nothing. Doubled letters are kept: Arabic writes them on purpose."""
    original = word.strip()
    w = normalize(original)
    if w.startswith("ال") and len(w) > 3:
        w = w[2:]
        original = original[2:] if original.startswith("ال") else original
    if original.endswith("ة") and w.endswith("ه"):
        w = w[:-1]
    out = []
    for i, ch in enumerate(w):
        if i == 0 and ch in ("ي", "و"):
            out.append("y" if ch == "ي" else "w")
        else:
            out.append(_AR_SKELETON.get(ch, ""))
    nisba = original.endswith("ي") and len(w) > 2
    return "".join(out) + ("y" if nisba else "")


def latin_skeleton(word: str) -> str:
    """Consonants of a Latin spelling, comparable with arabic_skeleton: the shadda written twice ("Abbas",
    "Musaddad") counts once, a word-initial y/w is a consonant, a final -i is the nisba ending.
    "b." and "bt." — how isnady itself writes ibn and bint — are ibn and bint."""
    bare = word.strip().strip(".").replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    if bare in ("b", "bin", "ibn", "bn", "ben", "ibni", "ibnu", "ibnü", "bini"):     # Turkish İbni Abbas
        return "bn"
    if bare in ("bt", "bint", "binti", "bintu"):
        return "bnt"
    import unicodedata

    # Turkish spellings: ş is sh (Âişe), c is j (Câbir, Ca'fer), v is w (Dâvûd), dotless ı is i
    w = word.replace("I", "ı").replace("İ", "i").lower()
    w = w.replace("ş", "sh").replace("ı", "i").replace("c", "j").replace("ç", "ch").replace("v", "w")
    w = "".join(c for c in unicodedata.normalize("NFKD", w) if not unicodedata.combining(c))
    w = re.sub(r"^(al|el|ad|an|ar|as|at|az|ash|adh|es|et|ez|ed|en|er|eş|ed|ad|ul|ül)-", "", w)
    w = re.sub(r"[^a-z]", "", w)
    w = re.sub(r"(.)\1+", r"\1", w)                          # the shadda, written twice in Latin
    if not w:
        return ""
    nisba = w.endswith(("i", "iy"))
    initial = w[0] if w[0] in "yw" else ""
    body = w[1:] if initial else w
    for digraph, mark in _LATIN_DIGRAPHS:
        body = body.replace(digraph, mark)
    body = body.replace("q", "k")
    body = re.sub(r"[aeiouyw]", "", body)
    for digraph, mark in _LATIN_DIGRAPHS:
        body = body.replace(mark, digraph)
    return initial + body + ("y" if nisba and (initial + body) else "")


_skeleton_cache: dict = {}


def _skeleton_index(conn: sqlite3.Connection) -> list[tuple[int, list[str]]]:
    stamp = conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM person_names").fetchone()[:]
    if _skeleton_cache.get("stamp") != tuple(stamp):
        rows = []
        for pid, name, kind in conn.execute("SELECT person_id, name, kind FROM person_names"):
            words = name.split()
            own = kind == "full"           # the entry itself, not a name read from it or from elsewhere
            rows.append((pid, [arabic_skeleton(w) for w in words], own))
            # an entry that begins with its kunya ("أبو هريرة الدوسي") is also known by the kunya alone
            if len(words) > 2 and normalize(words[0]) in ("ابو", "ام", "ابي", "ابا"):
                kunya_words = words[:3] if normalize(words[1]) == "عبد" else words[:2]
                rows.append((pid, [arabic_skeleton(w) for w in kunya_words], own))
        _skeleton_cache.update(stamp=tuple(stamp), rows=rows)
    return _skeleton_cache["rows"]


def _token_index(conn: sqlite3.Connection) -> list[tuple[int, list[str]]]:
    """Every name as normalized words, plus the kunya alone of an entry that begins with it."""
    stamp = tuple(conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM person_names").fetchone()[:])
    if _skeleton_cache.get("token_stamp") != stamp:
        rows = []
        for pid, name, kind in conn.execute("SELECT person_id, name, kind FROM person_names"):
            words = tokens(name)
            own = kind == "full"
            rows.append((pid, words, own))
            if len(words) > 2 and words[0] in ("ابو", "ام"):
                rows.append((pid, words[:3] if words[1] == "عبد" else words[:2], own))
        _skeleton_cache.update(token_stamp=stamp, token_rows=rows)
    return _skeleton_cache["token_rows"]


def _exact(q: str, word: str) -> bool:
    # an Arabic query without the article finds the word with it: زبير finds الزبير
    if word.startswith("ال") and len(word) > 3 and not q.startswith("ال"):
        word = word[2:]
    # a short skeleton ("sh" of Aisha, "ns" of Anas) must be the whole word: as a beginning it fits hundreds
    return word == q if len(q) < 3 else word.startswith(q)


def _ordered_score(wanted: list[str], name: list[str], whole: list[str], full_name: list[str],
                   match=_exact) -> int | None:
    """None when the query words do not occur IN ORDER in the name (each as a word or the start of one);
    otherwise a score: one point per whole word, two when the name begins with the query's first word,
    a hundred when the query is the whole name ("Ibn Umar" = بن عمر, "Zuhri" = الزهري).
    "Anas ibn Malik" is not "Malik ibn Anas", and "سعيد … والد سفيان" is not "سفيان بن سعيد"."""
    i, score = 0, 0
    for q in wanted:
        while i < len(name) and not match(q, name[i]):
            i += 1
        if i == len(name):
            return None
        score += name[i] == q
        i += 1
    if name and wanted and name[0].startswith(wanted[0]):
        score += 2
    if full_name == whole:
        score += 100
    return score


# ------------------------------------------------------------------ close spellings (S4)
def split_abd(text: str) -> str:
    """"Abdullah", "Abdurrahman", "Abdülaziz", "Abdulmelik", عبدالله — typed as one word — as the books write them,
    in two: abd + the name of God (عبد الله, عبد الرحمن). The article's l goes ("ulaziz" → aziz) unless it is
    Allah's ("ullah")."""
    def latin(m: re.Match) -> str:
        rest = re.sub(r"^[aeiouüı]", "", m.group(2))
        if rest.startswith("l") and not rest.startswith("ll"):
            rest = rest[1:]
        return f"{m.group(1)} {rest}" if rest else m.group(0)

    text = re.sub(r"\b([Aa]bd)([aeiouüı][a-zçğışöüâîû'-]{2,})", latin, text)
    return re.sub(r"(?<![\w])(عبد)(ال\w+)", r"\1 \2", text)



FUZZY_BELOW = 10        # fewer exact matches than this: look for close spellings too
_LOOSE_DIGRAPHS = (("kh", "h"), ("sh", "s"), ("th", "s"), ("dh", "z"), ("gh", "g"))


def loose(word: str) -> str:
    """A skeleton (or an Arabic word) with the distinctions a hurried or Turkish spelling loses: kh/h, sh/s, th/t,
    gh/g (Buhari = Bukhari), dh/z (Muaz = Mu'adh), th/s (Sevri = Thawri), a final h (Hurayrah = Hurayra) and a final
    -i (Nafi = نافع), and a letter typed twice once
    (zuberyyyr → zbr). An Arabic word loses its article (زبيير → زبير finds الزبير)."""
    if word and not _ARABIC_LETTER.search(word):
        for digraph, single in _LOOSE_DIGRAPHS:
            word = word.replace(digraph, single)
        if len(word) > 2 and word.endswith("h"):
            word = word[:-1]
        if len(word) > 2 and word.endswith("y"):
            word = word[:-1]            # a final -i: the nisba, or a vowel before ʿayn (Nafi = نافع)
    elif word.startswith("ال") and len(word) > 3:
        word = word[2:]
    return re.sub(r"(.)\1+", r"\1", word)


def near(a: str, b: str) -> bool:
    """At most one letter apart: one added, dropped, changed, or two neighbours swapped (zübyer)."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = [i for i in range(la) if a[i] != b[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1
                                  and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def _same_loose(q: str, word: str) -> bool:
    """First pass: a query word (already loose) and a name word are the same once loosened (zuberyyyr = zbr,
    Buhaari = bhry = البخاري), or the query is the beginning of the name word (three letters or more)."""
    w = loose(word)
    return w == q or (len(q) >= 3 and w.startswith(q))


def _one_off(q: str, word: str) -> bool:
    """Second pass, only when the first finds too little: one letter apart, for words of four letters or more
    and with the first letter right — a consonant skeleton is short, and al-Zuhri (zhry) is one letter from
    al-Bukhari (bhry)."""
    w = loose(word)
    if w == q:
        return True
    if len(q) < 4 or not w or w[0] != q[0]:
        return False
    return near(q, w) or (len(w) > len(q) and near(q, w[:len(q)]))


def search_persons(conn: sqlite3.Connection, text: str, limit: int = 20,
                   close: set | None = None) -> list[tuple[int, str]]:
    """Persons whose names contain the words typed, in that order (diacritics and letter forms ignored).
    Latin letters are matched on the consonant skeleton ("Abu Hurayra", "Zuhri", "Ibn Abbas").
    A match in the person's own entry counts above the same match in a name read from elsewhere: Abu Hurayra
    himself ("أبو هريرة الدوسي") before an unnamed man the Taqrib describes through him.
    Fewer than FUZZY_BELOW matches: close spellings are looked for too (S4: zuberyyyr, Buhaari, زبيير), after
    every exact match; their ids are added to `close` when a set is given."""
    if not text.strip():
        return []
    best: dict[int, int] = {}
    latin_query = not _ARABIC_LETTER.search(text)
    text = split_abd(text)
    if latin_query:
        whole = [latin_skeleton(w) for w in text.split() if latin_skeleton(w)]
        wanted = [w for w in whole if w not in ("bn", "bnt")]          # "ibn", "bint" carry nothing here
        if not wanted:
            return []
        for pid, words, own in _skeleton_index(conn):
            core = [w for w in words if w not in ("bn", "bnt")]
            score = _ordered_score(wanted, core, whole, words)
            if score is not None:
                score += 10 * own
                best[pid] = max(best.get(pid, -1), score)
    else:
        whole = tokens(text)
        wanted = [w for w in whole if w != "بن"]
        if not wanted:
            return []
        for pid, words, own in _token_index(conn):
            core = [w for w in words if w != "بن"]
            score = _ordered_score(wanted, core, whole, words)
            if score is not None:
                score += 10 * own
                best[pid] = max(best.get(pid, -1), score)
    # close spellings, after every exact match: first the same letters loosened (scores from -1000), then — still
    # too few — one letter apart (from -2000)
    loose_wanted = [loose(w) for w in wanted]
    index = _skeleton_index(conn) if latin_query else _token_index(conn)
    ibn = ("bn", "bnt") if latin_query else ("بن",)
    for match, offset in ((_same_loose, -1000), (_one_off, -2000)):
        if len(best) >= FUZZY_BELOW:
            break
        for pid, words, own in index:
            if pid in best and best[pid] > offset + 500:
                continue
            core = [w for w in words if w not in ibn]
            score = _ordered_score(loose_wanted, core, whole, words, match=match)
            if score is not None:
                best[pid] = max(best.get(pid, -10**6), score + 10 * own + offset)
                if close is not None:
                    close.add(pid)
    uses = dict(conn.execute("SELECT person_id, COUNT(*) FROM isnad_links WHERE person_id IS NOT NULL "
                             "GROUP BY person_id").fetchall())
    order = sorted(best, key=lambda pid: (-best[pid], -uses.get(pid, 0)))[:limit]
    return [(pid, conn.execute("SELECT name_ar FROM persons WHERE id = ?", (pid,)).fetchone()[0]) for pid in order]


# ------------------------------------------------------------------ the Narrators page
def overview(conn: sqlite3.Connection, tradition: str = "sunni") -> dict:
    """Narrators of one tradition, and how many names in the chains of THAT tradition's books are identified.
    Kept per change of the database (core.cache)."""
    from isnady.core import cache

    return cache.kept(conn, f"narrators-overview-{tradition}", lambda c: _overview_counted(c, tradition))


def _overview_counted(conn: sqlite3.Connection, tradition: str = "sunni") -> dict:
    persons = conn.execute("SELECT COUNT(*) FROM persons WHERE COALESCE(tradition, 'sunni') = ?", (tradition,)).fetchone()[0]
    links = conn.execute(
        """SELECT COUNT(*), SUM(l.person_id IS NOT NULL) FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
           JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
           WHERE COALESCE(c.tradition, 'sunni') = ?""", (tradition,)).fetchone()
    works = [r[0] for r in conn.execute(
        "SELECT DISTINCT s.name FROM persons p JOIN sources s ON s.id = p.source_id WHERE COALESCE(p.tradition, 'sunni') = ? "
        "ORDER BY s.name", (tradition,))]
    return {"persons": persons, "links": links[0] or 0, "identified": links[1] or 0, "works": works}


def browse(conn: sqlite3.Connection, text: str = "", tabaqa: int | None = None, rank: int | None = None,
           book: str | None = None, limit: int = 300, tradition: str | None = "sunni",
           only: list[int] | None = None, close: set | None = None, offset: int = 0) -> tuple[list[dict], int]:
    """Narrators for the list: (rows, total before the limit), most often in the chains first; offset: the rows
    after the first `offset` (the next page, NR-B1).
    tradition None: both traditions (the Search page), each row saying which it belongs to.
    The same list asked again is not read again while the database is unchanged (core.cache)."""
    from isnady.core import cache, i18n

    if close is not None:                       # the caller wants the close spellings filled in: always read
        return _browse_counted(conn, text, tabaqa, rank, book, limit, tradition, only, close, offset)
    key = (text, tabaqa, rank, book, limit, tradition, tuple(only) if only is not None else None, i18n.language(),
           offset)
    if not text.strip() and only is None and not offset:
        # the lists the page opens with (a tradition, a tabaqa, a rank, a book): kept on disk too, so a new start
        # shows them without reading every narrator's name again
        name = f"narrators-{tradition}-{tabaqa}-{rank}-{book}-{limit}-{i18n.language()}"
        rows, total = cache.kept(conn, name, lambda c: _browse_counted(c, "", tabaqa, rank, book, limit, tradition))
    else:
        rows, total = cache.memo(conn, "browse", key,
                                 lambda: _browse_counted(conn, text, tabaqa, rank, book, limit, tradition, only, None,
                                                         offset))
    return [dict(r) for r in rows], total


def _browse_counted(conn: sqlite3.Connection, text: str = "", tabaqa: int | None = None, rank: int | None = None,
                    book: str | None = None, limit: int = 300, tradition: str | None = "sunni",
                    only: list[int] | None = None, close: set | None = None,
                    offset: int = 0) -> tuple[list[dict], int]:
    from isnady.core.rijal import COLLECTION_MARKS, display_name

    where, args = [], []
    if tradition:
        where.append("COALESCE(p.tradition, 'sunni') = ?")
        args.append(tradition)
    if text.strip():
        ids = [pid for pid, _n in search_persons(conn, text, limit=5000, close=close)]
        if not ids:
            return [], 0
        where.append(f"p.id IN ({','.join(str(i) for i in ids)})")
    if only is not None:
        where.append(f"p.id IN ({','.join(str(int(i)) for i in only) or 'NULL'})")
    if tabaqa:
        where.append("p.tabaqa = ?")
        args.append(tabaqa)
    if rank == -1:
        where.append("v.rank IS NULL")                 # "no judgment" (a Shia rijal work silent on him)
    elif rank:
        where.append("v.rank = ?")
        args.append(rank)
    if book and book in COLLECTION_MARKS:
        marks = sorted(COLLECTION_MARKS[book])
        where.append(f"EXISTS (SELECT 1 FROM person_marks m WHERE m.person_id = p.id AND m.mark IN "
                     f"({','.join('?' * len(marks))}))")
        args.extend(marks)
    sql = f"""SELECT p.id, p.name_ar, p.tabaqa, p.death_year_ah, v.phrase, v.rank, v.madhhab,
                     (SELECT COUNT(*) FROM isnad_links l WHERE l.person_id = p.id) AS in_chains,
                     COALESCE(p.tradition, 'sunni'), (SELECT name FROM sources WHERE id = p.source_id)
              FROM persons p LEFT JOIN verdicts v ON v.id = (SELECT MIN(id) FROM verdicts WHERE person_id = p.id)
              {'WHERE ' + ' AND '.join(where) if where else ''}
              ORDER BY in_chains DESC, p.name_ar"""
    rows = conn.execute(sql, args).fetchall()
    if text.strip():
        # a search keeps its own order (best match first), not "most often in the chains"
        rank_of_id = {pid: i for i, pid in enumerate(ids)}
        rows.sort(key=lambda r: rank_of_id.get(r[0], len(ids)))
    from isnady.core import name_parts

    out = []
    for r in rows[offset:offset + limit]:
        shown = display_name(r[1])
        kunya, = conn.execute("SELECT kunya FROM persons WHERE id = ?", (r[0],)).fetchone()
        view = name_parts.present(name_parts.parse(shown, kunya, known_aliases(conn, r[0]), r[1]))
        out.append({"id": r[0], "name": shown, "tabaqa": r[2], "death": r[3], "verdict": r[4] or "", "rank": r[5],
                    "madhhab": r[6], "in_chains": r[7], "view": view,
                    "tradition": r[8], "source": r[9] or ""})
    return out, len(rows)


def _query_words(text: str) -> tuple[list[str], bool]:
    """The words of a query as search_persons compares them, and whether they are Latin (skeletons)."""
    if _ARABIC_LETTER.search(text):
        return [w for w in tokens(text) if w != "بن"], False
    return [k for k in (latin_skeleton(w) for w in text.split()) if k and k not in ("bn", "bnt")], True


def _name_words(name: str, latin_query: bool, keep_ibn: bool = False) -> list[str]:
    """The words of a name, comparable with _query_words; keep_ibn keeps "b." / "ibn" (Ibn Abbas is not Abbas)."""
    if latin_query:
        words = [arabic_skeleton(w) for w in name.split()]
    else:
        words = ["بن" if w == "ابن" else w for w in tokens(name)]
    return words if keep_ibn else [w for w in words if w not in ("bn", "bnt", "بن", "بنت")]


def _whole_query(text: str, latin_query: bool) -> list[str]:
    if latin_query:
        return [k for k in (latin_skeleton(w) for w in text.split()) if k]
    return ["بن" if w == "ابن" else w for w in tokens(text)]


def fold_latin(text: str) -> str:
    """A Latin spelling reduced so that English and Turkish spellings of one name compare closely:
    "A'isha" and "Âişe" → "aisha", "Abu Hurayra" and "Ebû Hüreyre" → "abuhuraira" / "abuhurayra"."""
    import unicodedata

    w = text.replace("I", "ı").replace("İ", "i").lower()
    for a, b in (("ş", "sh"), ("ı", "i"), ("ç", "ch"), ("c", "j"), ("v", "w"), ("ğ", ""), ("q", "k")):
        w = w.replace(a, b)
    w = "".join(c for c in unicodedata.normalize("NFKD", w) if not unicodedata.combining(c))
    words = []
    for word in re.split(r"[\s]+", w):
        word = re.sub(r"^(al|el|an|ar|as|at|az|ad|ash|adh|en|er|es|et|ez|ed)-", "", word)
        word = re.sub(r"[^a-z]", "", word)
        if word in ("ibn", "bin", "bn", "b", "bint", "bt", "ibni", "ibnu", "bini", "binti"):
            continue
        words.append(word.replace("e", "a").replace("o", "u").replace("y", "i"))
    return " ".join(w for w in words if w)


def _closeness(query: str, reading: str) -> float:
    """How alike a Latin query and a name's reading are, letter by letter, over as many words as the query has."""
    import difflib

    q = fold_latin(query)
    r = " ".join(fold_latin(reading).split()[:max(1, len(q.split()))])
    return difflib.SequenceMatcher(None, q, r).ratio() if q and r else 0.0


def _part_closeness(query: str, view: dict) -> float | None:
    """How alike a Latin query is to the READINGS of the parts of the name whose consonants it matched (the name he
    is known by, ism, lineage, kunya, by-names, nisbas), over as many words as the query has.
    None when a matched part has no reading — the Latin readings stop at a word they do not know (عكرمة): nothing
    to compare, nothing concluded. 0 when no part of the name matched: the words are only in the entry's text."""
    import difflib

    q = fold_latin(query)
    n = max(1, len(q.split()))
    wanted = [loose(w) for w in _whole_query(query, True) if w not in ("bn", "bnt")]
    parts = [(view.get("arabic") or "", view.get("reading") or "")]
    parts += [(ar, latin) for _key, values, _star in view.get("rows", []) for ar, latin in values]
    best, unread = 0.0, False
    for arabic, reading in parts:
        words = [loose(w) for w in _name_words(arabic, True)]
        if not words or not any(_same_loose(q_w, w) or _one_off(q_w, w) for q_w in wanted for w in words):
            continue
        if not reading:
            # no reading to compare the vowels with: a whole word with the same consonants (برمة for "Bayram") cannot
            # be judged; the query only BEGINNING a longer word (البرمكي al-Barmaki) is a weak match
            if any(q_w == w for q_w in wanted for w in words):
                unread = True
            continue
        folded = fold_latin(reading.split(" (")[0]).split()
        for i in range(max(1, len(folded) - n + 1)):
            stretch = " ".join(folded[i:i + n])
            if stretch:
                best = max(best, difflib.SequenceMatcher(None, q, stretch).ratio())
    if best < WEAK_BELOW and unread:
        return None
    return best


def _matched_words(query: str, entry: str, latin_query: bool) -> list[str]:
    """The words of an entry the query matched, as written there (البرمكي for "Bayram"): shown on a weak or a
    close-spelling card, so the reader sees why it was found."""
    wanted = [loose(w) for w in (_whole_query(query, latin_query)) if w not in ("bn", "bnt", "بن")]
    out = []
    for q in wanted:
        for word in entry.split():
            w = arabic_skeleton(word) if latin_query else normalize(word)
            if _same_loose(q, w) or _one_off(q, w):
                if word not in out:
                    out.append(word)
                break
    return out


WEAK_BELOW = 0.7        # a Latin query whose best reading is less alike than this has only the consonants in common
SEARCH_RERANK = 400     # the best matches whose names are read (name_parts) to put the closest first


def find(conn: sqlite3.Connection, text: str, tradition: str | None = None) -> tuple[list[dict], int]:
    """Narrators for the Search page, both traditions unless one is asked for, the closest first:
      1. the query is the name he is known by ("Abu Hurayra", "al-Zuhri", "Ibn Umar");
      2. the query is in his name (Muhammad b. Ayyub, whose kunya is Abu Hurayra; "Aisha" → عائشة بنت …);
      3. the query occurs only in the words about him (a teacher his entry names).
    Within each, search_persons' own order (how well the words fit, then how often in the chains).
    Returns (rows, how many match in all); only the first SEARCH_RERANK matches are read and returned."""
    text = split_abd(text)
    wanted, latin_query = _query_words(text)
    if not wanted:
        return [], 0
    close: set = set()
    rows, total = browse(conn, text, limit=SEARCH_RERANK, tradition=tradition, close=close)

    whole = _whole_query(text, latin_query)

    def tier(row: dict, close_spelling: bool) -> int:
        # a close spelling (S4) is ranked the same way, on the loosened words, without asking for its vowels
        match = _one_off if close_spelling else _exact
        w_whole = [loose(w) for w in whole] if close_spelling else whole
        w_wanted = [loose(w) for w in wanted] if close_spelling else wanted
        known = _name_words(row["view"]["arabic"] or "", latin_query, keep_ibn=True)
        first = w_whole[0] if w_whole else ""
        begins = bool(known) and match(first, known[0])
        if begins and _ordered_score(w_whole, known, w_whole, known, match=match) is not None and (
                close_spelling or not latin_query or not row["view"]["reading"]
                or _closeness(text, row["view"]["reading"]) >= 0.8):
            return 0          # consonants alone confuse Umar and Amir, Aisha and Ayyash: a Latin query needs its vowels too
        # the name itself — ism, lineage, kunya, by-names, nisbas as name_parts reads them — not the words
        # about him that follow it in the entry ("… narrates from Abu Hurayra")
        parts = " ".join(arabic for _key, values, _star in row["view"]["rows"] for arabic, _latin in values)
        name = _name_words(parts, latin_query)
        if name and _ordered_score(w_wanted, name, w_wanted, name, match=match) is not None:
            return 1
        return 2

    for row in rows:
        row["close"] = row["id"] in close        # found by a close spelling, not the one typed (S4)
        row["tier"] = tier(row, row["close"]) + (10 if row["close"] else 0)    # close spellings after every exact match
        # consonants alone: "Bayram" (b-r-m) is the consonants of al-Barmaki too. When the readings say the vowels
        # differ, the match is weak (S4): shown after the others, under its own heading
        part = _part_closeness(text, row["view"]) if latin_query else None
        row["weak"] = part is not None and part < WEAK_BELOW
        row["unread"] = latin_query and part is None     # same consonants, a name isnady cannot read: undecided
        if row["weak"] or row["close"] or row["unread"]:
            row["matched"] = _matched_words(text, row["name"], latin_query)
        # a Latin query is matched on consonants only, so al-A'sha (الأعشى) fits "Aisha" as well as A'isha does;
        # the vowels of the readings put A'isha first
        row["closeness"] = (max(_closeness(text, row["view"]["reading"] or ""),
                                _closeness(text, row["view"]["full_reading"] or "")) if latin_query else 1.0)
    # a scholar known by the name typed ("Bukhari", "Abu Dawud") is first, when he is also a narrator here:
    # Muhammad b. Isma'il's entry begins with his name, not with "al-Bukhari"
    from isnady.core import scholars

    famous = {pid for pid in (scholars.as_narrator(conn, sc) for sc in scholars.named(text)) if pid}
    for row in rows:
        if row["id"] in famous:
            row["tier"] = -1
    missing = famous - {r["id"] for r in rows}
    if missing:
        more, _n = browse(conn, limit=len(missing), tradition=tradition, only=sorted(missing))
        rows.extend({**row, "tier": -1, "closeness": 1.0, "close": False} for row in more)
        total += len(more)
    # a famous Companion named any way people write him ("Ebubekir", "Omer ibn Hattap", "Hz. Ali", FS1) comes before
    # everyone: Abu Bakr's entry begins with 'Abd Allah b. 'Uthman, and three men are called 'Umar b. al-Khattab
    from isnady.core import famous as famous_ones

    first = famous_ones.ids(conn, famous_ones.named(text, tradition))
    place = {pid: i for i, pid in enumerate(first)}
    for row in rows:
        if row["id"] in place:
            row.update(tier=-100 + place[row["id"]], weak=False, closeness=1.0, close=False, unread=False)
    missing = [pid for pid in first if pid not in {r["id"] for r in rows}]
    if missing:
        more, _n = browse(conn, limit=len(missing), tradition=tradition, only=missing)
        rows.extend({**row, "tier": -100 + place[row["id"]], "closeness": 1.0, "close": False} for row in more)
        total += len(more)
    from isnady.core import i18n

    shown = famous_ones.titles(conn, i18n.language())
    for r in rows:
        r.setdefault("weak", False)
        if r["id"] in shown:
            r["famous"] = shown[r["id"]]          # "Hz. Ebû Bekir es-Sıddîk (r.a.)", above his entry's own name
    order = {id(r): i for i, r in enumerate(rows)}
    rows.sort(key=lambda r: (r["weak"], r["tier"], -round(r["closeness"], 1), order[id(r)]))
    return rows, total


def find_more(conn: sqlite3.Connection, text: str, tradition: str | None = None, offset: int = SEARCH_RERANK,
              limit: int = 100) -> list[dict]:
    """The matches after the first ones find() returned (NR-B1, Bayram 2026-10-13: "Ravi aramada sonuçlarda daha
    var diyor ama bir sonraki sayfaya geç yok!"): find() puts the closest of its first SEARCH_RERANK matches first;
    the others follow in search_persons' own order (how well the words fit, then how often in the chains)."""
    close: set = set()
    text = split_abd(text)
    rows, _total = browse(conn, text, limit=limit, tradition=tradition, close=close, offset=offset)
    _wanted, latin_query = _query_words(text)
    for row in rows:
        row["close"] = row["id"] in close
        row["weak"] = False
        row["tier"] = 20
        row["closeness"] = 1.0
        if row["close"]:
            row["matched"] = _matched_words(text, row["name"], latin_query)
    return rows


def relations(conn: sqlite3.Connection, person_id: int, limit: int = 12) -> dict:
    """Teachers and students as the imported chains show them: the identified narrator one link closer
    to the Prophet (he narrates FROM him) and one link further (he narrated TO him), with how often. Kept in memory
    per narrator until the database changes (core.cache): a narrator opened again is drawn at once (PERF4)."""
    from isnady.core import cache

    wide = max(limit, 12)                 # the narrator page's twelve: his life's five are the first of them
    rel = cache.memo(conn, "relations", (person_id, wide), lambda: _heavy_kept(
        conn, person_id, f"narrator-relations-{person_id}-{wide}", lambda c: _relations(c, person_id, wide)))
    return {"teachers": rel["teachers"][:limit], "students": rel["students"][:limit], "compilers": rel["compilers"]}


def _relations(conn: sqlite3.Connection, person_id: int, limit: int) -> dict:
    from isnady.core.rijal import display_name

    def side(offset: int) -> list[dict]:
        rows = conn.execute(
            """SELECT o.person_id, p.name_ar, COUNT(*) AS n FROM isnad_links l
               JOIN isnad_links o ON o.isnad_id = l.isnad_id AND o.position = l.position + ?
               JOIN persons p ON p.id = o.person_id
               WHERE l.person_id = ? AND o.person_id IS NOT NULL
               GROUP BY o.person_id ORDER BY n DESC LIMIT ?""", (offset, person_id, limit)).fetchall()
        return [{"id": r[0], "name": display_name(r[1]), "count": r[2]} for r in rows]

    # the first link of a chain is the compiler's own teacher: the compiler is his student
    compilers = [{"book": r[0], "key": r[1], "count": r[2]} for r in conn.execute(
        """SELECT c.name, c.key, COUNT(DISTINCT i.hadith_id) FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id
           JOIN hadiths h ON h.id = i.hadith_id JOIN collections c ON c.id = h.collection_id
           WHERE l.person_id = ? AND l.position = 1 GROUP BY c.id ORDER BY 3 DESC""", (person_id,))]
    return {"teachers": side(+1), "students": side(-1), "compilers": compilers}


def hadiths_of(conn: sqlite3.Connection, person_id: int, limit: int = 60) -> tuple[list[dict], int]:
    """The hadith whose chains include this narrator: (rows, total). Kept in memory per narrator (PERF4)."""
    from isnady.core import cache

    total = cache.memo(conn, "hadith-total", person_id, lambda: _hadith_total(conn, person_id))
    from isnady.core import books
    from isnady.core.i18n import language

    # the books' names follow the interface language and their order the reader's choice: both in the key
    key = (person_id, limit, language(), tuple(b["key"] for b in books.all_books(conn, include_inactive=True)))
    order = zlib.crc32("|".join(key[3]).encode("utf-8"))
    raw = cache.memo(conn, "hadiths-of", key, lambda: _heavy_kept(
        conn, person_id, f"narrator-hadith-{person_id}-{limit}-{order}", lambda c: _hadiths_of(c, person_id, limit)))
    # the books' names in the interface language, given here: the kept rows hold the keys
    return [{"hadith_id": h, "book": books.title(k, name), "number": n} for h, k, name, n in raw], total


HEAVY = 2000        # a narrator in the chains of more hadith than this has his figures kept on disk (PERF4)


def _heavy_kept(conn: sqlite3.Connection, person_id: int, name: str, compute):
    """compute(conn), kept on disk (core.cache) for a narrator of many hadith — Abu Hurayra's 37,696 took a second
    on 448 books, at every start — and only in memory for the others."""
    from isnady.core import cache

    total = cache.memo(conn, "hadith-total", person_id, lambda: _hadith_total(conn, person_id))
    if total >= HEAVY:
        return cache.kept(conn, name, compute)
    return compute(conn)


def _hadith_total(conn: sqlite3.Connection, person_id: int) -> int:
    return conn.execute("SELECT COUNT(DISTINCT i.hadith_id) FROM isnad_links l JOIN isnads i ON i.id = l.isnad_id "
                        "WHERE l.person_id = ?", (person_id,)).fetchone()[0]


def _hadiths_of(conn: sqlite3.Connection, person_id: int, limit: int) -> list[list]:
    from isnady.core import books

    rows = conn.execute(
        f"""SELECT DISTINCT i.hadith_id, c.name, h.number, h.number_sort, c.key FROM isnad_links l
           JOIN isnads i ON i.id = l.isnad_id JOIN hadiths h ON h.id = i.hadith_id
           JOIN collections c ON c.id = h.collection_id
           WHERE l.person_id = ? ORDER BY {books.order_sql(conn)}, h.number_sort LIMIT ?""",
        (person_id, limit)).fetchall()
    return [[r[0], r[4], r[1], r[2]] for r in rows]
