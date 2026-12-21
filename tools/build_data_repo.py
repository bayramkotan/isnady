"""The repositories isnady reads its data from — defined here once, written as catalogs.

    python tools/build_data_repo.py --mirror ../isnady-data [--languages ara,eng,tur]
                                          build the isnady-data repository: every book, Sunni and Shia, converted to
                                          isnady's own format under our names, every kind in its
                                          own folder and the two roads apart (hadith/sunni/…, hadith/shia/…,
                                          rijal/sunni/…), catalog.json and README.md; its catalog is also written as
                                          the copy shipped with isnady. Then commit and push that folder.
    python tools/build_data_repo.py --quran ../isnady-data
                                          build only quran/: the Arabic (Tanzil) and the translations chosen in
                                          QURAN, in isnady's format, and the catalog's "quran" section
    python tools/build_data_repo.py --library ../isnady-data
                                          the Qur'an (--quran) and the works that are neither hadith nor rijal:
                                          sira/ (Ibn Hisham) and tabaqat/ (al-Dhahabi's Siyar and Tadhkira),
                                          and the catalog's "library"
    python tools/build_data_repo.py --relayout ../isnady-data
                                          move a folder of the old layout (sunni/, shia/, sira/<file>, tabaqat/<file>)
                                          to the layout of isnady 0.7.3 (hadith/sunni/, hadith/shia/, sira/sunni/,
                                          tabaqat/sunni/), and its catalog's locations with it
    python tools/build_data_repo.py --hashes ../isnady-data
                                          each book's fingerprint (sha256 of its files) and size into the catalog,
                                          so that isnady can say which books changed (Get updates, 0.7.4)
    python tools/build_data_repo.py --openiti-hadith ../isnady-data
                                          the three of the Four Books read from the OpenITI corpus (0.8.2): al-Saduq's
                                          al-Faqih, al-Tusi's al-Tahdhib and al-Istibsar, into hadith/shia/
    python tools/build_data_repo.py --catalogs
                                          write the catalogs of the optional repositories shipped with isnady

isnady-data is isnady's own and default repository: everything is in it, in one format, under the names of the books
and their compilers; where a text was first published is said only in the credits. The optional repositories are
the datasets as their authors publish them, each with a catalog shipped inside isnady (they have none of their own).
"""

import argparse
import json
import re
import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLED = ROOT / "src" / "isnady" / "data" / "repos"
SCHEMA = "isnady-catalog/1"
OWN = "https://github.com/bayramkotan/isnady-data"
OWN_CATALOG = "https://raw.githubusercontent.com/bayramkotan/isnady-data/main/catalog.json"
RAW = "https://raw.githubusercontent.com"
LANGUAGE_NAMES = {"ara": "Arabic", "tur": "Turkish", "eng": "English", "urd": "Urdu", "ind": "Indonesian",
                  "ben": "Bengali", "fra": "French", "rus": "Russian", "tam": "Tamil"}

# ------------------------------------------------------------------ fawazahmed0/hadith-api (Unlicense: tier A)
FAWAZ_INDEX = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions.json"
FAWAZ_RAW = f"{RAW}/fawazahmed0/hadith-api/1"
FAWAZ = {   # key: (title, Arabic title, languages offered, hadith)
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "ara tur eng urd ind ben fra rus tam", 7563),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "ara tur eng urd ind ben fra rus tam", 7563),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "ara tur eng urd ind ben fra rus", 5274),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "ara tur eng urd ind ben", 3956),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "ara tur eng urd ind ben fra", 5758),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "ara tur eng urd ind ben fra", 4341),
    "malik": ("Muwatta Malik", "موطأ مالك", "ara tur eng urd ind ben fra", 1858),
    "nawawi": ("Forty Hadith of al-Nawawi", "الأربعون النووية", "ara tur eng ben fra", 42),
    "qudsi": ("Forty Hadith Qudsi", "الأربعون القدسية", "ara eng fra", 40),
    "dehlawi": ("Forty Hadith of Shah Waliullah Dehlawi", "أربعون الدهلوي", "ara eng fra", 40),
}
FAWAZ_ORIGIN = {"name": "fawazahmed0/hadith-api", "url": "https://github.com/fawazahmed0/hadith-api"}

# ------------------------------------------------------------------ Open-Hadith-Data (ODbL: tier B)
OHD_URL = f"{RAW}/mhashim6/Open-Hadith-Data/master"
OHD_ORIGIN = {"name": "mhashim6/Open-Hadith-Data", "url": "https://github.com/mhashim6/Open-Hadith-Data"}
OHD = {     # key: (title, Arabic title, folder, file stem, file with commentary ("mufassala"))
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "Sahih_Al-Bukhari", "sahih_al-bukhari", True),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "Sahih_Muslim", "sahih_muslim", True),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "Sunan_Abu-Dawud", "sunan_abu-dawud", True),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "Sunan_Al-Tirmidhi", "sunan_al-tirmidhi", True),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "Sunan_Al-Nasai", "sunan_al-nasai", True),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "Sunan_Ibn-Maja", "sunan_ibn-maja", True),
    "malik": ("Muwatta Malik", "موطأ مالك", "Maliks_Muwataa", "maliks_muwataa", True),
    "ahmad": ("Musnad Ahmad ibn Hanbal", "مسند أحمد بن حنبل", "Musnad_Ahmad_Ibn-Hanbal", "musnad_ahmad_ibn-hanbal", False),
    "darimi": ("Sunan al-Darimi", "سنن الدارمي", "Sunan_Al-Darimi", "sunan_al-darimi", True),
}

# ------------------------------------------------------------------ AhmedBaset/hadith-json (no licence: tier C)
HJ_URL = f"{RAW}/AhmedBaset/hadith-json/v1.2.0/db/by_book"
HJ_ORIGIN = {"name": "AhmedBaset/hadith-json (from sunnah.com)", "url": "https://github.com/AhmedBaset/hadith-json"}
HJ = {      # key: (title, Arabic title, path)
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "the_9_books/bukhari"),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "the_9_books/muslim"),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "the_9_books/abudawud"),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "the_9_books/tirmidhi"),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "the_9_books/nasai"),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "the_9_books/ibnmajah"),
    "malik": ("Muwatta Malik", "موطأ مالك", "the_9_books/malik"),
    "ahmad": ("Musnad Ahmad", "مسند أحمد", "the_9_books/ahmed"),
    "darimi": ("Sunan al-Darimi", "سنن الدارمي", "the_9_books/darimi"),
    "riyad": ("Riyad al-Salihin", "رياض الصالحين", "other_books/riyad_assalihin"),
    "shamail": ("al-Shama'il al-Muhammadiyya", "الشمائل المحمدية", "other_books/shamail_muhammadiyah"),
    "bulugh": ("Bulugh al-Maram", "بلوغ المرام", "other_books/bulugh_almaram"),
    "adab": ("al-Adab al-Mufrad", "الأدب المفرد", "other_books/aladab_almufrad"),
    "mishkat": ("Mishkat al-Masabih", "مشكاة المصابيح", "other_books/mishkat_almasabih"),
    "nawawi": ("Forty Hadith of al-Nawawi", "الأربعون النووية", "forties/nawawi40"),
    "qudsi": ("Forty Hadith Qudsi", "الأربعون القدسية", "forties/qudsi40"),
    "dehlawi": ("Forty Hadith of Shah Waliullah", "أربعون الدهلوي", "forties/shahwaliullah40"),
}
HJ_MAPPING = {"type": "json", "records": "hadiths", "number": "idInBook", "section": "chapterId",
              "texts": [{"field": "arabic", "language": "Arabic"},
                        {"field": "english.text", "language": "English", "lead": "english.narrator"}]}

# ------------------------------------------------------------------ LK Hadith Corpus (no licence: tier C)
LK_URL = f"{RAW}/ShathaTm/LK-Hadith-Corpus/master"
LK_ORIGIN = {"name": "LK Hadith Corpus (Leeds University & King Saud University)",
             "url": "https://github.com/ShathaTm/LK-Hadith-Corpus"}
LK = {      # key: (title, Arabic title, folder, first chapter, last chapter)
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "Bukhari", 1, 97),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "Muslim", 0, 56),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "AbuDaud", 1, 43),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "Tirmizi", 1, 49),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "Nesai", 1, 51),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "IbnMaja", 0, 37),
}
LK_MAPPING = {"type": "csv", "header": True, "number": "Hadith_number", "section": "Chapter_Number",
              "section_titles": [{"field": "Chapter_Arabic", "language": "Arabic"},
                                 {"field": "Chapter_English", "language": "English"}],
              "texts": [{"field": "Arabic_Hadith", "language": "Arabic"},
                        {"field": "English_Hadith", "language": "English"}],
              "grades": [{"field": "English_Grade", "grader": "Grade in the LK corpus (sunnah.com)"}]}

# ------------------------------------------------------------------ abdelrahmaan/Hadith-Data-Sets (no licence: C)
HDS_URL = f"{RAW}/abdelrahmaan/Hadith-Data-Sets/master/All%20Hadith%20Books"
HDS_ORIGIN = {"name": "abdelrahmaan/Hadith-Data-Sets", "url": "https://github.com/abdelrahmaan/Hadith-Data-Sets"}
HDS = {
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "Sahih%20Bukhari.csv"),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "Sahih%20Muslim.csv"),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "Sunan%20Abu%20Dawud.csv"),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "Sunan%20al%20Tirmidhi.csv"),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "Sunan%20al-Nasai.csv"),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "Sunan%20Ibn%20Maja.csv"),
    "malik": ("Muwatta Malik", "موطأ مالك", "Maliks%20Muwatta.csv"),
    "ahmad": ("Musnad Ahmad ibn Hanbal", "مسند أحمد بن حنبل", "Musnad%20Ahmad%20ibn%20Hanbal.csv"),
    "darimi": ("Sunan al-Darimi", "سنن الدارمي", "Sunan%20al%20Darami.csv"),
}
HDS_MAPPING = {"type": "csv", "header": False, "skip_rows": 1, "number": "@row", "texts": [{"field": "#0", "language": "Arabic"}]}

# ------------------------------------------------------------------ Hugging Face meeAtif/hadith_datasets (MIT, declared)
HF_URL = "https://huggingface.co/datasets/meeAtif/hadith_datasets/resolve/main"
HF_ORIGIN = {"name": "meeAtif/hadith_datasets (Hugging Face; text from sunnah.com)",
             "url": "https://huggingface.co/datasets/meeAtif/hadith_datasets"}
HF = {
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري", "Sahih%20al-Bukhari.json"),
    "muslim": ("Sahih Muslim", "صحيح مسلم", "Sahih%20Muslim.json"),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود", "Sunan%20Abi%20Dawud.json"),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي", "Jami%60%20at-Tirmidhi.json"),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي", "Sunan%20an-Nasa%27i.json"),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه", "Sunan%20Ibn%20Majah.json"),
}
HF_MAPPING = {"type": "json", "number": "Reference", "number_pattern": r"[:/](\d+[a-z]?)\s*$",
              "section": "Chapter_Number",
              "section_titles": [{"field": "Chapter_Title_Arabic", "language": "Arabic"},
                                 {"field": "Chapter_Title_English", "language": "English"}],
              "texts": [{"field": "Arabic_Text", "language": "Arabic"}, {"field": "English_Text", "language": "English"}],
              "grades": [{"field": "Grade", "grader": "Grade on sunnah.com (meeAtif dataset)"}],
              "url": "Reference"}

# ------------------------------------------------------------------ Thaqalayn (Shia; GPL code, text thaqalayn.net: C)
TQ_URL = f"{RAW}/MohammedArab1/ThaqalaynAPI/main/V1/ThaqalaynData"
TQ_ORIGIN = {"name": "Thaqalayn (thaqalayn.net, through MohammedArab1/ThaqalaynAPI)",
             "url": "https://github.com/MohammedArab1/ThaqalaynAPI"}
TQ = {      # key: (title, Arabic title, compiler, files (volumes in order))
    "kafi": ("al-Kafi — al-Kulayni", "الكافي", "al-Kulayni (d. 329)",
             [f"Al-Kafi-Volume-{v}-Kulayni" for v in range(1, 9)]),
    "uyun": ("ʿUyun Akhbar al-Rida — al-Saduq", "عيون أخبار الرضا", "al-Saduq (d. 381)",
             ["Uyun-akhbar-al-Rida-Volume-1-Saduq", "Uyun-akhbar-al-Rida-Volume-2-Saduq"]),
    "amali-saduq": ("al-Amali — al-Saduq", "الأمالي (الصدوق)", "al-Saduq (d. 381)", ["Al-Amali-Saduq"]),
    "khisal": ("al-Khisal — al-Saduq", "الخصال", "al-Saduq (d. 381)", ["Al-Khisal-Saduq"]),
    "tawhid": ("al-Tawhid — al-Saduq", "التوحيد", "al-Saduq (d. 381)", ["Al-Tawhid-Saduq"]),
    "maani": ("Ma'ani al-Akhbar — al-Saduq", "معاني الأخبار", "al-Saduq (d. 381)", ["Maani-al-Akhbar-Saduq"]),
    "thawab": ("Thawab al-A'mal wa 'Iqab al-A'mal — al-Saduq", "ثواب الأعمال وعقاب الأعمال", "al-Saduq (d. 381)",
               ["Thawab-al-Amal-wa-iqab-al-Amal-Saduq"]),
    "sifat-shia": ("Sifat al-Shi'a — al-Saduq", "صفات الشيعة", "al-Saduq (d. 381)", ["Sifat-al-Shia-Saduq"]),
    "fadail-shia": ("Fada'il al-Shi'a — al-Saduq", "فضائل الشيعة", "al-Saduq (d. 381)", ["Fadail-al-Shia-Saduq"]),
    "amali-mufid": ("al-Amali — al-Mufid", "الأمالي (المفيد)", "al-Mufid (d. 413)", ["Al-Amali-Mufid"]),
    "kamil-ziyarat": ("Kamil al-Ziyarat — Ibn Qulawayh", "كامل الزيارات", "Ibn Qulawayh al-Qummi (d. 368)",
                      ["Kamil-al-Ziyarat-Qummi"]),
    "ghayba-numani": ("Kitab al-Ghayba — al-Nu'mani", "كتاب الغيبة (النعماني)", "al-Nu'mani (d. c. 360)",
                      ["Kitab-al-Ghayba-Numani"]),
    "ghayba-tusi": ("Kitab al-Ghayba — al-Tusi", "كتاب الغيبة (الطوسي)", "al-Tusi (d. 460)", ["Kitab-al-Ghayba-Tusi"]),
    "mumin": ("Kitab al-Mu'min — al-Ahwazi", "كتاب المؤمن", "al-Husayn b. Sa'id al-Ahwazi", ["Kitab-al-Mumin-Ahwazi"]),
    "zuhd": ("Kitab al-Zuhd — al-Ahwazi", "كتاب الزهد", "al-Husayn b. Sa'id al-Ahwazi", ["Kitab-al-Zuhd-Ahwazi"]),
    "mujam-mutabara": ("Mu'jam al-Ahadith al-Mu'tabara — al-Muhsini", "معجم الأحاديث المعتبرة", "Asif al-Muhsini",
                       ["Mujam-al-Ahadith-al-Mutabara-Muhsini"]),
}
TQ_GRADE = r":\s*([^\n]+)"
TQ_MAPPING = {"type": "json", "number": "id", "section": "categoryId",
              "section_titles": [{"field": "category", "language": "English"}],
              "texts": [{"field": "arabicText", "language": "Arabic"},
                        {"field": "englishText", "language": "English"}],
              "grades": [{"field": "majlisiGrading", "grader": "al-Majlisi (Mir'at al-'Uqul)", "pattern": TQ_GRADE,
                          "skip": ["لم يخرجه"]},
                         {"field": "behdudiGrading", "grader": "al-Behbudi (Sahih al-Kafi)", "pattern": TQ_GRADE,
                          "skip": ["لم يخرجه"]},
                         {"field": "mohseniGrading", "grader": "al-Muhsini (Mu'jam al-Ahadith al-Mu'tabara)",
                          "pattern": TQ_GRADE, "skip": ["لم يخرجه"]}],
              "url": "URL"}

# ------------------------------------------------------------------ OpenITI: the rest of the Four Books (Shia; C)
# al-Kafi comes from thaqalayn.net; the other three of the Four Books are not there, so they are read from the OpenITI
# corpus (0.8.2, SR5): al-Saduq's Man La Yahduruhu al-Faqih and al-Tusi's Tahdhib al-Ahkam and al-Istibsar, as the
# corpus marks them. Nothing of the text is changed: the page and manuscript marks are taken out, the edition's
# footnote numbers ("(3)") — their footnotes are not in the file — and its hadith numbers, which become the numbers.
OI_HADITH_URL = f"{RAW}/OpenITI"
OI_HADITH = {   # key: (title, Arabic title, compiler, path in OpenITI, how its hadith are marked, numbers by volume)
    "faqih": ("Man La Yahduruhu al-Faqih — al-Saduq", "من لا يحضره الفقيه", "al-Saduq (d. 381)",
              ("0400AH/master/data/0381IbnBabawayhSaduq/0381IbnBabawayhSaduq.ManLaYahduruhuFaqih/"
               "0381IbnBabawayhSaduq.ManLaYahduruhuFaqih.Shia001149Vols-ara1.mARkdown"), "inline", False),
    "tahdhib": ("Tahdhib al-Ahkam — al-Tusi", "تهذيب الأحكام", "al-Tusi (d. 460)",
                ("0475AH/master/data/0460ShaykhTusi/0460ShaykhTusi.TahdhibAhkam/"
                 "0460ShaykhTusi.TahdhibAhkam.Shia001161Vols-ara1.completed"), "printed", True),
    "istibsar": ("al-Istibsar — al-Tusi", "الاستبصار", "al-Tusi (d. 460)",
                 ("0475AH/master/data/0460ShaykhTusi/0460ShaykhTusi.Istibsar/"
                  "0460ShaykhTusi.Istibsar.Shia001157Vols-ara1.completed"), "counted", True),
    # the reports of al-Kashshi's book of men (0.8.4): the same file isnady-data keeps among the rijal works
    "kashshi": ("Ikhtiyar Ma'rifat al-Rijal (its reports) — al-Kashshi", "اختيار معرفة الرجال (أخباره)",
                "al-Kashshi (4th century), al-Tusi's selection (d. 460)",
                ("0475AH/master/data/0460ShaykhTusi/0460ShaykhTusi.IkhtiyarMacrifatRijal/"
                 "0460ShaykhTusi.IkhtiyarMacrifatRijal.Shia002932VolsBK1-ara1.mARkdown"), "named", False),
    # 0.8.8 ("büyük problemlerin hepsini çöz" → new books): al-Hakim's al-Mustadrak, the hadith he holds sound by the
    # conditions of al-Bukhari and Muslim that they did not give, each with his own word on it
    "mustadrak": ("al-Mustadrak 'ala al-Sahihayn", "المستدرك على الصحيحين", "al-Hakim al-Naysaburi (d. 405)",
                  ("0425AH/master/data/0405HakimNaysaburi/0405HakimNaysaburi.Mustadrak/"
                   "0405HakimNaysaburi.Mustadrak.JK000467-ara1"), "inline", False),
    # 0.8.9 ("isnady'nin 10 büyük problemini çöz"): the great collections after the Six, as the corpus marks them
    # (the same marks as al-Mustadrak: "# 12 …" for a hadith, "# | 1 ( 3 باب … )" for a chapter)
    "sunan-kubra": ("al-Sunan al-Kubra — al-Bayhaqi", "السنن الكبرى", "al-Bayhaqi (d. 458)",
                    ("0475AH/master/data/0458Bayhaqi/0458Bayhaqi.SunanKubra/0458Bayhaqi.SunanKubra.JK000484-ara1"),
                    "inline-gaps", False),
    "musannaf-ibn-abi-shayba": ("al-Musannaf — Ibn Abi Shayba", "المصنف", "Ibn Abi Shayba (d. 235)",
                                ("0250AH/master/data/0235IbnAbiShayba/0235IbnAbiShayba.Musannaf/"
                                 "0235IbnAbiShayba.Musannaf.JK000786-ara1.completed"), "inline-gaps", False),
    "musannaf-abd-al-razzaq": ("al-Musannaf — 'Abd al-Razzaq", "المصنف", "'Abd al-Razzaq al-San'ani (d. 211)",
                               ("0225AH/master/data/0211CabdRazzaqSancani/0211CabdRazzaqSancani.Musannaf/"
                                "0211CabdRazzaqSancani.Musannaf.JK000785-ara1.completed"), "inline-gaps", False),
    "ibn-khuzayma": ("Sahih Ibn Khuzayma", "صحيح ابن خزيمة", "Ibn Khuzayma (d. 311)",
                     ("0325AH/master/data/0311IbnKhuzaymaNaysaburi/0311IbnKhuzaymaNaysaburi.Sahih/"
                      "0311IbnKhuzaymaNaysaburi.Sahih.JK000132-ara1"), "inline-gaps+heads", False),
    "tabarani-kabir": ("al-Mu'jam al-Kabir — al-Tabarani", "المعجم الكبير", "al-Tabarani (d. 360)",
                       ("0375AH/master/data/0360Tabarani/0360Tabarani.MucjamKabir/"
                        "0360Tabarani.MucjamKabir.JK000474-ara1"), "inline-gaps", True),
}
OI_NEW = ("sunan-kubra", "musannaf-ibn-abi-shayba", "musannaf-abd-al-razzaq", "ibn-khuzayma", "tabarani-kabir")
OI_TRADITION = {"mustadrak": "sunni", **{k: "sunni" for k in OI_NEW}}       # the rest of OI_HADITH are Shia
# the grader of the words a compiler says on each hadith, kept as its grade (al-Hakim's "صحيح على شرط الشيخين ولم
# يخرجاه": his own verdict, as he wrote it)
OI_GRADER = {"mustadrak": "al-Hakim (his own words)"}
OI_HADITH_DESCRIPTION = {
    "faqih": "Compiled by al-Saduq (d. 381), who left out the chains but for the narrator he took the hadith from (his "
             "roads to them are at the end, in his Mashyakha). Arabic, as the OpenITI corpus has it; 4 volumes, the "
             "hadith numbered as the edition numbers them; al-Saduq's own words between them kept with them.",
    "tahdhib": "Compiled by al-Tusi (d. 460): al-Mufid's al-Muqni'a with the hadith for each of its rulings. Arabic, "
               "as the OpenITI corpus has it; 10 volumes, numbered volume:hadith as the edition numbers them; "
               "al-Mufid's and al-Tusi's own words kept in their places. al-Tusi's Mashyakha, his roads to the men he "
               "begins the hadith with, is beside it (mashyakha.json, from the printed edition).",
    "istibsar": "Compiled by al-Tusi (d. 460): the hadith that seem to differ, each chapter with the way al-Tusi "
                "reconciles them. Arabic, as the OpenITI corpus has it; 4 volumes, numbered volume:hadith in the "
                "order of the edition; al-Tusi's own words kept in their places. al-Tusi's Mashyakha, his roads to the "
                "men he begins the hadith with, is beside it (mashyakha.json, from the printed edition).",
    "kashshi": "The reports of al-Kashshi's book of men (al-Tusi's selection), each with its chain, under the man it "
               "is about: what the Imams and the companions said of the narrators. Arabic, as the OpenITI corpus has "
               "it; numbered as the edition numbers them.",
    "mustadrak": "Compiled by al-Hakim al-Naysaburi (d. 405): the hadith he held sound by the conditions of al-Bukhari "
                 "and Muslim, or sound in their chain, that the two did not give. Arabic, as the OpenITI corpus has it "
                 "('Ata's edition); numbered as the edition numbers them; al-Hakim's own word on each hadith (\"هذا "
                 "حديث صحيح على شرط الشيخين ولم يخرجاه\") kept in its text and as its grade.",
    "sunan-kubra": "Compiled by al-Bayhaqi (d. 458): the hadith of the rulings, chapter by chapter, with his chains and "
                   "his words on them. Arabic, as the OpenITI corpus has it; numbered as the edition numbers them.",
    "musannaf-ibn-abi-shayba": "Compiled by Abu Bakr Ibn Abi Shayba (d. 235): the hadith and the words of the "
                               "Companions and the Followers, chapter by chapter. Arabic, as the OpenITI corpus has "
                               "it; numbered as the edition numbers them.",
    "musannaf-abd-al-razzaq": "Compiled by 'Abd al-Razzaq al-San'ani (d. 211): the hadith and the words of the "
                              "Companions and the Followers, chapter by chapter. Arabic, as the OpenITI corpus has it; "
                              "numbered as the edition numbers them.",
    "ibn-khuzayma": "Compiled by Ibn Khuzayma (d. 311), the hadith he held sound, under his long chapter headings. "
                    "Arabic, as the OpenITI corpus has it (the copy of his grandson Abu Tahir); numbered as the edition "
                    "numbers them; his own words kept in their places.",
    "tabarani-kabir": "Compiled by al-Tabarani (d. 360): the hadith ordered by the Companions who narrate them, each "
                      "under his name. Arabic, as the OpenITI corpus has it; numbered volume:hadith as the edition "
                      "numbers them (its volumes 13-16 and 21 are lost).",
}

