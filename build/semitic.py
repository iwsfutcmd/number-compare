"""The Semitic languages -> page/semitic.json, build/out/semitic.js

Hebrew and Maltese are CLDR's. The other words are from Wiktionary, Chan's lists (sources/chan-semitic.json, as
printed) and the grammars named in LANGS, whose tables were read from the page images and typed in here.

Gender: 3-10 usually have two forms, and the one ending in -t or -a goes with masculine nouns. The main
form here is the one the language counts with or its source lists first; the other is a variant."""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
CLDR = json.load(open("sources/cldr-semitic.json"))
WIKT = json.load(open("sources/wiktionary-semitic.json"))
CHAN = json.load(open("sources/chan-semitic.json"))
L = {}
TENS = range(20, 100, 10)


def put(l, n, w, read="", star=0, variants=()):
    """variants: [(native, Latin)]"""
    w, read = N(w), N(read or w)
    v = []
    for a, b in variants:
        a, b = N(a), N(b or a)
        if a and (a, b) != (w, read) and [a, b, b] not in v:
            v.append([a, b, b])
    L.setdefault(l, {})[n] = [l, n, w, read, "", star, v]


def rule(l, numbers, f):
    """Starred compounds: f(tens row, ones row) -> (native, Latin). Existing words are kept."""
    for n in numbers:
        if n % 10 and n not in L[l]:
            w = f(L[l][n - n % 10], L[l][n % 10])
            put(l, n, *(w if isinstance(w, tuple) else (w, "")), star=1)


def attested(l, text, star=0, script=None):
    """ "n word|variant; ..." in transliteration, turned into the language's own script if there is one"""
    s = script or (lambda x: x)
    for part in text.split(";"):
        n, w = part.strip().split(" ", 1)
        w, *v = [x.strip() for x in w.split("|")]
        put(l, int(n), s(w), w, star, [(s(x), x) for x in v])


# ---- Chan's lists --------------------------------------------------------------------------------------
GENDER = r"\s*\(\s*(?:masc|fem|m\.|f\.|c\.|q\.|qua|counting|masculine|feminine)[^)]*\)|\s+\((?:m|f)\)"


def tidy(w):
    w = re.split(r"\s*[<*]|\s*\(<", w)[0]
    w = re.sub(GENDER, "", w).replace("(f.", "/").replace("(m.)", "")
    w = (
        w.replace("’", "ʼ")
        .replace("ǝ", "ə")
        .replace("\u02c0", "ʔ")
        .replace("d̩", "ḍ")
        .replace("t̩", "ṭ")
        .replace("r̩", "ṛ")
    )
    w = re.sub("['ˈˌ]", "", w).replace("\u02d1", "ː")
    return re.sub(r"(?<=\w):", "ː", w)


def chan(l, upto=100, sep=r"/|~|,| or |;", fix=None, skip=()):
    """Every form of 1-100 as printed, without stress marks and gender labels -> {n: [forms]}"""
    out = {}
    for n, w in CHAN[l].items():
        n = int(n)
        if n <= upto and n not in skip:
            w = tidy(fix(n, w) if fix else w)
            out[n] = [N(x.strip(" ()")) if x.count("(") != x.count(")") else N(x.strip()) for x in re.split(sep, w)]
            out[n] = [x for x in out[n] if x]
    return out


def plain(l, extend=None, **k):
    """A language with no script of its own in the source. extend(tens, unit) gives the compounds the source lacks;
    by default the word for 20 inside 21-29 is swapped for the other tens."""
    d = chan(l, **k)
    for n, v in d.items():
        put(l, n, v[0], "", 0, [(x, x) for x in v[1:]])
    if extend != "no":
        for n in range(31, 100):
            t, u = n - n % 10, n % 10
            if u:
                w = extend(d[t][0], d[u][0]) if extend else swap(d[20 + u][0], d[20][0], d[t][0])
                put(l, n, w, "", 1)


def swap(w, score, ten):
    a, b = w.replace("ʔiʃ", "iʃ"), score.replace("ʔiʃ", "iʃ")
    assert a.count(b) == 1, (w, score, ten)
    return a.replace(b, ten)


plain("cld", fix=lambda n, w: w.split(" <")[0].replace(" (f.", "/").replace(")", ""))
plain("lsd", fix=lambda n, w: w.split(",")[0])
plain("huy", fix=lambda n, w: "ʔəsri-w ʔəʃta" if n == 26 else w)
plain("mid", extend="no", fix=lambda n, w: w.replace(".", "").replace("ɔʊs", "ɔ ʊs").replace(" us", " ʊs"))
plain("amw")
for l in ("shu", "apd"):
    plain(l, extend=lambda t, u, w={"shu": " wa ", "apd": " w "}[l]: u + w + re.sub("^ʔ", "", t))
plain("ayn", extend=lambda t, u: u + " wa-" + t)
plain("mey")
plain("acx", fix=lambda n, w: re.sub(r"\((?:ɑ?r)\)", "", w), extend=lambda t, u: u + " wɑ-" + t)
plain("tig")
plain("dlk", upto=20, extend="no")
plain("agj", extend=lambda t, u: t + "nna " + u)
plain("har", fix=lambda n, w: w.replace("n(a)", "n"))
plain("stv")
plain("wle", extend=lambda t, u: t + " " + u)
plain("zwa", extend=lambda t, u: t + "aːwaː" + u)
kistane = lambda n, w: re.sub(r"^(.*?) ?\[ ?([^\]\[]+)\]?.*$", r"\2/\1", w.split(" / ")[0]) if "[" in w else w
plain("gru", fix=kistane, extend=lambda t, u: t + " " + u)
plain("sgw", fix=lambda n, w: "kʷʉja(m)at" if n == 21 else w)
plain("ior")
plain("mvz")

# Modern South Arabian: some lists fill the numbers after ten with Yemeni Arabic, which is left out
plain("gdq", fix=lambda n, w: w.replace("ʔɑɬ. ", "ʔɑɬɑriːt ").replace("ʔɑːʃr. ", "ʔɑːʃrɑjn "))


