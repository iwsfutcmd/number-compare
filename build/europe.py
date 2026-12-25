"""The Indo-European branches of Europe and Armenian -> page/<family>.json, build/out/<family>.js

Words come from CLDR where it has rules, with Wiktionary's other forms as variants; otherwise from the
list named in LANGS. Forms typed in here are from the source named in the language's entry."""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
CLDR = json.load(open("sources/cldr-europe.json"))
WIKT = json.load(open("sources/wiktionary-europe.json"))
CHAN = json.load(open("sources/chan-europe.json"))
L = {}


# ---- transliteration -------------------------------------------------------------------------------
def table(text, extra=""):
    t = dict(p.split(":", 1) for p in (text + " " + extra).split())
    return {k: v for k, v in t.items()}


SLAV = (
    "а:a б:b в:v г:g д:d е:e ж:ž з:z и:i й:j к:k л:l м:m н:n о:o п:p р:r с:s т:t у:u ф:f х:x ц:c ч:č ш:š щ:šč ю:ju я:ja"
)
CYR = {
    "ru": table(SLAV, "ы:y ь:ʹ ъ:ʺ э:è ё:ë"),
    "be": table(SLAV, "г:h і:i ы:y ь:ʹ э:è ё:ë ў:ŭ"),
    "uk": table(SLAV, "г:h ґ:g и:y і:i ї:ji є:je ь:ʹ ʼ:ʼ"),
    "rue": table(SLAV, "г:h ґ:g и:y ы:ŷ і:i ї:ji є:je ё:jo ӱ:ü ь:ʹ"),
    "bg": table(SLAV, "щ:št ъ:ă ь:j"),
    "mk": table(SLAV, "х:h ѓ:ǵ ѕ:dz ј:j љ:lj њ:nj ќ:ḱ џ:dž"),
    "sr": table(SLAV, "х:h ђ:đ ј:j љ:lj њ:nj ћ:ć џ:dž"),
    "cu": table(SLAV, "ъ:ŭ ь:ĭ ꙑ:y ѧ:ę ѩ:ję ѫ:ǫ ѭ:jǫ ѣ:ě ѥ:je щ:št"),
}
ARM = table(
    "ա:a բ:b գ:g դ:d ե:e զ:z է:ē ը:ə թ:tʻ ժ:ž ի:i լ:l խ:x ծ:c կ:k հ:h ձ:j ղ:ł ճ:č մ:m յ:y ն:n շ:š ո:o չ:čʻ պ:p ջ:ǰ ռ:ṙ ս:s վ:v տ:t"
    " ր:r ց:cʻ ւ:w փ:pʻ ք:kʻ օ:ō ֆ:f և:ew"
)
GOTH = table("𐌰:a 𐌱:b 𐌲:g 𐌳:d 𐌴:ē 𐌵:q 𐌶:z 𐌷:h 𐌸:þ 𐌹:i 𐌺:k 𐌻:l 𐌼:m 𐌽:n 𐌾:j 𐌿:u 𐍀:p 𐍂:r 𐍃:s 𐍄:t 𐍅:w 𐍆:f 𐍇:x 𐍈:ƕ 𐍉:ō")
HEB = table("ב:b ג:g ד:d ה:h ז:z ח:kh ט:t כ:kh ל:l מ:m ם:m נ:n ן:n ס:s ע:e צ:ts ץ:ts ק:k ר:r ש:sh ו:u")


def by_table(t):
    return lambda w: N("".join(t.get(c, c) for c in N(w)))


def greek(ancient):
    base = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "a b g d e z ē th i k l m n x o p r s s t y ph ch ps ō".split()))
    if not ancient:
        base |= {"β": "v", "φ": "f", "η": "ī"}

    def f(w):
        out = []
        for word in w.split(" "):
            cl = []  # [letter, marks]
            for c in U.normalize("NFD", word):
                if U.combining(c):
                    cl[-1][1] += c
                else:
                    cl.append([c, ""])
            r = ""
            for i, (c, m) in enumerate(cl):
                rough = "\u0314" in m
                m = m.replace("\u0313", "").replace("\u0314", "").replace("\u0342", "\u0302")
                prev = cl[i - 1] if i else ["", ""]
                nxt = cl[i + 1][0] if i + 1 < len(cl) else ""
                diph = c in "ιυ" and prev[0] in tuple("αεοη") and "\u0308" not in m
                x = "n" if c == "γ" and nxt in tuple("γκχξ") else "u" if c == "υ" and diph else base[c]
                if rough and diph:
                    r = r[: -len(base[prev[0]])] + "h" + base[prev[0]]
                r += ("h" if rough and not diph else "") + x[0] + m + x[1:]
            out.append(r)
        return N(" ".join(out))

    return f


def armenian(w):
    return by_table(ARM)(w.replace("ու", "\ue000")).replace("\ue000", "u")


def gothic(w):
    return by_table(GOTH)(w).replace("ēi", "ei")


