"""The Turkic languages -> page/turkic.json, build/out/turkic.js

Words are CLDR's or Wiktionary's where they exist, then the ones named in LANGS. Chan's lists (sources/chan-turkic.json,
as printed) give the languages with no spelling in those sources, and the pattern of 11-29 for the others.
Transliteration is Turcological: ï for the back unrounded vowel, q and ɣ in words with back vowels."""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
CLDR = json.load(open("sources/cldr-turkic.json"))
WIKT = json.load(open("sources/wiktionary-turkic.json"))["modules"]
CHAN = json.load(open("sources/chan-turkic.json"))
L = {}
TENS = range(10, 100, 10)
KEYS = [*range(1, 10), *range(10, 101, 10)]


def put(l, n, w, read="", star=0, variants=()):
    """variants: [(native, Latin)]"""
    w, read = N(w), N(read or w)
    v = []
    for a, b in variants:
        a, b = N(a), N(b or a)
        if a and (a, b) != (w, read) and [a, b, b] not in v:
            v.append([a, b, b])
    L.setdefault(l, {})[n] = [l, n, w, read, "", star, v]


def fill(l, known=99, join=" ", numbers=range(11, 100), order="tu"):
    """Compounds from the tens and ones, starred above known. Existing words are kept."""
    for n in numbers:
        t, u = n - n % 10, n % 10
        if u and n not in L[l] and t in L[l] and u in L[l]:
            a, b = (L[l][x] for x in ((t, u) if order == "tu" else (u, t)))
            put(l, n, a[2] + join + b[2], a[3] + join + b[3], int(n > known))


def words(l, text, latin=None, known=29, **k):
    """ "one two ... ten twenty ... hundred", variants after |, _ for a space and - for a gap; latin(word) romanises"""
    items = text.split()
    assert len(items) == 19, (l, len(items))
    for n, w in zip(KEYS, items):
        if w != "-":
            f = [x.replace("_", " ") for x in w.split("|")]
            f = [(x, latin(x) if latin else x) for x in f]
            put(l, n, *f[0], 0, f[1:])
    fill(l, known, **k)


# ---- transliteration -----------------------------------------------------------------------------------
BASE = dict(
    zip(
        "абвгдежзийклмнопрстухчшыэёүөұіәӱӧ", "a b v g d e ž z i y k l m n o p r s t u x č š ï e ö ü ö u i ä ü ö".split()
    )
)
BASE |= dict(zip("ғҡқҙҫһӗӑҕҗј", "ɣ q q ð ś h ĕ ă ɣ ǰ ʲ".split())) | {"ь": "ʹ"}
MORE = {
    "ky": {"ж": "ǰ"},
    "kk": {"и": "iy"},
    "ba": {"ҫ": "θ"},
    "krc": {"ж": "ǰ", "ю": "ü"},
    "kum": {"ю": "yü"},
    "nog": {"ю": "yü"},
    "kjh": {"і": "ĭ"},
    "kim": {"і": "ĭ", "ъ": "ʔ", "ё": "yo"},
}
PAIRS = {
    "krc": {"дж": "ǰ", "гъ": "ɣ", "къ": "q"},
    "kum": {"гъ": "ɣ", "къ": "q", "уь": "ü"},
    "nog": {"уь": "ü", "оь": "ö"},
    "alt": {"ј": "dʲ"},
    "kk": {"елу": "elüw"},
}


def cyrillic(l):
    def word(w):
        for a, b in PAIRS.get(l, {}).items():
            w = w.replace(a, b)
        if l in ("tt", "ba", "kum", "nog") and w[0] == "е":
            w = "y" + w
        r = "".join((BASE | MORE.get(l, {})).get(c, c) for c in w)
        # languages that write one letter for k and q, or for g and ɣ
        if l in ("tt", "nog", "alt", "ky", "tyv", "dlg") and re.search("[aïou]", r) and not re.search("[eiöüä]", r):
            r = r.replace("g", "ɣ").replace("k", "q")
        return r

    return lambda s: N(" ".join(word(w) for w in N(s).split(" ")))