def soqotri(n, w):
    if n > 10 and "/" in w:
        a, b = w.split("/")
        return a + "/" + a[: a.index(" w ") + 3] + b.strip()
    return w


plain("sqt", fix=soqotri)
plain("shv", upto=30, skip=range(20, 30), extend="no", fix=lambda n, w: w.split("/")[1] if n == 30 else w)
plain("hss", upto=10, extend="no")
plain("bhm", upto=10, extend="no", fix=lambda n, w: w.replace("~", "/"))
plain("hoh", upto=19, extend="no", fix=lambda n, w: w.split("/")[0] if n == 12 else w)

# ---- Arabic --------------------------------------------------------------------------------------------
AR = dict(zip("ابتثجحخدذرزسشصضطظعغفقكلمنهويةى", "ʾ b t ṯ j ḥ ḵ d ḏ r z s š ṣ ḍ ṭ ẓ ʿ ḡ f q k l m n h w y a ā".split()))
AR |= {"أ": "ʾ", "إ": "ʾ", "ئ": "ʾ", "ؤ": "ʾ", "ء": "ʾ", "\u064e": "a", "\u0650": "i", "\u064f": "u", "\u0652": ""}


def arabic(w):
    """Vocalised Arabic, as said before a pause"""
    r = ""
    w = re.sub("([\u064e\u0650\u064f])\u0651", "\u0651\\1", w).replace("مِائ", "مِئ")  # the alef of 100 is silent
    for word in w.split(" "):
        x = ""
        for i, c in enumerate(word):
            prev, nxt = word[i - 1] if i else "", word[i + 1] if i + 1 < len(word) else ""
            if c == "\u0651":
                x += x[-1]
            elif c == "ا" and i and prev == "\u064e":
                x = x[:-1] + "ā"
            elif c == "ا" and not i:
                x += ""  # a carrier: the vowel sign follows
            elif c == "و" and prev == "\u064f" and nxt not in ("\u064e", "\u0650", "\u064f"):
                x = x[:-1] + "ū"
            elif c == "ة":
                x += "t" if nxt else ""
            else:
                x += AR[c]
        r += (re.sub("^wa", "wa-", x) if word.startswith("وَ") and r else x) + " "
    return N(r.strip())


ar = {int(n): v[0][0] for n, v in WIKT["ar"].items()}
for t, w in zip(TENS, "عِشْرُون ثَلَاثُون أَرْبَعُون خَمْسُون سِتُّون سَبْعُون ثَمَانُون تِسْعُون".split()):
    ar[t] = w
    ar |= {t + u: ar[u] + " وَ" + w for u in range(1, 10)}
for n, w in ar.items():
    v = [x[0] for x in WIKT["ar"].get(str(n), [])[1:]]
    if n > 20 and n % 10 == 1:
        v = ["أَحَد وَ" + ar[n - 1]]
    put("ar", n, w, arabic(w), 0, [(x, arabic(x)) for x in v])

# Egyptian and Levantine: Wiktionary's spelling beside Chan's pronunciation
arz = chan(
    "arz",
    fix=lambda n, w: (
        "itneen" if n == 2 else w.replace("ɦ", "ħ").replace("r̩", "ṛ").replace("t̩", "ṭ").replace("ṭ\u0329", "ṭ")
    ),
)
apc = chan(
    "apc", fix=lambda n, w: re.sub("ar$", "", re.sub(" -ar.*", "", w)) if 10 < n < 20 else "sabaʕiːn" if n == 70 else w
)
spell = {l: {int(n): v for n, v in WIKT[k].items()} for l, k in (("arz", "arz"), ("apc", "ajp"), ("ary", "ary"))}
for l in ("arz", "apc"):
    for t, w in zip(TENS, "عشرين تلاتين أربعين خمسين ستين سبعين تمانين تسعين".split()):
        spell[l][t] = [[w, "", ""]]
        spell[l] |= {t + u: [[spell[l][u][0][0] + " و" + w, "", ""]] for u in range(1, 10)}
for l, d, join in ("arz", arz, "wi"), ("apc", apc, "w "):
    put(l, 0, "صفر", {"arz": "ṣifr", "apc": "ṣifr"}[l], 1)
    for n in range(1, 101):
        t, u = n - n % 10, n % 10
        w = spell[l][n][0][0]
        if n in d:
            put(l, n, w, d[n][0])
        else:
            unit = d[20 + u][0].split(" w")[0]
            j = "w" if l == "arz" and d[t][0][0] in "aeiou" else join
            put(l, n, w, unit + " " + j + d[t][0], 1)
for n, v in spell["ary"].items():
    known = [x for x in v if x[1]]
    put("ary", n, *known[0][:2], 0, [x[:2] for x in known[1:]])
# after a ten, 9 is tisʕa rather than tisʕūd; jūj is the 2 of counting and tnīn the 2 of compounds
unit = lambda u: ("تسعة", "tisʕa") if u[1] == 9 else (u[2], u[3])
rule("ary", range(21, 100), lambda t, u: (unit(u)[0] + " و" + t[2], unit(u)[1] + " w " + t[3]))
put("ary", 2, "جوج", "jūj", 0, [("تنين", "tnīn")])
MT = CLDR["mt"]
for n, w in enumerate(MT["numbering"]):
    v = [
        MT[k][n].replace("\u02bc", "\u2019").replace("'", "\u2019")
        for k in ("cardinal-masculine", "cardinal-feminine", "cardinal-masculine-connective")
    ]
    put("mt", n, w, "", 0, [(x, x) for x in v] if n < 20 or n == 100 else [])

