# Changelog

Every release of isnady carries one version number on GitHub, PyPI and npm. The text of each GitHub Release
is taken from its section here.

## [0.8.61] — 2027-01-02

- **The Prophet's words in the reader's own language alone (Bayram, 2027-01-02: "turkce meal ve arayuz kullanmama
  ragmen turkce aradim ve ingilizce (baska dilde olabilir) cikti ki Turkcesi var zaten icinde").** When the hadith has
  a translation in the interface language, his words are taken from it alone; a Turkish text that gives none shows
  the hadith as before, no English words beside it (al-Bukhari 46). The English only when there is no text in the
  reader's language, the others only when there is neither. And "The Prophet (ﷺ) said" at the head of a sentence
  is his: the English name was matched in lower case only, so most of al-Bukhari in English gave no words (al-Bukhari
  8, 9, 10, 13, 15, 16 …). In a sample of 30,000 hadith: 5,462 for a Turkish reader, 5,163 for an English reader, 3,890
  for an Arabic reader, the same words as isnady-rs and isnady-mobile letter for letter.
- **First on every page: his words in a sahih hadith, then his words, then a sahih hadith, then the rest (Bayram,
  2027-01-02: "anasayfada ve aramada oncelik olarak peygamberin soyledikleri ve sahih hadis, sonra peygamber sav
  soyledikleri yoksa sahih hadis").** Sahih as the verdict at the head of the card says it, alone (al-Bukhari's and
  Muslim's by their compilers' condition); each group in the order found.
- **Share under his words (Bayram, 2027-01-02: "aramada Peygamber sav'in soylediklerinin asagisinda paylas butonu
  olacak sirin bir sekilde, direk oradan o sozu paylasacak … icine girmesine gerek kalmadan").** A gilt "⤴ Share" at
  the foot of the words opens the share window on them, from the list.
- **The screenshots again (Bayram, 2027-01-02: "simdi tum readme leri, isnady.net ve kotan.tech deki ekran
  goruntulerini ve detaylari (gerekiyorsa) degistirir misin?").** The README's 41 window screenshots taken again with
  0.8.60 (tools/make_screenshots.py; the search waits for its result before the grab), share.png with the Prophet's
  words; the README names the Prophet's words first in Search and in Share, and the phone app free and on Google Play
  (it said closed testing). isnady.net 0.0.85: the 141 phone screens from isnady-mobile 0.4.47, the 22 desktop screens
  from 0.8.60 and the share cards 1, 2, 3, 5 and 6 with the Prophet's words of Sahih al-Bukhari 1; a first line under
  Share, the Prophet's words on their own, in the 19 languages. kotan.tech gets the same screens.
- isnady.net 0.0.86: DESKTOP_VERSION 0.8.61. Released together with isnady-rs 0.8.61 and isnady-mobile 0.4.48.

## [0.8.60] — 2027-01-02

- **Share: the Prophet's words by default (Bayram, 2027-01-02: "Paylaş da (hem desktop hem mobil) de bu kısımları test
  et. Hata çıkmasın. Çünkü paylaştı bu yoktu. Bunu paylaşsın default olarak").** A hadith whose text gives his words
  opens the Share dialog on them: "The Prophet's words" first under Length, the picture with the star, "The Prophet ﷺ
  said" in gold and his words in larger type between quotation marks, the source and its grade; the text copied the
  same. Whole, Without the chain and A part I mark as before. The cards of the reader of a book share his words too.
  Tried in every size (square, portrait, story, wide, link, pin), in Turkish, English and Arabic, light and dark.
- **The Prophet's words in Arabic, al-Bukhari 1 too:** the Arabic text's only quotation mark opened and never closed
  gives his words to its end ("يَقُولُ : " إِنَّمَا الْأَعْمَالُ …"); a book that closes them with "}" (Bulugh al-Maram)
  ends them there. Not words to one person there ("يا عائشة …", but "يا أيها الناس" stays) nor an answer "لا ." that
  needs its question. The same rules as isnady-rs and the phone, letter for letter.
- isnady.net 0.0.84: DESKTOP_VERSION 0.8.60.
- **The Prophet's words first in the results, as on the phone (Bayram, 2027-01-02: "peki desktop icinde aynisini
  yapabilir miyiz? Bu hadis gosterme seklini" … "cok guzel gosterelim").** A hadith whose text gives his words shows
  them alone at the head of its card, under a gilt rosette and "The Prophet ﷺ said", in a larger reading type on a
  gilt-washed leaf with a gold rule on the side the words start; a click on them, or "The whole hadith: its Arabic and
  its translation", opens the card as it was, with its chain, grades, Arabic and translations. The results with his
  words come first on every page of a search; a search by meaning keeps its order of closeness, and the reader of a
  book reads the whole of each hadith.
- **core/said.py: the words as the text gives them, not a letter changed,** the rules of isnady-mobile 0.4.46: his
  name, a verb of saying and the words in quotation marks or after the colon; for an Arabic reader from the Arabic
  itself, between its quotation marks, harakat and all. Nothing when he is spoken to or asked, when a Companion speaks,
  when the words bless him; nothing for a greeting or a salam, an answer that needs its question, a question, words
  to one person there, a few words, or words the translator cut short ("the rest of the hadith is the same"). Read
  from the translation in the reader's own language first, then the English; the others only when the hadith has
  neither.
- **Words the phone did not read yet:** "I heard Allah's Messenger saying", "dire", "decir", "sagen"; the Turkish
  genitive of his name ("Allah Resulü'nün … söylediğini duydum"), which names the speaker; a quotation mark opened and
  never closed, al-Bukhari 1 in Turkish and in English. In a sample of 30,000 hadith with translations: words for 6,141
  for a Turkish reader, 3,890 for an Arabic reader (with the Arabic rules above); the same words in isnady-rs, letter for letter.

- **isnady.net 0.0.83: all the data on the download page ("Butun datayi burada sunabilir miyiz? Github (kotan-tech)
  ve HuggingFace deki linkleri").** The ready database, the book packs and the whole isnady-data repository with its
  raw sources, each from Kotan Tech's GitHub, Hugging Face and isnady.net, as small cards side by side; every address,
  date and size read from the latest database.json and packs.json, so the page follows each publication by itself (the
  old button named a fixed Release). A zip in parts lists its parts, with the whole zip on isnady.net. 19 languages.
- **tools/publish_database.py reads the years of death again on the copy** (core.rijal.fix_death_years, rule 6):
  the ready database, its packs and the phones get the four years corrected in the audit (74, 74, 179, 191) even
  when the isnady of the publishing computer is older than the code of the folder.
- **Kotan Tech's new logo (Bayram, 2027-01-02: "Kotan.tech ikonunun tümünde güncelle, desktopda da").** The icon
  beside Kotan Tech in About (assets/icons/kotan-tech.png and @2x) and on isnady.net is the new one, the logo of
  isnady.net's family row.
- **isnady.net 0.0.82: a support band on the home page ("Websitesine de ... support u koy").** A warm card with a
  heart, the words of the app's support page, the three amounts in Arabic and a button to isnady on Google Play, where
  the support is made (Google Play Billing cannot be used from a web page); the App Store to come. 19 languages. The
  line "isnady is free for everyone …" under the store buttons leads to it.
- **The audit of every book, narrator and page (Bayram, 2027-01-02: "Nerede ne var, ne hata var tek tek dolas, kitaplar
  orjinalleri ile ayni mi yanlis bir eslesme var mi yok mu kontrol et. Bir hata varsa duzelt").** What was checked,
  on the full database (448 books, 778,815 hadith, 3.8 million links of the chains): every translation against the
  Arabic beside it (the Companions named in both, the lengths of the texts with the hadith before and after them);
  the count and the numbers of every book against its catalog and the well-known counts; every chain's teacher and
  student by their years and generations; every book's work in openislamicrepo by its title and its author's death;
  every page of the window, of isnady-rs, of the phone and of isnady.net. No translation stands beside the wrong
  hadith and the six books, the Muwatta, the Musnad and al-Darimi keep their usual numbers. What was wrong:
- **Chapters named by the marks of OpenITI's text.** al-Tusi's Fihrist, al-Kashshi, Siyar A'lam al-Nubala', al-Isaba,
  Usd al-Ghaba and the Musannaf of Ibn Abi Shayba had chapters called "PARATEXT|", "EDITOR|" or "### || CHECK …":
  core.works.clean_title takes the marks away (a heading that was only a mark is the book's introduction, مقدمة), in
  the books' chapters and in the chapter names of the search. The empty introductions of the rijal works (al-Najashi,
  al-Tusi's Rijal) are no longer listed as chapters with nothing in them.
- **Texts that are no text.** A few translations of the Shia books are only their number ("H15", "H9", "1.") and a few
  Arabic texts a dash, a letter or a chapter's mark ("-", "s", "[chapter=…]"): core.search.stray_text leaves them out
  of the hadith. An Arabic text kept under a translation's name (Thawab al-A'mal 703) is shown as the Arabic when the
  hadith has no other.
- **Four years of death a century off.** Ibn Hajar's rule for the century he leaves out gave 'Asim b. Damra and Safwan
  b. Muhriz 174 (they died in 74, students of 'Ali and Ibn 'Umar), Hiql b. Ziyad 279 (179, al-Awza'i's scribe) and
  'Abd al-Rahman b. al-Qasim 291 (191, Malik's companion): their teachers and students died a century from those years.
  core.rijal.KNOWN_YEARS gives their years; an existing database is corrected once at start (death rule 6).
- **Three dates and a title of the catalog.** Sa'id b. Mansur died in 227 (not 220), Yahya b. Sallam in 200 (not 240),
  al-Sahmi, the author of Tarikh Jurjan, in 427 (not 345); al-Daraqutni's book is al-Ru'ya, الرؤية, on seeing God, not
  al-Ru'ya, الرؤيا, the dreams (tools/build_data_repo.py and the catalog shipped with isnady).
- Found and left as their sources have them, in the handoff: Mishkat al-Masabih is 4,428 of its 6,285 hadith (its
  source is partial); the Musannaf of Ibn Abi Shayba jumps from 16347 to 16438 in its numbers; about 0.6% of the
  links of the chains pair a teacher and a student whose years or generations cannot meet — mostly a narrator of the
  same name taken for another, or a name the chain leaves out — to be weighed one by one.
- isnady.net 0.0.81: the same clean chapter names and the same texts left out on the hadith pages. Pushed with the
  same corrections in isnady-rs and isnady-mobile, without a new version.

## [0.8.59] — 2027-01-01

- **Ready counts: the window no longer counts while the reader waits (Bayram, 2027-01-01, after the measurement of
  0.8.58 — the window 4.8 s, Books 5.6 s, Chains 2.4 s at their first opening: "islenmis bilgiye yogunlasalim: hem
  telefonda hem de Desktopda. Hicbirseyi hesaplamasin gerekmiyorsa").**
  - The kept counts (cache/) are no longer deleted on a new version. Each is kept with the database's stamp and
    counted again only when the database changes; its name carries how it is counted (grade-counts-4, books-3), so a
    change to a count changes its name. Half of the first start after 0.8.58's update went on counting again what
    0.8.57 had kept.
  - core/ready.py names what the pages count over the whole database: the grades, each hadith's grade codes, the
    books and works, the verses the translations mark, each book's chain figures, the narrators identified book by
    book, the narrators' overview, the family edges, the Sira's events, the written sources, the narrator pairs of
    the isnad trees and every prophet's hadith. When any is missing (a new database, an import, an update of the
    data) the window counts them in a process of its own right after it opens (stats_jobs task "ready", about 40 s on
    a full database); the pages drawn ahead wait for it instead of counting in the window, the start page draws its
    grades when they are ready, and a search's cards show their verses once counted, never waiting for them.
  - The pack of ready counts: tools/build_packs.py puts these counts of the ready database into pack-counts.zip (a
    table "desktop", about 4 MB); a desktop whose database holds what the ready one holds (the same stamp) takes them
    into cache/ and counts nothing (core.packs.ready_counts). It comes with the next publication of isnady-data; a
    database of other books counts its own, as before. A kept file is read by its stamp alone, not by the path of
    the database it was counted on.
  - Measured on a full database (4.8 GB, 448 books): with the counts kept, the window 1.3 s, Books 0.6 s, Chains
    0.1 s, Narrators 0.3 s, the Genealogies 0.1 s, a search 0.02 s.
- isnady.net 0.0.80: DESKTOP_VERSION 0.8.59. Released with isnady-rs 0.8.59 and isnady-mobile 0.4.43.

## [0.8.58] — 2027-01-01

- **Every book with its work in openislamicrepo (Bayram, 2026-12-27: "tum kitaplari/datalari OIR ID ile beraber
  (hatta linki ile beraber) ver").** assets/oir.json gives each of isnady's books its permanent OIR ID (oir-000023)
  and page (https://openislamicrepo.com/oir-000023): 427 of the 473 books and works, matched on the Arabic title and
  the author's year of death against OIR's catalog 0.0.7, the uncertain ones checked by hand; the rest are not in
  OIR yet. `iy book` shows each book's ID, `iy book KEY` its ID and link, `iy book --json` both; the new `iy oir`
  lists every book with its ID, link and record on GitHub (`--missing`: the books OIR does not have yet, `--json`).
  In the window, a book's right-click menu opens its OIR page or copies its ID and link. isnady.net 0.0.79 shows it
  on each book's page. The IDs of single hadith and of narrators wait until OIR defines their form.
- **The narrator's name card: a long lineage no longer squeezed (in the TODO since 0.8.56).** The readings and the
  Arabic now share the width equally and each wraps, every part (بن إسماعيل, Ibn Isma'il) kept whole on its line;
  the Arabic name at the top wraps on its own side too.
- isnady.net 0.0.79: the site's clock in Istanbul's time, so the year at the foot of the page turns at midnight
  there (it turned at 03:00, the server keeping UTC); DESKTOP_VERSION 0.8.58.

## [0.8.57] — 2026-12-27

- **isnady-rs: the libraries GitHub warned about brought up to date (Bayram, 2026-12-27: Dependabot, "bu nedir?
  isnady-rs icin" ... "duzelt").** The release of the Python isnady with it: no change in the Python window, whose
  libraries GitHub raised no warning for. isnady.net 0.0.75 carries the desktop version 0.8.57.

## [0.8.56] — 2026-12-26

- **The Roads open at once (Bayram, 2026-12-26: "acil olanlari halledelim ve yollar gibi sikintilari da bitirelim").**
  Counting a hadith's roads read every chain of every narration of it, link by link, and the Arabic text of each for
  al-Kattani's list: hundreds of small reads over a database of gigabytes, 0.5–4 s for a hadith not yet in the disk
  cache (10.7 s for the hadith of intentions). Now they are made once, in the background after the window opens
  (the "catchup" job, about 45 s, "Preparing the roads…"), and kept in the database: each hadith's counted chains,
  its first chain and the first of al-Kattani's entries its Arabic text has. The Roads card, the common link, the
  isnad tree and the strength of the roads read them in one small read each (223 hadith, with their narrations: 13.1 s
  → 0.7 s). They are made again when the chains, the texts or the identification of the narrators change; until then
  everything is read as before. The results are the same either way, checked hadith by hadith, and the tables are
  byte for byte those of isnady-rs and of the phone (isnady-mobile 0.4.38): one database, either program.
- isnady.net 0.0.71 carries the desktop version 0.8.56.

## [0.8.55] — 2026-12-25

- **isnady-rs: Learn could not open a term (Bayram, 2026-12-25: "isnady rs de Lean de soldaki konulardan hicbirini
  secemiyorum").** The release of the Python isnady with it: no change in the Python window. isnady.net 0.0.68 carries
  the desktop version 0.8.55.
- **Actions: a busy or broken Mac no longer turns a release red (Bayram, 2026-12-25: "macos islemcileri gectigimiz
  (mesgul olduklarinda) lutfen actions altinda kirmizi durmasin, sonra kafam karisiyor").** The Mac application is built after the
  release and added to it: nothing waits for it, and each of its steps may fail with a warning instead of an error.
  The repository variable SKIP_MACOS=1 leaves the Mac out altogether.

## [0.8.54] — 2026-12-25

- **Performance, measured and fixed (Bayram, 2026-12-25: "performansini artirabilir misin? Hem desktop hem de mobile …
  su performansi max seviyeye getir, yavaslik gitsin").** Results are the same as before, checked search by search and
  figure by figure.
- **Search.** The words that need only the search index are asked of it at once, one MATCH "(a) AND (b)" the index
  answers from its own lists, instead of one list per word joined text by text: a common first word made the search
  read hundreds of thousands of texts (إنما الأعمال بالنيات: 24.6 s cold, 0.45 GB read → 0.9 s). When every word is
  of that kind the index's answer is the exact one, so the texts are not read to check it. texts_hadith_of, a small
  index of every text's hadith and edition (made once by ensure_index, a few seconds), places the texts found in their
  books without reading the texts (صلاة: 0.37 GB → 18 MB). A set of 48 searches: 105 s → 30 s, the same hadith found
  in the same order.
- **The Roads pane.** The weighing's sensitivity counted the whole tree again for every narrator, twice (a road of 270
  knots 145,000 times): now only the knots above the one changed, in the same order, the same figures to the digit
  (strength._reach_with). The books' priors are kept on disk too (cache.kept): a new start does not read every link of
  a book again (12 hadith: 3.4 s → 0.2 s).
- isnady.net 0.0.67: DESKTOP_VERSION 0.8.54. Released together with isnady-rs 0.8.54 and isnady-mobile 0.4.37.

## [0.8.53] — 2026-12-24

- **The Roads pane is fast (Bayram, 2026-12-24: "bu isnady hala yavas ozellikle yollar da").** Nearly all of its time
  went to the books' priors of the weighing (strength.prior reads every link of a book, 30–70 ms for Bukhari, and a
  hadith's roads run through a dozen books). They are kept in memory now while the database is unchanged
  (strength.prior_kept, cache.memo): a hadith's weighing in 2–6 ms instead of 0.2–0.7 s, the figures to the digit.
- **The search index comes ready with the packs.** tools/build_packs.py puts each book's and each translation's
  normalised texts in its pack (table `_norm`, with the normaliser's version in `_pack`); packs._apply takes them into
  the index as they are (search.adopt_norm: text_norm, the full-text index and the word list), so after Get updates
  the texts are not normalised again. A pack of another normaliser, or an older app, leaves `_norm` alone. The packs
  carry it from the next database publish on.
- **isnady.net's mirror refreshed with the database (isnady.net 0.0.66):** web/deploy/mirror_data.sh (from
  tools/mirror_isnady_net.sh) runs at the start of update_db.sh, so a weekly update_db.sh keeps the mirror on
  isnady.net current. DESKTOP_VERSION 0.8.53. Released together with isnady-rs 0.8.53 and isnady-mobile 0.4.36.

## [0.8.52] — 2026-12-24

- **Learn in all fifteen of its languages, with interactive plates on isnady.net, in isnady-rs and on the phone
  (Bayram, 2026-12-24: "çok çok çok güzel bir Öğren/Learn yapmanı istiyorum, hatta web'e de isnady'nin her Learn/Öğren
  yerinde çok güzel grafiklerle desteklenmiş çalışmalar olsun").** The 9 articles — their sections, the diagrams, the
  captions of the figures, the timeline and the labels — were in Turkish, English and Arabic; they are now in German,
  French, Spanish, Portuguese, Russian, Indonesian, Malay, Urdu, Bengali, Persian, Azerbaijani Turkish and Uzbek too
  (assets/learn/articles.json), the words of the hadith scholars kept as the books give them.
- The figures of Learn (tools/build_learn_figures.py) and the 81 pictures of Basitçe (tools/learn_simple.py) are drawn
  in the fifteen languages: their words in tools/learn_i18n.json; Persian and Urdu laid out from the right as Arabic,
  Bengali in Noto Sans Bengali; the books named in Arabic in Persian and Urdu. 2,880 SVG files, light and dark.
- The desktop's Learn reads Persian and Urdu articles from the right with the Arabic script (learn_page, learn_diagram).
- **tools/learnviz/** (new): the interactive plates of Learn, one file for isnady.net, isnady-rs and the phone —
  where the chain breaks (muttasil, mu'allaq, mursal, munqati', mu'dal, mudallas, by the Nukhba's rules), how many
  carry it (gharib, 'aziz, mashhur, mutawatir at the narrowest place), the five conditions of sahih with li-dhatihi and
  li-ghayrihi, whose words (marfu', mawquf, maqtu'), a road link by link and two roads together (isnady's own model),
  the eight ways of receiving in Ibn al-Salah's order, and the timeline of writing and compiling. Each article carries
  its plates at the sections they explain, each of 54 terms the plate set to show it. tools/build_learn_viz.py writes
  them with their words in the fifteen languages (viz/<lang>.json) to the three windows, and isnady.net's pages.
- **isnady.net 0.0.65: Learn, whole.** /learn is a hub — a few known roads drawn as they grow (Malik–Nafi'–Ibn 'Umar,
  Ma'mar–Hammam–Abu Hurayra …), the reading path of the nine articles in three stages, the plates to try and the
  glossary of the 81 terms with its search and categories; /learn/<article> each article with its contents beside it,
  its plates, figures and diagrams; /learn/term/<id> each term with its picture and plate. Fifteen languages, written
  on the server (app/learn.php, app/learn/<lang>.json), no database; /learn/isnady-id stays. "Learn" in the menu in
  eleven more languages. DESKTOP_VERSION 0.8.52. Released together with isnady-rs 0.8.52 and isnady-mobile 0.4.35.

## [0.8.51] — 2026-12-24

- **Learn → Basitçe in every language of the interface (Bayram, 2026-12-24: "diğer tüm dillerde de yapalım. detaylı
  çalış").** The plain words of the 81 terms and the 9 articles, written in 0.8.50 in Turkish, English and Arabic, now in
  German, French, Spanish, Portuguese, Russian, Indonesian, Malay, Urdu, Bengali, Persian, Azerbaijani Turkish and
  Uzbek too: each written for a reader who knows nothing of the sciences of hadith, in everyday words, with the term's
  own name as the glossary already gives it in that language (`simple` in assets/learn/terms.json and articles.json).
  The pictures still speak Turkish, English and Arabic; the other languages take the English ones for now.
- Learn's headings in Arabic, Urdu, Persian and Bengali without the spaced letters: Bengali's conjuncts fell apart into
  single letters, Arabic script's joins were stretched.
- isnady.net 0.0.61–0.0.64, between the releases: the hadith and narrator pages read what never changes from site.db,
  prepared once (`pair_n`, `book_prior`, `person_books`), 5 to 50 times faster; all the crawlers together at most 40
  pages a minute and one address 90, past that 429 (app/guard.php), every request in isnady-db/requests.log; the
  reader's own address behind Cloudflare from CF-Connecting-IP, taken only from Cloudflare's ranges; DESKTOP_VERSION
  0.8.51. Released together with isnady-rs 0.8.51 and isnady-mobile 0.4.34.

## [0.8.50] — 2026-12-23

- **Learn → Basitçe (In simple words): every term and every article in plain words, with a picture (Bayram,
  2026-12-23: "Normal hadis ilmini hiç bilmeyene daha basit anlatma yolu!! … basitleştirilmiş anlatım diye vermemiz
  lazım her başlığa", "çok hoş grafiklerle (isnady.net'teki learn'deki gibi) süsle").** A box above "In short" on each
  of the 81 terms: two to four sentences in everyday words with a small example ("Ahmed heard it from Mehmed, Mehmed from
  Ali…", "as we know Istanbul exists without having been there"), and a picture drawn for it in the palette and type of
  the other learn figures — the four grades on a scale, a chain with the dropped link circled, the roads counted level by
  level, the twelve ranks of Ibn Hajar with the narrator's own, a teacher and a student for each way of receiving a
  hadith, al-A'mash's full name piece by piece. Each of the 9 articles opens with a Basitçe paragraph.
  - The texts in Turkish, English and Arabic (`simple` in assets/learn/terms.json and articles.json); the other
    languages show the English until their translations come.
  - The pictures: tools/learn_simple.py, written by tools/build_learn_figures.py (and `--mobile`) into
    assets/learn/figures/<theme>/<lang>/simple/<term>.svg, light and dark, in Arabic laid out from the right; isnady.net,
    which has no glossary, does not take them.
  - Learn's headings in Turkish and Azerbaijani with the dotted capital: BASİTÇE, not BASITÇE.
- isnady.net 0.0.60: DESKTOP_VERSION 0.8.50. Released together with isnady-rs 0.8.50 and isnady-mobile 0.4.33.

## [0.8.49] — 2026-12-23

- **The window no longer stops while the database is read (Bayram, 2026-12-23: "hâlâ fena kasılıyor" — at the start,
  opening a book, searching, showing an isnad tree).** Measured on a cold disk with the 448 books: the isnad tree held
  the window 12.6 s, a search 4.8 s, a chapter's cards up to 1.4 s at a time, the Books list 2.2 s.
  - **The isnad tree in 0.25 s.** Each link's "met in n chains" searched the 3.8 million links once per link; every
    pair of narrators is now counted once in one ordered read (`isnad.pair_counts`, 67,000 pairs, ~3 s once after an
    update, in a process of its own beside the window) and kept in cache/chain-pairs-1.json. Where the chains of its
    narrations meet, the number of its roads and the strength of its roads are weighed on a reader thread beside the
    window ("Weighing its roads…") and set in when ready, on the isnad page and in a card's Roads pane.
  - **A search never holds the window**: it runs on the reader with a connection of its own ("Searching…" in the
    summary); a search typed again before the answer drops the old one. The cards of a search and of a chapter are
    read ahead on the reader (plain SQL sums, without Python's lock) while the first ones are drawn; old cards are
    hidden and deleted when the window is free (0.2–0.3 s less on every new search).
  - **Books**: a chapter shows 20 hadith and "Show 20 more", as the phone does (60 cards laid out held the window
    1.7 s when the page was shown), drawn four at a time (twelve held it ~1.3 s); the books of a shelf 24 at once and
    the rest a dozen at a time; the Narrators list a dozen rows at a time while the window warms up (forty held it
    ~1 s); the narrators' aliases (0.8 s at each start) are kept in the cache.
  - **The grades card of the start page is back**: since 0.8.47 a name of the card shadowed `num` and the card was
    left out without a word (gui/grade_band.py).
- isnady.net 0.0.59: DESKTOP_VERSION 0.8.49. Released together with isnady-rs 0.8.49 and isnady-mobile 0.4.32.

## [0.8.48] — 2026-12-23

- **The Books page as the phone has it (Bayram, 2026-12-23: "Mobilde ne güzel translationları koymuşsun altına,
  Buhârî, Müslim … diye sıralamışsın. Desktopta çok kötü yapmışsın! Kur'an'ı hadislerin arasına koymuşsun").** The
  shelf of the hadith collections holds the hadith collections alone, Sahih al-Bukhari first: the Qur'an, the sira
  and the tabaqat no longer stand above them. The Qur'an is on a shelf of its own, the first of the list; the written
  sources, the rijal, the sira of Ibn Hisham and the tabaqat together on the shelf "Rijal & Sira" (19), as on the
  phone, each under its own heading. Under every book its translations, the reader's language first: "Translations:
  TR EN BN FR ID RU +2" (the languages named in full on hovering). `books.languages_of`; "All shelves" without a
  count (the 448 books and the 19 of "Rijal & Sira" are counted apart).
- isnady.net 0.0.57: DESKTOP_VERSION 0.8.48, the desktop screen of the Books page taken again (Sahih al-Bukhari).
  Released together with isnady-rs 0.8.48.

## [0.8.47] — 2026-12-23

- **Numbers written as the interface language writes them (2026-12-23: the Turkish window wrote 395,923, the phone
  395.923).** Every count of the window — the library's figures, the statistics, the books, the chains, the narrators
  — is written with the thousands and decimal marks of the interface language, as isnady-mobile writes it: 395.923 in
  Turkish, German, Indonesian, Spanish, Portuguese and Azerbaijani, 395 923 in French, Russian and Uzbek, 395,923 in
  English and the others; the shares too (42,9% in Turkish). `i18n.num()` and the `{n:,}` / `{x:.1f}` of every
  translated text (core/i18n.py); the command line keeps the English marks.
- **The road-strength card opens on Python 3.10 and 3.11 again.** gui/strength_card.py had a quote of the f-string's
  own kind inside it, which only Python 3.12 reads: on 3.10 and 3.11 the card's module did not load.
- **The books in the order a reader looks for them (TODO "kitap sırası").** In each road the canon first (the six
  books, the Muwatta, the Musnad of Ahmad, al-Darimi; al-Kafi, al-Faqih, al-Tahdhib, al-Istibsar), then the
  well-known collections (Riyad al-Salihin, Bulugh al-Maram, Mishkat, al-Nawawi's forty …, then Ibn Hibban, Ibn
  Khuzayma, al-Mustadrak, al-Nasa'i's and al-Bayhaqi's Sunan al-Kubra, the Musannafs, al-Tabarani's three Mu'jams,
  Abu Ya'la, al-Bazzar …), then the rest by name: the little-known juz', fawa'id and amali last. And the books with a
  translation in the interface language before those without: a Turkish reader is no longer shown first a book that
  has no Turkish (in Arabic every book is read). al-Nasa'i's al-Sunan al-Kubra is a book of its own, no longer ranked
  with his Sunan. `books.KNOWN`, `books.read_keys`; the book lists, the search results and the narrators' hadith
  follow it.
- The 22 desktop screens of the README and isnady.net taken again (the Turkish ones with 395.923). isnady.net 0.0.55:
  DESKTOP_VERSION 0.8.47 and the phone screens of isnady-mobile 0.4.30. Released together with isnady-rs 0.8.47.

## [0.8.46] — 2026-12-23

- **One way of counting the books, everywhere (NUM1, 2026-12-23: "bir yerde 166 kitap bir yerde 162, the works 275 …
  neden hepsi farklı?").** The library holds 448 books: 166 hadith collections (143 Sunni, 20 Shia, 2 Zaydi, 1 Ibadi)
  and 282 works beyond them. The Books page's hadith shelf said "192": it counted with the collections the seven
  books of sira and shama'il that are among the 282 works, the written sources, the rijal and the tabaqat. It now
  says 166, as the home page; the seven are on the works' own Sira shelf, so the works' shelves add up to 282 and
  every shelf together to 448; the written sources, the rijal and the tabaqat stay under their own headings, each
  with its own count.
- The desktop screens of the README and isnady.net taken again on the published library of 448 books (the last
  ones came from a copy that held only 204 of them, with other numbers in Statistics).

## [0.8.45] — 2026-12-23

- **A window that no longer stutters beside its own work (PERF4, 2026-12-23: "0.8.44 çok çok kötü. Sürekli
  takılıyor … Yeni kitaplar mahvetti").** Measured on the published library of 448 books (4.7 GB): the window lost
  56 seconds in freezes over two minutes of use after an update, and 69 seconds on a cold disk. The main cause
  was Python's lock (the GIL). The work done beside the window ran in threads of the window's own process — the
  written sources counted (every Arabic text read and folded again, a minute and more with 448 books), the chains
  and narrators brought up to date after an update, isnady-data's takhrij, the Learn page's live numbers, the AI
  indexes. While one ran, every read of the database the window made waited for the lock again after each row, and
  every scroll and key waited too: a click on a prophet in Genealogies took 0.4 s alone and 57 s beside such a
  thread; scrolling a search stuttered every 0.2–0.8 s for a minute. They now run in a process of their own
  (`core.stats_jobs.task`, as the statistics did since PERF2), the packaged applications too (`isnady --isnady-job`);
  the window only reads what they keep. Python hands the lock on every 1 ms, and the words of the texts are read a
  slice at a time.
- **What grew with the books, made small again.** The overview of Chains drew a card for each of the 448 books,
  5,800 widgets laid out again at every visit (2.5 s to draw, 1.3 s to come back to): it is one table now, the Sunni
  and the Shia books apart, sortable by any column, with a field to find a book (0.14 s, 0.01 s again). The books'
  reading order was a CASE of 448 branches tried for every row of a search or a narrator's hadith: a small table of
  the connection now (`books.order_sql`, three to four times faster). A prophet's hadith in Genealogies were read with
  one more query per hadith (1,950 for Adam): one read now, and every prophet is counted beside the window after an
  update and kept (40 s on a cold disk → 0.07 s). A narrator's teachers, students and hadith are kept (on disk for
  one of more than 2,000 hadith: Abu Hurayra's took a second at every start), and the first narrator's card waits
  until Narrators is opened instead of holding the window while it is drawn ahead. Books no longer counts the
  hadith of 448 books again at every click to see whether a tree must be rebuilt; the start no longer counts 6.7
  million takhrij pairs to know whether there are any. Measured after the update again: 56.5 s of freezes → 17.5 s
  (the first counts after an update, once), and 10 s on the next start with a cold disk (69 s before).
- The macOS line of the downloads names the one application for every Mac (`…-macos-x86_64.zip`).

## [0.8.44] — 2026-12-22

- **A window that keeps up with the whole library (2026-12-22: "çok kasıyor, hem Python hem Rust" — while scrolling,
  on opening a page and while searching, since the 448 books).** The rows of chips (`gui.widgets.FlowLayout`: the
  chapters of a book, the recent searches, the chips of a card) counted their lines again each time a layout asked —
  36,000 times on opening Books — and each one that grew asked the whole window to be laid out again, on its own: a
  page of cards made thousands of window layouts while it was scrolled. The lines are now counted once for each
  width until something in the row changes, and the rows that grew in one pass ask the window together, once
  (PERF3). A wrapped label (`WrapLabel`) keeps its height for each width until its text or font changes (it laid its
  text out again on every question: 3.5 s on Written sources). Measured on the full library: opening Books 4.6 s of
  freezes → 0.4 s, scrolling Books 2.0 s → 0.15 s, Written sources 4.2 s → 0.4 s, scrolling it 0.7 s → none. The
  pages drawn ahead after the start wait while the reader types, clicks or scrolls; the words of every text (the
  spellings of a search) are read in the background at the start, so the first search no longer waits half a second
  for them; the cards of a search come one at a time after the first four, so the window never holds for more than
  about a tenth of a second; the window's event filter looks only at the few events it handles.
- **The README's broken screens and the order of the other repositories (2026-12-22: "readme'de bu hatalar
  olmasın"; "büyükleri listenin başına al").** Settings → Data sources stood empty in the README and the Chains
  overview showed its 166 books as thin lines: the page was grabbed, and Data sources scrolled, before the long list
  of cards was laid out. `SourcesPage._go_to` lays the page out before it scrolls to a kind (in the window too), and
  `tools/make_screenshots.py` before every grab; the screens of Settings show a plain data folder
  (`~/.local/share/isnady`), not a test folder. The table Other repositories opens with the large ones: OpenITI, the
  LK Hadith Corpus (Leeds University & King Saud University), lib.eshia.ir, Hadith-Data-Sets, Open Hadith Data and
  hadith-kg, then the others.
- **One macOS application, for every Mac.** The runner of the Apple silicon build was not acquired at 0.8.43 and
  again at 0.8.44, and a job no runner takes fails the release before PyPI. The build left the release: the Intel
  application (`isnady-<version>-macos-x86_64.zip`) runs on Apple silicon too, through Rosetta 2, and isnady.net's
  Desktop page offers it for every Mac.

## [0.8.43] — 2026-12-22

- **Isa's mother, the Prophet's daughters (2026-12-21: "seçerelerde İsa a.s.'ın babası Meryem diye görünüyor").**
  The women of the written trees are marked as women (`assets/genealogy/trees.json` "female": Maryam, Zaynab, Ruqayya,
  Umm Kulthum, Fatima; `core.genealogy.Node.female`): Genealogies says "Daughter of Muhammad ﷺ" for the daughters of
  the Prophet ﷺ, where it said "Son of", and Isa stays "Son of Maryam". In fifteen languages.
- **The library at a glance: the hadith large, the works beside them small (2026-12-22: "önceliğimiz hadis ve hadis
  kitapları … bunları büyük göstereceğiz. Ama diğer kaynakları küçükte olsa göstermemiz lazım. Ne olduklarını da
  açıklamamız lazım").** The start page has a card for the library (`gui/library_card.py`): **395,923 hadith, 166
  hadith books, 17,930 narrators** in large figures, and under them, small, the 282 works of tafsir, fiqh, zuhd,
  history and the other fields with their 382,416 reports — counted apart, because many of them are sayings of the
  Companions and the Successors or hadith already in the hadith books with other chains — and the totals, **448
  books, 778,339 texts**; "What are the works?" opens Learn → Kinds of books. In fifteen languages. The README
  (GitHub, PyPI, npm) has the same in a small table, The library in numbers.

## [0.8.42] — 2026-12-21

- **Version 0.8.42: the shelves everywhere, the library's numbers of today, and a ready database larger than 2 GB
  (2026-12-21: "tamam o zaman yeni sürümü yap. Lütfen tüm her şeyi güncelle, tüm ekran görüntüleri, tüm
  platformlardaki resimler ve datalar … uygulama içindeki tüm veriler").** The library's numbers
  (`assets/library.json`, `tools/library_counts.py`) are the hadith shelf's alone — **166 hadith collections, 395,923
  hadith** with their Arabic text (Sunni 143 books, 341,932; Shia 20, 50,185; Zaydi and Ibadi 3, 3,806) — and the
  works beyond them apart: **282 works, 382,416 reports** (`works`, `per_work`), the status line says how many works
  there are. The grades of the start page and the Statistics count the Sunni and Shia hadith collections alone
  (`grades.counts`, `stats_corpus`), not the works nor the Zaydi and Ibadi books, which neither scale grades. The
  ready database is published in parts when it is larger than GitHub's 2 GB a file (`tools/publish_database.py`:
  `.001`, `.002` … each with its sha256 in `database.json`); isnady joins them as it downloads them
  (`data.ready`), and isnady.net keeps the whole zip (`tools/mirror_isnady_net.sh`, `web/deploy/update_db.sh`), so
  an isnady made before the parts still finds one file. The Zaydi and Ibadi books have isnady IDs too (`ZYD`,
  `RBH`; al-Shajari's `SHJ` taken out of retirement with its IDs: `core.ids` reads the hadith among the works). The
  READMEs (GitHub, PyPI, npm) with the new numbers, every screenshot made again; isnady.net 0.0.45 (its pictures
  load again). Released together with isnady-rs 0.8.42 and isnady-mobile 0.4.28.

- **The shelves in the window, the search and the site: Books, Data sources, Search, Learn and isnady.net group the
  books by shelf, road, genre and tags (2026-12-21: "ok başla, ama tüm yerlerde ekran görüntüleri ile websitesindeki
  verilerle beraber değiştir").** **Books** has a **Shelf** list — the hadith collections (with the written sources,
  the rijal and the library as before), then every shelf of works: the sciences of hadith, 'aqida, fiqh, tafsir, the
  sciences of the Qur'an, history and lives, zuhd and akhlaq, language and letters, and All — each with how many books
  it holds, the books not imported yet among them (a click imports one); on a shelf every road (Sunni, Shia, Zaydi,
  Ibadi) and every genre stands under its own heading, a book's row names its genre (Sahih, Sunan, Musnad, Tafsir …)
  in place of its kind and its tags show when the pointer rests on it. **Data sources** has a button for every shelf,
  the roads of the shelf and its works genre by genre. **Search** has *All reports / Hadith / Athar* beside Books:
  Hadith the words of the Prophet ﷺ in whatever book they stand, Athar those of the Companions and the Followers; the
  book picker lists the Zaydi and Ibadi hadith and every shelf of works as a group of its own (folded), with *Other
  works* to tick them all; the exported results say whose words and which shelves were searched. **Learn** has a
  ninth article, *Kinds of books: shelves, genres, tags*, in English, Turkish and Arabic: the shelves and the genres
  of the hadith books as trees (after al-Kattani's al-Risala al-Mustatrafa), the tags, whose word a report is (Ibn
  Hajar's Nuzhat al-Nazar), and two blocks counted on this computer — every shelf with its genres, books and reports,
  and on every shelf the Prophet's words, the athar and the reports not marked (`iy learn booktypes`). *Hadith in
  numbers* counts the hadith collections alone. The titles of the 124 new hadith books and of the 285 works are in
  Turkish (`titles/tr.json`, as the literature writes them), the shelf, genre and tag names in all fifteen languages.
  The works are known as books of their own wherever isnady looks a book up (their keys are no second editions).
  **isnady.net** (on the next database that holds the works): the Books page lists the hadith collections road by
  road — the Zaydi and Ibadi ones too — and under them the works shelf by shelf; a work's page names its shelf; the
  search has *Whose word* beside the books and every shelf choosable whole; the home page counts the hadith
  collections as before and the works apart (`build_site_index.php`: books, hadith, works, work_reports). Every
  screenshot of the README made again (`tools/make_screenshots.py`, four new: books-shelves, search-athar,
  learn-booktypes, data-sources-works) and the site's desktop pictures of Books and Learn.

- **isnady reads the shelves: the works beyond the hadith collections, their genres, tags and roads, and whose
  word each report is (2026-12-21: "ok başla").** The core of the version that groups the books, the interfaces
  follow it. `repositories.entries()` takes the `works` of `catalog.json` too, each with its kind (`WORK_KINDS`:
  usul, aqida, fiqh, tafsir, ulum-al-quran, tarikh, zuhd, adab), and every entry carries its genre, tags and the
  counts of `types`. The new table `collection_groups` (made on every start, the schema stays 8) keeps for each
  imported book its shelf, genre, tags and road; `catalog.sync_groups` fills it for the books imported before,
  after every update. The Zaydi and Ibadi books keep their road there, `collections.tradition` stays sunni / shia /
  other. The importer of isnady-book reads a language cut into parts (`files` in `book.json`: al-Tabari's Tafsir,
  Tarikh Dimashq) as one. `SearchQuery` has `kinds` (only the books of these shelves) and `words`: `hadith` the
  words of the Prophet wherever they stand (marfu, qudsi, and every report of a book that does not say whose word it
  is), `athar` those of the Companions and the Followers (mawquf, maqtu); on the command line `iy search --shelf
  fiqh --words-of hadith`. `books.shelves()` gives the books shelf by shelf for the interfaces; `iy catalog list`
  heads every shelf and road as isnady-data's folders, `hadith/zaydi/` and `hadith/ibadi/` among them. The shelf
  names are in all fifteen languages of the interface. Tested on a database of the release with five works added:
  al-Tabari's Tafsir from its two parts (35,751 reports), the Tafsir of Mujahid, Musnad Zayd (road zaydi, stored as
  other), al-Zuhd of Waki' and Tarikh Darayya; searching الله on the zuhd shelf finds 332, 196 of them hadith and
  136 athar.

- **isnady-data: the 285 works beyond the hadith collections, each on its shelf (2026-12-21: "önce tüm
  kitapları/hadisleri/diğer eserleri ---> github, isnady-data'da gerekli yapılandırmayı yapalım").**
  `tools/build_data_repo.py --hkg-works DIR --hkg-db FILE` converts the other collections of hadith-kg (CC BY 4.0)
  into `<kind>/<road>/<book>/`: the sciences of hadith (`usul`, 28), 'aqida (34), fiqh (42), tafsir (13), the
  sciences of the Qur'an (`ulum-al-quran`, 7), the sira (7), history and lives (`tarikh`, 49), zuhd and akhlaq (101),
  language and letters (`adab`, al-Zajjaji's Amali) and the hadith of two other roads (`hadith/zaydi/`: Musnad Zayd,
  al-Shajari's Amali; `hadith/ibadi/`: Musnad al-Rabi') — 386,222 reports, every one with its number, its page and
  whose word it is, 159,561 going back to the Prophet. Each work has its genre (hadith-kg's class) and tags (gharib,
  nasikh-mansukh, dua, fitan, the hereafter, the history of a city …: `WORK_KINDS`, `WORK_GENRES`, `WORK_TAGS`). They
  are listed under `works` in `catalog.json`, which this isnady does not read: it neither lists them nor imports
  them, and the ready database does not hold them, until the version that groups the shelves. A language file over
  25 MB is cut into parts listed as `files` in `book.json` (`write_book(…, split=)`): al-Tabari's Tafsir in two, Ibn
  'Asakir's Tarikh Dimashq in four, every file far under GitHub's 100 MB. Not taken again: al-Shama'il, al-Adab
  al-Mufrad, Usd al-Ghaba and the Siyar, already in isnady-data from fuller sources. The isnady-data README lists
  every shelf and work, the README of isnady tells it under the grouping.

- **isnady-data: every book grouped, every report of hadith-kg marked, two books taken out (2026-12-21: "kitap
  türleri, ham kitap, işlenmiş data … bunları çok güzel kaydedelim … Bir kitap birden fazla şeyde olabilir tabii").**
  `tools/build_data_repo.py` writes for each of the 163 hadith books its **genre** (sahih, mustakhraj, mustadrak,
  sunan, jami', muwatta', musannaf, musnad, zawa'id, mu'jam, mashyakha, juz', fawa'id, arba'un, amali, ahkam,
  selection, book on one subject: `GENRES`) and its **tags**, any number (the Six, the Nine, the Four Books, qudsi,
  athar, awali, adab, zuhd, 'aqida …: `TAGS`) into `catalog.json`, beside its kind; and for every report of the books
  from hadith-kg whose word it is — marfu', qudsi, mawquf, maqtu' — as `refs.type` in `book.json` and `types` with
  their counts in the catalog. al-Shajari's al-Amali al-Khamisiyya (a Zaydi work) and al-Zajjaji's Amali (a book of
  language and letters) are taken out again: `--hkg` deletes their folders, their IDs stay retired (SHJ, ZJJ), and
  `--hkg-import DIR` removes them from this computer's isnady, imports the changed books again and waits until
  GitHub serves the catalog of the folder DIR. The isnady-data README tells all of it — the layers, every genre and
  tag with its books and counts, the reports by whose word they are, how hadith are counted — and what is kept where,
  the raw books here and the ready database and packs in the Releases and on isnady.net, with their sizes; the README
  of isnady has a section on the grouping, and isnady.net/learn/isnady-id lists the 163 codes in use.

- **isnady-data: 122 hadith books more, from hadith-kg (2026-12-20: "diğerlerinde olup bizde olmayan tüm
  özellikleri eklemek istiyorum … hadith-kg'nin lisansı ne ise oradan gidelim").** The hadith books of
  [hadith-kg](https://huggingface.co/datasets/emadjumaah/hadith-kg) (Emad Jumaah, CC BY 4.0) that isnady-data did not
  have: Sahih Ibn Hibban, the mustakhrajs of Abu 'Awana and Abu Nu'aym, al-Diya''s Mukhtara, al-Nasa'i's Kubra,
  the Sunan of Sa'id ibn Mansur and al-Daraqutni, al-Bayhaqi's Saghir, Madkhal and Ma'rifa, three more Muwatta's, the
  musnads (al-Tayalisi, Ibn Rahawayh, al-Humaydi, Ibn al-Ja'd, al-Shafi'i, al-Bazzar, Abu Ya'la, al-Ruyani, al-Shashi,
  'Abd ibn Humayd …), the zawa'id of Ibn Hajar, al-Busiri and al-Haythami, al-Tabarani's Awsat, Saghir and Musnad
  al-Shamiyyin, the mu'jams and mashyakhas, the ajza', fawa'id, arba'un and amali: 153,832 hadith and athar,
  each under its number in the source and with its page in the printed edition (`refs.page`), and marked as marfu',
  mawquf, maqtu' or qudsi in the data (`type`). `tools/build_data_repo.py --hkg DIR --hkg-db FILE` converts them
  into `hadith/sunni/<book>/` and the catalog; `--hkg-import` brings them into this computer's isnady once isnady-data
  is pushed (GitHub's raw files are asked again until the catalog lists them), for `publish_database.py`. Left out:
  the books isnady-data already has from its own sources, Musnad Zayd and Musnad al-Rabi' (neither road of isnady
  holds them yet) and Sahifat Hammam (in `sahifa/`). hadith-kg's grades, meaning groups and subjects are a step of
  their own. Every book has its isnady ID code (core.ids, 165 codes now: HIB for Ibn Hibban, NSK for al-Nasa'i's
  Kubra, TBA for al-Tabarani's Awsat …), numbered as its source numbers it; isnady.net/learn/isnady-id lists them,
  and the credits of the README and of isnady-data name hadith-kg.

- **isnady.net 0.0.44: isnady IDs on the site (2026-12-20: "websitesinde bunu açıklamamız lazım … Bunu bu şekilde
  yaptık çünkü şu bu… detay vereceğiz").** isnady.net/h/<ID> opens the hadith (any case, `MUS 1196.2` too); a hadith's
  page shows its ID under the title with "What is this?", which leads to Learn's new topic, isnady.net/learn/isnady-id
  (2026-12-20: "Isnady.net de detaylıca açıkla … bence en iyi öğrende onun için detaylı bir konu başlığı ve tablo ile
  açıklamak"; isnady.net/ids leads there): at a glance, how to read an ID (code, number, narration, volume, `M`, `D`),
  what it corresponds to (the reference as the literature writes it beside its ID), why we use it (a table of the
  ways it could be done: one running number, a numbering of our own, the book's name as text, the database's row
  number, the isnady ID), the rules that keep it from breaking, where it is seen and used (the apps, isnady.net, the
  command line, isnady-data), how many there are (with their Arabic text, a translation only by book, a number
  without a text yet, numbered) and every book's code with the numbering it follows — in English, Turkish and Arabic
  (`app/learn_ids.json`). A Topics strip joins the two Learn articles. `pack-ids.zip` (`tools/build_packs.py`: every hadith's ID by book and number, for the apps whose books came
  before the IDs) is copied by `tools/mirror_isnady_net.sh`. DESKTOP_VERSION 0.8.41.
- **isnady IDs: one name for every hadith that never changes (2026-12-20: "kitaplara isnady ID vermemiz lazım. Yani
  DOI gibi bir şey" — "lütfen literatürü bozmayalım. Yani sakın yeni bir yol getirme" — "Bu isnady ID çok evrensel bir
  şey olmalı. Sonradan bir kitap eklediğimizde diğerlerini bozmayacak").** `isnady.core.ids`: an ID is the book's code
  and the hadith's number in the edition the literature cites it by — `MUS.1196.2` (Muslim, Fu'ad 'Abd al-Baqi 1196,
  second narration), `BUK.1`, `TBK.10.10000`, `MUS.M.5` (Muslim's introduction) — so nothing new is numbered and the
  other editions' numbers stay beside it. No running number over the books: a book added later starts in a code of
  its own and no ID moves; a code is given once and never to another book; a hadith keeps its first ID, one whose
  hadith is gone is retired and never given again; an unknown edition number gives `D` and isnady-data's number
  (`MUS.D128`). `tools/isnady_ids.py <isnady-data>` keeps them in isnady-data's `ids/` (books.json, one file per code,
  README.md) without touching the books' own files, so their fingerprints and the apps' update offers stay as they
  are; `tools/publish_database.py` gives the new ones, stops when one would be lost, and puts every hadith's ID into
  the ready database and so into every pack (`hadith_refs`, scheme `isnady`). 241,222 hadith of 43 books: 92 of
  Muslim's introduction `M`, 254 `D` (253 entries of Muslim its source numbers neither by 'Abd al-Baqi nor in the
  introduction, one of al-Tabarani with a stray mark).
- **pack-counts.zip: Explore's counts ready for the phones (2026-12-20: "işlenmiş/hazır data yapacağız bu geciken
  her şeyi. Kullanıcı hiçbir şekilde takılmayacak").** tools/build_packs.py counts once, where isnady-data is
  published, what the phone counted over every Arabic text the first time a page opened (and again each time the app
  opened): the hadith of the written sources and Hammam's parallels (core.sahifa), the texts that name each event of the
  Sira (core.sira), each book's figures (core.compare) and how its hadith divide by their roads (core.turuq, over every
  book). By book and number, so a phone takes the rows of the books it has (isnady-mobile 0.4.25); packs.json names it
  as "counts". `python tools/build_packs.py --counts ~/Github/isnady-data` adds it to the database already published,
  without publishing the database or the other packs again; tools/mirror_isnady_net.sh copies it to isnady.net too.
- **isnady.net 0.0.43: the desktop version 0.8.40 (2026-12-20).** DESKTOP_VERSION 0.8.40: the download page links
  to the new files.
- **isnady.net 0.0.42: the desktop version 0.8.39 (2026-12-20).** DESKTOP_VERSION 0.8.39: the download page links
  to the new files.
- **isnady.net 0.0.41: the desktop version 0.8.38 (2026-12-19).** DESKTOP_VERSION 0.8.38: the download page links
  to the new files.
- **isnady.net 0.0.40: the desktop version 0.8.37 (2026-12-19).** DESKTOP_VERSION 0.8.37: the download page links
  to the new files.
- **isnady.net 0.0.39: no empty boxes on the desktop page (2026-12-19, two screenshots with arrows at the gaps).** In
  the roads band the big Strength of the roads window spanned two rows and stood taller than its picture, leaving an
  empty box under it; it now runs the full width with the two others side by side under it. The screens gallery had
  five windows, so the last stood alone; three new desktop screens (Companions and the Household, Sira, Learn, in
  Turkish and English) make it seven, the first wide and three even pairs, captions in all 19 languages.
- **isnady.net 0.0.38: every screenshot shows, and more of them (2026-12-19: "isnady.net de bazi ekran goruntuleri
  gorunmuyor. Biraz daha artirilabilir").** The phones in the home page's side-scrolling strip were lazy images, which
  some browsers left blank until the strip was scrolled by hand, and the dark strip, hidden at first, waited the same;
  once the page is in they now load one after another, and again on switching to dark. `.htaccess` names the webp
  type and caches it 30 days. 42 new screens in Turkish, English and Arabic: Companions, Written sources, how the roads
  of a hadith are weighed and the gharib/aziz figure in light and dark, and Explore, Sira, Learn, Genealogies, Settings
  and a book in dark; the light strip has 21 screens, the dark one 20.
- **isnady.net 0.0.37: the panel's E-mail page simple (2026-12-19: "E-posta kısmında sadece e-postalar var. Adı soyadı,
  kullanıcı adı yok, olsa da tıklasan o hesaba gitse. Daha çok basitleştirmen, kolaylaştırman lazım").** Each e-mail
  shows who it went to by name and username, one click to the account (or that no account has the address now), what
  it was in words (verification, sign-in link, password reset, message notice, translation status, test), when, and
  Sent or Failed with the reason under it. At the top the sending address, how many went and failed in a day, and the
  test button; filters for failed and for each kind. mail_log keeps the kind of each e-mail from now on.

- **isnady.net 0.0.36: roles in sight, the way back, filters by role, books picked in groups (2026-12-19: "geri
  gelemiyorsun, roller nerede? Rollere göre arama yok, kitapların hepsini seç, Sünnî kitapları seç, Şiî kitapları seç
  yok… diğer kullanıcılar da benzer bir tablo görse iyi olurdu").** A Roles page every staff member sees: a table of
  what each role may do with one's own column marked and how many hold it, then each staff role with its holders
  (a mark on those without the two-step sign-in), where the super admin adds a user by name or takes the role back.
  A way back to the site and to My account at the top of every panel page. Users filtered by role. In Export: choose
  all, the Sunni books, the Shia books, or clear, with the count chosen. Forms are no longer put inside paragraphs, so
  the remove buttons of names stay in their chips.

- **isnady.net 0.0.35: the admin panel compact and quick to use (2026-12-19: "daha kolay yönetilmesini istiyorum";
  "compact değil. Daha fazla özellik olsun ama kolay ulaşılır olsun").** A side bar in four groups (General, People,
  Content, System) with the counts of what waits; one search over users, messages, translations and the log ("/" to
  reach it); the overview as a strip of figures that open their lists, what waits for the team, sign-ups, the newest
  and who is online. Users: filters, the language they speak, sorting, fifty to a page, a CSV of the list as
  filtered, a ⋯ menu on every row, and choosing many to ban, lift, deactivate, sign out, verify, bin, restore,
  delete for good or change the role at once. A user's page: one row of actions with the rest under More, the forms
  in small windows, tabs for profile, devices, sign-ins, messages, translations and the log, and a note only the
  staff see. Announcements to everyone, the staff or the speakers of a language, by message and, if wanted, e-mail.
  Messages unread first with Mark all read; translations as a table, waiting or decided, the status saved in place;
  the log filtered by kind.

- **isnady.net 0.0.34: the admin panel as the team wants it (2026-12-19: "admin atama, super admin…"; "kullanıcı
  şifresini yenile, deaktive et, banla, adını değiştir, emailini değiştir…"; "db'yi nasıl yedekleyeceğiz bu
  arayüzden?"; "kullanıcı silme, hadisleri bütün olarak, dil olarak, kitap olarak… export etme").** Roles: super admin
  (made only over SSH), admin, editor (the translations), moderator (messages, bans of users); nobody acts on an
  equal or higher rank. Two-step sign-in with an authenticator app (QR code, ten recovery codes), required for every
  staff account, which never signs in by an e-mailed link; the weightiest actions ask the code again after twelve
  hours. A page for each user: profile, sessions, sign-in history, the log about him, and the actions — password
  reset link, deactivate, ban for days or until lifted with a reason shown at sign-in, rename (the old name
  reserved), change the e-mail (verified again), sign out all devices, reset the two-step sign-in, delete to a bin
  of thirty days, restore, delete for good, change the role. Signed-in devices on My account, each ended from there.
  The activity log of every staff action. Backups of the accounts from the panel (users.db and the uploads in one
  zip, the last thirty kept), a daily one by deploy/accounts_backup.sh in a cron job, restored only over SSH
  (deploy/accounts_restore.sh, the present state backed up first). Export: users, messages, translations and the log
  as CSV or JSON; the hadith — the whole library, books, or a range of numbers, the languages chosen, chains,
  narrators and grades — as JSON, JSONL, CSV, XLSX, SQLite or TEI XML in one zip. deploy/mfa_reset.sh for a lost
  phone; admin_account.sh --super.

- **isnady.net 0.0.33: accounts and an admin panel (2026-12-18: "isnady'ye admin panel, kullanıcı girişleri
  yapalım … sadece username ve email. Email doğrulama olacak … meal paylaşmak ister … admin panelden bunları takip
  edeceğiz").** Sign up with a username and an e-mail (verified by a link), sign in with an optional password or a
  link sent to the e-mail; a profile with the languages one speaks; messages between users and to the team by
  username or e-mail, with who is online; translations shared for a whole book or a part; /admin for the users, the
  team's messages, the translations and their status, the reserved names and the e-mail. The accounts live in
  isnady-db/accounts beside the site, never replaced by an update; deploy/mail_setup.sh and deploy/admin_account.sh
  set the e-mail (no-reply@isnady.net) and the admins once.

## [0.8.41] — 2026-12-20

- **isnady ID on every hadith (2026-12-20: "kitaplara isnady ID vermemiz lazım. Yani DOI gibi bir şey" — "Ama bütün
  uygulamalarda olacak. Bunun dışında data klasörümüz ve isnady.net data ile uyumlu olacak").** Each hadith card shows
  its isnady ID beside the book's name (`MUS.1196.2`: Muslim 1196 of Fu'ad 'Abd al-Baqi, its second narration); a
  click opens it at isnady.net/h/<ID>, its tooltip says what it is. An ID typed into the search box (`mus 1196.2`, `MUS
  1196.2` too) opens that hadith, in the window and with `iy search` (`core.search`, `core.ids.find`). Copying a
  hadith's reference carries its ID; Copy has the ID and its address of their own. The IDs come with the books: a
  book pack has them, a book read the raw way takes them from isnady-data's `ids/` (`isnady_book` importer), and the
  books installed before them get them from `pack-ids.zip` once per date of isnady-data, at the start and after an
  import (`core.packs.ids`). The four new words in all fourteen languages.
- **The library's numbers of 2026-12-20: 240,739 hadith with their Arabic text (Sunni 190,554, Shia 50,185),** 241,222
  numbered — 240,726 had stayed in `assets/library.json` since 2026-12-10 (al-Tusi's Tahdhib +5, Istibsar +8).
  `tools/publish_database.py` now writes them beside the database (isnady-data's `library.json`, and `library` and
  `numbered` in `database.json`), so the apps, the READMEs and isnady.net take them from one place.
- **README (GitHub, PyPI, npm): "isnady ID — one name for every hadith"**, with its tables: what it is, how to read
  one, what it corresponds to, why we use it (the ways it could be done, side by side), the rules that keep it from
  breaking, where it is seen and used, and how many there are; a new screenshot (`isnady-id.png`: `mus 1196.2` typed
  into the search box). Every README screenshot the tool makes made again from the database of 2026-12-20 with its IDs
  (`tools/make_screenshots.py`), and the screenshots of isnady.net with them.
- **Released together with isnady-rs 0.8.41**, the same in its window. isnady.net 0.0.44: isnady.net/h/<ID>, the ID
  under a hadith's title, isnady.net/learn/isnady-id; DESKTOP_VERSION 0.8.41.

## [0.8.40] — 2026-12-20

- **The ornaments of an old hadith book, kept quiet (2026-12-20: "Şimdi biz mobile için pofidik bir arayüz istiyoruz
  ama desktop çok keskin hatları var mesela, desktopda da güzellikler yapmamız mümkün değil mi?").** As isnady-mobile
  0.4.23 has them: a hadith's number sits in a gilt eight-pointed star medallion before its book; the Arabic text lies
  on a leaf of paper (a touch of the theme's gold in its surface) under a gilt rosette; the graders' verdict at the head
  of a hadith is a seal, a dashed ring inside its edge and a small star for its dot. The hadith cards have rounder
  corners (18 px). Every colour is the theme's, in each of the eleven themes (`gui/ornaments.py`: Medallion, Rosette,
  SealPill; theme `QFrame#ArabicLeaf`).
- **Released together with isnady-rs 0.8.40**, the same in its window. isnady.net 0.0.43: DESKTOP_VERSION 0.8.40.

## [0.8.39] — 2026-12-20

- **The roads' takhrij comes ready from isnady-data (2026-12-20, of the phone's Roads tab comparing 229,443 texts:
  "Hazır/işlenmiş datanın içinde olması gerekiyordu … tabii desktop için de yap").** The narrations of the same hadith
  across the books, which the roads, the common link and the isnad tree are counted from, were found only by
  `iy ai build` (numpy and scipy, half an hour for every book). They are now matched once where isnady-data is
  published and come as pack-takhrij.zip beside the other packs (8.3 MB, 724,254 pairs for the 43 books): after every
  import or removal (`imports.finish`) and once at the window's start, the pairs whose two hadith are here go in, by
  book and number, in a few seconds and without numpy. A takhrij built here with `iy ai build` is kept; the pack's is
  marked (core_meta takhrij_pack) and put in again as books come and go. With Data sources → the raw files, nothing
  changes.
- **`iy catalog languages add` takes any number of languages** (`iy catalog languages add ben fra ind rus tam urd`, as
  the publishing tool suggests); it stopped at two.
- **Publishing (tools, since 0.8.38):** `tools/publish_database.py` matches the takhrij on the copy it publishes and
  `tools/build_packs.py` cuts pack-takhrij.zip by book and number; a book pack carries only the meetings of chains
  still there (74 left-over rows stopped the check); `tools/mirror_isnady_net.sh` no longer prints FAILED for a pack it
  replaces. The ready database of 2026-12-20 carries every translation the catalog offers and the takhrij.
- **Released together with isnady-rs 0.8.39**, the same takhrij from the pack and the same `languages add`.

## [0.8.38] — 2026-12-19

- **Get updates brings every language a book has (2026-12-19: "download yapmak istemiyorum. Bir sonraki seferde bütün
  diller olsun").** A book's languages were offered only when the repository had added them since the book came in,
  and only those the reader already read elsewhere: a Bukhari that came in Arabic, Turkish and English never got its
  Bengali, French, Indonesian, Russian, Tamil and Urdu without downloading the whole ready database again. Get updates
  now offers every language the repository has for a book and the reader has not — all of them with the texts'
  languages on every language, else the ones chosen — and they come from the ready packages, book by book. Once they
  are in, Export, the readers, search and the statistics have them too.
- **Released together with isnady-rs 0.8.38**, the same change in its Get updates. (The 0.8.37 notes say isnady-rs
  built Apple silicon on macos-14: that runner is retired and 0.8.37 was built on macos-26.) isnady.net 0.0.41:
  DESKTOP_VERSION 0.8.38.

## [0.8.37] — 2026-12-19

- **Learn: the 81 terms in all fifteen interface languages (2026-12-19: "Learn kısmında neden sadece 3 dil var? Biz
  display dillerini yaptığımızda bunları neden güncellemedin?").** The interface had been translated, the glossary
  not: its terms stood in English, Turkish and Arabic alone. Every term now has its name, its short definition and its
  longer text, and every category its name, also in German, French, Spanish, Portuguese, Russian, Indonesian, Malay,
  Urdu, Bengali, Persian, Azerbaijani Turkish and Uzbek. The glossary follows the interface language (English where it
  has not got it): the three language buttons above the list are gone, since the interface and the texts' languages
  are already set in the side bar ("zaten meal ve interface var"). Persian and Urdu read from the right as Arabic
  does. The names in the new languages sit under a term's `name` (a term's `id` is its key, so Indonesian could not
  stand beside it — with the interface in Indonesian the old code even showed the key). Search looks in every
  language's names; `iy term --lang` takes the fifteen. The articles follow in the next step.
- **Released together with isnady-rs 0.8.37**, which brings the same fifteen languages to its Learn and builds its
  macOS Apple silicon files on macos-14 (the macos-15 runner of 0.8.36 was not acquired).

## [0.8.36] — 2026-12-18

- **isnady-rs 0.8.35 could not be published: its glossary test still counted seven articles of History and method;
  with How isnady weighs a hadith there are eight.** This release carries both programs to 0.8.36 together, as
  always; the Python isnady is the same as 0.8.35. isnady.net 0.0.32: DESKTOP_VERSION 0.8.36.

## [0.8.35] — 2026-12-18

- **How isnady weighs a hadith: the algorithms in pictures (2026-12-18: "Eşleştirmenin çizimini, râvilerin
  istatistiğinin bir formülü ve algoritmasını detaylıca sunabilir miyiz? … Grafik ağırlıklı gösterimler olacak daha
  çok. Learn kısmında garîb, güçlü… bunların örnekleri grafiklerle gösterilirse mükemmel olur").** A new article of
  Learn → History and method, in English, Turkish and Arabic, with fifteen figures drawn on hadith of the books:
  - **who a narrator is:** the evidence of the identification in its order, on "مالك عن نافع عن ابن عمر" — 17 men
    named Nafi', 6 in al-Bukhari, 6 by generation, 1 seen 78 times between Malik and Ibn 'Umar;
  - **how often two narrators meet:** Nafi' and his teacher and students, each line as thick as their chains;
  - **the reliability r** of Ibn Hajar's twelve ranks with its range; **one road** (R = r₁ · … · rₙ) over ten links;
    **roads that hold each other up** (R = r · (1 − Π (1 − R))) on a small tree and for k roads of 60%;
  - **a narrator no verdict covers:** the narrators of each book that stand for him; **the range and who decides
    it** (al-Tirmidhi 4); **four hadith on the scale** of Strong, Good, Weak and Very weak, and each one's tree or
    chain with R link by link (al-Bukhari 2333, al-Tirmidhi 85, 4 and 347);
  - **gharib, 'aziz, mashhur:** the places of the chain counted on al-Bukhari 1, 388 and 1843.
  Each figure is an SVG (src/isnady/assets/learn/figures, light and dark, ar/tr/en) drawn by gui/learn_diagram.py
  FigureView, scaled to the page and changing with the theme; `iy learn weighing` prints the text and each figure's
  title. tools/build_learn_figures.py writes them — the same files for isnady-rs and isnady.net — from the numbers
  core/strength, core/turuq and core/narrators count on a database with every book (figures/data.json; `--data DB`
  counts them again, `--check` for the release).
- **The README** shows the same figures with the formulas, in a section of its own, so GitHub, PyPI and npm show how
  isnady computes.
- **isnady.net 0.0.31:** a Learn page (/learn) with the article and its figures, light or dark with the site, linked
  from the home page, the desktop page and every hadith's Roads.

## [0.8.34] — 2026-12-18

- **A hadith's card with its Chain, Years and Roads, as on the phone (2026-12-18: "isnady desktop da neden mobil (ki
  orada yollar, yıllar, zincir çok güzel) deki gibi yapmadın").** Each card of Search and of the reader has four
  panes: Text (the card as it was), Chain, Years and Roads, each drawn when first opened (gui/hadith_panes.py):
  - **Chain:** the thread from the Prophet ﷺ down to the book (or the book at the top, ⇅): each narrator with his
    critic's verdict, rank, tabaqa and death, the word of each road, who gave the hadith to whom, and how often the
    two meet in the chains of the books ("met in 312 chains"); the same thread as the Isnad Chains page, which now
    says the meetings too;
  - **Years:** the chain laid on the years, each narrator at the year he died, the years between each two over the
    line, a death not known set between the two around it and marked ~; a click opens the narrator;
  - **Roads:** the strength of its roads in full (0.8.33), the number of its roads and where the chains of its
    narrations meet.
- **A bar that fills (2026-12-18: "yüklerken silerken bir progress bar çıksa harika olur").** Settings → Reset deletes
  the books in a thread of its own, source by source, with a bar and "12 of 50": the window no longer stops answering
  ("Tercihler (Not Responding)"). Adding books fills the bar of Data Sources, of the foot of the window and of a book
  imported from the shelf, book by book and part by part of the search index (core/progress.py: ticks heard only
  where a window watches; what iy prints is unchanged).
- **Favourites on the start page (2026-12-18: "Ana ekranda Favorites olsun").** The hadith starred, the latest first,
  as small cards under the examples of Search, as the phone keeps them; a click reads the hadith in its book, All
  opens Bookmarks; starring or unstarring one draws them again.
- **"+ Add books" under Books (2026-12-18: "Kitaplar kısmında az kitap (hepsi yüklü değilse) varsa hemen altında küçük
  bir ibare ve ikon olsun").** While the library has books this computer has not, a small line under Books in the
  sidebar says how many and opens File → Data Sources.
- 22 new words in the 15 languages.

## [0.8.33] — 2026-12-18

- **The strength of a hadith's roads (2026-12-18: "bu hadisin doğruluğunu bu grafik üzerinden en bilimsel nasıl
  hesaplayabiliriz? … diğer dalları da hesaba katarsak nasıl hesaplanır?").** How likely the words reached the books
  from the Prophet ﷺ through at least one road of its isnad tree — a model of the chains, not a verdict:
  - each narrator's reliability (the chance he passed this narration on as he heard it) with its range, from his
    critic's first verdict through a written table (Ibn Hajar's twelve ranks, the four Imami categories), calibrated
    so that a connected chain of thiqat stays at the level of a sahih chain, a saduq near that of a hasan one and a
    da'if takes it below;
  - a narrator without a verdict of his own, or not identified, stands as the identified narrators of his book
    (empirical Bayes: their mean, the 10th percentile of their low ends, the 90th of their high ends), and the result
    says on how many such narrators it rests;
  - on the tree R = r · (1 − Π(1 − R below)), exact; the errors of different narrators taken as independent, as every
    count of roads takes them; a road on which fewer than two narrators are read is cut short and its dropped men
    count as one unknown man (rank 9), as the classical rule takes them;
  - the range from all narrators at the low and at the high end of theirs (the exact bounds, no sampling: the same
    figure every time and in every program); the trunk that no number of roads makes stronger; each road with its
    weakest narrator; the decisive narrators (sensitivity);
  - the words: 90% Strong, 75% Good, 50% Weak, below Very weak; uncertain when the range is 40 points or wider.
  (core/strength.py; core/isnad_tree.py: each knot's narrator and each book's hadith.)
- **On the desktop in full** (gui/strength_card.py on the isnad page): the estimate with its range on the scale of the four words, the isnad tree
  coloured by each narrator's reliability (one without a verdict grey and dashed, a road cut short red and dashed),
  the roads, the trunk, a tornado of the decisive narrators, the book's narrators that stand for the unknown, and How
  it is computed with the table of ranks. isnady mobile shows the same figures in a few plain words. 21 words in the
  15 languages.
- **iy strength BOOK NUMBER [--json]**: the same figures from the command line.

## [0.8.32] — 2026-12-18

- **The download messages in the books' order again.** Since 0.8.31 the packs come six at a time, and the line
  "Downloading …" came from the download threads: in any order, and in isnady-rs not at all for a pack already done.
  Whether a pack must come is now decided before the downloads start, and its line is said in the books' order as
  when they came one by one; the downloads themselves stay six at a time (core/packs.py import_books, _fresh).

## [0.8.31] — 2026-12-17

- **The packs come six at a time (2026-12-17: "yine çok çok çok uzun sürüyor! telefonda çok hızlı indirirken bu
  ne").** Get updates and Import all waited for some 110 packs one after the other, each its own connection, with the
  database idle meanwhile; they now come six at a time while the books are added in their order. A first start of
  the 63 books here: the packs 37 s → 9 s, the whole 81 s → 52 s; on a slower line the gain is larger (core/packs.py import_books).
- **The search index says how far it is.** "Indexing 340,747 texts for search" stood still for most of a minute;
  it now counts its parts (1 of 171 …). It is built with a large cache, without a disk flush at every part and with
  its segments merged once at the end: the same index, the same results (core/search.py).

## [0.8.30] — 2026-12-17

- **Get updates from the prepared packs (2026-12-17: "çok çok yavaş bu … telefonda buna oranla oldukça hızlı").** On a
  first start every book of the repository is new, and Get updates read them all from their raw files, then read the
  chains of 240,739 hadith on this computer. A new book, or a language added to one, now comes from its pack like
  Import all and the phone (chains read and narrators identified by isnady-data): seconds, not minutes. A changed book
  and a book without a pack are still read from their files (core/catalog.py update).
- **The Get updates question scrolls (2026-12-17: "kaydırma çubuğu olsa en fazla 5-6 tane görünse").** The list of
  books shows six rows and a scroll bar, with the count beside the question; Yes and No stay on screen however many
  books there are (gui/sources_page.py ask_with_list).
- **The Default button of the languages tells the order it gives.** Its tip said Arabic first and the others from A to Z;
  since 0.8.29 it is Arabic, Turkish, English, then the others from A to Z, and the tip says so (gui/preferences.py, 15 languages).
- **iy compare A B --json** stopped on a missing import of json; it prints the comparison as JSON again (cli.py
  cmd_compare).

## [0.8.29] — 2026-12-17

- **Arabic, Turkish, English (2026-12-17: "Dil ve arayüzde her zaman Arapça başta olacak! 2. sıra Türkçe ve 3. sıra
  İngilizce").** The interface languages are listed Arabic, Turkish, English, then the others (core/i18n.py
  LANGUAGES); a hadith's texts come Arabic, Turkish, English, then the rest A to Z unless another order was chosen in
  Preferences (core/language.py DEFAULT_ORDER).
- **isnady-data's three places in Data sources (2026-12-17: "kotan-tech github yok! ikinci sırada bayramkotan github,
  üçüncü sırada isnady.net data").** The Repository list opens with isnady-data — Kotan Tech GitHub (default), then
  isnady-data — GitHub (bayramkotan), then isnady-data — isnady.net, the other datasets after them. Each is the same
  catalog read from that place; database.json and packs.json are read at the place chosen, and a file it lacks comes
  from the next (core/repositories.py OWN, own_base; data/fetch.py mirrors puts the place asked for first).
- **Preferences no longer slow (2026-12-17: "çok yavaş … ayarları çekerken bir şey değiştirirken").** A change is
  applied once the changes stop for a third of a second, not at every step; the style sheet is set again only when
  the colours change (3–4 s for every widget, the Preferences window's too), a text size or a voice redraws the page
  in view only; the computer's voices are asked for once, not for each of 34 languages (2.6 s); Data sources is drawn
  when its tab is first opened (1.5 s). Opening Preferences went from about 6 s to 1.4 s here.

## [0.8.28] — 2026-12-17

- **The data from Kotan Tech's GitHub first (2026-12-17: "dosya sunucunu birincil olanı kotan-tech github yap. Çünkü
  isnady.net üzerinde yoğun trafik oluyor").** Every file of isnady-data (database.json, the ready database, packs.json
  and the packs, a book's raw files) is read from kotan-tech/isnady-data on GitHub first, then bayramkotan/isnady-data,
  isnady.net last; a copy that does not answer hands over to the next (data/fetch.py mirrors). database.json and
  packs.json are read at Kotan Tech's (data/ready.py, core/packs.py INFO_URL), and the packs from Kotan Tech's
  release whichever copy of packs.json was read.
- **The Prophet ﷺ at the top of the chain (2026-12-16: "Senette Peygamber sav her zaman yukarıda olsun (default)").**
  Isnad Chains draws the chain from him down to the book; ⇅ beside Random hadith turns it round and is kept
  (view.chain_order: prophet or book).
- **Who gave it to whom (2026-12-16: "Omer ra --> 'dan işitti ---> kişi biraz daha anlaşılır yapılabilir").** Under
  the word of each road a sentence by that word: سمعت "Hz. Ömer b. el-Hattâb (r.a.) söyledi, Alkame b. Vakkâs
  el-Leysî işitti", حدثنا narrated … took it, أخبرنا / أنبأنا informed … took it, قرأت على read it out … listened, كتب
  wrote it, عن and the others passed it on from (gui/chain_widgets.py tell), in every language of the window.
- **Windows: the shortcut opens again after an update from the window (2026-12-16, "Fatal Error in Launcher: Unable
  to create process using pythonww.exe").** pip is run with python.exe, never pythonw.exe beside it, whose name pip's
  launcher maker turned into pythonww.exe (doctor.py console_python). A new shortcut starts pythonw.exe -m isnady, not
  pip's isnady-gui.exe (core/shortcut.py). When the window opens and isnady-gui.exe names pythonww.exe, the shortcuts
  on the desktop and in the Start menu are written anew, and checking the installation offers to install the
  same version again, which writes the launcher anew (Help → Check Installation…).
- **The README brought up to date (2026-12-16: "tüm platformlardaki readme'leri güncel değillerse güncelleyebilir
  miyiz").** The counts are the library's, a hadith being the book's own Arabic text: 43 books, 240,726 hadith
  (Sunni 190,554, Shia 50,172), where it said 240,920, 190,731 and 50,189. The phone app is in closed testing on
  Google Play. The screenshots are taken again from 0.8.27 (tools/make_screenshots.py): the sidebar says isnady in
  Arabic and every count is the new one. A note for Windows on the launcher that an update from the window could
  write with pythonww.exe, and the command that writes it again. js/README.md (npm) follows (tools/sync_readme.py);
  PyPI and npm show it from the next release.

## [0.8.27] — 2026-12-15

- **Read aloud no longer stutters while the window works (2026-12-15: "kasılmalar çok, mesela okurken başka sayfaya
  geçtim, takıldı").** An AI voice made its sentences with Piper's own onnxruntime session, which takes every core
  and keeps its threads spinning while they wait: a page drawn while a sentence was made stalled, and the sound
  device, given half a second of sound at a time, ran dry. The session reads with half the cores (four at most) and
  its threads sleep while they wait (core.voices); the sound device holds two seconds (gui.voice).
- **A release no longer stops at one failed upload.** The desktop build on macOS Intel twice ended with "Failed to
  CreateArtifact: Unable to make request: ENOTFOUND" (0.8.26), GitHub's address not found for a moment, and PyPI, npm
  and the GitHub Release waited for it. The upload of each desktop build is tried once more after 30 seconds
  (.github/workflows/publish.yml).

## [0.8.26] — 2026-12-15

- **Statistics: the library's numbers (2026-12-15: "Bütün kitaplarda bu kadar mı hadis var!? Neden isnady desktop ve
  isnady-rs'nin istatistik kısmını düzeltmedin??").** All books showed 99,263 hadith in 33 books, the books on this
  computer, while the home, isnady-rs, isnady mobile and isnady.net say 240,726 in 43. The figures of All books are
  the library's now — 240,726 hadith in 43 books, Sunni 190,554 in 23, Shia 50,172 in 20 (core.library) — each with
  how many of its books are on this computer ("43 kitabın 33 tanesi bu bilgisayarda"); below them the books not here
  are counted and Data Sources… opens where they are imported, and the measurements that follow are said to be of the
  books that are. A whole road's own figure (All Sunni books, All Shia books) tells the same beside it.

## [0.8.25] — 2026-12-15

- **The same numbers everywhere: the library's (2026-12-15: "Her yerde sayılar eşit olacak. Kaynaklarımız sabit
  biliyorsun. Buradaki hadisler orijinal kitaptaki genellikle Arapça metin değil mi?").** isnady, isnady-rs and
  isnady mobile showed different numbers (99,444 hadith here, 240,739 on the phone, 240,920 on isnady.net): each
  counted what was installed, and counted a hadith with only a translation as one more.
  - **One rule, counted again (core/library.py):** a hadith is one of its book's own text, a hadith with a text in
    the book's Arabic edition (any text for a book with no Arabic edition). A translation brings numbers of its own
    (a hadith split in two, a number the Arabic edition does not have), kept as hadith rows with the translation
    alone; they are not the book's hadith. The books' list, the grades of the home and the statistics count by it.
  - **The library's numbers:** counted once from the ready database of isnady-data by tools/library_counts.py into
    assets/library.json, every book on its own: 43 books, 240,726 hadith (Sunni 23 books, 190,554; Shia 20 books,
    50,172), 17,930 narrators. The status line shows them whatever is installed, and how many of the books are on
    this computer ("43 kitapta 240,726 hadis · 43 kitabın 33 tanesi bu bilgisayarda"); the grades on the home tell
    the library's hadith of the road beside those graded here when some of its books are not. isnady-rs (its
    data/library.json, from tools/gen_tables.py) and isnady mobile 0.4.10 show the same.
- **The reader's voice: a woman's or a man's (2026-12-15: "erkek/kadın ses ayarı olsun").** Preferences → Read aloud
  → The reader's voice: Each language's own, A woman's, A man's (voice.gender). Every language takes its AI voice of
  that kind (its own default when it is one, a downloaded one first, else the clearest), the lists show those, and
  the computer's own voice is one of that kind where it has one (Qt's QVoice tells it). The languages Piper has no
  voice of that kind for are named and keep theirs (Turkish has no woman's voice yet). It takes the place of the
  filter Everyone / Women / Men.
- **"Ses simgesi", not "hoparlör":** the Turkish of the speaker on a hadith card, its chain and each text.

## [0.8.24] — 2026-12-15

- **The interface in 15 languages in full, and voices for them (2026-12-15: "isnady desktopda diğer arayüz
  dillerini yap … sadece Türkçe, İngilizce ve Arapça için sesler var! Arayüz dilleriyle beraber sesleri yap").**
  - **12 new interface languages, every text translated (2,613 each):** Deutsch, Français, Español, Português,
    Русский, Bahasa Indonesia, Bahasa Melayu, اردو, فارسی, বাংলা, Azərbaycan türkcəsi, Oʻzbekcha — Urdu and Persian
    right to left, the whole window mirrored as for Arabic. The terms of the science stay as the scholars say them
    (sahih, hasan, da'if, thiqa, tabaqa, isnad …), in each language's own spelling; "isnady" is not translated; the
    menus keep their shortcut letters. The other 43 languages of the list follow release by release.
  - **AI voices for the interface languages:** Preferences → Read aloud lists, after the languages of the books in
    the library, every interface language Piper speaks — Portuguese, Italian, Dutch, Polish, Czech, Slovak,
    Hungarian, Romanian, Greek, Ukrainian, Serbian, Slovenian, Swedish, Danish, Norwegian, Finnish, Latvian,
    Vietnamese, Hindi, Chinese, Kazakh and Swahili beside the 12 before (34 in all), each with its countries, a
    woman's or a man's voice and a sentence to try (core/voices.py LANGUAGES, SAMPLE, COUNTRIES; gui/voice.py).
    Until an AI voice is chosen they read with the computer's voice (config.py).
  - "skipped N diacritics-free copies" is now two texts, one copy and several, so each language can say it properly
    (data/importers/json_fawazahmed0.py).
  - 47 new words in Turkish and Arabic; the README sections Interface language and Read aloud.

## [0.8.23] — 2026-12-15

- **Read aloud: a speaker for the chain, one for each text, the Arabic first (2026-12-14: "Mealler için ayrı olması
  lazım! Senetleri okumak için bir tane! Arapça hadis olacak önce! Kenarda senet için! … Ayarlar kısmında da
  detaylandırır mısın").**
  - **🔊 Chain** in the head of the card, beside the bookmark star: reads the chain in Arabic as the book gives it
    (each road once), then in the words written under the names, as one sentence in Turkish or English — "Ebû el-Yemân
    bize rivayet etti, Şuayb bize haber verdi, ez-Zührî'den …" (core.isnad.chain_in_words).
  - **A speaker over each text** — the Arabic and each translation, the folded languages too — at the side the text
    starts on, with its language: that text alone, in its language.
  - **The card's speaker reads the Arabic first**, then each translation in the order shown. While it reads, the
    speaker of the text being heard lights up and the page goes to it (Voice.at, SpeakerButton lit by its block).
  - **Preferences → Read aloud → On a hadith card:** the Arabic without its chain (from where the chain ends,
    core.isnad.split_text; default, the chain has its own speaker) or whole; the chain's speaker reads Arabic and the
    card's languages, Arabic only or the card's languages only; the card's speaker reads the chain first too (off);
    the speakers over the texts (on); the page following the reading (on). Settings voice.card.arabic, .chain,
    .chain_first, .speakers, .follow, validated in config.py (VOICE_CHOICES).
  - 19 new words in Turkish and Arabic; the README section Read aloud.

## [0.8.22] — 2026-12-14

- **Read aloud: a woman's or a man's voice, how lively, how deep, and the abbreviations read in full (2026-12-14:
  "Karakteri seçme (kadın-erkek, ton, …) bilmemiz lazım … İfade: sakin / doğal / canlı, Ses perdesi: kalın / ince,
  Hız … (b.)'yi görünce 'be' diye okuyor").** Preferences → Read aloud, each language in two lines:
  - **Whose voice.** Each AI voice says whether it is a woman's or a man's (or how many speakers it has), with its
    country and size; *Show the AI voices of* Everyone, Women or Men narrows the lists.
  - **How it reads:** the speed as before; the expression — very calm, calm, natural, lively, very lively (Piper's
    noise scales: calm reads even and slow, lively with more rise and fall); the pitch, −6 to +6 semitones, deeper
    or higher at the same pace; the volume, 0.5–1.5×. The computer's voice takes the pitch and the volume too.
  - **The silence after each sentence** (AI voices, 0–2 s), beside the silence between the Arabic and each
    translation.
  - **Abbreviations read in full**, on by default: in Turkish *b.* → bin, *bt.* / *bnt.* / *bnti.* / *bint.* →
    binti, *r.a.*, *r.anha*, *s.a.v.*, *a.s.*, *c.c.*, *k.s.*, *rh.*, *Hz.*, *vb.*, *vs.*, *bkz.*, *ö. 256* → vefatı
    256, *h.* / *m.* before a year → hicrî / milâdî; in English *b.* → ibn, *bt.* → bint, *d. 256* → died 256; in
    Indonesian bin and binti; in French ibn and bint. A word that only ends in b. (*Ahab.*) is left as it is.
  - **Your own words**, one a line (*what is written = how it is read*), read in every language but Arabic.
  - Try reads with the voice as it is set. New settings: voice.<Language>.expression, .pitch, .volume,
    voice.sentence_pause, voice.expand, voice.words (`iy config`), validated in config.py.
  - 29 new words in Turkish and Arabic; the README section and its screenshot follow.

## [0.8.21] — 2026-12-13

- **Read aloud with an AI voice, a speaker on each card, and a voice for each language (2026-12-13: "Aman Allah'ım bu
  ses çok kötü! … neden piper'ı eklemedin? Ayarlar altında sesi ne okusun gibi bir ayar … Dinle değil de bir
  sembol, hoparlör ikonu").** The word Listen is now a speaker (🔊) beside the bookmark star, drawn in the theme's
  colours; while it reads its waves light up one after another, and a click stops it.
  - **The AI voice: Piper** (github.com/OHF-Voice/piper1-gpl), a neural voice that runs on the computer itself
    (core/voices.py). Each language of the books has one — Arabic (ClArTTS, recorded from a book of Classical
    Arabic; or Kareem), Turkish, English, Urdu, Bengali, Indonesian, Russian, French, Tamil — and more voices for
    most of them. A voice (60–120 MB, from huggingface.co/rhasspy/piper-voices, checked by its MD5) is downloaded
    once, asked before the first reading of its language, and then reads with no connection; its licence
    (MODEL_CARD) is kept beside it. It reads sentence by sentence in a thread of its own, and the sound is played
    through Qt Multimedia, so the first sentence is heard while the next is made. piper-tts is a dependency now
    (not on 32-bit systems, where onnxruntime has no build); the desktop applications carry it.
  - **Preferences → Read aloud**, a new tab: each language of the library with its voice — an AI voice (and its
    speaker, where a voice was recorded from several people), the computer's own voice, or not read — its speed
    (0.5–2×), Download or Remove, and Try, which reads the first hadith of al-Bukhari with it; every language with
    its AI voice, or with the computer's voice, at once; the silence between the Arabic and each translation; the
    voices folder. The settings are voice.<Language>, voice.<Language>.rate and voice.pause (`iy config`).
  - **Every text read, not only the Arabic.** With the computer's voice, 0.8.20 read the Arabic and stopped:
    speech-dispatcher drops a reading begun from inside its own "ready", so the next text now starts after it.
    The signs of blessing are said in words (ﷺ, (s.a.v.), (r.a.), (pbuh) …), and the tatweel, Quranic pause marks
    and footnote numbers are left out of what is read.
  - 56 new words in Turkish and Arabic; Listen and the old "no voice" message are gone.

## [0.8.20] — 2026-12-13

- **The two marks at the foot of the side bar (2026-12-13: "isnady desktop'ta aşağıda bir yerde isnady logo ve linki
  ve yanına kotan.tech logo ve linki").** Under "version …" the isnady icon with isnady.net and the Kotan Tech mark
  with kotan.tech, each opening its site in the browser; pointing at one says what it is.
- **Read aloud (2026-12-13: "isnady-mobile'daki okumayı desktop'a getirebilir misin?"), as isnady-mobile 0.4.6.**
  Listen on every hadith card reads the texts shown — the Arabic, then each translation — each in its own language
  with the computer's own voice (Qt Text to Speech: SAPI or WinRT on Windows, the system voices on macOS,
  speech-dispatcher on Linux; gui/voice.py). Its Stop, or another card's Listen, stops it. A language with no voice
  on the computer is passed over; when none has one, or the computer has no voice at all, isnady says so (on Linux:
  install speech-dispatcher with espeak-ng). One engine for now; an AI voice is meant to come beside it. Five new
  words in Turkish and Arabic.

## [0.8.19] — 2026-12-13

- **About: the two marks, each with its site (2026-12-13: "About'taki kotan.tech ve isnady.net'i sembolleri ile
  belirt").** Help → About isnady begins with the isnady icon beside "isnady 0.8.19" and a link to isnady.net, and the
  Kotan Tech mark beside "Kotan Tech" and a link to kotan.tech (assets/icons/isnady-mark.png, kotan-tech.png, each with
  its @2x for sharp screens); the rest of the window as before. No new words.

- **The desktop icon with rounded corners (2026-12-13: "ovalsi olması lazımdı").** The phone's square icon stood on
  the desktop as a hard square beside the other applications; the desktop icons (isnady.png, .ico, .icns, and
  isnady-rs's) are now the same şemse in a rounded square with a clear margin, the shape the earlier isnady icon had.
  Google Play keeps the square one: the store rounds it itself.

## [0.8.18] — 2026-12-13

- **One icon everywhere: the phone's (2026-12-13: "şu ikonları değiştirsen? Google Play Console'da da göstersen").**
  The desktop icons (assets/icons and packaging: isnady.png, .ico, .icns) are the icon of isnady on the phone and on
  Google Play — the gilt sixteen-pointed şemse on green with إسنادي — and the Arabic under the wordmark in the side
  bar reads إسنادي, as the icon does. The same in isnady-rs (the window's icons, the shortcut's icons and the side
  bar). A desktop shortcut made before takes the new icon when Tools → Create Desktop Shortcut is used again.

- **Statistics, All books: the total card says it counts hadith (2026-12-13: "bunların hadis olduğunu belirtmiyorsun,
  kafa karışıyor").** The three tiles read "All books / 240,920 / in 43 books", as if 240,920 were books; now each
  label begins with Hadith — "Hadith · All books", "Hadith · Sunni books", "Hadith · Shia books" — the words the page
  already has. The same in isnady-rs's ui/stats.js.

## [0.8.17] — 2026-12-13

- **Statistics, All books: the whole first (2026-12-13: "neden en yukarıya toplam birşey koymadın? Değiştirince
  sanki sayfa aynı gibi duruyor").** With All books chosen every section began with the Sunni road, so the page looked
  as it does with All Sunni books. Now every section begins with a card of three figures: the hadith of all the books
  (240,920 in 43 books), of the Sunni books (190,731 in 23) and of the Shia books (50,189 in 20); the two roads follow
  under their own headings, measured apart as before. Its ⤓ saves the three figures. No new words: the labels are the
  page's own.

## [0.8.16] — 2026-12-13

- **The README brought up to date, on GitHub, PyPI and npm (and crates.io through isnady-rs).** The counts as every
  page now shows them — 43 books (23 Sunni, 20 Shia), 240,920 hadith (190,731 and 50,189), the hadith with a text; the
  five great collections and al-Kashshi's reports in the tables of isnady-data; new sections for sharing a hadith as a
  picture and for isnady on the phone and on isnady.net; the grade pills, the grades of the start page and "Repeated in
  the book" in Search; the seven articles and the diagrams of Learn; the roadmap. The screenshots taken again on the
  ready database (search, chains Sunni and Shia, narrators, books, scholars, Sira, written sources, Learn, statistics),
  and new ones: share.png, share-chain.png and learn-diagram.png. Nothing of the program changed.

## [0.8.15] — 2026-12-13

- **The same hadith everywhere: a number with no text is not counted (Bayram, 2026-12-13: "boş kartlar sayılmasın";
  the home page's grades said 190,854 + 50,189 = 241,043 while the sidebar said 240,920).** The grades of the hadith
  (Search's home page, `iy grades`) and the Statistics' corpus count only the hadith that have a text, as the sidebar
  always has: the 123 numbers the source keeps with no text in any language (their words in the hadith before them)
  are left out. The kept counts and statistics are counted again (grade-counts-2, isnady-corpus-4).

## [0.8.14] — 2026-12-13

- **Share a hadith as a picture (SHARE; Bayram, 2026-12-12: "İsnady paylaş butonu olsun ama şirin birşey, whatsapp
  sosyal medya da paylaşabilsin ama profesyonel bir şekilde"; 2026-12-13: the phone's share in the desktop too).** A
  card's Share (and Share as a picture… on its right-click menu) opens gui/share_dialog.py: the hadith, its chain or an
  invitation to isnady drawn on a card in every size a platform asks for — square, portrait 4:5, story 9:16, wide 16:9,
  link 1.91:1 and pin 2:3 — over one of thirteen backgrounds drawn here from a seed (dawn over the mountains, a night
  of domes, the sea, tulips, blossom, dunes, a misty valley; girih, Iznik tile, zellige, rosettes, emerald, plain; no
  living being). The hadith whole, without its chain, or only the words the reader marks; Arabic and translation, or
  one of them, in the translation chosen; its grade as a coloured pill, the source and the isnady mark. Save the
  picture… writes a PNG, Copy the picture puts it on the clipboard (pasted straight into WhatsApp, Telegram or X), Copy
  the text gives the words with the link. Help → Share isnady… draws the invitation. gui/share_card.py draws the cards
  of isnady-mobile's and isnady-rs's ui/share.js line for line with QPainter, the same seed giving the same picture;
  Newsreader and Public Sans are bundled for them (SIL OFL).
- **"Tekrar:" with its numbers (TEKRAR).** The Turkish al-Bukhari ends 743 hadith with a bare "Tekrar:", the numbers
  after it lost in the source. assets/repeats.json holds where 3,442 of al-Bukhari's hadith come again in the book,
  read from the Bengali edition of the same book (isnady-mobile 0.4.2); a card shows "Repeated in the book: 4407 4606
  7268", each number opening that hadith in its book, and the bare word is left out. The text of the book is not
  changed.
- **No empty cards in a book (since the push of 2026-12-13).** A number the source keeps with no text in any language
  (Tirmidhi 455: its words are in the hadith before it) is not drawn as an empty card; a hadith only in a language not
  ticked (Tirmidhi 457 in Turkish) shows that text.

## [0.8.13] — 2026-12-12

- **Learn: why there is no Islam without the Prophet and his hadith (LEARN-SUNNAH; Bayram, 2026-12-12: "peygambersiz
  kuran olmaz (hadisle ve kuranla aciklama)").** A new first article answers it from the Qur'an and the hadith: the
  verses that bind obedience to the Prophet to obedience to God, the prayer, the zakat, the fast and the pilgrimage that
  the Qur'an commands and the Sunnah shows, the hadith of the couch (Abu Dawud 4604, al-Tirmidhi 2664, Ibn Majah 12),
  the companions' practice and al-Shafi'i's al-Risala. Its diagram: what the Sunnah does to the Qur'an — it explains,
  details, restricts and adds.
- **Learn: how the hadith were kept, by memory and by writing side by side (LEARN-PRESERVE; "Hadisler ozellike sahih
  hadis kuran gibi sozlu ve yazili olarak korunmustur. Bunun tarihi surecini gorsel olarak").** A new article follows
  both roads from the Prophet's time to the six books: the companions' pages (Abd Allah ibn Amr's al-Sahifa
  al-Sadiqa, Ali's page, the letters on alms), Umar ibn Abd al-Aziz's order, al-Zuhri, the muwatta' and musnad books,
  al-Bukhari's and Muslim's sahih books — set against the Qur'an's own road in a timeline of three lanes and six eras.
- **Learn: the kinds of hadith in diagrams (LEARN-KINDS; "Oklar ve sekillerle hadis cesitlerini guzelce
  anlatabiliriz").** A new article with four diagrams: by the number of narrators (mutawatir, mashhur, aziz, gharib),
  the five gates of a sahih hadith with the grade a hadith falls to at each, by whom the words end (marfu', mawquf,
  maqtu', qudsi) and where a chain breaks (mu'allaq, mursal, munqati', mu'dal, mudallas) beside a whole chain.
- **Diagrams in Learn.** articles.json has a "diagrams" table and a section's block may be "diagram:<id>": a tree, a
  flow with its failing grades, lanes of a timeline, or chains with their gaps. gui/learn_diagram.py draws them with
  the app's colours, right to left in Arabic; `iy learn <id>` prints them as text (learn_history.diagram_lines).

## [0.8.12] — 2026-12-11

- **Books as prepared packs (PACKS; Bayram, 2026-12-11: "default olarak işlenmiş bilgi olsun, tabi ayarlar altında
  olsun, kullanıcı mobile'daki gibi değiştirebilsin").** A hadith book of isnady-data now comes as the pack
  tools/build_packs.py cut from the ready database: its chains already split and its narrators already identified on
  the publisher's computer. This computer only adds the rows — Sahih al-Bukhari with its Turkish translation in 4
  seconds instead of minutes. Settings → Data sources → How the books come: Prepared packs (fast), the default, or
  Raw books, read on this computer, as before (`iy config set sources.fetch raw`). core.packs: an empty database, or
  one made from packs of the same date, takes the rows with their own ids; a database read here from raw files gets
  them matched by key (sources, narrators, books, hadith by book and number, translations by source and key) under
  its own ids, the chains only for hadith that have none. When the narrators would be found otherwise here (another
  matcher, the guesses on, rules of one's own, a narrator this database lacks) the new chains' narrators are looked
  for here. A book of another repository, your own file, a translation not packed or a book update is read from its
  files as before; after that the database no longer has the packs' ids (core_meta pack_build goes) and later packs
  are matched by key. Import all, a single book and Add a language to every book all use the packs.
- **publish_database warns about missing translations:** the translations the catalog offers that the database
  lacks are listed, with the `iy catalog languages add …` that brings them, since the packs carry only what the
  database has.
- **Kotan Tech as the author:** LICENSE, the package's author and the About window name Kotan Tech (Bayram, 2026-12-11:
  "Kotan Tech olsun"). Eight new words, and the About line, in the 26 languages of the interface.

- **Packs: the ready database cut into one pack for the narrators, one for each book and one for each translation
  (tools/build_packs.py; Bayram, 2026-12-11: "o işlenmiş data serverda olsa her bir kitap için ve topyekûn toplam
  için ayrı bir data (işlenmiş), sonra bunları çeksek hızlıca?").** A book downloaded on its own was read where it
  arrived — its chains split into narrators, each looked for among 17,930 — which took minutes on a phone. Now it
  is read once, where isnady-data is published: `tools/publish_database.py` cuts the database it publishes into
  pack-core.zip (every source, the narrators, the rijal works, the Sira and the Sahifa), pack-<book>.zip (a book's
  hadith, Arabic, chapters, chains with their narrators, grades) and pack-<book>-<language>.zip (one translation),
  each a pack.db with the rows and their ids as they are in the ready database of the same date (core_meta
  "pack_build"), and packs.json naming each with its size and sha256. A pack is added with INSERT OR IGNORE, table
  by table, the foreign keys checked at the end; the search index is the app's. Before anything is zipped the packs
  are put together again and compared with the database, table by table and key by key (all of them, and a book on
  its own). On the ready database of 2026-12-10: 95 packs, 128 MB in all (the ready database is 600 MB, because it
  carries its search index), every book added in a second on the computer.
- **isnady.net carries the packs too:** `tools/mirror_isnady_net.sh` (run on the server) keeps the ready database
  and every pack in public_html/data, each checked against its sha256, with packs.json pointing at them.

## [0.8.11] — 2026-12-11

- **The grade at the head of every hadith (GR-HEAD; Bayram, 2026-12-10: "Zayıf hadis aradım, çıkanlardan baktım
  sahih duruyordu? … Hadisin başında sahih, hasen … olduğu belirtilsin … desktop edition'da da aynı strateji
  olacak").** Each card — Search, Books, Companions, Written sources — begins with what its graders said: one pill per
  grade of its road's scale, the soundest first, in the colours of the Statistics page, with "the graders differ"
  when they gave more than one grade, "sahih by its compiler's condition" on al-Bukhari's and Muslim's own, and
  "Imami scale" on the Shia books. Each grader's own words stay under the chain. `core.grades.verdict`,
  `verdict_label`; `iy search` prints a "grade:" line under each hadith.
- **A grade chosen is the grade the graders give it.** A search for da'if found every hadith one grader called da'if,
  also the 6,104 Sunni hadith another grader called sahih or hasan. Now every grade a hadith was given must be among
  those chosen (`SearchQuery.every_grader` is True by default); "Also the hadith the graders differ on" in the Grade
  list (`iy search --differ`, `iy export --differ`) brings those back. `--every-grader` stays for old scripts.
- **How many hadith of each grade.** The Search page's start shows, for the Sunni books and for the Shia books on the
  Imami scale, how many hadith are sahih, hasan, da'if …, how many the graders differ on and how many are not graded,
  in a bar and in numbers with their share (`core.grades.counts`, kept while the database is unchanged).
- **PyPI and npm only from bayramkotan/isnady.** The release workflow publishes only there; the Kotan Tech mirror
  builds the applications and makes its own GitHub Release, and publishes nothing.

## [0.8.10] — 2026-12-05

- **al-Hakim's "he told it to us" (isnady-isnad-22; Bayram, 2026-12-05: "todo'da ne varsa hepsini çöz").** A word of
  hearing with "it" — "فحدثناه", "أخبرناه", "فأخبرناه", "أخبرنيه", "أنبأناه" — is a word of hearing, no longer read
  into the name of the man after it ("فحدثناه علي بن حمشاذ" was one narrator): 313 links of al-Mustadrak, and the
  few such words in the Musnad, Muslim, al-Nasa'i, Ibn Majah, al-Darimi and Ibn Khuzayma's Sahih. Where al-Hakim
  begins "كما حدثناه …" the chain begins at the word of hearing; 122 of his hadith that had no chain read have one.
- **Two roads meeting at "بن X".** "عن بن عجلان" (ibn written without its alif, as the OpenITI texts write it) is the
  same man as "محمد بن عجلان" where a second road joins ("وحدثنا أبو بكر بن إسحاق …"), so each road is drawn whole
  from the compiler's teacher, not grafted onto the first.
- **al-Kafi's "عنه" where the road is the same.** "محمد بن يحيى عن أحمد بن محمد …", then "عنه عن أحمد بن محمد …": the
  next man is the second man of the chain before, written as there, so "عنه" is the man that chain began with and is
  drawn with his name (the word kept as the transmission). Anywhere else — another next man ("عنه عن ابن محبوب"), a
  chain before beginning with a group, another chapter — "عنه" stays as written: whom it means is not said.
- The books where these are written are read again on the first start (al-Mustadrak, the five great collections,
  the Musnad, Muslim, al-Nasa'i, Ibn Majah, al-Darimi, al-Kafi); the others are not.

## [0.8.9] — 2026-12-04

- **Five great collections in isnady-data (Bayram, 2026-12-04: "isnady'nin 10 büyük problemini çöz").** From the
  OpenITI corpus, Arabic, numbered as their editions number them, nothing of their text changed: al-Bayhaqi's
  al-Sunan al-Kubra (22,008 hadith), Ibn Abi Shayba's al-Musannaf (37,862), 'Abd al-Razzaq's al-Musannaf (21,056),
  Ibn Khuzayma's Sahih (3,069, under his long chapter headings) and al-Tabarani's al-Mu'jam al-Kabir (22,051, each
  Companion's hadith under his name; its lost volumes 13-16 and 21 are not there). Catalog → Hadith.
- **Their words of hearing as they write them (isnady-isnad-21).** "نا" for حدثنا, "أنا" for أخبرنا, "أنبأ" for أنبأنا —
  read in al-Mustadrak and these five only (elsewhere "أنا" is "I": "دخلت أنا ومسروق"). Ibn Khuzayma's chains, cut at
  the first "نا" before, are read whole; al-Mustadrak is read again on the first start.
- **The men at the head of their copies.** In Ibn Abi Shayba's Musannaf "حدثنا أبو بكر" is Ibn Abi Shayba himself; in
  Ibn Khuzayma's Sahih "أخبرنا أبو طاهر" is his grandson who transmits the book, no longer taken for another Abu
  Tahir of the Taqrib.
- **Two books side by side.** `iy compare A B` and Statistics → Two books: their hadith, the chains read, narrators a
  chain on average, the links naming a known narrator, the chains reaching the Prophet ﷺ, their narrators, and the
  narrators they share — those most often in both first (`core/compare.py`).
- **The isnad tree.** `iy isnad-tree BOOK NUMBER [-o FILE]` and Isnad Chains → Save the isnad tree (SVG)…: the chains
  of a hadith and of its other narrations of the same text as one tree from the top — the Prophet ﷺ, the Companion,
  each narrator down to the book and its number — branching where they part, a narrator not identified dashed
  (`core/isnad_tree.py`).
- **Scholars:** al-Hakim (his own words on al-Mustadrak's hadith are his grades), al-Bayhaqi, Ibn Abi Shayba, 'Abd
  al-Razzaq, Ibn Khuzayma and al-Tabarani, each with his book.
- **"بن عباس" is Ibn 'Abbas.** A name that begins with "ابن" written without its alif, as these books write it, reads
  "İbn Abbâs" / "Ibn Abbas", no longer "B. Abbas"; "أبو طاهر" is "Abu Tahir".

- **Seyyid lineages proven by the archives' documents (SEY1; Bayram, 2026-11-28: "Bu çok önemli ---> seyyid
  şecereleri ---> Osmanlı arşivinden ispatla koyabilsin online olarak!!!!").** A lineage (format isnady-seyyid-1)
  runs from a seyyid up, person by person, to al-Hasan or al-Husayn, where the Quraysh tree takes it on to 'Ali,
  Fatima and the Prophet ﷺ. Each link carries the documents that prove it; a document proves it only when it can be
  found again — its archive and its place there (the Ottoman Archive's fond, dosya and gömlek, or a register and its
  page) or its picture. A link with no such document is a claim and is drawn dashed, never as proven; a lineage
  reaches the Prophet ﷺ by documents only when every link is proven (`core/seyyid.py`).
  - **isnady.net/seyyid**: anyone adds a lineage with its documents (their pictures uploaded or linked); it waits
    until it is looked at (/seyyid/review, a password set with `web/deploy/seyyid_password.sh`) and is then
    published, on the site and at /seyyid/export.json. Sent with a token, a hidden trap field and five a day from
    one address; the pictures are checked by their content, served only once published; e-mail never published.
  - **Genealogies → Seyyid lineages**: the published lineages under the Prophet ﷺ, Fatima, al-Hasan and al-Husayn,
    a proven link green, a claim gold and dashed; a person's box shows his documents (where, when, what kind, the
    picture); "Download the approved lineages from isnady.net".
  - **`iy seyyid`** (list), `iy seyyid show ID|NAME`, `iy seyyid check FILE` (a lineage file read and checked),
    `iy seyyid update` (isnady.net's export downloaded).
- isnady.net 0.0.3: the Seyyid lineages pages in the menu.
- **Seyyid lineages closed for now** (Bayram, 2026-12-03: "seyyid şecereleri şimdilik kapalı kalsın. Ben ne zaman
  açalım dersem açarız"): `core.seyyid.OPEN = False` — no Genealogies view, `iy seyyid` says they are not open yet and
  is out of the help; isnady.net 0.0.4 answers /seyyid as a missing page and leaves it out of the menu until the file
  `isnady-db/seyyid/open` exists on the server. Everything stays in the code, ready to be opened.

## [0.8.8] — 2026-12-02

- **Gharib, aziz, mashhur — and mutawatir where a scholar said it (Bayram, 2026-12-02: "büyük problemlerin hepsini
  çöz").** A hadith's roads are counted as Ibn Hajar divides them in Nukhbat al-fikar: its chains and those of its other
  narrations in the imported books (the takhrij, `iy ai build`), each read from its top — the Companion, or the Imam —
  down as far as its narrators are identified; at each place every counted chain reaches, the different narrators are
  counted, and the fewest gives the division: one alone at some place, gharib; never fewer than two, aziz; more than two
  at every place, mashhur (`core/turuq.py`, isnady-turuq-1). Tawatur is not a number, and isnady does not count it into
  being: a hadith is called mutawatir only where Muhammad b. Ja'far al-Kattani's Nazm al-mutanathir names it, his words
  found in its text (`assets/sources/mutanathir.json`, 306 entries, 228 with the words of a hadith, from the OpenITI
  text; `tools/build_mutanathir.py`). The Isnad Chains page has a card "The number of its roads"; `iy turuq BOOK
  [NUMBER]`. On the full isnady-data, al-Bukhari: 6,453 of 7,590 hadith counted — 5,192 gharib, 826 aziz, 435 mashhur —
  and 234 named by al-Kattani. What is counted is only what the imported books and the identified narrators show.
- **al-Hakim's al-Mustadrak in isnady-data.** 8,855 hadith in Arabic, from the OpenITI corpus ('Ata's edition), its
  chapters and numbers as the edition has them; al-Hakim's own word on a hadith ("هذا حديث صحيح على شرط الشيخين ولم
  يخرجاه") kept in its text and as its grade (4,592 hadith). Its chains are read as the other Sunni books' (10,472
  chains read; the men of al-Hakim's own generation are mostly not in the Taqrib). `tools/build_data_repo.py
  --openiti-hadith DIR --only mustadrak` writes it and its entry in the catalog.
- **Chains read further (isnady-isnad-20).** "قال عبد الله وسمعته أنا من ابن أبي شيبة" in the Musnad — Abd Allah b. Ahmad
  heard it from the teacher too — is an aside whatever the name after "من" (20 chains of the Musnad kept a whole
  sentence as a name), and a name ends before "بلغه" ("مالك بلغه", "ابن عمر بلغه": 6 of the Mishkat). An older
  database reads only the Musnad and the Mishkat again.

## [0.8.7] — 2026-12-01

- **"عنه" at the head of al-Tusi's chains (Bayram, 2026-12-01: "sana bırakıyorum").** al-Tusi copies a man's book
  hadith after hadith: "الحسين بن سعيد عن …", then "عنه عن …" / "وعنه عن …" — from him, the man the hadith before began
  with. That link is now drawn with his name, and his Mashyakha road after it (isnady-isnad-19; in the same chapter
  only, never from a group such as "عدة من أصحابنا", not in al-Kafi, where after "عدة من أصحابنا عن أحمد بن محمد" the
  word does not say which man). al-Tahdhib, al-Istibsar and al-Tusi's Kitab al-Ghayba: 5,109 such links named; on the
  full isnady-data with the guesses off, the Shia links identified go from 59.2 to 61.8 percent (al-Tahdhib 55,093 of
  85,535, al-Istibsar 25,028 of 37,411). An older database reads only al-Tusi's three books again.
- **Companions known by their kunya in al-Isaba and Usd al-Ghaba.** A Companion the Taqrib names by his kunya ("أبو
  هريرة الدوسي", "أبو حميد الساعدي") is tied to the entry that begins with that kunya, when the book has one such entry
  only and the Taqrib one such Companion only, the Taqrib's nisba in the entry's first words when it gives one
  (`tools/build_companions.py`): al-Isaba 190 → 211 Companions, Usd al-Ghaba 202 → 233. Abu Dharr, with two entries in
  al-Isaba, is not tied there.
- **Chapter headings of al-Tahdhib and al-Istibsar without the text the corpus left on them.** The OpenITI files put
  al-Mufid's words, al-Tusi's own, Qur'an verses, ziyarat and even chains on the heading line of a chapter ("باب زكاة
  الخيل علي بن الحسن بن فضال عن …"); isnady-data's two books are read again (`tools/build_data_repo.py`): the marks of
  the page and the manuscript no longer hide "قال الشيخ" ("قال ms0017 الشيخ"), a number before the chapter's name no
  longer hides the words after it, and "قال الله تعالى", "يدل على ذلك", "اختلف أصحابنا", "فإذا أردت" or a man with his
  father followed by "عن" begin the text. 15 headings of al-Tahdhib and 13 of al-Istibsar are their chapter's name
  again; their words are the chapter's first item (al-Tahdhib 13,927 → 13,932 items, al-Istibsar 5,506 → 5,514, no
  number moved, no word lost). A heading whose OCR lost the chain's beginning ("جعفر ع قال:") stays as it is.

## [0.8.6] — 2026-11-29

- **al-Isaba and Usd al-Ghaba (the TODO).** A Companion's life card shows, beside al-Dhahabi's Siyar, his
  entries in Ibn Hajar's *al-Isaba fi Tamyiz al-Sahaba* (12,303 entries) and Ibn al-Athir's *Usd al-Ghaba* (7,715), in
  their authors' own words, downloaded once on request (`iy life NAME --source`): 190 and 202 Companions of the Taqrib,
  tied by `tools/build_companions.py` (assets/sources/isaba.json, usd.json) — his name and his father's as the Taqrib
  gives them, the entry's nasab the same as far as both go, one entry and one Companion only, the nisba too when the two
  give no more than the man and his father; a man known by his kunya alone is left out. isnady-data keeps both works
  (`tabaqat/sunni/`), readable in Books like the Siyar.
- **The common link over a whole book.** `iy common-link BOOK`, without a number: of the book's hadith with another
  narration of the same text, how many have two chains or more read and identified at their top, how many of those a
  common link (madar), and the narrators most often the common link (al-Faqih: 124 of 266, al-Hasan b. Mahbub first).
- **Names in Latin letters.** "الشيخ" is "al-Shaykh" (eş-Şeyh), "ابن" inside a name "b." ("الحسين ابن سعيد" al-Husayn
  b. Sa'id) and at its head "Ibn" (İbn Ebî Umeyr), and the words of al-Tusi's roads are in the word list (Qulawayh,
  'Abdun, al-Tal'ukbari …): no more "al-Shikh", "Abn Sa'id".
- **al-Ghada'iri at the head of al-Tusi's roads.** "الحسين بن عبيد الله" there is al-Husayn b. 'Ubayd Allah
  al-Ghada'iri: of the men of that name al-Tusi says of him alone, in his Rijal, "سمعنا منه وأجاز لنا بجميع رواياته"
  (traditions.COMPILER_TEACHERS); Ibn Abi Jid has no entry in the rijal works and stays unidentified. The narrators are
  identified again (isnady-narrators-24): on the full isnady-data with the guesses off, al-Tahdhib 58.2 percent of its
  links identified (44,626), al-Istibsar 63.4 (22,090); in all 482,254 of 888,959 links.

- **al-Tusi's roads from his Mashyakha (Bayram, 2026-11-29: "Tusi nin Mesyehasini nereden bulacagiz??????").** al-Tusi
  begins most hadith of *al-Tahdhib* and *al-Istibsar* with the man he took them from ("محمد بن يعقوب عن …", "الحسين
  بن سعيد عن …") and gives his own road to each of them at the end of the book. isnady-data's two books are their
  hadith alone, so his Mashyakha is read from the printed edition (al-Tahdhib with the Sharh al-Mashyakha of Hasan
  al-Musawi al-Kharsan, al-Istibsar volume 4 pages 305-343, as lib.eshia.ir gives them): his own words alone, kept in
  `assets/sources/mashyakha.json` (`tools/build_mashyakha.py`). His road is drawn at the head of the chain as
  al-Saduq's in al-Faqih: "رويته عن" at its first link; the book's text is not changed.
- **How his Mashyakha is read.** "فقد أخبرني به فلان عن …" is a road as "فقد رويته عن …"; "بهذه الأسانيد عن محمد بن
  يعقوب عن علي بن إبراهيم" is his road to al-Kulayni and then the men he names; "… عن فلان عنه" ends at the man
  himself; when his first road stops short of the man ("… عن أبيه محمد بن الحسن بن الوليد") his next road that names
  him is taken ("وأخبرني به أيضا أبو الحسين بن أبي جيد … عن الحسين بن سعيد"); "ومن جملة ما ذكرته عن فلان ما رويته …"
  (a road to some of his hadith, not saying which) is left out; a road given for one man from another ("محمد بن
  إسماعيل عن الفضل بن شاذان") is drawn only on a chain that names both. "محمد ابن يعقوب" is "محمد بن يعقوب": with
  that, seven more of al-Saduq's roads in al-Faqih are read.
- **al-Mufid and Ibn Abdun as al-Tusi names them in his roads** ("الشيخ المفيد أبو عبد الله محمد بن محمد بن النعمان",
  "الشيخ أبو عبد الله محمد بن النعمان", "أحمد بن عبدون المعروف بابن الحاشر") are his own teachers at the head of the
  road (traditions.COMPILER_TEACHERS). The chains of the three books are read again (isnady-isnad-18) and the
  narrators identified again (isnady-narrators-23). On the full isnady-data with the guesses off: al-Tahdhib 57.6
  percent of its links identified (44,139; 30,097 before), al-Istibsar 62.6 (21,803; 13,072 before); in all 481,480 of
  888,959 links (459,778 before).

- **isnady-data keeps al-Tusi's Mashyakha (Bayram, 2026-11-29: "isnady-data yi düzenli tut!").** His text is now
  beside each of his two books, `hadith/shia/tahdhib_al_ahkam_al_shaykh_al_tusi/mashyakha.json` and
  `hadith/shia/al_istibsar_al_shaykh_al_tusi/mashyakha.json` (`isnady-mashyakha/1`: the book, the title, the edition,
  its pages and al-Tusi's words), and isnady's copy is made from there (`tools/build_mashyakha.py PAGES ISNADY_DATA`,
  or `--from-data ISNADY_DATA`); the text is the same, so are the roads. The catalog says so in the two books'
  descriptions and carries their new fingerprints (Get updates offers the two books once). The catalog shipped with
  isnady is isnady-data's again: it had not had al-Faqih, al-Tahdhib, al-Istibsar, al-Kashshi's reports and al-Tusi's
  Rijal and Fihrist.
- **The READMEs.** isnady-data's README is written again by `build_data_repo.py` as it stands (the Four Books, the Shia
  rijal works and their credits were only in the hand-edited copy), with the Mashyakha, its format and its credit;
  isnady's README names the compiler's own road among the two roads, the example `iy chain istibsar 1:1004`, the
  credits of OpenITI and lib.eshia.ir, and a roadmap without what is done (the Four Books, the Shia rijal works side by
  side). The parity tests run before every release, not on every push, as the READMEs now say.

## [0.8.5] — 2026-11-29

- **al-Saduq's father and al-Tusi's shaykh identified (Bayram, 2026-11-29: "baba sabit … kesin olduğuna inanıyorsan
  sana bırakıyorum").** In *al-Faqih* the "أبي" that heads al-Saduq's roads from his Mashyakha is his father, 'Ali b.
  al-Husayn b. Musa b. Babawayh (al-Najashi 684), as in al-Saduq's other books since 0.7.6: al-Saduq names himself
  at the head of the Mashyakha. In *al-Tahdhib* and *al-Istibsar* "أخبرني الشيخ أيده الله" ("رحمه الله"; "الشيخ أبو
  عبد الله") at the head of al-Tusi's chains is al-Mufid (al-Najashi 1067), his teacher, on whose *al-Muqni'a* the
  Tahdhib is built. Both are the compilers' own teachers at the head of their chains (traditions.COMPILER_TEACHERS),
  not a guess; al-Kulayni's teachers after "محمد بن يعقوب", which could be several, are left as they are. The
  narrators are identified again (isnady-narrators-22).

## [0.8.4] — 2026-11-29

- **Home on the Isnad Chains page (Bayram, 2026-11-29: "isnad chain de neden bir home butonu eklemedin?").** A
  "⌂ Home" button beside the book list goes back from a chain shown to the overview of every book's chains.
- **The same name in the other Shia rijal works, side by side (SR4).** A Shia narrator's page shows, under what his
  own critic says, the entries of al-Najashi, al-Tusi's Rijal and Fihrist and al-Kashshi that bear his name — the man
  and his father, and his grandfather when both entries give him — each with its own words; `iy narrator NAME
  --limit 1` prints them too. isnady's match by name, not the works' words: no narrator of a chain is identified by
  it; an entry another man of the same work (of a different name) also bears is left out.
- **al-Kashshi's reports read as chains.** isnady-data gains *Ikhtiyar Ma'rifat al-Rijal (its reports)* (key
  `kashshi`): the 1,162 numbered reports of al-Kashshi's book of men, from the same OpenITI file as the rijal work,
  each under the man it is about. Its chains are read the Shia way and their narrators identified like any Shia
  book's; al-Kashshi is among the Hadith Scholars, the compiler of the book.
- **A narrator's entry in al-Dhahabi's Siyar (BIO2b).** The life card of a narrator of the Taqrib shows his entry in
  the *Siyar A'lam al-Nubala'*, in al-Dhahabi's own words on request, for 800 narrators tied by the rule already
  used for the huffaz: the name and the father (and grandfather) as the entry gives them, the years of death within
  three years (ten with the grandfather), one candidate only (tools/build_siyar.py; nothing else guessed).
- **The common link (ST7-L).** For a hadith whose other narrations the takhrij has found (`iy ai build`), the Isnad
  Chains page and `iy common-link BOOK NUMBER` show where their chains meet: the common link (madar) — the narrator
  every chain passes through and below whom they part —, the single strand above him and the partial common links
  (two chains or more, two students or more). Counted from the chains as read and identified; no judgment drawn.

## [0.8.3] — 2026-11-28

- **al-Saduq's roads from his Mashyakha (Bayram, 2026-11-28: "Meşyeha").** In *al-Faqih* al-Saduq names only the
  man he took a hadith from ("وروى حريز عن أبي عبد الله"); at the end of the book, in his Mashyakha, he gives his own
  road to each of them ("وما كان فيه عن حريز بن عبد الله فقد رويته عن أبي … عن حريز"). The chain of such a hadith is
  now drawn whole from his words: his road (the first he gives; "بهذا الإسناد" as far as the man), then the hadith's own
  links, the man named in both once. The book's text is not changed; the first link of the road says "رويته عن" (his
  own road), and the chain begins with al-Saduq. The man is taken to be the one of the Mashyakha only when one man of
  it bears his name (all the words of the shorter name in the longer, in order, the first word the same: "عمار
  الساباطي" is "عمار بن موسى الساباطي"); "حماد" alone, who could be two men, is left as it is. 317 roads read; on
  isnady-data 2,249 of al-Faqih's 3,892 chains drawn whole, 66.6% of its links identified (57.6% before). No way of
  identifying a narrator was added. Chains read again: al-Faqih's only (isnady-isnad-17). al-Tusi's Mashyakha of
  *al-Tahdhib* and *al-Istibsar* is not in the OpenITI copies.
- **Each book once (Bayram, 2026-11-28: "Sahih Buhari'nin sadece bir tane kopyası olması lazım").** A second edition
  of a book isnady-data already has (Sahih al-Bukhari of the LK corpus, of Open Hadith Data, of sunnah.com …: key
  `bukhari-lk`, `bukhari-ohd`) is off until switched on in Settings → Books (`books.enabled`): it is left out of
  searches, book lists, the chains overview, statistics and the count at the foot of the window, and stays in the
  database. Two books of one name keep their compiler in English: "al-Amali — al-Saduq" and "al-Amali — al-Mufid",
  "Kitab al-Ghayba — al-Nu'mani" and "Kitab al-Ghayba — al-Tusi".

## [0.8.2] — 2026-11-24

- **The rest of the Four Books (Bayram, 2026-11-24: "Kütüb-i Erbaa kalanı").** al-Saduq's *Man La Yahduruhu
  al-Faqih* (4 volumes) and al-Tusi's *Tahdhib al-Ahkam* (10 volumes) and *al-Istibsar* (4 volumes) in isnady-data
  and its catalog, beside al-Kafi. thaqalayn.net does not have them, so they are read from the OpenITI corpus
  (Shia001149, Shia001161, Shia001157), in Arabic: 5,872, 13,808 and 5,484 hadith, in 711, 341 and 908 chapters.
  `tools/build_data_repo.py --openiti-hadith DIR` makes them.
- **Nothing of the text is changed.** Only the corpus's page and manuscript marks and the edition's footnote numbers
  ("(3)": the footnotes are not in the file) are taken out, and a paragraph the corpus begins after a page mark joins
  the sentence it goes on. Each hadith keeps the edition's number: al-Faqih through the book (1 … 5920), al-Tahdhib
  by volume ("3:1046"), al-Istibsar by volume in the order of the edition (its file keeps only the numbers within a
  chapter); a number misread in the file ("88" for 188) is the next one. The words of al-Saduq, al-Mufid and al-Tusi
  stay where they stand: after a hadith with it, before a chapter's first hadith as an item of their own, numbered
  after the hadith before them ("12.1") — al-Saduq's Mashyakha is the last item of al-Faqih.
- **Their chains (isnady-isnad-16).** al-Saduq names only the man he took a hadith from: "وروى حريز عن أبي عبد الله
  (ع)" is now the chain Hariz → Imam al-Sadiq (it was one name, "وروى حريز"); "وسأل محمد بن مسلم أبا جعفر (ع)" is
  Muhammad b. Muslim → Imam al-Baqir; "وفي رواية السكوني" names al-Sakuni; "وروي عن …" and "وروي أن …" name no
  one. al-Tusi's "فأما ما رواه محمد بن يعقوب عن …", "والذي يدل على ذلك ما رواه …" and "ما أخبرني به الشيخ أيده
  الله عن …" begin the chain at the man named. The same words in the other Shia books are read the same way
  (al-Kafi's "ورواه محمد بن يحيى", al-Tusi's Ghayba "وروى سعد بن عبد الله").
- **On the full isnady-data, guesses off:** al-Faqih 57.6% of its links identified (21.9% before these chains were
  read), al-Tahdhib 50.9%, al-Istibsar 54.1% (al-Kafi 61.9%); with the guesses 68.6%, 72.9% and 75.9%. In all,
  448,383 of 847,403 links. In the books already here 63 more links are identified and 5 lost (a father read through
  the old, wrong first link). No way of identifying was added: who "الشيخ" is at the head of al-Tusi's chains
  (al-Mufid), al-Kulayni's teachers after "محمد بن يعقوب", and the roads of the two Mashyakhas wait for that decision.

## [0.8.1] — 2026-11-23

- **al-Kashshi's book of men, the third pillar of Imami rijal (Bayram, 2026-11-23: "Keşşî ricâli").** al-Tusi's
  selection from al-Kashshi, *Ikhtiyar Ma'rifat al-Rijal* (OpenITI, Shia002932), in isnady-data and in the catalog
  beside al-Najashi and al-Tusi (format `kashshi`): 431 sections, each with the reports about the men its heading
  names, numbered through the book (1 … 1151), readable in Books; 498 men, each with the reports as al-Kashshi's
  words on his page. al-Kashshi gives reports, not a grade: no rank is read from them.
- **The men are read from the heading as it is written, nothing added:** the heading without "في" / "ما روى في", up
  to a word that begins to describe ("وهو", "صاحب", "أيضا" …) or a comma; several men joined by "و" one by one ("وهب"
  is a name, and after "بن", "أبي" or "عبد" a word in و belongs to the name: "عامر بن واثلة"); each up to a word that
  names a kinsman instead ("ابنه", "أخيه", "ابني" …). A heading about a group (the Zaydiyya, the Waqifa, "بنو ذودان",
  "تسمية الفقهاء") names no one; an empty heading after the end of a part continues the man before it.
- **The Shia chains read with it, last:** a name is looked up in al-Najashi, then al-Tusi's Fihrist, then his Rijal,
  then al-Kashshi; and only a heading that gives a man with his father ("زرارة بن أعين", "أبى الجارود زياد بن
  المنذر") names a chain's man — a bare heading ("عمار", "حذيفة", "ابن فضال") says whom that section is about, never
  who a name of a chain is, and al-Kashshi's men are never looked up by their father alone. On the full isnady-data
  630 more links are identified (Abu Hamza al-Thumali, Abu al-Jarud, Abu Khadija, Abu al-Sabbah al-Kinani, 'Abd
  al-Rahman b. Abi 'Abd Allah …), none lost and none changed but one father read from his son's nasab (Umar b.
  Yazid Bayya' al-Sabiri): 401,549 of 757,548 links with the guesses off.

## [0.8.0] — 2026-11-15

- **Tools → Narrator Identification: how isnady identifies the narrators, every way of it with its parameters
  (Bayram, 2026-11-15: "râviyi nasıl tanımlıyoruz, ona ait settingsler … hangi teknikler ve parametreleri neler ve
  bunları nasıl değiştirebiliyoruz").** Seventeen ways in two groups that never mix. The rijal work's own words: the
  name as the work writes it, the book's mark, the order of the tabaqat, the Companion at the end, the compiler's own
  teacher (lowest tabaqa 9), a freedman by his patron, "عن أبيه" from the son's nasab, the order of the Shia rijal
  works, and what the tabaqat and the years of death rule out (4 tabaqat after, 6 before, 80 years). isnady's guesses,
  used only with Narrator Guesses on: the bare names by the narrators around them, the names isnady knows them by, a
  name found inside the entries, teacher and student seen in other chains (3 rounds, 2 chains, 3 times the next), one
  known neighbour (6 chains, 5 times), a son and his father together (1 chain, 3 namesakes), a father weighed from his
  son's nasab (6 tabaqat), the famous one of a name; and the confidences (trust 0.7, guess 0.7, neighbours 0.6,
  famous 0.5). The dialog shows what each way reads and how many links it decided at the last identification (Sunni
  and Shia apart); each way can be turned off, each parameter changed, everything put back to the defaults; Save
  identifies every chain's narrators again. The same on the command line: `iy narrator-rules`,
  `iy narrator-rules set famous=off neighbours.rounds=4 …`, `iy narrator-rules reset [KEY …]`.
- The values are kept in the database (only what differs from the defaults), so the Python isnady and isnady-rs
  read the same ones; with the defaults every narrator is identified as in 0.7.9 (757,548 links with the guesses
  off, 758,849 with them on, on the full isnady-data — the same rows), and with the ways changed the two programs
  still write the same rows (matcher isnady-narrators-21).

## [0.7.9] — 2026-11-14

- **Updates no longer lose a book that is not here (Bayram, 2026-11-14: al-Tusi's two rijal works were never offered).**
  isnady kept a list of every book the repository listed as "seen" — at the first start, at Import All and at Update,
  imported or not — and a book seen but not here was never offered again, even when its import had failed. Now every
  book the repository has and this computer does not is offered until it is imported; only a book the reader removed
  himself is not offered again (until he imports it once more). The old list is dropped from `imported.json`.
- **A rijal work's summary is said once.** Importing Ibn Hajar's Taqrib, al-Najashi, al-Tusi or an OpenITI work
  printed its summary twice, the second time as "warning:"; it is not a warning, and is now said once.
- **The ready database carries isnady-data's own books only (Bayram, 2026-11-14: "neden ....-LK Corpus var?").**
  "Sahih al-Bukhari — LK corpus" and its five sisters are the LK Hadith Corpus (Leeds and King Saud universities), another
  edition of the six books, kept in its own optional repository (Settings → Data sources). They had been imported on
  the computer the ready database of 2026-11-14 was made on, and went into it beside isnady-data's own six books.
  `tools/publish_database.py` now leaves out every source isnady-data's catalog does not list, as it left out your own
  files; the two editions are never merged or changed. To remove it from your own data: `iy remove lk-hadith-corpus`.

## [0.7.8] — 2026-11-14

- **The rijal works' words, and isnady's guesses (the feature of 0.7.8, made in both programs at once; Bayram,
  2026-11-14: "bu ravileri tanimlamayi nasil yapiyorsun??? … Nasil kafana gore tanimlarsin" → "Bu ravi tanima ile
  ilgili fonksiyonlari/metodlari araclar altina koysan" → "sen de 0.7.8 de bunu uygula").** isnady showed what its
  own rules decided about a narrator as if the rijal works had said it. Now:
  - **By default a name is linked only by the rijal works' own words**: his name as Ibn Hajar, al-Najashi or al-Tusi
    gives it, the book's mark, the order of generations, the Companion at the end, his patron named in his entry, his
    father's name as his son's entry gives it, the compiler's own teacher (al-Kulayni's, al-Saduq's father, Malik at
    the head of the Muwatta'), al-Najashi's entry before al-Tusi's (Bayram chose these four, 2026-11-14: "hepsi").
  - **isnady's own inference is off unless turned on** — Tools → Narrator Guesses (isnady's Own Inference), `iy guess
    on|off`, `iy guess` says which: the teacher and student seen together in other chains, the famous narrator of a
    bare name, the lists of who narrates from whom (*tamyiz al-muhmal*), the names isnady knows men by, a name found
    inside an entry, a father weighed from his son's nasab, a son taken with his father. Every narrator found this way
    is marked in the chain "≟ isnady's guess", its reason in the tip (`iy chain`: "[isnady's guess: …]"); turned off,
    the guesses are gone. The books' texts and the rijal entries are never changed.
  - **On the whole of isnady-data**: by the rijal works' words alone 52.4% of the Sunni links and 56.1% of the Shia
    links name their narrator (al-Bukhari 56.8%, Muslim 65.5%, al-Kafi 61.3%); with the guesses on, 83.8% and 67.7%
    as in 0.7.7, 215,409 links marked as guesses. Matcher isnady-narrators-20: every database identifies its narrators
    again once, by the rijal works' words alone until the guesses are turned on.

## [0.7.7] — 2026-11-14

- **Fathers and bare names (narrator identity again, the feature of 0.7.7, made in both programs at once; Bayram,
  2026-11-14: "Once buyuk bir problem coz sonra bunu yeni versiyonda (0.7.7) da uygulayalim" → "Râvi kimliği 2").**
  Measured on the whole of isnady-data before the work: 8,800 Sunni links "عن أبيه / حدثنا أبي / عن جده" named
  nobody, half of them because the son before them was left between namesakes; Ghundar alone ("محمد بن جعفر") was
  open in 3,600 links, al-Qattan and the Ansari ("يحيى بن سعيد", "يحيى") in 4,500. Now:
  - **The father read from the son's nasab, weighed**: an entry bearing the father's ism, or his kunya anywhere in it
    ("وهب بن عبد الله السوائي … أبو جحيفة"), counts what else of the son's nasab it carries — the grandfather and the
    ancestors above him one by one (the letters without their dots, so a copyist's "الخصيب" is "الحصيب"; another
    grandfather rules him out), the kunya, the ism beside the kunya, the name the son's entry gives his father ("اسم
    أبيه معاذ"), a tribe (a city counts half), the same patron ("مولى عمر"), the son named in it ("والد عطاء", "أبو
    المعتمر"). The heaviest is taken when he weighs two and more than any other, or alone carries something of his own;
    up to six tabaqat before his son (Mu'tamir 9, Sulayman al-Taymi 4). Of two Shia entries as heavy, al-Najashi's.
  - **A son between namesakes, with his father**: "سالم عن أبيه", "يعقوب، حدثنا أبي", "ابن نمير، حدثنا أبي" — of the
    son's candidates only those whose entry gives a father can be followed by "عن أبيه"; the pair the chains have seen
    (the student with the son, the father with his teacher), or the only one among a few, is taken, both links.
  - **The bare names by their neighbours** (*tamyiz al-muhmal*): Ghundar and Muhammad b. Ja'far b. Abi Kathir, Yahya
    b. Sa'id al-Qattan, the Ansari and Yahya b. Abi Kathir, the four Isma'ils (Ibn 'Ulayya, Ibn Abi Khalid, Ibn Ja'far,
    Ibn Abi Uways), the two Jabirs, the two Jarirs, 'Ata' b. Abi Rabah, the three Hajjajs, Zuhayr b. Mu'awiya, more
    of al-Humaydi's and Abu Nu'aym's Sufyans — each by the teachers and students that are his alone. A bare name known
    on one side only now also stays known when the other side is identified and agrees.
  - **Names the Taqrib writes otherwise**: "غندر", "أحمد بن يونس" (Ahmad b. 'Abd Allah b. Yunus), and "عبد بغير إضافة
    بن حميد" (Ibn Hajar's "without a second word" left out like his other spelling notes).
  - **Result:** narrators identified 79.4% → 83.8% of the Sunni links (al-Bukhari 84.8% → 89.7%, Muslim 86.2% →
    91.0%, Abu Dawud 83.1% → 86.6%, Ahmad's Musnad 70.8% → 76.1%), 66.8% → 67.7% of the Shia links; the chains are
    read as before. Matcher isnady-narrators-19: every database identifies its narrators again once, at the first
    start. The same in isnady-rs, table by table on the full data.

## [0.7.6] — 2026-11-14

- **More narrators known (narrator identity, the feature of 0.7.6, made in both programs at once; Bayram,
  2026-11-13: "Buyuk bir problem coz ki hem rust hem de python da yeni versiyonu (0.7.6) yapalim" → "Evet, râvi
  kimliği").** Measured on the whole of isnady-data (133,756 hadith): the chains were already read (97.8% fully), but
  a quarter of the Sunni links and nearly half of the Shia links named nobody. Now:
  - **al-Tusi's *Fihrist* and *Rijal* (OpenITI)**, the other pillars of Imami rijal, beside al-Najashi: formats
    `tusi_fihrist` (910 authors) and `tusi_rijal` (6,429 companions of the Prophet and of each Imam), in isnady-data
    under `rijal/shia/`, read on the Shia scale like al-Najashi. A name of a Shia chain is looked up in al-Najashi first,
    then in the Fihrist, then in the Rijal: a man found in an earlier book is that book's entry, the later books only
    add the men it lacks (al-Hasan b. Mahbub, al-Husayn b. Sa'id, al-Nadr b. Suwayd …); the same man written the same
    way under two Imams in the Rijal is one narrator. The rijal reader also takes the entries it had missed: a page
    mark before the dash ("### $ 580 ms018 - …", three more in al-Najashi: 1,269), the Fihrist's bracketed numbers, and
    the editions' footnote numbers inside a name.
  - **Ibn Hajar's spelling notes left out of the names looked up**: "سماك بكسر أوله وتخفيف الميم بن حرب" is "سماك بن
    حرب" — 1,952 entries of the Taqrib carried such words between the ism and "بن" and were nobody's name in the
    chains (Simak b. Harb, Haywa b. Shurayh al-Tujibi, 'Abd al-Rahman b. Jawshan …). The entries keep them.
  - **A name without "بن" found inside the entries' names** when no entry begins with it: a kunya ("أبي الصباح
    الكناني", "أبو أحمد الزبيري"), a lone nisba ("القعنبي", "الوشاء"), an ism with its nisba ("عمرو الناقد", "خالد
    الحذاء", "ثابت البناني"); the accusative's alif ("سمعت أنسا", "جابرا"); al-Saduq's "حدثنا أبي" (and "أبي ره",
    رحمه الله) at the head of his chains is his father 'Ali b. al-Husayn b. Babawayh.
  - **Result:** narrators identified 76.7% → 79.4% of the Sunni links, 53.8% → 66.8% of the Shia links (al-Kafi
    65% → 75%), measured on the full isnady-data; the chains are read as before. A narrator's life names the rijal work
    his entry is from; the Narrators page and the cards say the Shia narrators come from al-Najashi and al-Tusi.
    Matcher isnady-narrators-18: every database identifies its narrators again once, at the first start.
  The same in isnady-rs, table by table on the full data (persons, names, verdicts, every link and its narrator).

## [0.7.5] — 2026-11-12

- **The ready database in one download (DB-READY; Bayram, 2026-11-12: "ikisi esitse simdi bir sonraki problemi ikisi
  icin coz ve yeni versiyonu (0.7.5)'i ikisi icinde yap").** Importing isnady-data book by book is slow after the
  download (the search index, every chain read, every narrator matched); isnady-data's Releases carry the whole of it
  already done, and isnady now offers it. `iy database download` reads isnady-data's `database.json` (date, schema,
  books, hadith, narrators, size, sha256), downloads the zip into the data folder as it comes (the progress on a
  terminal), checks its size and sha256, checks it is an isnady database this version opens, and puts it in place —
  your previous database kept beside it as `isnady.<date-time>.bak.db`; `--check` only says what it holds. In the
  window: the first start with no book offers **Download the ready database** beside **Import all** (asked for five
  seconds at most, so an offline start is not held up), and Data sources → Data folder has **Download the ready
  database…**; both download in the background, the progress at the bottom, then ask to quit so that it is used at the
  next start. A ready database is read without leaving `-wal` and `-shm` files beside the staged copy (SQLite's
  immutable mode), and the command line's note for an empty database names `iy database download` too.
  `ISNADY_DATABASE_INFO` points to another database.json (a URL or a file). The same in isnady-rs, word for word
  (`tools/parity_ready.py` there).
- **isnady-rs in its Releases as an application, and its workflows remade.** The Rust window `isnady-rs` is
  published for Windows (an installer with no administrator rights, an .msi, a portable .exe), Linux (a portable
  AppImage, a .deb) and macOS (a .dmg and the .app zipped, Apple silicon and Intel), and `cargo install isnady-gui`
  gives it from crates.io; this README says where (Install → isnady-rs).

- **The meaning index learnt the same way by both programs (LSA3; Bayram, 2026-11-11: "sen önce eşitle bunları!").**
  `iy ai build` finds the concepts by a randomized subspace iteration from a fixed start (`semantic.top_right_vectors`:
  16 power steps, 60 vectors beyond the concepts, Cholesky QR, each vector's sign fixed) instead of scipy's ARPACK,
  which is not in Rust; each row's length is summed in float64. isnady and isnady-rs now write the same index, array
  for array, on the same data (on the whole of isnady-data: every array of lsa.npz the same). An index built before
  (isnady-lsa-2) reads as older than the data until it is built again.
- **The other isnady in the report and the update (TEK PROJE).** `iy doctor` also prints what isnady-rs (`iy-rs
  doctor`) says of its copies, `iy doctor --fix` and `iy update` bring isnady-rs's copies up to date too, `iy update
  --check` shows its versions; Help → Check Installation shows both and its Update runs both. isnady-rs does the same
  from its side, so the two programs report the same.

- **Books: the Arabic font on Arabic chapter titles (RS-WIN3c).** The contents tree meant to set the reading font of
  Arabic on a chapter whose title is Arabic, but looked for the letters with a doubled backslash (`"\\u0600"`) and
  never found them, so every title stood in the interface font. Found while isnady-rs drew the same page.
- **Isnad Chains opens at the first book (RS-WIN3b).** The page opened with no book chosen and its number field and
  buttons off: the book list took the line between the Sunni and the Shia books for the choice
  (`widgets.fill_book_combo`). It opens at Sahih al-Bukhari now, as isnady-rs does.

## [0.7.4] — 2026-11-03

- **Get updates: only what is new or changed (UPD5 — Bayram, 2026-10-13: "Hepsini içe aktar yerine, değişiklikleri
  güncelle olabilir, sonradan eklenecekler için veya sonradan eklenecek diller için!"; 2026-11-02: "bu işlem biraz
  uzun sürüyor").** isnady remembers each book's fingerprint and languages when it imports it (`imported.json` in the
  data folder) and the books the repository listed then. **⟳ Get updates (n)** at the top of Data sources, and
  `iy catalog updates` / `iy catalog update`, import only a book new to the repository, a book whose files changed
  there, or a language the repository added to a book that you read in your other books; the search index, the
  chains and the narrators are brought up to date once, at the end. Each waiting book's card carries a mark — New,
  Changed, New language. The first time (an isnady before 0.7.4 kept nothing) what is imported is taken as up to date.
- isnady-data's catalog gives every book its fingerprint and size: `tools/build_data_repo.py --hashes DIR` (and every
  `--mirror`) writes the sha256 of each book's files.
- **Data sources in your language (DS-L10N).** Each book's description is in Turkish and Arabic as well as English —
  who compiled it and when, its languages and its grades; a description changed in the repository falls back to its
  English until it is translated. The languages in a card's state are translated too.
- README: Get updates, in the window and in the terminal; the catalog's fingerprints in the README of isnady-data.

## [0.7.3] — 2026-11-02

- **isnady-data in order: each kind in its folder, each road in its own under it (Bayram, 2026-11-02: "kitaplar
  isnady-data'da düzenli mi? hepsi türlerine göre ayrıldı mı? … her bir klasörde sunni, shia … klasörleri altında
  mı?").** The hadith collections move from `sunni/<book>/` and `shia/<book>/` to `hadith/sunni/<book>/` and
  `hadith/shia/<book>/`; Ibn Hisham's Sira to `sira/sunni/`, al-Dhahabi's two works to `tabaqat/sunni/`; the written
  sources stay in `sahifa/sunni/` and `sahifa/shia/`, the rijal in `rijal/sunni/` and `rijal/shia/`, the Qur'an —
  both roads' — in `quran/`. The catalog's locations follow; the files themselves are not changed.
  `tools/build_data_repo.py --relayout DIR` moves a folder of the old layout. isnady 0.7.3 reads a saved catalog of
  the old layout again at once, and a book not found where its catalog said is looked for again in a fresh catalog;
  an older isnady finds the new places after Refresh in Data sources, or by itself a day later.
- **Data sources laid out the same way ("Settings altında da böyle olmalı! … Import/export … butonları hepsi için
  aynı olmalı! Diller de!").** One button per kind — The Qur'an, Hadith collections, Written sources, Sira, Tabaqat,
  Rijal, each with its count — then Both roads · Sunni · Shia; under each road its folder in the repository and its
  books. Every card is the same: kind, road, licence and size; what it is; its languages (a collection's
  translations; the Qur'an's translations by language, with Translators… for the others; Arabic for the works written
  in it); and the same four buttons — Import (Update), Remove data, Open in Books, Export… (greyed out, with the
  reason, where it does not apply). Open in Books and Export close Preferences and open the book or the Export
  window on it. `iy catalog list` follows the same order, each group with its folder.
- The Qur'an's card: a language ticked downloads the translation its readers know best, one unticked removes its
  translations.
- README: the new layout of isnady-data, Data sources as it now is; every screenshot taken again, three new (Data
  sources by kind, the written sources and the Qur'an there), and the Sira, Written sources and their books taken by
  `tools/make_screenshots.py` too. The README of isnady-data shows each kind's folder.

## [0.7.2] — 2026-11-02

- **Every written source is a book of its own, in isnady-data and in Data sources (SHF1b — Bayram, 2026-11-02: "simdi
  bu kitaplar nerede???? Repoda ve Veri Kaynaklarinda da olmali … Sunni ve Sii ayirimi da olsun. Hepsi ayri ayri
  gosterilsin").** isnady-data gains `sahifa/sunni/` and `sahifa/shia/`: ten files in a new format, `isnady-sahifa/1`,
  each listing `[book, number]` for the hadith of one written source — the Sahifa of Hammam b. Munabbih (138, with its
  parallels by book), al-Sahifa al-Sadiqa (253), the sahifa of 'Ali, Abu Bakr's letter on zakat, the letter for 'Amr
  b. Hazm, writing in the chains; on the Shia road the Book of 'Ali, al-Jami'a, Mushaf Fatima as the Shia books relate
  it, and the letters to the Imams. Each is an entry of the catalog (`iy catalog import hammam`). Importing one copies
  nothing: it makes a book of Books whose chapters are the collections it lives in (Hammam: Musnad Ahmad 138, then
  "Its parallels in Sahih al-Bukhari" 56, "in Sahih Muslim" 56 …), each leaf the hadith in its own collection, so
  search and the statistics still count it once. `iy book sahifat_hammam_ibn_munabbih`.
- **Data sources, the Sunni road and the Shia road apart.** The Qur'an, then the Sunni road (hadith collections,
  written sources, sira, tabaqat, rijal), then the Shia road (hadith collections, written sources, rijal), each group
  under its heading; *All · Sunni · Shia* on top, and the tiles of "What it holds" take you to their group. Book titles
  are in the interface language (Turkish, Arabic), as is each written source's description. `iy catalog list` is
  grouped the same way.
- **Books:** the written sources on the shelf in their own groups ("Sunni written sources · 6", "Shia written sources ·
  4"); a library book not yet imported (the written sources, Siyar, Tadhkira) waits on the shelf — one click imports
  it. The Written sources page opens its source as a book ("Read it as a book in Books"), or sends you to Data sources.
- **Preferences** can be maximized and minimized, and resized from its corner.

## [0.7.1] — 2026-11-02

- **Sira: the life of the Prophet ﷺ as a timeline (SIY1 — Bayram, 2026-10-11: "SİYER de ekleyelim!! Bu harika
  olur!").** A new section of the sidebar. The whole life on one line in its three periods (before the mission, Mecca,
  Medina), thirty-eight events from the Year of the Elephant to his death, each a dot on the line and a row in the
  list. Each event: its date in Hijri and Common Era years, his age, the place, and where the reports differ it says
  so beside it (the day of the birth, the year of the Trench and of al-Muraysi', how long the boycott lasted, when the
  Night Journey was …); the verses revealed about it, each opening the Qur'an at the verse; the chapter of Ibn Hisham's
  Sira that tells it, opened in Books (found by its heading when the Sira is imported); and the hadith of the Sunni
  books that name it, by a phrase of their own wording ("يوم بدر"), opened in Search as an exact phrase. The dates
  follow Ibn Ishaq as Ibn Hisham edited him. Back and forward remember the events. `iy sira`, `iy sira badr`.
- **Written sources (SHF1 — Bayram, 2026-10-18).** A new section, the Sunni road and the Shia road apart. *Came down
  whole:* the Sahifa of Hammam b. Munabbih, found in the imported Musnad — the runs under 'Abd al-Razzaq ← Ma'mar ←
  Hammam that go on with "And the Messenger of God ﷺ said" — 138 hadith, the number of Hamidullah's edition, each with
  its parallels in the other books whose chain passes through Hammam, matched by wording (84 of the 138; al-Bukhari
  56, Muslim 56, Abu Dawud 8, al-Tirmidhi 6, al-Adab al-Mufrad 2). *Lives in later books:* 'Abdullah b. 'Amr's
  al-Sahifa al-Sadiqa ('Amr b. Shu'ayb from his father from his grandfather), the sahifa of 'Ali, Abu Bakr's letter on
  zakat, the letter for 'Amr b. Hazm; on the Shia road the Book of 'Ali, al-Jami'a and what the Shia books relate of
  Mushaf Fatima. *Writing in the chains:* "he wrote to me", "I found in the book of …", "I read in the book of …", and
  on the Shia road the letters to the Imams. Every list says how it was found (a chain or a wording: isnady's reading).
  Counted once per change of the database and kept. `iy sahifa`, `iy sahifa hammam`.
- README: the two new sections with their screenshots, and their commands in the CLI section.

## [0.7.0] — 2026-11-01

- **The Qur'an in the languages you read (Q1d — Bayram, with a screenshot: an English translation under a Turkish
  interface).** The translation downloaded with the Arabic was chosen by the interface language of the moment; a
  download started from the terminal (or an English window) brought an English one to a Turkish reader. Now the
  Qur'an follows the languages the reader reads: the interface language first, then the content languages (the
  sidebar's "Content"), one translation each — the one its readers know best, kept in isnady-data (Turkish: Diyanet
  İşleri; English: Saheeh International; Urdu: Jalandhry; Indonesian: Kementerian Agama …, 18 languages). The
  translations shown follow the same order, the interface language first. A language the reader reads with no
  translation downloaded yet is offered above the verses — **Download Turkish**, **Another translation…**, or ✕ not
  to be asked again — and the ticks above the verses stand in the order they are read.
- The same everywhere: Data sources (the Qur'an's card and Import all), `iy catalog import quran`,
  `iy quran download` and `iy quran 1` (the translations shown) choose by the reader's languages.

## [0.6.9] — 2026-11-01

- **Every book from isnady-data, every book in Data sources (LIB1 — Bayram: "kitapların hepsini isnady-data repoya
  koyalım ve data import kısmına da tüm kitapları (hadis, Kur'an, siyer…) koyalım… oradan çeksin").** isnady-data
  now keeps, besides the hadith and the rijal, the Qur'an (`quran/`), Ibn Hisham's *al-Sira al-Nabawiyya*
  (`sira/`) and al-Dhahabi's *Siyar A'lam al-Nubala'* and *Tadhkirat al-Huffaz* (`tabaqat/`), listed in the
  catalog's new `library` (an older isnady reads only `entries` and is not disturbed). **Data sources** shows what
  the repository holds at a glance — the Qur'an, Sunni and Shia hadith, the sira, the tabaqat, the rijal, one tile
  each — and every one of them as a card, imported with one click or all at once; the Qur'an's card opens
  **➕ Translations…**. `iy catalog import quran | sira | siyar | tadhkira`, and `--all` takes them too.
- **The sira and the tabaqat in Books (SIY1, first part).** A new importer (`openiti-work`) reads a work of the
  OpenITI corpus as it is marked — its headings as chapters, its entries and sections as they stand, nothing
  summarised — into a book of Books: Ibn Hisham's Sira in 264 chapters and 2,109 sections, each under its own
  heading; the Siyar's 5,851 lives and the Tadhkira's 1,176 huffaz, generation by generation. They stand under
  **Sira and tabaqat** on every shelf. `iy book sira`, `iy book sira 12`, `iy book siyar 3`.
- The written lives read al-Dhahabi's entries from isnady-data first (the OpenITI corpus when it cannot give them);
  importing the Siyar or the Tadhkira keeps their entries for the lives at the same time, with no second download.
  A saved catalog that lacks the library is read again at once, not a day later.
- `tools/build_data_repo.py --library DIR` builds `quran/`, `sira/`, `tabaqat/` and the catalog's library (a later
  `--mirror` keeps them); the isnady-data README gains a "Sira and tabaqat" section. README: what isnady-data
  holds, as one table; new screenshots of Data sources and of the Sira in Books.

## [0.6.8] — 2026-11-01

- **The Qur'an from isnady-data (Q1b — Bayram: "Neden fawazahmed0'den çektin Kur'an'ı?").** The Arabic (Tanzil's
  text, verbatim) and 60 translations in 18 languages are now kept in isnady's own repository, under `quran/`, each
  under the name its readers know it by (Diyanet İşleri, Diyanet Vakfı, Elmalılı Hamdi Yazır, Ali Bulaç, Süleyman Ateş,
  Hasan Basri Çantay …; Saheeh International, Abdel Haleem, Mustafa Khattab …), listed in the `quran` section of
  catalog.json with their size and sha256. isnady reads the Qur'an from there first; any other of some 440
  translations in 98 languages is still read from fawazahmed0/quran-api, and so is a text isnady-data cannot give at
  that moment (a file not found, or not the one the catalog lists). A translation downloaded earlier keeps its text and
  takes its new name. `tools/build_data_repo.py --quran DIR` builds `quran/` and the catalog's section (a later
  `--mirror` keeps them); the isnady-data README gains a Qur'an section and its credit.
- **➕ Translations… mended (Bayram: "Translation kısmı da çalışmıyor").** Unticking the last translation shown brought
  the default back at once, so it could not be unticked; now the Arabic stands alone until one is ticked again. The
  window lists isnady-data's translations first (★, and how many in each language), and a downloaded translation can
  be unticked there to remove it. Closing the window before its list came could stop isnady (a thread destroyed while
  running); every download thread is now kept until it ends. A translation that cannot be downloaded no longer stops
  the others: it is said in a message and written to the log (`iy log --level warning`).
- `iy quran editions` marks isnady-data's translations with ★ and says where each downloaded one was read from;
  `--own` lists only isnady-data's.

## [0.6.7] — 2026-11-01

- **The Qur'an, in Books (Q1, Bayram's 13 October list: "Kur'ân-ı Kerîm, Kitaplar'ın altında, her dilde bir
  meal").** First on the shelf, downloaded once on request (about 3 MB): the Arabic (Tanzil's text) with a translation
  in the interface language; **➕ Translations…** adds any of some 440 translations in 98 languages, each with its
  source (fawazahmed0/quran-api, Unlicense — the same author as the hadith editions). The contents list the 114 suras;
  a sura shows its verses with the translations ticked, previous and next sura, and a search through the whole text
  in Arabic or in a translation's words. Nothing of it is bundled; it is kept in sources/quran.db in the data folder.
  In the terminal: `iy quran [SURA[:VERSE[-VERSE]]]`, `iy quran search WORDS`, `iy quran download [KEY …]`,
  `iy quran editions [--language L | --installed]`, `iy quran remove KEY`.
- **The verses the hadith name (Q2, GEN1-H2).** The translations of the hadith mark a verse they quote or explain —
  "(33:33)", "[43:67]", "(Al-Qur'an 66:1)", "(Ahzab 33/51)"; these marks are read (a bare "(1/2)" is a fraction, not a
  verse), each checked against the number of verses of its sura: 2,280 hadith name 1,960 verses. Every hadith card
  shows **📖 Verses it names**, each a link to the verse in the Qur'an; under each verse of the Qur'an stand the hadith
  that name it, the Sunni and the Shia books each on a line of their own, each a link to it in its book (al-Ahzab 33:33:
  al-Tirmidhi 3205 and 3787; al-Kafi 1:754, 1:762 …). It is the translator's mark, and the page says so.
  `iy quran 33:33 --hadith`.

## [0.6.6] — 2026-11-01

- **Companions and the Household (AM1, EB1 — Bayram's 11 October list: "Ehl-i Beyt ve şeceresi, Aşere-i
  mübeşşere").** A new section of the sidebar, each road on its own. Sunni: *the ten promised Paradise* ('Abd
  al-Rahman b. 'Awf's list in al-Tirmidhi and Sa'id b. Zayd's in Abu Dawud, and how they differ), *the people of the
  cloak* (the hadith of the cloak in Muslim and al-Tirmidhi with al-Ahzab 33:33, the Sunni reading of the verse
  among those addressed to the Prophet's wives, and Zayd b. Arqam's word on the household in the hadith of the two
  weighty things) and *the Mothers of the Believers*. Shia: *the Fourteen Infallibles*, with al-Kafi's hadith on
  al-Nisa' 4:59 and the years of al-Mufid's al-Irshad. Every member with his life, his narrator page and his box in
  the family tree, and what the imported books hold of him: how many chain links and hadith he is in (Sunni road),
  or how many chains end at him (Shia road: Ja'far al-Sadiq 12,007, al-Baqir 2,969; 2,909 more end at an Imam not
  named or named by a shared kunya, counted apart). The hadith that name each group are shown in full from the
  books imported here. In the terminal: `iy group [ten|kisa|mothers|masumin]`.
- **A book or a chapter as a PDF (PDF1).** Books has **⤓ PDF**: File → Export opens with the book, the chapter being
  read and PDF already chosen, in the languages of your choice (Word, EPUB, HTML and the rest one click away).
- **The four Caliphs and 61 more written lives have al-Dhahabi's entry (BIO2c, in part).** A written life whose man is
  in the Tadhkirat al-Huffaz now shows that entry beside the Siyar's — Abu Bakr, 'Umar, 'Uthman and 'Ali, who have no
  entry in the Siyar, among them (downloaded once on request, as the Siyar).

## [0.6.5] — 2026-10-31

- **A hadith chosen from the contents, its number unknown (CH2b).** Isnad Chains has **📖 From the contents…**: the
  book's chapters on one side, on the other the hadith of the chapter chosen, each with its number, the start of its
  text (in the first language chosen for the texts, else Arabic) and how many narrators its chain was read into, a
  word to look for among them; a double click or *Show chain* opens it. It opens at the chapter of the hadith shown.
  In the terminal: `iy chain BOOK --chapter CH` (its number as the book gives it, or the start of its title).
- **Right-click, everywhere else (CTX1-2).** A narrator of a chain (on every card and on Isnad Chains): open him,
  the narrators of that name, copy the name as the chain gives it or as the rijal work does. A narrator or a scholar
  found on Search: open, bookmark (a scholar), copy his name. A bookmark: open, note, file it in a folder, a new folder
  with it, copy its title, remove it. A term of Learn: open, bookmark, copy its name.
- **The README's CLI is written out in full (Bayram 2026-10-31: "CLI kismini da detaylica yaz readmelere").** Every
  command with what it does, worked examples of each option, real output and the tables of options: searching;
  chains, books and other narrations; narrators, scholars, the huffaz and the genealogies; the glossary and the
  history of hadith; the statistics; data, books and sources; bookmarks, profiles, settings, export and import;
  installation and upkeep. The same text on GitHub, PyPI and npm.

## [0.6.4] — 2026-10-31

- **Right-click menus (CTX1, Bayram 2026-10-27: "sag click yaptigimizda da menuler ciksin").** A hadith card: *In
  its book*, *View chain*, *Also narrated in* (each other narration), add to or remove from the bookmarks, *Copy*
  (the reference, the Arabic text, each translation, or everything with the grades) and *Export…*. A book in
  Books: open it, go where you left it, its markers, from the first chapter, copy its name, forget where you left
  it. A chapter of the contents: open it, search in it, put a marker there, bookmark it, copy its title. A narrator
  in the list: open him, his family, his line of learning, his entry in the rijal work, bookmark, copy his name (in
  Arabic, as read, the whole heading). A scholar: open him, as a narrator, his books, bookmark, copy his name; a
  hafiz: open him, as a narrator, copy his name. Each menu offers the same actions as the page's own buttons.
- **Back and forward inside a page (NAV2b, Bayram's 11 October list).** A narrator picked in the Narrators list, a
  scholar or a hafiz on Hadith Scholars, a book or a chapter picked in Books and a term of Learn are now steps of
  ◀ ▶ (Alt+Left / Alt+Right) as much as what is opened from another page; going back to a hafiz shows the huffaz.
- **Years of death the Taqrib's printed text hid (NR-TQ1).** Slips of the text are read as the word they stand for
  ("إحدى وعسرين" — 'Asim b. 'Ali al-Wasiti is d. 221, not 201; "ست عسرة", "عسر ومائتين"), "ثنتين" is two, and a year
  after up to five words of place or manner is read ("استشهد في كائنة الزنج بالبصرة سنة سبع وخمسين"); a year that
  only follows "it is said" is not taken as his ("مات أيام قتل عثمان وقيل سنة إحدى …" stays unread). Eleven narrators
  have a year now or a right one; the years are read again once, when isnady opens.

## [0.6.3] — 2026-10-31

- **The last row of recent searches is whole (Bayram 2026-10-31, screenshot: "hala butonlar yarim cikiyor").** On
  Search the last row of recent searches was still cut in half — most often with names written with their vowels
  (أَبِي شُرَيْحٍ الْعَدَوِيِّ). The explanation above them is three lines in a narrower column, but its height was
  counted at the full width of the page, as two lines, so the page was one line too short for what came under it.
  A word-wrapped label is now measured at the width it really has, and a row of chips that grows asks the page to
  make room once the layout is done.

## [0.6.2] — 2026-10-28

- **The new themes can be chosen again (Bayram 2026-10-28: "Temalar calismiyor").** Sky, Starry Night and Rose
  Garden were refused when chosen from the View menu or Preferences: the check of the settings still knew only the
  older themes, so the choice raised an error and was not kept (`iy config set view.theme sky` was refused too).
  And a theme chosen while isnady was open changed the colours but not the faces: the wordmark, the page titles and
  the example words kept the previous theme's typeface until isnady was opened again. Both are mended.
- **The buttons sit right again ("ana ekrandaki butonlar tuhaf duruyor").** The *Interface* and *Content* buttons
  of the sidebar had lost their inner margin, so the text stood against the left edge (a style rule for the small
  arrow of their menu made Qt drop the padding); the rounder corners of the themes grew larger than half the
  height of the round chips — the example words and the recent searches — and Qt then draws such corners square;
  and after a change of theme the second row of recent searches was cut in half. Each chip is round again, the
  start page is drawn again in the new theme.

## [0.6.1] — 2026-10-27

- **The huffaz: al-Dhahabi's Tadhkirat al-Huffaz on the Hadith Scholars page (HFZ1, Bayram 2026-10-27: "hadis
  alimleri az mi? … neden daha eskilerden … bu kadar az").** A fourth group beside All / Sunni / Shia: the 1,176
  masters of hadith al-Dhahabi counts, in his 21 generations, from Abu Bakr al-Siddiq to his own teachers, with a
  search by name (Arabic or Latin letters) and a generation filter. The book at a glance first: how many each
  generation holds and when half of them died, and how many died in each century of the Hijra (363 in the third);
  where al-Dhahabi gives a generation's count himself it is shown beside the count read here (106 and 106 in the
  ninth). Each hafiz: his generation, his year of death (al-Dhahabi's, read from his words; else the Taqrib's,
  marked; both when they differ), al-Mizzi's signs of the six books he narrates in, and — for the 418 who are also
  narrators of Ibn Hajar's Taqrib — Ibn Hajar's verdict, the chain links he has here and *Open him as a narrator*.
  A man is tied to the Taqrib only when his name, his father and his grandfather agree and the two years of death
  are within three years (ten when four names agree); otherwise he is left untied. al-Dhahabi's entry itself is
  downloaded once on request (OpenITI, about 3 MB) and opens on the card; only the index is bundled. A narrator
  who is a hafiz now says so in his life on the Narrators page, with the same entry. In the terminal:
  `iy scholar --huffaz [NAME] [--tabaqa N] [--source]`.

## [0.6.0] — 2026-10-27

- **Every theme with the same measures and signs (Bayram 2026-10-27: "mevcut temalarina da ayni olculeri ve
  ikonlari uygulamamissin").** Lapis, Lapis Night, Paper, Slate, Emerald, Midnight and High Contrast now have the
  rounder corners, the roomier buttons and boxes and the sign before each section of the sidebar that Sky, Starry
  Night and Rose Garden brought; each keeps its colours and its typefaces.

## [0.5.9] — 2026-10-27

- **Friendlier themes: Sky, Starry Night and Rose Garden (UI-FRESH, Bayram 2026-10-27: "cok guzel cazip bir duzen
  fontlar temalar, biraz daha insana yakin, cocuklarin bile guzel bulacagi temalar, araliklar").** A theme now
  carries its feel beside its colours: its typefaces, how round its corners are, how much room its buttons and boxes
  have, and whether the sections of the sidebar carry a sign (🔎 📚 👥 🔗 🎓 🌳 📊 ⭐ 💡). *Sky* — bright sky blue with
  sunny gold, Nunito throughout; *Starry Night* — a gentle dark of lavender and gold, Lexend (made for easy reading)
  with Baloo 2 titles; *Rose Garden* — soft rose and cream, Nunito with Baloo 2 titles. Translations in Latin letters
  are set in the theme's face instead of Amiri (until the reader chooses a font of his own); the Arabic stays in
  Amiri. "Follow system" is now Sky by day and Starry Night by night; Lapis, Lapis Night and the other themes are
  kept as they were, and colours of one's own still apply to Lapis. Nunito, Lexend, Baloo 2 and Noto Naskh Arabic
  are bundled (SIL Open Font License, their licences beside them), as fixed weights cut from the variable fonts.

## [0.5.8] — 2026-10-27

- **Markers can be removed where they are (BM3b, Bayram 2026-10-27: "ayraci kaldirma bulamadim").** In the 🔖 Markers
  menu of Books each marker now opens to *Go to this marker*, *Rename…* and *Remove this marker*, and each book's
  last place to *Go there* and *Forget where I left this book* — the place a book was left could not be forgotten at
  all before, and Remove was a submenu at the very bottom. *Remove all markers…* and *Forget where I left every
  book…* ask first; forgetting keeps the book being read open where it is. `iy book --unmark all`, `iy book --forget
  KEY` (or `all`).
- **Search in a chapter (SRCH-SEC1, "Kitaplarin belli bolumlerinde ara eklenebilir mi?").** *🔎 Search in this chapter*
  on Books opens Search with that book and that chapter — and the chapters under it — alone, shown as 📖 beside
  Books; ✕ searches the whole book again. The count says how many of the hadith the words found are in the chapter,
  and when none is, how many the words found. `iy search … --chapter bukhari:3` (by its number or the start of its
  title, repeatable). Word search and search by meaning alike.
- **The results exported as found (SRCH-EXP1, "Aramalari bir cikti olarak alabilir miyiz?").** *⤓ Export these
  results* beside the count opens Export with the words and every choice of the Search page — books, languages,
  match, grades, chapter — where before the export searched the words alone in every book. The file keeps how the
  hadith were found (the words, the books, the grades and whether the two Sahihs counted as sahih, the chapter), for
  a reader who checks the work. `iy export search … --grade --every-grader --no-sahihayn --in-chapter --book`.
- **Opening the database no longer counts as a change of it (PERF-SRCH).** Every connection wrote the schema number
  again; the window took that write — from a statistics job, a count of Learn, an `iy` command run beside it — for a
  change of the data and checked everything again on its next search. It is written now only when it differs.

## [0.5.7] — 2026-10-27

- **Learn → History and method (LRN-H1, Bayram 2026-10-27: "hadislerin toplanma … tarihçesini ve mantığını hatta
  istatistikliklerini … hadislerin yazı ile de aktarıldığını ve bunun istatistikleri").** Four articles in English,
  Turkish and Arabic, each step with its source, under a 📜 button at the top of Learn and `iy learn`: *How the hadith
  were written down and gathered* — 'Abd Allah b. 'Amr's Sahifa (Abu Dawud 3646, al-Bukhari 113), "Write it for Abu
  Shah" (al-Bukhari 2434), 'Ali's sheet (al-Bukhari 111), the report against writing and how the scholars reconciled
  it, Hammam b. Munabbih's Sahifa and its manuscripts, 'Umar b. 'Abd al-'Aziz's order (al-Darimi 487–488) and
  al-Zuhri, the books by subject, the Musnads, Sahihs and Sunans, the science and its commentaries, and a timeline;
  *Transmission in writing, and its numbers*; *The logic of the method* — the chain, the five conditions of the
  sahih, jarh and ta'dil, mutawatir and ahad and the degrees of certainty, why the two Sahihs and not the larger
  Musnad stand first (and al-Daraqutni's criticisms), why the sifting of the weak and the fabricated is itself the
  proof; *Hadith in numbers*. Their numbers are counted live from the books imported, each tradition apart and
  never added to the other, each a lower bound: the chains whose own words say a written text stood between two
  narrators (read to the teacher 574, sent in writing 168, found in a book 67, dictated 33, from his book 76 in the
  Sunni books; "akhbarana" counted in Muslim and al-Nasa'i alone, by their own usage), at least 190 hadith of Hammam's
  Sahifa, the texts that speak of written sheets, letters and writing, 78 hadith and 99 chains of "Whoever lies about
  me deliberately" in ten books, and the size of the corpus — books, hadith, chains, names, narrators by generation,
  the Companions most often at the end of the chains (Abu Hurayra, 'A'isha, Anas, Ibn 'Umar, Ibn 'Abbas, Jabir, Abu
  Sa'id … as the classical lists of the most prolific have them), the graders' grades. The first count is made in a
  thread of its own and kept with the other figures.

## [0.5.6] — 2026-10-27

- **Search by grade (GR-FLT, Bayram 2026-10-27: "sadece sahih ya da hasen arayabilirim, ya da her ikisi, ya da daha
  fazlasi").** A **Grade** choice beside Books on the Search page, and `--grade` for `iy search`: only sahih, only
  hasan, both, or any grades ticked. Each tradition keeps its own scale and is never matched to the other: the Sunni
  books by sahih, hasan, da'if, very weak, fabricated and not graded; the Shia books by the Imami categories sahih,
  hasan, muwaththaq and da'if (al-Majlisi's and al-Behbudi's grades). A hadith is found when one of its graders gave
  a grade ticked; with *Every grader agrees* (`--every-grader`) only when every grade it was given is among those
  ticked. The grades are the graders' own words, grouped as the statistics group them; a grade given to the chain
  alone ("Isnaad Hasan") counts in its group and is shown as written. Al-Bukhari's and Muslim's own hadith carry no
  grader's grade: they count as sahih by their compiler's condition and the community's acceptance of the two books —
  the rule of hadith science, not a grader's grade, said so on each of their hadith ("In the Sahihayn: sahih by its
  compiler's condition"), and left out with one tick (`--no-sahihayn`). The search says how many of the hadith its
  words found are of the grades chosen, and when none is, how many the words found. Word search and search by meaning
  alike.

## [0.5.5] — 2026-10-26

- **isnady opens at once again (PERF-START, Bayram 2026-10-26: "isnady son zamanlarda cok cok gec aciliyor").**
  Before the window showed, every start looked for texts not yet indexed, hadith without a chain and links not yet
  looked up — and each of those looks read a whole table: about 320 MB of the 740 MB database, at every start, and
  half a minute and more on a disk not yet warm (after a restart). Each is now known from a few small index reads,
  kept as a stamp of what was done last (the number and the last row of the texts, the hadith and the chains; a
  partial index of the links not yet looked up): about 8 MB. A book added, removed or imported again changes the
  stamp, and the full look is made then. What the window reads in all at a start fell from about 670 MB to 170 MB:
  the Chains page's share of narrators identified in each book is kept with the other figures (it was counted again,
  book by book, at every start), and the Narrators page no longer draws the first narrator twice.
- **A new version no longer keeps the window from opening.** When a new version reads the chains again or identifies
  the narrators again (once), that work used to come before the window: the window did not show at all for a minute
  or more. It now runs in a thread of its own after the window has opened, says so in the status bar, and every page
  is drawn again with the new results when it ends. With a new matcher: the window in about 1.5 s, the narrators
  identified behind it in about 45 s, with the same results as before.

## [0.5.4] — 2026-10-26

- **Abu Mu'awiya is al-Darir again, and seven famous kunyas are read as the six books mean them (NR-ID5, 2026-10-26).**
  "أبو معاوية" bare in the six books is Muhammad b. Khazim al-Darir, al-A'mash's student; Hushaym b. Bashir shares
  the kunya, but the chains call him "هشيم" — and his name had been given to 190 of al-Darir's links, the neighbours
  outvoting a man the chains hardly ever name in full. Each is now told apart by the teachers only he narrates from
  (al-A'mash, Hisham b. 'Urwa, 'Asim al-Ahwal … for al-Darir; Husayn, Mughira, Abu Bishr, Yunus b. 'Ubayd … for
  Hushaym), and al-Darir is the reading of the bare kunya when nothing else decides: 1,420 links (56). In the same
  way "أبو عوانة" (al-Waddah al-Yashkuri, 873), "أبو نعيم" (al-Fadl b. Dukayn, 646), "أبو أسامة" (Hammad b. Usama),
  "أبو الزناد" ('Abd Allah b. Dhakwan), "أبو عاصم" (al-Dahhak b. Makhlad), "أبو قلابة" ('Abd Allah b. Zayd al-Jarmi)
  are no longer left among their namesakes. A neighbour known only as the famous bearer of such a bare name does not
  count as evidence for the next link (so "شعيب عن أبي الزناد" is still Shu'ayb b. Abi Hamza by his student). The
  matcher is isnady-narrators-17: 5,026 more links identified (366,314 → 371,319), 192 corrected; al-Bukhari 81.6%,
  Muslim 82.8%, Abu Dawud 79.2%. The narrators are identified again once, on the first start.
- **The recent searches no longer cut their second row in half** (Bayram, 2026-10-26, screenshot): a row of buttons
  that wraps (the recent searches, and every other such row) now makes its box as tall as its lines.

## [0.5.3] — 2026-10-25

- **Where you left off, and markers of your own (BM3, 2026-10-25: "Kitaplarda nerede kaldım?").** Each book
  remembers by itself the chapter and the hadith you had come to (the hadith at the top of the page when the scrolling
  stops) and opens there again; the shelf says "You left off at hadith 59" under it. The 🔖 Markers menu of the Books
  page puts a marker of your own where you are reading, named as you like, in any book and as many as you want, goes
  to any of them or to where you left each book, renames and removes them. Kept with the profile (state.json, in a
  profile file too) by book, chapter label and hadith number, so they survive a new import. The command line does the
  same: `iy book bukhari --resume`, `iy book bukhari 3 --mark NAME`, `iy book --marks`, `--go NAME`, `--unmark NAME`.
- **Statistics in plain words (ST-EXP1: "istatistik bilmeyenlerde anlayacak sekilde gosterilsin!").** Every finding
  of the Statistics page has under its headline an open box, *In plain words*, that says what came out here, with
  the figure in words ("τb 0.35 — a moderate relation, too clear to be chance", "Gini 0.88: very uneven: a few carry
  most of it — the pivots (madar) the critics speak of", "an odds ratio of 17.8 for a weak weakest narrator"); its
  words open on a click with what they measure, how to read them, what they mean for the science of hadith and an
  example. A new last section, *Terms explained*, holds all 31 of them; `iy stats --explain [TERM]` prints them, and
  `iy stats` adds a plain line under concentration, the grades, the model's fit, the graders' agreement and
  strictness. Turkish and Arabic complete.
- **The roads of a tahwil meet where the narrators attest it (ISN-TAH).** 0.5.2 stopped joining two roads whose
  meeting the text does not name; now a stopped road goes on as the other road does only (1) where the text names the
  meeting after it ("كلهم عن الزهري", "جميعا عن هشام") and the pair is attested, or (2) where its last narrator is
  found narrating from a narrator of the other road in at least three OTHER hadith, in chains read whole — never the
  other way round more often, never a teacher of a later generation, never one dead too long before to have taught
  him; the most attested meeting wins. 330 roads joined this way, 99 of them where the text names the meeting; Sahih Muslim reaches the
  Prophet ﷺ in 70.6% of its roads (69.5%); the chain page and `iy chain` say at the joining link why the roads meet there and how many hadith
  attest it. A road that ends with "بهذا الإسناد" is never joined so: the book's own pointer is drawn beside it.
- **More narrators identified, by their teachers and students (NR-ID3).** The matcher (isnady-narrators-16):
  - a bare name ("سفيان", "يحيى", "عبيد الله", "أبي سلمة") whose neighbour on ONE side only is known is the
    candidate that neighbour is seen with in at least six chains read whole, five times as often as any other (the
    critics' tamyiz al-muhmal);
  - "عن أبيه" is the father as the son's own nasab in the rijal work names him, found as an entry of his own —
    "سهيل بن أبي صالح ذكوان" → Dhakwan Abu Salih, "عبد الله بن أبي قتادة" → Abu Qatada, "عمر بن حفص بن غياث" →
    Hafs b. Ghiyath — when the entry carries his name and one more thing of the nasab (the grandfather, the kunya, a
    nisba) and is of the son's generation or before.
  21,507 more links identified (344,822 → 366,314); al-Bukhari 74.7% → 79.8%, Muslim 77.6% → 81.3%, Abu Dawud
  74.3% → 78.3%, al-Kafi 63.5% → 65.2%. The new identifications break the order of generations or the years of death
  far less often than the ones before (18 in 21,507 against 156 in as many). The narrators are identified again once,
  on the first start.

## [0.5.2] — 2026-10-25

- **Only what the text says is drawn, as the science of hadith reads it (2026-10-25: "Hadis ilmi cercevesinde
  yap demistim!").** 0.5.0 and 0.5.1 joined chains on their own suppositions; they are taken back (isnady-isnad-15):
  - "بهذا الإسناد" (Muslim's way): the road stays as it is written, and the chain of the hadith before it is drawn
    beside it, marked "from the hadith before" and kept out of the statistics. "مثله", "نحوه", "بمعناه" speak of
    the wording of the text, not of its chain, and complete nothing. Sahih Muslim reaches the Prophet ﷺ in 69.5%
    of the roads as written (0.5.0 said 81.9%, counting the completed ones);
  - a chain is borrowed from the hadith before only where the book says so: "وعنه" (from him), "وبهذا الإسناد",
    "وبإسناده". A text that merely goes on from the one before ("ونهى عن …", "قالت: …", the Musnad's pieces) is
    said to have no chain of its own, and none is drawn (589 hadith);
  - the books that cite without chains (Bulugh, Riyad, Mishkat): the Companion is shown only where the text names
    him; "وفي رواية لمسلم" no longer takes the Companion of the hadith before;
  - two roads whose meeting the text does not name (a tahwil, al-Kulayni's second road without "جميعاً") are no
    longer joined "at one depth": each is drawn as far as it is written;
  - a text is called "the compiler's own words" only where he says so ("قال أبو عيسى", "قال مصنف هذا الكتاب",
    "قلنا", "فإن قيل"); otherwise "the book gives the text without a chain".
  The chain page and the CLI say so on every borrowed chain ("taken from the hadith before it … not counted in the
  statistics"), and the card of a search result marks it "بهذا الإسناد".
  Hadith with no chain drawn: 1,314 (589 going on from the hadith before, 484 given without a chain, 216 drawn
  compiler → … → the Prophet ﷺ / the Imam, 25 the compilers' own words) — more than 0.5.1's 385, because the chains
  it supposed are no longer drawn as their own. The chains are read again once, on the first start.

## [0.5.1] — 2026-10-25

- **No chain is left unread (2026-10-25: "arkadasim hepsini coz demistim!").** The reader of the chains
  (isnady-isnad-14) reads the last 276 problem chains of 0.5.0 to the end:
  - a story after the chain ("قال قلت لأنس: حدثنا …", "سمع المسلمون ببدر") ends it where it was read, and names read
    on after a story are kept only while they are names: they are checked against the first words of the names of
    every chain read whole (a new list shipped with isnady, `assets/sources/name_words.txt`);
  - two narrators at one link with nothing named after them ("وراشد بن سعد وغيرهما قالوا …"), a "ح" that closes the
    text (the other road is the next hadith) and a full stop before a sentence keep the road as read;
  - "قالت زينب فدخلت …", "قال أبو حازم …" take the chain of the hadith before, to the narrator who goes on speaking;
    "قال أبو عيسى قال محمد بن بشار سألت يحيى …" and "باب … حدثني عن مالك أنه بلغه" are read from their first narrator;
  - the Shia books: an Alid's nasab that ends "بن علي بن أبي طالب عليهم السلام" goes on to the next narrator; the
    editor's brackets ("[عن أبيه]") are read through; "رجال الكشي:", "التهذيب: بإسناده عن …", "قال الشيخ … مصنف هذا
    الكتاب: حدثنا", "قال أبي رحمه الله قال سعد", "أحمد بن مهران رحمه الله رفعه"; a second road from the compiler
    meets the first where it names the first one's narrator (two roads left unread 27 → 0); the numbers of the
    edition ("2-120", "[8/42]") are no longer read as a narrator (about 1,000 such links gone).
  Chains left unread: Sunni 247 → 0, Shia 29 → 0; hadith with no chain drawn 483 → 385 (216 drawn compiler → … →
  the Prophet ﷺ / the Imam, 169 the compilers' own words). Sunni identified 287,199 → 287,487. The chains are read
  again once, on the first start.

## [0.5.0] — 2026-10-25

- **Every hadith with a chain is drawn with it (2026-10-25: "tamamda senedsiz kalmasin … Hepsini hic eksik
  kalmayacak sekilde coz").** The reader of the chains (isnady-isnad-13) no longer stops where a chain goes on:
  - after words not understood, a pair of teachers it could not split, or a full stop, it reads on from the next
    term of hearing ("قال قلت لأبي أسامة: حدثكم …", "قالا سمعنا قيسًا", "عن مسعر وغيره"); after a Companion the
    words are his story and the chain ends with him;
  - a road that stops at a narrator and says "بهذا الإسناد", "بمثله", "نحوه" (Muslim's way) goes on as the chain of the
    hadith before it does, from that narrator: Sahih Muslim reaches the Prophet ﷺ in 81.9% of its chains (70.4%);
  - every tahwil is drawn, each road its own chain, a road that names a narrator of another going on as that one;
  - the man not named: "حدثني من شهد النبي ﷺ", "عمّن صلى مع رسول الله ﷺ", "عن رجل من القوم الذين سألوا عمر";
    "فأخبرني", "قلت لعائشة: أخبريني", "أن رجلاً سأل ابن عمر"; the Musnad's pieces without a chain ("ثم قالت …",
    "قال: وقال رسول الله ﷺ") take the chain of the hadith before;
  - the books that cite without chains name their Companion ("ولأبي داود من حديث أبي هريرة", "وعن جابر نحوه") or
    take the Companion of the hadith before ("وفي رواية لمسلم"); al-Dehlawi's Forty and al-Mu'min, which give the
    words of the Prophet ﷺ or the Imam alone, are drawn as the compiler → … → him;
  - the Shia books: a second road from the compiler without "جميعاً" is read whole and both roads drawn
    (232 → 27); "بإسناده عن …", "بإسناده رفعه", "أبي رحمه الله قال سعد بن عبد الله عن …"; "وبهذا الإسناد عن X" whose X
    is not in the chain before draws its own narrators (bi-isnadihi left unread 397 → 2); "قال سعد: …" (al-Tusi) is a
    link; what is the compiler's own word (a date, a note on a narrator) is said to be so.
  Hadith with no chain drawn: 1,950 → 483 (of them 213 now drawn compiler → … → the Prophet ﷺ / the Imam, 184 the
  compilers' own words); chains left unread: Sunni 2,001 → 247, Shia 1,058 → 29. Links 513,880 → 527,724; Sunni
  identified 279,943 → 287,199. The chains are read again once, on the first start.

## [0.4.9] — 2026-10-25

- **Ten thousand chains that stopped halfway are read to the end (2026-10-25: "10bin senet az mı????!!!! Bunları da
  düzelt").** The reader of the chains (isnady-isnad-12) now reads what kept a chain of the Sunni books "kept
  whole":
  - the Musnad of Ahmad, written without commas: a name ends where the story begins ("عن عائشة أنها كانت تقول",
    "عن أبي بكر أنه سمعه حين …", "وكان عاملاً على توج", "في بيت قتادة"); two teachers at one link with no comma
    ("حدثنا سفيان وشعبة عن منصور", "قتادة وثابت"); "قال قال إسرائيل قال أبو إسحاق عن زيد"; "قال لي ابن أبي نجيح";
    "قال كان محمد بن جبير يحدث عن معاوية"; "قرأت على عبد الرحمن: مالك عن …"; "وجدت في كتاب أبي بخط يده";
  - which teacher said which word, in every form of Muslim's and Abu Dawud's: "قال إسحاق أخبرنا وقال الآخران
    حدثنا جرير", "- قال ابن أيوب حدثنا إسماعيل -", "قال عفان عن ابن بريدة", "- المعنى - قالا", "- واللفظ لحرملة -";
  - three or four teachers before "قالوا"/"كلهم", "عبد الرحمن ومجمع ابنا يزيد", "انهما أخبراه", "سمعا";
  - al-Bukhari's asides between "ـ … ـ" ("عن أبي عبيد ـ اسمه سعد بن عبيد ـ"), a blessing between them is no aside;
  - a narrator's doubt: "عن أبي هريرة أو عن أبي سعيد - شك الأعمش -" (both, as two roads), "أو أخيه سليمان",
    "حدثني أو أخبرني"; "عن رجل لم يسمه"; "عن مسعر وغيره"; "غير مرة"; "ثقة حدثنا";
  - new terms with their meaning: "كتب إليّ" (wrote to me), "وجدت في كتاب" (found in writing, wijada), "بلغه عن"
    / "بلغني عن" (it reached him), "سأل" (he asked); also "حدثتني", "أخبرتني", "حدثكم", "سمعه من", "قلت لأبي
    أسامة: حدثكم عبيد الله …", "أن رجلاً سأل ابن عمر" (Ibn Umar the one asked);
  - al-Bukhari's citations without a chain of hearing ("وقال الليث حدثني جعفر", "وقال لنا أحمد بن حنبل"): the man
    cited is the first link (qala);
  - a tahwil whose meeting nothing names: the two roads are of one depth to there; road A's second teacher at a
    link is a road of its own; "عائشة" and "عائشة بنت طلحة" are two women;
  - the books that cite their hadith without a chain (Bulugh al-Maram, Riyad al-Salihin, Mishkat, the Forty of
    al-Dehlawi, al-Mu'min) say so — "no chain: the book cites the text without one" — instead of "does not start
    with a transmission term"; the Musnad's "وقال رسول الله ﷺ …" and "وبإسناده" take the chain of the hadith before,
    and al-Kafi's or Thawab al-A'mal's "وبهذا الإسناد عن أحمد بن أبي عبد الله …" that chain to the man named, then
    its own narrators.
  In the Sunni books, chains (first roads) kept whole fell from 10,214 to 2,001 — "words not understood" 6,596 →
  1,515, tahwil 788 → 90, two at one link 923 → 99 — and 513 more are books that give no chain. Links read
  448,822 → 513,880; Sunni links identified 232,106 → 279,943 (68.2% → 69.2%). Sahih Muslim is read whole in 96.7%
  of its chains (74.9% before), al-Bukhari 97.0% (89.9%), Abu Dawud 95.9% (85.0%). The Shia books are read as
  before (their own terms). The chains are read again once, on the first start.

## [0.4.8] — 2026-10-25

- **More chains read to the end: Muslim's way of writing them (2026-10-25, the big problem of this release).** The
  reader of the chains (isnady-isnad-11) now understands what stopped it in a thousand chains of the Sunni books:
  - a narrator made plain in dashes — "حدثنا عمارة، - وهو ابن القعقاع - عن أبي زرعة" (with "وهو" as with "يعني");
  - the compiler's note on whose wording it is — "- قال ابن نمير حدثنا سفيان -", "- واللفظ له -",
    "- وهذا حديثه -" — no link;
  - which of two teachers said which word — "حدثنا عثمان وإسحاق، قال إسحاق أخبرنا جرير، وقال عثمان حدثنا
    جرير، عن منصور": Jarir once, then Mansur;
  - a narrator quoted before he goes on — "حدثنا حجاج، قال قال ابن جريج أخبرني محمد";
  - the one asked — "قال سألت عائشة عن …", "قال سئل أنس": the last link, with its own term ("I asked", "was
    asked");
  - a long nasab of eleven to thirteen words ("عبد الله بن أبي بكر بن محمد بن عمرو بن حزم");
  - where the two roads of a tahwil (ح) meet: "ليث" and "الليث", "أبو حيان" and "أبي حيان", "أنسا" and "أنس",
    "ابن عمر" and "عبد الله بن عمر", "ابن وهب" and "عبد الله بن وهب", a name and its nisba, and "حدثنا محمد بن
    فليح، حدثني أبي" meeting a road that ended with Fulayh. Muslim 93 now shows its two chains.
  In the Sunni books: 6,775 more links read (337,712), 1,221 more chains reaching the Prophet ﷺ or their end,
  326 more roads; chains kept whole fell from 12,042 to 10,967 — "words not understood" from 7,385 to 6,596,
  unsplit tahwil from 1,039 to 788. The chains are read again once, on the first start.
- **"حدثني أبي" is the father of the narrator before.** The matcher (isnady-narrators-15) read a lone "أبي" as the
  kunya "Abu" (698 candidates), and the neighbours then picked a stranger: in Muslim 93 'Ubayd Allah b. Mu'adh's
  father was al-Mu'tamir. It is now the father, read from the son's full name — Mu'adh b. Mu'adh al-'Anbari — and
  said as "his father" with whose. 1,034 more links identified. Turkish no longer doubles the apostrophe after a
  name ending in 'ayn: "Nâfi'den", not "Nâfi''den".
- **Random hadith always shows a chain (2026-10-25: "rasgele hadis dediginde bazen hicbirsey cikmiyor").** It picks
  among the hadith whose chain was read; Riyad al-Salihin, Mishkat, the Forty of al-Dehlawi and other books give
  many hadith without one, and such a pick showed an empty page. A hadith without a chain now says so — the book
  gives it without one, or why none could be read — above its text.
- **isnady's log, as VenvStudio has it (2026-10-25: "isnady icin bir log sistemi ---> venvstudio daki gibi").**
  `logs/isnady.log` in the data folder: every start with a banner (version, Python, PySide6, system, data folder,
  profile, database, books), then a line for what isnady did — a page drawn, a search and its time, an import, an
  export, the chains read, the narrators identified, the statistics computed, a cache cleared, a reset — and every
  error with its traceback; 2 MB, five older files kept. A hard crash writes `logs/crash_<time>.log` with every
  thread's stack. **Help → Log…** (Ctrl+Shift+L) follows it live, filters errors or a text, makes it larger or
  smaller, copies it with the version at its head, opens its folder, removes what is older than a day or clears it;
  `iy log` (`-n`, `--level error`, `--grep`, `--follow`, `--crash`, `--files`, `--before`, `--clear`) does the same
  on the command line, and every `iy` command is logged. `log.level` debug says more.
- **Statistics out of isnady, piece by piece or whole (2026-10-25: "Istatistik kismindaki detaylari veya grafikleri
  ayri ayri ya da tam disari aktarabilmemiz lazim").** Every finding on the Statistics page has a ⤓: its chart as a
  picture (PNG, SVG), a PDF or on the clipboard, its figures as CSV, Excel, JSON or Markdown. The page's **Export**
  writes this section or every section as one PDF or one web page (charts and their tables), every table as one
  Excel workbook with a sheet each or as CSV files in a folder, and the computed results as JSON. File → Export…
  and `iy export statistics [BOOK] --tradition shia` write the results as JSON too.
- **Export: every language with one click (2026-10-25: "tum diller sec diye birsey de yok").** The languages of an
  export are ticked in a list with All and None, like the books.

## [0.4.7] — 2026-10-25

- **Exporting hadith works again.** In 0.4.5 and 0.4.6 every export of hadith — a book, several books, numbered
  hadith or search results, in any format — stopped at once with "TypeError: argument of type 'module' is not
  iterable": the name kept for the chapters' titles was taken over by the module that gives the books' names in
  the interface language. Each now has its own name; every format was written again and read back (JSON, JSON
  Lines, CSV, TSV, Excel, Markdown, HTML, text, EPUB, Word, SQLite, PDF).
- **The README and its screenshots are up to date on GitHub, PyPI and npm (2026-10-25: "readme ve screenshotlari
  guncellemedin. 3 ayri yerdeki readme").** Every screenshot was taken again: Books and Isnad Chains with the
  number, the last number, the place in the book and ⏮ ‹ › ⏭; Settings → Books and languages with the languages in
  their order; and three new ones — Settings → Reset with its three cards, the Export dialog writing every book as
  one EPUB with its progress bar, and the same export going on in the bar at the bottom of the window. The text
  says what 0.4.3–0.4.6 brought (going through a book, the language order, several books at once, big exports
  beside the window, statistics kept across versions), and the roadmap no longer lists what is done.
  `tools/make_screenshots.py` takes the three new ones too.

## [0.4.6] — 2026-10-25

- **Statistics are not computed again for nothing (2026-10-25: "neden surekli istatistik kismini hesapliyor … eger
  cok buyuk bir degisiklik yoksa neden surekli bunu yapiyor?").** Every new version of isnady deleted the saved
  statistics with the rest of what it had computed, so Statistics worked everything out again after each update. Now
  the saved statistics are kept across versions: each carries the fingerprint of what it was computed from (the
  hadith, the narrators identified in the chains, the verdicts, the grades, the books switched off) and the method
  of its analysis, and is computed again only when one of these changed — after an update that identifies
  narrators differently, for example, but not after one that only changes the window. The other kept files
  (`cache/`) are still made new on a new version.

## [0.4.5] — 2026-10-24

- **Big exports beside the window, with a progress bar (2026-10-24: "epub olarak hepsini tum dilleri ile export
  etmesini istedim. cok cok uzuyor ama en azindan ayri bir threat olabilir, bunun disinda progress bar da
  olabilir").** Every export, PDF too, runs in a thread of its own. The dialog and the bar at the bottom of the window
  show how far it has come (a bar with the percentage, "36,912 / 99,567", the book being written, the time gone and
  about how long is left) and a Stop button; the dialog is no longer modal and can be closed — the export goes on,
  and the bottom bar says where the file was written ("Show in folder"). Stopped, the unfinished file is removed;
  closing isnady during an export asks first. `iy export` shows the same bar on the terminal, and Ctrl+C stops it.
- **Faster, and in little memory.** The hadith are read and written one after another: an EPUB, Word, HTML,
  Markdown, text, JSON, JSON Lines, CSV or TSV file grows while the hadith are read, instead of every book being
  gathered in memory first. Every book in every language with the chains as one EPUB (99,567 hadith, 51 MB): 55
  seconds and 295 MB instead of 96 seconds and 1.2 GB on the same computer. Each name of a chain is read once
  (not again in every chain it stands in), each chapter title is asked once, and telling Arabic from other text
  costs a fraction of what it did.

## [0.4.4] — 2026-10-24

- **Going through a book with ease (2026-10-24: "kitaplari rahat dolasmak lazim! Max hadis nerede???? max sayfa
  numarasi????? Isnad Chain de de ayni durum var!!!").** On Books and on Isnad Chains the hadith number has the
  book's last number beside it ("/ 7563"), where the hadith stands among the book's ("hadith 36 of 7,467 in this
  book") and ⏮ ‹ › ⏭ for the first, previous, next and last hadith. Books also goes to a chapter by its number
  ("34 / 57") with the first and last chapter a click away, and to any hadith by its number, opening its chapter
  where it stands. On Isnad Chains the book list is wide enough to read and nothing is cut off at the right.
- **The languages in your own order (2026-10-24: "Dilleri (Arapca disinda) yerlerini duzenleyebilmemiz lazim").**
  Preferences → Books and languages lists the languages to tick and to drag (or move with the arrows); Arabic always
  stays first, Default puts the others back from A to Z. The texts of every hadith card, the chain said in words, the
  language lists of the sidebar, Books and Export follow. `iy config set view.language_order Turkish,English`.
- **Several at once in Export and Import, or all of them (2026-10-24: "birden fazla kitap/..... secilebilir olsun.
  Hepsi de olsun").** Books are ticked in a list with All, None, Sunni and Shia: together in one file, or each in its
  own file in a folder (isnady books always so); the isnad network from the books ticked; several profiles, each in
  its own file. Import takes several files at once and says how each went. `iy export book bukhari muslim`,
  `iy export book all|sunni|shia --separate -o FOLDER`, `iy export network bukhari muslim`, `iy import-data
  bookmarks a.json b.csv`.

## [0.4.3] — 2026-10-24

- **The chain of more hadiths is read to the end (2026-10-24, Muslim 93: "hala senedlerini neden goremiyoruz bazi
  hadislerin").** When one man is named twice with a comma between — "حدثني أبو خيثمة، زهير بن حرب" (his kunya, then
  his name) — the reader took the second half for a new, nameless link and stopped there with "…". It is now one
  man. 2,111 more links in the chains of the six books are read and given to a narrator; the "words not understood"
  fell from 7,861 to 7,385.
  - Abu Khaythama Zuhayr b. Harb, Muslim's teacher, is found: Ibn Hajar's Taqrib spells his kunya "أبو خثيمة", so
    he was never matched and 11 of his chains were given to Ahmad b. Abi Bakr. A bare "Abu Khaythama" is left open
    when two men carry it.
  - "Ebû Hîsme" → "Ebû Hayseme": a comma stuck to a name no longer stops it from being read from the word list.
  - When the chains are read again (once, on the first start: about a minute and a half), every narrator is found
    again with all the evidence; before, only the new chains were looked at and many narrators were lost.
  - A chain still stops where the book joins a second chain to the first ("ح", tahwil): the first road is shown,
    the second is not yet split (ISN-TAH).
- **Reset is clear (2026-10-24: "hicbirsey anlamadim reset kisminda, sanki birbirinin ayni").** Settings → Reset now
  shows three cards — 1. Only the settings, 2. Only the books, 3. Everything — each listing what is deleted and what
  is kept, with its own coloured button and its own question before anything is deleted. Reset is no longer in the
  Edit menu (2026-10-24: "tools altinda direkt reset olmasin"); `iy reset` is unchanged.
- **The Settings window opens large (2026-10-24: "veri kaynaklari kismina girdigimde pencereyi genisletmemiz
  gerekiyor").** Most of the screen, and its pages never scroll sideways: on Data sources the book titles, tags and
  buttons wrap onto a new line when the window is narrow.

## [0.4.2] — 2026-10-24

- **Export and import of everything, each in many formats (2026-10-24: "herseyin ayri ayri farkli formatlarda
  export/import edilebilirligini istiyorum. Ister bookmarklar ister profiller, ister kitaplar!").** File → Export…
  (Ctrl+E) and File → Import… (Ctrl+Shift+E), with a preview before writing; an **Export** link on every hadith card;
  the Bookmarks page's export and import open the same dialogs.
  - **Hadith** by number (bukhari:1, bukhari:5-10), **search results**, a **book or a chapter**: JSON, JSON Lines,
    CSV, TSV, Excel (XLSX), Markdown, HTML, text, EPUB, Word (DOCX), PDF, SQLite — each hadith with its chapter,
    texts in the languages chosen, grades and chains (Arabic, Turkish, English). A book also as an **isnady book**,
    isnady-data's own format, which comes back in as a book (a source of your own); an export in JSON, JSON Lines,
    CSV or TSV comes back too, each hadith to its own book.
  - **Bookmarks** (JSON with the folders, JSON Lines, CSV, TSV, Excel, Markdown, HTML, text, PDF; imported from
    JSON, JSON Lines, CSV, TSV, into a folder or replacing), **narrators** of a tradition (tables, PDF, SQLite), the
    **isnad network** — who narrated from whom, how often — for Gephi and yEd (GraphML, GEXF, CSV, JSON),
    **settings** (only the ones changed), a **profile** (isnady profile or JSON) and a **backup** of everything of
    yours (settings, place, bookmarks, the list of the books).
  - PDF is drawn by Qt, so Arabic is joined and set right to left; Excel, Word and EPUB are written without any
    extra package (core/formats.py, core/transfer.py).
  - `iy export WHAT … -f FORMAT -o FILE` (`--chapter`, `--language`, `--no-chains`, `--tradition`, `--list`) and
    `iy import-data WHAT FILE` (`--replace`, `--folder`, `--name`).

## [0.4.1] — 2026-10-24

- **The content languages can be chosen again (2026-10-24: "diller secilmiyor").** With "All languages" on, a click
  on one language changed nothing and every click closed the menu. The languages are now ticked in place — "All
  languages" ticks or clears them all — the menu stays open while they are ticked, and the choice is applied when it
  closes (the Content button at the bottom of the sidebar and View → Content Languages).

## [0.4.0] — 2026-10-24

- **The chain's words, closer to the Arabic and with its manners (2026-10-24, Bayram's screens).** "عمه أبي سهيل"
  is "Mâlik b. Enes'in amcası Ebû Süheyl b. Mâlik" (it was "Amh Ebû Süheyl"), and Isnad Chains names each link as
  the chain does — "Nâfi' b. Mâlik'in babası Mâlik b. Ebî Âmir", not "Babası". On road A a Companion carries
  "(r.a.)" / "(RA)" and the Prophet "(s.a.v.)" in Turkish; after "b." and "bint" Turkish writes the kunya in the
  genitive (Ebû Bekr b. Ebî Şeybe, Mâlik b. Ebî Âmir, Hind bint Ebî Ümeyye). On a card the compiler heads the
  chain — he is the "us" of "narrated to us" — and an arrow stays with the name it points to, so that a line never
  ends on an arrow.
- **Language settings on every card.** Beside "Other languages" (or alone), **Language settings** opens Settings →
  Books and languages.
- **Back to zero (2026-10-24: "tum config'i silme olsun. Tum kitaplari silme de olsun. Sifir duruma
  getirebilelim").** Edit → Reset… (Settings → Reset): delete all settings, all books (with the narrators, the
  search index and all that was computed; the database file small again), or everything — books, settings,
  bookmarks and the downloaded data. `iy reset settings|books|all [--yes]` (core/reset.py).
- **A book's numbers said as numbers.** Isnad Chains shows "numbers 1 – 7563 · 7,583 hadith" and says why the last
  number and the count differ (missing and split numbers, a book beginning at 0).
- **"His father" says whose father (2026-10-24: "babasi-kardesi gibi kavramlar bir supheli. Kimin babasi, kimin
  kardesi?").** Under the chain, a relative named only as such — أبيه، جده، أمه، أخيه، عمه، ابنه، مولاه — now says whose
  relative he is and, when isnady has identified him, who he is: "Hişâm b. Urve'nin babası Urve b. ez-Zübeyr'den" /
  "from Hisham b. Urwa's father, Urwa b. al-Zubayr". "عن أبيه عن جده" is the grandfather of the man before the
  father ("Sâlih b. İbrâhim'in dedesi Abdurrahman b. Avf'tan"); "أمه أسماء" is "Hişâm'ın annesi Esmâ …". On the
  cards, in Isnad Chains and in `iy chain --lang`.
- **The books offered at every start until there are some (2026-10-24: "ilk calistirildiginda … otomatik acip icine
  aktarmayi sorsun! Tek bir onaylama ile kitaplarin hepsini yuklesin").** With no book in the database, isnady asks
  at each start — not once only — and **Import all** brings every hadith book and rijal work of isnady-data in the
  background. The command line says the same and names the one command: `iy catalog import --all`.

## [0.3.9] — 2026-10-24

- **The chain's words right under its names (2026-10-24: "tam altinda olsa daha guzel olurdu. Ayni sekilde
  oklarla").** On a hadith card each Arabic name of the chain now has its piece of the chain written right under it,
  in each language the card shows, between the same arrows: "Abdân bize rivayet etti" · "Ebû Hamza'dan" ·
  "el-A'meş'ten" · … · "Hz. Peygamber ﷺ'den" (English: "Abdan narrated to us" · "from Abu Hamza" …), instead of one
  sentence below the chain. Isnad Chains keeps the whole sentence under the Arabic text.

## [0.3.8] — 2026-10-24

- **The chain in your languages, under the Arabic (2026-10-20: "Senedlerin hepsi arapça ---> altina gosterilen
  dillerde de gosterilsin arapcasinin altina!").** On every hadith card (Search, Books) and under the Arabic text of
  Isnad Chains, the chain is said again in the languages the texts are shown in — Turkish and English so far — link
  by link as the Arabic says it: each name read from the chain's own wording, with the term that brings it
  ("Kuteybe b. Saîd bize rivayet etti, Leys bize rivayet etti, Yezîd b. Ebî Habîb'den, … Hz. Peygamber ﷺ'den" /
  "Qutayba b. Sa'id narrated to us, … from the Prophet ﷺ"). Turkish puts the case on the name by vowel harmony
  (Leys'ten, Enes'ten, babasından, Ömer b. el-Hattâb'ı işittim); "his mother Asma' …", "his father" and "رضي الله
  عنها" are read as such; a Shia chain ends at its Ma'sum (İmam Ca'fer b. Muhammed es-Sâdık'tan) or says it is
  raised. `iy chain BOOK NUMBER --lang tr,en`.

## [0.3.7] — 2026-10-24

- **Narrators, Books and Scholars open on the Sunni ones (2026-10-20: "ilk açıldığında default Sunni Raviler gelsin
  — kitaplar ve alimler içinde!").** All and Shia are a click away and the choice holds while isnady runs; a Shia
  narrator, book or scholar opened from another page shows his own road (no longer "All"). The Books page no longer
  carries the last shelf over to the next start. `iy book` and `iy scholar` list the Sunni ones (`--tradition shia`
  or `all`); `iy narrator --famous` the Companions (`--tradition shia`, `all`).

## [0.3.6] — 2026-10-20

- **The famous Companions, however they are written (2026-10-20: "Ebubekir'in diğer isimlerini bilmeyen nasıl
  bulacak? … Omer ibn Hattap ya Umar bin Hattab da yazmış olabilirdim").** ★ Famous Companions on the Narrators page
  and in the Genealogies, and `iy narrator --famous`: the four Caliphs, the ten promised Paradise, the Mothers of the
  Believers, the Prophet's household, those who narrated most and some forty more, group by group, each by the name
  people know him by ("Hz. Ebû Bekir es-Sıddîk (r.a.)", "Abu Bakr al-Siddiq (RA)", أبو بكر الصديق رضي الله عنه); on
  road B, Ashab al-Ijma' from al-Najashi, never in one list with the Companions (core/famous.py). Typed in any
  search of narrators, a famous Companion comes first whichever way he is written — "Ebubekir", "Ebubekr", "Ebû Bekr
  es-Sıddîk", "Abu Bakr", "Hz. Ömer (r.a.)", "Omer ibn Hattap", "Umar bin Hattab", "Osman", "Uthman", "Hz. Ali",
  "Ayşe", "Aisha", "Aysha", "Ümmü Seleme", أبو بكر الصديق; "Hattab" alone is 'Umar.
- **Namesakes told apart.** The names the Genealogies find carry their tabaqa, death year and how often they are in
  the chains: 'Umar b. al-Khattab the Caliph (tabaqa 1, d. 23) is no longer one of three alike.
- **Umm Salama and Abu Umama found in the chains.** "أم سلمة" is the Mother of the Believers (Asma' bt. Yazid, also
  called so, is named Asma' in the chains), "أبو أمامة" al-Bahili, "أبو بكر الصديق" Abu Bakr (his entry begins with
  'Abd Allah b. 'Uthman): 839 links more, none changed; Sunni links identified 67.8% → 68.1% (matcher
  isnady-narrators-13 — the narrators are matched again once, under a minute).
- **"Abi" is Abi again.** Since 0.3.5 every "أبي" not known as part of a name pair was read "Übey" (Ubayy): Hind bt.
  Abi Umayya was "Hind bint Ubayy Umayya" — 971 names read right again. "أبي" before "بن" stays Ubayy (Ubayy b.
  Ka'b, his son 'Abd Allah b. Ubayy b. Ka'b), and so after a kunya's "Abu" (Abu Ubayy b. Umm Haram).

## [0.3.5] — 2026-10-18

- **No one made a teacher he was not (2026-10-18: Abu Hurayra's line of learning).** Read anew, the chains no longer
  put on a narrator's line of learning men who never taught him:
  - the Prophet ﷺ named by his kunya — "سمعت أبا القاسم ﷺ", "حدثني خليلي", "حدثنا الصادق المصدوق", "سمعت محمداً ﷺ" — ends
    the chain (29 links of Abu Hurayra had been given to Muhammad b. Abi Bakr al-Siddiq, also "Abu al-Qasim");
  - the man a Companion tells a story about is not his teacher: "عن أبي هريرة أنّ سعد بن عبادة قال لرسول الله", "عن عائشة
    أن حمزة بن عمرو قال يا رسول الله", "أن فاطمة بنت أبي حبيش سألت", "أن جبريل أتى النبي ﷺ", "سمعت هشام بن حكيم يقرأ" end at
    the Companion who tells it (core/companions.py: the Companions as the chains name them);
  - a second road after a link is its own chain: "… عن عروة، عن عائشة، وعن هشام بن عروة، عن أبيه، عن عائشة" had made
    Hisham a teacher of A'isha; "وحدثنا فلان", "قال وأخبرني فلان", "، وأبي الزناد، عن الأعرج" after a Companion and Muslim's
    "ح وحدثنا … قالا" (which had met the first road at the wrong man) are read the same way; a road begun again without a
    sign is cut where the narrator is named the second time;
  - "عائشة، زوج النبي ﷺ قالت" is A'isha (the title had swallowed her name), "أن ابن عباس أخبره أن النبي ﷺ" keeps
    Ibn 'Abbas, "وابن، عباس" (a comma some editions put in a name) is one name, "سمع من أبي هريرة" is Abu Hurayra.
  Sunni links identified 66.7% → 67.8%, Shia 51.1% → 51.6%; parser isnady-isnad-9, matcher isnady-narrators-12 — the
  chains are read again once (about a minute and a half).
- **Two neighbours that cannot both be right are not left so.** A narrator his own teacher, a teacher four tabaqat
  after his student or six before him, or one who died eighty years after him: the less certain identification is
  left open ("أبو عمران الجوني" had been the later Baghdadi of that name, "حماد عن ثابت" Thabit b. al-Dahhak, "حدثني
  عمي" al-'Ammi). "عن جده عبد الله بن الزبير" is the man the chain names, "عن أبيه، عن جده" the father's father; on road B
  the narrator al-Kulayni's roads meet at after "جميعاً" is no longer named twice.
- **Ubayy b. Ka'b** is read as Ubayy, not "Ka'b b. Qays" known by a kunya "أبي".

## [0.3.4] — 2026-10-18

- **Everything named opens (2026-10-18: "hâlâ tıklanmayan yerler var").** On Isnad Chains a narrator's whole card
  opens him (before, only the small Arabic line did); the book at the top opens the hadith in its book; the Prophet ﷺ
  at the end opens his life in the Genealogies, in the tree of Quraysh, with al-Shama'il and Ibn Hisham's Sira to
  read (on road B, the Imam the chain reaches); a name not identified looks for its narrators on Search. The chains
  on the cards of Search and Books open the same way, chip by chip. The books of the overview open their first
  chain; a narrator's teachers and students open through the window, so Back returns; a mark of one book (خ, م …)
  opens that book; a scholar's own books open from his page; every teacher and student named in a life looks for
  himself among the narrators.
- **One in two of the Shia chains' narrators identified (NR-ID2 on road B).** al-Kulayni's teachers named short
  ("'Ali b. Ibrahim" b. Hashim al-Qummi, "Muhammad b. Yahya" al-'Attar), the nisbas and kunyas the chains use alone
  (al-Sakuni, al-Nawfali, Abu Basir, al-Halabi, Ibn Faddal, Ibn Muskan, Safwan) and the bare names their neighbours
  tell apart ("Muhammad b. Yahya from Ahmad b. Muhammad" is Ibn 'Isa, "Hammad from al-Halabi" Hammad b. 'Uthman,
  "Hammad from Hariz" Hammad b. 'Isa). "From his father" is read from the son's full name once he is known ("'Ali b.
  Ibrahim from his father" is Ibrahim b. Hashim), never from a father named by his kunya or his ism alone, which had
  matched the wrong man. Shia links identified 42.4% → 51.1%, Sunni 66.0% → 66.7%; matcher isnady-narrators-11, the
  chains are read again once.
- **Scholars named in the interface language.** The Hadith Scholars list and the scholar cards of Search show the
  name in the interface language on top ("Buhârî", under it "Buhârî (Muhammed b. İsmâil)"); before, the English name
  stood above the Turkish one.

## [0.3.3] — 2026-10-18

- **Two of every three narrators of the Sunni chains identified (NR-ID2).** The Taqrib's unnamed men ("'Ata' b. Yasar
  from one of the Companions … he is Abu Hurayra") are no longer matched to a name — they had taken Abu Hurayra,
  Malik and others out of thousands of chains. Names the chains use that the Taqrib does not list are added ("Ibn
  Shihab" al-Zuhri, "Ibn Mas'ud", "Ibn Numayr" father and son); the Muwatta's chains begin with Malik himself; a chain
  of one link in Mishkat, Riyad al-Salihin or Bulugh al-Maram is the Companion; the two Sufyans, the two Hammads and
  the three Hishams are told apart by the students and teachers that show each ("al-Humaydi from Sufyan" is Ibn
  'Uyayna, "Abu Nu'aym from Sufyan" al-Thawri, "Hisham from his father" Ibn 'Urwa); "from his father" is read again
  once the narrator before it is known; and last, a bare name still open is the famous man of that name when nothing
  else excludes him ("Anas", "Malik", "Shu'ba", "Ibn 'Umar"; confidence 0.5). 66.0% of the Sunni links are identified
  (52.6% before), about 262,000 in all; pointing at a narrator in a chain says how he was identified, and `iy chain`
  marks the ones read from their neighbours or as the famous one. The chains are read again once (about half a
  minute).
- **Recent searches (S4).** The last twenty searches on the Search page, a click to search again and one to forget
  them; kept with the profile. `iy search --recent`, `iy search --clear-recent`.
- **Home on the Search page (NAV1).** ⌂ (Alt+Home) brings the page back to how it opens; Esc empties the box.
- **Back and forward (NAV2).** ◀ ▶ in the sidebar, Alt+Left / Alt+Right and the mouse's back and forward buttons
  go through what was opened — narrators, chains, books, scholars, terms, trees — each button saying where it goes.
- **The range of a book's numbers (CH2).** On Isnad Chains the number field shows the book's first and last number
  and how many hadith it has; the arrow keys and the mouse wheel step through them, typing lists the numbers that
  begin so, a number the book lacks offers the nearest one, and **Random hadith** picks one. `iy chain kafi` prints
  the range; a missing number names the nearest.
- **What a bookmark is (BM2).** Every bookmark says its kind and a line on what it is (a narrator's road, tabaqa, death
  and verdict; which tree); places in the Genealogies can be bookmarked too ("Genealogy": a box of the tree of the
  prophets or of Quraysh, a narrator's family or line of learning) and open there. The ☆ says what it adds.
  `iy bookmark add tree prophets:musa`, `iy bookmark list tree`.
- **A new version starts clean (CFG1).** What the earlier version computed (`cache/`, `derived/`) is deleted once and
  computed again; settings, bookmarks, profiles, recent searches, the database and the downloaded works are kept. The
  footer (and the command line) says so once.
- **A page that fails does not stop isnady (ROB1).** It shows a plain card with **Check Installation** and **Data
  Sources**; the details go to `isnady.log` in the data folder. An import cut short (the window killed, the computer
  off) is named on the Search page at the next start, and on the command line.
- **Help → Check for Updates (UPD4).** PyPI and npm, whichever isnady is installed from — both offered, ticked, when
  both are behind — with what is new from the CHANGELOG. `iy update --check`, `iy update --npm`.
- **One language for every book (LANG2).** **File → Data Sources → Languages for every book**: a language added to
  every imported book that has it, or taken out of all of them, in one step (Arabic stays). `iy catalog languages`,
  `iy catalog languages add tr en`, `iy catalog languages remove ur`.
- **The first start (FR1).** With no books yet, isnady offers once to import isnady-data, in the background — the
  window usable meanwhile, the progress in the bar at the bottom.
- **Sunan al-Darimi's chapters in Turkish and English (BK2c).** All 1,382, written from the Arabic of the edition.

## [0.3.2] — 2026-10-18

- **More narrators identified in the chains (NR-ID1).** A name in a chain is now read by its neighbours too: whom the
  same teacher and student are in the chains where they are named in full (in three rounds, a reading kept only when
  it is three times as frequent as the next one), a client named as the "mawla" of his patron, and the well-known
  men a bare name means in a given circle — Ibrahim from 'Alqama is al-Nakha'i, Abu Ishaq from al-Bara' al-Sabi'i,
  al-Hasan from Anas al-Basri. A Companion whose generation the Taqrib leaves empty is read as a Companion.
  About 218,000 links are identified (52.6% of the Sunni chains' links, 42.4% of the Shia); Anas b. Malik now in
  1,295 chains, Nafi' in 2,037. The chains are read again once, the first time isnady opens (about half a minute).
- **Search in several languages at once (LANG3).** The language of the search is a list to tick: Arabic and Turkish
  together, say. The languages named in the Preferences are shown in the interface language.
- **All books in the Statistics (BK1).** The book list begins with *All books*: every section measured on both roads
  at once, each road under its own heading, never added together. `iy stats corpus --book @all` (with `--csv`, a
  folder for each road).
- **The Musnad's Companions in Turkish and English (BK2b).** All 1,252 chapters of Musnad Ahmad — the musnad of each
  Companion — are named in Turkish and English as well as Arabic, with the honorific the heading has: "Hz. Ebû Bekir
  es-Sıddîk (r.a.) müsnedi", "Musnad of Abu Bakr al-Siddiq (RA)".
- **Profiles (PRF1).** Several people on one isnady, each with their own settings, place in the books and bookmarks:
  **File → Profiles** — new, switch, rename, delete, export to one `.isnady-profile.zip` file and import it on another
  computer. The books and the database are shared; the first profile is the data folder itself, so nothing moves.
  `iy profile list|new|use|rename|delete|export|import`; `ISNADY_PROFILE` for a single command.
- **The Prophet ﷺ in the Genealogies (GEN1-P).** His name opens his life — birth, prophethood, Hijra, passing, family —
  in English, Turkish and Arabic, from Ibn Hisham, Ibn Sa'd, al-Tabari, Ibn Kathir, with al-Tirmidhi's *al-Shama'il*
  to read in isnady and Ibn Hisham's *Sira* in OpenITI.
- **The hadith about a prophet (GEN1-H).** A prophet of the tree opens the hadith that speak of him — the Sunni and the
  Shia books apart, each a click from its place in its book. `iy tree prophets Musa --hadith`.
- **The classical entry beside the written life (BIO2b) and the lives in the tree (GEN1-L).** For 109 written lives
  the entry of al-Dhahabi's *Siyar A'lam al-Nubala'* in its own words (vol. and number), downloaded once on request
  (about 22 MB, OpenITI) and kept in the data folder. `iy life "Abu Hurayra" --source`. The Companions, caliphs and
  Imams of the tree of Quraysh open their lives there, and the Narrators page links back to their place in the tree.
  The side panel of the Genealogies scrolls instead of squeezing its text.

## [0.3.1] — 2026-10-17

- **Musnad Ahmad and Sunan al-Darimi read by their chapters.** The two books come as numbered texts only, and the
  Books page showed each as one chapter, "Without a chapter in the source" (26,363 and 3,367 hadith). isnady now
  keeps their tables of contents, two levels deep: the Musnad in its 13 parts — the Ten promised Paradise, the
  Companions after the Ten, the Household of the Prophet ﷺ, Banu Hashim, the Companions who narrated most, of Mecca,
  of Medina, of Syria, of Kufa, the Ansar, the Tribes — and under them the musnad of each Companion (1,252: Abu Bakr
  al-Siddiq 1–77, 'Umar 78–375, 'Uthman, 'Ali …, Abu Hurayra from 6,822); al-Darimi in its 24 books and 1,382
  chapters. The headings are those of the Maymaniyya edition of the Musnad and the Dar al-Kitab al-'Arabi edition
  of al-Darimi in OpenITI, placed at their hadith by matching the texts (25,571 of 26,363 and 3,332 of 3,367
  directly, the rest by their neighbours). The parts and books are named in English, Turkish and Arabic; the
  Companions and the chapters keep the Arabic of the book. `iy book ahmad` lists them.
- **The lives written with reverence.** All 152 lives, in English, Turkish and Arabic, now name the Companions
  with "(may Allah be pleased with him/her)" — Hz. … (r.a.), رضي الله عنه — the Mothers of the Believers by their
  title, and the imams and scholars with "Imam" and "(may Allah have mercy on him)" — İmam … (rahimehullah),
  الإمام … رحمه الله; the martyrs are "martyred". On road B the Imami narrators and scholars are named with the
  same respect, and the Imams of the Prophet's family as Imam al-Baqir, Imam al-Sadiq, Imam al-Kazim, Imam al-Rida.
  The account of Imam Muslim's last night is told as the sources tell it.

## [0.3.0] — 2026-10-17

- **The lives of the Companions, the Successors, the narrators and the scholars.** A card *Life* on the Narrators
  and Hadith Scholars pages, in English, Turkish or Arabic. 152 lives written for isnady — the Companions who
  narrated most and the ten promised Paradise, the Mothers of the Believers, the Prophet's family, the great
  Successors and their followers, the imams of law and the great critics, the compilers of every book in isnady,
  the graders, and on road B the companions of the Imams, the narrators of Qum and the Imami scholars — each with
  the facts at a glance (full name, birth, death, family, teachers, students, works) and a life in a few
  paragraphs, summarised from the classical works named under it, each road from its own works. Every other
  narrator gets his life as far as the data says it, in plain sentences. The Hadith Scholars page no longer says
  "his life is planned". `iy life NAME` (`--lang en|tr|ar`).
- **Years of death read right.** Ibn Hajar names the tens once for several years ("died in seven, or eight, or
  nine and fifty" = 57–59): isnady read the first as 7 or 8 — Abu Hurayra showed "d. 8", Zayd b. Thabit "d. 5".
  And his rule for the century (tabaqa 3–8 after 100, 9 on after 200) put Successors who died in the 90s a century
  late ("Urwa d. 194", Sa'id b. Jubayr 195) and Yahya al-Qattan and Ibn Mahdi (198) in 298. 238 years of death
  are corrected, once, at the first start; the lists kept in the cache are counted again.
- **Every compiler on the Hadith Scholars page:** Ahmad b. Hanbal (al-Musnad), al-Darimi, al-Khatib al-Tabrizi
  (Mishkat al-Masabih) added; al-Adab al-Mufrad under al-Bukhari, al-Shama'il under al-Tirmidhi, Riyad al-Salihin
  under al-Nawawi, Bulugh al-Maram under Ibn Hajar.
- **Every narrator found can be reached.** The Search page ranked the closest 400 narrators and then said "add a word
  to find the others"; now "Show more" goes on past them, through every match ("محمد": 1,775). The Narrators page
  stopped at its first 200 ("narrow the search to see others"); now the next 200 are read when the list is scrolled
  to its end. `iy search --in narrators` reaches them with `--offset` and `--limit`.
- **English is back in the interface language menu.** The menu listed all 58 languages and was taller than the
  screen: opened upward from the sidebar it lost its first rows — English first. Now English, Türkçe and العربية
  (the translated ones) are in the menu, the languages not translated yet in a submenu of their own.

## [0.2.9] — 2026-10-14

- **A word with a letter you do not know, or a letter wrong, is found.** `?` stands for one unknown letter and `*` for
  any letters ("ي?من", "مسل*"). A search that finds nothing as typed is tried again with its words one letter away
  (a letter more, less or different), first the words found in no text, then every word — so several words may each
  have their own mistake: "لا يمن احدكم حتى يحب لاخبه" (two mistakes) finds the 14 hadith of "لا يؤمن أحدكم حتى يحب
  لأخيه", and "amelller niyetlere" finds "ameller niyetlere". The result line names the spellings used ("near
  spellings: يمن → يومن; لاخبه → لاخيه"); `iy search` prints the same line. Diacritics never mattered. The words
  of the texts are listed once with the search index (about 7 s on the full isnady-data, at the first start).
  Searches found as typed find what they found before.
- **A passage pasted from another source is found.** Punctuation that clings to a word — "قَالَ:", "«لَا", a comma,
  a question mark — is no longer part of the word looked for, and a phrase is found whatever punctuation or spaces
  stand between its words in the text ("قال: «لا يؤمن" finds "قال \"لا يؤمن"). A passage of the hadith "لا يؤمن
  أحدكم حتى يحب لأخيه" pasted with «» and ":" found nothing; now all words: Sahih Muslim 170, al-Nasa'i 5039, Musnad
  Ahmad 12338 and 13371; the exact phrase: Muslim 170. Searches without punctuation find what they found before.

## [0.2.8] — 2026-10-13

- **Every hadith shows its chain, as far as it can be read — no box instead of it.** v0.2.7 put a box "Chain not split
  into narrators" where a chain could not be split; now the chain is drawn: whole when it is read whole, as far as it
  is read otherwise (ending in "…", its reason in the tooltip), and with the narrators identified on it.
- **Two narrators at one link are two chains** ("حدثنا أيوب، ويونس، عن الحسن", Sahih al-Bukhari 31; "قالا / كلاهما"):
  the same links, that one replaced — as for a tahwil.
- **More chains read:** the Muwatta's "وحدثني عن مالك" (the narrator who says "haddathani" is not named), the
  Musnad's "قال حدثنا …" (Abdullah b. Ahmad's own "qala"), a number or a mark before the first term, "وحدثنيه".
  "وعنه" / "وعنها" (Mishkat, Riyad al-Salihin) and "وبهذا الإسناد" / "وبإسناده" take the chain of the hadith before
  them (the Companion alone for "from him", the whole chain for "with this chain").
- On the full isnady-data: 83,836 hadith with a whole chain (80,497 before), 12,476 more drawn as far as read or with
  the chain before them; 3,255 hadith without any link (19,287 before) — mostly texts that give no chain at all
  ("وقال رسول الله", "وفي رواية"). The statistics still measure whole chains only, so no chain is counted twice.
- A database read with the earlier rules reads only its unsplit chains again, once, at start.

## [0.2.7] — 2026-10-13

- **Chains joined by tahwil (ح) are drawn — each of them.** When a compiler joins a second road to the first with
  "ح" (Sahih al-Bukhari 89: Abu al-Yaman ← Shu'ayb ← al-Zuhri, ح, Ibn Wahb ← Yunus ← Ibn Shihab ← 'Ubayd Allah ←
  Ibn 'Abbas ← 'Umar), the hadith had no chain at all. Now each road is read and completed with the links the roads
  share — where "قالا / كلاهما / جميعاً" stands, or where the same narrator is named in both (al-Zuhri = Ibn
  Shihab) — and every chain is shown: on the search card and in the reader one under the other ("Chain 1", "Chain
  2"), on Isnad Chains each drawn whole, in `iy chain` one after the other. A narrator cited without a term of
  hearing ("وقال ابن وهب", ta'liq) is a link of its own ("said").
- **525 chains were taken for a tahwil that was not there:** the reader cut the text and the first letter of
  "حدثنا" or "حتى" left a lone "ح" at the cut. They are read as the plain chains they are.
- Together, on the full isnady-data: 950 more hadith have a chain (unsplit 20,237 → 19,287), 511 of them with two
  roads or more; every other chain is unchanged (checked chain for chain). A database read by the earlier rules
  reads only those hadith again, in seconds, not every chain.
- **A chain that could not be split is shown so it cannot be missed:** a gold-edged box with what happened ("Chain
  not split into narrators"), why, and the chain as written — instead of a grey line.
- Narrators are matched only for the chains with links not looked up yet when nothing else changed (18 s → 2 s after
  such an update).
- **Book menus scroll.** A list of books (Statistics, Search, the Lab, the Graders) opened as tall as all its books
  around the chosen one, and with 33 books its first entries — "All Sunni books", "All Shia books" — were above the
  screen. Every drop-down list now opens below its box and scrolls (20 rows at a time for the books, with the same
  row height as before).
- **Statistics: a book chosen while another is computed is computed next.** It used to be dropped, and the first
  book's results were then shown under the second book's name. The Graders section likewise.
- **Importing the sources two and a half times faster.** Every book of isnady-data took about 4 minutes (228 s on
  the test machine), now 1.5 minutes (92 s) — and the database is the same, table for table. Most of the time was
  never the download: it was the work after it. Identifying the narrators (80 s → 18 s): a name written in thousands
  of chains is looked up once, and the tabaqa test compares with the smallest and largest tabaqa of the neighbours
  instead of every pair. The search index (89 s → 32 s): the texts to index are found once, a first index is built
  by FTS5 in one pass, and the texts are folded by `str.translate` (twice as fast). The downloads (about 30 s, one
  after the other): the next three books download while one is written.
- **Updating tells what happened, and right after a release it works.** On Windows the update of a copy installed
  for all users runs behind the administrator prompt, in a window of its own that closed with pip's answer in it:
  the report then said "No problems found" although the copy was still the old version (checked without asking
  PyPI again). Now pip's output and its exit code come back to Help → Check Installation and `iy update`; the
  report after updating asks PyPI again, and when a copy is still behind it says so and why. pip is asked for the
  version PyPI reported (`isnady>=X`, never a step back), and always with `--no-cache-dir` — pip keeps PyPI's list
  of versions for 10 minutes, so an update a minute after a release found "already up to date". `pythonw.exe` beside
  `python.exe` is the same installation: it is no longer updated a second time (that run, without administrator
  rights, did nothing). The command lines shown are quoted for pasting (`"isnady>=0.2.6"`).

## [0.2.6] — 2026-10-12

- **Books twice as fast.** Opening a book or a chapter froze the window for about half as long as before and draws the
  whole chapter in about half the time (measured on the full isnady-data database: Sahih Muslim 1.5 s → 0.6 s, al-Kafi
  1.5 s → 0.7 s; the moment after the click 0.27–0.4 s → 0.1–0.2 s). A layout asks a text for its height at many
  widths before it settles; every one of them laid out the whole Arabic text again (1,245 layouts for the 180 texts
  of one chapter of Muslim). Now a text is laid out once, at the width it is shown at; its height at other widths is
  estimated from that, and the page ends exactly as tall as before. A book read without a search no longer folds
  every text for highlighting, and the cards of the chapter left behind are dropped without being taken out one by
  one.
- **Statistics compute without slowing the window.** The first computation of the Statistics page (about 30 s on the
  full database) now runs in a separate Python process (`core.stats_jobs`); the window stays responsive — the
  longest pause while it computes went from 1.2 s to 0.3 s — and the computation itself finished sooner (31 s instead
  of 50 s). Results already saved are read at once, as before; closing isnady ends a computation still running. In
  the packaged applications (exe, AppImage, macOS app) the computation stays in the background thread.
- **Help → Check Installation and `iy doctor` / `iy update` see an old record pip left behind.** When pip updates
  isnady but cannot delete the old version's record (`isnady-0.2.4.dist-info` beside `isnady-0.2.5.dist-info` in
  the same folder — seen on Windows in Program Files), the code is the new version's but pip reads the old record
  (`pip show isnady` said 0.2.4). The report used to show this as two installations, both "running", asked for
  an update that was already done, and updating again did not help. Now the record the code does not match is
  shown as a left-over record, the problem says what it is, and Update (or `iy update`) deletes only that record
  folder — with the administrator prompt or sudo when the folder needs it; the program itself is not touched.
- The Windows administrator command now quotes arguments that contain spaces.

## [0.2.5] — 2026-10-12

- **A cache for everything that costs time to read.** The books and their counts, the shelf of Books, the
  narrators' lists (Sunni and Shia, by tabaqa, rank and book) and their names read in Latin letters, each scholar's
  numbers as compiler, grader and critic, the chains' figures per book, the families read from the narrators' names,
  searches and the hadith they show: counted once and kept until the database changes — in memory and, for what is
  worth keeping across starts, in `cache/*.json` in the data folder (`core.cache`). Whether anything changed is told
  by a stamp of the database (a few counts and highest ids, read only when SQLite reports a write). JSON keeps the
  values' types (number keys, tuples, sets, counters), so a kept value is exactly what was counted.
- **The window opens in a fraction of the time and switching stays instant:** Isnad Chains, Narrators, Hadith
  Scholars and Books are no longer drawn before the window appears but right after it, one at a time while nobody
  waits; the narrators' list shows its first rows at once and the rest right after. Measured on the full
  isnady-data database (33 books, 99,444 hadith): window 2.5 s → 0.4 s, switching to a page 0.05–0.3 s, a search
  0.1–0.2 s, a chain, a narrator or a scholar 0.1–0.2 s.
- **`tools/measure_speed.py`:** measures, on the computer it runs on and with its own database, the start, every
  page, search, a chain, a narrator, a scholar, the books and their chapters, with a profile of where the time goes,
  and which isnady the `iy` command starts (a copy installed from PyPI does not have what was pushed to the source
  folder) — written to `isnady_olcum.txt` in the home folder.
- **Fixed: al-Shama'il al-Muhammadiyya could not be imported** ("invalid literal for int() with base 10: 'None'") —
  a chapter without a number in the source stopped the book; it is now passed over, and the shelf has its 17 Sunni
  books (16 before).
- The settings and the reader's remembered places are read from disk at most once a second; a chapter of Books shows
  its first four hadith at once. **Tools → Clear the Cache**, `iy cache info|clear`.
- **Fixed: the window froze when Books was opened** on a full database. Counting a chapter's sub-chapters and
  hadith read the whole table of chapters for every chapter (no index on the parent alone), so the first book's
  table of contents took seconds to minutes. A new index (`ix_work_nodes_child`, made once at the first start)
  brings it under a second (demo database: 4.5 s → 0.3 s).
- **Fixed: "database is locked" after the window was closed during the first import.** The import went on in the
  background and kept the database's write lock, so the next isnady could not open it. Now closing isnady while
  books are being imported asks first (the book being imported is not kept, those already imported stay) and,
  when the window is gone, the process really ends — SQLite rolls the unfinished book back at the next start. A
  connection waits up to 15 seconds for another one's write instead of 5, and if the database is still locked the
  page says why and how to end the other isnady, with a **Try again** button.

## [0.2.4] — 2026-10-11

- **Fixed: isnady stopped at start on a new computer** ("1st ORDER BY term out of range"). When the database held
  books whose texts were not (yet) imported — an import cut short, say — the book order was empty and the SQL read
  "ORDER BY 0" as a column number. The order now falls back to the book key; isnady opens and Data sources can
  import the books again.
- **The sidebar in a new order, and in your own:** Books comes second, after Search, and Learn last (Search, Books,
  Narrators, Isnad Chains, Hadith Scholars, Genealogies, Statistics, Bookmarks, Learn). **Preferences → Sidebar**
  reorders the sections — drag one to its place, or move it with the arrows; the page in view stays, Ctrl+1 …
  Ctrl+9 and the View menu follow the order, Default puts isnady's back. Setting `view.sidebar`
  (`iy config set view.sidebar books,search,narrators` — the sections not named follow in isnady's order).
- **Isnad Chains: every name in Latin letters beside its Arabic.** Each link of the chain shows the name as it is
  written in the chain, read in Latin letters on the left of the Arabic (it stood empty): Ebû Kâmil, Hammâd (yani
  İbn Seleme), İbn Ebî Atîk; a link that names no one by name is said in words — أبيه "his father", رجل "a man",
  عدة من أصحابنا "a group of our companions". A word not in isnady's list of names is spelled letter by letter and
  marked ≈ (its short vowels a guess). Shown in every left-to-right interface; Turkish readings in Turkish, English
  in the others. `core.isnad.name_reading`.

## [0.2.3] — 2026-10-11

- **Interface languages — 58 in the list:** the language of Azerbaijan is named **Azərbaycan türkcəsi** in its own
  letters and **Azerbaycan Türkçesi** in Turkish (no more "Azərbaycanca"). New: the Turkic languages — Қазақша,
  Кыргызча, Türkmençe, ئۇيغۇرچە (right to left), Татарча, Башҡортса, Qırımtatarca; the languages of Europe —
  Italiano, Nederlands, Polski, Čeština, Slovenčina, Magyar, Română, Български, Ελληνικά, Українська, Српски,
  Hrvatski, Slovenščina, Македонски, Shqip, Svenska, Dansk, Norsk, Suomi, Eesti, Latviešu, Lietuvių; and ไทย,
  Tiếng Việt, தமிழ், Kurdî, Soomaali. Each language is shown by its own name and by its name in the interface
  language (Lehçe, Yunanca, Kırgızca … in Turkish; Arabic names in Arabic) with how much of it is translated;
  the translations follow.

## [0.2.2] — 2026-10-11

- **Genealogies** (new section in the sidebar, `iy tree`): four trees one can zoom, move and click — **the
  prophets** from Adam to Muhammad ﷺ as Ibn Hisham, Ibn Sa'd, al-Tabari and Ibn Kathir give it (unknown generations
  drawn dashed, reports the sources differ on in a dashed box with their note); **Quraysh and the Prophet's family**
  ﷺ — the four caliphs' lineages joining his, the Umayyads, the Imams of the Shia; **a narrator's family**, read from
  the narrators' own names ("X b. Y b. Z" is the son of "Y b. Z" when exactly one narrator of that name, tradition
  and an earlier or the same generation is found — 1,147 links in the Taqrib and al-Najashi); **a narrator's line of
  learning**, his teachers above and his students below, from the imported chains. The Narrators page links to his
  family and his line of learning. The written trees name their Sunni sources by strength — the Qur'an, al-Bukhari
  (the Prophet's lineage ﷺ to 'Adnan), the sira and history works, the genealogists of Quraysh — and say where a
  name rests on the historians alone (between Adam and Ibrahim, between Isma'il and 'Adnan). `core/genealogy.py`,
  `assets/genealogy/trees.json`.
- **README screenshots** all retaken (the ☆ on every page, the two new sections); `tools/make_screenshots.py` makes
  the Genealogies and Bookmarks pictures too, putting back the user's own bookmarks afterwards.
- **Bookmarks** (new section, `iy bookmark`): a ☆ on every hadith card, narrator, scholar, term of Learn and chapter
  of Books; the Bookmarks page keeps them in folders of your own (nested, one bookmark in many folders, dragged onto
  a folder), with notes, found by words or kind, opened with a click, exported and imported as a file
  (`bookmarks.json` in the data folder; a hadith kept by its book and number, so it survives a new import).
- **Learn in colour**: each category with its colour and sign — chips above the list (one category alone with a
  click), dots before the terms, the band of the card, the "In short" box, the related terms; the card reads In
  short, In detail, source, related terms, more of the same category.

## [0.2.1] — 2026-10-11

**Book and chapter titles in Turkish and Arabic, statistics tables that can be read, the other languages one
click away, and Check Installation that updates by itself.**

- **Chapter titles in the interface language.** The sources give their chapter titles in English only (every
  language file of isnady-data carries the same English titles), so the Turkish of Sahih al-Bukhari stood under
  "Revelation", "Belief" … isnady now carries its own: all 642 chapter titles of the 33 books in Turkish and in
  Arabic (`isnady/assets/i18n/titles/tr.json`, `ar.json`), and the Arabic titles a source gives itself where it has
  them (al-Adab al-Mufrad, Bulugh al-Maram, Mishkat, Riyad al-Salihin, al-Shama'il) — in Books, the chapter list,
  the path above the reader. `core.titles`; `python tools/i18n.py titles CODE` lists what a language still lacks.
- **Book titles in the interface language** everywhere a book is named — the shelf, the search cards, "Also
  narrated in", Isnad Chains, Narrators, the book pickers, the statistics: *Sahîh-i Buhârî*, *صحيح البخاري*; the
  name an import gave a book ("Sahih al Bukhari") no longer shows. Saved statistics keep the English title, so
  they are the same in every language; the screen translates them.
- **Graders by their names in the interface language** in the statistics: Elbânî, Arnaût, Zübeyr Ali Zaî,
  Muhyiddin, Meclisî, Behbûdî (الألباني … in Arabic). `scholars.short_name`.
- **Statistics tables that can be read.** A cell with one figure drew it in the upper half only, so in the small
  cells of the confusion matrices and the cross-tables the figures were cut ("12%", "8%", "77%"); the colour of
  the figure is now chosen by contrast (white on dark cells, near-black on light ones), the cells are larger, the
  empty corner says what the rows and the columns are ("true grade ↓ / the grader says →"), and pointing at a
  cell says it in words.
- **More languages one click away in Search**: the language list holds the languages imported; at its end it
  names the languages the same books have in isnady-data and not here (Urdu, Indonesian, Bengali, French,
  Russian, Tamil) — choosing it opens File → Data Sources.
- **Check Installation updates by itself**: an **Update** button runs the update of every copy where it is
  installed (what `iy update` does) and shows the output as it comes; a copy installed for all users asks for
  the administrator password in the system's own window (pkexec on Linux, the Windows administrator prompt); after
  it, the report is made again and the ⚠ in the sidebar goes away when nothing is left. The report is in the
  interface language.
- Fixed: an editable copy (a clone installed with `pip install -e`) was reported with the version of the day it
  was installed ("0.1.9 editable" while it ran 0.2.0); its version is now read from its source.

## [0.2.0] — 2026-10-11

**The interface in Turkish and Arabic, with 24 languages to choose from; every narrator's name in Latin letters;
the glossary in Arabic; the Shia scholars on the Hadith Scholars page and the Statistics on two roads — the Sunni
and the Shia books each measured in its own terms.**

- **Every narrator's name in Latin letters.** A name with a word isnady's list of names did not know was shown
  only in Arabic — 2,863 of 10,090 narrators (Yazid b. Ruman, Isma'il b. Raja', 'Ali b. Ri'ab, Jamil b. Darraj,
  'Ali b. Mahziyar, al-Miswar b. Makhrama …), in the Narrators list, the teachers and students, Hadith Scholars and
  Statistics. The list has 395 more words (Turkish and English, the most frequent first), and a word still unknown
  is spelled letter by letter from the Arabic (`names.spell`): the consonants are the Arabic's, the short vowels a
  guess, and the name card says so ("Latin letters spelled from the Arabic", the reason on hover). Words that end a
  name — "غير منسوب", "وهو", reading notes — stop it instead of being read as names.
- **"In the chains of … hadith" in straight columns**, the book named once above its own hadith ("Sahih al-Bukhari"
  as isnady writes it, whatever the imported source called it — `books.title`), each link "hadith 1390.3".
- **Learn in Arabic**: the 81 terms with their definitions in Arabic too, the categories, the search; the glossary
  opens in the interface language (English, Türkçe, العربية), Arabic right to left. `iy term mursal --lang ar`.
- Fixed: in Turkish, "rank 3 of 12" after the critic's Arabic words was turned around ("12 ● ثقة dereceden 3.");
  "their client" and "(place)" are translated; the dates of the scholars ("d. 279 AH (892 CE)") and the books'
  facts (kind, hadith, chapters, the language boxes) too.

- **The interface in Türkçe and العربية** (sidebar, or View → Interface Language). Choosing Türkçe used to change
  only how names are read; now menus, every page, buttons, messages, explanations, the statistics (findings,
  "How to read", tables and charts' words) and the progress messages are translated — 1,174 texts, all of them
  in Turkish and Arabic. Arabic runs right to left, the whole window mirrored. The window is rebuilt in the new
  language at once, nothing to restart; the place in it is kept.
- **24 interface languages in the list**, each in its own name with how much of it is translated: English,
  Türkçe, العربية, Deutsch, Français, Español, Português, Русский, Bahasa Indonesia, Bahasa Melayu, हिन्दी, اردو,
  বাংলা, 中文, 日本語, 한국어, فارسی, دری, پښتو, Azərbaycanca, Oʻzbekcha, Bosanski, Kiswahili, Hausa (Urdu, Persian,
  Dari and Pashto right to left). A text not translated yet is shown in English; the others follow release by
  release.
- **Translations are files**, one per language (`isnady/assets/i18n/<code>.json`, English text → translation),
  so anyone can add or correct one. `python tools/i18n.py extract` collects every text of the program into
  `en.json`; `check`, `missing CODE`, `merge CODE FILE` and `prune` keep the others in step (a translation that
  drops a `{field}` is reported and English is shown instead).
- Still in English: the command line, the chapter titles and texts of the books, scholars' names and works, the
  glossary outside English and Türkçe.

- **Shia scholars on the Hadith Scholars page**, each by his own road: the compilers al-Kulayni, al-Shaykh al-Saduq,
  al-Shaykh al-Mufid, Ibn Qulawayh, al-Nu'mani, al-Shaykh al-Tusi, al-Husayn b. Sa'id al-Ahwazi and Asif al-Muhsini;
  the graders al-'Allama al-Majlisi, Muhammad Baqir al-Behbudi and al-Muhsini; the critic al-Najashi. *All / Sunni /
  Shia* at the top, a gold *Shia* tag. A Shia compiler's chains are counted to a Ma'sum (whom they reach, Imam by
  Imam) and his narrators identified in al-Najashi; a Shia grader is compared only with the Shia graders, on the
  four Imami categories (sahih, hasan, muwaththaq, da'if — majhul, mursal and marfu' among the da'if;
  `grades.imami_group`), never with the Sunni groups; al-Najashi's verdicts are counted in the Imami terms with the
  creeds he states. The same in `iy scholar`.
- **Isnad Chains**: the overview says which road each book is read on, a Shia book's card in gold with "reach a
  Ma'sum" and "identified in al-Najashi"; a Shia hadith says so beside its title; a chain raised with "رفعه" shows
  the gap instead of "stops before a Ma'sum"; a number that is not in the book says how the book numbers its
  hadith (al-Kafi: volume:hadith, "5:1740"); "إجازة" and other words of how a text was received are no longer read
  as part of a narrator's name (parser isnady-isnad-6).
- **Statistics on two roads**: *All Sunni books* (Ibn Hajar's ranks, chains to the Prophet ﷺ) and *All Shia books*
  (al-Najashi's Imami categories, chains to a Ma'sum) are measured apart — the Shia books were counted with the
  Sunni ones before, with 0% of their names identified; one Shia book is measured on its own road too. Fixed: sections that
  ran off the right edge (the cross-tables now one under the other, the map of shared narrators sized to the page,
  the books table fitted), and the median chain length counted over the chains split into names (Sahih Muslim
  showed "—"). `iy stats … --book @shia`. Saved results are named `corpus-all_sunni_books.json`,
  `corpus-all_shia_books.json`.
- **Statistics: one book for the whole page.** The Graders section had its own book list beside **Books** above,
  so the page could show two different books at once (Books: Fada'il al-Shi'a, Graders: Sunan al-Nasa'i). Now the
  two move together: a book chosen above is the book of Graders; a book chosen in Graders becomes the book above;
  a book with fewer than two graders says so instead of showing another book's graders.
- **Statistics: no empty pages on the Shia road.** *Grades and chains*, *The hadith model* and *Correlations and
  tests* showed only a note for a Shia book. Every measure is now written once and run on each road with its own
  scale (`stats_corpus.Road`): for al-Kafi, al-Majlisi's grades in the four Imami categories against the weakest
  narrator in al-Najashi's categories, the ordinal model of his grades (13,276 hadith; the weakest narrator carries
  77.7% of what the chain explains), the correlations, Brant's test and the narrators' matrix (no generations: al-
  Najashi gives none). al-Behbudi's *Sahih al-Kafi* is a selection — he names only what he holds sahih — so he is
  shown as one: of his 225 hadith that al-Majlisi grades, al-Majlisi calls 35.6% sahih; no kappa, alpha or model is
  made of a grader who never says anything else. Graders now takes Shia books too, on the Imami categories; a grader
  with fewer than 20 grades of a book is named, not measured (al-Muhsini: 1 of al-Kafi). Why a chain whose weakest is
  "praised" is so often sahih is said in the page: al-Najashi praises Zurara, Ibn Abi 'Umayr and Ahmad b. Muhammad
  b. 'Isa without the word thiqa; al-Tusi and the later scholars count them thiqa.
- **Statistics: the disputed-hadith table reads plainly.** Short names in the headers (the full name on hover; the
  header was cut to "nmad Muhyi al-Din 'Abd al-"); *not graded*, muted, instead of "—"; a *Voices weighed* column
  ("sahih 1 · da'if 1") so the many 64% rows explain themselves — one voice against one, the model siding with the
  grader closer to the others; the grader who is one voice with another (Muhyi al-Din ≈ al-Albani) marked and muted.
  The confusion matrices no longer show rows of "too few"; the true grades without data are named under them.
- **Statistics: headlines follow the data.** "for every grader (τ 0.13 to 0.13)" with one grader, "Longer chains are
  graded a little lower" when they are not, and "against 58% by always saying sahih" when the commonest grade was
  da'if are now said from the numbers. The surprises say how many are clear (the model gave that grade 5% or less).
- **al-Najashi: "من أوثق الناس" is thiqa** (Muhammad b. Muslim was read as only "praised"); takes effect when al-
  Najashi's Rijal is imported again. Saved statistics are recomputed once (isnady-corpus-3, isnady-models-2,
  isnady-lab-3, isnady-graders-4).

## [0.1.9] — 2026-10-11

**Sunni and Shia each by its own road — the Shia chains read the Shia way and identified in the Shia rijal works;
isnady-data read from this computer or taken as a whole ready database; results and shelves in the order of the
books; the READMEs of isnady and isnady-data written anew.**

- **Data from this computer**: a copy of isnady-data (a git clone, a USB stick, a shared folder) is a repository
  too — **A folder on this computer…** in Settings → Data sources, or `iy repo add ~/Github/isnady-data` — and
  every book is read from that folder, without the network. A whole ready database can be taken from a file —
  the `isnady-db-<date>.zip` of the isnady-data Releases, or an `isnady.db` — with **Use a ready database…** (Data
  folder) or `iy database use FILE`: it is checked (a zip must hold isnady.db, the schema must be one this version
  reads, the sha256 must match a `database.json` beside it), takes the place of the database at the next start,
  and the database it replaces is kept beside it (`isnady.<date-time>.bak.db`).
- **README written anew** around the two repositories of the project — **isnady** (the application) and
  **isnady-data** (the data: 17 Sunni and 16 Shia collections, 99,746 hadith, the Taqrib and al-Najashi) — with
  what isnady-data holds, its layout and formats, how to use it online, offline or as a ready database; every
  section brought up to date (two roads, narrators of both traditions, books, statistics, the data folder, the
  full CLI); the other datasets isnady can read in one short table. The **isnady-data README** too
  (`tools/build_data_repo.py --readme DIR` writes it from the catalog: what it holds, book by book with import ids,
  the layout, the formats, how it is made, licences and credits).
- **README** on GitHub, PyPI and npm with new screenshots: search narrowed to a few books with the other
  languages folded, the book list, the Narrators, hadith model and correlation sections of Statistics, Data
  sources, Books and languages; the isnady-data README shows how to use it from this computer.
- **Sunni and Shia narrators on one page, each tradition by its own road** (SH1). The Shia Rijal section is gone
  from the menu: **Narrators** shows *All*, *Sunni* or *Shia*, every Shia narrator with a gold *Shia* tag and his
  critic's verdict in the Imami terms (never on Ibn Hajar's scale). Every value derived from a chain is reached
  along the book's own tradition (`core/traditions.py`): road A for the Sunni books, road B for the Shia books.
  - **Shia chains are read the Shia way** (`isnad.parse(text, "shia")`, parser isnady-isnad-5): the teacher named
    without a term (al-Kulayni), "عدة من أصحابنا" with the teachers al-Kulayni said each group stands for, two
    narrators at one link, two roads joined by "جميعاً", "رفعه", unnamed narrators ("عن رجل", "بعض أصحابه"),
    "عنه", "بإسناده" (kept whole), the hadith number and the student's "قال:" at the head, al-Saduq's
    "رضي الله عنه … قال: حدثنا", places and dates after a name. The chain ends at one of the Fourteen
    Ma'sumun — the Prophet ﷺ or an Imam, most often by his kunya (أبو عبد الله = Ja'far al-Sadiq, أبو جعفر =
    al-Baqir, أبو الحسن = al-Kazim or al-Rida); "سألته" is *mudmar*. al-Kafi: 96.8% of 14,239 chains split
    (was 9), 92% reach a Ma'sum; 'Uyun Akhbar al-Rida and al-Mufid's Amali from none to 608 and 333.
  - **Shia chains are identified only in Shia rijal works** (al-Najashi; al-Tusi when imported), Sunni ones only in
    the Taqrib; al-Kulayni's own teachers are recognised at the head of his chains (محمد بن يحيى is al-'Attar) and
    "ابن أبي عمير" by his father's name. al-Kafi: 29,652 of 61,160 names identified (was 3).
  - The chain page draws the Imam the chain reaches, explains al-Kulayni's groups and the unnamed narrators, shows
    al-Najashi's verdicts in their own terms, and says when a second road joins; `iy chain kafi 5:1740` and
    `iy isnads` likewise. Database schema 8: `isnads.ends_with` (whom the chain reaches) and `isnads.raised`.
- **Rebuilding the chains no longer takes hours**: an index on `grades(isnad_id)` — removing the old chains read
  the whole grades table once per chain (the demo database: 235 s → 1 s; a full one: hours, and the window did not
  open). Every database gets it when it is opened.
- **Search results in the order of the books**: Sahih al-Bukhari, Sahih Muslim, Sunan Abi Dawud … then the Shia
  books, as the book lists show them — they came by title, so al-Kafi and 'Uyun Akhbar al-Rida stood before
  Sahih al-Bukhari. The same order for a narrator's hadith, `iy isnads` and `iy stats` (`books.order_sql`).
- **Books: the Shia books on the shelf in plain sight.** The shelf showed every book in one short list, Shia ones
  last, so they sat below the fold. Now the Sunni and the Shia books (hadith collections, then rijal works) stand
  under their own headings, *All / Sunni / Shia* at the top shows one of them alone (remembered), every Shia book
  carries a gold *Shia* tag, and the list is taller. `works.list_works` gives each book its tradition.

## [0.1.8] — 2026-10-10

**isnady's own data repository with every Sunni and Shia source, books in order and in full name, search in a few
books, and the correlation and test laboratory.**

- **Data repositories** (Settings → Data sources; `iy repo`): isnady reads its sources from a repository — a
  `catalog.json` listing books and rijal works with their files, licences and tradition. The default is isnady's
  own, [isnady-data](https://github.com/bayramkotan/isnady-data): every Sunni and Shia source isnady reads (35), in
  one place and in isnady's own format, each book in a folder named by its full title and its compiler —
  `sunni/sahih_al_bukhari/`, `sunni/musnad_ahmad_ibn_hanbal/`, `shia/al_kafi_al_kulayni/`,
  `rijal/sunni/taqrib_al_tahdhib_ibn_hajar_al_asqalani.md`, never a bare name. Sunni: the six books, the Muwatta,
  Musnad Ahmad ibn Hanbal, Sunan al-Darimi, Riyad al-Salihin, al-Shama'il al-Muhammadiyya, Bulugh al-Maram, al-Adab
  al-Mufrad, Mishkat al-Masabih and three forty-hadith books, in Arabic and up to eight translations, with grades.
  Shia: al-Kafi of al-Kulayni in eight volumes with al-Majlisi's and al-Behbudi's grades, the books of al-Shaykh
  al-Saduq, al-Shaykh al-Mufid, al-Shaykh al-Tusi, Ibn Abi Zaynab al-Nu'mani, Ibn Qulawayh, al-Husayn ibn Sa'id
  al-Ahwazi and Asif al-Muhsini, in Arabic and English. Rijal: Ibn Hajar's Taqrib al-Tahdhib and al-Najashi's Rijal.
- Optional repositories in the same list — the datasets others publish (fawazahmed0/hadith-api, Thaqalayn, Open
  Hadith Data, hadith-json, the LK Hadith Corpus, Hugging Face meeAtif/hadith_datasets, Hadith-Data-Sets, OpenITI),
  each book under its own key so editions numbered differently never mix — and any repository with a catalog can
  be added (a GitHub repository, a Hugging Face dataset, a URL or a folder) and chosen. The catalog is kept for a
  day; offline, the copy shipped with isnady is used.
- **isnady's book format** (isnady-book/1): `book.json` (numbers, chapters, references, grades) and one file per
  language, so only the languages chosen are downloaded; a book imported earlier straight from its publisher is
  replaced, not shown twice. A second importer reads any CSV or JSON table of hadith through a column mapping.
  `iy catalog import musnad_ahmad_ibn_hanbal`; the short keys of earlier versions (`ahmad`, `fawaz-bukhari`) are
  still understood, and every command that takes a book takes its full name (`iy chain sunan_abi_dawud 1`).
- **Books in order, Sunni and Shia apart**: every book list (Search, Isnad Chains, Statistics, Books) shows the
  Sunni collections first — the six books, the Muwatta, the Musnad and al-Darimi in their classical order, then the
  others by name, read without a leading 'ayn or article — and the Shia collections after them, al-Kafi first,
  each group under its own heading. The Data sources page lists the repository's sources the same way, with their
  Arabic titles, tradition and licence.
- **Search in a few books**: Books on the Search page opens a list to tick — all books, all Sunni, all Shia, or any
  few one by one; a narrowed search is marked.
- **Settings → Books and languages**: switch any imported book off (it stays in the database, but is left out of
  searches, book lists and statistics until switched on again; statistics keep a saved result for each set of
  active books, so switching back reads it instead of computing again); choose the languages the texts are shown
  in, the others folded behind an arrow on each hadith (▸ Other languages: English) or left out.
- **Correlations and tests** (Statistics → Correlations and tests; `iy stats lab [--book] [--csv DIR]`): every
  measure against every other by rank — Spearman's ρ with Benjamini–Hochberg q-values and the partial ρ with all
  the others held equal (what each factor of the chain says of each scholar's grade on its own); the scholars'
  grades compared pair by pair (Stuart–Maxwell); Brant's test of the hadith model's proportional-odds shape, with
  the odds ratio at each step; the narrators' measures (rank, generation, death, times in the chains, teachers,
  students, PageRank); the books compared (Kruskal–Wallis with ε², Mann–Whitney with Cliff's δ, Holm). Every matrix
  switches between each pair alone and the others held equal; a pair that could be chance is outlined, not
  coloured; every figure on hover and every table as CSV. Checked against SciPy and statsmodels; Brant's test by
  simulation.
- Saved computations are named by the book's full name (`derived/lab-sunan_abi_dawud.json`), and
  `tools/publish_database.py` sends this computer's database (as a Release of isnady-data, without your own
  sources) and every saved computation (`derived/`) to isnady-data.

## [0.1.7] — 2026-10-08

**Statistics in depth: the narrators, the chains and the grades measured, each finding said in a sentence.**

- **A new Statistics page**: one section at a time — Overview, Narrators, Chains, Grades and chains, Books, Graders —
  each a few findings: a sentence that says what the numbers show, the chart that shows it, the figures on hover,
  and, folded until asked for, how to read it and how it was measured. Every finding can be saved as CSV for a
  thesis or a paper. All books or one, chosen at the top; computed once in the background and kept while the data is
  unchanged.
- **Narrators**: Ibn Hajar's ranks of everyone he judged, of the narrators in the chains, and of every name counted
  as often as it appears (what the hadith actually rest on); how concentrated the transmission is (Lorenz curve,
  Gini, the busiest 1% and 10%, how few carry half); the pillars, the weak narrators the most hadith pass through,
  the network (PageRank on who narrates from whom), and reliability generation by generation. Names in the interface
  language; a click opens the narrator.
- **Chains**: length (isnad 'ali and nazil); the weakest link of every chain; teacher–student pairs too far apart in
  time and pairs out of the order of generations — each a sign of a wrongly identified name or a wrong year, listed
  so it can be checked.
- **Grades and chains**: does the weakest narrator foretell the grade? Kendall's tau-b and Goodman–Kruskal's gamma
  with bootstrap intervals for every grader of every book, the cross-tables behind them, and chain length against
  grade. Ranks and grades stay ordered categories: counted, cross-tabulated and rank-correlated, never averaged.
- **The hadith model** (Statistics → The hadith model; `iy stats model`): what each scholar's grade follows, as an
  ordinal (proportional-odds) regression of the grade on the hadith's best chain — its weakest narrator, further weak
  narrators, length, names not identified, chains in the book, narrations elsewhere, stopping short of the Prophet, a
  doubtful link. Odds ratios with 95% intervals, a likelihood-ratio test for every factor (Holm-adjusted), McFadden's
  R², accuracy against the base rate, Somers' D, a calibration chart; the hadith graded higher than their chain
  foretells (candidates for strengthening by other routes) and lower (candidates for a hidden defect), and the
  surprises several scholars share. Fitted in pure Python and checked against statsmodels' OrderedModel (the same
  estimates; standard errors within 0.005).
- **Books** side by side, and the narrators each pair of books shares.
- **Command line**: `iy stats corpus|narrators|chains|grades|books [--book KEY] [--csv DIR]`.
- Charts follow one design: thin marks, a two-sided blue–grey–red scale for ranks and grades (accepted ↔ rejected),
  solid hairline grids, a legend and the figures on hover so colour never carries meaning alone.

## [0.1.6] — 2026-10-08

**Names in your language, the two languages always in sight, close spellings found, and themes that change at once.**

- **Names read in the interface language**: every Arabic name isnady can read is shown in Latin letters where it
  was shown only in Arabic — the teachers and Companions of a compiler (Hadith Scholars), a narrator's teachers and
  students (Narrators) — with the Arabic on hover; a name isnady cannot read yet stays in Arabic.
- **Two languages, always in sight** (sidebar, and View → Interface Language / Content Languages): the
  **interface** language, English or Türkçe, decides how names are read (Musaddad b. Musarhad / Müsedded b.
  Müserhed) and the language of the glossary — menus and pages are in English for now; the **content** languages
  are the languages the hadith texts are shown in (all, or those chosen). A text a search matched is shown whatever
  its language, and each book in Books can still choose its own. `iy config set view.ui_language tr`,
  `iy config set view.content_languages "Arabic,Turkish"`.
- **The npm README is written the same on every system** (LF line endings), so its MD5 is the same on Windows.

- **Close spellings** (Search → Narrators and Scholars, the Narrators page, `iy search --in`): when the letters
  typed find little, isnady looks for names one slip away — a letter typed twice or missing ("zuberyyyr",
  "Buhaari", "Müslümm"), two letters swapped, one wrong, or written as Turkish and English differ (h and kh,
  "Buhari" = al-Bukhari; z and dh, "Muaz bin Cebel" = Mu'adh b. Jabal; a final h, "Abu Hurayrah"). They come after
  every exact match, each card marked "≈ close spelling", and the page says when nothing was written exactly so.
- **Weaker matches apart**: Arabic is written without its short vowels, so names are matched by their consonants
  first — and "Bayram" (b-r-m) has the consonants of al-Barmaki. A Latin query is now compared with the READINGS of
  the parts of the name it matched; where the vowels differ the match is weaker, shown after the others under
  "Weaker matches" with the reason, and each such card names the word it matched (البرمكي). A name isnady cannot
  read yet is marked "same consonants" rather than judged.
- **Turkish and one-word names**: "İbni Abbas", "İbni Ömer", "binti" are read as ibn and bint; "Abdullah",
  "Abdurrahman", "Abdülaziz", عبدالله typed as one word are found as the books write them (عبد الله, عبد الرحمن);
  an Arabic name typed without the article finds it with it (زبير finds الزبير).

- **A new theme in under a second or so, instead of five to seven**: Qt styles every widget of the window again,
  the hidden pages too, and every page was then drawn again — the two narrator lists alone are two thousand
  widgets. Now the pages let go of what they show before the new style is applied, the page in view is drawn at
  once, and every other page is drawn when it is next opened. The style engine is no longer set up again on every
  change. Measured with Sunan Abi Dawud, the Taqrib and al-Najashi imported: 5.5–7.6 s before, 0.7–1.3 s now.
- **Pages draw faster**: the settings file is read again only when it changes (drawing the Narrators list asked
  for it over a thousand times), and the names a narrator is known by are not worked out again while nothing
  in the database has changed. The Narrators and Shia Rijal pages open in about half the time.

## [0.1.5] — 2026-10-08

**Search finds people: the narrators of both traditions and the scholars of hadith.**

- **Search → Narrators / Scholars**: a drop-down before the search field chooses what is searched — Hadith (the
  default at every start), Narrators or Scholars. Each card shows the person in brief: the name he is known by, in
  reading and in Arabic, his full name, his standing in words (the Arabic term and Ibn Hajar's rank, or al-Najashi's
  judgment and the narrator's school, on hover), his generation, year of death and how often he is in the imported
  chains. A click opens him on his own page: Narrators, Shia Rijal or Hadith Scholars.
- **Both traditions in one search**, each card marked Sunni or Shia, with a Tradition filter. The two are never
  matched to each other: each keeps its own terms.
- **The closest first**: the person KNOWN by the words typed (Abu Hurayra, al-Zuhri, Ibn Umar), then those in whose
  name they stand, then those whose entry only mentions them. A scholar known by the name is first among the
  narrators too ("Bukhari" → Muhammad b. Isma'il, "Abu Dawud" → Sulayman b. al-Ash'ath).
- **Turkish and English spellings alike**: "Âişe", "Ebû Hüreyre", "İbn Ömer", "Câbir", "Buhârî", "Elbânî" find
  the same people as "Aisha", "Abu Hurayra", "Ibn Umar", "Jabir", "al-Bukhari", "al-Albani". Names are matched by
  their consonants, and the vowels then put A'isha before al-A'sha and Umar before 'Amir.
- **Narrator search, also on the Narrators page**: "b." is read as ibn ("Hammad b. Zayd" found nothing); a match in
  the person's own entry counts above the same name read from another entry; a two-letter skeleton ("Anas",
  "Aisha") must be a whole word, no longer the beginning of hundreds.

## [0.1.4] — 2026-10-06

**Portable applications, a fix for every new computer, graders compared fairly, and seven themes.**

- **Themes**: seven, each drawn as a small live isnady window in Edit → Preferences → **Themes** (and listed in View →
  Theme): Lapis and Lapis Night (followed by "Follow system"), Paper, Slate (light sidebar), Emerald, Midnight and
  High Contrast. A click applies the theme at once; `iy config set view.theme slate`. Cards are rounder and the
  sidebar rows have more room.
- **First start on a new computer fixed**: since 0.1.0 a fresh database could not be built — an index stood in the
  schema before its table — so the first import on a computer that had never run isnady failed ("no such table:
  isnad_links"). Databases upgraded from earlier versions were never affected, which is why it went unseen. The
  tables are now created in order, and every release first builds a database from nothing (`tools/release_check.py`).
- **Graders compared fairly**: a grade of the chain only ("Isnaad Sahih" — the chain is sound, the text not judged)
  is no longer compared with a grade of the hadith ("Munkar"). It was 25.8% of Zubair 'Ali Za'i's grades of Sunan
  Abi Dawud (4.5% of al-Albani's). Statistics → Graders and the Hadith Scholars page leave such grades out and say
  how many: alpha 0.705 → 0.738; al-Albani–Zubair agreement 70.0% → 74.4%; Zubair's strictness −0.10 → −0.14.
  The alignment of his grades with the hadith numbers was checked and is right (no shift fits better, in any part
  of the book).
- **Portable applications**: Windows gets one portable `.exe` instead of an installer, macOS a zipped `isnady.app`
  instead of a disk image; the Linux AppImage was portable already. Nothing is installed; a folder named
  `isnady-data` beside the application keeps all its data there (isnady on a USB stick).
- **Version badges that cannot go stale**: the PyPI and npm badges carry the version in their address, so GitHub's
  and npm's image caches can no longer show an older one (0.1.3 showed v0.1.2 there for a while).
- **One command for a new version** (`tools/bump_version.py 0.1.4`): code, npm files, the README's status line and
  badges, the CHANGELOG heading and the npm README, together. The release check now also checks the README, and
  `tools/release_status.py` shows what PyPI, npm, GitHub and the Release page publish after a release.

## [0.1.3] — 2026-10-05

**Deep statistics begin, a glossary to learn from, and two fixes everyone sees.**

- **Learn**: 81 terms of hadith and its sciences, written for isnady with their classical sources — grades, kinds of
  hadith by their chain, chain and text, ways of receiving, judging narrators, generations, Arabic names, Imami
  rijal, books, and isnady's own measures. Each with its Arabic, a one-line and a longer definition in English or
  Turkish, related terms, and its source; searchable in both languages. Pointing at a grade on a search result,
  or at a narrator's rank, shows what it means. `iy term`.
- **Statistics → Graders**, the first deep statistics tab: for a book graded by several scholars, the agreement of
  every pair (same grade, Cohen's kappa, ordinal kappa) with 95% bootstrap intervals; Krippendorff's ordinal alpha;
  a Dawid–Skene model of each hadith's true grade with each grader's confusion matrix and the model's certainty;
  strictness by order only (P below the true grade − P above it) with intervals; pair-by-pair who grades higher;
  the disputed hadith, opening in their book. A pair agreeing far too often to be independent (al-Albani and Muhyi
  al-Din, 98.1%) is one voice in the model. Computed once in the background and kept in a file; `iy stats graders`.
- The Hadith Scholars page measures strictness by order only (how often his grade is lower or higher than the
  others' on the same hadith), no longer by averaging grades as numbers.
- **No more empty space below the results**: the Search page (and the Books reader) ended in thousands of empty
  pixels — up to half the page after widening the window — because each text measured its least height at the
  width it was made with. The page now ends where the last result does, at any window size.
- **Clearer filters on the Narrators and Shia Rijal pages**: each filter sits under its own title (Generation,
  Rank, Book; Assessment), the boxes are plain to see, a chosen filter is coloured, and *Clear filters* appears
  when one is on.

## [0.1.2] — 2026-10-04

**Names that can be read, and a desktop shortcut.**

- **Names, redesigned**: every narrator and scholar is shown by the name he is **known by** — al-A'mash,
  Ibn 'Umar, Abu Hurayra, al-Zuhri, al-Bukhari, Ibn Hajar — large, in Arabic and in Latin letters, with his
  full name and *how* he is known (by-name, kunya, nisba, an ancestor's name) beneath. Below, each part of the
  name on its own line: name (ism), lineage (nasab), kunya, by-name (laqab), nisbas (places marked), client
  of (wala'), other names — the part he is known by marked ★, with a one-line explanation of what the parts
  are. The same card on the Narrators, Shia Rijal and Hadith Scholars pages; the lists, the chains and the
  books use the same known-as names. The entry as the critic wrote it is folded into the critics' card.
- Which name a person is known by is taken only from what the sources say: Ibn Hajar's cross-references, an
  entry that opens with the kunya, or "known as …" in the entry. A name shared by several narrators names only
  the one the chains cite far more often ("Ibn 'Umar" is the Companion); a by-name inside someone else's name
  ("… bint Abi Bakr al-Siddiq") is not taken as hers. Checked on blind samples of the most-cited narrators.
  Readings are in English for now; Turkish and other languages come with the interface language.
- **Create Desktop Shortcut** (Tools menu, `iy shortcut`): isnady on the desktop and in the applications menu,
  with its own icon, starting isnady the way it is installed (AppImage, application, or `isnady-gui`). The
  Desktop folder is the system's own (e.g. "Masaüstü"); on Windows the shortcut and the taskbar show isnady's
  icon, not Python's.

## [0.1.1] — 2026-10-04

**Desktop applications, one release for every place, and two new sections.**

- **Desktop applications** on every GitHub Release: a Windows installer (`.exe`), a Linux `AppImage`, and
  macOS apps (`.dmg`, Apple silicon and Intel) — isnady with everything it needs, including the AI features.
  The application has its own icon.
- **One release, everywhere at once**: a version tag builds the Python package and the three applications
  first; only when every build succeeds is anything published — PyPI, then the GitHub Release with all files
  and their checksums. A check stops the release if the version differs anywhere. The npm README is now made
  from this README, so GitHub, PyPI and npm say the same.
- **Books**: open every imported work and read it in its own order — a hadith collection chapter by chapter,
  each hadith with its card; Ibn Hajar's *Taqrib* letter by letter. Previous / next, find in a chapter,
  languages, isnady remembers where you were. *In its book* on every search result opens the hadith in its
  chapter. Works are general (any depth, any kind of book), the shape of isnady's own exchange format.
- **Shia Rijal**: al-Najashi's *Rijal* — 1,266 narrators — read on the Imami scale: reliability (thiqa,
  praised, weak) and creed (Imami, Waqifi, Fathi, Zaydi, 'ammi …), giving the classical four (thiqa, mamduh,
  muwaththaq, da'if); the critic's words always shown; checked on four blind samples. Shia narrators are never
  matched to the (Sunni) chains. *Open his entry in the book* on both Narrators pages.
- Command line: `iy book`, `iy import najashi`.
- Database schema 7, upgraded in place. Re-import the Taqrib (Data Sources → Update) to read it as a book.

## [0.1.0] — 2026-10-04

- **Narrators** page: every narrator of the Taqrib, searchable in Arabic or Latin letters, filtered by tabaqa,
  rank and book; Ibn Hajar's verdict, tabaqa, death year, teachers and students in the chains.
- **Hadith Scholars** page: compilers, graders and critics measured from the data — agreement between graders,
  Cohen's kappa, a strictness index (the classical mutashaddid / mutasahil), with plain explanations.
- **Takhrij**: the other narrations of each hadith across the imported books ("Also narrated in").
- Names in Latin letters, Turkish and English. The Taqrib reader identifies 52.1% of the names in the chains.
- Pages follow the window's width; Qt's harmless font messages are silenced.

## [0.0.9] — 2026-10-01

- **Search by meaning (AI)**: cross-lingual latent semantic analysis learnt from the imported texts — a Turkish
  query finds its Arabic original (92.8% in the first ten for hadith never seen while learning).
  `pip install "isnady[ai]"`, `iy ai build`, `iy search --mode meaning`.

## [0.0.8] — 2026-10-01

- `iy update` updates every copy of isnady **where it is installed** (system, user, virtual environment, pipx,
  clone); nothing is ever removed or moved. The one-line installers follow the same rule.

## [0.0.7] — 2026-09-30

- `iy doctor`, one-line installers (`install.sh`, `install.ps1`), a quiet installation check at start.

## [0.0.6] — 2026-09-30

- Narrators identified in the chains from Ibn Hajar's *Taqrib al-Tahdhib*; data sources inside the application
  with *Import all*; a movable data folder.

## [0.0.5] — 2026-09-29

- Appearance settings (fonts, sizes, colours per script); one command under several names (`isnady`, `iy`).

## [0.0.4] — 2026-09-29

- Search no longer freezes the window: results are drawn in steps, Arabic text is shaped once.

## [0.0.3] — 2026-09-29

- A database that cannot be opened is explained on the page, with the way to repair it.

## [0.0.1] – [0.0.2] — 2026-09

- First releases: search across hadith collections in Arabic and translations; chains of transmission.