UYG = dict(zip("اەېىوۇۆۈبتچخدرزسشغقكگلمنيپھ", "a ä e i o u ö ü b t č x d r z s š ɣ q k g l m n y p h".split())) | {
    "ئ": ""
}


def uyghur(s):
    return "".join(UYG.get(c, c) for c in s)


# ---- CLDR and Wiktionary modules -------------------------------------------------------------------------
for l in ("tr", "az", "kk", "ky", "ba", "cv"):
    f = cyrillic(l) if l in ("kk", "ky", "ba", "cv") else lambda w: w
    for n, w in enumerate(CLDR[l]["numbering"]):
        put(l, n, w, f(w))
put("az", 80, "səksən", "", 0, [("həştad", "")])
put("az", 100, "yüz", "", 0, [("bir yüz", "")])
f = cyrillic("cv")
for n in range(11, 100):  # Chan and Wiktionary use the full words after a ten
    if n % 10 > 1:
        a, b = CLDR["cv"]["numbering"][n].rsplit(" ", 1)[0], CLDR["cv"]["numbering"][n % 10]
        r = L["cv"][n]
        put("cv", n, r[2], r[3], 0, [(a + " " + b, f(a + " " + b))])

for l, known in ("uz", 99), ("tk", 99), ("crh", 99), ("tt", 99), ("alt", 99), ("sah", 29), ("ug", 29):
    f = uyghur if l == "ug" else cyrillic(l) if l in ("tt", "alt", "sah") else lambda w: w
    for n, v in WIKT[l].items():
        if int(n) in [0, *KEYS]:
            put(l, int(n), v[0], f(v[0]))
    fill(l, known, numbers=range(11, 20), join="" if l == "tt" else " ")
    fill(l, known)

# ---- spellings collected from Johanson 2021, Wiktionary's entries and Chan --------------------------------
words("gag", "bir iki üç dört beş altı edi sekiz dokuz on yirmi otuz kırk elli altmış etmiş seksen doksan üz|yüz")
words(
    "kaa", "bir eki úsh tórt bes altı jeti segiz toǵız on jigirma otız qırq|qırıq eliw alpıs jetpis seksen toqsan júz"
)
words(
    "krc",
    "бир эки юч тёрт беш алты джети сегиз тогъуз он джыйырма отуз|джыйырма_бла_он къыркъ|эки_джыйырма "
    "элли|эки_джыйырма_бла_он алтмыш|юч_джыйырма джетмиш|юч_джыйырма_бла_он сексен|тёрт_джыйырма "
    "токъсан|тёрт_джыйырма_бла_он джюз|жюз",
    cyrillic("krc"),
)
words(
    "kum",
    "бир эки уьч дёрт беш алты етти сегиз тогъуз он йигирма отуз къыркъ элли алтмыш етмиш сексен токъсан юз",
    cyrillic("kum"),
)
words(
    "nog",
    "бир эки уьш доьрт бес алты йети|ети сегиз тогыз он йырма отыз кырк элли алпыс етпис сексен токсан юз",
    cyrillic("nog"),
)
words(
    "kjh",
    "пір ікі ӱс тӧрт пис алты читі сигіс тоғыс он чибірге отыс хырых иліг алтон читон сигізон тоғызон чӱс",
    cyrillic("kjh"),
)
words(
    "tyv",
    "бир ийи үш дөрт беш алды чеди сес тос он чээрби үжен дөртен бежен алдан чеден сезен тозан чүс",
    cyrillic("tyv"),
)
words(
    "kim",
    "бірәә иъһ\u0303и үш дөрт беш аълты чеді сеъһес тоъһос он иъһён үчжөн дөртөн бечжөн аълтон чедон сеъһезон тоъһозон чүс",
    cyrillic("kim"),
)
words(
    "cjs",
    "пир ийги ӱш тӧрт пеш алты четти сегис тоғус он чегирбе|чебирге одус қырық элиг алтон четтон сегизон тоғузон чӱс",
    cyrillic("cjs"),
)
for n in (80, 90):  # Johanson gives these in transcription only
    L["cjs"][n][5] = 1