# ---- Hebrew, Aramaic, Syriac, Mandaic -------------------------------------------------------------------
he = {
    int(n): {x[2] or "f": re.sub("^sh'", "sh", x[1]) for x in v} | ({"f": v[0][1]} if v[0][2] == "mf" else {})
    for n, v in WIKT["he"].items()
}
HE = CLDR["he"]
for n in range(101):
    t, u = n - n % 10, n % 10
    r = {}
    for g in "mf":
        if n in he:
            r[g] = he[n].get(g) or he[n]["f"]
        else:
            x = he[u][g]
            r[g] = he[t]["f"] + (" u-" if x.startswith(("shn", "sht", "shm", "shl")) else " ve-") + x
    m = HE["cardinal-masculine-standalone"][n]
    put("he", n, HE["cardinal-feminine-standalone"][n], r["f"], 0, [(m, r["m"])] if r["m"] != r["f"] else [])

for n, v in WIKT["arc"].items():
    put("arc", int(n), *v[0][:2], 0, [x[:2] for x in v[1:]])
L["arc"][40][3] = "ʾarbəʿīn"
L["arc"][14][3] = "ʾarbaʿəsar"
L["arc"][14][6][1][1:] = ["ʾarbaʿesrē"] * 2  # the source repeats the romanisation of 13


def targumic(t, u):
    """The pattern of Daniel 6:1, \"sixty and two\": u- before a consonant with shewa, which loses its dagesh"""
    if u[2][1] == "\u05b0" or u[2][1:3] in ("\u05b0\u05bc", "\u05bc\u05b0"):
        return t[2] + " ו\u05bc" + u[2].replace("\u05bc", "", 1), t[3] + " u-" + re.sub("^t", "ṯ", u[3])
    return t[2] + " ו\u05b0" + u[2], t[3] + " wə-" + u[3]


rule("arc", range(21, 100), targumic)

SYR = dict(zip("ʾbghdwzḥṭyklmnsʿpṣqršt", "ܐܒܓܗܕܘܙܚܛܝܟܠܡܢܣܥܦܨܩܪܫܬ"))
# number: masculine forms / feminine forms, each consonants=reading
MUR = """1 ḥd=ḥaḏ/ḥdʾ=ḥḏā; 2 tryn=trēn/trtyn=tartēn; 3 tltʾ=tlāṯā/tlt=tlāṯ; 4 ʾrbʿʾ=ʾarbʿā/ʾrbʿ=ʾarbaʿ; 5 ḥmšʾ=ḥamšā/ḥmš=ḥameš;
6 ʾštʾ=ʾeštā,štʾ=štā/št=šeṯ; 7 šbʿʾ=šavʿā/šbʿ=švaʿ; 8 tmnyʾ=tmānyā/tmnʾ=tmānē; 9 tšʿʾ=tešʿā/tšʿ=tšaʿ; 10 ʿsrʾ=ʿesrā/ʿsr=ʿsar;
11 ḥdʿsr=ḥḏaʿsar/ḥdʿsrʾ=ḥḏaʿsrē,ḥdʿsrʾ=ḥḏaʿesrē; 12 trʿsr=treʿsar/trtʿsrʾ=tartaʿsrē,trtʿsrʾ=tartaʿesrē;
13 tltʿsr=tlāṯaʿsar/tltʿsrʾ=tlāṯaʿsrē,tltʿsrʾ=tlāṯaʿesrē; 14 ʾrbtʿsr=ʾarbṯaʿsar,ʾrbʿsr=ʾarbaʿsar,ʾrbtʿsr=ʾarebṯaʿsar/ʾrbʿsrʾ=ʾarbaʿsrē,ʾrbʿsrʾ=ʾarbaʿesrē;
15 ḥmšʿsr=ḥamšaʿsar,ḥmštʿsr=ḥameštaʿsar/ḥmšʿsrʾ=ḥamšaʿsrē,ḥmšʿsrʾ=ḥamšaʿesrē; 16 šttʿsr=šettaʿsar,šttʿsr=štaʿsar,šttʿsr=šṯaʿsar/šttʿsrʾ=šettaʿsrē,šttʿsrʾ=šettaʿesrē,štʿsrʾ=šṯaʿsrē;
17 šbʿtʿsr=švaʿtaʿsar,šbtʿsr=švāttaʿsar,šbʿsr=švaʿsar/šbʿsrʾ=švaʿsrē,šbʿsrʾ=švaʿesrē; 18 tmntʿsr=tmāntaʿsar,tmnʿsr=tmānaʿsar/tmnʿsrʾ=tmānaʿsrē,tmnʿsrʾ=tmānaʿesrē;
19 tštʿsr=tšātaʿsar,tšʿtʿsr=tšaʿtaʿsar,tšʿsr=tšaʿsar/tšʿsrʾ=tšaʿsrē,tšʿsrʾ=tšaʿesrē; 20 ʿsryn=ʿesrin; 30 tltyn=tlāṯin; 40 ʾrbʿyn=ʾarbʿin; 50 ḥmšyn=ḥamšin;
60 štyn=štin,ʾštyn=ʾeštin; 70 šbʿyn=šavʿin; 80 tmnyn=tmānin,tmnʾyn=tmānin; 90 tšʿyn=tešʿin; 100 mʾʾ=mā"""
for part in MUR.split(";"):
    n, w = part.strip().split(" ", 1)
    forms = [("".join(SYR[c] for c in a), b) for a, b in (x.split("=") for x in re.split("[/,]", w))]
    put("syc", int(n), *forms[0], 0, forms[1:])
rule(
    "syc",
    range(21, 100),
    lambda t, u: (t[2] + " ܘ" + u[2], t[3] + " w" + ("a" if u[3][:2] in ("tr", "tl", "tm") else "") + u[3]),
)

for n, v in WIKT["myz"].items():
    put("myz", int(n), *v[0][:2], 0, [x[:2] for x in v[1:]])

# Turoyo: Wiktionary's Syriac spelling beside Talay's pronunciation
tru = chan("tru")
TRU = {int(n): v[0][0] for n, v in WIKT["tru"].items()}
for n in range(1, 101):
    t, u = n - n % 10, n % 10
    w = TRU[n] if n in TRU else TRU[u] + " ܘ" + TRU[t]
    r = tru.get(n) or [tru[u][0] + " w " + tru[t][0]]
    put("tru", n, w, r[0], int(n > 30 and u > 0), [])