# ------------------------------------------------------------------ hadith-kg (CC BY 4.0: tier A)
# 2026-12-20 ("diğerlerinde olup bizde olmayan tüm özellikleri … hadith-kg'nin lisansı ne ise oradan gidelim"): the
# hadith books of hadith-kg (huggingface.co/datasets/emadjumaah/hadith-kg, CC BY 4.0 — 425 collections; its categories
# 1-7, the sahih and mustakhraj books, sunan and muwatta's, musnads, musannafs, mu'jams and mashyakhas, ajza' and
# fawa'id, amali) that isnady-data did not have. The text as hadith-kg gives it, each hadith under its number in the
# source and the page of the printed edition named for its book; marfu' hadith and the words of the Companions and
# the Followers alike, each marked (type). Left out: the books isnady-data already has from its own sources, Musnad
# Zayd (Zaydi) and Musnad al-Rabi' (Ibadi), which neither road of isnady holds yet, and Sahifat Hammam (a written
# source, sahifa/). hadith-kg's grades, meaning groups and subject tree are not taken here (their own step).
HKG_URL = "https://huggingface.co/datasets/emadjumaah/hadith-kg"
HKG_ORIGIN = {"name": "hadith-kg (emadjumaah)", "url": HKG_URL}
HKG_LICENSE = "CC-BY-4.0"
HKG_TYPE = {0: "qudsi", 1: "marfu", 2: "mawquf", 3: "maqtu"}
HKG = {   # hadith-kg book id: (key, code, title, Arabic title, compiler, death year, publisher, printing)
    11: ('ibn-hibban', 'HIB', 'Sahih Ibn Hibban', 'صحيح ابن حبان', 'Ibn Hibban', 354, 'مؤسسة الرسالة', 'الثانية'),
    13: ('abu-awana', 'AWN', "Mustakhraj Abi 'Awana", 'مستخرج أبي عوانة', "Abu 'Awana al-Isfarayini", 316, 'دار المعرفة', 'الأولى'),
    14: ('mustakhraj-abu-nuaym', 'NUM', "al-Musnad al-Mustakhraj 'ala Sahih Muslim — Abu Nu'aym", 'المسند المستخرج على صحيح مسلم لأبي نعيم', "Abu Nu'aym al-Isbahani", 430, 'الكتب العلمية', 'الأولى'),
    15: ('mukhtara', 'MKH', "al-Ahadith al-Mukhtara — al-Diya' al-Maqdisi", 'الأحاديث المختارة', "al-Diya' al-Maqdisi", 643, 'على نفقة المحقق', 'الأولى'),
    16: ('mukhtasar-ahkam', 'MAT', "Mukhtasar al-Ahkam (Mustakhraj 'ala Jami' al-Tirmidhi) — al-Tusi", 'مختصر الأحكام المستخرج على جامع الترمذي', "Abu 'Ali al-Tusi", 312, '', ''),
    17: ('nasai-kubra', 'NSK', "al-Sunan al-Kubra — al-Nasa'i", 'السنن الكبرى للنسائي', "al-Nasa'i", 303, 'دار الكتب العلمية', 'الأولى'),
    18: ('said-ibn-mansur', 'SMN', "Sunan Sa'id ibn Mansur", 'سنن سعيد بن منصور', "Sa'id ibn Mansur", 220, 'دار العصيمي', 'الأولى'),
    19: ('ibn-al-jarud', 'JRD', 'al-Muntaqa — Ibn al-Jarud', 'المنتقى من السنن المسندة', 'Ibn al-Jarud al-Naysaburi', 307, 'مؤسسة الكتاب الثقافية', 'الأولى'),
    20: ('daraqutni', 'DRQ', 'Sunan al-Daraqutni', 'سنن الدارقطني', 'al-Daraqutni', 385, 'الفكر', 'الأولى'),
    21: ('bayhaqi-saghir', 'BYS', 'al-Sunan al-Saghir — al-Bayhaqi', 'السنن الصغير للبيهقي', 'al-Bayhaqi', 458, 'الكتب العلمية', 'الأولى'),
    23: ('bayhaqi-madkhal', 'BYM', 'al-Madkhal ila al-Sunan al-Kubra — al-Bayhaqi', 'المدخل إلى السنن الكبرى للبيهقي', 'al-Bayhaqi', 458, 'أضواء السلف', 'الثانية'),
    24: ('bayhaqi-marifa', 'BYR', "Ma'rifat al-Sunan wa-l-Athar — al-Bayhaqi", 'معرفة السنن والآثار للبيهقي', 'al-Bayhaqi', 458, 'الكتب العلمية', 'الأولى'),
    25: ('muwatta-shaybani', 'MWS', "al-Muwatta' — riwayat Muhammad ibn al-Hasan al-Shaybani", 'موطأ مالك برواية محمد بن الحسن الشيباني', 'Malik ibn Anas', 179, 'دار إحياء التراث العربي', 'الأولى'),
    26: ('muwatta-abu-musab', 'MWZ', "al-Muwatta' — riwayat Abi Mus'ab al-Zuhri", 'موطأ مالك برواية أبي مصعب الزهري', 'Malik ibn Anas', 179, 'دار الغرب الإسلامي', 'الأولى'),
    27: ('muwatta-ibn-wahb', 'MWW', "al-Muwatta' — 'Abd Allah ibn Wahb", 'موطأ عبد الله بن وهب', "'Abd Allah ibn Wahb", 197, 'دار ابن الجوزي', 'الأولى'),
    28: ('sunan-mathura', 'SNM', "al-Sunan al-Ma'thura — al-Shafi'i (riwayat al-Muzani)", 'السنن المأثورة رواية المزني', "al-Shafi'i", 204, 'دار المعرفة', 'الأولى'),
    29: ('tayalisi', 'TYL', 'Musnad Abi Dawud al-Tayalisi', 'مسند أبي داود الطيالسي', 'Abu Dawud al-Tayalisi', 204, 'دار هجر للنشر والتوزيع', 'الأولى'),
    30: ('ibn-rahawayh', 'RHW', 'Musnad Ishaq ibn Rahawayh', 'مسند إسحاق بن راهويه', 'Ishaq ibn Rahawayh', 238, 'مكتبة الإيمان', 'الأولى'),
    31: ('humaydi', 'HMD', 'Musnad al-Humaydi', 'مسند الحميدي', "'Abd Allah ibn al-Zubayr al-Humaydi", 219, 'دار عالم الكتب / ابن تيمية', 'الأولى'),
    32: ('ibn-al-jad', 'JAD', "Musnad Ibn al-Ja'd", 'مسند ابن الجعد', "'Ali ibn al-Ja'd al-Jawhari", 230, 'مؤسسة نادر', 'الأولى'),
    33: ('musnad-shafii', 'MSF', "Musnad al-Shafi'i", 'مسند الشافعي', "al-Shafi'i", 204, 'دار الكتب العلمية', 'الأولى'),
    34: ('musnad-ibn-abi-shayba', 'MIS', 'Musnad Ibn Abi Shayba', 'مسند ابن أبي شيبة', 'Ibn Abi Shayba', 235, 'دار الوطن', 'الأولى'),
    35: ('bazzar', 'BZR', 'al-Bahr al-Zakhkhar (Musnad al-Bazzar)', 'البحر الزخار بمسند البزار', 'Abu Bakr al-Bazzar', 292, 'مكتبة العلوم والحكم', 'الأولى'),
    36: ('bazzar-10-13', 'BZX', 'al-Bahr al-Zakhkhar (Musnad al-Bazzar), volumes 10-13', 'البحر الزخار بمسند البزار 10-13', 'Abu Bakr al-Bazzar', 292, 'مكتبة العلوم والحكم', 'الأولى'),
    37: ('abu-yala', 'YLA', "Musnad Abi Ya'la al-Mawsili", 'مسند أبي يعلى الموصلي', "Abu Ya'la al-Mawsili", 307, 'الثقافة العربية', 'الثانية'),
    38: ('ruyani', 'RYN', 'Musnad al-Ruyani', 'مسند الروياني', 'Muhammad ibn Harun al-Ruyani', 307, 'مؤسسة قرطبة', 'الأولى'),
    39: ('shashi', 'SHS', 'al-Musnad — al-Haytham ibn Kulayb al-Shashi', 'المسند للشاشي', 'al-Haytham ibn Kulayb al-Shashi', 335, 'مكتبة العلوم والحكم', 'الأولى'),
    40: ('matalib-aliya', 'MTL', "al-Matalib al-'Aliya — Ibn Hajar", 'المطالب العالية بزوائد المسانيد الثمانية لابن حجر', "Ibn Hajar al-'Asqalani", 852, 'العاصمة-الغيث', 'الأولى'),
    41: ('ithaf-khiyara', 'ITH', 'Ithaf al-Khiyara al-Mahara — al-Busiri', 'إتحاف الخيرة المهرة بزوائد المسانيد العشرة', 'al-Busiri', 840, 'الرشد', 'الأولى'),
    42: ('bughyat-al-bahith', 'BGH', "Bughyat al-Bahith 'an Zawa'id Musnad al-Harith — al-Haythami", 'بغية الباحث عن زوائد مسند الحارث', 'Nur al-Din al-Haythami', 807, 'الطلائع', 'الأولى'),
    43: ('musnad-sarraj', 'SRJ', 'Musnad al-Sarraj', 'مسند السراج', 'Muhammad ibn Ishaq al-Sarraj', 313, 'إدارة العلوم الأثرية', 'الأولى'),
    44: ('musnad-aisha', 'AIS', "Musnad 'A'isha — Ibn Abi Dawud", 'مسند عائشة لابن أبي داود', 'Ibn Abi Dawud al-Sijistani', 316, 'دار الأقصى', 'الأولى'),
    45: ('musnad-shamiyyin', 'TSH', 'Musnad al-Shamiyyin — al-Tabarani', 'مسند الشاميين للطبراني', 'al-Tabarani', 360, 'مؤسسة الرسالة', 'الأولى'),
    46: ('musnad-muwatta-jawhari', 'JWM', "Musnad al-Muwatta' — al-Jawhari", 'مسند الموطأ للجوهري', "al-Hasan ibn 'Ali al-Jawhari", 381, 'دار الغرب الإسلامي', 'الأولى'),
    47: ('abu-hanifa-haskafi', 'AHN', 'Musnad Abi Hanifa (riwayat al-Haskafi)', 'مسند أبي حنيفة رواية الحصكفي', 'Abu Hanifa', 150, 'الآداب', 'الأولى'),
    48: ('musnad-shihab', 'QDI', "Musnad al-Shihab — al-Quda'i", 'مسند الشهاب', "al-Shihab al-Quda'i", 454, 'الرسالة', 'الثانية'),
    49: ('musnad-ibn-mubarak', 'MBR', "Musnad 'Abd Allah ibn al-Mubarak", 'مسند عبد الله بن المبارك', "'Abd Allah ibn al-Mubarak", 180, 'مكتبة المعارف', 'الأولى'),
    50: ('abu-hanifa-abu-nuaym', 'AHU', "Musnad Abi Hanifa (riwayat Abi Nu'aym)", 'مسند أبي حنيفة رواية أبي نعيم', 'Abu Hanifa', 150, 'مكتبة الكوثر', 'الأولى'),
    51: ('musnad-saad', 'DWQ', "Musnad Sa'd ibn Abi Waqqas — al-Dawraqi", 'مسند سعد بن أبي وقاص للدورقي', 'Ahmad ibn Ibrahim al-Dawraqi', 246, 'دار البشائر الإسلامية', 'الأولى'),
    52: ('abd-ibn-humayd', 'ABH', "Musnad 'Abd ibn Humayd", 'مسند عبد بن حميد', "'Abd ibn Humayd", 249, 'مكتبة السنة', 'الأولى'),
    53: ('musnad-ibn-umar', 'TRS', "Musnad 'Abd Allah ibn 'Umar — Abu Umayya al-Tarsusi", 'مسند عبد الله بن عمر للطرسوسي', 'Abu Umayya al-Tarsusi', 273, 'دار النفائس', 'الأولى'),
    54: ('musnad-abu-bakr', 'MRZ', 'Musnad Abi Bakr al-Siddiq — al-Marwazi', 'مسند أبي بكر الصديق للمروزي', "Ahmad ibn 'Ali al-Marwazi", 292, 'المكتب الإسلامي', 'الأولى'),
    57: ('musnad-shafii-sanjar', 'SNJ', "Musnad al-Shafi'i (tartib Sanjar)", 'مسند الإمام الشافعي ( ترتيب سنجر)', 'al-Amir Sanjar', 745, 'دار غراس', 'الأولى'),
    58: ('maqsad-ali', 'MQS', "al-Maqsad al-'Ali fi Zawa'id Abi Ya'la — al-Haythami", 'المقصد العلي في زوائد أبي يعلى الموصلي جزء', 'Nur al-Din al-Haythami', 807, '', ''),
    59: ('kashf-al-astar', 'KSF', "Kashf al-Astar 'an Zawa'id al-Bazzar — al-Haythami", 'كشف الأستار', 'Nur al-Din al-Haythami', 807, '', ''),
    60: ('musnad-uqba', 'UQB', "Musnad 'Uqba ibn 'Amir — Ibn Qutlubugha", 'مسند عقبة بن عامر', 'Qasim ibn Qutlubugha', 879, '', ''),
    63: ('jami-mamar', 'MAM', "al-Jami' — Ma'mar ibn Rashid", 'الجامع لمعمر بن راشد', "Ma'mar ibn Rashid", 154, 'المكتب الإسلامي', 'الثانية'),
    64: ('jami-ibn-wahb', 'JWH', "al-Jami' fi al-Hadith — Ibn Wahb", 'الجامع في الحديث لابن وهب', "'Abd Allah ibn Wahb", 197, 'دار ابن الجوزي', 'الأولى'),
    65: ('tabarani-saghir', 'TBS', "al-Mu'jam al-Saghir — al-Tabarani", 'المعجم الصغير للطبراني', 'al-Tabarani', 360, 'دار الكتب العلمية / مكتبة المعارف بالرياض', 'الأولى'),
    66: ('tabarani-awsat', 'TBA', "al-Mu'jam al-Awsat — al-Tabarani", 'المعجم الأوسط للطبراني', 'al-Tabarani', 360, 'دار الحرمين', 'الأولى'),
    68: ('mashyakha-ibn-tahman', 'THM', 'Mashyakhat Ibn Tahman', 'مشيخة ابن طهمان', 'Ibrahim ibn Tahman', 163, 'عالم الكتب للنشر والتوزيع / مجمع اللغة العربية', 'الأولى'),
    69: ('mujam-abu-yala', 'YLM', "Mu'jam Abi Ya'la", 'معجم أبي يعلى الموصلي', "Abu Ya'la al-Mawsili", 307, 'ادارة العلوم الأثرية', 'الأولى'),
    70: ('mujam-ibn-al-arabi', 'ARB', "Mu'jam Ibn al-A'rabi", 'معجم ابن الأعرابي', "Ibn al-A'rabi", 340, 'مكتبة الكوثر / دار الكتب العلمية', 'الأولى'),
    71: ('mujam-ibn-qani', 'QNI', "Mu'jam al-Sahaba — Ibn Qani'", 'معجم الصحابة لابن قانع', "Ibn Qani' al-Baghdadi", 351, 'نزار مصطفى الباز', 'الأولى'),
    72: ('mujam-ismaili', 'ISM', "Mu'jam Asami Shuyukh Abi Bakr al-Isma'ili", 'معجم أسامي شيوخ أبي بكر الإسماعيلي', "Abu Bakr al-Isma'ili", 371, 'العلوم والحكم', 'الأولى'),
    73: ('mujam-ibn-al-muqri', 'MQR', "Mu'jam Ibn al-Muqri'", 'معجم ابن المقرئ', "Abu Bakr ibn al-Muqri'", 381, 'الجامعة الإسلامية (دكتوراة) / مكتبة الرشد', 'الأولى'),
    74: ('mujam-ibn-jumay', 'JMY', "Mu'jam al-Shuyukh — Ibn Jumay' al-Saydawi", 'معجم الشيوخ لابن جميع الصيداوي', "Ibn Jumay' al-Saydawi", 402, 'مؤسسة الرسالة ,\u200fدار الإيمان', 'الأولى'),
    75: ('mashyakha-shuhda', 'SHD', "al-'Umda min al-Fawa'id (Mashyakhat Shuhda)", 'العمدة من الفوائد والآثار الصحاح في مشيخة شهدة', 'Shuhda bint Ahmad al-Dinawari', 574, 'مكتبة الخانجي', 'الأولى'),
    76: ('mashyakha-razi', 'RZI', 'Mashyakhat Muhammad al-Razi Ibn al-Hattab — al-Silafi', 'مشيخة محمد الرازي ابن الحطاب', 'Abu Tahir al-Silafi', 576, 'دار الهجرة', 'الأولى'),
    77: ('mujam-al-safar', 'SFR', "Mu'jam al-Safar — al-Silafi", 'معجم السفر للسلفي', 'Abu Tahir al-Silafi', 576, 'الفكر', 'الأولى'),
    78: ('mujam-mukhtass', 'DMK', "al-Mu'jam al-Mukhtass bi-l-Muhaddithin — al-Dhahabi", 'المعجم المختص بالمحدثين الذهبي', 'al-Dhahabi', 748, 'مكتبة الصديق', 'الأولى'),
    79: ('mujam-ibn-al-samani', 'SMA', "al-Muntakhab min Mu'jam Shuyukh Ibn al-Sam'ani", 'المنتخب من معجم شيوخ ابن السمعاني', "Ibn al-Sam'ani", 562, 'دار عالم الكتب', 'الأولى'),
    80: ('mujam-sadafi', 'SDF', "Mu'jam Ashab al-Qadi Abi 'Ali al-Sadafi — Ibn al-Abbar", 'معجم أصحاب القاضي أبي علي الصدفي', "Ibn al-Abbar al-Quda'i", 658, 'دار الكتاب المصري واللبناني', 'الأولى'),
    81: ('mashyakha-ibn-jamaa', 'JMA', "Mashyakhat Ibn Jama'a", 'مشيخة ابن جماعة', "Ibn Jama'a", 739, 'دار العرب الإسلامي', 'الأولى'),
    82: ('mashyakha-ibn-al-bukhari', 'IBB', 'Mashyakhat Ibn al-Bukhari', 'مشيخة ابن البخاري', 'Ahmad ibn Muhammad al-Zahiri', 696, '', ''),
    83: ('mujam-dhahabi', 'DMQ', "Mu'jam al-Shuyukh al-Kabir — al-Dhahabi", 'معجم الشيوخ الكبير للذهبي', 'al-Dhahabi', 748, '', ''),
    84: ('mujam-subki', 'SBK', "Mu'jam al-Shuyukh — Taj al-Din al-Subki", 'معجم الشيوخ لتاج الدين السبكي', 'Taj al-Din al-Subki', 771, '', ''),
    86: ('hadith-ismail-ibn-jafar', 'IJF', "Hadith Isma'il ibn Ja'far", 'حديث إسماعيل بن جعفر', "Isma'il ibn Ja'far", 180, 'مكتبة الرشد', 'الأولى'),
    87: ('juz-abi-al-jahm', 'AJH', "Juz' Abi al-Jahm", 'جزء أبي جهم البغدادي', 'Abu al-Jahm al-Baghdadi', 228, 'مكتبة الرشد', 'الأولى'),
    88: ('hadith-ibn-main', 'IMN', "Hadith Yahya ibn Ma'in (riwayat al-Marwazi)", 'حديث يحيى بن معين رواية أبي بكر المروزي', "Yahya ibn Ma'in", 233, 'مكتبة الرشد', 'الأولى'),
    89: ('juz-luwayn', 'LWN', "Juz' Luwayn al-Missisi", 'جزء من حديث لوين المصيصي', 'Muhammad ibn Sulayman Luwayn', 246, 'مكتبة الرشد', 'الأولى'),
    90: ('hadith-hisham-ibn-ammar', 'HAM', "Hadith Hisham ibn 'Ammar", 'حديث هشام بن عمار', "Hisham ibn 'Ammar", 245, 'دار إشبيلية للنشر والتوزيع', 'الأولى'),
    91: ('juz-hanbal', 'HNB', "Juz' Hanbal ibn Ishaq", 'جزء حنبل بن إسحاق', 'Hanbal ibn Ishaq', 273, 'الرشد', 'الأولى'),
    92: ('awail-ibn-abi-asim', 'AWA', "al-Awa'il — Ibn Abi 'Asim", 'الأوائل لابن أبي عاصم', "Ibn Abi 'Asim", 287, 'المكتب الإسلامي', 'الأولى'),
    93: ('mafarid-abu-yala', 'MFR', "al-Mafarid 'an Rasul Allah — Abu Ya'la", 'المفاريد عن رسول الله صلى الله عليه وسلم لأبي يعلى الموصلي', "Abu Ya'la al-Mawsili", 307, 'مكتبة دار الأقصى', 'الأولى'),
    94: ('fawaid-ibn-al-bakhtari-11', 'BKA', "Fawa'id Ibn al-Bakhtari (juz' 11)", 'الجزء الحادي عشر من فوائد ابن البختري', "Abu Ja'far ibn al-Bakhtari", 339, 'البشائر الإسلامية', 'الأولى'),
    95: ('hadith-ibn-al-bakhtari-4', 'BKB', "Hadith Ibn al-Bakhtari (juz' 4)", 'الجزء الرابع من حديث ابن البختري', "Abu Ja'far ibn al-Bakhtari", 339, 'البشائر الإسلامية', 'الأولى'),
    96: ('amali-ibn-al-bakhtari', 'BKC', 'Six Majalis of the Amali of Ibn al-Bakhtari', 'جزء فيه ستة مجالس من أمالي ابن البختري', "Abu Ja'far ibn al-Bakhtari", 339, 'البشائر الإسلامية', 'الأولى'),
    97: ('fawaid-fakihi', 'FKH', "Fawa'id Abi Muhammad al-Fakihi", 'فوائد أبي محمد الفاكهي', 'al-Fakihi', 353, 'مكتبة الرشد', 'الأولى'),
    98: ('ghaylaniyyat', 'GHY', "al-Ghaylaniyyat — Abu Bakr al-Shafi'i", 'الفوائد الشهير بالغيلانيات لأبي بكر الشافعي', "Abu Bakr al-Shafi'i", 354, 'أضواء السلف / دار ابن الجوزي', 'الأولى'),
    99: ('turuq-man-kadhaba', 'MKD', "Turuq Hadith Man Kadhaba 'Alayya — al-Tabarani", 'طرق حديث من كذب علي متعمدا للطبراني', 'al-Tabarani', 360, 'المكتب الإسلامي / دار عمار', 'الأولى'),
    100: ('juz-alf-dinar', 'ALF', "Juz' al-Alf Dinar — al-Qati'i", 'جزء الألف دينار للقطيعي', "Abu Bakr al-Qati'i", 368, 'دار النفائس', 'الأولى'),
    101: ('abu-al-zubayr', 'AZB', "Juz' ma rawahu Abu al-Zubayr 'an ghayr Jabir — Abu al-Shaykh", 'جزء ما رواه أبي الزبير عن غير جابر', 'Abu al-Shaykh al-Isbahani', 369, 'مكتبة الرشد-شركة الرياض', 'الأولى'),
    102: ('fawaid-ibn-hayyan', 'FHY', "Fawa'id Ibn Hayyan — Abu al-Shaykh", 'فوائد ابن حيان', 'Abu al-Shaykh al-Isbahani', 369, 'الرشد', 'الأولى'),
    103: ('gharaib-malik', 'GML', "Ghara'ib Malik ibn Anas — Ibn al-Muzaffar", 'غرائب مالك بن أنس', 'Muhammad ibn al-Muzaffar', 379, 'الغرب الإسلامي', 'الأولى'),
    104: ('hadith-abi-al-fadl-zuhri', 'ZHR', 'Hadith Abi al-Fadl al-Zuhri', 'حديث أبي الفضل الزهري', "al-Hasan ibn 'Ali al-Jawhari", 381, 'أضواء السلف', 'الأولى'),
    105: ('fawaid-harbi', 'HRB', "al-Fawa'id al-Muntaqat 'an al-Shuyukh al-'Awali — al-Harbi", 'الفوائد المنتقاة عن الشيوخ العوالي للحربي', "'Ali ibn 'Umar al-Harbi", 386, 'الوطن', 'الأولى'),
    106: ('juz-abi-al-tahir', 'ATH', "Juz' Abi al-Tahir al-Dhuhli", 'جزء أبي الطاهر', 'Abu al-Tahir al-Dhuhli', 393, 'دار الخلفاء للكتاب الإسلامي', 'الأولى'),
    107: ('ibn-marduyah-tabarani', 'MRD', "Juz' Ibn Marduyah min Hadith al-Tabarani", 'جزء فيه ما انتقى ابن مردويه على أبي القاسم الطبراني لابن مردويه', 'Ibn Marduyah', 410, 'مكتبة أضواء السلف', 'الأولى'),
    108: ('arbain-malini', 'MLN', "al-Arba'un fi Shuyukh al-Sufiyya — al-Malini", 'الأربعون في شيوخ الصوفية للماليني', 'Ahmad ibn Muhammad al-Malini', 412, 'دار البشائر الإسلامية', 'الأولى'),
    109: ('fawaid-tammam', 'TMM', "Fawa'id Tammam al-Razi", 'فوائد تمام الرازي', 'Tammam ibn Muhammad al-Razi', 414, 'مكتبة الرشد', 'الأولى'),
    110: ('fawaid-al-iraqiyyin', 'NQS', "Fawa'id al-'Iraqiyyin — al-Naqqash", 'فوائد العراقيين للنقاش', "'Ali ibn 'Amr al-Naqqash", 414, 'مكتبة القرآن', 'الأولى'),
    111: ('arbain-bayhaqi', 'BYA', "al-Arba'un al-Sughra — al-Bayhaqi", 'الأربعون الصغرى للبيهقي', 'al-Bayhaqi', 458, 'دار الكتب العلمية', 'الأولى'),
    112: ('mihrawaniyyat', 'MHR', 'al-Mihrawaniyyat', 'المهروانيات والفوائد المنتخبة الصحاح والغرائب ليوسف بن محمد', 'Yusuf ibn Muhammad al-Mihrawani', 468, 'مكتبة التوعية الإسلامية', 'الأولى'),
    113: ('arbain-ibn-al-mufaddal', 'MFD', "al-Arba'un al-Murattaba 'ala Tabaqat al-Arba'in — Ibn al-Mufaddal", 'الأربعين المرتبة على طبقات الأربعين لابن المفضل المقدسي', "'Ali ibn al-Mufaddal al-Maqdisi", 611, 'أضواء السلف', 'الأولى'),
    114: ('juz-ibn-al-muqri', 'MQJ', "Juz' min Hadith Abi Bakr ibn al-Muqri'", 'جزء من حديث أبي بكر بن المقرئ', "Muhammad ibn 'Abd al-Rahman al-Muqri'", 618, 'مكتبة العبيكان', 'الأولى'),
    115: ('awali-malik-ibn-al-hajib', 'AMH', "'Awali Malik — riwayat Ibn al-Hajib", 'عوالي مالك بن أنس رواية ابن الحاجب', "'Umar ibn al-Hajib al-Amini", 630, 'الغرب الإسلامي', 'الأولى'),
    116: ('awali-malik-abu-ahmad', 'AMK', "'Awali Malik — Abu Ahmad al-Hakim", 'عوالي مالك بن أنس لأبي أحمد الحاكم', 'Abu Ahmad al-Hakim', 378, 'الغرب الإسلامي', 'الأولى'),
    117: ('awail-abu-aruba', 'AAR', "al-Awa'il — Abu 'Aruba al-Harrani", 'الأوائل', "Abu 'Aruba al-Harrani", 318, 'ابن حزم', 'الأولى'),
    118: ('nuskhat-ibrahim-ibn-sad', 'IBS', "Juz' min Nuskhat Ibrahim ibn Sa'd", 'جزء من نسخة إبراهيم بن سعد', "'Abd al-Wahhab ibn Manda", 475, 'دار الكتب العلمية', 'الأولى'),
    119: ('fawaid-ibn-bishran', 'BSF', "Fawa'id Ibn Bishran (juz' 1-2)", 'الجزء الأول والثاني من فوائد ابن بشران', 'Abu al-Husayn ibn Bishran', 415, 'دار الكتب العلمية', 'الأولى'),
    120: ('athar-atima', 'ATM', "al-Athar al-Marwiyya fi al-At'ima al-Sariyya — Ibn Bashkuwal", 'الآثار المروية في الأطعمة العطرية', 'Ibn Bashkuwal', 578, 'أضواء السلف', 'الأولى'),
    121: ('arbain-musawat', 'MSW', "al-Arba'un min al-Musawat — Ibn 'Asakir", 'الأربعون حديثا من المساواة', "Ibn 'Asakir al-Dimashqi", 571, 'مطابع الحميضي', 'الأولى'),
    122: ('tuyuriyyat', 'TYR', 'al-Tuyuriyyat', 'الطيوريات', 'Abu al-Hasan al-Tuyuri', 500, 'أضواء السلف', 'الأولى'),
    123: ('juz-ibn-ism', 'ISA', "Juz' Abi al-'Abbas ibn 'Ism", 'جزء أبي العباس بن عصم', "Abu al-'Abbas ibn 'Ism", 405, 'مكتبة أهل الأثر - دار غراس', 'الثانية'),
    124: ('juz-ibn-rashiq', 'RSQ', "Juz' al-Hasan ibn Rashiq", 'جزء الحسن بن رشيق', 'al-Hasan ibn Rashiq', 370, 'مكتبة أهل الأثر - دار غراس', 'الثانية'),
    125: ('fawaid-ibn-akhi-mimi', 'MIM', "Fawa'id Ibn Akhi Mimi al-Daqqaq", 'فوائد ابن أخي ميمي الدقاق', 'Ibn Akhi Mimi al-Daqqaq', 390, 'دار أضواء السلف', 'الأولى'),
    126: ('ahadith-affan', 'AFN', "Ahadith 'Affan ibn Muslim", 'أحاديث عفان بن مسلم', "'Affan ibn Muslim al-Saffar", 219, 'دار الحديث', 'الأولى'),
    127: ('juz-sadan', 'SDN', "Juz' Sa'dan ibn Nasr", 'جزء أبي عثمان سعدان بن نصر بن منصور المخرمي', "Sa'dan ibn Nasr al-Mukharrimi", 265, '', ''),
    128: ('musnad-abu-hurayra-2', 'AHR', "Musnad Abi Hurayra (juz' 2) — Ibrahim ibn Harb", 'الجزء الثاني من مسند أبي هريرة', "Ibrahim ibn Harb al-'Askari", 282, '', ''),
    129: ('ahadith-miia-ibn-tulun', 'TLN', "al-Ahadith al-Mi'a — Ibn Tulun", 'الأحاديث المائة للحافظ العلامة محمد بن علي بن طولون', "Muhammad ibn 'Ali ibn Tulun", 953, '', ''),
    130: ('bughyat-al-multamis', 'ALA', "Bughyat al-Multamis — al-'Ala'i", 'بغية الملتمس', "al-'Ala'i", 761, 'عالم الكتب', 'الأولى'),
    131: ('nazm-al-laali', 'NZM', "Nazm al-La'ali bi-l-Mi'a al-'Awali — Ibn Hajar", 'نظم الآلي بالمائة العوالي', "Ibn Hajar al-'Asqalani", 852, '', ''),
    132: ('amali-abd-al-razzaq', 'ARA', "al-Amali fi Athar al-Sahaba — 'Abd al-Razzaq", 'الأمالي في آثار الصحابة لعبد الرزاق الصنعاني', "'Abd al-Razzaq al-San'ani", 211, 'مكتبة القرآن', 'الأولى'),
    133: ('amali-abi-ishaq', 'AIH', 'Amali Abi Ishaq al-Hashimi', 'أمالي أبي إسحاق', "Ibrahim ibn 'Abd al-Samad al-Hashimi", 325, 'مكتبة الرشد', 'الأولى'),
    134: ('amali-mahamili', 'MHM', "Amali al-Mahamili (riwayat Ibn Yahya al-Bayyi')", 'أمالي المحاملي رواية ابن يحيى البيع', "al-Husayn ibn Isma'il al-Mahamili", 330, 'المكتبة الإسلامية , دار ابن القيم', 'الأولى'),
    136: ('amali-ibn-samun', 'SMU', "Amali Ibn Sam'un al-Wa'iz", 'أمالي ابن سمعون الواعظ', "Ibn Sam'un al-Wa'iz", 387, 'دار البشائر الإسلامية', 'الأولى'),
    137: ('amali-ibn-bishran', 'BSA', 'Amali Ibn Bishran', 'أمالي ابن بشران', 'Abu al-Qasim ibn Bishran', 430, 'دار الوطن', 'الأولى'),
    139: ('amali-ibn-bishran-2', 'BSB', 'Amali Ibn Bishran (other majalis)', 'أمالي ابن بشران ( مجالس أخرى )', "'Abd al-Malik ibn Bishran", 431, 'دار الوطن', 'الأولى'),
    140: ('amali-ibn-manda', 'MND', 'Majalis min Amali Ibn Manda', 'مجالس من أمالي أبي عبد الله بن منده', "Abu 'Abd Allah ibn Manda", 395, '', ''),
}


# ------------------------------------------------------------------ OpenITI rijal (licence not stated there: C)
TAQRIB_URL = (f"{RAW}/OpenITI/0875AH/master/data/0852IbnHajarCasqalani/0852IbnHajarCasqalani.TaqribTahdhib/"
              "0852IbnHajarCasqalani.TaqribTahdhib.JK000121-ara1.completed")
NAJASHI_URL = f"{RAW}/OpenITI/0450AH/master/data/0450Najashi/0450Najashi.Rijal/0450Najashi.Rijal.Shia002931-ara1.mARkdown"
OPENITI_ORIGIN = {"name": "OpenITI corpus", "url": "https://github.com/OpenITI"}


# ================================================================== entries
def fawaz(key: str, location: str, fallback: bool) -> dict:
    title, ar, langs, n = FAWAZ[key]
    codes = langs.split()
    e = {"id": key, "aliases": [f"fawaz-{key}"], "title": title, "title_ar": ar, "kind": "hadith",
         "tradition": "sunni", "format": "fawazahmed0", "location": location, "book": key, "languages": codes,
         "license": "Unlicense", "source_name": "fawazahmed0/hadith-api", "source_key": "fawazahmed0-hadith-api",
         "origin": FAWAZ_ORIGIN, "hadith": n,
         "description": f"Arabic text and translations ({', '.join(LANGUAGE_NAMES[c] for c in codes)}); grades by "
                        "scholar where the source gives them (al-Albani, Shu'ayb al-Arna'ut, Zubair 'Ali Za'i …)."}
    if fallback:
        e["fallback"] = {"format": "fawazahmed0", "location": FAWAZ_INDEX}
    return e


def ohd_file(key: str) -> str:
    _t, _a, _folder, stem, sharh = OHD[key]
    return f"{stem}_ahadith_mushakkala{'_mufassala' if sharh else ''}.utf8.csv"


def ohd(key: str, location: str | None, suffix: str, fallback: bool) -> dict:
    title, ar, folder, stem, sharh = OHD[key]
    origin_file = f"{OHD_URL}/{folder}/{ohd_file(key)}"
    texts = [{"field": "#1", "language": "Arabic"}]
    if sharh:
        texts.append({"field": "#2", "language": "Arabic", "name": "Commentary", "comments": "Commentary (tafsil)"})
    e = {"id": f"{key}{suffix}", "title": title + (" — Open Hadith Data" if suffix else ""), "title_ar": ar,
         "kind": "hadith", "tradition": "sunni", "format": "table", "location": location or origin_file,
         "book": f"{key}{suffix}", "mapping": {"type": "csv", "header": False, "number": "#0", "texts": texts},
         "license": "ODbL-1.0", "source_name": "Open Hadith Data", "source_key": "open-hadith-data",
         "origin": OHD_ORIGIN,
         "description": "Arabic with full diacritics" + (" and a commentary (tafsil) of every hadith" if sharh else "")
                        + "; numbered as in the Sakhr / al-Islam edition. Open Database License: credit the "
                          "Open Hadith Data project; a database made from it stays under the ODbL."}
    if fallback:
        e["fallback"] = {"format": "table", "location": origin_file}
    return e


def hj(key: str, suffix: str) -> dict:
    title, ar, path = HJ[key]
    return {"id": f"{key}{suffix}", "title": title + (" — sunnah.com (hadith-json)" if suffix else ""), "title_ar": ar,
            "kind": "hadith", "tradition": "sunni", "format": "table", "location": f"{HJ_URL}/{path}.json",
            "book": f"{key}{suffix}", "mapping": HJ_MAPPING, "license": None, "source_name": "hadith-json (sunnah.com)",
            "source_key": "hadith-json", "origin": HJ_ORIGIN,
            "description": "Arabic and the sunnah.com English translation, by chapter. No licence is given, so it is "
                           "read from its author's repository and kept on this computer only."}


def lk(key: str) -> dict:
    title, ar, folder, first, last = LK[key]
    return {"id": f"{key}-lk", "title": f"{title} — LK corpus", "title_ar": ar, "kind": "hadith", "tradition": "sunni",
            "format": "table", "location": f"{LK_URL}/{folder}/Chapter{first}.csv",
            "parts": [f"{LK_URL}/{folder}/Chapter{c}.csv" for c in range(first, last + 1)],
            "book": f"{key}-lk", "mapping": LK_MAPPING, "license": None, "source_name": "LK Hadith Corpus",
            "source_key": "lk-hadith-corpus", "origin": LK_ORIGIN,
            "description": "Arabic and English in parallel, each hadith with its isnad and matn marked apart (al-Bukhari "
                           "checked by hand, the others by a segmenter, 92% accurate), and its grade. Cite: Altammami, "
                           "Atwell & Alsalka, The Arabic–English Parallel Corpus of Authentic Hadith (2019)."}


def hds(key: str) -> dict:
    title, ar, file = HDS[key]
    return {"id": f"{key}-hds", "title": f"{title} — Hadith-Data-Sets", "title_ar": ar, "kind": "hadith",
            "tradition": "sunni", "format": "table", "location": f"{HDS_URL}/{file}", "book": f"{key}-hds",
            "mapping": HDS_MAPPING, "license": None, "source_name": "Hadith-Data-Sets", "source_key": "hadith-data-sets",
            "origin": HDS_ORIGIN,
            "description": "Arabic with diacritics, one hadith per row, numbered in order (the nine books: 62,169 hadith)."}


def hf(key: str) -> dict:
    title, ar, file = HF[key]
    return {"id": f"{key}-hf", "title": f"{title} — Hugging Face", "title_ar": ar, "kind": "hadith",
            "tradition": "sunni", "format": "table", "location": f"{HF_URL}/{file}", "book": f"{key}-hf",
            "mapping": HF_MAPPING, "license": "MIT (as declared; text from sunnah.com)",
            "source_name": "meeAtif/hadith_datasets", "source_key": "hf-meeatif-hadith", "origin": HF_ORIGIN,
            "description": "Arabic, English, chapter titles in both and the sunnah.com grade, from the Hugging Face "
                           "dataset meeAtif/hadith_datasets."}


def tq(key: str) -> dict:
    title, ar, compiler, files = TQ[key]
    parts = ([{"location": f"{TQ_URL}/{f}.json", "volume": i} for i, f in enumerate(files, 1)] if len(files) > 1
             else [f"{TQ_URL}/{files[0]}.json"])
    return {"id": key, "title": title, "title_ar": ar, "kind": "hadith", "tradition": "shia", "format": "table",
            "location": f"{TQ_URL}/{files[0]}.json", "parts": parts, "book": key, "mapping": TQ_MAPPING,
            "license": None, "source_name": "Thaqalayn", "source_key": "thaqalayn", "origin": TQ_ORIGIN,
            "description": f"Compiled by {compiler}. Arabic and English from thaqalayn.net"
                           + (", with the grades of al-Majlisi (Mir'at al-'Uqul) and al-Behbudi (Sahih al-Kafi)"
                              if key == "kafi" else "")
                           + (f"; {len(files)} volumes, numbered volume:hadith" if len(files) > 1 else "")
                           + ". No licence is given, so it is read from its origin and kept on this computer only."}


def rijal() -> list[dict]:
    return [
        {"id": "taqrib", "title": "Taqrib al-Tahdhib — Ibn Hajar al-'Asqalani", "title_ar": "تقريب التهذيب",
         "kind": "rijal", "tradition": "sunni", "format": "taqrib", "location": TAQRIB_URL, "license": None,
         "source_name": "Ibn Hajar, Taqrib al-Tahdhib (OpenITI)", "source_key": "openiti-taqrib",
         "origin": OPENITI_ORIGIN,
         "description": "8,824 narrators of the six books with Ibn Hajar's verdict, rank, tabaqa, death year and book "
                        "marks; identifies the narrators in every chain. From the OpenITI corpus (licence not stated "
                        "there, so kept on this computer only)."},
        {"id": "najashi", "title": "Rijal al-Najashi — al-Najashi (Shia)", "title_ar": "رجال النجاشي",
         "kind": "rijal", "tradition": "shia", "format": "najashi", "location": NAJASHI_URL, "license": None,
         "source_name": "al-Najashi, Rijal (OpenITI)", "source_key": "openiti-najashi", "origin": OPENITI_ORIGIN,
         "description": "1,266 authors and narrators with al-Najashi's words, read on the Shia scale (thiqa, praised, "
                        "muwaththaq, weak; creed: Imami, Waqifi, Fathi, Zaydi …); readable in Books. From the OpenITI "
                        "corpus (licence not stated there, so kept on this computer only)."},
    ]


# ================================================================== isnady's own repository
# Every book under OUR names, each kind in its folder and each road in its own under it (0.7.3, Bayram: "her bir
# klasörde sunni, shia … klasörleri altında"): hadith/<road>/<book>/, sahifa/<road>/, sira/<road>/, tabaqat/<road>/,
# rijal/<road>/<work>; quran/ is shared by both roads; isnady's own book format
# (isnady-book/1, read by isnady.data.importers.isnady_book). Where each book was first published is said once,
# in the credits of README.md and in each book's "credit" — never in a path or a key.
LANG = {"ara": ("Arabic", "rtl"), "eng": ("English", "ltr"), "tur": ("Turkish", "ltr"), "urd": ("Urdu", "rtl"),
        "ind": ("Indonesian", "ltr"), "ben": ("Bengali", "ltr"), "fra": ("French", "ltr"), "rus": ("Russian", "ltr"),
        "tam": ("Tamil", "ltr")}
COMPILER = {"bukhari": "al-Bukhari (d. 256)", "muslim": "Muslim (d. 261)", "abudawud": "Abu Dawud (d. 275)",
            "tirmidhi": "al-Tirmidhi (d. 279)", "nasai": "al-Nasa'i (d. 303)", "ibnmajah": "Ibn Maja (d. 273)",
            "malik": "Malik (d. 179)", "nawawi": "al-Nawawi (d. 676)", "qudsi": "", "dehlawi": "Shah Waliullah (d. 1176)",
            "ahmad": "Ahmad ibn Hanbal (d. 241)", "darimi": "al-Darimi (d. 255)", "riyad": "al-Nawawi (d. 676)",
            "shamail": "al-Tirmidhi (d. 279)", "bulugh": "Ibn Hajar (d. 852)", "adab": "al-Bukhari (d. 256)",
            "mishkat": "al-Khatib al-Tabrizi (d. 741)"}
CREDIT = {
    "fawaz": "Text and translations: fawazahmed0/hadith-api (The Unlicense).",
    "ohd": "Text: the Open Hadith Data project (ODbL 1.0; contents under the Database Contents License). A database "
           "made from it stays under the ODbL.",
    "hj": "Text and English: sunnah.com, as collected by AhmedBaset/hadith-json.",
    "tq": "Text, English and grades: thaqalayn.net, as collected by MohammedArab1/ThaqalaynAPI.",
    "openiti": "Text: the OpenITI corpus.",
    "hkg": "Text, numbers and pages: hadith-kg by Emad Jumaah (huggingface.co/datasets/emadjumaah/hadith-kg, CC BY 4.0).",
}
OWN_SUNNI = list(FAWAZ) + ["ahmad", "darimi", "riyad", "shamail", "bulugh", "adab", "mishkat"]
GRADERS_FAWAZ = "graded by al-Albani, Shu'ayb al-Arna'ut, Zubair 'Ali Za'i and others where they graded it"


