"""Dravidian -> page/dravidian.json"""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
CONS = dict(
    zip(
        range(0x15, 0x3A), "k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n ṉ p ph b bh m y r ṟ l ḷ ḻ v ś ṣ s h".split()
    )
)
VOW = {
    5: "a",
    6: "ā",
    7: "i",
    8: "ī",
    9: "u",
    10: "ū",
    0xB: "r̥",
    0xE: "e",
    0xF: "ē",
    0x10: "ai",
    0x12: "o",
    0x13: "ō",
    0x14: "au",
}
SIGN = {
    0x3E: "ā",
    0x3F: "i",
    0x40: "ī",
    0x41: "u",
    0x42: "ū",
    0x46: "e",
    0x47: "ē",
    0x48: "ai",
    0x4A: "o",
    0x4B: "ō",
    0x4C: "au",
}
CH = {"ൺ": "ṇ", "ൻ": "n", "ർ": "r", "ൽ": "l", "ൾ": "ḷ"}
NAS = {"k": "ṅ", "g": "ṅ", "c": "ñ", "j": "ñ", "ṭ": "ṇ", "ḍ": "ṇ", "t": "n", "d": "n", "p": "m", "b": "m"}


def tr(w, ml=False):
    out = []
    w = N(w)
    for i, ch in enumerate(w):
        if ch in " -":
            out.append(ch)
            continue
        if ch in "\u200c\u200d":
            continue
        if ch in CH:
            out.append(CH[ch])
            continue
        b = (ord(ch) - 0xB80) & 0x7F
        end = i + 1 == len(w) or w[i + 1] == " "
        if b in CONS:
            out += [CONS[b], "a"]
        elif b in VOW:
            out.append(VOW[b])
        elif b in SIGN:
            assert out[-1] == "a", w
            out[-1] = SIGN[b]
        elif b == 0x4D:
            assert out[-1] in ("a", "u"), w
            if ml and end:
                out[-1] = "ŭ"
            else:
                out.pop()
        elif b == 2:
            out.append("M")
        else:
            raise ValueError((w, hex(ord(ch))))
    for i, x in enumerate(out):
        if x == "M":
            n = out[i + 1] if i + 1 < len(out) else ""
            out[i] = NAS.get(n[:1], "m")
    return N("".join(out))


def ipa(s):  # source IPA -> ISO-like Latin
    s = (
        U.normalize("NFD", s.strip())
        .replace("d\u0361ʒ", "j")
        .replace("t\u0361ʃ", "c")
        .replace("dʒ", "j")
        .replace("d\u0361z", "dz")
    )
    for a, b in {
        "ʃ": "ś",
        "ʒ": "ž",
        "j": "j",
        "ɖ": "ḍ",
        "ʈ": "ṭ",
        "ɳ": "ṇ",
        "ɲ": "ñ",
        "ɭ": "ḷ",
        "ŋ": "ṅ",
        "ɽ": "ṛ",
        "ː": "\u0304",
        "ɡ": "g",
        "ˀ": "ʔ",
        "d\u0320": "ḏ",
        "r\u0320": "ṟ",
    }.items():
        s = s.replace(a, b)
    return N(re.sub("(\u0303)(\u0304)", r"\2\1", U.normalize("NFD", N(s)))) if False else N(s)


def script(x, base, fold=False):  # Latin -> Kannada/Telugu/Devanagari, checked by converting back
    x = N(x).replace("ë̄", "ē").replace("ë", "e")
    inv = {v: k for k, v in CONS.items()}
    iv = {v: k for k, v in VOW.items()}
    sg = {v: k for k, v in SIGN.items()}
    toks = re.findall(r"[kgcjṭḍtdpb]h|ai|[āēīōū]|[aeiou]|.\u0303|.", x)
    out = ""
    pc = None
    c = lambda k: chr(base + k)
    for i, t in enumerate(toks):
        nx = toks[i + 1] if i + 1 < len(toks) else ""
        if t in " -":
            out += (c(0x4D) if pc and base != 0x900 else "") + t
            pc = None
            continue
        if t in "nṇñṅm" and pc is None and i and toks[i - 1] not in " -" and NAS.get(nx[:1]) in (t,):
            out += c(2)
            continue
        if t == "x":
            out += (c(0x4D) if pc else "") + "ख\u093c"
            pc = 1
            continue
        if t == "ɨ":
            out += c(0x4D)
            pc = None
            continue
        nz = False
        if t in ("ã", "ẽ", "õ"):
            nz = True
            t = {"ã": "a", "ẽ": "e", "õ": "o"}[t]
        if t in iv:
            if fold:
                t = {"e": "ē", "o": "ō"}.get(t, t)
            out += ("" if t == "a" else c(sg[t])) if pc else c(iv[t])
            pc = None
            if nz:
                out += c(1)
        else:
            out += (c(0x4D) if pc else "") + c(inv[t])
            pc = 1
    return N(out + (c(0x4D) if pc and base != 0x900 else ""))