ASS = SYR | {}
ASS = {v: k for k, v in ASS.items()} | {"\u0732": "a", "\u0735": "ā", "\u0738": "i", "\u0739": "ē", "ܕ": "d", "ܗ": "h"}


def assyrian(w):
    out = []
    for word in w.split(" "):
        x = re.sub(".\u0747", "", word)  # a line above: not said
        x = x.replace("ܝ\u073c", "ī").replace("ܹܝ", "ē")
        x = re.sub("ܵܐ$", "ā", x)
        x = re.sub("^(ܘ?)ܐ", r"\1", x)
        x = "".join(ASS.get(c, c) for c in x)
        for a, b in (("b\u0742", "ḇ"), ("d\u0742", "ḏ"), ("t\u0742", "ṯ")):
            x = x.replace(a, b)
        out.append(re.sub("^w(?=[^aāiīē])", "w-", x))
    return N(" ".join(out))


aii = {int(n): v[0][0] for n, v in WIKT["aii"].items()}
for t, w in zip(TENS, "ܥܸܣܪܝܼܢ ܬܠܵܬ݂ܝܼܢ ܐܲܪܒܥܝܼܢ ܚܲܡܫܝܼܢ ܐܸܫܬܝܼܢ ܫܲܒ݂ܥܝܼܢ ܬܵܡܢܝܼܢ ܬܸܫܥܝܼܢ".split()):
    aii[t] = w
    aii |= {t + u: w + " ܘ" + aii[u] for u in range(1, 10)}
for n, w in aii.items():
    put("aii", n, w, assyrian(w))

# ---- Akkadian, Ugaritic, Phoenician, Sabaic ------------------------------------------------------------
attested(
    "akk",
    """1 ištēn|ištiat|ištēt; 2 šina|šena|šitta; 3 šalāšat|šalaš; 4 erbet|erba; 5 ḫamšat|ḫamiš; 6 šeššet|šiššet; 7 sebet|sebe;
    9 tišīt|tešīt|tiše; 10 ešeret|ešer; 11 ištenšeret|ištēn ešret; 17 sebēšer; 18 samānēšeret|samānēšer; 20 ešrā; 30 šalāšā; 40 erbâ;
    50 ḫanšā|ḫamšā|ḫaššā; 60 šuššu; 100 meʾat|mētum""",
)
attested("akk", "8 samānat|samāne", 1)


def letters(names, spec):
    t = {}
    for p in spec.split():
        k, v = p.split("=")
        t[k] = U.lookup(names + v)
    return lambda w: "".join(t.get(c, c) for c in w)


ugaritic = letters(
    "UGARITIC LETTER ",
    "ả=ALPA ỉ=I ủ=U b=BETA d=DELTA h=HO w=WO ḥ=HOTA y=YOD k=KAF š=SHIN l=LAMDA m=MEM ḏ=DHAL n=NUN s=SAMKA ʿ=AIN p=PU q=QOPA r=RASHA"
    " ṯ=THANNA t=TO ḫ=KHA",
)
attested(
    "uga",
    """1 ảḥd|ảḥt|ʿšty; 2 ṯn|ṯt; 3 ṯlṯ|ṯlṯt; 4 ảrbʿ|ảrbʿt; 5 ḫmš|ḫmšt; 6 ṯṯ|ṯṯt; 7 šbʿ|šbʿt; 8 ṯmn|ṯmny|ṯmnt; 9 tšʿ|tšʿt; 10 ʿšr|ʿšrt;
    11 ʿšt ʿšr|ʿšt ʿšrh|ʿšty ʿšr|ʿšty ʿšrh; 12 ṯn ʿšr|ṯn ʿšrh|ʿšr ṯn; 13 ṯlṯ ʿšr; 14 ảrbʿt ʿšrt|ʿšr ảrbʿ; 15 ḫmš ʿšrh|ʿšrt ḫmš; 16 ṯṯ ʿšrh|ʿšrt ṯṯt;
    18 ṯmn ʿšrh|ṯmnt ʿšrt; 20 ʿšrm; 21 ʿšrm ảḥd; 22 ṯn l ʿšrm; 25 ʿšrm ḫmš; 30 ṯlṯm; 36 ṯlṯm ṯṯ; 40 ảrbʿm; 53 ḫmšm ṯlṯ;
    58 ḫmšm ṯmn; 80 ṯmnym; 100 mỉt""",
    script=ugaritic,
)
attested("uga", "17 šbʿ ʿšr; 19 tšʿ ʿšr; 50 ḫmšm; 60 ṯṯm; 70 šbʿm; 90 tšʿm", 1, ugaritic)
rule("uga", range(21, 100), lambda t, u: (t[2] + " " + u[2], t[3] + " " + u[3]))

phoenician = letters(
    "PHOENICIAN LETTER ",
    "ʾ=ALF b=BET d=DELT h=HE w=WAU ḥ=HET ṭ=TET y=YOD l=LAMD m=MEM n=NUN s=SEMK ʿ=AIN r=ROSH š=SHIN t=TAU",
)
attested(
    "phn",
    """1 ʾḥt|ʾḥd; 2 štm|šnm|ʾšnm; 3 šlš|šlšt; 4 ʾrbʿ|ʾrbʿt; 5 ḥmš|ḥmšt; 6 šš; 7 šbʿ|šbʿt; 8 šmn; 9 tšʿ; 10 ʿšr|ʿšrt;
    11 ʿšr wʾḥt; 14 ʿšr wʾrbʿ; 20 ʿšrm; 30 šlšm; 40 ʾrbʿm; 50 ḥmšm; 60 ššm; 70 šbʿm; 80 šmnm; 90 tšʿm; 100 mʾt""",
    script=phoenician,
)
attested("phn", "13 ʿšr wšlš|ʿšrt wšlšt", 1, phoenician)
for n in (12, 15, 16, 17, 18, 19):
    u = L["phn"][n - 10]
    put("phn", n, L["phn"][10][2] + " " + phoenician("w") + u[2], "ʿšr w" + u[3], 1)