# The folder of each book in isnady-data, and the id it is imported by: the book's full title with its compiler's
# full name — never a bare name ("ahmad"). The short key stays inside the database only (collections.key).
FOLDER = {
    "bukhari": "sahih_al_bukhari", "muslim": "sahih_muslim", "abudawud": "sunan_abi_dawud",
    "tirmidhi": "jami_al_tirmidhi", "nasai": "sunan_al_nasai", "ibnmajah": "sunan_ibn_majah",
    "malik": "muwatta_malik_ibn_anas", "nawawi": "al_arbain_al_nawawiyya", "qudsi": "al_arbain_al_qudsiyya",
    "dehlawi": "al_arbain_shah_waliullah_al_dehlawi", "ahmad": "musnad_ahmad_ibn_hanbal",
    "darimi": "sunan_al_darimi", "riyad": "riyad_al_salihin_al_nawawi",
    "shamail": "al_shamail_al_muhammadiyya_al_tirmidhi", "bulugh": "bulugh_al_maram_ibn_hajar_al_asqalani",
    "adab": "al_adab_al_mufrad_al_bukhari", "mishkat": "mishkat_al_masabih_al_khatib_al_tabrizi",
    "kafi": "al_kafi_al_kulayni", "uyun": "uyun_akhbar_al_rida_al_shaykh_al_saduq",
    "amali-saduq": "al_amali_al_shaykh_al_saduq", "khisal": "al_khisal_al_shaykh_al_saduq",
    "tawhid": "al_tawhid_al_shaykh_al_saduq", "maani": "maani_al_akhbar_al_shaykh_al_saduq",
    "thawab": "thawab_al_amal_wa_iqab_al_amal_al_shaykh_al_saduq", "sifat-shia": "sifat_al_shia_al_shaykh_al_saduq",
    "fadail-shia": "fadail_al_shia_al_shaykh_al_saduq", "amali-mufid": "al_amali_al_shaykh_al_mufid",
    "kamil-ziyarat": "kamil_al_ziyarat_ibn_qulawayh_al_qummi", "ghayba-numani": "kitab_al_ghayba_ibn_abi_zaynab_al_numani",
    "ghayba-tusi": "kitab_al_ghayba_al_shaykh_al_tusi", "mumin": "kitab_al_mumin_al_husayn_ibn_said_al_ahwazi",
    "zuhd": "kitab_al_zuhd_al_husayn_ibn_said_al_ahwazi",
    "mujam-mutabara": "mujam_al_ahadith_al_mutabara_asif_al_muhsini",
    "faqih": "man_la_yahduruhu_al_faqih_al_shaykh_al_saduq", "tahdhib": "tahdhib_al_ahkam_al_shaykh_al_tusi",
    "istibsar": "al_istibsar_al_shaykh_al_tusi", "kashshi": "akhbar_al_rijal_al_kashshi",
    "mustadrak": "al_mustadrak_ala_al_sahihayn_al_hakim", "sunan-kubra": "al_sunan_al_kubra_al_bayhaqi",
    "musannaf-ibn-abi-shayba": "al_musannaf_ibn_abi_shayba", "musannaf-abd-al-razzaq": "al_musannaf_abd_al_razzaq",
    "ibn-khuzayma": "sahih_ibn_khuzayma", "tabarani-kabir": "al_mujam_al_kabir_al_tabarani",
    "taqrib": "taqrib_al_tahdhib_ibn_hajar_al_asqalani", "najashi": "rijal_al_najashi_ahmad_ibn_ali_al_najashi",
}


def _hkg_folder(title: str) -> str:
    """A hadith-kg book's folder: its title in plain Latin letters ("Musnad al-Shamiyyin — al-Tabarani" →
    musnad_al_shamiyyin_al_tabarani)."""
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", title.lower().replace("'", ""))).strip("_")


# 2026-12-21: taken out again the day after they came — what isnady-data holds is the hadith of the Sunni and the Shia
# roads, each book in its own kind. al-Shajari's al-Amali al-Khamisiyya is a Zaydi work (Musnad Zayd stays out for
# the same reason) and al-Zajjaji's Amali a book of language and letters (13 of its 225 reports go back to the
# Prophet); both come back in their own groups when those are added. Their folders are deleted by --hkg, their isnady
# IDs kept as retired (SHJ, ZJJ: never given again), and --hkg-import takes them out of this computer's isnady.
_HKG_DROPPED = {   # hadith-kg book id: as in HKG
    135: ('amali-zajjaji', 'ZJJ', 'Amali al-Zajjaji', 'أمالي الزجاج', "'Abd al-Rahman ibn Ishaq al-Zajjaji", 340, 'دار الجيل / المؤسسة العربية الحديثة', 'الأولى'),
    138: ('amali-shajari', 'SHJ', 'al-Amali al-Khamisiyya — al-Shajari', 'الأمالي الخميسية للشجري', 'Yahya ibn al-Husayn al-Shajari', 499, 'الكتب العلمية', 'الأولى'),
}
HKG_DROPPED = {v[0]: (i, *v) for i, v in _HKG_DROPPED.items()}   # book: (hadith-kg id, key, code, title, …)
FOLDER.update({v[0]: _hkg_folder(v[2]) for v in (*HKG.values(), *_HKG_DROPPED.values())})
HKG_BY_KEY = {v[0]: (i, *v) for i, v in HKG.items()}

# ------------------------------------------------------------------ how the books are grouped (2026-12-21)
# "kitap türleri … uygulamada gruplamalarını çok ince yapmalısın … Bir kitap birden fazla şeyde olabilir tabii":
# three layers, each in catalog.json (and so in isnady, the phone and isnady.net):
#   kind   the shelf: hadith, quran, sahifa, sira, tabaqat, rijal (tafsir, fiqh, zuhd, aqida, tarikh and usul when
#          those books come);
#   genre  the kind of hadith book it is, as the hadith literature names them (one per book, GENRES below);
#   tags   what else it is (any number): one of the Six, the Nine or the Four Books, a book of adab, of zuhd, of
#          the Shama'il, mostly athar, of high chains (awali) …
# and, for each report where the source says it, whose word it is: marfu' (the Prophet ﷺ), qudsi, mawquf (a
# Companion), maqtu' (a Follower) — refs.type in book.json, "types" with their counts in the catalog. A word of the
# Prophet ﷺ is a hadith in whatever book it stands.
GENRES = {   # genre: (English, Turkish, Arabic)
    "sahih": ("Sahih", "Sahîh", "صحيح"),
    "mustakhraj": ("Mustakhraj", "Müstahrec", "مستخرج"),
    "mustadrak": ("Mustadrak", "Müstedrek", "مستدرك"),
    "sunan": ("Sunan", "Sünen", "سنن"),
    "jami": ("Jami'", "Câmi'", "جامع"),
    "muwatta": ("Muwatta'", "Muvatta'", "موطأ"),
    "musannaf": ("Musannaf", "Musannef", "مصنف"),
    "musnad": ("Musnad", "Müsned", "مسند"),
    "zawaid": ("Zawa'id", "Zevâid", "زوائد"),
    "mujam": ("Mu'jam", "Mu'cem", "معجم"),
    "mashyakha": ("Mashyakha", "Meşyaha", "مشيخة"),
    "juz": ("Juz'", "Cüz", "جزء"),
    "fawaid": ("Fawa'id", "Fevâid", "فوائد"),
    "arbain": ("Arba'un (forty)", "Erbaîn", "أربعون"),
    "amali": ("Amali", "Emâlî", "أمالي"),
    "ahkam": ("Ahkam (hadith of the rulings)", "Ahkâm hadisleri", "أحاديث الأحكام"),
    "selection": ("Selection (muntakhab)", "Seçme (müntehab)", "منتخب"),
    "thematic": ("Book on one subject", "Konu kitabı", "كتاب في موضوع"),
}
TAGS = {     # tag: (English, Turkish, Arabic)
    "kutub-sitta": ("The Six Books", "Kütüb-i Sitte", "الكتب الستة"),
    "kutub-tisa": ("The Nine Books", "Kütüb-i Tis'a", "الكتب التسعة"),
    "kutub-arbaa": ("The Four Books (Shia)", "Kütüb-i Erbaa (Şîa)", "الكتب الأربعة"),
    "qudsi": ("Hadith qudsi", "Kudsî hadis", "حديث قدسي"),
    "athar": ("Much athar (Companions, Followers)", "Çok eser (sahâbe, tâbiûn)", "آثار"),
    "sahaba": ("The Companions", "Sahâbe", "الصحابة"),
    "awali": ("High chains ('awali)", "Âlî isnad", "العوالي"),
    "awail": ("Firsts (awa'il)", "Evâil", "الأوائل"),
    "gharaib": ("Rare reports (ghara'ib)", "Garâib", "الغرائب"),
    "ahkam": ("Rulings", "Ahkâm", "الأحكام"),
    "fiqh": ("Fiqh", "Fıkıh", "الفقه"),
    "usul": ("Principles (usul)", "Usûl", "الأصول"),
    "adab": ("Adab", "Edep", "الأدب"),
    "zuhd": ("Zuhd", "Zühd", "الزهد"),
    "targhib": ("Reward and warning (targhib)", "Tergîb ve terhîb", "الترغيب والترهيب"),
    "aqida": ("Belief ('aqida)", "Akîde", "العقيدة"),
    "shamail": ("Shama'il", "Şemâil", "الشمائل"),
    "sira": ("Sira", "Siyer", "السيرة"),
    "fadail": ("Virtues (fada'il)", "Fezâil", "الفضائل"),
    "akhbar": ("Reports (akhbar)", "Ahbâr", "الأخبار"),
    "ziyara": ("Visiting (ziyara)", "Ziyaret", "الزيارة"),
    "rijal": ("Narrators (rijal)", "Ricâl", "الرجال"),
    "selection": ("Selection", "Seçme", "منتخب"),
}
GENRE = {    # book: (genre, tags)
    'bukhari': ('sahih', ['kutub-sitta', 'kutub-tisa']),
    'muslim': ('sahih', ['kutub-sitta', 'kutub-tisa']),
    'abudawud': ('sunan', ['kutub-sitta', 'kutub-tisa']),
    'tirmidhi': ('jami', ['kutub-sitta', 'kutub-tisa']),
    'nasai': ('sunan', ['kutub-sitta', 'kutub-tisa']),
    'ibnmajah': ('sunan', ['kutub-sitta', 'kutub-tisa']),
    'malik': ('muwatta', ['kutub-tisa']),
    'ahmad': ('musnad', ['kutub-tisa']),
    'darimi': ('sunan', ['kutub-tisa']),
    'nawawi': ('arbain', []),
    'qudsi': ('arbain', ['qudsi']),
    'dehlawi': ('arbain', []),
    'riyad': ('selection', ['adab', 'zuhd']),
    'shamail': ('thematic', ['shamail', 'sira']),
    'bulugh': ('ahkam', ['selection']),
    'adab': ('thematic', ['adab']),
    'mishkat': ('selection', []),
    'mustadrak': ('mustadrak', []),
    'sunan-kubra': ('sunan', []),
    'musannaf-ibn-abi-shayba': ('musannaf', ['athar']),
    'musannaf-abd-al-razzaq': ('musannaf', ['athar']),
    'ibn-khuzayma': ('sahih', []),
    'tabarani-kabir': ('mujam', []),
    'kafi': ('jami', ['kutub-arbaa']),
    'faqih': ('ahkam', ['kutub-arbaa']),
    'tahdhib': ('ahkam', ['kutub-arbaa']),
    'istibsar': ('ahkam', ['kutub-arbaa']),
    'kashshi': ('thematic', ['rijal']),
    'uyun': ('thematic', ['akhbar']),
    'amali-saduq': ('amali', []),
    'khisal': ('thematic', []),
    'tawhid': ('thematic', ['aqida']),
    'maani': ('thematic', []),
    'thawab': ('thematic', ['targhib']),
    'sifat-shia': ('thematic', ['fadail']),
    'fadail-shia': ('thematic', ['fadail']),
    'amali-mufid': ('amali', []),
    'kamil-ziyarat': ('thematic', ['ziyara']),
    'ghayba-numani': ('thematic', ['aqida']),
    'ghayba-tusi': ('thematic', ['aqida']),
    'mumin': ('thematic', ['adab']),
    'zuhd': ('thematic', ['zuhd']),
    'mujam-mutabara': ('selection', []),
    'ibn-hibban': ('sahih', []),
    'abu-awana': ('mustakhraj', []),
    'mustakhraj-abu-nuaym': ('mustakhraj', []),
    'mukhtara': ('sahih', []),
    'mukhtasar-ahkam': ('mustakhraj', ['ahkam']),
    'nasai-kubra': ('sunan', []),
    'said-ibn-mansur': ('sunan', ['athar']),
    'ibn-al-jarud': ('sunan', ['ahkam']),
    'daraqutni': ('sunan', []),
    'bayhaqi-saghir': ('sunan', []),
    'bayhaqi-madkhal': ('sunan', ['usul']),
    'bayhaqi-marifa': ('sunan', ['fiqh', 'athar']),
    'muwatta-shaybani': ('muwatta', []),
    'muwatta-abu-musab': ('muwatta', []),
    'muwatta-ibn-wahb': ('muwatta', []),
    'sunan-mathura': ('sunan', []),
    'tayalisi': ('musnad', []),
    'ibn-rahawayh': ('musnad', []),
    'humaydi': ('musnad', []),
    'ibn-al-jad': ('musnad', []),
    'musnad-shafii': ('musnad', []),
    'musnad-ibn-abi-shayba': ('musnad', []),
    'bazzar': ('musnad', []),
    'bazzar-10-13': ('musnad', []),
    'abu-yala': ('musnad', []),
    'ruyani': ('musnad', []),
    'shashi': ('musnad', []),
    'matalib-aliya': ('zawaid', []),
    'ithaf-khiyara': ('zawaid', []),
    'bughyat-al-bahith': ('zawaid', []),
    'musnad-sarraj': ('musnad', []),
    'musnad-aisha': ('musnad', []),
    'musnad-shamiyyin': ('musnad', []),
    'musnad-muwatta-jawhari': ('musnad', []),
    'abu-hanifa-haskafi': ('musnad', []),
    'musnad-shihab': ('musnad', []),
    'musnad-ibn-mubarak': ('musnad', []),
    'abu-hanifa-abu-nuaym': ('musnad', []),
    'musnad-saad': ('musnad', []),
    'abd-ibn-humayd': ('musnad', []),
    'musnad-ibn-umar': ('musnad', []),
    'musnad-abu-bakr': ('musnad', []),
    'musnad-shafii-sanjar': ('musnad', []),
    'maqsad-ali': ('zawaid', []),
    'kashf-al-astar': ('zawaid', []),
    'musnad-uqba': ('musnad', []),
    'jami-mamar': ('jami', ['athar']),
    'jami-ibn-wahb': ('jami', ['athar']),
    'tabarani-saghir': ('mujam', []),
    'tabarani-awsat': ('mujam', []),
    'mashyakha-ibn-tahman': ('mashyakha', []),
    'mujam-abu-yala': ('mujam', []),
    'mujam-ibn-al-arabi': ('mujam', []),
    'mujam-ibn-qani': ('mujam', ['sahaba']),
    'mujam-ismaili': ('mujam', []),
    'mujam-ibn-al-muqri': ('mujam', []),
    'mujam-ibn-jumay': ('mujam', []),
    'mashyakha-shuhda': ('mashyakha', []),
    'mashyakha-razi': ('mashyakha', []),
    'mujam-al-safar': ('mujam', []),
    'mujam-mukhtass': ('mujam', []),
    'mujam-ibn-al-samani': ('mujam', []),
    'mujam-sadafi': ('mujam', []),
    'mashyakha-ibn-jamaa': ('mashyakha', []),
    'mashyakha-ibn-al-bukhari': ('mashyakha', []),
    'mujam-dhahabi': ('mujam', []),
    'mujam-subki': ('mujam', []),
    'hadith-ismail-ibn-jafar': ('juz', []),
    'juz-abi-al-jahm': ('juz', []),
    'hadith-ibn-main': ('juz', ['athar']),
    'juz-luwayn': ('juz', []),
    'hadith-hisham-ibn-ammar': ('juz', []),
    'juz-hanbal': ('juz', []),
    'awail-ibn-abi-asim': ('juz', ['awail']),
    'mafarid-abu-yala': ('juz', []),
    'fawaid-ibn-al-bakhtari-11': ('fawaid', []),
    'hadith-ibn-al-bakhtari-4': ('juz', []),
    'amali-ibn-al-bakhtari': ('amali', []),
    'fawaid-fakihi': ('fawaid', []),
    'ghaylaniyyat': ('fawaid', []),
    'turuq-man-kadhaba': ('juz', []),
    'juz-alf-dinar': ('juz', []),
    'abu-al-zubayr': ('juz', []),
    'fawaid-ibn-hayyan': ('fawaid', []),
    'gharaib-malik': ('juz', ['gharaib']),
    'hadith-abi-al-fadl-zuhri': ('juz', []),
    'fawaid-harbi': ('fawaid', []),
    'juz-abi-al-tahir': ('juz', []),
    'ibn-marduyah-tabarani': ('juz', []),
    'arbain-malini': ('arbain', ['zuhd']),
    'fawaid-tammam': ('fawaid', []),
    'fawaid-al-iraqiyyin': ('fawaid', []),
    'arbain-bayhaqi': ('arbain', []),
    'mihrawaniyyat': ('fawaid', []),
    'arbain-ibn-al-mufaddal': ('arbain', []),
    'juz-ibn-al-muqri': ('juz', []),
    'awali-malik-ibn-al-hajib': ('juz', ['awali']),
    'awali-malik-abu-ahmad': ('juz', ['awali']),
    'awail-abu-aruba': ('juz', ['awail']),
    'nuskhat-ibrahim-ibn-sad': ('juz', []),
    'fawaid-ibn-bishran': ('fawaid', []),
    'athar-atima': ('juz', ['athar']),
    'arbain-musawat': ('arbain', ['awali']),
    'tuyuriyyat': ('fawaid', []),
    'juz-ibn-ism': ('juz', []),
    'juz-ibn-rashiq': ('juz', []),
    'fawaid-ibn-akhi-mimi': ('fawaid', []),
    'ahadith-affan': ('juz', []),
    'juz-sadan': ('juz', []),
    'musnad-abu-hurayra-2': ('juz', []),
    'ahadith-miia-ibn-tulun': ('juz', []),
    'bughyat-al-multamis': ('juz', ['awali']),
    'nazm-al-laali': ('juz', ['awali']),
    'amali-abd-al-razzaq': ('amali', ['athar', 'sahaba']),
    'amali-abi-ishaq': ('amali', []),
    'amali-mahamili': ('amali', []),
    'amali-ibn-samun': ('amali', []),
    'amali-ibn-bishran': ('amali', []),
    'amali-ibn-bishran-2': ('amali', []),
    'amali-ibn-manda': ('amali', []),
}
HKG_TYPES = ("marfu", "qudsi", "mawquf", "maqtu")