words(
    "dlg",
    "биир икки үс түөрт биэс алта һэттэ агыс тогус уон һүүрбэ отут түөрт_уон биэс_уон алта_уон һэттэ_уон агыс_уон "
    "тогус_уон|тогуһ_уон һүүс",
    cyrillic("dlg"),
)

# ---- Chan's lists ----------------------------------------------------------------------------------------
STRESS = re.compile("[ˈˌ']")


def chan(l, drop=(), fix={}, forms=lambda w: w):
    """1-30 and the tens as printed, without stress marks and remarks; 31-99 built from them and starred"""
    for n, w in CHAN[l].items():
        n = int(n)
        w = forms(fix.get(n, w))
        w = STRESS.sub("", re.sub(r"\s*\([^()]*[\dx+][^()]*\)|\s*\*|\s*<.*", "", w)).replace("g", "ɡ")
        w = re.sub(r"(?<=\w):", "ː", w)
        f = [x.strip() for x in re.split(r"\s*/\s*|\s*,\s*", w) if x.strip()]
        if f and n not in drop:
            put(l, n, f[0], "", 0, [(x, "") for x in f[1:]])


for l in "uzs ybe klj qxq slr atv clw uum kdr".split():
    chan(
        l,
        drop=(80,) if l == "ybe" else (),
        fix={
            "ybe": {20: "jiɣərmə"},
            "qxq": {10: "ᶷon", 11: "ᶷon biːɹ / ᶷommɪɹ"},
            "clw": {12: "on iɡi"},
        }.get(l, {}),
    )
    fill(l, 29)
for n, w in (60, "ahmuʂ"), (70, "jehmuʃ"), (80, "sexsen"), (90, "toxsen"), (100, "jyz"):
    put("slr", n, L["slr"][n][2], "", 0, [(w, "")])
chan("aib")
chan("ili", drop=range(11, 20))
fill("ili", 10)
chan(
    "kmz",
    drop=[*range(11, 20), *range(21, 30)],
    fix={1: "[bir]"},
    forms=lambda w: re.search(r"\[(.*?)\]", w)[1] if "[" in w else w,
)
put("kmz", 1, "bir")
fill("kmz", 29)


# ---- older languages ---------------------------------------------------------------------------------------
def paired(l, text):
    """ "native:latin|native:latin ..." in the order of KEYS, - for a gap"""
    items = text.split()
    assert len(items) == 19, (l, len(items))
    for n, w in zip(KEYS, items):
        if w != "-":
            f = [tuple(x.replace("_", " ").split(":")) for x in w.split("|")]
            put(l, n, *f[0], 0, f[1:])


paired(
    "otk",
    "𐰋𐰃𐰼:bir 𐰚𐰃:äki 𐰇𐰲:üč 𐱅𐰇𐰼𐱅:tört 𐰋𐰃𐱁:beš 𐰞𐱃𐰃:altï 𐰘𐱅𐰃:yeti 𐰾𐰚𐰔:säkiz 𐱃𐰸𐰆𐰕:tokuz 𐰆𐰣:on 𐰘𐰏𐰃𐰼𐰢𐰃:yegirmi "
    "𐰆𐱃𐰔:otuz 𐰴𐰃𐰺𐰴:kïrk 𐰠𐰏:älig 𐰡𐰢𐱁:altmïš 𐰘𐱅𐰢𐰾:yetmiš 𐰾𐰚𐰔_𐰆𐰣:säkiz_on 𐱃𐰸𐰆𐰕_𐰆𐰣:tokuz_on 𐰘𐰇𐰕:yüz",
)
# Old Turkic counts towards the next ten: 34 is "four forty"
for n in range(11, 90):
    if n % 10:
        a, b = L["otk"][n % 10], L["otk"][n - n % 10 + 10]
        put("otk", n, a[2] + " " + b[2], a[3] + " " + b[3], int(n not in (11, 21, 22, 34, 35, 88)))