def yiddish(w):
    w = U.normalize("NFD", w)
    for a, b in (
        ("וו", "v"),
        ("ייַ", "ay"),
        ("ײַ", "ay"),
        ("יי", "ey"),
        ("ײ", "ey"),
        ("וי", "oy"),
        ("אַ", "a"),
        ("אָ", "o"),
        ("אי", "i"),
        ("או", "u"),
        ("פֿ", "f"),
        ("פּ", "p"),
        ("ף", "f"),
    ):
        w = w.replace(U.normalize("NFD", a), b)
    cons = tuple("בגדהזחטכלמםנןסצץקרשvf")
    r = ""
    for i, c in enumerate(w):
        if c == "י":
            r += "i" if (i == 0 or w[i - 1] in cons) else "y"
        else:
            r += "" if c == "א" else HEB.get(c, c)  # a bare alef only carries the next vowel
    return N(r)


def bare(w, marks):
    return N("".join(c for c in U.normalize("NFD", w) if c not in marks))


TR = {l: by_table(t) for l, t in CYR.items()} | {
    "el": greek(False),
    "grc": greek(True),
    "hy": armenian,
    "xcl": armenian,
    "got": gothic,
    "yi": yiddish,
}
# stress and tone marks that ordinary spelling leaves out
STRIP = {"bg": "\u0301", "rue": "\u0301", "lt": "\u0300\u0301\u0303", "grc": "\u0304\u0306"}


# ---- words -----------------------------------------------------------------------------------------
def put(l, n, w, star=0, variants=()):
    w = N(w)
    f = TR.get(l, lambda x: x)
    seen, v = {w}, []
    for x in variants:
        x = N(x)
        if x not in seen:
            seen.add(x)
            v.append([x, f(x), f(x)])
    L.setdefault(l, {})[n] = [l, n, w, f(w), "", star, v]


def clean(l, w):
    w = bare(w, STRIP[l]) if l in STRIP else w
    return N(re.sub(r"\[\[|\]\]", "", w)).replace("\u02bc" if l != "uk" else "\0", "\u2019").strip()


def wikt(l, n, as_id=None):
    return [clean(l, x) for x in WIKT.get(as_id or l, {}).get(str(n), [])]


def cldr(l, style="numbering", source=None, extra=None):
    source = source or l
    for n, w in enumerate(CLDR[source][style]):
        put(l, n, w, 0, wikt(l, n) + ((extra or {}).get(n, [])))


def from_wikt(l, source=None):
    for n in range(101):
        v = wikt(l, n, source)
        if v:
            put(l, n, v[0], 0, v[1:])


def chan(l, merge=False):
    """A list from Chan's site: {"n": "form/variant"}. With merge, it only fills numbers still missing."""
    for n, x in CHAN[l].items():
        n = int(n)
        v = [y.strip() for y in x.split("/")]
        if n not in L.get(l, {}):
            put(l, n, v[0], 0, v[1:])
        elif not merge:
            raise ValueError((l, n))