rule("phn", range(21, 100), lambda t, u: (t[2] + " " + phoenician("w") + u[2], t[3] + " w" + u[3]))

sab = letters(
    "OLD SOUTH ARABIAN LETTER ",
    "ʾ=ALEF b=BETH d=DALETH h=HE w=WAW ḥ=HETH y=YODH l=LAMEDH m=MEM n=NUN r=RESH ʿ=AYN t=TAW ṯ=THAW ḫ=KHETH ṡ=SAT š=SHIN",
)
sabaic = lambda w: sab(w.replace("s¹", "ṡ").replace("s²", "š"))
attested(
    "xsa",
    """1 ʾḥd|ʾḥt; 2 ṯny|ṯty; 3 ṯlṯ|ṯlṯt|s²lṯ; 4 ʾrbʿ|ʾrbʿt; 5 ḫms¹|ḫms¹t; 6 s¹ṯ|s¹ṯt|s¹dṯ; 7 s¹bʿ|s¹bʿt; 8 ṯmn|ṯmnt|ṯmny;
    9 ts¹ʿ|ts¹ʿt; 10 ʿs²r|ʿs²rt; 16 s¹ṯtʿs²r; 60 s¹dṯy; 80 ṯmnyy; 100 mʾt""",
    script=sabaic,
)
attested("xsa", "20 ʿs²ry; 30 ṯlṯy; 40 ʾrbʿy; 50 ḫms¹y; 70 s¹bʿy; 90 ts¹ʿy", 1, sabaic)
for n in (11, 12, 13, 14, 15, 17, 18, 19):
    u = L["xsa"][n - 10]
    f = u if n < 13 else [0, 0] + u[6][0][:2]
    put("xsa", n, f[2] + " " + sabaic("ʿs²r"), f[3] + " ʿs²r", 1)

# ---- Ethiopic script ------------------------------------------------------------------------------------
GEZ = """1 አሐዱ=ʾaḥadū|አሐቲ=ʾaḥattī; 2 ክልኤቱ=kelʾētū|ክልኤቲ=kelʾētī|ክልኤ=kelʾē; 3 ሠለስቱ=šalastū|ሠላስ=šalās; 4 አርባዕቱ=ʾarbāʿtū|አርባዕ=ʾarbāʿ;
5 ኀምስቱ=xamestū|ኀምስ=xams; 6 ስድስቱ=sedestū|ስሱ=sessū; 7 ሰብዐቱ=sabʿatū|ሰባዕቱ=sabāʿtū|ሰብዑ=sabʿū; 8 ሰማንቱ=samāntū|ሰማኒቱ=samānītū|ሰማኒ=samānī;
9 ትስዐቱ=tesʿatū|ተስዐቱ=tasʿatū|ተሳዕቱ=tasāʿtū|ትስዑ=tesʿū; 10 ዐሠርቱ=ʿašartū|ዐሥሩ=ʿašrū|ዐሥር=ʿašr; 11 ዐሠርቱ ወአሐዱ=ʿašartū wa-ʾaḥadū|ዐሥሩ ወአሐቲ=ʿašrū wa-ʾaḥattī;
12 ዐሠርቱ ወክልኤቱ=ʿašartū wa-kelʾētū|ዐሥሩ ወክልኤ=ʿašrū wa-kelʾē; 13 ዐሠርቱ ወሠለስቱ=ʿašartū wa-šalastū|ዐሥሩ ወሠላስ=ʿašrū wa-šalās; 20 ዕሥራ=ʿešrā;
21 ዕሥራ ወአሐዱ=ʿešrā wa-ʾaḥadū|ዕሥራ ወአሐቲ=ʿešrā wa-ʾaḥattī; 22 ዕሥራ ወክልኤቱ=ʿešrā wa-kelʾētū|ዕሥራ ወክልኤ=ʿešrā wa-kelʾē;
30 ሠላሳ=šalāsā; 40 አርብዓ=ʾarbeʿā; 50 ኀምሳ=xamsā; 60 ስሳ=sessā; 70 ሰብዓ=sabʿā; 80 ሰማንያ=samānyā; 90 ተስዓ=tasʿā|ትስዓ=tesʿā; 100 ምእት=meʾt"""
for part in GEZ.split(";"):
    n, w = part.strip().split(" ", 1)
    f = [x.split("=") for x in w.split("|")]
    put("gez", int(n), *f[0], 0, f[1:])
gez = lambda t, u: (t[2] + " ወ" + u[2], t[3] + " wa-" + u[3])
for n in range(14, 20):
    put("gez", n, *gez(L["gez"][10], L["gez"][n - 10]), 1)
rule("gez", range(23, 100), gez)

# Tigrinya: Wiktionary's spelling (its gemination marks left out) beside Hetzron's pronunciation
ti, TI = chan("ti"), {int(n): re.sub("\u135f|\u135e|\u135d", "", v[0][0]) for n, v in WIKT["ti"].items()}
TI[90] = "ተስዓ"
for n in range(1, 101):
    t, u = n - n % 10, n % 10
    w = TI[n] if n in TI else ("ዓሰርተው" if n < 20 else TI[t]) + " " + TI[u]
    r = ti.get(n) or [ti[t][0] + " " + ti[u][0]]
    put("ti", n, w, r[0], int(n > 30 and u > 0), [("ሓንቲት", r[1]), ("ሓንቲ", r[2])] if n == 1 else [(w, x) for x in r[1:]])

for n, v in WIKT["am"].items():
    put("am", int(n), v[0][0].replace("\u1361", " "), v[0][1])
for t in TENS:
    for u in range(1, 10):
        a, b = L["am"][t], L["am"][u]
        put("am", t + u, a[2] + " " + b[2], a[3] + " " + b[3], int(t > 20))