ERDAL = (
    "bir iki üč tört beš altï yeti säkiz tokuz on yegirmi otuz kïrk älig altmïš yetmiš säkiz_on tokuz_on yüz".split()
)
for n, r in zip(KEYS, ERDAL):
    r = [x.replace("_", " ") for x in r.split("|")]
    w = WIKT["oui"][str(n)][0]
    put("oui", n, w, r[0], 0, [(w, x) for x in r[1:]])
for n in range(11, 100):
    t, u = n - n % 10, n % 10
    if u:
        o = L["oui"]
        early = n < 90 and (o[u][2] + " " + o[t + 10][2], o[u][3] + " " + o[t + 10][3])
        late = (o[t][2] + " " + o[u][2], o[t][3] + " " + o[u][3])
        if n < 20:
            put("oui", n, *early, int(n != 11))
        else:
            put("oui", n, *late, int(n != 51), [early] if early else [])

paired(
    "chg",
    "بر:bir اکی:ikki|ایکی:ikki اوج:üč تورت:tört بش:bäš التە:altä یتە:yättä|یتی:yätti سکز:säkkiz توقوز:toqquz اون:on "
    "یکرمە:yigirmä|یکرمی:yigirmi اوتوز:ottuz قیرق:qirq الیک:ällik التمیش:altmiš|اتمیش:atmiš یتمیش:yätmiš سکسان:säksän "
    "توقسان:toqsan یوز:yüz",
)
put("chg", 12, "اون ایکی", "on ikki")
fill("chg", 19)
paired(
    "ota",
    "بر:bir ایكی:iki اوچ:üç درت:dört بش:beş آلتی:altı یدی:yedi سكز:sekiz طقوز:dokuz اون:on یگرمی:yigirmi "
    "اوتوز:otuz قرق:kırk اللی:elli آلتمش:altmış یتمش:yetmiş سكسان:seksan طقسان:doksan یوز:yüz",
)
put("ota", 0, "صفر", "sıfr")
fill("ota", 10)
paired(
    "xbo",
    "بىر:bir اكى:eki وج:weč توات:tüwät بيال:biel الط:altï جدى:ǰedi سكر:sekir طخر:tuxur وان:wan جيرم:ǰiyirmi وطر:vutur "
    "خرخ:xïrïx الو:elü الطمل:altmulï - سكر_وان:sekir_wan طوخر_وان:toxur_wan جور:ǰür",
)

# ---- languages -------------------------------------------------------------------------------------------
H = "https://lingweb.eva.mpg.de/channumerals/"
R = "https://github.com/unicode-org/cldr/blob/main/common/rbnf/"
W = "https://en.wiktionary.org/wiki/Module:number_list/data/"
P = "https://en.wiktionary.org/wiki/Category:Proto-Turkic_numerals"


def lang(id, name, auto, script, src, url="", note="", ord="tt", zero=48):
    return dict(
        id=id,
        name=name,
        auto=auto,
        tag=f"{id}-{script}",
        dir="rtl" if script in ("Arab", "Orkh", "Ougr") else "ltr",
        zero=zero,
        src=src,
        url=url,
        ord=ord,
        note=note,
    )


