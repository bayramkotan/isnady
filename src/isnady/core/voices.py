"""The AI voices of Read aloud (0.8.21): Piper (github.com/OHF-Voice/piper1-gpl), a neural text-to-speech that runs on
this computer, offline once a language's voice is downloaded. A voice is two files, a model (.onnx, 60-120 MB) and
its settings (.onnx.json), from huggingface.co/rhasspy/piper-voices; they are kept in the voices folder of the data
folder and shared by every profile.

The catalog of the languages isnady has texts in (and a few beside them) is written here, so Preferences → Read aloud
can list them with no connection; voices.json of the voice repository, fetched before a download and kept beside the
voices, adds the voices published since and the checksums of today.

No Qt here: gui/voice.py plays what synthesize() gives, `iy` could too.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import threading
import urllib.request
from pathlib import Path

from isnady.core.i18n import N_
from isnady.data import paths

REPOSITORY = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
VOICES_JSON = REPOSITORY + "voices.json?download=true"
SITE = "https://github.com/OHF-Voice/piper1-gpl"

# the language of a text (editions.language) → the language family of the voices; the order of Preferences. The
# languages of the books first, then (0.8.24) every interface
# language Piper has voices for — their voices come from voices.json, read from Piper's store
LANGUAGES = {"Arabic": "ar", "Turkish": "tr", "English": "en", "Urdu": "ur", "Bengali": "bn", "Indonesian": "id",
             "Russian": "ru", "French": "fr", "Tamil": "ta", "Persian": "fa", "German": "de", "Spanish": "es",
             "Portuguese": "pt", "Italian": "it", "Dutch": "nl", "Polish": "pl", "Czech": "cs", "Slovak": "sk",
             "Hungarian": "hu", "Romanian": "ro", "Greek": "el", "Ukrainian": "uk", "Serbian": "sr", "Slovenian": "sl",
             "Swedish": "sv", "Danish": "da", "Norwegian": "no", "Finnish": "fi", "Latvian": "lv", "Vietnamese": "vi",
             "Hindi": "hi", "Chinese": "zh", "Kazakh": "kk", "Swahili": "sw"}
FAMILY = {code: lang for lang, code in LANGUAGES.items()}
# the names of the languages added in 0.8.24, for the translations (Preferences → Read aloud shows them)
LANGUAGE_NAMES = (N_("Portuguese"), N_("Italian"), N_("Dutch"), N_("Polish"), N_("Czech"), N_("Slovak"),
                  N_("Hungarian"), N_("Romanian"), N_("Greek"), N_("Ukrainian"), N_("Serbian"), N_("Slovenian"),
                  N_("Swedish"), N_("Danish"), N_("Norwegian"), N_("Finnish"), N_("Latvian"), N_("Vietnamese"),
                  N_("Hindi"), N_("Chinese"), N_("Kazakh"), N_("Swahili"))

# key: (language, country, quality, speakers, folder in the repository, model bytes, model md5, settings md5)
# medium and high voices of voices.json, December 2026; x_low and low ones are left out (they sound it)
CATALOG = {
    "ar_JO-clartts-medium": ("Arabic", "Jordan", "medium", 1, "ar/ar_JO/clartts/medium", 63221984, "015df36143e7a9dc74d9623477cdbe2b", "40b1cbcc7a8694547df49ebdbe2e5e25"),
    "ar_JO-kareem-medium": ("Arabic", "Jordan", "medium", 1, "ar/ar_JO/kareem/medium", 63221984, "2ea13b5f01be591a353183f356f8ab20", "3ad8c5fb2a847629b6fce8ec19bd526a"),
    "bn_BD-google-medium": ("Bengali", "Bangladesh", "medium", 16, "bn/bn_BD/google/medium", 76782515, "796bd28ef88a2b437c215e16ef378b43", "36050bbcb1a4214b38cd720d41442cb8"),
    "de_DE-kerstin-medium": ("German", "Germany", "medium", 1, "de/de_DE/kerstin/medium", 63221984, "0013e471e4790f35b89d140b7fec8706", "4492edc7e2a3d45887c981ccd9e0629a"),
    "de_DE-mls-medium": ("German", "Germany", "medium", 236, "de/de_DE/mls/medium", 76961079, "bb543a8e82b95993cdd2199a0049623b", "3fb96c627820ac38cff6e8c3ac0e4aa0"),
    "de_DE-thorsten-high": ("German", "Germany", "high", 1, "de/de_DE/thorsten/high", 113895201, "256505fe58fb8b9d6ed78b83f6b8a9d2", "e81686e00a9d825e2488ead660bec6fd"),
    "de_DE-thorsten-medium": ("German", "Germany", "medium", 1, "de/de_DE/thorsten/medium", 63221984, "e2fe077168bfe802e951e717dfa85873", "dac4f7530c978753aeb40f214245659f"),
    "de_DE-thorsten_emotional-medium": ("German", "Germany", "medium", 8, "de/de_DE/thorsten_emotional/medium", 76766131, "267acacfbc673ee892dd7b0394d1b036", "cf809e0a5a39ff0fa07ad950e3838d55"),
    "en_GB-alan-medium": ("English", "Great Britain", "medium", 1, "en/en_GB/alan/medium", 63221984, "496b1d420e2623d0bc0649cfdca23650", "7904db70c161a437d9a7182708bf864a"),
    "en_GB-alba-medium": ("English", "Great Britain", "medium", 1, "en/en_GB/alba/medium", 63221984, "b802b4229cf62bb98d53a617dfd8fd4c", "10d5edf2d4fea5090f54f6822f6d3087"),
    "en_GB-aru-medium": ("English", "Great Britain", "medium", 12, "en/en_GB/aru/medium", 76774323, "9914e2e10dac0086b48203bb98e0ead7", "83fd5ddb010ce4155afe1e6f10ca94fd"),
    "en_GB-cori-high": ("English", "Great Britain", "high", 1, "en/en_GB/cori/high", 114219352, "3474a80133d9a03e6870d2ac42c18806", "0f7d42e77a99193006aa34a34442f5e0"),
    "en_GB-cori-medium": ("English", "Great Britain", "medium", 1, "en/en_GB/cori/medium", 63221984, "82937b3877db782440eecfe0b8cb204c", "01fe92fbeb956e4dec8c996e213cb085"),
    "en_GB-jenny_dioco-medium": ("English", "Great Britain", "medium", 1, "en/en_GB/jenny_dioco/medium", 63221984, "4c0a813acbca7eaf6bf3fd9cb082e2e5", "66e5de2f8b102b912b76e4cff8a0e7a6"),
    "en_GB-northern_english_male-medium": ("English", "Great Britain", "medium", 1, "en/en_GB/northern_english_male/medium", 63221984, "5152be2967f911533402a4e24e85e9c4", "470972d40802786926ab59a65caab3ee"),
    "en_GB-semaine-medium": ("English", "Great Britain", "medium", 4, "en/en_GB/semaine/medium", 76757937, "b6a30fee16689731337fb1f6f0c3534b", "e02cfda1ee21125814da53fa2d05efa5"),
    "en_GB-vctk-medium": ("English", "Great Britain", "medium", 109, "en/en_GB/vctk/medium", 76972979, "f447bdf9d7a1fb1775ea41cbeedf6b3e", "afef1d00a4fd0d32f7133c02a5a5b403"),
    "en_US-amy-medium": ("English", "United States", "medium", 1, "en/en_US/amy/medium", 63221984, "38778d5003301dd7283706ed56f544cc", "3616bd23216051a89dc9ff554c3cb486"),
    "en_US-arctic-medium": ("English", "United States", "medium", 18, "en/en_US/arctic/medium", 76786611, "4e4604ad73c9b307e69fb23f03a3173e", "442b74d467843b4902d2800fda7a2fe9"),
    "en_US-bryce-medium": ("English", "United States", "medium", 1, "en/en_US/bryce/medium", 63531379, "a8482817c3bdc3d20121a0e31bfa9809", "a548d1d4ce8579f5a16926bdec77c7bf"),
    "en_US-hfc_female-medium": ("English", "United States", "medium", 1, "en/en_US/hfc_female/medium", 63221984, "b05125d42b399788c6365fb46a6f7a09", "399de0f809c4cd29dba64fcfda96ca62"),
    "en_US-hfc_male-medium": ("English", "United States", "medium", 1, "en/en_US/hfc_male/medium", 63221984, "41c00fb6a9850c30c3aecfb4c03d1ac6", "4b14c3d08f6cc9894ec499a6b1842ebb"),
    "en_US-hifi_tts_92-medium": ("English", "United States", "medium", 1, "en/en_US/hifi_tts_92/medium", 63221984, "35abf46e3c04b84a0526316bbd3cbda0", "9bd941239187d56e055ddffac93d5b22"),
    "en_US-joe-medium": ("English", "United States", "medium", 1, "en/en_US/joe/medium", 63221984, "8dd388e2a102cbde27ca3fba4e78f488", "52d70146e7b2340ff5fee410f2dc9041"),
    "en_US-john-medium": ("English", "United States", "medium", 1, "en/en_US/john/medium", 63531379, "70480857f21f2560f3a232722023b36d", "f2d04611b498e14d394385d1ec8a2d2d"),
    "en_US-kathleen-medium": ("English", "United States", "medium", 1, "en/en_US/kathleen/medium", 63221984, "25e2f89714d6e90d21e1f7892a962250", "326b026a73dd57c1e571f5309c53eb2d"),
    "en_US-kristin-medium": ("English", "United States", "medium", 1, "en/en_US/kristin/medium", 63531379, "5fed42d2296baca042e2bf74785db725", "70bc97d350c796c64ea5e4d08241afac"),
    "en_US-kusal-medium": ("English", "United States", "medium", 1, "en/en_US/kusal/medium", 63221984, "bddef4d1b64369f48f9daf474177f3c1", "34d593f8040f314df1b00e703ed6327f"),
    "en_US-l2arctic-medium": ("English", "United States", "medium", 24, "en/en_US/l2arctic/medium", 76798899, "e8c3014db60614418d3e4443b8eeb20c", "96f05aa8049a75b533e8a7a0d816451b"),
    "en_US-lessac-high": ("English", "United States", "high", 1, "en/en_US/lessac/high", 113895201, "99d1f6181a7f5ccbe3f117ba8ce63c93", "02e8e364c86b5d3b75e81704b0369856"),
    "en_US-lessac-medium": ("English", "United States", "medium", 1, "en/en_US/lessac/medium", 63201294, "2fc642b535197b6305c7c8f92dc8b24f", "c1f2b7bddefe113f3255ff9ef234cfd3"),
    "en_US-libritts-high": ("English", "United States", "high", 904, "en/en_US/libritts/high", 136673811, "61d7845257f8abdc27476f606151ef8d", "cb1564bb779f3b1f87e2de778adeb669"),
    "en_US-libritts_r-medium": ("English", "United States", "medium", 904, "en/en_US/libritts_r/medium", 78580914, "bb2c2776cffbfd736c7c497f620c0ca6", "c740db18a0dab11b13ce0292ea1196c6"),
    "en_US-ljspeech-high": ("English", "United States", "high", 1, "en/en_US/ljspeech/high", 114199011, "dad093b5d2cff6a5fda99883ceda09d1", "de98fc398ddead60fb82d93bfafb3ad1"),
    "en_US-ljspeech-medium": ("English", "United States", "medium", 1, "en/en_US/ljspeech/medium", 63531379, "109d552e9dd78d92d1169a7edd6de38d", "0668112b8b3ac5bb4b12c2b1a366776a"),
    "en_US-mike-medium": ("English", "United States", "medium", 1, "en/en_US/mike/medium", 63221984, "4d59d1813484bedfb99a44204ce6e991", "1ddf7bcf4b67eb6ec61b39e4bf46f90e"),
    "en_US-norman-medium": ("English", "United States", "medium", 1, "en/en_US/norman/medium", 63531379, "829cea515dc724d694b83b71e8083f9f", "975830d6f230f6eccf657d265de99eba"),
    "en_US-reza_ibrahim-medium": ("English", "United States", "medium", 1, "en/en_US/reza_ibrahim/medium", 63511038, "b9d4059c794df8336060fb7f36264a43", "94aa2ac1bcb4c64f3c4c561d5d5f5676"),
    "en_US-ryan-high": ("English", "United States", "high", 1, "en/en_US/ryan/high", 120786792, "5d879a17bddf5007f76655b445ba78b4", "444ff9d6c17218a0eb1d12a20559d869"),
    "en_US-ryan-medium": ("English", "United States", "medium", 1, "en/en_US/ryan/medium", 63221984, "6431a4a167687c60044d9768a47befa3", "d419c3b6ca92515179541f9e6facc266"),
    "en_US-sam-medium": ("English", "United States", "medium", 1, "en/en_US/sam/medium", 63221984, "30617b087cfcfbb5ec3acfcdbb7da121", "69518828104dae64de0718234369ce9e"),
    "es_AR-daniela-high": ("Spanish", "Argentina", "high", 1, "es/es_AR/daniela/high", 114199011, "e373fb657c93877dbc438badeadff4cb", "b68d699a1779d98ee94c0cd9a08ba95b"),
    "es_ES-davefx-medium": ("Spanish", "Spain", "medium", 1, "es/es_ES/davefx/medium", 63221984, "0e0aa6d60c4cf692f86c27ee31801e01", "8e9cb5395dc87dea98b87406b407c963"),
    "es_ES-sharvard-medium": ("Spanish", "Spain", "medium", 2, "es/es_ES/sharvard/medium", 76753841, "f1c228def498dbfefe3b946369510748", "aa08e0069d839544e3384e39cc9f8b98"),
    "es_MX-ald-medium": ("Spanish", "Mexico", "medium", 1, "es/es_MX/ald/medium", 63221984, "3b9af44658b3912214dd6397d5089764", "c2d1d1645f4b64eb0b18692fda751d81"),
    "es_MX-claude-high": ("Spanish", "Mexico", "high", 1, "es/es_MX/claude/high", 63122309, "cb1966e0ff20ca3aa010f6c9a0ce296a", "36882201922fabb409f18d284af3eddd"),
    "fa_IR-amir-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/amir/medium", 63221984, "0cfeb811a08d52261882ee03f3f1d6e8", "de12ba86fefd33427a4780dd25d9a653"),
    "fa_IR-ganji-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/ganji/medium", 63516050, "b50577af60b986135b37edaeaabb01b9", "717462455e6abf8a4b8ea2365faaa41c"),
    "fa_IR-ganji_adabi-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/ganji_adabi/medium", 63516050, "596844694672ac3d007c544301874553", "4ddbb3131d8bbf33cdc4d441062db6f4"),
    "fa_IR-gyro-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/gyro/medium", 63122309, "e8ce094894c8ec2a77bfd0397b45d112", "15bcedc4117870524b30b0e07bdee27f"),
    "fa_IR-magnoliasis-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/magnoliasis/medium", 63221984, "f3bd8affea021a1d6874524b1eb215b3", "95399f95271b4436377b1a9842a75398"),
    "fa_IR-reza_ibrahim-medium": ("Persian", "Iran", "medium", 1, "fa/fa_IR/reza_ibrahim/medium", 63511038, "b9d4059c794df8336060fb7f36264a43", "2b6d6de83d6ea01f161e992b6a1edc8e"),
    "fr_FR-mls-medium": ("French", "France", "medium", 125, "fr/fr_FR/mls/medium", 76733750, "87831389d3ae92347d91e38b0c57add9", "be41a30aab03788f5e5c4fe51620ccbe"),
    "fr_FR-siwis-medium": ("French", "France", "medium", 1, "fr/fr_FR/siwis/medium", 63221984, "bb8456dcd54ce8143ee62c19bf2d4b41", "9b6d1fac88510aa90c0cfc5a74e224fe"),
    "fr_FR-tom-medium": ("French", "France", "medium", 1, "fr/fr_FR/tom/medium", 63511038, "5b460c2394a871e675f5c798af149412", "964d58602df7adf76c2401b070f68ea2"),
    "fr_FR-upmc-medium": ("French", "France", "medium", 2, "fr/fr_FR/upmc/medium", 76753841, "4ba2957995b89edfef5596b031015efb", "ac9461ce0b65531a7ebdae949ac66c5b"),
    "id_ID-news_tts-medium": ("Indonesian", "Indonesia", "medium", 1, "id/id_ID/news_tts/medium", 63221984, "119c9f6b4169a858a9777b1db9ab880f", "11024b46b18877e77e8b742f98834ea4"),
    "ru_RU-denis-medium": ("Russian", "Russia", "medium", 1, "ru/ru_RU/denis/medium", 63221984, "0fdddcfaf23c01e9804bab8004e7d725", "f4932d114829349b68007cbf4ee5147e"),
    "ru_RU-dmitri-medium": ("Russian", "Russia", "medium", 1, "ru/ru_RU/dmitri/medium", 63221984, "3f68914893fb107c454fd05e80196981", "7ba9b8c1470022d238b09c997bd46a9f"),
    "ru_RU-irina-medium": ("Russian", "Russia", "medium", 1, "ru/ru_RU/irina/medium", 63221984, "a7e61525daefc165af950d664ce644dd", "1a22baddac31c67f5c0a20635a076955"),
    "ru_RU-ruslan-medium": ("Russian", "Russia", "medium", 1, "ru/ru_RU/ruslan/medium", 63221984, "6dc14778060ebe7ffb56e7270fb05e53", "4cfcf3869c529cc61161b70bf9a8dea4"),
    "ta_IN-google-medium": ("Tamil", "India", "medium", 40, "ta/ta_IN/google/medium", 76831667, "5ab8087fc7a9f5a34b3c4ecb8b0e8838", "0300f18042b8b07e240bda4fb0dd7f87"),
    "tr_TR-dfki-medium": ("Turkish", "Turkey", "medium", 1, "tr/tr_TR/dfki/medium", 63221984, "fb614e65cc49fb2041bb2896f6fb0f25", "d360e44e880c2260a36908545777860c"),
    "ur_PK-aegis_female-medium": ("Urdu", "Pakistan", "medium", 1, "ur/ur_PK/aegis_female/medium", 63515589, "81f9f9772025785f548e1aa0de3361b7", "6ee1b0405998a314c51c6744b714becd"),
    "ur_PK-fasih-medium": ("Urdu", "Pakistan", "medium", 1, "ur/ur_PK/fasih/medium", 64832023, "f32ec2c6ebcc6bd1752cab0b932859c7", "0cc49a3a9f342ea849b62766e9017f7a"),
}

# the countries of the voices, for the translations (describe() shows them in the reader's language)
COUNTRIES = (N_("Argentina"), N_("Bangladesh"), N_("France"), N_("Germany"), N_("Great Britain"), N_("India"),
             N_("Indonesia"), N_("Iran"), N_("Jordan"), N_("Mexico"), N_("Pakistan"), N_("Russia"), N_("Spain"),
             N_("Turkey"), N_("United States"), N_("Brazil"), N_("Portugal"), N_("Italy"), N_("Netherlands"),
             N_("Belgium"), N_("Poland"), N_("Czech Republic"), N_("Slovakia"), N_("Hungary"), N_("Romania"),
             N_("Greece"), N_("Ukraine"), N_("Serbia"), N_("Slovenia"), N_("Sweden"), N_("Denmark"), N_("Norway"),
             N_("Finland"), N_("Latvia"), N_("Vietnam"), N_("China"), N_("Kazakhstan"), N_("Democratic Republic of the Congo"))

# the voice a language reads with until another is chosen: a man's voice where there is one, the clearest of each
# (ClArTTS: a Classical Arabic corpus, read from a book of Classical Arabic — the language of the hadith)
DEFAULT = {"Arabic": "ar_JO-clartts-medium", "Turkish": "tr_TR-dfki-medium", "English": "en_US-ryan-medium",
           "Urdu": "ur_PK-fasih-medium", "Bengali": "bn_BD-google-medium", "Indonesian": "id_ID-news_tts-medium",
           "Russian": "ru_RU-dmitri-medium", "French": "fr_FR-tom-medium", "Tamil": "ta_IN-google-medium",
           "Persian": "fa_IR-amir-medium", "German": "de_DE-thorsten-medium", "Spanish": "es_ES-davefx-medium"}

# a sentence each language is tried with in Preferences: the first hadith of al-Bukhari
SAMPLE = {
    "Arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى.",
    "Turkish": "Ameller ancak niyetlere göredir. Herkese ancak niyet ettiği şey vardır.",
    "English": "Actions are only by intentions, and every person shall have only what he intended.",
    "Urdu": "اعمال کا دارومدار نیتوں پر ہے، اور ہر شخص کو وہی ملے گا جس کی اس نے نیت کی۔",
    "Bengali": "সকল কাজ নিয়তের উপর নির্ভরশীল, আর প্রত্যেক ব্যক্তি তা-ই পাবে যার সে নিয়ত করেছে।",
    "Indonesian": "Sesungguhnya setiap amalan tergantung pada niatnya, dan setiap orang akan mendapatkan apa yang ia niatkan.",
    "Russian": "Поистине, дела оцениваются только по намерениям, и каждому человеку достанется лишь то, что он намеревался обрести.",
    "French": "Les actes ne valent que par leurs intentions, et chacun n'obtient que ce qu'il a eu l'intention de faire.",
    "Tamil": "செயல்கள் யாவும் எண்ணங்களைப் பொறுத்தே அமைகின்றன; ஒவ்வொருவருக்கும் அவர் எண்ணியதே கிடைக்கும்.",
    "Persian": "همانا کارها به نیت‌هاست و برای هر کس همان است که نیت کرده است.",
    "German": "Die Taten werden nur nach den Absichten beurteilt, und jedem Menschen steht nur das zu, was er beabsichtigt hat.",
    "Spanish": "Las acciones dependen de las intenciones, y cada persona obtendrá aquello que haya pretendido.",
    "Portuguese": "As ações valem apenas pelas intenções, e cada pessoa terá somente aquilo que pretendeu.",
    "Italian": "Le azioni valgono solo per le intenzioni, e a ciascuno spetta soltanto ciò che ha inteso.",
    "Dutch": "Daden worden alleen naar de bedoelingen beoordeeld, en ieder mens krijgt slechts wat hij bedoelde.",
    "Polish": "Czyny są oceniane tylko według intencji, a każdy człowiek otrzyma tylko to, co zamierzał.",
    "Czech": "Skutky se posuzují jen podle úmyslů a každý člověk dostane jen to, co zamýšlel.",
    "Slovak": "Skutky sa posudzujú len podľa úmyslov a každý človek dostane len to, čo zamýšľal.",
    "Hungarian": "A tettek csak a szándékok szerint ítéltetnek meg, és mindenki csak azt kapja, amit szándékozott.",
    "Romanian": "Faptele sunt judecate numai după intenții, iar fiecare om va primi doar ceea ce a intenționat.",
    "Greek": "Οι πράξεις κρίνονται μόνο από τις προθέσεις, και κάθε άνθρωπος θα λάβει μόνο ό,τι σκόπευε.",
    "Ukrainian": "Справді, діла оцінюються лише за намірами, і кожній людині дістанеться лише те, що вона мала на меті.",
    "Serbian": "Дела се цене само по намерама, и сваком човеку припада само оно што је намеравао.",
    "Slovenian": "Dejanja se presojajo le po namenih in vsak človek bo dobil le tisto, kar je nameraval.",
    "Swedish": "Handlingar bedöms endast efter avsikterna, och varje människa får bara det hon avsåg.",
    "Danish": "Handlinger bedømmes kun efter hensigterne, og ethvert menneske får kun det, det havde til hensigt.",
    "Norwegian": "Handlinger bedømmes bare etter hensiktene, og hvert menneske får bare det det hadde til hensikt.",
    "Finnish": "Teot arvioidaan vain aikomusten mukaan, ja jokainen saa vain sen, mitä hän aikoi.",
    "Latvian": "Darbi tiek vērtēti tikai pēc nodomiem, un katrs cilvēks saņems tikai to, ko viņš bija iecerējis.",
    "Vietnamese": "Mọi việc làm chỉ được đánh giá theo ý định, và mỗi người chỉ nhận được điều mà mình đã định.",
    "Hindi": "कर्मों का आधार केवल नीयतों पर है, और हर व्यक्ति को वही मिलेगा जिसकी उसने नीयत की।",
    "Chinese": "一切行为只凭举意，每个人只得到他所举意的。",
    "Kazakh": "Амалдар тек ниеттерге байланысты, әр адамға тек ниет еткен нәрсесі ғана тиеді.",
    "Swahili": "Hakika matendo ni kwa nia, na kila mtu atapata kile alichokinuia tu.",
}

USER_AGENT = "isnady (https://isnady.net)"
_lock = threading.Lock()
_fresh: dict | None = None          # voices.json of today, once fetched in this run
_loaded: dict = {}                  # key → PiperVoice, loaded once


class VoiceError(Exception):
    """What keeps a voice from being downloaded or read; the message is meant for the reader."""


# ------------------------------------------------------------ the engine
def piper():
    """The Piper module, or None when it is not installed (pip install piper-tts) or cannot load here."""
    try:
        import piper_tts as module                      # piper-tts 1.9 and later
    except ImportError:
        try:
            import warnings

            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)
                import piper as module                  # piper-tts 1.3 - 1.8
        except ImportError:
            return None
    except Exception:                                   # onnxruntime that does not load on this computer
        return None
    return module if hasattr(module, "PiperVoice") else None


def available() -> bool:
    return piper() is not None


# ------------------------------------------------------------ the catalog
def folder() -> Path:
    where = paths.data_dir() / "voices"
    where.mkdir(parents=True, exist_ok=True)
    return where


def _entry_from_json(key: str, v: dict):
    family = (v.get("language") or {}).get("family")
    lang = FAMILY.get(family)
    if not lang or v.get("quality") in ("x_low", "low"):
        return None
    model = next(((n, f) for n, f in (v.get("files") or {}).items() if n.endswith(".onnx")), None)
    config = next((f for n, f in (v.get("files") or {}).items() if n.endswith(".onnx.json")), None)
    if not model or not config:
        return None
    return (lang, (v.get("language") or {}).get("country_english", ""), v.get("quality", ""),
            int(v.get("num_speakers") or 1), model[0].rsplit("/", 1)[0], int(model[1].get("size_bytes") or 0),
            model[1].get("md5_digest", ""), config.get("md5_digest", ""))


def _saved() -> dict:
    """voices.json as last fetched (kept in the voices folder), or {}."""
    try:
        data = json.loads((folder() / "voices.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def catalog() -> dict:
    """Every voice of the languages here: the written catalog, with voices.json (fetched or saved) over it."""
    merged = dict(CATALOG)
    for key, v in (_fresh if _fresh is not None else _saved()).items():
        try:
            entry = _entry_from_json(key, v)
        except (TypeError, ValueError, AttributeError):
            entry = None
        if entry:
            merged[key] = entry
    return merged


def refresh(timeout: float = 15) -> bool:
    """Fetch voices.json once in this run (and keep it); False when there is no connection."""
    global _fresh
    if _fresh is not None:
        return True
    try:
        request = urllib.request.Request(VOICES_JSON, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
        data = json.loads(raw)
        if not isinstance(data, dict):
            return False
    except (OSError, ValueError):
        return False
    _fresh = data
    try:
        (folder() / "voices.json").write_bytes(raw)
    except OSError:
        pass
    return True


def voices_for(language: str) -> list[str]:
    """The voices of a language, its default first, then by name."""
    keys = sorted(k for k, e in catalog().items() if e[0] == language)
    first = DEFAULT.get(language)
    return ([first] if first in keys else []) + [k for k in keys if k != first]


def split(value: str) -> tuple[str, int]:
    """A setting "bn_BD-google-medium#3" → (voice, speaker)."""
    key, _, speaker = str(value or "").partition("#")
    return key, int(speaker) if speaker.isdigit() else 0


def describe(key: str) -> str:
    """Kareem · man · Jordan · 63 MB (· high quality, for the few that are)"""
    entry = catalog().get(key)
    if not entry:
        return key
    raw = key.split("-")[1]
    name = _NAMES.get(raw) or raw.replace("_", " ").title()
    from isnady.core.i18n import tr

    quality = " · " + tr("high quality") if entry[2] == "high" else ""
    who = {"F": tr("woman"), "M": tr("man"), "several": tr("{n} speakers", n=entry[3])}.get(gender(key), "")
    who = f" · {who}" if who else ""
    return f"{name}{who} · {tr(entry[1])} · {megabytes(entry[5])}{quality}"


_NAMES = {"clartts": "ClArTTS", "dfki": "DFKI", "news_tts": "News TTS", "mls": "MLS", "hfc_male": "HFC male",
          "hfc_female": "HFC female", "vctk": "VCTK", "l2arctic": "L2-ARCTIC", "libritts_r": "LibriTTS-R",
          "ljspeech": "LJSpeech", "upmc": "UPMC", "hifi_tts_92": "Hi-Fi TTS", "northern_english_male": "Northern English male",
          "southern_english_female": "Southern English female", "jenny_dioco": "Jenny", "ganji_adabi": "Ganji Adabi",
          "thorsten_emotional": "Thorsten (emotional)", "reza_ibrahim": "Reza Ibrahim", "aegis_female": "Aegis female"}


# whose voice it is, where that is known (Piper's voices.json does not say): F a woman, M a man; a voice recorded
# from several people is "several"; the others are told as unknown rather than guessed
GENDER = {
    "M": ("clartts", "kareem", "dfki", "fahrettin", "fettah", "fasih", "amir", "reza_ibrahim", "denis", "dmitri",
          "ruslan", "tom", "gilles", "alan", "northern_english_male", "bryce", "hfc_male", "joe", "john", "kusal",
          "norman", "ryan", "thorsten", "thorsten_emotional", "karlsson", "pavoque", "davefx", "carlfm", "ald",
          # 0.8.24: the voices of the interface languages
          "faber", "cadu", "jeff", "tugão", "riccardo", "rdh", "darkman", "mc_speech", "jirka", "imre", "mihai",
          "artur", "nst", "talesyntese", "harri", "aivars", "pratham", "rohan", "iseke", "lanfrica"),
    "F": ("aegis_female", "irina", "siwis", "alba", "cori", "jenny_dioco", "southern_english_female", "amy",
          "hfc_female", "kathleen", "kristin", "lessac", "ljspeech", "kerstin", "eva_k", "ramona", "daniela", "claude",
          "paola", "nathalie", "gosia", "lili", "anna", "berta", "lada", "lisa", "huayan", "priyamvada", "raya",
          "rapunzelina"),
}


def gender(key: str) -> str:
    """"F", "M", "several" (a voice of several speakers) or "" (not known)."""
    if speakers(key) > 1:
        return "several"
    name = key.split("-")[1] if key.count("-") >= 2 else ""
    return next((g for g, names in GENDER.items() if name in names), "")


_QUALITY = {"high": 0, "medium": 1, "low": 2, "x_low": 3}


def by_gender(language: str, want: str) -> str | None:
    """The AI voice of a language read by a woman (want "F") or a man ("M"), 0.8.25: the language's own voice when it
    is one, else one already downloaded, else the clearest of the catalog; None when Piper has none (Turkish has no
    woman's voice yet)."""
    keys = [k for k in voices_for(language) if gender(k) == want]
    if not keys:
        return None
    first = DEFAULT.get(language)
    if first in keys:
        return first
    return sorted(keys, key=lambda k: (not installed(k), _QUALITY.get(catalog()[k][2], 9), k))[0]


def speakers(key: str) -> int:
    entry = catalog().get(key)
    return entry[3] if entry else 1


def megabytes(size: int) -> str:
    return f"{max(1, round(size / 1_000_000))} MB"


# ------------------------------------------------------------ the files
def _files(key: str) -> tuple[Path, Path]:
    return folder() / f"{key}.onnx", folder() / f"{key}.onnx.json"


def installed(key: str) -> bool:
    model, config = _files(key)
    return model.is_file() and config.is_file() and model.stat().st_size > 1_000_000


def installed_voices() -> list[str]:
    return sorted(p.name[:-5] for p in folder().glob("*.onnx") if installed(p.name[:-5]))


def size_on_disk() -> int:
    return sum(p.stat().st_size for p in folder().glob("*.onnx*") if p.is_file())


def download_size(keys) -> int:
    cat = catalog()
    return sum(cat[k][5] for k in dict.fromkeys(keys) if k in cat and not installed(k))


def download(key: str, progress=None, cancelled=None) -> None:
    """Download a voice (model and settings) and check both against voices.json. progress(done, total) is called
    as it comes; cancelled() → True stops it. Raises VoiceError."""
    refresh()
    entry = catalog().get(key)
    if entry is None:
        raise VoiceError(f"{key}: not a voice of the voice repository")
    model, config = _files(key)
    base = REPOSITORY + entry[4] + "/" + key
    total = entry[5]
    done = 0
    for url, target, md5 in ((base + ".onnx.json?download=true", config, entry[7]),
                             (base + ".onnx?download=true", model, entry[6])):
        part = target.with_name(target.name + ".part")
        digest = hashlib.md5()
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=30) as response, part.open("wb") as out:
                while True:
                    if cancelled is not None and cancelled():
                        raise VoiceError("cancelled")
                    block = response.read(1 << 16)
                    if not block:
                        break
                    out.write(block)
                    digest.update(block)
                    if target is model:
                        done += len(block)
                        if progress is not None:
                            progress(done, total)
        except OSError as exc:
            part.unlink(missing_ok=True)
            raise VoiceError(str(getattr(exc, "reason", None) or exc)) from None
        except VoiceError:
            part.unlink(missing_ok=True)
            raise
        if md5 and digest.hexdigest() != md5:
            part.unlink(missing_ok=True)
            raise VoiceError(f"{target.name}: the file that came is not the published one (MD5)")
        part.replace(target)
    try:                                   # the voice's licence and where it was recorded, beside it
        request = urllib.request.Request(REPOSITORY + entry[4] + "/MODEL_CARD", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=15) as response:
            (folder() / f"{key}.MODEL_CARD.txt").write_bytes(response.read())
    except OSError:
        pass
    _loaded.pop(key, None)