L = {}


def put(l, n, w, r, f=0, a=()):
    L.setdefault(l, {})[n] = [l, n, w, r, "", f, [list(x) for x in a]]


cl = json.load(open("sources/cldr-dravidian.json"))
w2 = json.load(open("sources/wiktionary-dravidian.json"))
wk = json.load(open("sources/wiktionary-dravidian-full.json"))
for l in "ta te kn ml".split():
    k = wk["ta"] if l == "ta" else w2[l]
    for n in range(101):
        w = cl[l]["num"][str(n)]
        al = []
        for v in ([cl[l]["car"][str(n)]] if l in ("ta", "ml") and cl[l]["car"][str(n)] != w else []) + k.get(
            str(n), []
        ):
            v = N(v.strip())
            if v != w and v not in [x[0] for x in al]:
                al.append((v, tr(v, l == "ml")))
        put(l, n, w, tr(w, l == "ml"), 0, [(v, r, r) for v, r in al])
S = lambda s: [ipa(x) for x in s.split(";")]


def lang(l, one20, tens, hund, sep, base=None, fold=False, comp=True, units=None, t21=None):
    a = S(one20)
    T = S(tens)
    H = ipa(hund)
    assert len(a) == 20, (l, len(a))
    assert len(T) == 7, (l, len(T))
    d = {i + 1: (x, 0) for i, x in enumerate(a)}
    for i, x in enumerate(T):
        d[30 + 10 * i] = (x, 0)
    d[100] = (H, 0)
    u = S(units) if units else a[:9]
    if t21:
        for i, x in enumerate(S(t21)):
            d[21 + i] = (x, 0)
    for t in range(2, 10) if comp else []:
        for i in range(9):
            if t * 10 + i + 1 not in d:
                d[t * 10 + i + 1] = (d[t * 10][0] + sep + u[i], 1 if t > 2 else 0)
    for n, (r, f) in sorted(d.items()):
        r = N(r.replace("ɨ", "ɨ"))
        w = script(r, base, fold) if base else r
        put(l, n, w, r, f)