def build(l, numbers, rule):
    """Starred compounds: rule(tens word, ones word, tens digit, number)."""
    for n in numbers:
        if n % 10 and n not in L[l]:
            put(l, n, rule(L[l][n // 10 * 10][2], L[l][n % 10][2], n // 10, n), 1)


def twenties(l, numbers, rule):
    """Starred compounds on a score: rule(score word, word for 1-19)."""
    for n in numbers:
        if n not in L[l]:
            put(l, n, rule(L[l][n // 20 * 20][2], L[l][n % 20][2]), 1)


# ---- word lists and rules ----------------------------------------------------------------------------
for (
    l
) in "af be bg bs ca cs cy da de el en es fo fr ga hr hy is it lb lt lv mk nl nn pl pt ro ru sk sl sq sr sv uk".split():
    if l == "sl":  # Wiktionary's 21 is a misprint
        WIKT["sl"].pop("21")
    cldr(l)
cldr("nb", source="no")
for l in "la got ang enm non frr yi rue cu kw br xcl".split():
    from_wikt(l)
from_wikt("fy")
for l in CHAN:
    if l != "hyw":
        chan(l)
        if l in ("gd", "gv", "sco"):
            for n, r in L[l].items():
                put(l, n, r[2], 0, [v[0] for v in r[6]] + wikt(l, n))

# Attic Greek: van Emde Boas et al. 2019, table 9.1
GRC = (
    "εἷς δύο τρεῖς τέτταρες πέντε ἕξ ἑπτά ὀκτώ ἐννέα δέκα ἕνδεκα δώδεκα τρεῖς_καὶ_δέκα τέτταρες_καὶ_δέκα πεντεκαίδεκα ἑκκαίδεκα"
    " ἑπτακαίδεκα ὀκτωκαίδεκα ἐννεακαίδεκα εἴκοσι"
).split()
for n, w in enumerate(GRC, 1):
    put("grc", n, w.replace("_", " "), 0, wikt("grc", n))
for n, w in zip(
    range(30, 101, 10), "τριάκοντα τετταράκοντα πεντήκοντα ἑξήκοντα ἑβδομήκοντα ὀγδοήκοντα ἐνενήκοντα ἑκατόν".split()
):
    put("grc", n, w, 0, wikt("grc", n))
for n in range(21, 100):
    if n % 10:
        put(
            "grc",
            n,
            GRC[n % 10 - 1].replace("ἑπτά", "ἑπτὰ").replace("ὀκτώ", "ὀκτὼ") + " καὶ " + L["grc"][n // 10 * 10][2],
            int(n > 21),
            wikt("grc", n),
        )

# Western Armenian: the source is romanised, so the spelling in Armenian letters is supplied here
HYW = dict(enumerate("մէկ երկու երեք չորս հինգ վեց եօթը ութը ինը տասը".split(), 1))
for i, w in enumerate("մէկ երկու երեք չորս հինգ վեց եօթը ութը ինը".split(), 1):
    HYW[10 + i], HYW[20 + i] = "տասն" + w, "քսան " + w
HYW |= dict(zip(range(20, 101, 10), "քսան երեսուն քառասուն յիսուն վաթսուն եօթանասուն ութսուն իննսուն հարիւր".split()))
read = CHAN["hyw"]
for n in range(1, 101):
    t, u = n // 10 * 10, n % 10
    if n in HYW:
        put("hyw", n, HYW[n])
        L["hyw"][n][3] = read[str(n)]
    else:
        put("hyw", n, HYW[t] + " " + HYW[u], 1)
        L["hyw"][n][3] = read[str(t)] + " " + read[str(u)]

# Yiddish: Wiktionary's spelling; the compounds follow the pattern in Chan (Hahn 2002)
YI1 = dict(enumerate("איין צוויי דרײַ פֿיר פֿינף זעקס זיבן אַכט נײַן".split(), 1))
for n in range(21, 100):
    if n % 10:
        put("yi", n, YI1[n % 10] + " און " + L["yi"][n // 10 * 10][2], 1)

UP = range(31, 100)
build("got", range(21, 100), lambda t, u, d, n: t + " 𐌾𐌰𐌷 " + u)
build("non", range(22, 100), lambda t, u, d, n: t + " ok " + u)
build("fy", range(22, 100), lambda t, u, d, n: u + "en" + t)
build("nds", UP, lambda t, u, d, n: L["nds"][20 + n % 10][2].replace("twintig", t))
build("sco", UP, lambda t, u, d, n: t + " " + L["sco"][20 + n % 10][2].split()[1])
build("tsd", UP, lambda t, u, d, n: t + " " + L["tsd"][20 + n % 10][2].split()[1])
for l in ("ltg", "csb"):
    build(l, UP, lambda t, u, d, n: t + " " + u)
build("aln", UP, lambda t, u, d, n: t + " e " + L["aln"][20 + n % 10][2].split()[2])
build("aat", UP, lambda t, u, d, n: t + " e " + u)
build("aae", UP, lambda t, u, d, n: bare(t, "\u0304") + "e" + u)
build("dsb", UP, lambda t, u, d, n: L["dsb"][20 + n % 10][2].replace("dwaźasća", t))
build("hsb", UP, lambda t, u, d, n: L["hsb"][20 + n % 10][2].replace("dwaceći", t))
CU = {2: "дъва десѧти", 3: "три десѧти", 4: "четꙑре десѧти"}
build("cu", range(21, 100), lambda t, u, d, n: CU.get(d, t) + " и " + u)
build("gl", UP, lambda t, u, d, n: t + " e " + u)
build("oc", UP, lambda t, u, d, n: t + "-e-" + u)
build("vec", UP, lambda t, u, d, n: t + "-" + L["vec"][20 + n % 10][2].split("-")[1])
# Celtic scores
build("br", range(32, 40), lambda t, u, d, n: u + " ha " + t)
twenties("br", range(41, 50), lambda s, u: u + " ha " + s)
twenties("br", range(61, 100), lambda s, u: u + " ha " + s)
twenties("kw", range(61, 100), lambda s, u: u + " ha " + s)
twenties("gv", range(31, 40), lambda s, u: u + " as " + s)
twenties("gv", range(41, 60), lambda s, u: u + " as " + s)
twenties("gv", range(61, 100), lambda s, u: s + " as " + u)
twenties(
    "gd",
    range(31, 40),
    lambda s, u: (
        u.replace(" deug", "").replace(" dheug", "") + (" deug" if "dhà" not in u else " dheug") + " ar fhichead"
    ),
)
twenties("gd", range(41, 100), lambda s, u: s + " is " + u)


# ---- Tocharian and Anatolian --------------------------------------------------------------------------
# Tocharian: Winter in Gvozdanović (ed.) 1992, pp. 98-122, read from the page images. The Brahmi it was
# written in has no Unicode encoding for its own letters, so the words are in transliteration only.
def attested(l, text, star=0):
    for part in text.split(";"):
        n, w = part.strip().split(" ", 1)
        w, *v = [x.strip() for x in w.split("|")]
        put(l, int(n), w, star, v)


attested(
    "xto",
    """1 sas|säṃ; 2 wu|we; 3 tre|tri; 4 śtwar; 5 päñ; 6 ṣäk|ṣäkk; 7 ṣpät; 8 okät; 9 ñu; 10 śäk|śäkk;
    11 śäk-ṣapi; 12 śäk-wepi; 13 śäk-täryāpi; 15 śäk-päñpi; 16 śäk-ṣäkpi; 18 śäk-okätpi|śäkk-okätpi; 20 wiki|wīki|viki;
    21 wiki ṣapi|wiki śkaṃ ṣapi; 25 wiki päñpi; 28 wiki okätpi|viki okätpi; 29 wiki ñupi; 30 taryāk; 32 taryāk wepi;
    35 taryāk-päñpi; 36 taryāk ṣäkpi; 40 śtwarāk; 50 pñāk; 60 säksäk; 64 säksäk śtwarpi; 70 ṣäptuk; 77 ṣäptuk ṣpätpi;
    80 oktuk; 88 oktuk okätpi; 90 nmuk; 95 nmuk pänpi; 100 känt""",
)
attested("xto", "14 śäk-śtwarpi; 17 śäk-ṣpätpi; 19 śäk-ñupi", 1)
PI = "ṣapi wepi täryāpi śtwarpi päñpi ṣäkpi ṣpätpi okätpi ñupi".split()
attested(
    "txb",
    """1 ṣe|sana; 2 wi; 3 trai|tarya; 4 śtwer|śwer|śtwāra|śwāra; 5 piś|pīś; 6 ṣkas|ṣkass|ṣkäs|ṣkäss; 7 ṣukt|ṣuk; 8 okt|ok; 9 ñu;
    10 śak|śäk; 11 śak-ṣe; 12 śak-wi; 13 śak-trai|śak-tarya; 14 śak-śtwer|śak-śwer|śäk-śtwer|śak-śtwāra;
    15 śak-piś|śäk-piś; 16 śak-ṣkäs|śa-skas; 17 śak-ṣuk|śäk-ṣukt-o; 18 śak-okt|śak-ok|śäk-okt; 19 śak-ñu;
    20 ikäṃ|īkäṃ|ikaṃ; 21 ikäṃ ṣe; 22 ikäṃ wi; 23 ikäṃ trai; 24 ikäṃ śwer; 25 ikäṃ piś; 26 ikäṃ ṣkas; 27 ikäṃ ṣuk;
    28 ikäṃ okt; 29 ikäṃ ñu; 30 täryāka; 32 täryāka wī; 37 täryāka ṣukt; 40 śtwārka|śtvārka; 50 piśāka|pśāka;
    60 ṣkaska|ṣkäska; 64 ṣkaska śtwāra; 66 ṣkaska ṣkas; 70 ṣuktaṅka; 80 oktaṅka|oktaṃka|oktamka; 81 oktaṅka ṣe;
    90 ñuṅka|ñumka; 96 ñumka ṣkass-o; 100 kante|känte""",
)
for n in range(21, 100):
    if n % 10:
        for l, end in ("xto", PI[n % 10 - 1]), ("txb", L["txb"][n % 10][2]):
            if n not in L[l]:
                put(l, n, L[l][n // 10 * 10][2] + " " + end, 1)

# Anatolian: Eichner in the same volume, pp. 29-96, and Kloekhorst 2008. (language, number, signs, reading,
# star if the word behind a figure is a reconstruction, variants)
for l, n, w, r, star, v in (
    ("hit", 1, "𒁹𒅖", "šīš", 1, [["𒅆𒄿𒂊𒂖", "šiyēl"]]),
    ("hit", 3, "𒐈𒂊𒌍", "teriyēš", 1, [["𒋼𒊑𒅀𒀸", "teriyaš"]]),
    ("hit", 4, "𒈪𒂊𒉿𒀸", "miewaš", 0, [["𒈪𒂊𒅀𒉿𒀸", "mieyawaš"]]),
    ("hit", 7, "𒅆𒅁𒋫𒈪𒅀", "šiptamiya", 1, []),
    ("xlu", 4, "𒈠𒀀𒌋𒉿𒀀𒋾", "māuwāti", 0, []),
    ("xlu", 9, "𒐎𒌦𒍝", "nunza", 1, []),
    ("hlu", 2, "𔖳𔑢𔗬𔖩", "tuwinzi", 0, []),
    ("hlu", 3, "𔖸𔖪", "tarinza", 1, []),
    ("hlu", 4, "𔖻𔗬𔖩", "mawinzi", 1, []),
    ("hlu", 9, "𔖿𔖪", "nunza", 1, []),
    ("xlc", 2, "𐊋𐊂𐊆", "kbi", 0, []),
    ("xlc", 12, "𐊗𐊒𐊖𐊑𐊗𐊆", "tusñti", 0, []),
):
    L.setdefault(l, {})[n] = [l, n, w, N(r), "", star, [[a, b, b] for a, b in v]]


# ---- languages ---------------------------------------------------------------------------------------
W, C = (
    "https://en.wiktionary.org/wiki/Module:number_list/data/",
    "https://github.com/unicode-org/cldr/blob/main/common/rbnf/",
)
H = "https://lingweb.eva.mpg.de/channumerals/"


def lang(id, name, auto, script, ord, src, url="", note="", dir="ltr"):
    if src == "CLDR":
        url = C + (url or id) + ".xml"
    elif src.startswith("Wiktionary") and not url:
        url = W + id
    elif url and not url.startswith("http"):
        url = H + url + ".htm"
    return dict(
        id=id, name=name, auto=auto, tag=f"{id}-{script}", dir=dir, zero=48, src=src, url=url, ord=ord, note=note
    )


X31 = "The source stops at 30 and then gives the tens; the compounds above 30 are starred, built on its 21–29."
GAP = (
    "The source stops at 30 and then gives the tens. How the vowels meet above that isn’t predictable, so I left gaps."
)
TENS = "The source gives no compounds above 20, so they are left blank."
FAMILIES = {
    "germanic": [
        lang(
            "got",
            "Gothic",
            "𐌲𐌿𐍄𐌹𐍃𐌺",
            "Goth",
            "ot",
            "Wiktionary",
            note="Only 84 and 99 are given as compounds; the starred ones follow them, with jah “and”. The source has no word for 13 or 16–19.",
        ),
        lang(
            "non",
            "Old Norse",
            "norrœnt mál",
            "Latn",
            "ot",
            "Wiktionary",
            note="Starred compounds follow the source’s 21, tuttugu ok einn.",
        ),
        lang(
            "ang", "Old English", "Ænglisc", "Latn", "oo", "Wiktionary", note=TENS + " 70, 80 and 90 begin with hund-."
        ),
        lang("enm", "Middle English", "", "Latn", "oo", "Wiktionary", note=TENS),
        lang("en", "English", "English", "Latn", "ot", "CLDR"),
        lang(
            "sco",
            "Scots",
            "Scots",
            "Latn",
            "ot",
            "Chan (Bergs 2002)",
            "Scots",
            "Northern Scots; Wiktionary’s spellings are variants. " + X31,
        ),
        lang(
            "fy",
            "West Frisian",
            "Frysk",
            "Latn",
            "oo",
            "Wiktionary",
            note="Starred compounds follow the source’s 21, ienentweintich.",
        ),
        lang("frr", "North Frisian", "Nordfriisk", "Latn", "oo", "Wiktionary"),
        lang("nl", "Dutch", "Nederlands", "Latn", "oo", "CLDR"),
        lang("af", "Afrikaans", "Afrikaans", "Latn", "oo", "CLDR"),
        lang("nds", "Low German", "Plattdüütsch", "Latn", "oo", "Chan (Hahn 2002)", "Saxon-Low", X31),
        lang("de", "German", "Deutsch", "Latn", "oo", "CLDR"),
        lang("lb", "Luxembourgish", "Lëtzebuergesch", "Latn", "oo", "CLDR"),
        lang(
            "gsw",
            "Swiss German",
            "Schwyzerdütsch",
            "Latn",
            "oo",
            "Chan (Zúñiga 1993)",
            "German-Swiss",
            "Spelled as in the source, whose -zwängzg, -zwangzg and zwänzg don’t agree with each other, so I built nothing above 30.",
        ),
        lang(
            "yi",
            "Yiddish",
            "ייִדיש",
            "Hebr",
            "oo",
            "Wiktionary; Chan (Hahn 2002)",
            "Yiddish-Eastern",
            "Spelling from Wiktionary. The compounds are starred: Chan’s list has them in Latin letters only (eyn-un-tsvontsik), so the Yiddish spelling is mine. Latin in YIVO style.",
            "rtl",
        ),
        lang(
            "da",
            "Danish",
            "dansk",
            "Latn",
            "oo",
            "CLDR",
            note="50–90 count in twenties: halvtreds is short for “half-third times twenty”, 2½ × 20.",
        ),
        lang("sv", "Swedish", "svenska", "Latn", "ot", "CLDR"),
        lang("nb", "Norwegian (Bokmål)", "bokmål", "Latn", "ot", "CLDR", "no"),
        lang("nn", "Norwegian (Nynorsk)", "nynorsk", "Latn", "ot", "CLDR"),
        lang("fo", "Faroese", "føroyskt", "Latn", "ot", "CLDR"),
        lang("is", "Icelandic", "íslenska", "Latn", "ot", "CLDR"),
    ],
    "italic": [
        lang(
            "la",
            "Latin",
            "Latina",
            "Latn",
            "ot",
            "Wiktionary",
            note="18, 19, 28, 29 and so on are “two from” and “one from” the next ten.",
        ),
        lang(
            "src", "Sardinian (Logudorese)", "sardu", "Latn", "ot", "Chan (Mensching 2002)", "Sardinian-Logudorese", GAP
        ),
        lang("scn", "Sicilian", "sicilianu", "Latn", "ot", "Chan (Sgarioto 2002)", "Sicilian", "Catania. " + GAP),
        lang("it", "Italian", "italiano", "Latn", "ot", "CLDR"),
        lang("vec", "Venetian", "vèneto", "Latn", "ot", "Chan (Benincà 2002)", "Venetian", "Padua. " + X31),
        lang("fur", "Friulian", "furlan", "Latn", "ot", "Chan (Benincà 2002)", "Friulian", GAP),
        lang("lld", "Ladin", "ladin", "Latn", "ot", "Chan (Valentin 2002)", "Ladin", "Val Badia. " + GAP),
        lang(
            "rm",
            "Romansh",
            "rumantsch",
            "Latn",
            "ot",
            "Chan (Liver & Riatsch 2002)",
            "Rumantsch",
            "Lower Engadine. Stress dots are left off. " + GAP,
        ),
        lang(
            "fr",
            "French",
            "français",
            "Latn",
            "ot",
            "CLDR",
            note="70–99 count on sixty and on four twenties. Belgian and Swiss French have septante and nonante.",
        ),
        lang("wa", "Walloon", "walon", "Latn", "ot", "Chan (Francard 2002)", "Walloon", "Bastogne. " + GAP),
        lang(
            "oc",
            "Occitan (Languedocien)",
            "occitan",
            "Latn",
            "ot",
            "Chan (Comis 2002)",
            "Occitan",
            "60 and 70 are printed with final -o. " + X31,
        ),
        lang(
            "prv",
            "Provençal",
            "prouvençau",
            "Latn",
            "ot",
            "Chan (Blanchet 2002)",
            "Arpitan",
            "Maritime Provençal. " + GAP,
        ),
        lang("ca", "Catalan", "català", "Latn", "ot", "CLDR"),
        lang("an", "Aragonese", "aragonés", "Latn", "ot", "Chan (Nagore 2002)", "Aragonese", GAP),
        lang("es", "Spanish", "español", "Latn", "ot", "CLDR"),
        lang(
            "lad",
            "Ladino",
            "djudeo-espanyol",
            "Latn",
            "ot",
            "Chan (Quintana 2019)",
            "Ladino",
            "In the Latin spelling the source uses, not Hebrew script. " + GAP,
        ),
        lang("ast", "Asturian", "asturianu", "Latn", "ot", "Chan (García Arias 1999)", "Asturian", GAP),
        lang("gl", "Galician", "galego", "Latn", "ot", "Chan (Regueira 1999)", "Galician", X31),
        lang(
            "pt",
            "Portuguese",
            "português",
            "Latn",
            "ot",
            "CLDR",
            note="Brazilian spelling: European Portuguese has dezasseis, dezassete and dezanove.",
        ),
        lang("ro", "Romanian", "română", "Latn", "ot", "CLDR"),
        lang(
            "rup",
            "Aromanian",
            "armãneashti",
            "Latn",
            "oo",
            "Chan (Avram & Saramandu 1999)",
            "Aromanian",
            "21–29 are built like the teens, “one on twenty”. The source stops at 30 and then gives the tens; 31–99 are left blank because they may not follow either pattern.",
        ),
    ],
    "slavic": [
        lang(
            "cu",
            "Old Church Slavonic",
            "словѣньскъ",
            "Cyrs",
            "ot",
            "Wiktionary",
            note="Starred compounds follow the source’s own 28, 36, 38, 46 and 84. The teens are “one on ten”.",
        ),
        lang("ru", "Russian", "русский", "Cyrl", "ot", "CLDR"),
        lang("be", "Belarusian", "беларуская", "Cyrl", "ot", "CLDR"),
        lang("uk", "Ukrainian", "українська", "Cyrl", "ot", "CLDR"),
        lang("rue", "Rusyn", "русиньскый", "Cyrl", "ot", "Wiktionary", note="Stress marks are left off."),
        lang("pl", "Polish", "polski", "Latn", "ot", "CLDR"),
        lang("csb", "Kashubian", "kaszëbsczi", "Latn", "ot", "Chan (Jassem & Treder 2002)", "Kashubian", X31),
        lang(
            "dsb",
            "Lower Sorbian",
            "dolnoserbski",
            "Latn",
            "oo",
            "Chan (Wölke 2002)",
            "Sorbian-Lower",
            "The one obvious misprint, 80 “wosoymźaset”, is corrected. " + X31,
        ),
        lang(
            "hsb",
            "Upper Sorbian",
            "hornjoserbsce",
            "Latn",
            "oo",
            "Chan (Wölke 2002)",
            "Sorbian-Upper",
            "5, 9 and their compounds are respelled with j, the spelling Wiktionary has and the source also uses in 90. "
            + X31,
        ),
        lang(
            "cs",
            "Czech",
            "čeština",
            "Latn",
            "ot",
            "CLDR",
            note="The ones-first type, jedenadvacet, is also used, but isn’t in the source.",
        ),
        lang("sk", "Slovak", "slovenčina", "Latn", "ot", "CLDR"),
        lang(
            "sl",
            "Slovenian",
            "slovenščina",
            "Latn",
            "oo",
            "CLDR",
            note="Alone among the South Slavic languages here, it puts the ones before the tens.",
        ),
        lang("hr", "Croatian", "hrvatski", "Latn", "ot", "CLDR"),
        lang("bs", "Bosnian", "bosanski", "Latn", "ot", "CLDR"),
        lang("sr", "Serbian", "српски", "Cyrl", "ot", "CLDR", note="The Latin is Serbian’s own Latin alphabet."),
        lang("mk", "Macedonian", "македонски", "Cyrl", "ot", "CLDR"),
        lang(
            "bg",
            "Bulgarian",
            "български",
            "Cyrl",
            "ot",
            "CLDR",
            note="The main forms are the short ones, двайсет; the fuller двадесет is a variant.",
        ),
    ],
    "baltic": [
        lang(
            "lt",
            "Lithuanian",
            "lietuvių",
            "Latn",
            "ot",
            "CLDR",
            note="11–19 end in -lika, “left over”, not in a form of ten.",
        ),
        lang("lv", "Latvian", "latviešu", "Latn", "ot", "CLDR"),
        lang("ltg", "Latgalian", "latgalīšu", "Latn", "ot", "Chan (Vilcāne 2020)", "Latgalian", X31),
    ],
    "celtic": [
        lang(
            "ga",
            "Irish",
            "Gaeilge",
            "Latn",
            "ot",
            "CLDR",
            note="The counting forms, with the particle a; the bare words are variants.",
        ),
        lang(
            "gd",
            "Scottish Gaelic",
            "Gàidhlig",
            "Latn",
            "oo",
            "Chan (Gillies 2003)",
            "Gaelic-Scottish",
            "Traditional counting by twenties, with newer decimal words such as seachdad from Wiktionary as variants. The source gives 1–30 and the tens; the rest are starred, built on its 70 and 90. 31–39 are the least certain.",
        ),
        lang(
            "gv",
            "Manx",
            "Gaelg",
            "Latn",
            "oo",
            "Chan (Broderick 2003)",
            "Manx",
            "Counts by twenties. The source gives 1–30 and the tens; the rest are starred, built on its 50, 70 and 90, and on Wiktionary’s 35.",
        ),
        lang(
            "cy",
            "Welsh",
            "Cymraeg",
            "Latn",
            "tt",
            "CLDR",
            note="The modern decimal system. Wiktionary’s traditional forms, which count by twenties, are variants up to 20 and for the tens.",
        ),
        lang(
            "kw",
            "Cornish",
            "Kernewek",
            "Latn",
            "oo",
            "Wiktionary",
            note="Counts by twenties. 61–98 are starred, built on the source’s 41–59, 70, 90 and 99.",
        ),
        lang(
            "br",
            "Breton",
            "brezhoneg",
            "Latn",
            "oo",
            "Wiktionary; Chan (Denis 2002)",
            "Breton",
            "Counts by twenties, apart from 30 and 50. Starred compounds follow the sources’ 31, 70 and 90. 51–59 are blank, because neither source shows how they are joined.",
        ),
    ],
    "greek": [
        lang(
            "grc",
            "Ancient Greek (Attic)",
            "Ἑλληνική",
            "Grek",
            "oo",
            "van Emde Boas et al. 2019, p. 101; Wiktionary",
            W + "grc",
            "The grammar gives 21 as εἷς καὶ εἴκοσι, “etc.”, and the starred forms carry that on. Only the masculine is shown. Wiktionary’s forms, some of them later, are variants.",
        ),
        lang("el", "Greek", "Ελληνικά", "Grek", "tt", "CLDR"),
        lang(
            "cpg",
            "Cappadocian",
            "",
            "Latn",
            "tt",
            "Chan (Janse 2020)",
            "Greek-Cappadocian",
            "Mišótika. The source also gives Greek letters, but the site garbles them, so this is its phonetic text respelled. "
            + GAP,
        ),
        lang(
            "pnt",
            "Pontic",
            "",
            "Latn",
            "tt",
            "Chan (Hodgson 2020)",
            "Greek-Pontic",
            "Phonetic text respelled. The main forms are the ones for counting inanimate things. " + GAP,
        ),
        lang(
            "tsd",
            "Tsakonian",
            "",
            "Latn",
            "tt",
            "Chan (Kisilier 2020)",
            "Tsakonian",
            "Phonetic text respelled. The one living descendant of Doric. ñ stands for the source’s ŋ in 9, 19, 29 and 90, which I take to be a palatal. "
            + X31,
        ),
    ],
    "albanian": [
        lang(
            "sq",
            "Albanian (standard)",
            "shqip",
            "Latn",
            "ot",
            "CLDR",
            note="Based on Tosk. 20 and 40 are “one twenty” and “two twenties”.",
        ),
        lang(
            "aln",
            "Gheg",
            "gegnisht",
            "Latn",
            "ot",
            "Chan (Koperaj 2020)",
            "Albanian-Gheg",
            "Shkodra. 40 is “four tens”, unlike the standard. Missing marks in the source’s 40, 60 and 90 are restored. "
            + X31,
        ),
        lang(
            "aat",
            "Arvanitika",
            "arbërisht",
            "Latn",
            "ot",
            "Chan (Liosis 2020)",
            "Albanian-Arvanitika",
            "Greece, north-west Peloponnese. The source is in phonetic script; I respelled it in the Albanian alphabet. 40, 60 and 80 have a twenties form and a tens form. "
            + X31,
        ),
        lang(
            "aae",
            "Arbëresh",
            "arbëresh",
            "Latn",
            "ot",
            "Chan (Altimari 2020)",
            "Albanian-Arbereshe",
            "Italy. 40, 60 and 80 are two, three and four twenties. The misprint in 22 is corrected. " + X31,
        ),
    ],
    "armenian": [
        lang(
            "xcl",
            "Classical Armenian",
            "գրաբար",
            "Armn",
            "ot",
            "Wiktionary",
            note="The source gives no compounds above 20, so they are left blank.",
        ),
        lang("hy", "Eastern Armenian", "հայերեն", "Armn", "tt", "CLDR"),
        lang(
            "hyw",
            "Western Armenian",
            "արեւմտահայերէն",
            "Armn",
            "tt",
            "Chan (Hodgson 2020)",
            "Armenian-Western",
            "The source is romanised, so the Armenian spelling, in traditional orthography, is mine. The Latin follows the source and shows the Western sounds: մէկ is meg. "
            + X31,
        ),
    ],
}

WINTER = "Winter in Gvozdanović 1992, pp. 98–122"
FAMILIES |= {
    "tocharian": [
        lang(
            "xto",
            "Tocharian A",
            "",
            "Latn",
            "tt",
            WINTER,
            note="Also called Agnean or East Tocharian. The main forms of 1–3 are masculine, with the feminine beside them. Units after a ten take -pi. 14 and 24 aren’t attested, and 17, 19, 22, 23, 26 and 27 only as ordinals, so those are starred, as are compounds above 30 that the source doesn’t cite.",
        ),
        lang(
            "txb",
            "Tocharian B",
            "",
            "Latn",
            "tt",
            WINTER,
            note="Also called Kuchean or West Tocharian. The main forms of 1, 3 and 4 are masculine, with the feminine beside them. 81 is taken from 681. The -o in 17 and 96 is an extra vowel found in verse. Compounds above 30 that the source doesn’t cite are starred.",
        ),
    ],
    "anatolian": [
        lang(
            "hit",
            "Hittite",
            "",
            "Xsux",
            "ot",
            "Kloekhorst 2008, pp. 571, 750–751, 755, 872–873; Eichner in Gvozdanović 1992, pp. 76–85",
            note="1 and 3 are written as a figure plus an ending; the variants, “of one” and “of three”, are spelled out. 4 is used of the sun god’s team of four horses. 7 is known only inside šiptamiya, the name of a “seven-drink”, which is what is shown.",
        ),
        lang(
            "xlu",
            "Cuneiform Luwian",
            "",
            "Xsux",
            "ot",
            "Eichner in Gvozdanović 1992, pp. 78, 87; Kloekhorst 2008, p. 571",
            note="4 is the form “with four”. 9 is a figure plus -un-za.",
        ),
        lang(
            "hlu",
            "Hieroglyphic Luwian",
            "",
            "Hluw",
            "ot",
            "Eichner in Gvozdanović 1992, pp. 78–79, 87; Kloekhorst 2008, pp. 571, 826",
            note="All four are figures with endings. Only 2 also has its whole word spelled out. The endings are accusative or nominative plural. Whether 4 began maw- or miw- is disputed.",
        ),
        lang(
            "xlc",
            "Lycian",
            "𐊗𐊕𐊐𐊎𐊆𐊍𐊆",
            "Lyci",
            "ot",
            "Eichner in Gvozdanović 1992, pp. 90–91; Kloekhorst 2008, p. 826",
            note="kbi means “other, second”. 12 is identified from the Letoon trilingual, where Greek has “the twelve gods”. Other number words survive, such as sñta, aitãta, nuñtãta and kbisñtãta, but what they count is disputed, so they are left out.",
        ),
    ],
}

if __name__ == "__main__":
    ids = [m["id"] for f in FAMILIES.values() for m in f]
    assert len(ids) == len(set(ids)) and set(ids) == set(L), set(ids) ^ set(L)
    for fam, langs in FAMILIES.items():
        rows = [L[m["id"]][n] for m in langs for n in sorted(L[m["id"]])]
        for r in rows:
            for w in [r[2], r[3]] + [x for v in r[6] for x in v]:
                assert w and N(w) == w and "/" not in w, r
                assert not any(U.category(c) in ("Cc", "Cf", "Co") for c in w), r
            if r[0] in TR:
                assert not re.search("[\u0370-\u052f\u0530-\u05ff\U00010330-\U0001034f]", r[3]), r
        dump = lambda r: json.dumps(r, ensure_ascii=False, separators=(",", ":"))
        open(f"page/{fam}.json", "w").write("[\n" + ",\n".join(map(dump, rows)) + "\n]")
        open(f"build/out/{fam}.js", "w").write("[" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in langs) + "]")
        print("#####", fam)
        for m in langs:
            d = L[m["id"]]
            gaps = [n for n in range(101) if n not in d]
            print("##", m["id"], len(d), "gaps", gaps if len(gaps) < 25 else len(gaps))
            for n in sorted(d):
                if n < 32 or n in (37, 45, 59, 99) or n % 10 == 0:
                    r = d[n]
                    print(
                        f"{n}:{r[2]}{'=' + r[3] if r[3] != r[2] else ''}{'*' * r[5]}{('(' + ', '.join(v[0] for v in r[6]) + ')') if r[6] else ''}",
                        end=" ",
                    )
            print()