X = "The compounds above 30 are starred, built on the source’s 21–29."
S = "The spellings are from Johanson 2021 and Wiktionary, and the pattern of 11–29 from Chan. The compounds above 30 are starred."
LANGS = [
    lang(
        "otk",
        "Old Turkic",
        "",
        "Orkh",
        "Erdal 2004, pp. 220–221; spellings from Wiktionary",
        P,
        "The language of the 8th-century inscriptions, written without most of its vowels. It counts towards the next ten: 34 is tört kïrk, “four forty”, meaning the fourth on the way to forty. Of the compounds the source gives 11, 21, 22, 34, 35 and 88, and the others are starred. 31 is also otuz artokï bir, “thirty, its surplus one”. The nineties could not work this way, since altï yüz is already 600, so 91–99 are blank. An Uyghur manuscript has tokuz örki for 99.",
        "oo",
    ),
    lang(
        "oui",
        "Old Uyghur",
        "",
        "Ougr",
        "Erdal 2004, pp. 220–221; spellings from Wiktionary",
        W + "oui",
        "Early texts count towards the next ten like Old Turkic, and later ones put the ten first, as in älig bir, 51. The later way is shown, with the early one beside it. For 11–19 only the early way is shown. The source gives 11 and 51, and the other compounds are starred. The script is usually written in vertical columns, and is set here in horizontal lines.",
        "ot",
    ),
    lang(
        "chg",
        "Chagatay",
        "چغتای",
        "Arab",
        "Schluessel 2018, p. 175",
        "",
        "In the book’s spelling, which varies in manuscripts. A ten and a unit can also be joined by vä “and”, as in qïrq vä yeti, 47 (Eckmann 1966, p. 105). The compounds above 20 are starred, but the source gives the rule for them.",
        zero=0x6F0,
    ),
    lang(
        "xbo",
        "Volga Bulghar",
        "",
        "Arab",
        "Wiktionary, Proto-Turkic entries",
        P,
        "Read from grave inscriptions of the 13th and 14th centuries, the closest known relative of Chuvash. Its r matches the z of other Turkic languages, as in 8, 9 and 100. The vowels are reconstructed, and readings differ. No word for 70 or for a compound is given.",
        zero=0x660,
    ),
    lang(
        "cv",
        "Chuvash",
        "Чӑвашла",
        "Cyrl",
        "CLDR",
        R + "cv.xml",
        "The words for 1–9 have a full form for counting and a short one before nouns. After a ten, CLDR uses the short form, and Wiktionary and Chan’s list use the full one, shown beside it.",
    ),
    lang(
        "klj",
        "Khalaj",
        "",
        "Latn",
        "Doerfer in Chan 1999",
        H + "Khalaj.htm",
        "IPA. The older system counts in fifties: 60 is “fifty ten” and 90 “fifty forty”. Persian words are often used instead. Johanson 2021 (p. 533) also has üːč hottuz, “three thirties”, for 90. "
        + X,
    ),
    lang(
        "ota",
        "Ottoman Turkish",
        "لسان عثمانی",
        "Arab",
        "Wiktionary",
        W + "ota",
        "The compounds are starred, built on the Turkish pattern.",
        zero=0x660,
    ),
    lang("tr", "Turkish", "Türkçe", "Latn", "CLDR", R + "tr.xml"),
    lang(
        "gag",
        "Gagauz",
        "Gagauz dili",
        "Latn",
        "Johanson 2021, p. 531; Wiktionary; Menz in Chan 2013",
        H + "Gagauz.htm",
        S,
    ),
    lang(
        "az",
        "Azerbaijani",
        "Azərbaycan dili",
        "Latn",
        "CLDR",
        R + "az.xml",
        "The other word for 80 is Persian, from Wiktionary.",
    ),
    lang("qxq", "Qashqai", "", "Latn", "Bulut in Chan 2007", H + "Kashkay.htm", "IPA. " + X),
    lang(
        "kmz",
        "Khorasani Turkic",
        "",
        "Latn",
        "Tulu in Chan 2013",
        H + "Turkish-Khorasani.htm",
        "IPA, from the Quchan dialect. The words for 80 and 90 are Persian. " + X,
    ),
    lang(
        "tk",
        "Turkmen",
        "Türkmençe",
        "Latn",
        "Wiktionary",
        W + "tk",
        "The letters s and z are said as the “th” sounds of thin and this.",
    ),
    lang(
        "slr",
        "Salar",
        "",
        "Latn",
        "Farrow in Chan 2007; Lin 1986 in Chan",
        H + "Salar.htm",
        "IPA. This is the traditional system, which counts in fifties: 60 is “one fifty ten” and 100 “two fifties”. The second words for 60–100 are Lin’s, in a simpler transcription. "
        + X,
    ),
    lang("uz", "Uzbek", "Oʻzbekcha", "Latn", "Wiktionary", W + "uz"),
    lang(
        "uzs",
        "Southern Uzbek",
        "",
        "Latn",
        "Chan 2007 (contributor not named)",
        H + "Uzbek-Southern.htm",
        "IPA. Spoken in Afghanistan and written in Arabic script, but the source gives only the sounds. " + X,
    ),
    lang(
        "ug",
        "Uyghur",
        "ئۇيغۇرچە",
        "Arab",
        "Wiktionary",
        W + "ug",
        "The compounds above 30 are starred, built on the 11–29 in Chan’s list.",
    ),
    lang(
        "ili",
        "Ili Turki",
        "",
        "Latn",
        "Washington in Chan 2011, from Hahn 1991",
        H + "Ili-Turki.htm",
        "IPA. The source gives no compounds, so they are all starred, built on the pattern of Uyghur and Uzbek.",
    ),
    lang(
        "aib",
        "Äynu",
        "",
        "Latn",
        "Sun in Chan 1999",
        H + "Ainu-CN.htm",
        "IPA. The grammar is Uyghur, but the numbers are Persian. The compounds above 30 are not given, and are left blank because the forms change.",
    ),
    lang("crh", "Crimean Tatar", "Qırımtatarca", "Latn", "Wiktionary", W + "crh"),
    lang(
        "uum",
        "Urum",
        "",
        "Latn",
        "Moisidi & Skopeteas in Chan 2012",
        H + "Urum.htm",
        "IPA, from the Urum of Georgia. " + X,
    ),
    lang("kdr", "Karaim", "", "Latn", "Schönig in Chan 1999", H + "Karaim.htm", "IPA. " + X),
    lang(
        "krc",
        "Karachay-Balkar",
        "Къарачай-Малкъар",
        "Cyrl",
        "Johanson 2021, p. 531; Wiktionary; Seegmiller in Chan 1999",
        H + "Karachay-Balkar.htm",
        "An older system counts in twenties, and is shown beside the round tens: 70 is “three twenties and ten”. " + S,
    ),
    lang(
        "kum", "Kumyk", "Къумукъ", "Cyrl", "Johanson 2021, p. 531; Wiktionary; Humnick in Chan 2007", H + "Kumyk.htm", S
    ),
    lang("tt", "Tatar", "Татарча", "Cyrl", "Wiktionary", W + "tt", "11–19 are written as one word."),
    lang("ba", "Bashkir", "Башҡортса", "Cyrl", "CLDR", R + "ba.xml"),
    lang(
        "nog", "Nogai", "Ногай", "Cyrl", "Johanson 2021, p. 531; Wiktionary; Schönig in Chan 1999", H + "Nogai.htm", S
    ),
    lang("kk", "Kazakh", "Қазақша", "Cyrl", "CLDR", R + "kk.xml"),
    lang(
        "kaa",
        "Karakalpak",
        "Qaraqalpaqsha",
        "Latn",
        "Ljøkjell in Chan 2006; spellings after Wiktionary",
        H + "Karakalpak.htm",
        "In today’s Latin alphabet. Wiktionary has only some of the words in it, and the others are respelled from its Cyrillic and from the IPA in Chan’s list. Its Karakalpak number module is a copy of the Crimean Tatar one, so it is not used. The compounds above 30 are starred, built on Chan’s 21–29.",
    ),
    lang("ky", "Kyrgyz", "Кыргызча", "Cyrl", "CLDR", R + "ky.xml"),
    lang("alt", "Southern Altai", "Алтай тил", "Cyrl", "Wiktionary", W + "alt", "The letter ј is a soft d."),
    lang(
        "atv",
        "Northern Altai",
        "",
        "Latn",
        "Sergey N. in Chan 2009",
        H + "Altai-Northern.htm",
        "IPA, from the Kumandy variety. " + X,
    ),
    lang(
        "cjs",
        "Shor",
        "Шор тили",
        "Cyrl",
        "Wiktionary; Johanson 2021, pp. 531–534; Schönig in Chan 1999",
        H + "Shor.htm",
        "80 and 90 are starred because only their transcription was found, sägizon and toɣuzon. The pattern of 11–29 is Chan’s, and the compounds above 30 are starred.",
    ),
    lang("clw", "Chulym", "", "Latn", "Schönig in Chan 1999", H + "Chulym.htm", "IPA. " + X),
    lang(
        "kjh",
        "Khakas",
        "Хакас тілі",
        "Cyrl",
        "Johanson 2021, p. 531; Wiktionary; Schönig in Chan 1999",
        H + "Khakas.htm",
        S,
    ),
    lang(
        "ybe",
        "Western Yugur",
        "",
        "Latn",
        "Chen & Lei 1985 in Chan",
        H + "Yugur-West.htm",
        "IPA. The page prints the word for 90 under 80 too, so 80–89 are left blank. " + X,
    ),
    lang(
        "tyv",
        "Tuvan",
        "Тыва дыл",
        "Cyrl",
        "Johanson 2021, pp. 531–533; Wiktionary; Voinov in Chan 2016",
        H + "Tuvan.htm",
        S,
    ),
    lang(
        "kim",
        "Tofa",
        "Тоъфа дыл",
        "Cyrl",
        "Johanson 2021, pp. 531–535; Schönig in Chan 1999",
        H + "Karagas.htm",
        "Every ten from 20 up is a unit joined to “ten”. The compounds above 30 are starred, built on Chan’s 21–29.",
    ),
    lang(
        "sah",
        "Sakha (Yakut)",
        "Сахалыы",
        "Cyrl",
        "Wiktionary; Schönig in Chan 1999",
        W + "sah",
        "The compounds above 30 are starred, built on the source’s 21 and Chan’s 21–29.",
    ),
    lang(
        "dlg",
        "Dolgan",
        "Дулҕан",
        "Cyrl",
        "Wiktionary; Monastyrev in Chan 2007",
        H + "Dolgan.htm",
        "The spellings are Wiktionary’s, and the compounds follow Chan’s list. Those above 30 are starred.",
    ),
]