# ---- languages -------------------------------------------------------------------------------------------
H = "https://lingweb.eva.mpg.de/channumerals/"
C = "https://github.com/unicode-org/cldr/blob/main/common/rbnf/"
W = "https://en.wiktionary.org/wiki/Module:number_list/data/"


def lang(id, name, auto, script, ord, src, url="", note=""):
    rtl = script in ("Arab", "Hebr", "Syrc", "Mand", "Phnx", "Sarb", "Syre")
    return dict(
        id=id,
        name=name,
        auto=auto,
        tag=f"{id}-{script}",
        dir="rtl" if rtl else "ltr",
        zero=48,
        src=src,
        url=url,
        ord=ord,
        note=note,
    )


X = "The compounds above 30 are starred, built on the source’s 21–29."
MF = "The main forms of 3–10 are the ones used with masculine nouns, with the feminine beside them."
LANGS = [
    lang(
        "akk",
        "Akkadian",
        "",
        "Latn",
        "ot",
        "Ungnad & Matouš 1992, pp. 57–58",
        W + "akk",
        "Usually written with figures, so many words are unknown, among them 12–16, 19, 70, 80, 90 and every compound above 20. The forms are the absolute state, with the ones for masculine nouns first from 3 up. 17 is masculine in the source’s own labels. The source brackets 8, and its length is Wiktionary’s. šuššu is “sixty” as a unit of the sexagesimal count.",
    ),
    lang(
        "uga",
        "Ugaritic",
        "",
        "Ugar",
        "ot",
        "Bordreuil & Pardee 2009, p. 35; Sivan 2001, pp. 89–90",
        "",
        "Consonants only, with ả and ỉ for the two alef signs seen here. The bare form comes first, with -t beside it. The sources quote 11–16, 18, 21, 22, 25, 30, 36, 40, 53, 58 and 80 from tablets. The rest are starred, following Sivan’s rule of ten plus unit without “and”. 22 as quoted runs the other way, “two to twenty”.",
    ),
    lang(
        "phn",
        "Phoenician and Punic",
        "",
        "Phnx",
        "tt",
        "Krahmalkov 2000, pp. 215–219",
        "",
        "Consonants only. The feminine forms come first, because several of the masculine ones aren’t recorded. The source writes 11, 13 and 14 from inscriptions, 13 in the masculine. The other teens and the compounds above 20 are starred, by its first pattern, ten + and + unit. It also gives unit + ten without “and”, which Punic often used.",
    ),
    lang(
        "he",
        "Hebrew",
        "עברית",
        "Hebr",
        "ot",
        "CLDR",
        C + "he.xml",
        "Counting uses the feminine forms, so those come first, with the masculine beside them. The Latin is Israeli pronunciation as Wiktionary writes it, with stress marked. I joined it for the compounds, where “and” is ve-, or u- before two consonants. In everyday speech it is mostly ve- throughout, and 4 is árba.",
    ),
    lang(
        "arc",
        "Jewish Aramaic",
        "ארמית",
        "Hebr",
        "ot",
        "Wiktionary",
        W + "arc",
        "The Aramaic of the Targums and the Talmud, whose forms the source mixes. "
        + MF
        + " The source has no compounds above 20. They are starred, on the pattern of Daniel 6:1, “sixty and two”.",
    ),
    lang(
        "syc",
        "Syriac",
        "ܣܘܪܝܝܐ",
        "Syrc",
        "ot",
        "Muraoka 2005, pp. 37–38",
        "",
        MF
        + " The Latin is the book’s own reading, with the softened b as v. The spelling is given without its vowel points. Compounds above 20 are starred: the book gives only the rule, the larger number first and w- “and” before the smaller.",
    ),
    lang(
        "myz",
        "Classical Mandaic",
        "ࡌࡀࡍࡃࡀࡉࡀ",
        "Mand",
        "ot",
        "Wiktionary",
        W + "myz",
        "The source stops at 10. The masculine forms come first, except in 8, which has one form.",
    ),
    lang(
        "mid",
        "Neo-Mandaic",
        "",
        "Latn",
        "oo",
        "Häberl in Chan 2010",
        H + "Mandaic.htm",
        "Khorramshahr, Iran. IPA, with stress and syllable marks left out. Speakers also count in Persian. The unit comes first up to 99, but the source stops at 30 and then gives the tens, so I left gaps.",
    ),
    lang(
        "amw",
        "Western Neo-Aramaic",
        "",
        "Latn",
        "ot",
        "Arnold in Chan 2013",
        H + "Western-Neo-Aramaic.htm",
        "The dialect of Maʿlūla in Syria. IPA. The variants of 1–19 are the source’s feminine forms. " + X,
    ),
    lang(
        "tru",
        "Turoyo",
        "ܛܘܪܝܐ",
        "Syrc",
        "oo",
        "Talay in Chan 2011; spelling from Wiktionary",
        H + "Turoyo.htm",
        "The two sources are separate: the pronunciation is Talay’s, in IPA, where ˤ stands both for the consonant ʿayn and for an emphatic. I joined the spelling of 21–29. "
        + X,
    ),
    lang(
        "aii",
        "Assyrian Neo-Aramaic",
        "ܣܘܪܝܬ",
        "Syrc",
        "ot",
        "Wiktionary",
        W + "aii",
        "The Latin is converted from the pointed spelling, sound sign by sound sign. Everyday speech drops ʿ and other sounds that the spelling keeps.",
    ),
    lang(
        "cld",
        "Chaldean Neo-Aramaic",
        "",
        "Latn",
        "oo",
        "Coghill in Chan 2013",
        H + "Chaldean.htm",
        "The dialect of Alqosh, Iraq. IPA, without stress marks. The variants of 1–10 are feminine. " + X,
    ),
    lang(
        "lsd",
        "Lishán Didán",
        "",
        "Latn",
        "ot",
        "Khan in Chan 2013",
        H + "Lishan-Didan.htm",
        "The Jewish dialect of Urmi, Iran. IPA. " + X,
    ),
    lang(
        "huy",
        "Hulaulá",
        "",
        "Latn",
        "ot",
        "Khan in Chan 2013",
        H + "Hulaula.htm",
        "Jewish Neo-Aramaic of Iranian Kurdistan. IPA. The source prints 26 with ʔəʃata, against ʔəʃta for 6, which I took as a slip. "
        + X,
    ),
    lang(
        "ar",
        "Arabic",
        "العربية",
        "Arab",
        "oo",
        "Wiktionary",
        W + "ar",
        "Modern Standard Arabic, in the nominative and as said before a pause. 3–10 here go with masculine nouns, and drop the -a with feminine ones. CLDR’s Arabic rules have إحدى عشر for 11, which mixes the two genders, so I didn’t use them.",
    ),
    lang(
        "arz",
        "Egyptian Arabic",
        "مصرى",
        "Arab",
        "oo",
        "Izre’el in Chan 1999; spelling from Wiktionary",
        H + "Arabic-Egyptian.htm",
        "The two sources are separate. The page prints ɦ for ħ, corrected here, and ʕitneen for 2, where I took itneen from its 22. The reading of 0 is mine. The spelling is Wiktionary’s throughout. "
        + X,
    ),
    lang(
        "apc",
        "Levantine Arabic",
        "شامي",
        "Arab",
        "oo",
        "Tabet in Chan 2020; spelling from Wiktionary",
        H + "Arabic-Levantine.htm",
        "Pronunciation of Beirut and Damascus, spelling from Wiktionary’s South Levantine list. The teens also have forms in -ar. I read the source’s 70, sabaʕːn, as sabaʕiːn. The reading of 0 is mine. "
        + X,
    ),
    lang(
        "apd",
        "Sudanese Arabic",
        "",
        "Latn",
        "oo",
        "Kuwitzky in Chan 2013",
        H + "Arabic-Sudanese.htm",
        "IPA, without stress marks. " + X,
    ),
    lang(
        "shu",
        "Chadian Arabic",
        "",
        "Latn",
        "oo",
        "Holmes in Chan 2013",
        H + "Arabic-Chadic.htm",
        "IPA, without stress marks. " + X,
    ),
    lang(
        "ayn",
        "Yemeni Arabic",
        "",
        "Latn",
        "oo",
        "Naïm in Chan 2010",
        H + "Arabic-Yemen.htm",
        "The dialect of Sanaa. IPA. " + X,
    ),
    lang(
        "acx",
        "Omani Arabic",
        "",
        "Latn",
        "oo",
        "Morano in Chan 2020",
        H + "Arabic-Omani.htm",
        "The ʿAwābī district in the north. IPA. The teens can also end in -ɑr. " + X,
    ),
    lang(
        "ary",
        "Moroccan Arabic",
        "الدارجة",
        "Arab",
        "oo",
        "Wiktionary",
        W + "ary",
        "The source’s compounds aren’t written out, so all of them are starred, joined with w “and”. For 2, jūj is the usual counting word and tnīn the one in compounds.",
    ),
    lang(
        "mey",
        "Hassaniyya",
        "",
        "Latn",
        "oo",
        "Taine-Cheikh in Chan 2014",
        H + "Hassaniyya.htm",
        "Mauritania and Western Sahara. IPA. The variants are the forms before a noun. A sound in brackets can be dropped. "
        + X,
    ),
    lang(
        "mt", "Maltese", "Malti", "Latn", "oo", "CLDR", C + "mt.xml", "The variants are the forms used before a noun."
    ),
    lang(
        "xsa",
        "Sabaic",
        "",
        "Sarb",
        "o-",
        "Beeston 1962, pp. 40–41",
        "",
        "Consonants only, in the South Arabian script. s¹, s² and s³ are three different s-like sounds. The form without -t goes with feminine nouns. 16, 60, 80 and 100 are quoted from inscriptions, and 60 and 80 are early and late spellings. The other teens and tens are starred, by the book’s rules. It says nothing on 21–99, so those are gaps.",
    ),
    lang(
        "gdq",
        "Mehri",
        "",
        "Latn",
        "tt",
        "Watson in Chan 2013",
        H + "Mehri.htm",
        "The Mehreyyet dialect of Oman, which still counts in Mehri above ten. IPA. The variants are feminine. " + X,
    ),
    lang(
        "hss",
        "Harsusi",
        "",
        "Latn",
        "t-",
        "Watson & Eades in Chan 2013",
        H + "Harsusi.htm",
        "Oman. IPA. The variants are feminine. Above ten, speakers use Arabic, so the rest is left blank.",
    ),
    lang(
        "bhm",
        "Bathari",
        "",
        "Latn",
        "t-",
        "Morris in Chan 2013",
        H + "Bathari.htm",
        "Oman, with fewer than twenty fluent speakers. IPA. "
        + "Above ten, speakers use Arabic, so the rest is left blank.",
    ),
    lang(
        "hoh",
        "Hobyot",
        "",
        "Latn",
        "t-",
        "Watson & Morris in Chan 2013",
        H + "Hobyot.htm",
        "Oman, with fewer than 100 speakers there. IPA. The variants are feminine. From 20, speakers use Arabic, so the rest is left blank.",
    ),
    lang(
        "shv",
        "Shehri (Jibbali)",
        "",
        "Latn",
        "t-",
        "Watson & Morris in Chan 2013",
        H + "Shehri-Jibbali.htm",
        "Dhofar, Oman. IPA. The variants are feminine. From 20, speakers mostly use Arabic, so only the native 30 is shown.",
    ),
    lang(
        "sqt",
        "Soqotri",
        "",
        "Latn",
        "tt",
        "Bin Mukhashin in Chan 2010",
        H + "Soqotri.htm",
        "The island of Soqotra. IPA. The variants are feminine. 30–90 are “three twenties-word” and so on, where the second part resembles a plural of 20. Another list on the page says that only Arabic is used above ten. "
        + X,
    ),
    lang(
        "gez",
        "Geʻez",
        "ግዕዝ",
        "Ethi",
        "tt",
        "Lambdin 1978, pp. 97, 215",
        "",
        MF
        + " The book is in transliteration, where š is ሠ and e is the short central vowel. I put it into Ethiopic script. The compounds that it doesn’t write out are starred, by its rule.",
    ),
    lang(
        "ti",
        "Tigrinya",
        "ትግርኛ",
        "Ethi",
        "tt",
        "Hetzron in Chan 1989; spelling from Wiktionary",
        H + "Tigrigna.htm",
        "The two sources are separate and differ in 4, 6 and 8, where the spelling is the usual modern form. I joined the spelling of the compounds, and wrote 90 from Hetzron. "
        + X,
    ),
    lang("tig", "Tigre", "", "Latn", "tt", "Hetzron in Chan 1989", H + "Tigre.htm", "Eritrea. IPA. " + X),
    lang(
        "dlk",
        "Dahalik",
        "",
        "Latn",
        "t-",
        "Simeone-Senelle in Chan 2007",
        H + "Dahalik.htm",
        "The Dahlak islands of Eritrea. IPA. From 20, speakers use Arabic numbers, so the rest is left blank.",
    ),
    lang(
        "am",
        "Amharic",
        "አማርኛ",
        "Ethi",
        "tt",
        "Wiktionary",
        W + "am",
        "The compounds above 20 follow Wetter’s and Breeze’s lists on Chan’s site, and are starred above 30. CLDR’s Amharic rules spell 20 as “two ten”, where speakers say haya, so I didn’t use them.",
    ),
    lang("agj", "Argobba", "", "Latn", "tt", "Wetter in Chan 2015", H + "Argobba.htm", "The Shonke dialect. IPA. " + X),
    lang(
        "har",
        "Harari",
        "",
        "Latn",
        "tt",
        "Hetzron in Chan 1989",
        H + "Harari.htm",
        "The city of Harar. IPA. 40–80 are “four ten” and so on, with Arabic loans beside them. " + X,
    ),
    lang("stv", "Silt’e", "", "Latn", "tt", "Rose in Chan 1999", H + "Silte.htm", "IPA. " + X),
    lang(
        "wle",
        "Wolane",
        "",
        "Latn",
        "tt",
        "Meyer in Chan 2007",
        H + "Wolane.htm",
        "IPA. 21–29 can be said with or without a linking syllable. The compounds above 30 are starred, and use the shorter pattern.",
    ),
    lang("zwa", "Zay", "", "Latn", "tt", "Meyer in Chan 2007", H + "Zay.htm", "IPA. " + X),
    lang(
        "gru",
        "Kistane (Soddo)",
        "",
        "Latn",
        "tt",
        "Goldenberg in Chan 1999",
        H + "Kistane-Soddo.htm",
        "IPA, with the source’s own transliteration beside it. " + X,
    ),
    lang("mvz", "Mesqan", "", "Latn", "tt", "Rose in Chan 1999", H + "Masqan.htm", "IPA. " + X),
    lang(
        "sgw",
        "Chaha (Sebat Bet Gurage)",
        "",
        "Latn",
        "tt",
        "Rose in Chan 1999",
        H + "Gurage-Sebat-Bet.htm",
        "IPA. The m in brackets can be dropped. " + X,
    ),
    lang("ior", "Inor", "", "Latn", "tt", "Rose in Chan 1999", H + "Inor.htm", "IPA. " + X),
]
for m in LANGS:
    if m["id"] == "ar" or m["id"] in ("arz", "apc"):
        m["zero"] = 0x660