lang(
    "tcy",
    "oɲdʒi;raɖɖɨ;muːdʒi;naːlɨ;ayinɨ;aːdʒi;eːɭɨ;eɖma;ormba;pattɨ;pattoɲdʒi;padɨraːɖɨ;padɨmuːdʒi;padɨnaːlɨ;padɨnayinɨ;padɨnaːdʒɨ;padɨneːɭɨ;padɨneɖma;padnormba;iruva",
    "muppa;nalpa;ayva;adʒpa;elpa;eɳpa;sonpa",
    "nuːdu",
    "",
    0xC80,
    comp=False,
    t21="irvattoɲdʒi;irvatraɖɖɨ;iruvatta muːdʒi;iruvatta naːlɨ;iruvattayinɨ;iruvattaːdʒi;iruvatteːɭɨ;iruvattaeɖma;iruvattormba",
)
lang(
    "kfa",
    "oɳdɨ;daɳɖɨ;muːndɨ;naːlɨ;añjɨ;aːrɨ;ëːɭɨ;ëʈʈɨ;oymbadɨ;pattɨ;pannoɳɖɨ;panneraɳɖɨ;padimuːndɨ;padinaːlɨ;padiañjɨ;padiaːrɨ;padiëːɭɨ;padiëʈʈɨ;pattoymbadɨ;iruvadɨ",
    "muppadɨ;naːlpadɨ;aymbadɨ;aruvadɨ;eɭvadɨ;embadɨ;tombadɨ",
    "nuːrɨ",
    " ",
    0xC80,
)
lang(
    "bfq",
    "ondu;eraɖu;muːru;naːku;aydu;aːru;eːyu;eʈʈu;ombatu;hattu;hannondu;hanneraɖu;hadimuːru;hadanaːku;hadanaydu;hadinaːru;hadiniːyu;hadineɳʈu;hattombatu;ippatu",
    "muːvatu;nalavatu;ayvatu;aravatu;eyavatu;embatu;tombatu",
    "nuːru",
    " ",
    0xC80,
)
lang(
    "kff",
    "orro;reɳɖu;muːɳɖu;naːlu;aːyɖu;aːru;eːɖu;ennimidi;tommidi;padi;padakonda;panendu;padimuːɳɖu;padnaːlugu;padiheːnu;padahaːru;padiheːɖu;padennimidi;padtommidi;iravaːy",
    "muppaːy;nalabaːy;yaːbaːy;aːruvaːy;debbaːy;ennabaːy;tombaːy",
    "nuːru",
    " ",
    0xC00,
)
lang(
    "tcx",
    "wɨd̠;eːɖ;muːd̠;noːnɡ;üd͡z;oːr̠;öw;öʈ;wɨmboθ;pot;pon wɨd̠;pon eːɖ;pon muːd̠;paːnɡ;puˑj;paːr̠;pɨːɨ;puːʈ;puːnboθ;ɨffoθ",
    "muppoθ;nalpoθ;ebboθ;ar̠r̠oθ;öwwoθ;öʈwoθ;eːɳboθ",
    "nuːr̠",
    "",
    comp=False,
    t21="ɨffotwɨd̠;ɨffoteːɖ;ɨffotmuːd̠;ɨffotnoːnɡ;ɨffotüd͡z;ɨffotoːr̠;ɨffotöw;ɨffotöʈ;ɨffotunboθ",
)
L["tcx"][15][2] = L["tcx"][15][3] = "puˑy"
lang(
    "gno",
    "undi;ranɖi;munɖu;naːluŋg;səyuŋg;saruŋ;yeɖuŋ;aʈh;nəw;daha;əkra;bara;tera;cauda;pənra;sola;sətra;əʈhra;ekunis;vis",
    "tiːs;caɭlis;pənnəs;saʈh;səttər;aisi;nənbəd",
    "nuːr",
    "",
    comp=False,
)
lang(
    "kru",
    "oɳɖ;eɳɖ;muːnd;naːx;pãceː;soy;saːy;aːx;naːy;doy;doyoɳɖ;doyeɳɖ;doy-muːɳd;doy-naːx;doy-pãc;doy-soy;doy-saːy;doy-aːx;doy-naːy;eɳɖoy",
    "muːndoy;naːxdoy;pandoy;soydoy;saːydoy;aːxdoy;naːydoy",
    "oɳɖdaydoy",
    " ",
    0x900,
    True,
    units="oɳɖ;eɳɖ;muːnd;naːx;pac;soy;saːy;aːx;naːy",
)
# Brahui: Persian-type spellings written by hand; 1-9 as in Wiktionary
lang(
    "brh",
    "asiʈ;iraʈ;musiʈ;caːr;panc;śaś;ʔapt;ʔaśt;noːʔ;daʔ;yā̃zda;dwā̃zda;sē̃zda;cā̃rda;pā̃nzda;śā̃nzda;ʔavda;ʔažda;noːzda;biːst",
    "siː;cil;panjaː;śast;ʔaptaːd;ʔaśtaːd;navad",
    "sad",
    " u ",
    units="yak;do;say;caːr;panc;śaś;apt;aśt;no",
)
bt = "یک دو سه چار پنچ شش ہفت ہشت نو".split()
bn = dict(
    zip(
        range(1, 21),
        "اَسِٹ اِرَٹ مُسِٹ چار پنچ شش ہفت ہشت نو دہ یازدہ دوازدہ سیزدہ چاردہ پانزدہ شانزدہ ہفدہ ہژدہ نوزدہ بیست".split(),
    )
)
bn.update({30: "سی", 40: "چل", 50: "پنجاہ", 60: "شصت", 70: "ہفتاد", 80: "ہشتاد", 90: "نود", 100: "صد"})
for n, x in L["brh"].items():
    x[2] = N(bn[n] if n in bn else bn[n // 10 * 10] + " و " + bt[n % 10 - 1])
for n, v in {60: "musi bīst", 70: "musi bīst u da", 80: "cār bīst", 90: "cār bīst u da"}.items():
    L["brh"][n][6] = [["", v, v]]
for l, vs in {
    "kru": {20: "oṇḍ kūṛī", 40: "eṇḍ bīsoe"},
    "kff": {8: "āṭ", 9: "naw", 10: "das", 20: "kōṛek", 40: "reṇḍu kōṛek"},
    "gno": {9: "unna", 10: "pəd"},
}.items():
    for n, v in vs.items():
        L[l][n][6] = [["", v, v]]
for l in ("tcy", "kfa"):
    for n, v in w2[l].items():
        n = int(n)
        if n not in L[l]:
            put(l, n, v[0], tr(v[0]))
        else:
            L[l][n][6] = [[x, tr(x), tr(x)] for x in v if x != L[l][n][2]]
put("brh", 0, N(w2["brh"]["0"][0]), "sifar")
W = "https://en.wiktionary.org/wiki/Module:number_list/data/"
C = "https://github.com/unicode-org/cldr/blob/main/common/rbnf/"
H = "https://lingweb.eva.mpg.de/channumerals/"
B = "31–99 are starred: built on the pattern the source shows for 21–29. "
M = [
    (
        "ta",
        "Tamil",
        "தமிழ்",
        "ta-Taml",
        "ltr",
        0xBE6,
        "CLDR",
        C + "ta.xml",
        "CLDR’s counting forms. The form of “one” used before a noun, ஒரு oru, is a variant.",
    ),
    (
        "ml",
        "Malayalam",
        "മലയാളം",
        "ml-Mlym",
        "ltr",
        0xD66,
        "CLDR",
        C + "ml.xml",
        "CLDR’s counting forms, with Wiktionary’s spellings as variants. ŭ is the short final vowel written with ്.",
    ),
    ("kn", "Kannada", "ಕನ್ನಡ", "kn-Knda", "ltr", 0xCE6, "CLDR", C + "kn.xml", ""),
    (
        "te",
        "Telugu",
        "తెలుగు",
        "te-Telu",
        "ltr",
        0xC66,
        "CLDR",
        C + "te.xml",
        "CLDR writes the compounds as two words; Wiktionary’s joined spellings are variants up to 49.",
    ),
    (
        "tcy",
        "Tulu",
        "ತುಳು",
        "tcy-Knda",
        "ltr",
        0xCE6,
        "Chan (Shetty 1995)",
        H + "Tulu.htm",
        "The source is romanised, so the Kannada script is my conversion; Wiktionary’s spellings are variants. It gives no compounds above 29.",
    ),
    (
        "kfa",
        "Kodava",
        "ಕೊಡವ",
        "kfa-Knda",
        "ltr",
        0xCE6,
        "Chan (Subbiah 1994)",
        H + "Kodava.htm",
        "The Kannada script is my conversion. "
        + B
        + "The source prints “nuppadɨ” for 30; I took that as a misprint for muppadɨ, since its other list also has m.",
    ),
    (
        "bfq",
        "Badaga",
        "ಬಡಗ",
        "bfq-Knda",
        "ltr",
        0xCE6,
        "Chan (Balakrishnan 1999)",
        H + "Badaga.htm",
        "The Kannada script is my conversion. " + B,
    ),
    (
        "tcx",
        "Toda",
        "Toda",
        "tcx-Latn",
        "ltr",
        0x30,
        "Chan (Bhaskararao 2007)",
        H + "Toda.htm",
        "Toda has no established script of its own, so it is shown in Latin only. The source gives no compounds above 29.",
    ),
    (
        "kff",
        "Koya",
        "కోయ",
        "kff-Telu",
        "ltr",
        0xC66,
        "Chan (Andronov 1995)",
        H + "Koya.htm",
        "The Telugu script is my conversion. " + B + "Loans from Indo-Aryan and counts by twenties are variants.",
    ),
    (
        "gno",
        "Gondi (Northern)",
        "Gondi",
        "gno-Latn",
        "ltr",
        0x30,
        "Chan (Sharma 1990)",
        H + "Gondi-Northern.htm",
        "Latin only: the source’s vowels are too uncertain to convert to a script. 8 and most words from 10 up are Indo-Aryan loans, and 21–29 are blank in the source.",
    ),
    (
        "kru",
        "Kurukh",
        "कुँड़ुख़",
        "kru-Deva",
        "ltr",
        0x966,
        "Chan (Andronov 1995)",
        H + "Kurux.htm",
        "The Devanagari is my conversion. " + B + "Another speaker’s list there uses Indo-Aryan words throughout.",
    ),
    (
        "brh",
        "Brahui",
        "براہوئی",
        "brh-Arab",
        "rtl",
        0x6F0,
        "Chan (Andronov 1995)",
        H + "Brahui.htm",
        "Only 1–3 are Dravidian; the rest come from Balochi or Persian. Script for 0–9 is from Wiktionary, and above that is my own, on Persian models. "
        + B
        + "Counts by twenties are variants.",
    ),
]
langs = [dict(zip("id name auto tag dir zero src url note".split(), m)) for m in M]
if __name__ == "__main__":
    rows = [L[m[0]][n] for m in M for n in sorted(L[m[0]])]
    assert all(N(r[2]) == r[2] and N(r[3]) == r[3] and r[2] and r[3] for r in rows)
    open("page/dravidian.json", "w").write(
        "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]"
    )
    open("build/out/dravidian.js", "w").write("[" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in langs) + "]")
    for m in M:
        l = m[0]
        print(
            "##",
            l,
            len(L[l]),
            " ".join(f"{n}:{L[l][n][2]}={L[l][n][3]}" for n in sorted(L[l]) if n < 32 or n % 10 == 0 or n == 99),
        )
    # round trip for converted scripts
    for l in ("tcy", "kfa", "bfq", "kff"):
        for n, r in L[l].items():
            a = r[3].replace("ɨ", "").replace("ë", "e").replace("ē", "ē")
            b = tr(r[2])
            if N(U.normalize("NFD", a)) != b:
                print("RT", l, n, a, b)