if __name__ == "__main__":
    ids = [m["id"] for m in LANGS]
    assert len(ids) == len(set(ids)) and set(ids) == set(L), set(ids) ^ set(L)
    rows = [L[i][n] for i in ids for n in sorted(L[i])]
    own = {m["id"]: m["tag"][-4:] for m in LANGS}
    blocks = dict(
        Arab="ARABIC", Cyrl="CYRILLIC", Orkh="OLD TURKIC", Ougr="OLD UYGHUR", Latn=("LATIN", "GREEK", "MODIFIER")
    )
    for r in rows:
        for w in [r[2], r[3]] + [x for v in r[6] for x in v]:
            assert w and N(w) == w and not re.search(r"[/~<>*,?=\[\]:]", w) and w == w.strip() and "  " not in w, r
            assert not any(U.category(c) in ("Cc", "Cf", "Co", "Cn") for c in w), r
        for w in [r[2]] + [v[0] for v in r[6]]:
            for c in w:
                if U.category(c) in ("Lo", "Ll"):
                    assert U.name(c).startswith(blocks[own[r[0]]]), (r, c, U.name(c))
        for w in [r[3]] + [v[1] for v in r[6]]:
            assert all(U.category(c)[0] != "L" or U.name(c).startswith(blocks["Latn"]) for c in w), r
    dump = lambda r: json.dumps(r, ensure_ascii=False, separators=(",", ":"))
    open("page/turkic.json", "w").write("[\n" + ",\n".join(map(dump, rows)) + "\n]")
    open("build/out/turkic.js", "w").write("[" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in LANGS) + "]")
    for i in ids:
        d = L[i]
        gaps = [n for n in range(101) if n not in d]
        print("##", i, len(d), "gaps", gaps if len(gaps) < 12 else len(gaps))
        for n in sorted(d):
            if n < 13 or n in (19, 21, 22, 37, 45, 61, 99) or n % 10 == 0:
                r = d[n]
                v = "(" + ", ".join(x[0] if x[0] == x[1] else x[0] + "=" + x[1] for x in r[6]) + ")" if r[6] else ""
                print(f"{n}:{r[2]}{'=' + r[3] if r[3] != r[2] else ''}{'*' * r[5]}{v}", end=" ")
        print()