# ------------------------------------------------------------------ the works beyond the hadith collections (2026-12-21)
# "önce tüm kitapları/hadisleri/diğer eserleri ---> github, isnady-data'da gerekli yapılandırmayı yapalım": every
# other collection of hadith-kg (CC BY 4.0), each on the shelf of its kind — the sciences of hadith (usul), belief
# ('aqida), fiqh, tafsir, the sciences of the Qur'an, the sira, history and lives (tarikh), zuhd and akhlaq — and
# the three hadith books of other roads (the Zaydi Musnad Zayd and al-Shajari's Amali, the Ibadi Musnad al-Rabi').
# Their genre is hadith-kg's own class of the book; their tags what the title says besides. Every report keeps
# its number, its page and whose word it is (refs.type), as in the hadith books: a word of the Prophet ﷺ in a book of
# fiqh or of zuhd is a hadith all the same. They stand in catalog.json under "works": the isnady of today reads
# "entries" and "library" only, so it neither lists them nor puts them in its database; the version that groups
# the shelves reads them. Left out, being already in isnady-data from fuller sources: al-Tirmidhi's al-Shama'il,
# al-Bukhari's al-Adab al-Mufrad, Ibn al-Athir's Usd al-Ghaba and al-Dhahabi's Siyar.
WORK_KINDS = {   # kind: (English, Turkish, Arabic) — the shelves beside hadith, quran, sahifa, sira, tabaqat, rijal
    "usul": ("Sciences of hadith", "Hadis usûlü", "علوم الحديث"),
    "aqida": ("Belief ('aqida)", "Akîde", "العقيدة"),
    "fiqh": ("Fiqh", "Fıkıh", "الفقه"),
    "tafsir": ("Tafsir", "Tefsir", "التفسير"),
    "ulum-al-quran": ("Sciences of the Qur'an", "Kur'ân ilimleri", "علوم القرآن"),
    "sira": ("Sira and Shama'il", "Siyer ve şemâil", "السيرة والشمائل"),
    "tarikh": ("History and lives", "Târih ve terâcim", "التراجم والتواريخ"),
    "zuhd": ("Zuhd and akhlaq", "Zühd ve ahlâk", "الزهد والأخلاق"),
    "adab": ("Language and letters", "Dil ve edebiyat", "الأدب واللغة"),
    "hadith": ("Hadith of the other roads", "Diğer yolların hadisleri", "أحاديث المذاهب الأخرى"),
}
WORK_GENRES = {  # genre (hadith-kg's class of the book): (English, Turkish, Arabic)
    "ulum-al-hadith": ("Sciences of hadith", "Hadis ilimleri", "علوم الحديث"),
    "aqida": ("'Aqida", "Akîde", "عقيدة"), "fiqh": ("Fiqh", "Fıkıh", "فقه"), "tafsir": ("Tafsir", "Tefsir", "تفسير"),
    "ulum-al-quran": ("Sciences of the Qur'an", "Kur'ân ilimleri", "علوم القرآن"),
    "sira": ("Sira and Shama'il", "Siyer ve şemâil", "سيرة وشمائل"),
    "tarajim": ("Lives and histories", "Terâcim ve târihler", "تراجم وتواريخ"),
    "manaqib": ("Virtues of the Companions", "Sahâbe menâkıbı", "مناقب الصحابة"),
    "zuhd": ("Zuhd and raqa'iq", "Zühd ve rekâik", "زهد ورقائق"), "akhlaq": ("Akhlaq", "Ahlâk", "أخلاق"),
    "mawduat": ("Fabricated reports", "Mevzûât", "موضوعات"),
    "musnad": GENRES["musnad"], "amali": GENRES["amali"],
}
WORK_TAGS = {    # tag: (English, Turkish, Arabic), besides TAGS
    "gharib": ("Rare words (gharib)", "Garîbü'l-hadîs", "غريب الحديث"), "marasil": ("Mursal reports", "Merâsîl", "المراسيل"),
    "nasikh-mansukh": ("Abrogating and abrogated", "Nâsih-mensûh", "الناسخ والمنسوخ"),
    "mukhtalif": ("Reports that seem to differ", "Muhtelifü'l-hadîs", "مختلف الحديث"),
    "mubhamat": ("Unnamed people (mubhamat)", "Mübhemât", "المبهمات"), "dua": ("Supplication", "Dua", "الدعاء"),
    "fitan": ("Trials (fitan)", "Fiten", "الفتن"), "fadail-quran": ("Virtues of the Qur'an", "Fezâilü'l-Kur'ân", "فضائل القرآن"),
    "jihad": ("Jihad and siyar", "Cihâd ve siyer", "الجهاد والسير"), "amwal": ("Wealth and taxes", "Emvâl ve haraç", "الأموال والخراج"),
    "city": ("History of a city", "Şehir târihi", "تاريخ مدينة"), "dalail": ("Proofs of prophethood", "Delâilü'n-nübüvve", "دلائل النبوة"),
    "akhira": ("The hereafter", "Âhiret", "الآخرة"), "iman": ("Faith (iman)", "Îmân", "الإيمان"), "sunna": ("The Sunna", "Sünnet", "السنة"),
    "tawhid": ("Tawhid", "Tevhid", "التوحيد"), "qadar": ("Decree (qadar)", "Kader", "القدر"), "salat": ("Prayer", "Namaz", "الصلاة"),
    "siyam": ("Fasting", "Oruç", "الصيام"), "hajj": ("Pilgrimage", "Hac", "الحج"), "tabaqat": ("Tabaqat", "Tabakat", "الطبقات"),
    "tarikh": ("History", "Târih", "التاريخ"), "ilal": ("Hidden defects ('ilal)", "İlel", "العلل"),
    "asbab-al-nuzul": ("Occasions of revelation", "Esbâbü'n-nüzûl", "أسباب النزول"), "ilm": ("Knowledge", "İlim", "العلم"),
    "zaydi": ("Zaydi", "Zeydî", "زيدي"), "ibadi": ("Ibadi", "İbâzî", "إباضي"),
}
WORKS = {   # hadith-kg book id: (key, kind, tradition, genre, tags, title, title_ar, compiler, death year)
    55: ('musnad-zayd', 'hadith', 'zaydi', 'musnad', ['zaydi'], "Musnad Zayd ibn 'Ali", 'مسند زيد', "Zayd ibn 'Ali", 122),
    56: ('musnad-al-rabi', 'hadith', 'ibadi', 'musnad', ['ibadi'], "Musnad al-Rabi' ibn Habib", 'مسند الربيع بن حبيب', "al-Rabi' ibn Habib", 103),
    135: ('amali-zajjaji', 'adab', 'sunni', 'amali', [], 'Amali al-Zajjaji', 'أمالي الزجاج', "'Abd al-Rahman ibn Ishaq al-Zajjaji", 340),
    138: ('amali-shajari', 'hadith', 'zaydi', 'amali', ['zaydi'], 'al-Amali al-Khamisiyya — al-Shajari', 'الأمالي الخميسية للشجري', 'Yahya ibn al-Husayn al-Shajari al-Jurjani', 499),
    141: ('ikhtilaf-al-hadith-shafii', 'usul', 'sunni', 'ulum-al-hadith', ['mukhtalif'], "Ikhtilaf al-Hadith — al-Shafi'i", 'اختلاف الحديث للشافعي', "al-Shafi'i", 204),
    142: ('gharib-al-hadith-abu-ubayd', 'usul', 'sunni', 'ulum-al-hadith', ['gharib'], "Gharib al-Hadith — Abu 'Ubayd al-Qasim ibn Sallam", 'غريب الحديث للهروي', "Abu 'Ubayd al-Qasim ibn Sallam", 224),
    143: ('marasil-abu-dawud', 'usul', 'sunni', 'ulum-al-hadith', ['marasil'], 'al-Marasil — Abu Dawud', 'المراسيل مع الأسانيد لأبي داود', 'Abu Dawud al-Sijistani', 275),
    144: ('tawil-mukhtalif-al-hadith', 'usul', 'sunni', 'ulum-al-hadith', ['mukhtalif'], "Ta'wil Mukhtalif al-Hadith — Ibn Qutayba", 'تأويل مختلف الحديث لابن قتيبة', 'Ibn Qutayba', 276),
    145: ('gharib-al-hadith-harbi', 'usul', 'sunni', 'ulum-al-hadith', ['gharib'], 'Gharib al-Hadith — Ibrahim al-Harbi', 'غريب الحديث للحربي', 'Ibrahim ibn Ishaq al-Harbi', 285),
    146: ('dalail-fi-gharib-al-hadith', 'usul', 'sunni', 'ulum-al-hadith', ['gharib'], "al-Dala'il fi Gharib al-Hadith — al-Saraqusti", 'الدلائل في غريب الحديث', 'Qasim ibn Thabit al-Saraqusti', 302),
    147: ('marasil-ibn-abi-hatim', 'usul', 'sunni', 'ulum-al-hadith', ['marasil'], 'al-Marasil — Ibn Abi Hatim', 'المراسيل لابن أبي حاتم', 'Ibn Abi Hatim al-Razi', 327),
    148: ('al-muhaddith-al-fasil', 'usul', 'sunni', 'ulum-al-hadith', [], 'al-Muhaddith al-Fasil — al-Ramahurmuzi', 'المحدث الفاصل بين الرواي والواعي', 'al-Ramahurmuzi', 360),
    149: ('amthal-al-hadith-ramahurmuzi', 'usul', 'sunni', 'ulum-al-hadith', [], 'Amthal al-Hadith — al-Ramahurmuzi', 'أمثال الحديث للرامهرمزي', 'al-Ramahurmuzi', 360),
    150: ('amthal-al-hadith-abu-al-shaykh', 'usul', 'sunni', 'ulum-al-hadith', ['city'], 'Amthal al-Hadith — Abu al-Shaykh', 'أمثال الحديث لأبي الشيخ الأصبهاني', 'Abu al-Shaykh al-Isbahani', 369),
    151: ('nasikh-al-hadith-ibn-shahin', 'usul', 'sunni', 'ulum-al-hadith', ['nasikh-mansukh'], 'Nasikh al-Hadith wa-Mansukhuh — Ibn Shahin', 'ناسخ الحديث ومنسوخه لابن شاهين', 'Ibn Shahin', 385),
    152: ('gharib-al-hadith-khattabi', 'usul', 'sunni', 'ulum-al-hadith', ['gharib'], 'Gharib al-Hadith — al-Khattabi', 'غريب الحديث للخطابي', 'al-Khattabi', 388),
    153: ('tashifat-al-muhaddithin', 'usul', 'sunni', 'ulum-al-hadith', [], "Tashifat al-Muhaddithin — al-'Askari", 'تصحيفات المحدثين', "al-Hasan ibn 'Abd Allah al-'Askari", 382),
    154: ('marifat-ulum-al-hadith', 'usul', 'sunni', 'ulum-al-hadith', [], "Ma'rifat 'Ulum al-Hadith — al-Hakim", 'معرفة علوم الحديث للحاكم', 'al-Hakim al-Naysaburi', 405),
    155: ('al-jami-li-akhlaq-al-rawi', 'usul', 'sunni', 'ulum-al-hadith', [], "al-Jami' li-Akhlaq al-Rawi wa-Adab al-Sami' — al-Khatib", 'الجامع لأخلاق الراوي وآداب السامع للخطيب', 'al-Khatib al-Baghdadi', 463),
    156: ('al-kifaya-fi-ilm-al-riwaya', 'usul', 'sunni', 'ulum-al-hadith', [], "al-Kifaya fi 'Ilm al-Riwaya — al-Khatib", 'الكفاية في علم الرواية للخطيب', 'al-Khatib al-Baghdadi', 463),
    157: ('taqyid-al-ilm', 'usul', 'sunni', 'ulum-al-hadith', ['ilm'], "Taqyid al-'Ilm — al-Khatib", 'تقييد العلم للخطيب', 'al-Khatib al-Baghdadi', 463),
    158: ('talkhis-al-mutashabih', 'usul', 'sunni', 'ulum-al-hadith', [], 'Talkhis al-Mutashabih fi al-Rasm — al-Khatib', 'تلخيص المتشابه في الرسم', 'al-Khatib al-Baghdadi', 463),
    159: ('sharaf-ashab-al-hadith', 'usul', 'sunni', 'ulum-al-hadith', [], 'Sharaf Ashab al-Hadith — al-Khatib', 'شرف أصحاب الحديث للخطيب', 'al-Khatib al-Baghdadi', 463),
    160: ('mudih-awham-al-jam', 'usul', 'sunni', 'ulum-al-hadith', [], "Mudih Awham al-Jam' wa-l-Tafriq — al-Khatib", 'موضح أوهام الجمع والتفريق للخطيب', 'al-Khatib al-Baghdadi', 463),
    161: ('al-ilma', 'usul', 'sunni', 'ulum-al-hadith', [], "al-Ilma' ila Ma'rifat Usul al-Riwaya — al-Qadi 'Iyad", 'الإلماع إلى علم أصول الرواية لقاضي عياض', "al-Qadi 'Iyad", 544),
    162: ('adab-al-imla', 'usul', 'sunni', 'ulum-al-hadith', [], "Adab al-Imla' wa-l-Istimla' — Ibn al-Sam'ani", 'أدب الإملاء والاستملاء لابن السمعاني', "Ibn al-Sam'ani", 562),
    163: ('ghawamid-al-asma-al-mubhama', 'usul', 'sunni', 'ulum-al-hadith', ['mubhamat'], "Ghawamid al-Asma' al-Mubhama — Ibn Bashkuwal", 'غوامض الأسماء المبهمة لابن بشكوال', 'Ibn Bashkuwal', 578),
    164: ('al-itibar-hazimi', 'usul', 'sunni', 'ulum-al-hadith', ['nasikh-mansukh'], "al-I'tibar fi al-Nasikh wa-l-Mansukh min al-Athar — al-Hazimi", 'الاعتبار في الناسخ والمنسوخ من الآثار للحازمي', 'al-Hazimi', 584),
    165: ('ilam-al-alim-ibn-al-jawzi', 'usul', 'sunni', 'ulum-al-hadith', ['nasikh-mansukh'], "I'lam al-'Alim ba'd Rusukhih bi-Nasikh al-Hadith wa-Mansukhih — Ibn al-Jawzi", 'إعلام العالم بعد رسوخه بناسخ الحديث ومنسوخه', 'Ibn al-Jawzi', 597),
    166: ('taghliq-al-taliq', 'usul', 'sunni', 'ulum-al-hadith', [], "Taghliq al-Ta'liq — Ibn Hajar", 'تغليق التعليق لابن حجر', "Ibn Hajar al-'Asqalani", 852),
    167: ('itharat-al-fawaid', 'usul', 'sunni', 'ulum-al-hadith', [], "Itharat al-Fawa'id — Ibn 'Abd al-Barr", 'إثارة الفوائد', "Ibn 'Abd al-Barr", 463),
    168: ('al-iman-ibn-abi-shayba', 'aqida', 'sunni', 'aqida', ['iman'], 'al-Iman — Ibn Abi Shayba', 'الإيمان لابن أبي شيبة', 'Ibn Abi Shayba', 235),
    169: ('al-radd-ala-al-jahmiyya-darimi', 'aqida', 'sunni', 'aqida', [], "al-Radd 'ala al-Jahmiyya — 'Uthman al-Darimi", 'الرد على الجهمية للدارمي', "'Uthman ibn Sa'id al-Darimi", 255),
    170: ('khalq-afal-al-ibad', 'aqida', 'sunni', 'aqida', [], "Khalq Af'al al-'Ibad — al-Bukhari", 'خلق أفعال العباد للبخاري', 'al-Bukhari', 256),
    171: ('naqd-ala-al-marisi', 'aqida', 'sunni', 'aqida', [], "Naqd al-Imam Abi Sa'id 'ala al-Marisi — 'Uthman al-Darimi", 'نقض الإمام أبي سعيد على المريسي العنيد', "'Uthman ibn Sa'id al-Darimi", 280),
    172: ('al-sunna-ibn-abi-asim', 'aqida', 'sunni', 'aqida', ['sunna'], "al-Sunna — Ibn Abi 'Asim", 'السنة لابن أبي عاصم', "Ibn Abi 'Asim", 287),
    173: ('al-bida-ibn-waddah', 'aqida', 'sunni', 'aqida', [], "al-Bida' — Ibn Waddah", 'البدع لابن وضاح', 'Ibn Waddah al-Qurtubi', 287),
    174: ('al-sunna-abd-allah-ibn-ahmad', 'aqida', 'sunni', 'aqida', ['sunna'], "al-Sunna — 'Abd Allah ibn Ahmad", 'السنة لعبد الله بن أحمد', "'Abd Allah ibn Ahmad ibn Hanbal", 290),
    175: ('al-sunna-marwazi', 'aqida', 'sunni', 'aqida', ['sunna'], 'al-Sunna — Muhammad ibn Nasr al-Marwazi', 'السنة للمروزي', 'Muhammad ibn Nasr al-Marwazi', 294),
    176: ('al-qadar-firyabi', 'aqida', 'sunni', 'aqida', ['qadar'], 'al-Qadar — al-Firyabi', 'القدر للفريابي', "Ja'far ibn Muhammad al-Firyabi", 301),
    177: ('sifat-al-nifaq-firyabi', 'aqida', 'sunni', 'aqida', [], 'Sifat al-Nifaq wa-Dhamm al-Munafiqin — al-Firyabi', 'صفة النفاق وذم المنافقين للفريابي', "Ja'far ibn Muhammad al-Firyabi", 301),
    178: ('al-tawhid-ibn-khuzayma', 'aqida', 'sunni', 'aqida', ['tawhid'], 'al-Tawhid — Ibn Khuzayma', 'التوحيد لابن خزيمة', 'Ibn Khuzayma', 311),
    179: ('al-sunna-khallal', 'aqida', 'sunni', 'aqida', ['sunna'], 'al-Sunna — Abu Bakr al-Khallal', 'السنة لأبي بكر بن الخلال', 'Abu Bakr al-Khallal', 311),
    180: ('al-sharia-ajurri', 'aqida', 'sunni', 'aqida', [], "al-Shari'a — al-Ajurri", 'الشريعة للآجري', 'al-Ajurri', 360),
    181: ('al-azama', 'aqida', 'sunni', 'aqida', [], "al-'Azama — Abu al-Shaykh", 'العظمة', 'Abu al-Shaykh al-Isbahani', 369),
    182: ('al-ruya-daraqutni', 'aqida', 'sunni', 'aqida', [], "al-Ru'ya — al-Daraqutni", 'الرؤيا للدارقطني', 'al-Daraqutni', 385),
    183: ('sharh-madhahib-ahl-al-sunna', 'aqida', 'sunni', 'aqida', ['sunna'], 'Sharh Madhahib Ahl al-Sunna — Ibn Shahin', 'شرح مذاهب أهل السنة لابن شاهين', 'Ibn Shahin', 385),
    184: ('al-ibana-al-kubra', 'aqida', 'sunni', 'aqida', [], 'al-Ibana al-Kubra — Ibn Batta', 'الإبانة الكبرى لابن بطة', "Ibn Batta al-'Ukbari", 387),
    185: ('al-iman-ibn-manda', 'aqida', 'sunni', 'aqida', ['iman'], 'al-Iman — Ibn Manda', 'الإيمان لابن منده', 'Ibn Manda', 395),
    186: ('al-tawhid-ibn-manda', 'aqida', 'sunni', 'aqida', ['tawhid'], 'al-Tawhid — Ibn Manda', 'التوحيد لابن منده', 'Ibn Manda', 395),
    187: ('sharh-usul-itiqad-lalakai', 'aqida', 'sunni', 'aqida', ['sunna'], "Sharh Usul I'tiqad Ahl al-Sunna wa-l-Jama'a — al-Lalaka'i", 'شرح أصول اعتقاد أهل السنة والجماعة للالكائي', "al-Lalaka'i", 418),
    188: ('karamat-al-awliya-lalakai', 'aqida', 'sunni', 'aqida', [], "Karamat Awliya' Allah — al-Lalaka'i", 'كرامات أولياء الله عز وجل للالكائي', "al-Lalaka'i", 418),
    189: ('al-sunan-al-warida-fi-al-fitan', 'aqida', 'sunni', 'aqida', ['fitan'], 'al-Sunan al-Warida fi al-Fitan — al-Dani', 'السنن الواردة في الفتن للداني', "Abu 'Amr al-Dani", 444),
    190: ('al-itiqad-bayhaqi', 'aqida', 'sunni', 'aqida', [], "al-I'tiqad ila Sabil al-Rashad — al-Bayhaqi", 'الاعتقاد إلى سبيل الرشاد للبيهقي', 'al-Bayhaqi', 458),
    191: ('al-asma-wa-l-sifat', 'aqida', 'sunni', 'aqida', [], "al-Asma' wa-l-Sifat — al-Bayhaqi", 'الأسماء والصفات للبيهقي', 'al-Bayhaqi', 458),
    192: ('al-bath-wa-l-nushur', 'aqida', 'sunni', 'aqida', ['akhira'], "al-Ba'th wa-l-Nushur — al-Bayhaqi", 'البعث والنشور للبيهقي', 'al-Bayhaqi', 458),
    193: ('al-qada-wa-l-qadar-bayhaqi', 'aqida', 'sunni', 'aqida', ['qadar'], "al-Qada' wa-l-Qadar — al-Bayhaqi", 'القضاء والقدر للبيهقي', 'al-Bayhaqi', 458),
    194: ('ithbat-adhab-al-qabr', 'aqida', 'sunni', 'aqida', ['akhira'], "Ithbat 'Adhab al-Qabr — al-Bayhaqi", 'إثبات عذاب القبر وسؤال الملكين', 'al-Bayhaqi', 458),
    195: ('shuab-al-iman', 'aqida', 'sunni', 'aqida', ['iman'], "Shu'ab al-Iman — al-Bayhaqi", 'شعب الإيمان للبيهقي', 'al-Bayhaqi', 458),
    196: ('dhamm-al-kalam', 'aqida', 'sunni', 'aqida', [], 'Dhamm al-Kalam wa-Ahlih — al-Harawi al-Ansari', 'ذم الكلام وأهله لعبد الله الأنصاري', "'Abd Allah al-Ansari al-Harawi", 481),
    197: ('tabyin-kadhib-al-muftari', 'aqida', 'sunni', 'aqida', [], "Tabyin Kadhib al-Muftari — Ibn 'Asakir", 'تبيين كذب المفتري فيما نسب إلى الأشعري', "Ibn 'Asakir", 571),
    198: ('talbis-iblis', 'aqida', 'sunni', 'aqida', [], 'Talbis Iblis — Ibn al-Jawzi', 'تلبيس إبليس لابن الجوزي', 'Ibn al-Jawzi', 597),
    199: ('al-uluw-dhahabi', 'aqida', 'sunni', 'aqida', [], "al-'Uluw li-l-'Aliyy al-Ghaffar — al-Dhahabi", 'العلو للعلي الغفار الذهبي', 'al-Dhahabi', 748),
    200: ('ahl-al-milal-khallal', 'aqida', 'sunni', 'aqida', [], "Ahl al-Milal wa-l-Ridda (from al-Jami') — al-Khallal", 'أهل الملل والردة من الجامع للخلال', 'Abu Bakr al-Khallal', 311),
    201: ('al-hujja-fi-bayan-al-mahajja', 'aqida', 'sunni', 'aqida', ['sunna'], 'al-Hujja fi Bayan al-Mahajja — Qiwam al-Sunna, part 2', 'الحجة في بيان المحجة وشرح عقيدة أهل السنة 2', "Qiwam al-Sunna Isma'il al-Isbahani", 535),
    202: ('al-manasik-ibn-abi-aruba', 'fiqh', 'sunni', 'fiqh', ['hajj'], "al-Manasik — Sa'id ibn Abi 'Aruba", 'المناسك لسعيد بن أبي عروبة', "Sa'id ibn Abi 'Aruba", 156),
    203: ('al-mudawwana', 'fiqh', 'sunni', 'fiqh', [], 'al-Mudawwana al-Kubra — Malik ibn Anas', 'المدونة الكبرى لمالك بن أنس', 'Malik ibn Anas', 179),
    204: ('al-jihad-ibn-al-mubarak', 'fiqh', 'sunni', 'fiqh', ['jihad'], 'al-Jihad — Ibn al-Mubarak', 'الجهاد لابن المبارك', "'Abd Allah ibn al-Mubarak", 180),
    205: ('al-athar-abu-yusuf', 'fiqh', 'sunni', 'fiqh', [], 'al-Athar — Abu Yusuf', 'الآثار لأبي يوسف', "Abu Yusuf Ya'qub ibn Ibrahim", 182),
    206: ('al-athar-shaybani', 'fiqh', 'sunni', 'fiqh', [], 'al-Athar — Muhammad ibn al-Hasan al-Shaybani', 'الآثار لمحمد بن الحسن الشيباني', 'Muhammad ibn al-Hasan al-Shaybani', 182),
    207: ('al-kharaj-abu-yusuf', 'fiqh', 'sunni', 'fiqh', ['amwal'], 'al-Kharaj — Abu Yusuf', 'الخراج لأبي يوسف', "Abu Yusuf Ya'qub ibn Ibrahim", 182),
    208: ('al-siyar-fazari', 'fiqh', 'sunni', 'fiqh', ['jihad'], 'al-Siyar — Abu Ishaq al-Fazari', 'السير لأبي إسحاق الفزاري', 'Abu Ishaq al-Fazari', 196),
    209: ('al-kharaj-yahya-ibn-adam', 'fiqh', 'sunni', 'fiqh', ['amwal'], 'al-Kharaj — Yahya ibn Adam', 'الخراج ليحيى بن آدم', 'Yahya ibn Adam', 203),
    210: ('al-umm', 'fiqh', 'sunni', 'fiqh', [], "al-Umm — al-Shafi'i", 'الأم للشافعي', "al-Shafi'i", 204),
    211: ('al-amwal-abu-ubayd', 'fiqh', 'sunni', 'fiqh', ['amwal'], "al-Amwal — Abu 'Ubayd al-Qasim ibn Sallam", 'الأموال للقاسم بن سلام', "Abu 'Ubayd al-Qasim ibn Sallam", 224),
    212: ('al-tuhur-abu-ubayd', 'fiqh', 'sunni', 'fiqh', [], "al-Tuhur — Abu 'Ubayd al-Qasim ibn Sallam", 'الطهور للقاسم بن سلام', "Abu 'Ubayd al-Qasim ibn Sallam", 224),
    213: ('al-qada-surayj', 'fiqh', 'sunni', 'fiqh', ['city'], "al-Qada' — Surayj ibn Yunus", 'القضاء لسربج بن يونس البغدادي', 'Surayj ibn Yunus al-Baghdadi', 235),
    214: ('al-ashriba-ahmad', 'fiqh', 'sunni', 'fiqh', [], 'al-Ashriba — Ahmad ibn Hanbal', 'الأشربة لأحمد بن حنبل', 'Ahmad ibn Hanbal', 241),
    215: ('al-amwal-ibn-zanjawayh', 'fiqh', 'sunni', 'fiqh', ['amwal'], 'al-Amwal — Ibn Zanjawayh', 'الأموال لابن زنجويه', 'Ibn Zanjawayh', 251),
    216: ('al-qiraa-khalf-al-imam-bukhari', 'fiqh', 'sunni', 'fiqh', [], "al-Qira'a Khalf al-Imam — al-Bukhari", 'القراءة خلف الإمام للبخاري', 'al-Bukhari', 256),
    217: ('islah-al-mal', 'fiqh', 'sunni', 'fiqh', [], 'Islah al-Mal — Ibn Abi al-Dunya', 'إصلاح المال لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    218: ('al-jihad-ibn-abi-asim', 'fiqh', 'sunni', 'fiqh', ['jihad'], "al-Jihad — Ibn Abi 'Asim", 'الجهاد لابن أبي عاصم', "Ibn Abi 'Asim", 287),
    219: ('al-diyat-ibn-abi-asim', 'fiqh', 'sunni', 'fiqh', [], "al-Diyat — Ibn Abi 'Asim", 'الديات لابن أبي عاصم', "Ibn Abi 'Asim", 287),
    220: ('mukhtasar-qiyam-al-layl', 'fiqh', 'sunni', 'fiqh', [], 'Mukhtasar Qiyam al-Layl — Muhammad ibn Nasr al-Marwazi', 'مختصر قيام الليل للمروزي', 'Muhammad ibn Nasr al-Marwazi', 294),
    221: ('al-siyam-firyabi', 'fiqh', 'sunni', 'fiqh', ['siyam'], 'al-Siyam — al-Firyabi', 'الصيام للفريابي', "Ja'far ibn Muhammad al-Firyabi", 301),
    222: ('ahkam-al-idayn-firyabi', 'fiqh', 'sunni', 'fiqh', [], "Ahkam al-'Idayn — al-Firyabi", 'أحكام العيدين للفريابي', "Ja'far ibn Muhammad al-Firyabi", 301),
    223: ('tahdhib-al-athar', 'fiqh', 'sunni', 'fiqh', [], 'Tahdhib al-Athar — al-Tabari', 'تهذيب الآثار للطبري', 'Ibn Jarir al-Tabari', 310),
    224: ('al-tarajjul-khallal', 'fiqh', 'sunni', 'fiqh', [], "al-Tarajjul, from the Masa'il of Ahmad — al-Khallal", 'الترجل من مسائل الإمام أحمد', 'Abu Bakr al-Khallal', 311),
    225: ('al-wuquf-khallal', 'fiqh', 'sunni', 'fiqh', [], "al-Wuquf, from the Masa'il of Ahmad — al-Khallal", 'الوقوف من مسائل الإمام أحمد', 'Abu Bakr al-Khallal', 311),
    226: ('sharh-al-sunna-baghawi', 'fiqh', 'sunni', 'fiqh', ['sunna'], 'Sharh al-Sunna — al-Baghawi', 'شرح السنة', "al-Husayn ibn Mas'ud al-Baghawi", 516),
    227: ('al-awsat-ibn-al-mundhir', 'fiqh', 'sunni', 'fiqh', [], "al-Awsat fi al-Sunan wa-l-Ijma' wa-l-Ikhtilaf — Ibn al-Mundhir", 'الأوسط في السنن والإجماع والاختلاف لابن المنذر', 'Ibn al-Mundhir', 318),
    228: ('al-iqna-ibn-al-mundhir', 'fiqh', 'sunni', 'fiqh', [], "al-Iqna' — Ibn al-Mundhir", 'الإقناع لابن المنذر', 'Ibn al-Mundhir', 318),
    229: ('sharh-maani-al-athar', 'fiqh', 'sunni', 'fiqh', [], "Sharh Ma'ani al-Athar — al-Tahawi", 'شرح معاني الآثار للطحاوي', 'al-Tahawi', 321),
    230: ('sharh-mushkil-al-athar', 'fiqh', 'sunni', 'fiqh', [], 'Sharh Mushkil al-Athar — al-Tahawi', 'مشكل الآثار للطحاوي', 'al-Tahawi', 321),
    231: ('tathbit-al-imama', 'fiqh', 'sunni', 'fiqh', [], "Tathbit al-Imama wa-Tartib al-Khilafa — Abu Nu'aym", 'تثبيت الإمامة وترتيب الخلافة لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    232: ('al-muhalla', 'fiqh', 'sunni', 'fiqh', [], 'al-Muhalla bi-l-Athar — Ibn Hazm', 'المحلى بالآثار لابن حزم', 'Ibn Hazm', 456),
    233: ('hajjat-al-wada-ibn-hazm', 'fiqh', 'sunni', 'fiqh', ['hajj'], "Hajjat al-Wada' — Ibn Hazm", 'حجة الوداع لابن حزم', 'Ibn Hazm', 456),
    234: ('al-qiraa-khalf-al-imam-bayhaqi', 'fiqh', 'sunni', 'fiqh', [], "al-Qira'a Khalf al-Imam — al-Bayhaqi", 'القراءة خلف الإمام للبيهقي', 'al-Bayhaqi', 458),
    235: ('bayan-khata-man-akhta', 'fiqh', 'sunni', 'fiqh', [], "Bayan Khata' man Akhta'a 'ala al-Shafi'i — al-Bayhaqi", 'بيان خطأ من أخطأ على الشافعي', 'al-Bayhaqi', 458),
    236: ('al-tamhid', 'fiqh', 'sunni', 'fiqh', [], "al-Tamhid — Ibn 'Abd al-Barr", 'التمهيد لابن عبد البر', "Ibn 'Abd al-Barr", 463),
    237: ('al-tahqiq-ibn-al-jawzi', 'fiqh', 'sunni', 'fiqh', [], "al-Tahqiq fi Masa'il al-Khilaf — Ibn al-Jawzi", 'التحقيق في مسائل الخلاف لابن الجوزي', 'Ibn al-Jawzi', 597),
    238: ('akhbar-al-salat', 'fiqh', 'sunni', 'fiqh', ['salat'], "Akhbar al-Salat — 'Abd al-Ghani al-Maqdisi", 'أخبار الصلاة لعبد الغني المقدسي', "'Abd al-Ghani al-Maqdisi", 600),
    239: ('al-ziyadat-ala-al-muzani', 'fiqh', 'sunni', 'fiqh', [], "al-Ziyadat 'ala Kitab al-Muzani — Ibn Ziyad al-Naysaburi", 'الزيادات على كتاب المزني', 'Abu Bakr ibn Ziyad al-Naysaburi', 324),
    240: ('al-awsat-fi-al-sunan', 'fiqh', 'sunni', 'fiqh', [], 'al-Awsat fi al-Sunan (another part) — Ibn al-Mundhir', 'الأوسط في السنن', 'Ibn al-Mundhir', 318),
    241: ('al-istidhkar', 'fiqh', 'sunni', 'fiqh', [], "al-Istidhkar — Ibn 'Abd al-Barr", 'الاستذكار', "Ibn 'Abd al-Barr", 463),
    242: ('ahkam-al-quran-jassas', 'fiqh', 'sunni', 'fiqh', ['ahkam'], "Ahkam al-Qur'an — al-Jassas", 'أحكام القرآن للجصاص', 'al-Jassas', 370),
    243: ('al-nasiha-li-l-rai', 'fiqh', 'sunni', 'fiqh', [], "al-Nasiha li-l-Ra'i wa-l-Ra'iyya — al-Tabrizi", 'النصيحة للراعي والرعية للتبريزي', 'Abu al-Khayr al-Tabrizi', 636),
    244: ('tafsir-mujahid', 'tafsir', 'sunni', 'tafsir', [], 'Tafsir Mujahid', 'تفسير مجاهد', 'Mujahid ibn Jabr', 103),
    245: ('tafsir-al-thawri', 'tafsir', 'sunni', 'tafsir', [], 'Tafsir Sufyan al-Thawri', 'تفسير سفيان الثوري', 'Sufyan al-Thawri', 161),
    246: ('maani-al-quran-farra', 'tafsir', 'sunni', 'tafsir', [], "Ma'ani al-Qur'an — al-Farra'", 'معاني القرآن للفراء', "al-Farra'", 207),
    247: ('tafsir-abd-al-razzaq', 'tafsir', 'sunni', 'tafsir', [], "Tafsir 'Abd al-Razzaq", 'تفسير القرآن لعبد الرزاق الصنعاني', "'Abd al-Razzaq al-San'ani", 211),
    248: ('tafsir-said-ibn-mansur', 'tafsir', 'sunni', 'tafsir', [], "al-Tafsir from the Sunan of Sa'id ibn Mansur", 'التفسير من سنن سعيد بن منصور', "Sa'id ibn Mansur", 220),
    249: ('tafsir-al-tabari', 'tafsir', 'sunni', 'tafsir', [], "Jami' al-Bayan 'an Ta'wil Ay al-Qur'an — al-Tabari", 'جامع البيان عن تأويل آي القرآن', 'Ibn Jarir al-Tabari', 310),
    250: ('tafsir-ibn-abi-hatim', 'tafsir', 'sunni', 'tafsir', [], 'Tafsir Ibn Abi Hatim', 'تفسير ابن أبي حاتم', 'Ibn Abi Hatim al-Razi', 327),
    251: ('tafsir-ibn-abi-zamanin', 'tafsir', 'sunni', 'tafsir', [], "Tafsir al-Qur'an al-'Aziz — Ibn Abi Zamanin", 'تفسير القرآن العزيز', 'Ibn Abi Zamanin', 399),
    252: ('tafsir-al-baghawi', 'tafsir', 'sunni', 'tafsir', [], "Ma'alim al-Tanzil — al-Baghawi", 'معالم التنزيل تفسير البغوي', "al-Husayn ibn Mas'ud al-Baghawi", 516),
    253: ('tafsir-ibn-al-mundhir', 'tafsir', 'sunni', 'tafsir', [], 'Tafsir Ibn al-Mundhir', 'تفسير القرآن لابن المنذر', 'Ibn al-Mundhir', 318),
    254: ('al-jami-fi-tafsir-ibn-wahb', 'tafsir', 'sunni', 'tafsir', [], "al-Jami' fi Tafsir al-Qur'an — Ibn Wahb", 'الجامع في تفسير القرآن', "'Abd Allah ibn Wahb", 197),
    255: ('al-wasit-wahidi', 'tafsir', 'sunni', 'tafsir', [], "al-Wasit fi Tafsir al-Qur'an al-Majid — al-Wahidi", 'الوسيط في تفسير القرآن المجيد', 'al-Wahidi', 468),
    256: ('tafsir-yahya-ibn-sallam', 'tafsir', 'sunni', 'tafsir', [], 'Tafsir Yahya ibn Sallam', 'تفسير يحيى بن سلام', 'Yahya ibn Sallam', 240),
    257: ('al-nasikh-abu-ubayd', 'ulum-al-quran', 'sunni', 'ulum-al-quran', ['nasikh-mansukh'], "al-Nasikh wa-l-Mansukh — Abu 'Ubayd al-Qasim ibn Sallam", 'الناسخ والمنسوخ للقاسم بن سلام', "Abu 'Ubayd al-Qasim ibn Sallam", 224),
    258: ('qiraat-al-nabi-duri', 'ulum-al-quran', 'sunni', 'ulum-al-quran', [], "Qira'at al-Nabi — al-Duri", 'قراءة النبي للدوري', "Hafs ibn 'Umar al-Duri", 246),
    259: ('al-masahif', 'ulum-al-quran', 'sunni', 'ulum-al-quran', [], 'al-Masahif — Ibn Abi Dawud', 'المصاحف لابن أبي داود', 'Ibn Abi Dawud al-Sijistani', 316),
    260: ('ahkam-al-quran-tahawi', 'ulum-al-quran', 'sunni', 'ulum-al-quran', ['ahkam'], "Ahkam al-Qur'an — al-Tahawi", 'أحكام القرآن الكريم للطحاوي', 'al-Tahawi', 321),
    261: ('al-nasikh-nahhas', 'ulum-al-quran', 'sunni', 'ulum-al-quran', ['nasikh-mansukh'], 'al-Nasikh wa-l-Mansukh — al-Nahhas', 'الناسخ والمنسوخ للنحاس', "Abu Ja'far al-Nahhas", 338),
    262: ('asbab-al-nuzul-wahidi', 'ulum-al-quran', 'sunni', 'ulum-al-quran', ['asbab-al-nuzul'], 'Asbab al-Nuzul — al-Wahidi', 'أسباب النزول الواحدي', 'al-Wahidi', 468),
    263: ('nawasikh-al-quran', 'ulum-al-quran', 'sunni', 'ulum-al-quran', ['nasikh-mansukh'], "Nawasikh al-Qur'an — Ibn al-Jawzi", 'نواسخ القرآن لابن الجوزي', 'Ibn al-Jawzi', 598),
    265: ('al-dhurriyya-al-tahira', 'sira', 'sunni', 'sira', [], 'al-Dhurriyya al-Tahira — al-Dulabi', 'الذرية الطاهرة النبوية', 'Abu Bishr al-Dulabi', 310),
    266: ('akhlaq-al-nabi', 'sira', 'sunni', 'sira', ['city', 'shamail'], 'Akhlaq al-Nabi — Abu al-Shaykh', 'أخلاق النبي لأبي الشيخ الأصبهاني', 'Abu al-Shaykh al-Isbahani', 369),
    267: ('hilyat-al-awliya', 'tarikh', 'sunni', 'tarajim', ['zuhd'], "Hilyat al-Awliya' — Abu Nu'aym", 'حلية الأولياء لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    268: ('dalail-al-nubuwwa-abu-nuaym', 'sira', 'sunni', 'sira', ['dalail'], "Dala'il al-Nubuwwa — Abu Nu'aym", 'دلائل النبوة لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    269: ('dalail-al-nubuwwa-bayhaqi', 'sira', 'sunni', 'sira', ['dalail'], "Dala'il al-Nubuwwa — al-Bayhaqi", 'دلائل النبوة للبيهقي', 'al-Bayhaqi', 458),
    270: ('dalail-al-nubuwwa-qiwam-al-sunna', 'sira', 'sunni', 'sira', ['dalail', 'sunna'], "Dala'il al-Nubuwwa — Qiwam al-Sunna", 'دلائل النبوة لقوام السنة', "Qiwam al-Sunna Isma'il al-Isbahani", 535),
    271: ('uyun-al-athar', 'sira', 'sunni', 'sira', [], "'Uyun al-Athar — Ibn Sayyid al-Nas", 'عيون الأثر', 'Ibn Sayyid al-Nas', 734),
    272: ('al-anwar-fi-shamail', 'sira', 'sunni', 'sira', ['shamail'], "al-Anwar fi Shama'il al-Nabi al-Mukhtar — al-Baghawi", 'الأنوار في شمائل النبي المختار', "al-Husayn ibn Mas'ud al-Baghawi", 516),
    273: ('akhbar-makka-azraqi', 'tarikh', 'sunni', 'tarajim', ['city'], 'Akhbar Makka — al-Azraqi', 'أخبار مكة للأزرقي', 'Abu al-Walid al-Azraqi', 223),
    274: ('tabaqat-ibn-sad', 'tarikh', 'sunni', 'tarajim', ['tabaqat'], "al-Tabaqat al-Kubra — Ibn Sa'd", 'الطبقات الكبرى لابن سعد', "Ibn Sa'd", 230),
    275: ('tarikh-khalifa', 'tarikh', 'sunni', 'tarajim', [], 'Tarikh Khalifa ibn Khayyat', 'تاريخ خليفة بن خياط', 'Khalifa ibn Khayyat', 240),
    276: ('al-ilal-ahmad', 'tarikh', 'sunni', 'tarajim', ['ilal'], "al-'Ilal wa-Ma'rifat al-Rijal — Ahmad ibn Hanbal", 'الجامع في العلل ومعرفة الرجال لأحمد بن حنبل', 'Ahmad ibn Hanbal', 241),
    277: ('al-tarikh-al-kabir', 'tarikh', 'sunni', 'tarajim', [], 'al-Tarikh al-Kabir — al-Bukhari', 'التاريخ الكبير للبخاري', 'al-Bukhari', 256),
    278: ('tarikh-al-madina-ibn-shabba', 'tarikh', 'sunni', 'tarajim', ['city'], 'Tarikh al-Madina — Ibn Shabba', 'تاريخ المدينة لابن شبة', 'Ibn Shabba al-Numayri', 262),
    279: ('akhbar-makka-fakihi', 'tarikh', 'sunni', 'tarajim', ['city'], 'Akhbar Makka — al-Fakihi', 'أخبار مكة للفاكهي', 'al-Fakihi', 275),
    280: ('masail-ahmad-abu-dawud', 'tarikh', 'sunni', 'tarajim', [], "Masa'il Ahmad, related by Abu Dawud", 'مسائل أحمد لأبي داود السجستاني', 'Abu Dawud al-Sijistani', 275),
    281: ('al-marifa-wa-l-tarikh', 'tarikh', 'sunni', 'tarajim', [], "al-Ma'rifa wa-l-Tarikh — Ya'qub ibn Sufyan", 'المعرفة والتاريخ ليعقوب بن سفيان', "Ya'qub ibn Sufyan al-Fasawi", 277),
    282: ('ansab-al-ashraf', 'tarikh', 'sunni', 'tarajim', [], 'Ansab al-Ashraf — al-Baladhuri', 'أنساب الأشراف للبلاذري', 'al-Baladhuri', 279),
    283: ('futuh-al-buldan', 'tarikh', 'sunni', 'tarajim', [], 'Futuh al-Buldan — al-Baladhuri', 'البلدان وفتوحها وأحكامها للبلاذري', 'al-Baladhuri', 279),
    284: ('tarikh-abu-zura', 'tarikh', 'sunni', 'tarajim', ['city'], "Tarikh Abi Zur'a al-Dimashqi", 'تاريخ أبي زرعة الدمشقي', "Abu Zur'a al-Dimashqi", 281),
    285: ('al-ahad-wa-l-mathani', 'tarikh', 'sunni', 'tarajim', ['sahaba'], "al-Ahad wa-l-Mathani — Ibn Abi 'Asim", 'الآحاد والمثاني لابن أبي عاصم', "Ibn Abi 'Asim", 287),
    286: ('tarikh-wasit', 'tarikh', 'sunni', 'tarajim', ['city'], 'Tarikh Wasit — Aslam ibn Sahl', 'تاريخ واسط لأسلم بن سهل الرزاز', 'Aslam ibn Sahl al-Razzaz', 292),
    287: ('tarikh-al-tabari', 'tarikh', 'sunni', 'tarajim', [], 'Tarikh al-Tabari', 'تاريخ الطبري', 'Ibn Jarir al-Tabari', 310),
    288: ('al-kuna-wa-l-asma-dulabi', 'tarikh', 'sunni', 'tarajim', [], "al-Kuna wa-l-Asma' — al-Dulabi", 'الكني والأسماء للدولابي', 'Abu Bishr al-Dulabi', 310),
    289: ('adab-al-shafii', 'tarikh', 'sunni', 'tarajim', [], "Adab al-Shafi'i wa-Manaqibuh — Ibn Abi Hatim", 'آداب الشافعي ومناقبه', 'Ibn Abi Hatim al-Razi', 327),
    290: ('al-wulat-wa-l-qudat', 'tarikh', 'sunni', 'tarajim', [], 'al-Wulat wa-l-Qudat — al-Kindi', 'كتاب الولاة وكتاب القضاة للكندي', 'Muhammad ibn Yusuf al-Kindi', 350),
    291: ('al-thiqat-ibn-hibban', 'tarikh', 'sunni', 'tarajim', ['rijal'], 'al-Thiqat — Ibn Hibban', 'الثقات لابن حبان', 'Ibn Hibban', 354),
    292: ('al-aghani', 'tarikh', 'sunni', 'tarajim', [], 'al-Aghani — Abu al-Faraj al-Isfahani', 'الأغاني لأبي الفرج الأصفهاني', 'Abu al-Faraj al-Isfahani', 360),
    293: ('tarikh-darayya', 'tarikh', 'sunni', 'tarajim', ['sahaba', 'city'], 'Tarikh Darayya — al-Khawlani', 'تاريخ داريا ومن نزل بها من الصحابة والتابعين للخولاني', "'Abd al-Jabbar al-Khawlani", 365),
    294: ('tabaqat-al-muhaddithin-bi-isbahan', 'tarikh', 'sunni', 'tarajim', ['city', 'tabaqat'], 'Tabaqat al-Muhaddithin bi-Isbahan — Abu al-Shaykh', 'طبقات المحدثين بأصبهان والواردين عليها', 'Abu al-Shaykh al-Isbahani', 369),
    295: ('tarikh-jurjan', 'tarikh', 'sunni', 'tarajim', ['city'], 'Tarikh Jurjan — al-Sahmi', 'تاريخ جرجان للسهمي', 'Hamza ibn Yusuf al-Sahmi', 345),
    296: ('akhbar-isbahan', 'tarikh', 'sunni', 'tarajim', ['city'], "Akhbar Isbahan — Abu Nu'aym", 'أخبار أصبهان لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    297: ('marifat-al-sahaba-abu-nuaym', 'tarikh', 'sunni', 'tarajim', ['sahaba'], "Ma'rifat al-Sahaba — Abu Nu'aym", 'معرفة الصحابة لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    298: ('al-irshad-khalili', 'tarikh', 'sunni', 'tarajim', [], "al-Irshad fi Ma'rifat 'Ulama' al-Hadith — al-Khalili", 'الإرشاد في معرفة علماء الحديث لأبي يعلى الخليلي', "Abu Ya'la al-Khalili", 446),
    299: ('al-istiab', 'tarikh', 'sunni', 'tarajim', ['sahaba'], "al-Isti'ab fi Ma'rifat al-Ashab — Ibn 'Abd al-Barr", 'الاستيعاب في معرفة الأصحاب لابن عبد البر', "Ibn 'Abd al-Barr", 463),
    300: ('al-asma-al-mubhama', 'tarikh', 'sunni', 'tarajim', ['mubhamat'], "al-Asma' al-Mubhama — al-Khatib", 'الأسماء المبهمة والأنباء المحكمة', 'al-Khatib al-Baghdadi', 463),
    301: ('tarikh-baghdad', 'tarikh', 'sunni', 'tarajim', ['city'], 'Tarikh Baghdad — al-Khatib', 'تاريخ بغداد للخطيب البغدادي', 'al-Khatib al-Baghdadi', 463),
    302: ('siyar-al-salaf', 'tarikh', 'sunni', 'tarajim', ['city'], 'Siyar al-Salaf al-Salihin — Qiwam al-Sunna', 'سير السلف الصالحين لإسماعيل بن محمد الأصبهاني', "Qiwam al-Sunna Isma'il al-Isbahani", 535),
    303: ('tarikh-dimashq', 'tarikh', 'sunni', 'tarajim', ['city'], "Tarikh Dimashq — Ibn 'Asakir", 'تاريخ دمشق لابن عساكر', "Ibn 'Asakir", 571),
    304: ('al-muntazam', 'tarikh', 'sunni', 'tarajim', [], 'al-Muntazam — Ibn al-Jawzi', 'المنتظم في تاريخ الأمم لابن الجوزي', 'Ibn al-Jawzi', 597),
    305: ('al-tadwin-fi-akhbar-qazwin', 'tarikh', 'sunni', 'tarajim', ['city'], "al-Tadwin fi Akhbar Qazwin — al-Rafi'i", 'التدوين في أخبار قزوين للرافعي', "'Abd al-Karim al-Rafi'i", 623),
    306: ('tarikh-al-islam', 'tarikh', 'sunni', 'tarajim', [], 'Tarikh al-Islam — al-Dhahabi', 'تاريخ الإسلام الذهبي', 'al-Dhahabi', 748),
    307: ('manaqib-abi-hanifa-dhahabi', 'tarikh', 'sunni', 'tarajim', [], 'Manaqib al-Imam Abi Hanifa wa-Sahibayh — al-Dhahabi', 'مناقب الإمام أبي حنيفة وصاحبيه', 'al-Dhahabi', 748),
    308: ('tarikh-ibn-abi-khaythama', 'tarikh', 'sunni', 'tarajim', [], 'Tarikh Ibn Abi Khaythama', 'تاريخ ابن أبي خيثمة', 'Ibn Abi Khaythama', 279),
    309: ('tabaqat-al-hanabila', 'tarikh', 'sunni', 'tarajim', ['tabaqat'], "Tabaqat al-Hanabila — Ibn Abi Ya'la", 'طبقات الحنابلة', "Ibn Abi Ya'la al-Hanbali", 526),
    310: ('dhayl-tarikh-baghdad', 'tarikh', 'sunni', 'tarajim', ['city'], 'Dhayl Tarikh Baghdad — Ibn al-Najjar', 'ذيل تاريخ بغداد لابن النجار', 'Ibn al-Najjar', 643),
    312: ('al-jarh-wa-l-tadil', 'tarikh', 'sunni', 'tarajim', ['rijal'], "al-Jarh wa-l-Ta'dil — Ibn Abi Hatim", 'الجرح والتعديل', 'Ibn Abi Hatim al-Razi', 327),
    313: ('al-fasl-li-l-wasl', 'tarikh', 'sunni', 'tarajim', [], 'al-Fasl li-l-Wasl al-Mudraj fi al-Naql — al-Khatib', 'الفصل للوصل المدرج في النقل', 'al-Khatib al-Baghdadi', 463),
    315: ('tabaqat-al-shafiiyya-al-kubra', 'tarikh', 'sunni', 'tarajim', ['tabaqat'], "Tabaqat al-Shafi'iyya al-Kubra — al-Subki", 'طبقات الشافعية الكبرى', 'Taj al-Din al-Subki', 771),
    316: ('tahdhib-al-kamal', 'tarikh', 'sunni', 'tarajim', ['rijal'], 'Tahdhib al-Kamal — al-Mizzi', 'تهذيب الكمال للمزي', 'al-Mizzi', 742),
    317: ('al-tarikh-al-awsat', 'tarikh', 'sunni', 'tarajim', [], 'al-Tarikh al-Awsat — al-Bukhari', 'التاريخ الأوسط', 'al-Bukhari', 256),
    318: ('al-mihan', 'tarikh', 'sunni', 'tarajim', [], "al-Mihan — Abu al-'Arab", 'كتاب المحن', "Abu al-'Arab al-Qayrawani", 333),
    319: ('fadail-al-sahaba-ahmad', 'tarikh', 'sunni', 'manaqib', ['sahaba'], "Fada'il al-Sahaba — Ahmad ibn Hanbal", 'فضائل الصحابة لأحمد بن حنبل', 'Ahmad ibn Hanbal', 241),
    320: ('fadail-uthman', 'tarikh', 'sunni', 'manaqib', ['sahaba'], "Fada'il 'Uthman ibn 'Affan — 'Abd Allah ibn Ahmad", 'فضائل عثمان بن عفان لعبد الله بن أحمد', "'Abd Allah ibn Ahmad ibn Hanbal", 290),
    321: ('fadail-al-khulafa', 'tarikh', 'sunni', 'manaqib', ['sahaba'], "Fada'il al-Khulafa' al-Rashidin — Abu Nu'aym", 'فضائل الخلفاء الراشدين لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    322: ('marifat-al-sahaba-ibn-manda', 'tarikh', 'sunni', 'manaqib', ['sahaba'], "Ma'rifat al-Sahaba — Ibn Manda", 'معرفة الصحابة', 'Ibn Manda', 395),
    323: ('al-zuhd-ibn-al-mubarak', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd wa-l-Raqa'iq — Ibn al-Mubarak", 'الزهد والرقائق لابن المبارك', "'Abd Allah ibn al-Mubarak", 180),
    324: ('al-zuhd-muafa', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd — al-Mu'afa ibn 'Imran", 'الزهد للمعافى بن عمران الموصلي', "al-Mu'afa ibn 'Imran al-Mawsili", 185),
    325: ('al-dua-ibn-fudayl', 'zuhd', 'sunni', 'zuhd', ['dua'], "al-Du'a' — Muhammad ibn Fudayl", 'الدعاء لمحمد بن فضيل الضبي', 'Muhammad ibn Fudayl al-Dabbi', 195),
    326: ('al-zuhd-waki', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd — Waki' ibn al-Jarrah", 'الزهد لوكيع بن الجراح', "Waki' ibn al-Jarrah", 197),
    327: ('al-zuhd-asad-ibn-musa', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Asad ibn Musa', 'الزهد لأسد بن موسى', 'Asad ibn Musa', 212),
    328: ('fadail-al-salat-abu-nuaym-fadl', 'zuhd', 'sunni', 'zuhd', ['salat'], "Fada'il al-Salat — al-Fadl ibn Dukayn", 'فضائل الصلاة للفضل بن دكين', 'al-Fadl ibn Dukayn', 218),
    329: ('fadail-al-quran-abu-ubayd', 'zuhd', 'sunni', 'zuhd', ['fadail-quran'], "Fada'il al-Qur'an — Abu 'Ubayd al-Qasim ibn Sallam", 'فضائل القرآن للقاسم بن سلام', "Abu 'Ubayd al-Qasim ibn Sallam", 224),
    330: ('al-zuhd-nuaym-ibn-hammad', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd — Nu'aym ibn Hammad", 'الزهد لنعيم بن حماد', "Nu'aym ibn Hammad", 228),
    331: ('al-ilm-abu-khaythama', 'zuhd', 'sunni', 'zuhd', ['ilm'], "al-'Ilm — Abu Khaythama", 'العلم لزهير بن حرب', 'Abu Khaythama Zuhayr ibn Harb', 234),
    332: ('al-zuhd-ahmad', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Ahmad ibn Hanbal', 'الزهد لأحمد بن حنبل', 'Ahmad ibn Hanbal', 241),
    333: ('al-zuhd-hannad', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Hannad ibn al-Sari', 'الزهد لهناد بن السري', 'Hannad ibn al-Sari', 243),
    334: ('al-birr-wa-l-sila-marwazi', 'zuhd', 'sunni', 'zuhd', ['adab'], 'al-Birr wa-l-Sila — al-Husayn al-Marwazi', 'البر والصلة للمروزي', 'al-Husayn ibn Harb al-Marwazi', 246),
    336: ('al-zuhd-abu-hatim', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Abu Hatim al-Razi', 'الزهد لأبي حاتم الرازي', 'Abu Hatim al-Razi', 275),
    337: ('al-zuhd-abu-dawud', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Abu Dawud', 'الزهد لأبي داود', 'Abu Dawud al-Sijistani', 275),
    338: ('al-amr-bi-l-maruf-ibn-abi-al-dunya', 'zuhd', 'sunni', 'zuhd', [], "al-Amr bi-l-Ma'ruf wa-l-Nahy 'an al-Munkar — Ibn Abi al-Dunya", 'الأمر بالمعروف والنهي عن المنكر لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    339: ('al-ahwal', 'zuhd', 'sunni', 'zuhd', ['akhira'], 'al-Ahwal — Ibn Abi al-Dunya', 'الأهوال لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    340: ('al-awliya', 'zuhd', 'sunni', 'zuhd', [], "al-Awliya' — Ibn Abi al-Dunya", 'الأولياء لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    341: ('al-ikhwan', 'zuhd', 'sunni', 'zuhd', [], 'al-Ikhwan — Ibn Abi al-Dunya', 'الإخوان لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    342: ('al-ju', 'zuhd', 'sunni', 'zuhd', [], "al-Ju' — Ibn Abi al-Dunya", 'الجوع لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    343: ('al-zuhd-ibn-abi-al-dunya', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd — Ibn Abi al-Dunya', 'الزهد لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    344: ('al-shukr', 'zuhd', 'sunni', 'zuhd', [], 'al-Shukr li-llah — Ibn Abi al-Dunya', 'الشكر لله لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    345: ('al-faraj-bad-al-shidda', 'zuhd', 'sunni', 'zuhd', [], "al-Faraj ba'd al-Shidda — Ibn Abi al-Dunya", 'الفرج بعد الشدة لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    346: ('al-marad-wa-l-kaffarat', 'zuhd', 'sunni', 'zuhd', [], 'al-Marad wa-l-Kaffarat — Ibn Abi al-Dunya', 'المرض والكفارات لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    347: ('al-manamat', 'zuhd', 'sunni', 'zuhd', [], 'al-Manamat — Ibn Abi al-Dunya', 'المنامات لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    348: ('al-iyal', 'zuhd', 'sunni', 'zuhd', [], "al-'Iyal — Ibn Abi al-Dunya", 'العيال', 'Ibn Abi al-Dunya', 281),
    349: ('al-hamm-wa-l-huzn', 'zuhd', 'sunni', 'zuhd', [], 'al-Hamm wa-l-Huzn — Ibn Abi al-Dunya', 'الهم والحزن لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    350: ('husn-al-zann-bi-llah', 'zuhd', 'sunni', 'zuhd', [], 'Husn al-Zann bi-llah — Ibn Abi al-Dunya', 'حسن الظن بالله لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    351: ('dhamm-al-malahi', 'zuhd', 'sunni', 'zuhd', [], 'Dhamm al-Malahi — Ibn Abi al-Dunya', 'ذم الملاهي لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    352: ('mujabu-al-dawa', 'zuhd', 'sunni', 'zuhd', [], "Mujabu al-Da'wa — Ibn Abi al-Dunya", 'مجابو الدعوة لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    353: ('al-ishraf', 'zuhd', 'sunni', 'zuhd', [], 'al-Ishraf fi Manazil al-Ashraf — Ibn Abi al-Dunya', 'الإشراف في منازل الأشراف', 'Ibn Abi al-Dunya', 281),
    354: ('al-tahajjud', 'zuhd', 'sunni', 'zuhd', [], 'al-Tahajjud wa-Qiyam al-Layl — Ibn Abi al-Dunya', 'التهجد وقيام الليل لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    355: ('al-tawba-ibn-abi-al-dunya', 'zuhd', 'sunni', 'zuhd', [], 'al-Tawba — Ibn Abi al-Dunya', 'التوبة لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    356: ('al-hilm', 'zuhd', 'sunni', 'zuhd', [], 'al-Hilm — Ibn Abi al-Dunya', 'الحلم لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    357: ('al-riqqa-wa-l-buka', 'zuhd', 'sunni', 'zuhd', [], "al-Riqqa wa-l-Buka' — Ibn Abi al-Dunya", 'الرقة والبكاء لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    358: ('al-sabr', 'zuhd', 'sunni', 'zuhd', [], "al-Sabr wa-l-Thawab 'alayh — Ibn Abi al-Dunya", 'الصبر والثواب عليه', 'Ibn Abi al-Dunya', 281),
    359: ('al-samt', 'zuhd', 'sunni', 'zuhd', [], 'al-Samt wa-Adab al-Lisan — Ibn Abi al-Dunya', 'الصمت وآداب اللسان', 'Ibn Abi al-Dunya', 281),
    360: ('al-aql-wa-fadluh', 'zuhd', 'sunni', 'zuhd', [], "al-'Aql wa-Fadluh — Ibn Abi al-Dunya", 'العقل وفضله لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    361: ('al-uqubat', 'zuhd', 'sunni', 'zuhd', [], "al-'Uqubat — Ibn Abi al-Dunya", 'العقوبات لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    362: ('al-mutamannin', 'zuhd', 'sunni', 'zuhd', [], 'al-Mutamannin — Ibn Abi al-Dunya', 'المتمنين لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    363: ('al-muhtadarin', 'zuhd', 'sunni', 'zuhd', [], 'al-Muhtadarin — Ibn Abi al-Dunya', 'المحتضرين لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    364: ('al-matar-wa-l-rad', 'zuhd', 'sunni', 'zuhd', [], "al-Matar wa-l-Ra'd wa-l-Barq — Ibn Abi al-Dunya", 'المطر والرعد والبرق لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    365: ('dhamm-al-ghiba', 'zuhd', 'sunni', 'zuhd', [], 'Dhamm al-Ghiba wa-l-Namima — Ibn Abi al-Dunya', 'ذم الغيبة والنميمة لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    366: ('sifat-al-janna-ibn-abi-al-dunya', 'zuhd', 'sunni', 'zuhd', ['akhira'], 'Sifat al-Janna — Ibn Abi al-Dunya', 'صفة الجنة لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    367: ('sifat-al-nar', 'zuhd', 'sunni', 'zuhd', ['akhira'], 'Sifat al-Nar — Ibn Abi al-Dunya', 'صفة النار لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    368: ('qasr-al-amal', 'zuhd', 'sunni', 'zuhd', [], 'Qasr al-Amal — Ibn Abi al-Dunya', 'قصر الأمل لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    369: ('qada-al-hawaij', 'zuhd', 'sunni', 'zuhd', [], "Qada' al-Hawa'ij — Ibn Abi al-Dunya", 'قضاء الحوائج لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    370: ('muhasabat-al-nafs', 'zuhd', 'sunni', 'zuhd', [], 'Muhasabat al-Nafs — Ibn Abi al-Dunya', 'محاسبة النفس لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    371: ('mudarat-al-nas', 'zuhd', 'sunni', 'zuhd', [], 'Mudarat al-Nas — Ibn Abi al-Dunya', 'مداراة الناس لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    372: ('hawatif-al-jinan', 'zuhd', 'sunni', 'zuhd', [], 'Hawatif al-Jinan — Ibn Abi al-Dunya', 'هواتف الجنان لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    373: ('al-zuhd-ibn-abi-asim', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd — Ibn Abi 'Asim", 'الزهد لابن أبي عاصم', "Ibn Abi 'Asim", 287),
    374: ('al-fitan-nuaym', 'zuhd', 'sunni', 'zuhd', ['fitan'], "al-Fitan — Nu'aym ibn Hammad", 'الفتن لنعيم بن حماد', "Nu'aym ibn Hammad", 228),
    375: ('fadail-al-quran-ibn-al-durays', 'zuhd', 'sunni', 'zuhd', ['fadail-quran'], "Fada'il al-Qur'an — Ibn al-Durays", 'فضائل القرآن لابن الضريس', 'Ibn al-Durays', 294),
    376: ('tazim-qadr-al-salat', 'zuhd', 'sunni', 'zuhd', ['salat'], "Ta'zim Qadr al-Salat — Muhammad ibn Nasr al-Marwazi", 'تعظيم قدر الصلاة للمروزي', 'Muhammad ibn Nasr al-Marwazi', 294),
    377: ('fadail-al-quran-firyabi', 'zuhd', 'sunni', 'zuhd', ['fadail-quran'], "Fada'il al-Qur'an — al-Firyabi", 'فضائل القرآن للفريابي', "Ja'far ibn Muhammad al-Firyabi", 301),
    378: ('al-amr-bi-l-maruf-khallal', 'zuhd', 'sunni', 'zuhd', [], "al-Amr bi-l-Ma'ruf wa-l-Nahy 'an al-Munkar — al-Khallal", 'الأمر بالمعروف والنهي عن المنكر للخلال', 'Abu Bakr al-Khallal', 311),
    379: ('al-hathth-ala-al-tijara', 'zuhd', 'sunni', 'zuhd', [], "al-Hathth 'ala al-Tijara wa-l-Sina'a — al-Khallal", 'الحث على التجارة والصناعة للخلال', 'Abu Bakr al-Khallal', 311),
    380: ('akhbar-wa-hikayat', 'zuhd', 'sunni', 'zuhd', [], 'Akhbar wa-Hikayat — al-Ghassani', 'أخبار وحكايات للغساني', 'Muhammad ibn al-Fayd al-Ghassani', 315),
    381: ('itilal-al-qulub', 'zuhd', 'sunni', 'zuhd', [], "I'tilal al-Qulub — al-Khara'iti", 'اعتلال القلوب للخرائطي', "al-Khara'iti", 327),
    382: ('shukr-allah-kharaiti', 'zuhd', 'sunni', 'zuhd', [], "Shukr Allah 'ala Ni'amih — al-Khara'iti", 'شكر الله على نعمه للخرائطي', "al-Khara'iti", 327),
    383: ('al-mujalasa', 'zuhd', 'sunni', 'zuhd', ['ilm'], "al-Mujalasa wa-Jawahir al-'Ilm — al-Dinawari", 'المجالسة وجواهر العلم للدينوري', 'Abu Bakr al-Dinawari', 333),
    384: ('al-zuhd-ibn-al-arabi', 'zuhd', 'sunni', 'zuhd', [], "al-Zuhd wa-Sifat al-Zahidin — Ibn al-A'rabi", 'الزهد وصفة الزاهدين لابن الأعرابي', "Ibn al-A'rabi", 340),
    385: ('akhlaq-al-ulama', 'zuhd', 'sunni', 'zuhd', ['ilm'], "Akhlaq al-'Ulama' — al-Ajurri", 'أخلاق العلماء للآجري', 'al-Ajurri', 360),
    386: ('al-dua-tabarani', 'zuhd', 'sunni', 'zuhd', ['dua'], "al-Du'a' — al-Tabarani", 'الدعاء للطبراني', 'al-Tabarani', 360),
    387: ('amal-al-yawm-wa-l-layla', 'zuhd', 'sunni', 'zuhd', ['dua'], "'Amal al-Yawm wa-l-Layla — Ibn al-Sunni", 'عمل اليوم والليلة لابن السني', 'Ibn al-Sunni', 364),
    388: ('al-tawbikh-wa-l-tanbih', 'zuhd', 'sunni', 'zuhd', [], 'al-Tawbikh wa-l-Tanbih — Abu al-Shaykh', 'التوبيخ والتنبيه', 'Abu al-Shaykh al-Isbahani', 369),
    389: ('tanbih-al-ghafilin', 'zuhd', 'sunni', 'zuhd', [], 'Tanbih al-Ghafilin — Abu al-Layth al-Samarqandi', 'تنبيه الغافلين بأحاديث سيد الأنبياء والمرسلين لسمرقندي', 'Abu al-Layth al-Samarqandi', 373),
    390: ('bahr-al-fawaid', 'zuhd', 'sunni', 'zuhd', [], "Bahr al-Fawa'id (Ma'ani al-Akhyar) — al-Kalabadhi", 'بحر الفوائد المسمى بمعاني الأخيار للكلاباذي', 'al-Kalabadhi', 384),
    391: ('al-targhib-ibn-shahin', 'zuhd', 'sunni', 'zuhd', [], "al-Targhib fi Fada'il al-A'mal — Ibn Shahin", 'الترغيب في فضائل الأعمال لابن شاهين', 'Ibn Shahin', 385),
    392: ('al-uzla', 'zuhd', 'sunni', 'zuhd', [], "al-'Uzla — al-Khattabi", 'العزلة للخطابي', 'al-Khattabi', 388),
    393: ('al-jalis-al-salih', 'zuhd', 'sunni', 'zuhd', [], "al-Jalis al-Salih al-Kafi — al-Mu'afa ibn Zakariyya", 'الجليس الصالح الكافي والأنيس الناصح الشافي المعافى بن زكريا', "al-Mu'afa ibn Zakariyya", 390),
    394: ('sifat-al-janna-abu-nuaym', 'zuhd', 'sunni', 'zuhd', ['akhira'], "Sifat al-Janna — Abu Nu'aym", 'صفة الجنة لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    395: ('fadail-al-quran-razi', 'zuhd', 'sunni', 'zuhd', ['fadail-quran'], "Fada'il al-Qur'an wa-Tilawatih — Abu al-Fadl al-Razi", 'فضائل القرآن وتلاوته للرازي', 'Abu al-Fadl al-Razi', 454),
    396: ('al-daawat-al-kabir', 'zuhd', 'sunni', 'zuhd', ['dua'], "al-Da'awat al-Kabir — al-Bayhaqi", 'الدعوات الكبير للبيهقي', 'al-Bayhaqi', 458),
    397: ('al-zuhd-al-kabir-bayhaqi', 'zuhd', 'sunni', 'zuhd', [], 'al-Zuhd al-Kabir — al-Bayhaqi', 'الزهد الكبير للبيهقي', 'al-Bayhaqi', 458),
    398: ('fadail-al-awqat', 'zuhd', 'sunni', 'zuhd', [], "Fada'il al-Awqat — al-Bayhaqi", 'فضائل الأوقات للبيهقي', 'al-Bayhaqi', 458),
    399: ('jami-bayan-al-ilm', 'zuhd', 'sunni', 'zuhd', ['ilm'], "Jami' Bayan al-'Ilm wa-Fadlih — Ibn 'Abd al-Barr", 'جامع بيان العلم وفضله لابن عبد البر', "Ibn 'Abd al-Barr", 463),
    400: ('iqtida-al-ilm-al-amal', 'zuhd', 'sunni', 'zuhd', ['ilm'], "Iqtida' al-'Ilm al-'Amal — al-Khatib", 'اقتضاء العلم العمل للخطيب', 'al-Khatib al-Baghdadi', 463),
    401: ('al-zuhd-khatib', 'zuhd', 'sunni', 'zuhd', ['city'], "al-Zuhd wa-l-Raqa'iq — al-Khatib", 'الزهد والرقائق للخطيب البغدادي', 'al-Khatib al-Baghdadi', 463),
    402: ('al-faqih-wa-l-mutafaqqih', 'zuhd', 'sunni', 'zuhd', [], 'al-Faqih wa-l-Mutafaqqih — al-Khatib', 'الفقيه والمتفقه للخطيب', 'al-Khatib al-Baghdadi', 463),
    403: ('al-birr-wa-l-sila-ibn-al-jawzi', 'zuhd', 'sunni', 'zuhd', ['adab'], 'al-Birr wa-l-Sila — Ibn al-Jawzi', 'البر والصلة لابن الجوزي', 'Ibn al-Jawzi', 597),
    404: ('al-thabat-inda-al-mamat', 'zuhd', 'sunni', 'zuhd', [], "al-Thabat 'ind al-Mamat — Ibn al-Jawzi", 'الثبات عند الممات لابن الجوزي', 'Ibn al-Jawzi', 597),
    405: ('dhamm-al-hawa', 'zuhd', 'sunni', 'zuhd', [], 'Dhamm al-Hawa — Ibn al-Jawzi', 'ذم الهوى لابن الجوزي', 'Ibn al-Jawzi', 597),
    406: ('muthir-al-gharam', 'zuhd', 'sunni', 'zuhd', [], 'Muthir al-Gharam al-Sakin — Ibn al-Jawzi', 'مثير الغرام الساكن إلى أشرف الأماكن لابن الجوزي', 'Ibn al-Jawzi', 597),
    407: ('al-targhib-fi-al-dua', 'zuhd', 'sunni', 'zuhd', ['dua'], "al-Targhib fi al-Du'a' — 'Abd al-Ghani al-Maqdisi", 'الترغيب في الدعاء والحث عليه لعبد الغني المقدسي', "'Abd al-Ghani al-Maqdisi", 600),
    408: ('sifat-al-nifaq-abu-nuaym', 'zuhd', 'sunni', 'zuhd', [], "Sifat al-Nifaq wa-Na't al-Munafiqin — Abu Nu'aym", 'صفة النفاق ونعت المنافقين لأبي نعيم', "Abu Nu'aym al-Isbahani", 430),
    409: ('rawdat-al-uqala', 'zuhd', 'sunni', 'zuhd', [], "Rawdat al-'Uqala' — Ibn Hibban", 'روضة العقلاء لابن حبان', 'Ibn Hibban', 354),
    410: ('al-tabsira', 'zuhd', 'sunni', 'zuhd', [], 'al-Tabsira — Ibn al-Jawzi', 'التبصرة لابن الجوزي', 'Ibn al-Jawzi', 597),
    411: ('al-adab-ibn-abi-shayba', 'zuhd', 'sunni', 'akhlaq', ['adab'], 'al-Adab — Ibn Abi Shayba', 'الأدب لابن أبي شيبة', 'Ibn Abi Shayba', 235),
    412: ('al-wara-ahmad', 'zuhd', 'sunni', 'akhlaq', [], "al-Wara' — Ahmad ibn Hanbal (riwayat al-Marwazi)", 'الورع لأحمد رواية المروزي', 'Ahmad ibn Hanbal', 241),
    413: ('al-wara-ibn-abi-al-dunya', 'zuhd', 'sunni', 'akhlaq', [], "al-Wara' — Ibn Abi al-Dunya", 'الورع لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    414: ('makarim-al-akhlaq-ibn-abi-al-dunya', 'zuhd', 'sunni', 'akhlaq', ['adab'], 'Makarim al-Akhlaq — Ibn Abi al-Dunya', 'مكارم الأخلاق لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    415: ('istina-al-maruf', 'zuhd', 'sunni', 'akhlaq', [], "Istina' al-Ma'ruf — Ibn Abi al-Dunya", 'اصطناع المعروف', 'Ibn Abi al-Dunya', 281),
    416: ('al-tawadu-wa-l-khumul', 'zuhd', 'sunni', 'akhlaq', [], "al-Tawadu' wa-l-Khumul — Ibn Abi al-Dunya", 'التواضع والخمول لابن أبي الدنيا', 'Ibn Abi al-Dunya', 281),
    417: ('al-muruwwa', 'zuhd', 'sunni', 'akhlaq', [], 'al-Muruwwa — Ibn al-Marzuban', 'المروءة لابن المرزبان', 'Muhammad ibn Khalaf ibn al-Marzuban', 309),
    418: ('masawi-al-akhlaq', 'zuhd', 'sunni', 'akhlaq', ['adab'], "Masawi' al-Akhlaq — al-Khara'iti", 'مساوئ الأخلاق للخرائطي', "al-Khara'iti", 327),
    419: ('makarim-al-akhlaq-kharaiti', 'zuhd', 'sunni', 'akhlaq', ['adab'], "Makarim al-Akhlaq — al-Khara'iti", 'مكارم الأخلاق للخرائطي', "al-Khara'iti", 327),
    420: ('makarim-al-akhlaq-tabarani', 'zuhd', 'sunni', 'akhlaq', ['adab'], 'Makarim al-Akhlaq — al-Tabarani', 'مكارم الأخلاق للطبراني', 'al-Tabarani', 360),
    421: ('adab-al-suhba', 'zuhd', 'sunni', 'akhlaq', [], "Adab al-Suhba — Abu 'Abd al-Rahman al-Sulami", 'آداب الصحبة للسلمي', "Abu 'Abd al-Rahman al-Sulami", 412),
    422: ('al-adab-bayhaqi', 'zuhd', 'sunni', 'akhlaq', ['adab'], 'al-Adab — al-Bayhaqi', 'الآداب للبيهقي', 'al-Bayhaqi', 458),
    423: ('al-bukhala', 'zuhd', 'sunni', 'akhlaq', ['city'], "al-Bukhala' — al-Khatib", 'البخلاء للخطيب البغدادي', 'al-Khatib al-Baghdadi', 463),
    424: ('al-tatfil', 'zuhd', 'sunni', 'akhlaq', ['city'], 'al-Tatfil — al-Khatib', 'التطفيل للخطيب البغدادي', 'al-Khatib al-Baghdadi', 463),
    425: ('al-qussas-wa-l-mudhakkirin', 'usul', 'sunni', 'mawduat', [], 'al-Qussas wa-l-Mudhakkirin — Ibn al-Jawzi', 'القصاص والمذكرين لابن الجوزي', 'Ibn al-Jawzi', 597),
}
WORKS_BY_KEY = {v[0]: (i, *v) for i, v in WORKS.items()}
WORK_SPLIT = 25_000_000       # a language file larger than this is cut into parts (ara-1.json …): GitHub takes 100 MB
FOLDER.update({v[0]: _hkg_folder(v[5]) for v in WORKS.values()})


def classify(entries: list[dict]) -> None:
    """genre and tags of every hadith book (GENRE) into its catalog entry."""
    for e in entries:
        g = GENRE.get(e.get("book") or "")
        if e.get("kind") == "hadith" and g:
            e["genre"], e["tags"] = g[0], list(g[1])


def hkg_description(key: str, n: int | None = None) -> str:
    _i, _k, _code, _title, _ar, compiler, year, dar, tabaa = HKG_BY_KEY[key]
    printed = ", ".join(x for x in (dar, f"{tabaa} printing" if tabaa else "") if x)
    return (f"Compiled by {compiler} (d. {year}). Arabic, as hadith-kg gives it (CC BY 4.0); numbered as its source "
            "numbers them, each hadith with its page in the printed edition"
            + (f" ({printed})" if printed else "")
            + "; the Prophet's hadith and the words of the Companions and the Followers alike, each marked in the data (type).")


def _book_entry(tradition: str, key: str, title: str, ar: str, languages: list[str], license: str | None,
                credit: str, hadith: int | None, description: str) -> dict:
    return {"id": FOLDER[key], "title": title, "title_ar": ar,
            "kind": "hadith", "tradition": tradition, "format": "isnady",
            "location": f"hadith/{tradition}/{FOLDER[key]}/book.json",
            "book": key, "languages": languages, "license": license, "hadith": hadith,
            "source_name": f"isnady-data: {title}", "source_key": f"isnady-{key}", "description": description,
            **({"genre": GENRE[key][0], "tags": list(GENRE[key][1])} if key in GENRE else {})}


def own_entries(counts: dict | None = None, langs: dict | None = None) -> list[dict]:
    """The catalog entries of isnady-data. counts / langs: what a mirror actually holds (else the known values)."""
    counts, langs = counts or {}, langs or {}
    out = []
    for key in FAWAZ:
        title, ar, codes, n = FAWAZ[key]
        codes = langs.get(key) or codes.split()
        out.append(_book_entry("sunni", key, title, ar, codes, "Unlicense", CREDIT["fawaz"], counts.get(key, n),
                               (f"Compiled by {COMPILER[key]}. " if COMPILER[key] else "")
                               + f"Arabic and {len(codes) - 1} translations ("
                               + ", ".join(LANG[c][0] for c in codes if c != "ara") + f"); {GRADERS_FAWAZ}."))
    for key, n in (("ahmad", 26363), ("darimi", 3367)):
        title, ar, *_ = OHD[key]
        out.append(_book_entry("sunni", key, title, ar, langs.get(key) or ["ara"], "ODbL-1.0", CREDIT["ohd"],
                               counts.get(key, n), f"Compiled by {COMPILER[key]}. Arabic with full diacritics."))
    for key, n in (("riyad", 1896), ("shamail", 402), ("bulugh", 1358), ("adab", 1326), ("mishkat", 4427)):
        title, ar, _path = HJ[key]
        out.append(_book_entry("sunni", key, title, ar, langs.get(key) or ["ara", "eng"], None, CREDIT["hj"],
                               counts.get(key, n), f"Compiled by {COMPILER[key]}. Arabic and English, by chapter."))
    for key, (title, ar, compiler, files) in TQ.items():
        out.append(_book_entry("shia", key, title, ar, langs.get(key) or ["ara", "eng"], None, CREDIT["tq"],
                               counts.get(key),
                               f"Compiled by {compiler}. Arabic and English"
                               + (", with the grades of al-Majlisi (Mir'at al-'Uqul) and al-Behbudi (Sahih al-Kafi)"
                                  if key == "kafi" else "")
                               + (f"; {len(files)} volumes, numbered volume:hadith" if len(files) > 1 else "") + "."))
    for key, (title, ar, *_rest) in OI_HADITH.items():
        out.append(_book_entry(OI_TRADITION.get(key, "shia"), key, title, ar, langs.get(key) or ["ara"], None, CREDIT["openiti"],
                               counts.get(key), OI_HADITH_DESCRIPTION[key]))
    for key, (_i, _k, _code, title, ar, *_rest) in HKG_BY_KEY.items():
        out.append(_book_entry("sunni", key, title, ar, langs.get(key) or ["ara"], HKG_LICENSE, CREDIT["hkg"],
                               counts.get(key), hkg_description(key)))
    for e in rijal():
        e = dict(e)
        for k in ("origin", "source_name", "source_key"):      # the database keys of the rijal works: in isnady's code
            e.pop(k, None)
        e["location"] = f"rijal/{e['tradition']}/{FOLDER[e['id']]}.md"
        e["id"] = FOLDER[e["id"]]
        e["description"] = e["description"].replace(" From the OpenITI corpus (licence not stated there, so kept on "
                                                    "this computer only).", "")
        out.append(e)
    return out


OWN_DESCRIPTION = ("isnady's own repository: the Qur'an and its translations, every Sunni and Shia hadith collection, "
                   "the sira, the lives of the scholars and the rijal works isnady reads, in one place and one format.")


def own_catalog(counts: dict | None = None, langs: dict | None = None) -> dict:
    return {"schema": SCHEMA, "id": "isnady", "name": "isnady — all sources (default)",
            "description": OWN_DESCRIPTION,
            "homepage": OWN, "url": OWN_CATALOG, "default": True, "entries": own_entries(counts, langs)}


def external_catalogs() -> list[dict]:
    def repo(rid, name, homepage, description, entries):
        return {"schema": SCHEMA, "id": rid, "name": name, "description": description, "homepage": homepage,
                "entries": entries}
    return [
        repo("fawazahmed0", "fawazahmed0/hadith-api", FAWAZ_ORIGIN["url"],
             "Ten collections in Arabic and up to eight translations, with grades (Unlicense).",
             [fawaz(k, FAWAZ_INDEX, False) for k in FAWAZ]),
        repo("open-hadith-data", "Open Hadith Data", OHD_ORIGIN["url"],
             "The nine books in Arabic with diacritics, seven with a commentary of every hadith (ODbL).",
             [ohd(k, None, "-ohd", False) for k in OHD]),
        repo("hadith-json", "hadith-json (sunnah.com)", HJ_ORIGIN["url"],
             "Seventeen books in Arabic and English from sunnah.com (50,884 hadith; no licence given).",
             [hj(k, "-hj") for k in HJ]),
        repo("lk-hadith-corpus", "LK Hadith Corpus", LK_ORIGIN["url"],
             "The six books in Arabic and English, isnad and matn marked apart, with grades (39,038 hadith).",
             [lk(k) for k in LK]),
        repo("hadith-data-sets", "Hadith-Data-Sets", HDS_ORIGIN["url"],
             "The nine books in Arabic (62,169 hadith).", [hds(k) for k in HDS]),
        repo("huggingface-meeatif", "Hugging Face — meeAtif/hadith_datasets", HF_ORIGIN["url"],
             "The six books in Arabic and English with chapter titles and grades (MIT, as declared).",
             [hf(k) for k in HF]),
        repo("thaqalayn", "Thaqalayn (Shia)", TQ_ORIGIN["url"],
             "Sixteen Shia collections — al-Kafi, al-Saduq's books, al-Mufid, al-Tusi, al-Nu'mani … — in Arabic and "
             "English, al-Kafi with al-Majlisi's and al-Behbudi's grades.", [tq(k) for k in TQ]),
        repo("openiti", "OpenITI (rijal)", OPENITI_ORIGIN["url"],
             "The rijal works isnady reads from the OpenITI corpus: Ibn Hajar's Taqrib and al-Najashi's Rijal.",
             rijal()),
    ]


# ================================================================== writing
def write_json(path: Path, data: dict, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) if compact else \
        json.dumps(data, ensure_ascii=False, indent=1)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "isnady-data builder"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise
    raise RuntimeError(url)


def fetch_json(url: str):
    return json.loads(fetch(url).decode("utf-8-sig"))


def _clean(value) -> str:
    from isnady.data.importers.table import _clean as clean
    return clean(value)


def _num(value) -> tuple[str, float | None]:
    from isnady.data.importers.table import _number
    return _number(value)


def write_book(target: Path, tradition: str, key: str, title: str, ar: str, compiler: str, license: str | None,
               credit: str, hadiths: list[dict], langs: dict[str, dict], kind: str = "hadith",
               split: int | None = None) -> tuple[int, list[str]]:
    """One book in isnady's format: book.json (numbers, chapters, references, grades) and a file per language — or,
    given split, a language larger than it in parts (ara-1.json, ara-2.json …, its "files" in book.json)."""
    folder = target / kind / tradition / FOLDER[key]
    codes = [c for c in LANG if c in langs and langs[c]["texts"]]
    parts: dict[str, list[dict]] = {}
    if split:
        for c in codes:
            size = sum(len(t.encode()) for t in langs[c]["texts"].values())
            if size > split:
                n, chunk, cur, out = -(-size // split), size // -(-size // split) + 1, 0, [{}]
                for k, t in langs[c]["texts"].items():
                    if cur > chunk * len(out) and len(out) < n:
                        out.append({})
                    out[-1][k] = t
                    cur += len(t.encode())
                parts[c] = out
        for old in folder.glob("*.json") if folder.exists() else []:
            if old.name != "book.json":
                old.unlink()
    book = {"schema": "isnady-book/1", "key": key, "title": title, "title_ar": ar, "tradition": tradition,
            "compiler": compiler, "license": license, "credit": credit,
            "languages": {c: {**({"files": [f"{c}-{i}.json" for i in range(1, len(parts[c]) + 1)]} if c in parts
                                 else {"file": f"{c}.json"}), "name": LANG[c][0], "direction": LANG[c][1],
                              **({"author": langs[c]["author"]} if langs[c].get("author")
                                 and langs[c]["author"] != "Unknown" else {})} for c in codes},
            "hadiths": hadiths}
    book.pop("credit")                             # credits are in README.md only: no other name in the data
    write_json(folder / "book.json", book, compact=True)
    for c in codes:
        if c in parts:
            for i, texts in enumerate(parts[c], 1):
                write_json(folder / f"{c}-{i}.json", {"language": c, "part": i, "sections": langs[c].get("sections", {}),
                                                     "texts": texts}, compact=True)
            continue
        write_json(folder / f"{c}.json", {"language": c, "sections": langs[c].get("sections", {}),
                                          "texts": langs[c]["texts"]}, compact=True)
    print(f"  {kind}/{tradition}/{key}: {len(hadiths):,} {'hadith' if kind == 'hadith' else 'reports'}, "
          f"{', '.join(c + (f' in {len(parts[c])} parts' if c in parts else '') for c in codes)}")
    return len(hadiths), codes


def _unique(hadiths: dict) -> list[dict]:
    out = []
    for h in hadiths.values():
        h = dict(h)
        h["grades"] = [list(g) for g in dict.fromkeys(tuple(g) for g in h.get("grades", []))]
        if not h["grades"]:
            h.pop("grades")
        if not h.get("refs"):
            h.pop("refs", None)
        out.append(h)
    return sorted(out, key=lambda h: (h.get("sort") is None, h.get("sort") or 0, h["n"]))


def convert_fawaz(target: Path, index: dict, key: str, only: set[str] | None):
    title, ar, _codes, _n = FAWAZ[key]
    hadiths: dict[str, dict] = {}
    langs: dict[str, dict] = {}
    for ed in index[key]["collection"]:
        code = ed["name"].split("-")[0]
        if (ed["name"].startswith("ara-") and ed["name"][-1].isdigit()) or code in langs or code not in LANG:
            continue
        if only and code not in only:
            continue
        data = fetch_json(f"{FAWAZ_RAW}/editions/{ed['name']}.min.json")
        texts = {}
        for item in data.get("hadiths", []):
            n, sort = _num(item.get("hadithnumber"))
            if not n:
                continue
            ref = item.get("reference") or {}
            h = hadiths.setdefault(n, {"n": n, "sort": sort, "refs": {}, "grades": []})
            if isinstance(ref.get("book"), int):
                h["s"] = ref["book"]
            if ref.get("book") is not None and ref.get("hadith") is not None:
                h["refs"]["in-book"] = f"{ref['book']}:{ref['hadith']}"
            an, _ = _num(item.get("arabicnumber"))
            if an:
                h["refs"]["arabic"] = an
            for g in item.get("grades") or []:
                if isinstance(g, dict) and g.get("grade"):
                    h["grades"].append(((g.get("name") or "Unknown").strip(), g["grade"].strip()))
            text = (item.get("text") or "").strip()
            if text:
                texts[n] = text
        sections = {str(k): v for k, v in (data["metadata"].get("sections") or {}).items() if v and str(k) != "0"}
        langs[code] = {"texts": texts, "sections": sections, "author": ed.get("author")}
    return write_book(target, "sunni", key, title, ar, COMPILER[key], "Unlicense", CREDIT["fawaz"], _unique(hadiths),
                      langs)


def convert_ohd(target: Path, key: str):
    import csv
    import io
    title, ar, folder, _stem, _s = OHD[key]
    rows = list(csv.reader(io.StringIO(fetch(f"{OHD_URL}/{folder}/{ohd_file(key)}").decode("utf-8-sig"))))
    hadiths, texts = {}, {}
    for r in rows:
        if len(r) < 2:
            continue
        n, sort = _num(r[0])
        text = _clean(r[1])
        if n and text:
            hadiths[n] = {"n": n, "sort": sort}
            texts[n] = text
    return write_book(target, "sunni", key, title, ar, COMPILER[key], "ODbL-1.0", CREDIT["ohd"], _unique(hadiths),
                      {"ara": {"texts": texts}})


def convert_hj(target: Path, key: str):
    title, ar, path = HJ[key]
    data = fetch_json(f"{HJ_URL}/{path}.json")
    hadiths, ara, eng = {}, {}, {}
    for item in data.get("hadiths", []):
        n, sort = _num(item.get("idInBook"))
        if not n:
            continue
        hadiths[n] = {"n": n, "sort": sort, "s": item.get("chapterId")}
        if item.get("arabic"):
            ara[n] = _clean(item["arabic"])
        en = item.get("english") or {}
        text = " ".join(x for x in (_clean(en.get("narrator")), _clean(en.get("text"))) if x)
        if text:
            eng[n] = text
    chapters = data.get("chapters") or []
    return write_book(target, "sunni", key, title, ar, COMPILER[key], None, CREDIT["hj"], _unique(hadiths),
                      {"ara": {"texts": ara, "sections": {str(c["id"]): c.get("arabic") for c in chapters if c.get("arabic")}},
                       "eng": {"texts": eng, "sections": {str(c["id"]): c.get("english") for c in chapters
                                                         if c.get("english")}}})


def convert_tq(target: Path, key: str):
    import re
    title, ar, compiler, files = TQ[key]
    hadiths, ara, eng, sections = {}, {}, {}, {}
    graders = [(g["field"], g["grader"]) for g in TQ_MAPPING["grades"]]
    for vol, f in enumerate(files, 1):
        multi = len(files) > 1
        for item in fetch_json(f"{TQ_URL}/{f}.json"):
            n, sort = _num(item.get("id"))
            if not n:
                continue
            if multi:
                n, sort = f"{vol}:{n}", vol * 100000 + (sort or 0)
            cat = item.get("categoryId")
            s = (vol * 1000 + cat) if multi and isinstance(cat, int) else cat
            h = {"n": n, "sort": sort, "s": s, "grades": []}
            for field, grader in graders:
                raw = _clean(item.get(field))
                m = re.search(r":\s*([^\n]+)", raw)
                grade = (m.group(1) if m else "").strip()
                grade = re.split(r"\s+-\s+", grade)[0].strip()
                if grade and "لم يخرجه" not in grade:
                    h["grades"].append((grader, grade))
            hadiths[n] = h
            if item.get("arabicText"):
                ara[n] = _clean(item["arabicText"])
            if item.get("englishText"):
                eng[n] = _clean(item["englishText"])
            if s is not None and item.get("category"):
                sections[str(s)] = item["category"] + (f" (volume {vol})" if multi else "")
    return write_book(target, "shia", key, title, ar, compiler, None, CREDIT["tq"], _unique(hadiths),
                      {"ara": {"texts": ara}, "eng": {"texts": eng, "sections": sections}})


_OI_PAGE = re.compile(r"PageV(\d+)P\d+")
_OI_MARK = re.compile(r"PageV\d+P\d+|\bms\d+\b")
_OI_FOOTNOTE = re.compile(r"\s*\(\s*\d{1,3}\s*\)")
_OI_LEAD = re.compile(r"^[\s()*\-–0-9]+")
_OI_HEADNUM = re.compile(r"^\s*(\d{1,9})\s*-?\s+(.*)$", re.S)
_OI_VARIANT = re.compile(r"^\d{1,3}\s+\d{1,3}\s+")           # "49 1" after "491491": the variant's own numbers
_OI_TELLS = re.compile(r"^(?:و?حدثن[اي]|و?أخبرن[اي]|و?اخبرن[اي]|و?ثنا|و?نا|و?أنا|و?أنبأ(?:نا)?|و?سمعت|و?قال|عن)\s")
_OI_INLINE = re.compile(r"(?:^|(?<=\s))(\d{1,5})(\s*-\s+|\s+)(?=[^\s\d\-])")


# a hadith the corpus left on its chapter's heading line ("باب التيمم (1263) 1 محمد بن علي …", "باب … 89 - 1 أخبرني
# …", "باب … 5305 في رواية …"): the edition's number, with a second number or a dash (or two digits at least)
_OI_IN_HEADING = re.compile(r"\s[\[(]?\d{1,4}[\])]?\s*\*?\s*(?:(?:-\s*)?\d{1,4}\s*-?|-)\s+(?=[^\d\s\-)\]])"
                            r"|\s\d{2,4}\s+(?=[^\d\s\-)\]])")


# the compiler's words the corpus left on the heading line: "باب … قال الشيخ رحمه الله: …", "باب … قد بينا في كتاب …"
# 0.8.7: the words with which al-Tusi begins his own explanation or quotes the Qur'an ("قال الله تعالى", "يدل على
# ذلك", "اختلف أصحابنا"), the ziyarat's first words ("فإذا أردت"), and a chain the corpus left there ("علي بن الحسن بن
# فضال عن …": a man with his father, then "عن")
_OI_SAID_IN_HEADING = re.compile(r"\s(?:قال الشيخ|وقال الشيخ|قد بينا|هذه المسأله|هذه المسألة|اخبرني|أخبرني|وأخبرني|"
                                 r"واخبرني|محمد بن يعقوب|الحسين بن سعيد|أحمد بن محمد|احمد بن محمد|"
                                 r"ذكر الشيخ|والذي يدل على ذلك|قال الله تعالى|قال الله عز وجل|ظاهر القرآن|ظاهر قوله تعالى|يدل على ذلك|"
                                 r"وقد بينا|وقد ذكرنا|اختلف أصحابنا|يشتمل هذا الباب|الخبر الذي أوردناه|فإذا أردت|"
                                 r"ثم حول وجهك|إذا ثبت بما قدمناه)(?!\w)"
                                 r"|\s(?=[^\s\d]+(?:\s+(?:بن|ابن)\s+[^\s\d]+)+\s+عن\s)")
_OI_OLD_CHAIN = re.compile(r"(?:و?(?:اخبرني|أخبرني)|محمد بن يعقوب|الحسين بن سعيد|أحمد بن محمد|احمد بن محمد)(?!\w)")
# which of them begin a chain: the rest are the compiler's words
_OI_CHAIN_IN_HEADING = re.compile(r"(?:و?(?:اخبرني|أخبرني)|محمد بن يعقوب|الحسين بن سعيد|أحمد بن محمد|احمد بن محمد|"
                                  r"[^\s\d]+(?:\s+(?:بن|ابن)\s+[^\s\d]+)+\s+عن)(?!\w)")


def _oi_plain(text: str) -> tuple[str, list[int]]:
    """The text without its page and manuscript marks, each run of blanks one blank ("قال ms0017 الشيخ" → "قال
    الشيخ"), and where each of its letters stands in the text."""
    out, at, i = [], [], 0
    for mark in list(_OI_MARK.finditer(text)) + [None]:
        end = mark.start() if mark else len(text)
        for j in range(i, end):
            if text[j].isspace() and out and out[-1] == " ":
                continue
            out.append(" " if text[j].isspace() else text[j])
            at.append(j)
        if mark:
            if not out or out[-1] != " ":
                out.append(" ")
                at.append(mark.start())
            i = mark.end()
    at.append(len(text))
    return "".join(out), at


@lru_cache(maxsize=1)
def _oi_name_words() -> frozenset:
    from isnady.core.isnad import _name_words
    return frozenset(_name_words())


def _oi_name_word(word: str) -> bool:
    from isnady.core.normalize import normalize
    return normalize(word) in _oi_name_words()


def _oi_said_ok(plain: str, found) -> bool:
    """A chain known by "X بن Y عن" alone begins with a name the read chains have ("علي بن الحسن بن فضال عن"), not a
    word of the chapter's name ("في الافطار بن الحسن")."""
    if found.group().strip():
        return True
    first = plain[found.end():].split()
    return bool(first) and _oi_name_word(first[0])


def _oi_split_heading(text: str) -> tuple[str, str, str]:
    """(the heading, what follows it on the same line or "", and what that is: "entry" — a hadith — or "para" — the
    compiler's words). Looked for without the page and manuscript marks, cut where they stand in the text (0.8.7)."""
    plain, where = _oi_plain(text)
    lead = re.match(r"[\s\[(*]*\d+\s*-?\s*", plain)
    at = lead.end() if lead else 0
    # a number that is the chapter's own ("(1) - 13 باب …") or has too little after it is no hadith (0.8.7: such a
    # number before the chapter's name no longer hides the compiler's words after it)
    m = next((k for k in _OI_IN_HEADING.finditer(plain, at) if len(plain[k.end():].split()) >= 3
              and not plain[k.end():].lstrip().startswith("باب")), None)
    said = next((k for k in _OI_SAID_IN_HEADING.finditer(plain, at) if _oi_said_ok(plain, k)), None)
    if said and (m is None or said.start() < m.start()):
        start = said.start()
        before = plain[:start].split()
        if not said.group().strip() and len(before) > 2 and _oi_name_word(before[-1]):
            # "… الزكاة الحسن علي بن محمد ابن الزبير عن …": the man's first name, before the one with his father
            start = plain.rindex(before[-1], 0, start) - 1
        cut = where[start]
        rest = text[cut:].strip()
        chain = _OI_CHAIN_IN_HEADING.match(plain[said.start():].strip())
        # a chain, or al-Mufid's or al-Tusi's words; a chain known by "X بن Y عن" alone (0.8.7) is "chain": in a
        # book numbered by counting (al-Istibsar) it is kept beside the hadith before it, so no number moves
        return text[:cut], rest, ("para" if not chain else "entry" if _OI_OLD_CHAIN.match(chain.group()) else "chain")
    if m is None:
        return text, "", ""
    cut = where[m.start()]
    return text[:cut], text[cut:].strip(), "entry"


def _oi_heading(text: str) -> str:
    text = _OI_FOOTNOTE.sub("", _OI_MARK.sub("", text))
    text = re.sub(r"[*()\[\]]", " ", text)
    text = re.sub(r"^\s*\d+\s*-?\s*", "", text)
    return re.sub(r"\s+", " ", text).strip(" .:-")


def _oi_text(parts: list[str]) -> str:
    """The paragraphs of one hadith as they are written: no page or manuscript mark, no footnote number. A paragraph
    the corpus begins after a page mark is the same sentence going on to the next page: it joins the one before."""
    out: list[str] = []
    turned = False                                   # the part before ended at a page mark
    for raw in parts:
        p = _OI_FOOTNOTE.sub("", _OI_MARK.sub("", raw))
        p = re.sub(r"\s+", " ", p).strip()
        if p:
            if turned and out:
                out[-1] += " " + p
            else:
                out.append(p)
        turned = bool(re.search(r"PageV\d+P\d+\s*(?:\bms\d+\s*)?$", raw.strip()))
    return "\n".join(out)


def read_openiti_hadith(text: str, how: str, by_volume: bool) -> tuple[list[dict], dict, dict]:
    """A hadith collection of the OpenITI corpus: (hadiths for book.json, {number: Arabic text}, {section: title}).

    how: "inline" — a hadith begins where the edition's number stands, "12 - " or "12 " (al-Faqih); "named" — the same,
    each heading a man's name taken whole (al-Kashshi); "printed" — each hadith is
    an entry ("### $") with the edition's number first, "(12) 3 - " (al-Tahdhib); "counted" — each hadith is an entry,
    numbered in the order of the volume (al-Istibsar, whose file keeps only the numbers within each chapter).
    An entry that begins with a verse in brackets is not a new hadith but the text going on. A number that does not
    follow the one before (a misread "88" for 188) is the next number; the words of the compiler before the first
    hadith of a chapter are kept as their own item, numbered after the hadith before them ("12.1")."""
    body = text.split("#META#Header#End#", 1)[-1].split("\n")
    vol_of, nxt = [0] * len(body), 1
    for i in range(len(body) - 1, -1, -1):          # a page mark ends its page: a line is in the volume marked next
        pages = _OI_PAGE.findall(body[i])
        if pages:
            nxt = int(pages[0])
        vol_of[i] = nxt
    # paragraphs: (kind, text, volume) — kind "head<level>", "entry" or "para"
    paras: list[list] = []
    for i, line in enumerate(body):
        vol = vol_of[i]
        m = re.match(r"^### (\|+) ?(.*)$", line)
        if m:
            paras.append([f"head{len(m.group(1))}", m.group(2), vol])
            continue
        if line.startswith("### $"):
            paras.append(["entry", line[5:], vol])
        elif line.startswith("# "):
            paras.append(["para", line[2:], vol])
        elif line.startswith("~~") and paras:
            paras[-1][1] += " " + line[2:]
        elif line.strip() and paras and paras[-1][0] != "head1" and not paras[-1][0].startswith("head"):
            paras[-1][1] += " " + line.strip()
    items: list[dict] = []           # {"n", "sort", "s", "parts"}
    sections: dict[str, str] = {}
    section, last, last_vol, extra = 0, 0, 0, 0

    def start(number: int | None, vol: int, first: str) -> None:
        nonlocal last, last_vol, extra
        if by_volume and vol != last_vol:
            last, last_vol = 0, vol
        if number is None:                                   # the compiler's words before a chapter's first hadith
            extra += 1
            n = f"{last}.{extra}"
            sort = last + extra / 100
        else:
            last, extra = number, 0
            n, sort = str(number), float(number)
        if by_volume:
            n, sort = f"{vol}:{n}", vol * 100000 + sort
        items.append({"n": n, "sort": sort, "s": section or None, "parts": [first]})

    def next_number(printed: int | None) -> int:
        if printed is not None and last < printed <= last + 40:
            return printed
        if printed is not None and last > 0 and printed < last:
            tail = str(last + 1)
            if tail.endswith(str(printed)):                  # "88" for 188
                return last + 1
        return last + 1

    def volume_changes(vol: int) -> bool:
        return by_volume and vol != last_vol

    def prose(words: str, vol: int) -> None:
        """Words that are not a numbered hadith: they go on the item before them in the same chapter."""
        if items and items[-1]["s"] == (section or None):
            items[-1]["parts"].append(words)
        else:
            start(None, vol, words)

    for kind, raw, vol in paras:
        if kind.startswith("head"):
            # al-Kashshi's headings are the men's names, never a hadith: taken whole
            heading, rest, what = (raw, "", "para") if how == "named" else _oi_split_heading(raw)
            title = _oi_heading(heading)
            if title:
                section += 1
                sections[str(section)] = title
            if not rest:
                continue
            kind, raw = ("entry" if how in ("printed", "counted") and what == "entry"
                         or how == "printed" and what == "chain" else "para"), rest
        if volume_changes(vol):
            last, last_vol, extra = 0, vol, 0
        if how in ("printed", "counted") and kind == "entry":
            if re.match(r"^\s*\(\s*[^\d\s]", raw) and items:          # a verse in brackets: the text goes on
                items[-1]["parts"].append(raw)
                continue
            m = re.match(r"^[\s*\-–]*\(?\s*(\d+)", raw)
            printed = int(m.group(1)) if (m and how == "printed") else None
            start(next_number(printed), vol, _OI_LEAD.sub("", raw))
            continue
        if how.startswith("inline-gaps"):
            # 0.8.9: the great collections number every hadith at the head of its paragraph; where volumes are lost
            # (al-Tabarani's 13-16 and 21) the numbers jump, and a number the file wrote twice over ("491491 49 1",
            # the variants of 49) is the hadith before or the next one
            m = _OI_HEADNUM.match(raw)
            if m:
                printed, text = m.group(1), m.group(2)
                number = int(printed)
                if last < number <= last + 40 or (number > last and len(printed) < 6 and _OI_TELLS.match(text)):
                    start(number, vol, text)
                    continue
                if len(printed) > len(str(last + 1)) + 1 and printed.startswith(str(last + 1)):
                    start(last + 1, vol, _OI_VARIANT.sub("", text))
                    continue
                if last and len(printed) > len(str(last)) + 1 and printed.startswith(str(last)):
                    items.append({"n": f"{last}", "sort": float(last), "s": section or None,
                                  "parts": [_OI_VARIANT.sub("", text)]})
                    continue
            if (how.endswith("+heads") and section and items and items[-1]["s"] != section
                    and str(section) in sections):
                # Ibn Khuzayma's long chapter headings go on in the next paragraph: still the heading
                sections[str(section)] = (sections[str(section)] + " " + _OI_MARK.sub("", raw)).strip()
                continue
            prose(raw, vol)
            continue
        if how in ("inline", "named"):
            pieces = []
            for m in _OI_INLINE.finditer(raw):
                number, cur = int(m.group(1)), last + len(pieces)
                before = raw[:m.start()].rstrip()
                ends = not before or before[-1] in '.:"»)]؟!،'
                dash = "-" in m.group(2)
                if number == cur + 1 or (dash and ends and (cur < number <= cur + 40 or (
                        number < cur and str(cur + 1).endswith(str(number))))) or (
                        not dash and not before and cur < number <= cur + 40):
                    pieces.append((m.start(), m.end(), number))
            head = raw[:pieces[0][0]] if pieces else raw
            if head.strip():
                prose(head, vol)
            for j, (_b, e, number) in enumerate(pieces):
                end = pieces[j + 1][0] if j + 1 < len(pieces) else len(raw)
                start(next_number(number), vol, raw[e:end])
            continue
        prose(raw, vol)
    hadiths, texts, seen = [], {}, set()
    for it in items:
        t = _oi_text(it["parts"])
        if not t:
            continue
        n = it["n"]
        while n in seen:                                     # never two hadith with one number
            n += "'"
        seen.add(n)
        h = {"n": n, "sort": round(it["sort"], 4), "s": it["s"]}
        if h["s"] is None:
            h.pop("s")
        hadiths.append(h)
        texts[n] = t
    used = {str(h["s"]) for h in hadiths if "s" in h}
    return hadiths, texts, {k: v for k, v in sections.items() if k in used}


# al-Mustadrak's file marks its chapters "# | 1 ( 2 كتاب العلم )" (the volume, then the book's own count in brackets),
# its text with "*" where the words of the Prophet begin and "@QB@ … @QE@" around a verse: read as the other books
_OI_HASH_HEAD = re.compile(r"^# \| (?:\d+\s*)?\(?\s*(?:\d+\s+)?(.*?)\s*\)?\s*$", re.M)
# al-Hakim's word on a hadith, as he says it after its text: "هذا حديث صحيح على شرط الشيخين ولم يخرجاه", "هذا حديث
# صحيح الإسناد ولم يخرجاه", "صحيح على شرط مسلم" — up to "ولم يخرجاه" / "ولم يخرجه" or the end of the sentence
_HAKIM_SAYS = re.compile(r"(?<!\S)هذا (?:حديث|إسناد|اسناد)(?: [^\s.]+){0,2} (?:صحيح|حسن|غريب|منكر|شاذ|مرسل|"
                         r"تفرد|على شرط|لا تعرف|كثر)[^.]{0,120}?(?:ولم يخرجاه|ولم يخرجه|ولم يخرجا|ولم يخرج)"
                         r"|(?<!\S)هذا (?:حديث|إسناد|اسناد)(?: [^\s.]+){0,2} (?:صحيح|حسن)(?: [^\s.]+){0,4}")


_OI_NUM_PARA = re.compile(r"^# (\d+) (.*)$")


def _oi_companions(raw: str) -> str:
    """al-Tabarani's al-Mu'jam al-Kabir is ordered by the companions; the file gives each companion's name a number
    of its own ("# 123 بيحرة بن عامر" between hadith 1239 and 1240): a short line that is no chain, its number far
    below the hadith around it, is the companion's heading."""
    lines, prev = raw.split("\n"), 0
    for i, line in enumerate(lines):
        m = _OI_NUM_PARA.match(line)
        if not m:
            continue
        number, text = int(m.group(1)), m.group(2)
        if prev and number < prev - 40 and len(text.split()) <= 14 and not _OI_TELLS.match(text):
            lines[i] = "### | " + _OI_MARK.sub("", text).strip()
            continue
        if number < 10 ** 5:
            prev = number
    return "\n".join(lines)


def _oi_prepare(key: str, raw: str) -> str:
    """The marks of a file read as the other books' (al-Mustadrak: its chapter headings, its "*" and verse marks)."""
    if key != "mustadrak" and key not in OI_NEW:
        return raw
    if key == "tabarani-kabir":
        raw = _oi_companions(raw)
    raw = _OI_HASH_HEAD.sub(lambda m: "### | " + m.group(1), raw)
    raw = raw.replace("@QB@", "").replace("@QE@", "")
    return re.sub(r"\s\*\s", " ", raw)


def _oi_grades(key: str, texts: dict, hadiths: list[dict]) -> None:
    """The compiler's own word on each hadith as its grade (al-Hakim), word for word from its text."""
    grader = OI_GRADER.get(key)
    if not grader:
        return
    for h in hadiths:
        found = _HAKIM_SAYS.search(texts.get(h["n"], ""))
        if found:
            h["grades"] = [[grader, found.group().strip()]]


def convert_oi(target: Path, key: str, local: Path | None = None):
    if local is not None and local.is_dir():                      # a folder of files already downloaded
        local = local / OI_HADITH[key][3].rsplit("/", 1)[-1]
    title, ar, compiler, path, how, by_volume = OI_HADITH[key]
    raw = (local.read_bytes() if local else fetch(f"{OI_HADITH_URL}/{path}")).decode("utf-8")
    hadiths, texts, sections = read_openiti_hadith(_oi_prepare(key, raw), how, by_volume)
    _oi_grades(key, texts, hadiths)
    return write_book(target, OI_TRADITION.get(key, "shia"), key, title, ar, compiler, None, CREDIT["openiti"],
                      hadiths, {"ara": {"texts": texts, "sections": sections}})


# ------------------------------------------------------------------ the Qur'an (Q1b)
QURAN_RAW = f"{RAW}/fawazahmed0/quran-api/1"
QURAN_ORIGIN = {"name": "fawazahmed0/quran-api", "url": "https://github.com/fawazahmed0/quran-api"}
QURAN_ARABIC = "ara-quransimple"
# the translations kept in isnady-data, each under the name its readers know it by (the source's own key kept, so a
# translation downloaded earlier stays the same one); any other of the 98 languages isnady still reads from the
# source itself (core.quran)
QURAN = {
    "Turkish": {
        "tur-diyanetisleri": "Diyanet İşleri", "tur-diyanetvakfi": "Diyanet Vakfı",
        "tur-elmalilihamdiya": "Elmalılı Hamdi Yazır", "tur-elmallsadelesti": "Elmalılı Hamdi Yazır (sadeleştirilmiş)",
        "tur-alibulac": "Ali Bulaç", "tur-suleymanates": "Süleyman Ateş", "tur-hasanbasricanta": "Hasan Basri Çantay",
        "tur-abdulbakigolpin": "Abdülbâki Gölpınarlı", "tur-ademugur": "Adem Uğur", "tur-alifikriyavuz": "Ali Fikri Yavuz",
        "tur-celalyldrm": "Celal Yıldırım", "tur-suatyildirim": "Suat Yıldırım", "tur-muhammedesed": "Muhammed Esed",
        "tur-ibnikesir": "İbn Kesîr (meal)", "tur-fizilalilkuran": "Fî Zılâli'l-Kur'ân", "tur-tefhimulkuran":
        "Tefhîmü'l-Kur'ân", "tur-gultekinonan": "Gültekin Onan", "tur-muhammetabay": "Muhammet Abay",
        "tur-sabanpiris": "Şaban Piriş", "tur-yasarnuriozturk": "Yaşar Nuri Öztürk",
    },
    "English": {
        "eng-ummmuhammad": "Saheeh International (Umm Muhammad)", "eng-abdelhaleem": "M. A. S. Abdel Haleem",
        "eng-mustafakhattaba": "Mustafa Khattab (The Clear Quran)", "eng-muftitaqiusmani": "Mufti Taqi Usmani",
        "eng-muhammadtaqiudd": "al-Hilali and Muhsin Khan", "eng-mohammedmarmadu": "Marmaduke Pickthall",
        "eng-abdullahyusufal": "Abdullah Yusuf Ali", "eng-muhammadasad": "Muhammad Asad",
        "eng-wahiduddinkhan": "Wahiduddin Khan", "eng-aliquliqarai": "Ali Quli Qara'i",
        "eng-mohammadhabibsh": "Mohammad Habib Shakir", "eng-muhammadsarwar": "Muhammad Sarwar",
    },
    "Urdu": {"urd-fatehmuhammadja": "Fateh Muhammad Jalandhry", "urd-muhammadjunagar": "Muhammad Junagarhi",
             "urd-abulaalamaududi": "Abul A'la Maududi"},
    "Indonesian": {"ind-indonesianislam": "Kementerian Agama RI", "ind-kingfahdcomplex": "King Fahd Complex"},
    "Bengali": {"ben-muhiuddinkhan": "Muhiuddin Khan", "ben-abubakrzakaria": "Abu Bakr Zakaria"},
    "French": {"fra-muhammadhamidul": "Muhammad Hamidullah", "fra-rashidmaash": "Rachid Maach"},
    "Russian": {"rus-elmirkuliev": "Elmir Kuliev", "rus-abuadel": "Abu Adel"},
    "Tamil": {"tam-janturstfoundat": "Jan Trust Foundation", "tam-abdulhameedbaqa": "Abdulhameed Baqavi"},
    "German": {"deu-asfbubenheimand": "A. S. F. Bubenheim and N. Elyas", "deu-amirzaidan": "Amir Zaidan"},
    "Persian": {"fas-hussainansarian": "Hussain Ansarian", "fas-mohammadmahdifo": "Mohammad Mahdi Fooladvand",
                "fas-nasermakaremshi": "Naser Makarem Shirazi"},
    "Spanish": {"spa-juliocortes": "Julio Cortés", "spa-muhammadisagarc": "Muhammad Isa García"},
    "Bosnian": {"bos-besimkorkut": "Besim Korkut"},
    "Albanian": {"sqi-sherifahmeti": "Sherif Ahmeti"},
    "Azerbaijani": {"aze-vasimmammadaliy": "Vasim Mammadaliyev and Ziya Bunyadov", "aze-alikhanmusayev": "Alikhan Musayev"},
    "Uzbek": {"uzb-muhammadsodikmu": "Muhammad Sodik Muhammad Yusuf"},
    "Kazakh": {"kaz-khalifahaltai": "Khalifah Altai"},
    "Tatar": {"tat-yakubibnnugman": "Yakub ibn Nugman"},
    "Malay": {"msa-abdullahmuhamma": "Abdullah Muhammad Basmeih"},
}
QURAN_TR = (    # the suras' names in Turkish, as the Diyanet gives them (core.quran.TR_NAMES)
    "Fâtiha", "Bakara", "Âl-i İmrân", "Nisâ", "Mâide", "En'âm", "A'râf", "Enfâl", "Tevbe", "Yûnus", "Hûd", "Yûsuf",
    "Ra'd", "İbrâhîm", "Hicr", "Nahl", "İsrâ", "Kehf", "Meryem", "Tâhâ", "Enbiyâ", "Hac", "Mü'minûn", "Nûr", "Furkân",
    "Şuarâ", "Neml", "Kasas", "Ankebût", "Rûm", "Lokmân", "Secde", "Ahzâb", "Sebe'", "Fâtır", "Yâsîn", "Sâffât", "Sâd",
    "Zümer", "Mü'min", "Fussilet", "Şûrâ", "Zuhruf", "Duhân", "Câsiye", "Ahkâf", "Muhammed", "Fetih", "Hucurât", "Kâf",
    "Zâriyât", "Tûr", "Necm", "Kamer", "Rahmân", "Vâkıa", "Hadîd", "Mücâdele", "Haşr", "Mümtehine", "Saf", "Cuma",
    "Münâfikûn", "Teğâbün", "Talâk", "Tahrîm", "Mülk", "Kalem", "Hâkka", "Meâric", "Nûh", "Cin", "Müzzemmil",
    "Müddessir", "Kıyâme", "İnsân", "Mürselât", "Nebe'", "Nâziât", "Abese", "Tekvîr", "İnfitâr", "Mutaffifîn",
    "İnşikâk", "Bürûc", "Târık", "A'lâ", "Gâşiye", "Fecr", "Beled", "Şems", "Leyl", "Duhâ", "İnşirâh", "Tîn", "Alak",
    "Kadr", "Beyyine", "Zilzâl", "Âdiyât", "Kâria", "Tekâsür", "Asr", "Hümeze", "Fîl", "Kureyş", "Mâûn", "Kevser",
    "Kâfirûn", "Nasr", "Tebbet", "İhlâs", "Felak", "Nâs")
QURAN_TERMS = ("The Arabic text is Tanzil's (tanzil.net), copied verbatim as its terms ask; each translation is its "
               "translator's, as its source gives it.")


def build_quran(target: Path) -> dict:
    """quran/ in isnady-data: the suras, the Arabic and the translations above, each verse as the source gives it,
    in isnady's format (isnady-quran/1); returns the catalog's "quran" section (also kept as quran/index.json)."""
    import hashlib

    folder = target / "quran"
    index = fetch_json(f"{QURAN_RAW}/editions.json")
    by_key = {v["name"]: v for v in index.values()}
    info = fetch_json(f"{QURAN_RAW}/info.json")
    suras = [{"n": c["chapter"], "name": c["name"], "english": c["englishname"], "arabic": c["arabicname"],
              "tr": QURAN_TR[c["chapter"] - 1], "place": c["revelation"], "verses": len(c["verses"])}
             for c in info["chapters"]]
    write_json(folder / "suras.json", {"schema": "isnady-quran-suras/1", "suras": suras})
    wanted = [("Arabic", QURAN_ARABIC, "The Qur'an — Tanzil (simple script)")] + \
        [(lang, key, name) for lang, keys in QURAN.items() for key, name in keys.items()]
    editions = []
    for lang, key, name in wanted:
        about = by_key.get(key)
        if about is None:
            print(f"  quran: no edition {key} in the source — left out")
            continue
        data = fetch_json(f"{QURAN_RAW}/editions/{key}.min.json")
        verses = [[v["chapter"], v["verse"], v["text"]] for v in data["quran"]]
        code = key.split("-")[0]
        path = folder / code / f"{key}.json"
        write_json(path, {"schema": "isnady-quran/1", "key": key, "language": lang, "translator": name,
                          "direction": about.get("direction", "ltr"), "verses": verses}, compact=True)
        raw = path.read_bytes()
        editions.append({"key": key, "language": lang, "author": name, "direction": about.get("direction", "ltr"),
                         "source": about.get("source") or "", "comments": about.get("comments") or "",
                         "location": f"quran/{code}/{key}.json", "verses": len(verses), "size": len(raw),
                         "sha256": hashlib.sha256(raw).hexdigest()})
        print(f"  quran/{code}/{key}.json  {lang:12} {name}  ({len(verses)} verses)")
    section = {"schema": "isnady-quran/1", "suras": "quran/suras.json", "arabic": QURAN_ARABIC, "terms": QURAN_TERMS,
               "editions": editions}
    write_json(folder / "index.json", section)
    return section


# ------------------------------------------------------------------ the library: sira and tabaqat (LIB1)
# Books that are neither hadith collections nor rijal: the Prophet's life (sira) and the lives of the scholars by
# generation (tabaqat). Kept in isnady-data verbatim, under our names; isnady reads them into its Books section
# (format "openiti-work": its headings as chapters, its entries and paragraphs as they stand). Listed in the
# catalog's "library" (not in "entries": an isnady before 0.6.9 reads only "entries" and would not know them).
OPENITI_RAW = f"{RAW}/OpenITI"
LIBRARY = [
    {"id": "al_sira_al_nabawiyya_ibn_hisham", "aliases": ["sira", "ibn-hisham"], "kind": "sira", "category": "sira",
     "title": "al-Sira al-Nabawiyya — Ibn Hisham", "title_ar": "السيرة النبوية لابن هشام",
     "compiler": "Ibn Hisham (d. 218; 213 in some sources), from Ibn Ishaq (d. 151)",
     "location": "sira/sunni/al_sira_al_nabawiyya_ibn_hisham.md",
     "origin_location": f"{OPENITI_RAW}/0225AH/master/data/0213IbnHisham/0213IbnHisham.SiraNabawiyya/"
                        "0213IbnHisham.SiraNabawiyya.Shamela0023833-ara1.completed",
     "edition": "ed. Mustafa al-Saqqa, Ibrahim al-Abyari and 'Abd al-Hafiz al-Shalabi (Cairo: al-Halabi, 1955)",
     "description": "The life of the Prophet ﷺ as Ibn Ishaq told it and Ibn Hisham edited it: his lineage, birth, "
                    "the revelation, Mecca, the Hijra, the campaigns and his death — 264 chapters, 2,109 sections, "
                    "each report with its chain as the author gives it."},
    {"id": "siyar_alam_al_nubala_al_dhahabi", "aliases": ["siyar"], "kind": "tabaqat", "category": "tabaqat", "entries": "siyar",
     "title": "Siyar A'lam al-Nubala' — al-Dhahabi", "title_ar": "سير أعلام النبلاء",
     "compiler": "al-Dhahabi (d. 748)",
     "location": "tabaqat/sunni/siyar_alam_al_nubala_al_dhahabi.md",
     "origin_location": f"{OPENITI_RAW}/0750AH/master/data/0748Dhahabi/0748Dhahabi.SiyarAclamNubala/"
                        "0748Dhahabi.SiyarAclamNubala.Shamela0010906-ara1.mARkdown",
     "edition": "the Risala edition",
     "description": "The lives of the Companions, the Successors and the scholars after them, generation by "
                    "generation, to al-Dhahabi's own time — 5,851 entries; the source of the written lives isnady "
                    "shows beside a narrator."},
    {"id": "tadhkirat_al_huffaz_al_dhahabi", "aliases": ["tadhkira"], "kind": "tabaqat", "category": "tabaqat", "entries": "tadhkira",
     "title": "Tadhkirat al-Huffaz — al-Dhahabi", "title_ar": "تذكرة الحفاظ",
     "compiler": "al-Dhahabi (d. 748)",
     "location": "tabaqat/sunni/tadhkirat_al_huffaz_al_dhahabi.md",
     "origin_location": f"{OPENITI_RAW}/0750AH/master/data/0748Dhahabi/0748Dhahabi.TadhkiratHuffaz/"
                        "0748Dhahabi.TadhkiratHuffaz.JK000532-ara1.mARkdown",
     "edition": "",
     "description": "The 1,176 hadith masters (huffaz) from Abu Bakr to al-Dhahabi's teachers, in 21 generations; "
                    "the source of the Huffaz of the Scholars page."},
    # 0.8.6: the two books of the Companions; a Companion's life card shows his entries (core.source_entries)
    {"id": "al_isaba_fi_tamyiz_al_sahaba_ibn_hajar", "aliases": ["isaba"], "kind": "tabaqat", "category": "tabaqat",
     "entries": "isaba",
     "title": "al-Isaba fi Tamyiz al-Sahaba — Ibn Hajar", "title_ar": "الإصابة في تمييز الصحابة",
     "compiler": "Ibn Hajar al-'Asqalani (d. 852)",
     "location": "tabaqat/sunni/al_isaba_fi_tamyiz_al_sahaba_ibn_hajar.md",
     "origin_location": f"{OPENITI_RAW}/0875AH/master/data/0852IbnHajarCasqalani/0852IbnHajarCasqalani.IsabaFiTamyiz/"
                        "0852IbnHajarCasqalani.IsabaFiTamyiz.JK000533-ara1.mARkdown",
     "edition": "",
     "description": "The Companions, letter by letter, each letter in four parts (those whose companionship is "
                    "established, those born in the Prophet's lifetime, the mukhadramun, those counted among them by "
                    "mistake) — 12,303 entries; the source beside a Companion's life."},
    {"id": "usd_al_ghaba_ibn_al_athir", "aliases": ["usd"], "kind": "tabaqat", "category": "tabaqat", "entries": "usd",
     "title": "Usd al-Ghaba — Ibn al-Athir", "title_ar": "أسد الغابة في معرفة الصحابة",
     "compiler": "Ibn al-Athir (d. 630)",
     "location": "tabaqat/sunni/usd_al_ghaba_ibn_al_athir.md",
     "origin_location": f"{OPENITI_RAW}/0650AH/master/data/0630IbnAthirCizzDin/0630IbnAthirCizzDin.UsdGhaba/"
                        "0630IbnAthirCizzDin.UsdGhaba.Shamela0023700-ara1.completed",
     "edition": "",
     "description": "The Companions, from the books of Ibn Manda, Abu Nu'aym, Ibn 'Abd al-Barr and Abu Musa, whose "
                    "marks (ب د ع س) stand at each entry — 7,715 entries; the source beside a Companion's life."},
]


def library_entries(target: Path | None = None) -> list[dict]:
    """The catalog's "library": the Qur'an (when quran/ is built) and the works above, each with its size and sha256
    when the folder holds it."""
    import hashlib

    out = []
    q = quran_section(target) if target else None
    if q:
        texts = [e for e in q["editions"] if e["key"] != q["arabic"]]
        out.append({"id": "al_quran_al_karim", "aliases": ["quran"], "kind": "quran", "category": "quran",
                    "format": "isnady-quran",
                    "title": "The Holy Qur'an", "title_ar": "القرآن الكريم", "tradition": "all",
                    "location": "quran/index.json", "license": "Tanzil (verbatim); translations as their sources give",
                    "languages": sorted({e["language"] for e in texts}), "translations": len(texts),
                    "size": sum(e.get("size", 0) for e in q["editions"]),
                    "description": f"The Arabic text (Tanzil, verbatim) and {len(texts)} translations in "
                                   f"{len({e['language'] for e in texts})} languages; the Arabic and one translation "
                                   "in the interface language are downloaded, the others when chosen."})
    files = []
    for path in sorted((target / "sahifa").glob("*/*.json")) if target else []:
        data = json.loads(path.read_bytes())
        files.append((path, data))
    try:
        from isnady.core.sahifa import SOURCES as order
        rank = {x["id"]: i for i, x in enumerate(order)}
    except ImportError:
        rank = {}
    files.sort(key=lambda pd: (pd[1].get("road") == "shia", pd[1].get("layer") or 9, rank.get(pd[1].get("source"), 99)))
    for path, data in files:
        import hashlib

        raw = path.read_bytes()
        road = data.get("road", "sunni")
        n = len(data.get("hadith", []))
        layer = {1: "came down whole", 2: "lives in later books", 3: "writing in the chains"}.get(data.get("layer"), "")
        out.append({"id": data["id"], "kind": "sahifa", "category": "sahifa", "format": "isnady-sahifa",
                    "title": data["title"]["en"], "title_ar": data["title"].get("ar", ""), "tradition": road,
                    "location": f"sahifa/{road}/{path.name}", "book": data["id"], "aliases": [data.get("source", "")],
                    "license": "CC-BY-4.0", "hadith": n, "layer": data.get("layer"), "size": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "description": f"A written source ({layer}): {n:,} hadith, each pointed at where it stands in "
                                   "the books of this repository; imported, it is a book of Books."})
    for item in LIBRARY:
        e = {"id": item["id"], "aliases": item["aliases"], "kind": item["kind"], "category": item["category"],
             "format": "openiti-work",
             "title": item["title"], "title_ar": item["title_ar"], "tradition": "sunni", "location": item["location"],
             "book": item["id"], "license": None, "compiler": item["compiler"],
             "description": f"Compiled by {item['compiler']}. " + item["description"],
             "origin": OPENITI_ORIGIN, "fallback": {"format": "openiti-work", "location": item["origin_location"]}}
        if item.get("entries"):
            e["entries"] = item["entries"]
        path = (target / item["location"]) if target else None
        if path and path.exists():
            raw = path.read_bytes()
            e["size"], e["sha256"] = len(raw), hashlib.sha256(raw).hexdigest()
        out.append(e)
    return out


def build_sahifa(target: Path, database: Path) -> int:
    """sahifa/<road>/<book>.json in isnady-data (SHF1b): every written source isnady finds, read from a database in
    which the books are imported (core.sahifa) — its texts and its hadith as [book, number]."""
    import sqlite3

    from isnady.core import sahifa

    conn = sqlite3.connect(database)
    try:
        books = sahifa.export(conn)
    finally:
        conn.close()
    for data in books:
        path = target / "sahifa" / data["road"] / f"{data['id']}.json"
        write_json(path, data)
        print(f"  sahifa/{data['road']}/{path.name}  {len(data['hadith']):,} hadith")
    return len(books)


def build_library(target: Path) -> list[dict]:
    """sira/ and tabaqat/ in isnady-data: each work as the corpus gives it (verbatim), under our names."""
    for item in LIBRARY:
        path = target / item["location"]
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = fetch(item["origin_location"])
        path.write_bytes(raw)
        print(f"  {item['location']}  ({len(raw) / 2**20:.1f} MB)")
    return library_entries(target)


def library_into_catalogs(target: Path) -> None:
    """The "library" (and the "quran" section) into the folder's catalog.json and the copy shipped with isnady."""
    library = library_entries(target)
    for path in (target / "catalog.json", BUNDLED / "isnady.json"):
        cat = json.loads(path.read_text(encoding="utf-8")) if path.exists() else own_catalog()
        cat["library"] = library
        cat["description"] = OWN_DESCRIPTION
        if quran_section(target):
            cat["quran"] = quran_section(target)
        write_json(path, cat)
    if (target / "catalog.json").exists():
        (target / "README.md").write_text(readme(json.loads((target / "catalog.json").read_text(encoding="utf-8"))),
                                          encoding="utf-8", newline="\n")


def quran_section(target: Path) -> dict | None:
    path = target / "quran" / "index.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def quran_into_catalogs(target: Path, section: dict) -> None:
    """The "quran" section into the folder's catalog.json and the copy shipped with isnady."""
    for path in (target / "catalog.json", BUNDLED / "isnady.json"):
        cat = json.loads(path.read_text(encoding="utf-8")) if path.exists() else own_catalog()
        cat["quran"] = section
        cat["library"] = library_entries(target)
        cat["description"] = OWN_DESCRIPTION
        write_json(path, cat)
    if (target / "catalog.json").exists():
        (target / "README.md").write_text(readme(json.loads((target / "catalog.json").read_text(encoding="utf-8"))),
                                          encoding="utf-8", newline="\n")


def mirror(target: Path, languages: set[str] | None) -> None:
    """Build isnady-data in target: every book in isnady's format under our names, the rijal works, the catalog."""
    target.mkdir(parents=True, exist_ok=True)
    for child in target.iterdir():                 # a clean tree each time (the history stays in .git)
        if child.name not in (".git", ".gitignore", "derived", "database.json", "release", "quran", "sira", "tabaqat", "sahifa"):   # DB1, Q1b, LIB1, SHF1b (hadith/ and rijal/ are built again)
            import shutil
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    counts, langs = {}, {}
    index = fetch_json(f"{FAWAZ_RAW}/editions.json")
    for key in FAWAZ:
        counts[key], langs[key] = convert_fawaz(target, index, key, languages)
    for key in ("ahmad", "darimi"):
        counts[key], langs[key] = convert_ohd(target, key)
    for key in ("riyad", "shamail", "bulugh", "adab", "mishkat"):
        counts[key], langs[key] = convert_hj(target, key)
    for key in TQ:
        counts[key], langs[key] = convert_tq(target, key)
    for e in rijal():
        path = target / "rijal" / e["tradition"] / f"{FOLDER[e['id']]}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fetch(e["location"]))
        print(f"  rijal/{e['tradition']}/{path.name}")
    cat = own_catalog(counts, langs)
    if quran_section(target):                      # the Qur'an is built on its own (--quran) and kept
        cat["quran"] = quran_section(target)
    if not all((target / item["location"]).exists() for item in LIBRARY):
        build_library(target)
    cat["library"] = library_entries(target)
    write_json(target / "catalog.json", cat)
    (target / "README.md").write_text(readme(cat), encoding="utf-8", newline="\n")
    (target / ".gitattributes").write_text("*.json -diff\n*.md -diff\nREADME.md diff\n", encoding="utf-8", newline="\n")
    add_hashes(target)                             # each book's fingerprint (UPD5)
    write_json(BUNDLED / "isnady.json", json.loads((target / "catalog.json").read_text(encoding="utf-8")))
    print(f"isnady-data written to {target}: {len(cat['entries'])} sources (and the shipped copy of its catalog)")


LANG_NAMES = {"ara": "Arabic", "eng": "English", "tur": "Turkish", "urd": "Urdu", "ind": "Indonesian",
              "ben": "Bengali", "fra": "French", "rus": "Russian", "tam": "Tamil"}


# the README's columns where the catalog's description does not give them in so many words
COMPILER_COLUMN = {"akhbar_al_rijal_al_kashshi": "al-Kashshi (4th century), al-Tusi's selection"}
RIJAL_ENTRIES = {"ikhtiyar_marifat_al_rijal_al_kashshi": "498 men in 431 sections"}
RIJAL_USES = {
    "al_fihrist_muhammad_ibn_al_hasan_al_tusi": "the authors and al-Tusi's roads to their books; a name of the Shia "
                                                "chains that al-Najashi does not have is looked up here (al-Hasan b. "
                                                "Mahbub, al-Husayn b. Sa'id …)",
    "rijal_al_tusi_muhammad_ibn_al_hasan_al_tusi": "the companions of the Prophet and of each Imam, and those who did "
                                                   "not narrate from them; a name found in neither al-Najashi nor the "
                                                   "Fihrist is looked up here. One man listed under two Imams is one "
                                                   "narrator",
    "ikhtiyar_marifat_al_rijal_al_kashshi": "al-Tusi's selection from al-Kashshi: the reports about each man, in their "
                                            "order (al-Kashshi gives reports, not a grade); a name of the Shia chains "
                                            "with its father that none of the three books above has is looked up here "
                                            "last",
}


def _mb(n: float) -> str:
    return f"{n / 1e6:,.0f} MB" if n >= 1e7 else f"{n / 1e6:,.1f} MB"


def readme_groups(cat: dict) -> list[str]:
    """The README's account of how the books are grouped: kind, genre, tags and whose word each report is."""
    hadith = [e for e in cat["entries"] if e.get("kind") == "hadith"]
    lib = cat.get("library", [])
    kinds = [("hadith", "Hadith collections", "Hadis kitapları", "كتب الحديث", len(hadith)),
             ("quran", "The Qur'an", "Kur'ân", "القرآن", sum(1 for e in lib if e.get("kind") == "quran")),
             ("sahifa", "Written sources (sahifa)", "Sahîfeler", "الصحف", sum(1 for e in lib if e.get("kind") == "sahifa")),
             ("sira", "Sira", "Siyer", "السيرة", sum(1 for e in lib if e.get("kind") == "sira")),
             ("tabaqat", "Lives of the scholars (tabaqat)", "Tabakat", "الطبقات",
              sum(1 for e in lib if e.get("kind") == "tabaqat")),
             ("rijal", "Narrators (rijal)", "Ricâl", "الرجال", sum(1 for e in cat["entries"] if e.get("kind") == "rijal"))]
    L = ["## 🧭 How the books are grouped", "",
         "Every book is placed in three layers, all of them in `catalog.json` — so isnady, the phone app and "
         "isnady.net read the same grouping — and every report, where its source says it, carries a fourth:", "",
         "| Layer | Field | One or more | What it says |", "|---|---|---|---|",
         "| **Kind** (shelf) | `kind` | one | what sort of book it is: hadith, Qur'an, sahifa, sira, tabaqat, rijal — "
         "and tafsir, fiqh, zuhd, 'aqida, tarikh and usul when those books come |",
         "| **Genre** | `genre` | one | what kind of hadith book, in the names the hadith literature gives them "
         "(sahih, sunan, musnad, mu'jam, juz', amali …) |",
         "| **Tags** | `tags` | any number | what else it is: one of the Six, the Nine or the Four Books, a book of "
         "adab or zuhd, mostly athar, of high chains … |",
         "| **Whose word** | `refs.type` in `book.json`, `types` in the catalog | one per report | marfu' "
         "(the Prophet ﷺ), qudsi, mawquf (a Companion), maqtu' (a Follower) |", "",
         "**A book can be more than one thing.** Its genre is one, its tags as many as fit: al-Bukhari is a "
         "*sahih* and one of the Six and of the Nine; Riyad al-Salihin a *selection* tagged adab and zuhd; "
         "Bulugh al-Maram a book of *ahkam* tagged selection. **And a word of the Prophet ﷺ is a hadith in "
         "whatever book it stands** — a musnad, a book of fiqh or of zuhd alike: searching for hadith means the "
         "marfu' and qudsi reports of every book; the words of the Companions and the Followers are *athar*, "
         "searched apart.", "",
         "### Kinds", "", "| Kind | | Türkçe | العربية | Books |", "|---|---|---|---|--:|"]
    L += [f"| `{k}` | {en} | {tr} | {ar} | {n} |" for k, en, tr, ar, n in kinds]
    L += ["", "### Genres of the hadith books", "",
          "| Genre | | Türkçe | العربية | Books | Hadith | For example |", "|---|---|---|---|--:|--:|---|"]
    for g, (en, tr, ar) in GENRES.items():
        books = [e for e in hadith if e.get("genre") == g]
        if books:
            L.append(f"| `{g}` | {en} | {tr} | {ar} | {len(books)} | {sum(e.get('hadith') or 0 for e in books):,} | "
                     + ", ".join(e["title"] for e in books[:3]) + (" …" if len(books) > 3 else "") + " |")
    L += ["", "### Tags", "", "| Tag | | Türkçe | العربية | Books |", "|---|---|---|---|---|"]
    for t, (en, tr, ar) in TAGS.items():
        books = [e for e in hadith if t in (e.get("tags") or [])]
        if books:
            L.append(f"| `{t}` | {en} | {tr} | {ar} | " + ", ".join(e["title"] for e in books[:6])
                     + (f" … ({len(books)})" if len(books) > 6 else "") + " |")
    typed = [e for e in hadith if e.get("types")]
    if typed:
        tot = {t: sum(e["types"].get(t, 0) for e in typed) for t in HKG_TYPES}
        names = {"marfu": ("marfu'", "the Prophet ﷺ", "merfû", "مرفوع"),
                 "qudsi": ("qudsi", "the Prophet ﷺ telling from God", "kudsî", "قدسي"),
                 "mawquf": ("mawquf", "a Companion", "mevkûf", "موقوف"),
                 "maqtu": ("maqtu'", "a Follower", "maktû'", "مقطوع")}
        L += ["", "### Whose word: the reports of the books that say it", "",
              f"{len(typed)} books say for each report whose word it is (the books from hadith-kg). Their "
              f"{sum(tot.values()):,} reports:", "",
              "| `refs.type` | Whose word | Türkçe | العربية | Reports |", "|---|---|---|---|--:|"]
        L += [f"| `{t}` | {names[t][0]} — {names[t][1]} | {names[t][2]} | {names[t][3]} | {tot[t]:,} |"
              for t in HKG_TYPES]
        L += ["", "The other books do not mark it report by report: the six books, the Muwatta and the musnads are "
              "books of marfu' hadith with the athar their compilers added; the musannafs carry many athar."]
    L += ["", "**How hadith are counted.** The number of hadith is the number of reports with their Arabic text in "
          "the hadith books — every report a book numbers, the athar of the books that carry them included; the "
          "table above tells how many of them go back to the Prophet ﷺ where the source says it.", "", "---", ""]
    return L


def readme_works(cat: dict) -> list[str]:
    """The README's account of the works beyond the hadith collections (catalog.json → works)."""
    works = cat.get("works") or []
    if not works:
        return []
    marfu = lambda e: (e.get("types") or {}).get("marfu", 0) + (e.get("types") or {}).get("qudsi", 0)  # noqa: E731
    L = ["## 📚 The works beyond the hadith collections", "",
         f"**{len(works)} works, {sum(e.get('hadith') or 0 for e in works):,} reports with their chains, "
         f"{sum(marfu(e) for e in works):,} of them going back to the Prophet ﷺ** — the other collections of "
         f"[hadith-kg]({HKG_URL}) (CC BY 4.0), each on the shelf of its kind: the sciences of hadith, 'aqida, fiqh, "
         "tafsir, the sciences of the Qur'an, the sira, history and lives, zuhd and akhlaq; and the hadith books of "
         "two other roads, the Zaydi and the Ibadi. Each is in the same format as the hadith books "
         "(`<kind>/<road>/<book>/book.json` and `ara.json`), every report under its number in the source with its "
         "page in the printed edition and whose word it is (`refs.type`). **A word of the Prophet ﷺ is a hadith in "
         "whatever book it stands**: these books' marfu' reports join the hadith search, their other reports are "
         "athar and reports, searched apart.", "",
         "They are listed under `works` in `catalog.json`. isnady up to 0.8.41 reads `entries` and `library` only, "
         "so it neither lists them nor puts them in its database, and the ready database does not hold them yet: "
         "the version that groups the shelves reads them. Not taken again: al-Tirmidhi's al-Shama'il, al-Bukhari's "
         "al-Adab al-Mufrad, Ibn al-Athir's Usd al-Ghaba and al-Dhahabi's Siyar, which isnady-data has from fuller "
         "sources. A language file over 25 MB is cut into parts (`ara-1.json`, `ara-2.json` …, listed as `files` in "
         "`book.json`): al-Tabari's Tafsir in two, Ibn 'Asakir's Tarikh Dimashq in four.", "",
         "| Shelf (`kind`) | | Türkçe | العربية | Works | Reports | Marfu' and qudsi |", "|---|---|---|---|--:|--:|--:|"]
    for k, (en, tr, ar) in WORK_KINDS.items():
        ws = [e for e in works if e.get("kind") == k]
        if ws:
            L.append(f"| `{k}` | {en} | {tr} | {ar} | {len(ws)} | {sum(e.get('hadith') or 0 for e in ws):,} | "
                     f"{sum(marfu(e) for e in ws):,} |")
    L.append("")
    for k, (en, tr, ar) in WORK_KINDS.items():
        ws = [e for e in works if e.get("kind") == k]
        if not ws:
            continue
        L += [f"### {en} · {tr} · {ar}", "", "| Work | | Compiler | Road | Tags | Reports | Marfu' | Import id |",
              "|---|---|---|---|---|--:|--:|---|"]
        for e in ws:
            tags = ", ".join((WORK_TAGS.get(t) or TAGS.get(t) or (t,))[0] for t in e.get("tags") or [])
            comp = WORKS_BY_KEY[e["book"]][8] + f" (d. {WORKS_BY_KEY[e['book']][9]})" if e.get("book") in WORKS_BY_KEY \
                else ""
            L.append(f"| **{e['title']}** | {e['title_ar']} | {comp} | {e.get('tradition')} | {tags} | "
                     f"{(e.get('hadith') or 0):,} | {marfu(e):,} | `{e['id']}` |")
        L.append("")
    L += ["---", ""]
    return L


def readme_sizes(cat: dict, target: Path | None) -> list[str]:
    """The README's account of what is kept where: the raw books here, the ready data in the Releases and on
    isnady.net, with their sizes."""
    entries = cat["entries"] + cat.get("library", []) + cat.get("works", [])
    raw = {}
    for e in entries:
        raw.setdefault(e.get("kind") or "other", [0, 0])
        raw[e.get("kind") or "other"][0] += 1
        raw[e.get("kind") or "other"][1] += e.get("size") or 0
    L = ["## 📦 Raw books, ready data and their sizes", "",
         "isnady-data keeps two things apart: the **raw books**, which are this repository, and the **ready "
         "data** made from them, which is too big for git and lives in the "
         "[Releases](https://github.com/bayramkotan/isnady-data/releases) and on isnady.net.", "",
         "| | What | Where | Made by |", "|---|---|---|---|",
         "| **Raw books** | each book as it came from its source, in isnady's format: `book.json` (numbers, "
         "chapters, references, grades, whose word) and one file per language | `hadith/`, `quran/`, `sahifa/`, "
         "`sira/`, `tabaqat/`, `rijal/` here, and the works' `usul/`, `aqida/`, `fiqh/`, `tafsir/`, "
         "`ulum-al-quran/`, `tarikh/`, `zuhd/`, `adab/` | `tools/build_data_repo.py` of isnady |",
         "| **IDs** | the isnady ID of every hadith, append-only | `ids/` here | `tools/isnady_ids.py` |",
         "| **Saved computations** | statistics and models already worked out | `derived/` here | isnady |",
         "| **Ready database** | one isnady database of every book, its chains read, its narrators identified, "
         "its takhrij matched | `isnady-db-<date>.zip` in the Release of its date; `database.json` here describes it "
         "| `tools/publish_database.py` |",
         "| **Packs** | the same database cut into parts — the narrators, each book, each translation, the "
         "takhrij, the counts, the IDs — for the phone and for taking one book at a time | `pack-*.zip` in the same "
         "Release, `packs.json` here, and isnady.net/data/ | `tools/publish_database.py` |", "",
         "### Raw books here", "", "| Kind | Books | Size |", "|---|--:|--:|"]
    L += [f"| {k} | {n} | {_mb(b)} |" for k, (n, b) in raw.items()]
    L += [f"| **all** | **{sum(n for n, _ in raw.values())}** | **{_mb(sum(b for _, b in raw.values()))}** |", ""]
    dbj = target / "database.json" if target else None
    pkj = target / "packs.json" if target else None
    if dbj and dbj.exists():
        d = json.loads(dbj.read_text(encoding="utf-8"))
        L += [f"### The ready data of {d.get('date')}", "",
              "| File | Size | Holds |", "|---|--:|---|",
              f"| `{d.get('file')}` | {_mb(d.get('size') or 0)} | {d.get('books')} books, {(d.get('hadith') or 0):,} "
              f"hadith, {(d.get('texts') or 0):,} texts, {(d.get('narrators') or 0):,} narrators |"]
        if pkj and pkj.exists():
            p = json.loads(pkj.read_text(encoding="utf-8"))
            sizes = []

            def walk(x):
                if isinstance(x, dict):
                    if "file" in x and isinstance(x.get("size"), int):
                        sizes.append(x["size"])
                    for v in x.values():
                        walk(v)
            walk(p)
            L.append(f"| `pack-*.zip` | {_mb(sum(sizes))} | {len(sizes)} packs |")
        L += ["", "Unzipped, the ready database is about three times its zip."]
    L += ["", "**Within GitHub's limits.** No file here comes near the 100 MB GitHub allows for one file (a "
          "book's largest file is some 10 MB), and the repository stays under the size GitHub recommends; the "
          "ready database and the packs "
          "are Release files, each well under GitHub's 2 GB a file. isnady.net mirrors the Release, so the apps "
          "can take the data from either.", "", "---", ""]
    return L


def readme(cat: dict, target: Path | None = None) -> str:
    """The README of isnady-data: what it is, what it holds, its layout and formats, and how isnady uses it."""
    import re

    def compiler(e: dict) -> str:
        if e["id"] in COMPILER_COLUMN:
            return COMPILER_COLUMN[e["id"]]
        m = re.match(r"Compiled by ([^,:(]+\([^)]*\))", e.get("description") or "") or \
            re.match(r"Compiled by (.+?)\. Arabic", e.get("description") or "")
        return m.group(1) if m else "—"

    hadith = [e for e in cat["entries"] if e["kind"] == "hadith"]
    rijal = [e for e in cat["entries"] if e["kind"] == "rijal"]
    by = {t: [e for e in hadith if e["tradition"] == t] for t in ("sunni", "shia")}
    total = {t: sum(e.get("hadith") or 0 for e in by[t]) for t in by}
    langs = sorted({c for e in hadith for c in e.get("languages", [])}, key=lambda c: (c != "ara", c))
    n_rijal = {e["id"]: RIJAL_ENTRIES.get(e["id"]) or (re.match(r"([\d,]+)", e.get("description") or "") or [None, "—"])[1]
               for e in rijal}
    L = []
    add = L.extend
    add(['<h1 align="center">📚 isnady-data</h1>', "",
         '<p align="center"><strong>The data of <a href="https://github.com/bayramkotan/isnady">isnady</a>: '
         'every hadith collection and rijal work it reads, Sunni and Shia, in one place and one format</strong></p>', "",
         '<p align="center">',
         f'  <img src="https://img.shields.io/badge/hadith%20collections-{len(hadith)}-1D4777?style=for-the-badge" alt="collections">',
         '  <img src="https://img.shields.io/badge/hadith-' + f"{sum(total.values()):,}".replace(",", "%2C")
         + '-A47E24?style=for-the-badge" alt="hadith">',
         f'  <img src="https://img.shields.io/badge/rijal%20works-{len(rijal)}-5B6878?style=for-the-badge" alt="rijal">',
         f'  <img src="https://img.shields.io/badge/languages-{len(langs)}-14304F?style=for-the-badge" alt="languages">',
         '</p>', "",
         "isnady ships without hadith data. It reads it from a **data repository**, and this one is its "
         "default: everything isnady can read — "
         f"**{len(by['sunni'])} Sunni and {len(by['shia'])} Shia hadith collections "
         f"({sum(total.values()):,} hadith)** and **{len(rijal)} works on the narrators** — converted once into "
         "isnady's own format, each book in a folder named by its full title and its compiler. Nothing here has "
         "to be prepared by hand: isnady lists these books in **Settings → Data sources** and imports any of them "
         "with one click, or all of them at once.", "",
         '<p align="center"><img src="https://raw.githubusercontent.com/bayramkotan/isnady/main/assets/'
         'screenshots/data-sources.png" alt="isnady — Settings → Data sources: this repository and its books, '
         'Sunni and Shia apart" width="760"></p>', "",
         "---", "",
         "## 🚀 Use it", "",
         "**In isnady (the default).** Open **File → Data Sources** (or **Settings → Data sources**): this "
         "repository is already chosen. Tick the books and the languages you want and press **Import**, or "
         "**Import all**. Every hadith keeps its number, chapter, references and grades; the search index, the "
         "chains of transmission and the narrators are built as part of the import.", "",
         "**From the command line** — the same engine:", "",
         "```bash",
         "iy catalog list                                           # every book of this repository",
         "iy catalog import sahih_al_bukhari --language ara --language tur",
         "iy catalog import al_kafi_al_kulayni                      # with al-Majlisi's and al-Behbudi's grades",
         "iy catalog import taqrib_al_tahdhib_ibn_hajar_al_asqalani # identifies the narrators of the Sunni chains",
         "iy catalog import rijal_al_najashi_ahmad_ibn_ali_al_najashi  # … and of the Shia chains",
         "iy catalog import --all                                   # everything",
         "```", "",
         "**Without the network.** Clone this repository once (a USB stick or a shared folder works too) and read "
         "every book from it:", "",
         "```bash",
         "git clone https://github.com/bayramkotan/isnady-data ~/isnady-data",
         "iy repo add ~/isnady-data      # in the window: Data sources → A folder on this computer…",
         "iy catalog import --all",
         "```", "",
         "**A whole ready database.** The [Releases](https://github.com/bayramkotan/isnady-data/releases) "
         "carry `isnady-db-<date>.zip`: a complete isnady database built from this repository, its chains read and "
         "its narrators identified (`database.json` beside it gives its date, size, sha256 and contents). Take it "
         "with **Data folder → Use a ready database…** or:", "",
         "```bash",
         "iy database use ~/Downloads/isnady-db-<date>.zip",
         "```", "",
         "isnady checks the file (the zip must hold `isnady.db`, the schema must be one it reads, the sha256 must "
         "match `database.json`), puts it in place at the next start and keeps your previous database beside it "
         "(`isnady.<date-time>.bak.db`). Nothing is deleted.", "",
         "---", "",
         "## 🗂️ What is inside", "",
         "```",
         "isnady-data/",
         "├── catalog.json                     the list isnady reads (schema isnady-catalog/1)",
         "├── quran/                           the Qur'an, shared by both roads",
         "│   ├── suras.json                   the 114 suras",
         "│   ├── ara/ara-quransimple.json     the Arabic (Tanzil, verbatim)",
         "│   └── tur/  eng/  urd/ …           the translations, one folder per language",
         "├── hadith/                          the hadith collections",
         "│   ├── sunni/",
         "│   │   ├── sahih_al_bukhari/",
         "│   │   │   ├── book.json            numbers, chapters, references, grades (schema isnady-book/1)",
         "│   │   │   ├── ara.json             the Arabic text, chapter titles",
         "│   │   │   └── eng.json  tur.json … one file per translation",
         "│   │   └── musnad_ahmad_ibn_hanbal/ …",
         "│   └── shia/",
         "│       ├── al_kafi_al_kulayni/  man_la_yahduruhu_al_faqih_al_shaykh_al_saduq/  "
         "tahdhib_al_ahkam_al_shaykh_al_tusi/  al_istibsar_al_shaykh_al_tusi/  akhbar_al_rijal_al_kashshi/ …",
         "│       └── tahdhib_al_ahkam_al_shaykh_al_tusi/mashyakha.json   al-Tusi's roads (his Mashyakha), "
         "and al_istibsar_…/mashyakha.json",
         "├── sahifa/                          the written sources (schema isnady-sahifa/1)",
         "│   ├── sunni/sahifat_hammam_ibn_munabbih.json …",
         "│   └── shia/kitab_ali_fi_al_kutub_al_shiiyya.json …",
         "├── sira/",
         "│   └── sunni/al_sira_al_nabawiyya_ibn_hisham.md",
         "├── tabaqat/",
         "│   └── sunni/siyar_alam_al_nubala_al_dhahabi.md  tadhkirat_al_huffaz_al_dhahabi.md  "
         "al_isaba_fi_tamyiz_al_sahaba_ibn_hajar.md  usd_al_ghaba_ibn_al_athir.md",
         "├── rijal/",
         "│   ├── sunni/taqrib_al_tahdhib_ibn_hajar_al_asqalani.md",
         "│   └── shia/rijal_al_najashi_ahmad_ibn_ali_al_najashi.md  al_fihrist_muhammad_ibn_al_hasan_al_tusi.md  "
         "rijal_al_tusi_muhammad_ibn_al_hasan_al_tusi.md",
         "├── derived/                         computations already made (statistics, models …), as JSON",
         "└── database.json                    the ready database of the latest Release",
         "```", "",
         "**Names.** Every folder and every id is the book's full title with its compiler's name — "
         "`musnad_ahmad_ibn_hanbal`, `al_kafi_al_kulayni`, `taqrib_al_tahdhib_ibn_hajar_al_asqalani` — never a "
         "bare name. The same ids are what isnady imports by, and what its exports and saved computations are "
         "named after.", "",
         "**Sunni and Shia apart.** Every book says its tradition. isnady keeps the two side by side and never mixes "
         "their measures: the chains of a Sunni book are read the Sunni way and their narrators identified in Ibn "
         "Hajar's *Taqrib*; the chains of a Shia book are read the Shia way (al-Kulayni's teacher named without a "
         "term, his groups, the chain ending at one of the Fourteen Ma'sumun) and their narrators identified only "
         "in the Shia rijal works, judged in the Imami critics' own terms.", "",
         "---", ""])
    add(readme_groups(cat))
    add(readme_works(cat))
    add(readme_sizes(cat, target))
    for t, heading, note in (
            ("sunni", "📗 Sunni hadith collections",
             "The six books, the Muwatta and the Forties in Arabic and up to eight translations, with the grades of "
             "al-Albani, Shu'ayb al-Arna'ut, Zubair 'Ali Za'i and others where they graded them; Musnad Ahmad and "
             "Sunan al-Darimi in fully voweled Arabic; five more books in Arabic and English, by chapter; al-Hakim's "
             "al-Mustadrak in Arabic, with his own word on each hadith as its grade; and the books after them in "
             "Arabic, from hadith-kg (Ibn Hibban, al-Nasa'i's Kubra, al-Daraqutni, the musnads, al-Tabarani's Awsat and "
             "Saghir, the mu'jams, ajza' and amali), each hadith with its page in the printed edition."),
            ("shia", "📘 Shia hadith collections",
             "The Four Books: al-Kafi in its eight volumes with al-Majlisi's grade on nearly every hadith (*Mir'at "
             "al-'Uqul*, 13,931) and al-Behbudi's selection (*Sahih al-Kafi*), al-Saduq's *Man La Yahduruhu al-Faqih* "
             "and al-Tusi's *Tahdhib al-Ahkam* and *al-Istibsar* (in Arabic, from the OpenITI corpus); and fifteen "
             "more works of al-Saduq, al-Mufid, Ibn Qulawayh, al-Nu'mani, al-Tusi, al-Ahwazi and al-Muhsini, in "
             "Arabic and English.\n\nal-Saduq and al-Tusi name only the man they took a hadith from and give their "
             "own road to him at the end of the book, in their *Mashyakha*: al-Saduq's is the last entry of al-Faqih; "
             "al-Tusi's, which the OpenITI copies leave out, is beside each of his two books in `mashyakha.json` "
             "(`isnady-mashyakha/1`), his words from the printed edition. isnady draws these roads at the head of "
             "the chains (\"رويته عن\"); the books' texts are not changed.")):
        add([f"## {heading}", "", f"Folder: `hadith/{t}/`. " + note, "",
             "| Book | | Compiler | Genre | Hadith | Languages | Import id |", "|---|---|---|---|--:|---|---|"])
        for e in by[t]:
            add([f"| **{e['title']}** | {e['title_ar']} | {compiler(e)} | "
                 f"{GENRES[e['genre']][0] if e.get('genre') in GENRES else '—'} | {(e.get('hadith') or 0):,} | "
                 f"{', '.join(LANG_NAMES.get(c, c) for c in e['languages'])} | `{e['id']}` |"])
        add([f"| | | **{len(by[t])} books** | **{total[t]:,}** | | |", ""])
    add(["## 👥 Narrators (rijal)", "", "Folders: `rijal/sunni/` and `rijal/shia/`.", "",
         "| Work | | Tradition | Entries | What isnady does with it | Import id |", "|---|---|---|--:|---|---|"])
    uses = {"sunni": "every name in the Sunni chains is matched to its narrator; his rank on Ibn Hajar's twelve-step "
                     "scale, tabaqa, death year and book marks",
            "shia": "every name in the Shia chains is matched to its narrator; his reliability and creed in the "
                    "critic's own (Imami) terms — never on the Sunni scale"}
    for e in rijal:
        add([f"| **{e['title']}** | {e['title_ar']} | {e['tradition'].capitalize()} | {n_rijal[e['id']]} | "
             f"{RIJAL_USES.get(e['id']) or uses.get(e['tradition'], '')} | `{e['id']}` |"])
    q = cat.get("quran")
    if q:
        by_lang: dict[str, list] = {}
        for e in q["editions"]:
            if e["key"] != q["arabic"]:
                by_lang.setdefault(e["language"], []).append(e["author"])
        add(["", "## 📖 The Qur'an", "",
             "The text isnady shows in **Books → The Qur'an**, downloaded only when the reader asks for it: the Arabic "
             f"(Tanzil's simple script) and **{sum(len(v) for v in by_lang.values())} translations in "
             f"{len(by_lang)} languages**, each verse as its translator gave it. isnady can also read any other "
             "translation of the 98 languages from the source named in the credits.", "",
             "| Language | Translations |", "|---|---|"])
        for lang, names in by_lang.items():
            add([f"| {lang} | {', '.join(names)} |"])
        add(["", "Layout: `quran/suras.json` (the 114 suras: names in Arabic, English and Turkish, Meccan or Medinan, "
             "verses), `quran/<language>/<key>.json` (`{\"schema\": \"isnady-quran/1\", \"key\", \"language\", "
             "\"translator\", \"direction\", \"verses\": [[sura, verse, text], …]}`), and the `quran` section of "
             "catalog.json listing them."])
    works = [e for e in cat.get("library", []) if e["kind"] in ("sira", "tabaqat")]
    if works:
        add(["", "## 📜 Sira and tabaqat", "",
             "The life of the Prophet ﷺ and the lives of the scholars, generation by generation — read in isnady's "
             "**Books** like the hadith collections, chapter by chapter; al-Dhahabi's two works also give the text "
             "beside a narrator's written life and the Huffaz of the Scholars page, Ibn Hajar's *al-Isaba* and Ibn "
             "al-Athir's *Usd al-Ghaba* the entries of a Companion beside his life. Folders: `sira/sunni/` and "
             "`tabaqat/sunni/` (Sunni works; a Shia work would stand in `sira/shia/`, `tabaqat/shia/`).", "",
             "| Work | | Compiler | What it holds | Import id |", "|---|---|---|---|---|"])
        for e in works:
            lead = f"Compiled by {e.get('compiler', '')}. "
            what = e["description"][len(lead):] if e["description"].startswith(lead) else e["description"]
            add([f"| **{e['title'].split(' — ')[0]}** | {e['title_ar']} | {e.get('compiler', '')} | {what} | "
                 f"`{e['id']}` |"])
    sah = [e for e in cat.get("library", []) if e["kind"] == "sahifa"]
    if sah:
        add(["", "## 📜 Written sources (sahifa)", "",
             "The hadith that were written down early, and where that writing lives in the books — the Sunni road and "
             "the Shia road apart. Each file lists its hadith as `[book, number]` of the books here; imported, it is "
             "a book of isnady's **Books** whose hadith are those of the books themselves (nothing is copied). Only "
             "Hammam's sahifa came down whole; the others live in later books and are named so. Folders: "
             "`sahifa/sunni/` and `sahifa/shia/`.", ""])
        for road in ("sunni", "shia"):
            rows = [e for e in sah if e["tradition"] == road]
            if rows:
                add(["", f"**{road.capitalize()}**", "", "| Written source | | Hadith | Import id |",
                     "|---|---|--:|---|"])
                for e in rows:
                    add([f"| **{e['title']}** | {e.get('title_ar', '')} | {e.get('hadith') or 0:,} | `{e['id']}` |"])
    add(["", "---", "",
         "## 🧩 The formats", "",
         "<details>", "<summary><b>catalog.json — <code>isnady-catalog/1</code></b></summary>", "",
         "```json",
         "{",
         '  "schema": "isnady-catalog/1",',
         '  "id": "isnady", "name": "isnady — all sources (default)",',
         '  "homepage": "https://github.com/bayramkotan/isnady-data",',
         '  "entries": [',
         '    { "id": "sahih_al_bukhari", "title": "Sahih al-Bukhari", "title_ar": "صحيح البخاري",',
         '      "kind": "hadith", "tradition": "sunni", "format": "isnady",',
         '      "location": "hadith/sunni/sahih_al_bukhari/book.json", "book": "bukhari",',
         '      "languages": ["ara", "eng", "tur"], "license": "Unlicense", "hadith": 7590 }',
         "  ]",
         "}",
         "```", "",
         "`location` is relative to the catalog, so the same catalog works on GitHub, in a clone and on a USB "
         "stick. `kind` is `hadith` or `rijal` (in `entries`), `quran`, `sahifa`, `sira` or `tabaqat` (in "
         "`library`); `tradition` is `sunni` or `shia` (`all` for the Qur'an), and the folder follows both: "
         "`<kind>/<tradition>/…`; `format` names the reader isnady uses (`isnady`, `taqrib`, `najashi`, "
         "`openiti-work`, `isnady-sahifa` …). `sha256` and `size` are the book's fingerprint (the sha256 of its "
         "files) and its bytes: isnady compares the fingerprint with the one it imported and offers only the books "
         "that changed (Get updates).", "", "</details>", "",
         "<details>", "<summary><b>book.json and the language files — <code>isnady-book/1</code></b></summary>", "",
         "```json",
         "{",
         '  "schema": "isnady-book/1", "key": "kafi", "title": "al-Kafi — al-Kulayni", "title_ar": "الكافي",',
         '  "tradition": "shia", "compiler": "al-Kulayni (d. 329)",',
         '  "languages": { "ara": { "file": "ara.json", "name": "Arabic", "direction": "rtl" },',
         '                 "eng": { "file": "eng.json", "name": "English", "direction": "ltr" } },',
         '  "hadiths": [',
         '    { "n": "1:6", "sort": 100006.0, "s": 1002,',
         '      "grades": [["al-Majlisi (Mir\'at al-\'Uqul)", "موثق ول يقصر عن الصحيح"]] }',
         "  ]",
         "}",
         "```", "",
         "Each hadith: `n` its number as the book gives it, `sort` its place, `s` its chapter, `refs` other "
         "numberings, `grades` every grade as `[scholar, grade]`, exactly as written. Each language file "
         "(`ara.json`, `eng.json` …) holds `{\"language\", \"sections\": {chapter: title}, \"texts\": {number: text}}`.",
         "", "</details>", "",
         "<details>", "<summary><b>mashyakha.json — <code>isnady-mashyakha/1</code></b></summary>", "",
         "```json",
         "{",
         '  "schema": "isnady-mashyakha/1", "book": "tahdhib",',
         '  "title": "Mashyakha of Tahdhib al-Ahkam — al-Tusi", "title_ar": "مشيخة تهذيب الأحكام",',
         '  "compiler": "al-Tusi (d. 460)", "edition": "…", "pages": "https://ar.lib.eshia.ir/27854/1/4",',
         '  "text": "قال محمد بن الحسن بن علي الطوسي … فما ذكرنا في هذا الكتاب عن محمد بن يعقوب الكليني فقد أخبرنا به …"',
         "}",
         "```", "",
         "The compiler's own text alone, as the printed edition gives it above the editor's line: the editor's notes, "
         "their numbers and his brackets are left out, nothing else. isnady reads each road (\"وما ذكرته عن فلان "
         "فقد أخبرني به …\") and draws it at the head of the chains of the book beside it.",
         "", "</details>", "",
         "---", "",
         "## 🔄 How it is made", "",
         "Both are tools in the isnady repository:", "",
         "```bash",
         "python tools/build_data_repo.py --mirror ~/Github/isnady-data   # convert every source into this repository",
         "python tools/publish_database.py ~/Github/isnady-data           # a ready database for a Release, and derived/",
         "python tools/build_mashyakha.py PAGES ~/Github/isnady-data      # al-Tusi's Mashyakha, from the edition's pages",
         "```", "",
         "`publish_database.py` copies the database compactly, leaves out everything imported from a user's own "
         "files (they never leave that computer), zips it for a Release (`db-<date>`) and copies the saved "
         "computations into `derived/`, so they are not computed again for the same data.", "",
         "---", "",
         "## 📜 Licences and credits", "",
         "Every book records its licence, and isnady shows them all under **Help → Licences**. The texts here were "
         "first made available by others; thank you:", "",
         "| Texts | First published by | Licence |", "|---|---|---|",
         "| The six books, the Muwatta, the Forties — text and translations | fawazahmed0/hadith-api | The Unlicense |",
         "| Musnad Ahmad, Sunan al-Darimi — voweled text | Open Hadith Data | ODbL 1.0 (a database made from it stays under the ODbL) |",
         "| Riyad al-Salihin, al-Shama'il, Bulugh al-Maram, al-Adab al-Mufrad, Mishkat — text and English | sunnah.com, via AhmedBaset/hadith-json | not stated |",
         "| The Shia collections — text, English, grades | thaqalayn.net, via MohammedArab1/ThaqalaynAPI | not stated |",
         "| al-Hakim's Mustadrak; al-Saduq's Faqih, al-Tusi's Tahdhib and Istibsar; the Taqrib, al-Najashi's Rijal, al-Tusi's Rijal and "
         "Fihrist, al-Kashshi's Ikhtiyar; Ibn Hisham's Sira; al-Dhahabi's Siyar and Tadhkira; Ibn Hajar's Isaba and Ibn "
         "al-Athir's Usd al-Ghaba | the OpenITI corpus | "
         "not stated |",
         f"| {len(HKG)} hadith books after the Six — Ibn Hibban, al-Nasa'i's Kubra, al-Daraqutni, the musnads of "
         "al-Tayalisi, Ibn Rahawayh, al-Humaydi, al-Bazzar and Abu Ya'la, al-Tabarani's Awsat and Saghir, the "
         "mu'jams, mashyakhas, ajza' and amali — text, numbers and pages | "
         f"[hadith-kg]({HKG_URL}) by Emad Jumaah | CC BY 4.0 |",
         "| al-Tusi's Mashyakha of al-Tahdhib and al-Istibsar | the printed edition (Dar al-Kutub al-Islamiyya; "
         "al-Tahdhib with the Sharh al-Mashyakha of Hasan al-Musawi al-Kharsan), as "
         "[lib.eshia.ir](https://lib.eshia.ir) gives it | not stated |",
         "| The Qur'an — the Arabic and the translations | fawazahmed0/quran-api; the Arabic from tanzil.net, the "
         "translations from Tanzil, QuranEnc and others, each named in catalog.json | The Unlicense (the collection); "
         "Tanzil's text verbatim, as its terms ask |", "",
         "isnady itself is MIT-licensed: [bayramkotan/isnady](https://github.com/bayramkotan/isnady).", ""])
    return "\n".join(L)


def write_readme(target: Path) -> None:
    """The README of an isnady-data folder, from its catalog.json (no conversion, no download)."""
    cat = json.loads((target / "catalog.json").read_text(encoding="utf-8"))
    (target / "README.md").write_text(readme(cat, target), encoding="utf-8", newline="\n")
    print(f"README written to {target / 'README.md'}")


# the layout before 0.7.3 → the layout of 0.7.3: each kind its folder, each road its own under it
OLD_LAYOUT = (("sunni/", "hadith/sunni/"), ("shia/", "hadith/shia/"))
FLAT_KINDS = ("sira", "tabaqat")                   # sira/<file>, tabaqat/<file> → sira/sunni/<file> …


def relocated(location: str, tradition: str = "sunni") -> str:
    """A location of the old layout as the new one gives it (a new one, or a URL, unchanged)."""
    if "://" in location:
        return location
    for old, new in OLD_LAYOUT:
        if location.startswith(old):
            return new + location[len(old):]
    parts = location.split("/")
    if len(parts) == 2 and parts[0] in FLAT_KINDS:
        return f"{parts[0]}/{tradition if tradition in ('sunni', 'shia') else 'sunni'}/{parts[1]}"
    return location


def relocate_catalog(cat: dict) -> int:
    """Every location of a catalog in the new layout; how many changed."""
    changed = 0
    for e in cat.get("entries", []) + cat.get("library", []):
        if e.get("location"):
            new = relocated(e["location"], e.get("tradition", "sunni"))
            changed += new != e["location"]
            e["location"] = new
    return changed


def relayout(target: Path) -> int:
    """Move a folder of the old layout into the new one, and its catalog (and the shipped copy) with it."""
    import shutil

    moved = 0
    for old, new in OLD_LAYOUT:
        src = target / old.rstrip("/")
        if not src.is_dir():
            continue
        dest = target / new.rstrip("/")
        dest.mkdir(parents=True, exist_ok=True)
        for child in sorted(src.iterdir()):
            if (dest / child.name).exists():
                shutil.rmtree(dest / child.name) if (dest / child.name).is_dir() else (dest / child.name).unlink()
            shutil.move(str(child), str(dest / child.name))
            moved += 1
        src.rmdir()
    for kind in FLAT_KINDS:
        for f in sorted((target / kind).glob("*.md")):
            (target / kind / "sunni").mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(target / kind / "sunni" / f.name))
            moved += 1
    for path in (target / "catalog.json", BUNDLED / "isnady.json"):
        if path.exists():
            cat = json.loads(path.read_text(encoding="utf-8"))
            relocate_catalog(cat)
            write_json(path, cat)
    if (target / "catalog.json").exists():
        (target / "README.md").write_text(readme(json.loads((target / "catalog.json").read_text(encoding="utf-8"))),
                                          encoding="utf-8", newline="\n")
    return moved


def fingerprint(target: Path, location: str) -> tuple[str, int] | None:
    """(sha256, bytes) of what a catalog location stands for in the folder: a book's folder (book.json and its
    language files, in name order) or a single file; None when the folder does not hold it."""
    import hashlib

    if "://" in location:
        return None
    path = target / location
    files = sorted(p for p in path.parent.iterdir() if p.is_file()) if path.name == "book.json" and path.exists() \
        else ([path] if path.is_file() else [])
    if not files:
        return None
    if files == [path] and path.name != "book.json":     # one file: its own sha256, as the library always had
        raw = path.read_bytes()
        return hashlib.sha256(raw).hexdigest(), len(raw)
    h, size = hashlib.sha256(), 0
    for f in files:
        raw = f.read_bytes()
        h.update(f.name.encode() + b"\0" + hashlib.sha256(raw).digest())
        size += len(raw)
    return h.hexdigest(), size


def add_hashes(target: Path) -> int:
    """Every entry's fingerprint and size into the folder's catalog.json (and README): isnady compares them with
    what it imported, and offers only what changed (UPD5)."""
    path = target / "catalog.json"
    cat = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    classify(cat.get("entries", []))
    for e in cat.get("entries", []) + cat.get("library", []) + cat.get("works", []):
        if e.get("kind") == "quran":
            continue
        got = fingerprint(target, e.get("location") or "")
        if got:
            e["sha256"], e["size"] = got
            n += 1
    write_json(path, cat)
    (target / "README.md").write_text(readme(cat, target), encoding="utf-8", newline="\n")
    return n


def oi_into_catalog(target: Path, key: str, n: int, codes: list[str]) -> None:
    """A book of OI_HADITH new to isnady-data into its catalog (0.8.8: al-Mustadrak), after the last book of its
    tradition, its count and fingerprint with it; the shipped copy and the README follow."""
    title, ar, *_rest = OI_HADITH[key]
    tradition = OI_TRADITION.get(key, "shia")
    entry = _book_entry(tradition, key, title, ar, codes, None, CREDIT["openiti"], n, OI_HADITH_DESCRIPTION[key])
    path = target / "catalog.json"
    cat = json.loads(path.read_text(encoding="utf-8"))
    entries = [e for e in cat["entries"] if e["id"] != entry["id"]]
    last = max((i for i, e in enumerate(entries) if e.get("kind") == "hadith" and e.get("tradition") == tradition),
               default=len(entries) - 1)
    entries.insert(last + 1, entry)
    cat["entries"] = entries
    write_json(path, cat)
    add_hashes(target)
    write_json(BUNDLED / "isnady.json", json.loads(path.read_text(encoding="utf-8")))
    print(f"  catalog.json: {entry['id']} ({n:,} hadith), its shipped copy and the README")


HKG_COUNTS: dict[str, dict[str, int]] = {}     # book: how many of its reports are marfu, qudsi, mawquf, maqtu


def convert_hkg(target: Path, db: Path, key: str) -> tuple[int, list[str]]:
    """One book of hadith-kg (HKG) into hadith/sunni/<book>/: each hadith under its number in the source, with the page
    of the printed edition (refs.page) and what it is (type: marfu, mawquf, maqtu, qudsi); the Arabic as hadith-kg
    gives it, the whole report with its chain."""
    import sqlite3

    hid, _k, _code, title, ar, compiler, year, _dar, _tabaa = HKG_BY_KEY[key]
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    hadiths, texts = [], {}
    for no, page, type_no, nass in conn.execute(
            "SELECT no_inbook, page_no, type_no, nass FROM hadiths WHERE book_id = ? ORDER BY no_inbook", (hid,)):
        text = re.sub(r"[ \t]+", " ", (nass or "").replace("\r", "")).strip()
        if not text:
            continue
        n = str(no)
        kind = HKG_TYPE.get(type_no, "marfu")
        h = {"n": n, "sort": float(no), "s": 1, "type": kind, "refs": {"type": kind}}
        if page:
            h["refs"]["page"] = str(page)
        hadiths.append(h)
        texts[n] = text
    conn.close()
    HKG_COUNTS[key] = {t: sum(1 for h in hadiths if h["type"] == t) for t in HKG_TYPES}
    langs = {"ara": {"texts": texts, "sections": {"1": ar}}}
    return write_book(target, "sunni", key, title, ar, f"{compiler} (d. {year})", HKG_LICENSE, CREDIT["hkg"],
                      hadiths, langs)


def _read_hkg(db: Path, hid: int, ar: str) -> tuple[list[dict], dict[str, dict], dict[str, int]]:
    """The reports of one hadith-kg book: isnady-book hadiths (number, page and whose word in refs), their Arabic
    texts in one section, and how many of them are marfu, qudsi, mawquf, maqtu."""
    import sqlite3

    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    hadiths, texts = [], {}
    for no, page, type_no, nass in conn.execute(
            "SELECT no_inbook, page_no, type_no, nass FROM hadiths WHERE book_id = ? ORDER BY no_inbook", (hid,)):
        text = re.sub(r"[ \t]+", " ", (nass or "").replace("\r", "")).strip()
        if not text:
            continue
        n, kind = str(no), HKG_TYPE.get(type_no, "marfu")
        h = {"n": n, "sort": float(no), "s": 1, "type": kind, "refs": {"type": kind}}
        if page:
            h["refs"]["page"] = str(page)
        hadiths.append(h)
        texts[n] = text
    conn.close()
    counts = {t: sum(1 for h in hadiths if h["type"] == t) for t in HKG_TYPES}
    return hadiths, {"ara": {"texts": texts, "sections": {"1": ar}}}, counts


def convert_work(target: Path, db: Path, key: str) -> dict:
    """One work of hadith-kg (WORKS) into <kind>/<tradition>/<book>/, and its catalog entry."""
    hid, _k, kind, trad, genre, tags, title, ar, compiler, year = WORKS_BY_KEY[key]
    hadiths, langs, counts = _read_hkg(db, hid, ar)
    n, codes = write_book(target, trad, key, title, ar, f"{compiler} (d. {year})", HKG_LICENSE, CREDIT["hkg"],
                          hadiths, langs, kind=kind, split=WORK_SPLIT)
    return {"id": FOLDER[key], "title": title, "title_ar": ar, "kind": kind, "tradition": trad, "format": "isnady",
            "location": f"{kind}/{trad}/{FOLDER[key]}/book.json", "book": key, "languages": codes,
            "license": HKG_LICENSE, "hadith": n, "types": counts, "genre": genre, "tags": list(tags),
            "source_name": f"isnady-data: {title}", "source_key": f"isnady-{key}",
            "description": (f"Compiled by {compiler} (d. {year}). Arabic, as hadith-kg gives it (CC BY 4.0), each "
                            "report under its number in the source, with its page in the printed edition and whose "
                            f"word it is: {counts['marfu'] + counts['qudsi']:,} of its {n:,} reports go back to the "
                            "Prophet.")}


def works_into_catalog(target: Path, new: list[dict]) -> None:
    """The works converted into the folder's catalog, under "works" in WORKS' order (the entries the isnady of
    today reads stay as they are), with their fingerprints; the shipped copy and the README follow."""
    path = target / "catalog.json"
    cat = json.loads(path.read_text(encoding="utf-8"))
    ids = {e["id"] for e in new}
    keys = list(WORKS_BY_KEY)
    works = [e for e in cat.get("works", []) if e["id"] not in ids] + new
    works.sort(key=lambda e: keys.index(e["book"]) if e.get("book") in WORKS_BY_KEY else len(keys))
    cat["works"] = works
    write_json(path, cat)
    add_hashes(target)
    write_json(BUNDLED / "isnady.json", json.loads(path.read_text(encoding="utf-8")))
    print(f"  catalog.json: {len(new)} works of hadith-kg under works "
          f"({sum(e['hadith'] for e in new):,} reports), its shipped copy and the README")


def hkg_into_catalog(target: Path, done: dict[str, tuple[int, list[str]]]) -> None:
    """The books of hadith-kg converted into the folder's catalog, after its last Sunni hadith book, in HKG's order;
    their counts and fingerprints with them; the shipped copy and the README follow."""
    path = target / "catalog.json"
    cat = json.loads(path.read_text(encoding="utf-8"))
    new = [_book_entry("sunni", key, HKG_BY_KEY[key][3], HKG_BY_KEY[key][4], codes, HKG_LICENSE, CREDIT["hkg"], n,
                       hkg_description(key)) for key, (n, codes) in done.items()]
    for e in new:
        if e["book"] in HKG_COUNTS:
            e["types"] = HKG_COUNTS[e["book"]]
    ids = {e["id"] for e in new} | {FOLDER[k] for k in HKG_DROPPED}
    entries = [e for e in cat["entries"] if e["id"] not in ids]
    last = max((i for i, e in enumerate(entries) if e.get("kind") == "hadith" and e.get("tradition") == "sunni"),
               default=len(entries) - 1)
    keys = list(HKG_BY_KEY)
    new.sort(key=lambda e: keys.index(e["book"]))
    entries[last + 1:last + 1] = new
    cat["entries"] = entries
    write_json(path, cat)
    add_hashes(target)
    write_json(BUNDLED / "isnady.json", json.loads(path.read_text(encoding="utf-8")))
    print(f"  catalog.json: {len(new)} books of hadith-kg ({sum(n for n, _ in done.values()):,} hadith), "
          "its shipped copy and the README")


def hkg_import(target: Path | None = None, tries: int = 20, wait: int = 30) -> int:
    """The books of hadith-kg into this computer's isnady, from the repository chosen in Settings → Data sources, once
    isnady-data with them is pushed: its catalog read again (GitHub's raw files are cached for a few minutes after a
    push, so it is asked again until every book is listed — and, given the isnady-data folder (target), until each
    book's fingerprint is the one of that folder), then the books not here yet or changed, like iy catalog update, the
    narrators identified once at the end; the books taken out (HKG_DROPPED) are removed. publish_database.py needs
    the database so."""
    import time

    sys.path.insert(0, str(ROOT / "src"))          # this repository's isnady, not an installed one
    from isnady.core import catalog, imports, repositories
    from isnady.data import db

    want = {FOLDER[key] for key in HKG_BY_KEY}
    sha = {}
    if target is not None:
        local = json.loads((target / "catalog.json").read_text(encoding="utf-8"))
        sha = {e["id"]: e.get("sha256") for e in local["entries"] if e["id"] in want}
    repo = repositories.selected()
    for attempt in range(1, tries + 1):
        listed = {e.id: e.sha256 for e in repositories.entries(repo, refresh=True)}
        late = {i for i in want if i not in listed or (sha and listed[i] != sha.get(i))}
        if not late:
            break
        print(f"  {repo.id}: {len(late)} of the {len(want)} books not as pushed yet; asked again in {wait} s "
              f"({attempt}/{tries})", flush=True)
        time.sleep(wait)
    else:
        print(f"{repo.id}: the catalog does not list the books of hadith-kg as pushed; push isnady-data first",
              file=sys.stderr)
        return 1
    conn = db.connect()
    try:
        for key, row in HKG_DROPPED.items():
            if imports.remove_source(conn, f"isnady-{key}"):
                print(f"  removed: {row[3]}", flush=True)
        db.cleanup(conn)
        items = [i for i in catalog.updates(conn) if i["entry"].id in want and i["why"] in ("new", "changed")]
        print(f"Importing {len(items)} books of hadith-kg", flush=True)
        imported, failed, _narrators = catalog.update(conn, items, progress=lambda m: print(f"  {m}", flush=True))
    finally:
        conn.close()
    print(f"Imported: {len(imported)} of {len(items)}")
    for label, why in failed:
        print(f"  failed: {label}: {why}", file=sys.stderr)
    return 1 if failed else 0


def write_catalogs() -> None:
    """The catalogs shipped with isnady: the optional repositories (and isnady-data's, unless a mirror wrote it)."""
    if not (BUNDLED / "isnady.json").exists():
        write_json(BUNDLED / "isnady.json", own_catalog())
    for cat in external_catalogs():
        write_json(BUNDLED / f"{cat['id']}.json", cat)
    print(f"Catalogs written to {BUNDLED}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalogs", action="store_true", help="write the catalogs shipped with isnady")
    ap.add_argument("--mirror", metavar="DIR", help="build the isnady-data repository in DIR (its catalog is also "
                                                    "written as the copy shipped with isnady)")
    ap.add_argument("--languages", help="with --mirror: only these languages of the translated books, e.g. ara,eng,tur")
    ap.add_argument("--quran", metavar="DIR", help="build only quran/ in the isnady-data folder DIR: the Arabic and the "
                                                   "translations chosen above, and its section of the catalog")
    ap.add_argument("--library", metavar="DIR", help="build quran/, sira/ and tabaqat/ in the isnady-data folder DIR "
                                                     "and the catalog's library (everything that is not hadith or rijal)")
    ap.add_argument("--sahifa", metavar="DIR", help="build sahifa/ in the isnady-data folder DIR: the written sources "
                                                    "read from --database, and the catalog's library")
    ap.add_argument("--database", metavar="FILE", help="with --sahifa: an isnady.db with the books imported "
                    "(without it, the sahifa/ files already in DIR are listed in the catalog)")
    ap.add_argument("--relayout", metavar="DIR", help="move the isnady-data folder DIR to the layout of 0.7.3 "
                                                      "(hadith/sunni/, hadith/shia/, sira/sunni/, tabaqat/sunni/)")
    ap.add_argument("--hashes", metavar="DIR", help="write each book's fingerprint and size into the catalog of the "
                                                    "isnady-data folder DIR")
    ap.add_argument("--readme", metavar="DIR", help="write only the README of the isnady-data folder DIR, from its catalog")
    ap.add_argument("--openiti-hadith", metavar="DIR", help="convert the Shia collections read from the OpenITI corpus "
                                                             "(al-Faqih, al-Tahdhib, al-Istibsar, al-Kashshi's reports) into the isnady-data "
                                                             "folder DIR: hadith/shia/<book>/ (the catalog is not touched)")
    ap.add_argument("--only", metavar="KEYS", help="with --openiti-hadith or --hkg: only these books (e.g. mustadrak)")
    ap.add_argument("--hkg", metavar="DIR", help="convert the hadith books of hadith-kg (CC BY 4.0) that isnady-data "
                                                 "does not have into the isnady-data folder DIR: hadith/sunni/<book>/, "
                                                 "and add them to its catalog (needs --hkg-db)")
    ap.add_argument("--hkg-db", metavar="FILE", help="with --hkg or --hkg-works: hadith-kg.db, downloaded from "
                                                    + HKG_URL)
    ap.add_argument("--hkg-works", metavar="DIR", help="convert the other works of hadith-kg (CC BY 4.0) — sciences "
                                                       "of hadith, 'aqida, fiqh, tafsir, sira, history, zuhd … — into "
                                                       "the isnady-data folder DIR, each under its kind, and list "
                                                       "them under works in its catalog (needs --hkg-db)")
    ap.add_argument("--hkg-import", nargs="?", const="", metavar="DIR",
                    help="after isnady-data with them is pushed: import the books of hadith-kg into this computer's "
                         "isnady, the changed ones again, and remove the ones taken out (publish_database.py needs "
                         "them); with the isnady-data folder DIR, waits until GitHub serves its catalog")
    ap.add_argument("--local", metavar="DIR", help="with --openiti-hadith: read the OpenITI files from DIR, where they "
                                                   "were downloaded under their own names")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT / "src"))          # this repository's isnady, not an installed one
    if a.readme:
        write_readme(Path(a.readme).expanduser())
        return 0
    if a.hkg_works:
        if not a.hkg_db:
            ap.error("--hkg-works needs --hkg-db (hadith-kg.db from " + HKG_URL + ")")
        target, db = Path(a.hkg_works).expanduser(), Path(a.hkg_db).expanduser()
        works_into_catalog(target, [convert_work(target, db, key)
                                    for key in (a.only.split(",") if a.only else WORKS_BY_KEY)])
        return 0
    if a.hkg_import is not None:
        return hkg_import(Path(a.hkg_import).expanduser() if a.hkg_import else None)
    if a.hkg:
        if not a.hkg_db:
            ap.error("--hkg needs --hkg-db (hadith-kg.db from " + HKG_URL + ")")
        target, db = Path(a.hkg).expanduser(), Path(a.hkg_db).expanduser()
        import shutil

        for key, row in HKG_DROPPED.items():
            gone = target / "hadith" / "sunni" / FOLDER[key]
            if gone.exists():
                shutil.rmtree(gone)
                print(f"  hadith/sunni/{FOLDER[key]}: taken out ({row[3]})")
        done = {key: convert_hkg(target, db, key) for key in (a.only.split(",") if a.only else HKG_BY_KEY)}
        hkg_into_catalog(target, done)
        return 0
    if a.openiti_hadith:
        target = Path(a.openiti_hadith).expanduser()
        for key in (a.only.split(",") if a.only else OI_HADITH):
            n, codes = convert_oi(target, key, Path(a.local).expanduser() if a.local else None)
            if a.only:
                oi_into_catalog(target, key, n, codes)
        return 0
    if a.hashes:
        target = Path(a.hashes).expanduser()
        print(f"{target}: the fingerprints of {add_hashes(target)} books written into catalog.json")
        return 0
    if a.relayout:
        target = Path(a.relayout).expanduser()
        n = relayout(target)
        print(f"{target}: {n} books and works moved to hadith/<road>/, sira/<road>/, tabaqat/<road>/; "
              "the catalog, its shipped copy and the README follow them")
        return 0
    if a.sahifa:
        target = Path(a.sahifa).expanduser()
        if a.database:                       # read again from a database; without one, the files already there
            n = build_sahifa(target, Path(a.database).expanduser())
        else:
            n = len(list((target / "sahifa").glob("*/*.json")))
            if not n:
                ap.error("no sahifa/ in that folder: give --database (an isnady.db with the books imported)")
        library_into_catalogs(target)
        print(f"sahifa/ written to {target}: {n} written sources, the catalog and its shipped copy")
        return 0
    if a.library:
        target = Path(a.library).expanduser()
        quran_into_catalogs(target, build_quran(target))
        build_library(target)
        library_into_catalogs(target)
        print(f"The library written to {target}: the Qur'an, {len(LIBRARY)} works, the catalog and its shipped copy")
        return 0
    if a.quran:
        target = Path(a.quran).expanduser()
        section = build_quran(target)
        quran_into_catalogs(target, section)
        print(f"quran/ written to {target}: {len(section['editions'])} texts (the catalog and its shipped copy too)")
        return 0
    if not (a.catalogs or a.mirror):
        ap.print_help()
        return 2
    sys.path.insert(0, str(ROOT / "src"))
    if a.mirror:
        mirror(Path(a.mirror).expanduser(), set(a.languages.split(",")) if a.languages else None)
    if a.catalogs:
        write_catalogs()
    return 0


if __name__ == "__main__":
    sys.exit(main())