def remove(key: str) -> None:
    _loaded.pop(key, None)
    for p in (*_files(key), folder() / f"{key}.MODEL_CARD.txt"):
        p.unlink(missing_ok=True)


def open_folder_path() -> str:
    return str(folder())


# ------------------------------------------------------------ reading
def load(key: str):
    """The PiperVoice of an installed voice, loaded once (a second or two the first time)."""
    module = piper()
    if module is None:
        raise VoiceError("Piper is not installed")
    with _lock:
        voice = _loaded.get(key)
        if voice is None:
            model, config = _files(key)
            if not installed(key):
                raise VoiceError(f"{key}: not downloaded")
            voice = module.PiperVoice.load(str(model), config_path=str(config))
            _calm(voice, model)
            _loaded[key] = voice
        return voice


def _calm(voice, model) -> None:
    """The voice's onnxruntime session made again so that it leaves the window room (2026-12-15: "kasılmalar çok,
    okurken başka sayfaya geçtim takıldı"): Piper's own session takes every core and keeps its threads spinning while
    they wait, so a page drawn while a sentence is made stalls. Here it reads with half the cores (four at most) and
    its threads sleep while they wait. Piper's own session stays when this cannot be done."""
    try:
        import os

        import onnxruntime

        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = max(1, min(4, (os.cpu_count() or 2) // 2))
        options.inter_op_num_threads = 1
        options.execution_mode = onnxruntime.ExecutionMode.ORT_SEQUENTIAL
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        options.add_session_config_entry("session.inter_op.allow_spinning", "0")
        providers = voice.session.get_providers()
        voice.session = onnxruntime.InferenceSession(str(model), sess_options=options, providers=providers)
    except Exception:
        pass


# what a reader says for the signs of blessing, in each language (a voice reads ﷺ as nothing, or as a letter)
_BLESSINGS = {
    "Arabic": (("ﷺ", "صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ"), ("ﷻ", "جَلَّ جَلَالُهُ"), ("ﷵ", "صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ")),
    "Turkish": (("ﷺ", "sallallahu aleyhi ve sellem"), ("(s.a.v.)", "sallallahu aleyhi ve sellem"),
                ("(s.a.s.)", "sallallahu aleyhi ve sellem"), ("(r.a.)", "radıyallahu anh"),
                ("(r.anha)", "radıyallahu anha"), ("(r.anhüma)", "radıyallahu anhüma"), ("(a.s.)", "aleyhisselam"),
                ("(c.c.)", "celle celalühu"), ("Hz.", "Hazreti")),
    "English": (("ﷺ", "peace be upon him"), ("(ﷺ)", "peace be upon him"), ("(saw)", "peace be upon him"),
                ("(SAW)", "peace be upon him"), ("(pbuh)", "peace be upon him"), ("(PBUH)", "peace be upon him"),
                ("(ra)", ""), ("(RA)", ""), ("(as)", "peace be upon him")),
}
_TIDY = re.compile(r"[ـۖ-ۭ‌-‏]|\[\d+\]|<[^>]+>")

# abbreviations a reader says in full (Preferences → Read aloud → "Say abbreviations in full", on by default): the
# "b." of a name is "bin", not the letter b (2026-12-14: "yapay zeka (b.)'yi görünce 'be' diye okuyor")
_START = r"(?<![\w.])"
ABBREVIATIONS = {
    "Turkish": ((_START + r"b\.\s*", "bin "), (_START + r"(?:bt|bnt|bnti|bint)\.\s*", "binti "),
                (_START + r"r\.\s*a\.", "radıyallahu anh"), (_START + r"r\.\s*anh[aâ]\.?", "radıyallahu anha"),
                (_START + r"s\.\s*a\.\s*[vs]\.", "sallallahu aleyhi ve sellem"), (_START + r"a\.\s*s\.", "aleyhisselam"),
                (_START + r"c\.\s*c\.", "celle celalühu"), (_START + r"k\.\s*s\.", "kuddise sirruh"),
                (_START + r"rh\.", "rahimehullah"), (_START + r"Hz\.", "Hazreti"), (_START + r"vb\.", "ve benzeri"),
                (_START + r"vs\.", "vesaire"), (_START + r"bkz\.", "bakınız"), (_START + r"ö\.\s*(?=\d)", "vefatı "),
                (_START + r"h\.\s*(?=\d)", "hicrî "), (_START + r"m\.\s*(?=\d)", "milâdî ")),
    "English": ((_START + r"b\.\s*", "ibn "), (_START + r"(?:bt|bint)\.\s*", "bint "),
                (_START + r"r\.\s*a\.", "may Allah be pleased with him"), (_START + r"d\.\s*(?=\d)", "died "),
                (_START + r"[Hh]\.\s*(?=\d)", "Hijri ")),
    "Indonesian": ((_START + r"b\.\s*", "bin "), (_START + r"(?:bt|bint)\.\s*", "binti "),
                   (_START + r"r\.\s*a\.", "radhiyallahu 'anhu"), (_START + r"saw\.?(?!\w)", "shallallahu 'alaihi wa sallam")),
    "French": ((_START + r"b\.\s*", "ibn "), (_START + r"(?:bt|bint)\.\s*", "bint ")),
}


def words(setting: str) -> list[tuple[str, str]]:
    """The reader's own list (voice.words): one "abbreviation = how it is read" a line."""
    out = []
    for line in str(setting or "").splitlines():
        short, eq, full = line.partition("=")
        if eq and short.strip():
            out.append((short.strip(), full.strip()))
    return out


def prepare(language: str, text: str, expand: bool = True, own: list | None = None) -> str:
    """The text as a voice should read it: the signs of blessing said in words, the abbreviations in full (expand),
    the reader's own words (own), the tatweel, Quranic pause marks, footnote numbers and tags left out."""
    for sign, said in _BLESSINGS.get(language, (("ﷺ", ""),)):
        text = text.replace(sign, f" {said} " if said else " ")
    if expand and language != "Arabic":
        for pattern, full in ABBREVIATIONS.get(language, ()):
            text = re.sub(pattern, full, text)
    for short, full in own or ():
        if language != "Arabic":
            text = re.sub(r"(?<![\w])" + re.escape(short) + r"(?![\w])", full, text)
    text = _TIDY.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


# how lively a voice reads (Piper's noise scales): the voice's own setting is "natural"
EXPRESSIONS = {"very_calm": (0.25, 0.3), "calm": (0.45, 0.55), "natural": (None, None), "lively": (0.85, 1.0),
               "very_lively": (1.05, 1.2)}


def _shape(pcm: bytes, pitch: float, volume: float) -> bytes:
    """Raise or lower the voice by `pitch` semitones (resampled: the speed was made up for when it was synthesized)
    and set its loudness."""
    if not pitch and abs(volume - 1.0) < 1e-3:
        return pcm
    import numpy as np

    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
    if pitch:
        factor = 2 ** (pitch / 12)
        n = max(1, int(len(a) / factor))
        a = np.interp(np.arange(n) * factor, np.arange(len(a)), a)
    if abs(volume - 1.0) >= 1e-3:
        a = a * volume
    return np.clip(a, -32768, 32767).astype(np.int16).tobytes()


def synthesize(key: str, text: str, speaker: int = 0, rate: float = 1.0, cancelled=None, expression: str = "natural",
               pitch: float = 0.0, volume: float = 1.0, sentence_pause: float = 0.0):
    """Read a text with a voice: yields (sample rate, 16-bit mono PCM bytes), one sentence after another, so the
    first is heard while the next is being made. rate > 1 reads faster; expression how lively (EXPRESSIONS); pitch in
    semitones (- deeper, + higher); volume 0.5 - 1.5; sentence_pause seconds of silence after each sentence."""
    module = piper()
    voice = load(key)
    pitch = max(-6.0, min(6.0, float(pitch or 0)))
    length = (1.0 / max(0.5, min(2.0, rate))) * (2 ** (pitch / 12))
    noise, noise_w = EXPRESSIONS.get(expression, (None, None))
    options = {"length_scale": length, "speaker_id": speaker if speakers(key) > 1 else None}
    if noise is not None:
        options.update(noise_scale=noise, noise_w_scale=noise_w)
    try:
        syn = module.SynthesisConfig(**options)
    except TypeError:                               # an older Piper without the noise scales
        options.pop("noise_scale", None)
        options.pop("noise_w_scale", None)
        syn = module.SynthesisConfig(**options)
    for chunk in voice.synthesize(text, syn_config=syn):
        if cancelled is not None and cancelled():
            return
        pcm = _shape(chunk.audio_int16_bytes, pitch, max(0.3, min(2.0, float(volume or 1))))
        if sentence_pause > 0:
            pcm += bytes(2 * int(chunk.sample_rate * min(3.0, sentence_pause)))
        yield chunk.sample_rate, pcm


def warm(key: str) -> None:
    """Load a voice ahead (the first reading of a run is quicker)."""
    try:
        load(key)
    except Exception:
        pass


def remove_all() -> None:
    _loaded.clear()
    shutil.rmtree(folder(), ignore_errors=True)