if __name__ == "__main__":
    ids = [m["id"] for m in LANGS]
    assert len(ids) == len(set(ids)) and set(ids) == set(L), set(ids) ^ set(L)
    rows = [L[i][n] for i in ids for n in sorted(L[i])]
    own = {m["id"]: m["tag"][-4:] for m in LANGS}
    blocks = dict(
        Arab="ARABIC",
        Hebr="HEBREW",
        Syrc="SYRIAC",
        Mand="MANDAIC",
        Phnx="PHOENICIAN",
        Sarb="OLD SOUTH ARABIAN",
        Ethi="ETHIOPIC",
        Ugar="UGARITIC",
        Latn="LATIN",
    )
    for r in rows:
        for w in [r[2], r[3]] + [x for v in r[6] for x in v]:
            assert w and N(w) == w and not re.search("[/~<>*,?=]", w) and w == w.strip() and "  " not in w, r
            assert not any(U.category(c) in ("Cc", "Cf", "Co", "Cn") for c in w), r
        for w in [r[2]] + [v[0] for v in r[6]]:
            for c in w:
                if U.category(c) in ("Lo", "Ll") and own[r[0]] != "Latn":
                    assert U.name(c).startswith(blocks[own[r[0]]]), (r, U.name(c))
        for w in [r[3]] + [v[1] for v in r[6]]:
            assert all(U.category(c) != "Lo" or c in "ʔʕʾʿ" or U.name(c).startswith("LATIN") for c in w), r
    dump = lambda r: json.dumps(r, ensure_ascii=False, separators=(",", ":"))
    open("page/semitic.json", "w").write("[\n" + ",\n".join(map(dump, rows)) + "\n]")
    open("build/out/semitic.js", "w").write("[" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in LANGS) + "]")
    for i in ids:
        d = L[i]
        gaps = [n for n in range(101) if n not in d]
        print("##", i, len(d), "gaps", gaps if len(gaps) < 12 else len(gaps))
        for n in sorted(d):
            if n < 23 or n in (28, 37, 45, 99) or n % 10 == 0:
                r = d[n]
                v = "(" + ", ".join(x[0] if x[0] == x[1] else x[0] + "=" + x[1] for x in r[6]) + ")" if r[6] else ""
                print(f"{n}:{r[2]}{'=' + r[3] if r[3] != r[2] else ''}{'*' * r[5]}{v}", end=" ")
        print()
