"""Iranian -> page/iranian.json"""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
C, W = json.load(open("sources/iranian.json"))
L = {}


def put(l, n, w, r=None, f=0, a=()):
    L.setdefault(l, {})[n] = [l, n, N(w), N(r or w), "", f, [[N(x[0]), N(x[1]), N(x[1])] for x in a]]


S = lambda s: s.split()


def lat(l, ones, teens, tens, hund=None, join=None, upto=99, start=3, var={}, units=None, fl=None, comp=None):
    "Latin-script list. '-' = gap, '_' = space, a/b = variants. join(t_word,u_word) builds compounds; starred from decade `start` up."
    o, te, d = S(ones), S(teens), S(tens)
    assert len(o) == 9 and len(te) in (0, 9) and len(d) == 9, (l, len(o), len(te), len(d))

    def p(n, x, f=0):
        if x == "-":
            return
        v = [y.replace("_", " ") for y in x.split("/")]
        put(l, n, v[0], None, f, [("", y) for y in v[1:]])

    for i in range(9):
        p(i + 1, o[i])
        te and p(i + 11, te[i])
        p(10 * i + 10, d[i])
    if hund:
        p(100, hund)
    un = S(units) if units else [x.split("/")[0] for x in o]
    if join:
        for t in range(2, 10):
            for i in range(9):
                n = t * 10 + i + 1
                if n <= upto and d[t - 1] != "-":
                    put(l, n, N(join(d[t - 1].split("/")[0], un[i])).replace("_", " "), None, int(t >= start))
    for n, x in (comp or {}).items():
        p(n, x)


def ipa(s):
    s = U.normalize("NFD", s)
    s = re.sub("[ˈˌ\u032a\u0361]", "", s)
    for a, b in [
        ("tʃʰ", "čh"),
        ("tʃ", "č"),
        ("dʒ", "j̈"),
        ("j̈", "\ue000"),
        ("j", "y"),
        ("\ue000", "j"),
        ("ʃ", "š"),
        ("ʒ", "ž"),
        ("ɾ", "r"),
        ("χ", "x"),
        ("ɣ", "γ"),
        ("ð", "δ"),
        ("ː", "\u0304"),
        (":", "\u0304"),
        ("ɑ", "ā"),
        ("ā\u0304", "ā"),
        ("tɕ", "ć"),
        ("ɕ", "ś"),
        ("ʋ", "v"),
        ("ʈ", "ṭ"),
        ("ʂ", "ṣ"),
    ]:
        s = s.replace(a, U.normalize("NFD", b))
    return N(s)


I = lambda s: ipa(s)
# ---- Avestan: Hoffmann transliteration to script
AV = {
    "a": 0,
    "ā": 1,
    "å": 2,
    "ą": 4,
    "ə": 6,
    "ē": 9,
    "e": 8,
    "o": 0xA,
    "ō": 0xB,
    "i": 0xC,
    "ī": 0xD,
    "u": 0xE,
    "ū": 0xF,
    "k": 0x10,
    "x": 0x11,
    "c": 0x17,
    "t": 0x19,
    "θ": 0x1A,
    "d": 0x1B,
    "p": 0x1E,
    "β": 0x21,
    "n": 0x25,
    "ṇ": 0x27,
    "v": 0x2C,
    "r": 0x2D,
    "s": 0x2F,
    "š": 0x31,
    "h": 0x35,
    "m": 0x28,
}
av = lambda w: "".join(" " if c == " " else chr(0x10B00 + AV[c]) for c in N(w))
AO = {
    1: "aēuua",
    2: "duua",
    3: "θrāiiō",
    4: "caθβārō",
    5: "paṇca",
    6: "xšuuaš",
    7: "hapta",
    8: "ašta",
    9: "nauua",
    10: "dasa",
}
AT = dict(
    zip(
        range(11, 20), "aēuuandasa duuadasa θridasa caθrudasa paṇcadasa xšuuašdasa haptadasa aštadasa nauuadasa".split()
    )
)
AD = dict(
    zip(
        range(20, 101, 10),
        "vīsaiti θrisatəm caθβarəsatəm paṇcāsatəm xšuuaštīm haptāitīm aštāitīm nauuaitīm sata".split(),
    )
)
AC = "aēuuasca duuaca θraiiasca caθβarasca paṇcāca xšuuašca haptaca aštaca nauuaca".split()  # unit + -ca "and"
AX = {25: "paṇcāca vīsaiti", 33: "θraiiasca θrisąsca", 75: "paṇcāca haptāitīm", 99: "nauuaca nauuaitīmca"}
for n in range(1, 101):
    w = AO.get(n) or AT.get(n) or AD.get(n) or AX.get(n)
    q = int(not w)
    w = w or AC[n % 10 - 1] + " " + AD[n // 10 * 10]
    put(
        "ave",
        n,
        av(w),
        w,
        q,
        [
            (av(v), v)
            for v in ({60: ["xšuuašti"], 70: ["haptāiti"], 80: ["aštāiti"], 90: ["nauuaiti"], 1: ["aēuuō"]}.get(n, []))
        ],
    )


# ---- Old Persian: the figure as written; a word only where attested (1) or reconstructed in the source (*)
def opf(n):
    return (
        "\U000103d5" * (n // 100)
        + "\U000103d4" * (n % 100 // 20)
        + "\U000103d3" * (n % 20 // 10)
        + "\U000103d2" * (n % 10 // 2)
        + "\U000103d1" * (n % 10 % 2)
    )


KENT = {1, 2, 5, 7, 8, 9, 10, 12, 13, 14, 15, 18, 19, 20, 22, 23, 25, 26, 27, 40, 60}
OW = {
    1: "aiva",
    3: "*çaya",
    5: "*panča",
    7: "*hafta",
    8: "*ašta",
    9: "*nava",
    10: "*daθa",
    13: "*çayazdaθa",
    20: "*vīsata",
    30: "*çīsata",
    40: "*čaθwr̥θat",
    100: "*θata",
}
for n in range(1, 101):
    L.setdefault("peo", {})[n] = [
        "peo",
        n,
        opf(n),
        N(OW.get(n, "")),
        "",
        int(n not in KENT),
        [["𐎠𐎡𐎺𐎶", "aivam", "aivam"]] if n == 1 else [],
    ]
ud = lambda t, u: f"{t} ud {u}"
lat(
    "pal",
    "ēw/ēk/yak dō sē/se čahār panz šaš haft hašt nō",
    "yāzdah dwāzdah sēzdah čahārdah pānzdah/panzdah šāzdah hafdah haštdah nōzdah",
    "dah wīst sī čihl panjāh šast haftād haštād nawad",
    "sad",
    ud,
    start=2,
)
put("pal", 68, "šast ud hašt")
lat(
    "xpr",
    "ēw dō hrē čafār panj šwah haft hašt nah",
    "ēwandas dwāδes hrēδas čafārδas panjδas šwahδas - - -",
    "das wīst hrīst čafarast panjāst šašt - haštād -",
    "sad",
    comp={24: "wīst_ud_čafār", 25: "panjwīst"},
)
lat(
    "sog",
    "ēw/yō əδū/əδwa əθrē/šē čatfār panč uxušu əβta/əβt əšta/əšt nawa/naw",
    "yōnts δwāts - čatfārats pančaθs xušarts βtats əštaθs nōts",
    "δasa/δas wīst šēs čatfars pančās xušašti əβtāt štāt nawāt",
    "sat",
    comp={27: "əβt-wīst", 49: "ēw_kanpī_pančās", 99: "nawa-nwāt"},
)
lat(
    "kho",
    "śśau duva/dva drrai/drraia tcahora paṃjsa kṣäta’/kṣei’ hoda haṣṭa no/nau",
    "śśūndasu duvāsu/dvāsu drraisu tcahaulasu paṃjsūsu kṣasu haudūsu haṣṭūsu nausu",
    "dasau bistä därsä tcaholsä paṃjsāsä kṣaṣṭä’ hodātä haṣṭātä notä",
    "satä",
    lambda t, u: u + t,
    start=2,
    units="śśūvare- dvāvare- drraivare- tcahaure- puspare- kṣei’vare- hopare- haṣpare- novare-",
    comp={25: "puspare-bästä", 37: "hopare-därsä"},
)
put("kho", 21, "śśūvare-bistä")
# ---- Persian, Tajik, Luri, Kurmanji
g = lambda x: (re.sub("<.*?>", "", x), (re.search("<tr:(.*?)>", x) or [0, ""])[1].replace("â", "ā"))
for n in range(101):
    w, r = g(W["fa"][str(n)][0])
    c = C["fa"][str(n)]
    put(
        "fa",
        n,
        c,
        r.replace("-", " "),
        0,
        [("نزده", "nozdah")] if n == 19 else [("یکصد", "yeksad")] if n == 100 else [],
    )
LR = {
    "ٱ": "a",
    "ۏ": "o",
    "اٛ": "e",
    "ۊ": "ü",
    "ۋ": "v",
    "ص": "s",
    "ف": "f",
    "ر": "r",
    "ی": "i",
    "ک": "k",
    "د": "d",
    "س": "s",
    "چ": "č",
    "ا": "ā",
    "پ": "p",
    "ن": "n",
    "ج": "j",
    "ش": "š",
    "ه": "h",
    "ت": "t",
    "ز": "z",
    "ب": "b",
    "م": "m",
    "ژ": "ž",
    "ل": "l",
}
lr = {
    "صفر": "sefr",
    "پنج": "panj",
    "هفت": "haft",
    "هشت": "hašt",
    "بیست": "bist",
    "پنجا": "panjā",
    "هفتاد": "haftād",
    "هشتاد": "haštād",
    "صد": "sad",
    "و": "o",
    "یٱک": "yak",
    "یازدٱ": "yāzda",
    "شٱصد": "šasad",
    "نٱۋد": "navad",
    "چاٛهل": "čehel",
}


def luri(w):
    o = []
    for t in w.split(" "):
        t = N(t)
        if t in lr:
            o.append(lr[t])
            continue
        s = ""
        i = 0
        while i < len(t):
            if t[i : i + 2] in LR:
                s += LR[t[i : i + 2]]
                i += 2
            else:
                s += LR[t[i]]
                i += 1
        o.append(s)
    return " ".join(o)


LR = {N(k): v for k, v in LR.items()}
lr = {N(k): v for k, v in lr.items()}
for n in range(101):
    put("lrc", n, C["lrc"][str(n)], luri(C["lrc"][str(n)]))
    put("ku", n, C["ku"][str(n)])
CY = {"я": "ya", "ю": "yu"} | dict(
    zip(
        "абвгғдеёжзиӣйкқлмнопрстуӯфхҳчҷшъэ",
        "a b v g ġ d e yo ž z i ī y k q l m n o p r s t u ů f x h č j š ʼ e".split(),
    )
)
cy = lambda w: "".join(CY.get(c, c) for c in w)
T = {int(k): [re.sub("<.*?>", "", x) for x in v] for k, v in W["tg"].items()}
T.update(
    {
        20: ["бист"],
        30: ["сӣ"],
        40: ["чил", "чиҳил"],
        50: ["панҷоҳ"],
        60: ["шаст"],
        70: ["ҳафтод"],
        80: ["ҳаштод"],
        90: ["навад"],
    }
)
for n in range(101):
    if n in T:
        put("tg", n, T[n][0], cy(T[n][0]), 0, [(v, cy(v)) for v in T[n][1:]])
    else:
        t = T[n // 10 * 10][0]
        w = ("сию" if t == "сӣ" else t + "у") + " " + T[n % 10][0]
        put("tg", n, w, cy(w), 1)
for l, j, u in (("bhh", lambda t, u: t + "u " + u, "bhh"), ("jdt", lambda t, u: t + u, "jdt")):
    D = {int(k): v for k, v in W[l].items()}
    for n in range(101):
        if n in D:
            put(l, n, D[n][0].strip(), None, 0, [("", v) for v in D[n][1:]])
        else:
            put(l, n, j(D[n // 10 * 10][0].strip(), D[n % 10][0]), None, int(n > 29))
u = lambda j: lambda t, x: t + j + x
lat(
    "bqi",
    I("jæk do se t͡ʃar pænd͡ʒ/pænʃ ʃæʃ hæft/hæpt hæʃt no"),
    I("jɑzæ duwazæ sinzæ t͡ʃɑrdæ punzæ ʃunzæ hæbdæ hæʒdæ/hædʒdæ/hidʒdæ nunzæ"),
    I("dæ bis si t͡ʃel pænd͡ʒa ʃæst hæftað hæʃtað nævæð"),
    I("sæd"),
    lambda t, x: t + (" vo " if t == "si" else " o ") + x,
)
L["bqi"][31][5] = 0
SO = S("یەک دوو سێ چوار پێنج شەش حەوت هەشت نۆ یانزە دوانزدە سیانزدە چواردە پانزە شانزە حەڤدە هەژدە نۆزدە")
SR = S("yak dū sē čwār pēnj šaš ḥawt hašt nō yānza dwānzda syānzda čwārda pānza šānza havda hažda nōzda")
STn = dict(
    zip(
        range(10, 101, 10),
        zip(S("دە بیست سی چل پەنجا شەست حەفتا هەشتا نەوەد سەد"), S("da bīst sī čil panjā šaṣt ḥaftā haštā nawad ṣad")),
    )
)
for i in range(9):
    put("ckb", i + 1, SO[i], SR[i])
    put("ckb", i + 11, SO[i + 9], SR[i + 9])
for t, (w, r) in STn.items():
    put("ckb", t, w, r)
    if 20 <= t < 100:
        for i in range(9):
            put("ckb", t + i + 1, w + " و " + SO[i], r + " u " + SR[i], int(t > 20))
lat(
    "hac",
    I("juwæ dvi jære t͡ʃuær pand͡ʒ ʃeʃ hæːt hæʃt noː"),
    I("jɔːnze duɔːnze siːnze t͡ʃuæːrde pɔːnze ʃɔːnze hævde hæʒde nuːzde"),
    I("dɛː viːs si t͡ʃel pɛnd͡ʒæː ʃes hæftæː hæʃtæː nævæl"),
    I("sæl"),
    u("-u-"),
    units=I("jak dvi jæri t͡ʃuær pand͡ʒ ʃeʃ hæːt hæʃt noː"),
)
lat(
    "zza",
    "žew/žū di/didi hīrē čiḥār/čeḥār pānž/pānj šeš ḥewt ḥešt new",
    "žondes diwēs hīrēs čārēs pānjēs šīyēs ḥewtēs ḥeštēs newēs",
    "des vīst hīris čewres pānčās šeštī ḥewtāy ḥeštāy newāy",
    "se",
    u(" ū "),
)
lat(
    "glk",
    I("jək/jek do sə/se t͡ʃəhɑr/t͡ʃəɑr pənd͡ʒ ʃiʃ haft/haf haʃt/haʃ noh/no"),
    I("jazdə dəvazdə sizdə t͡ʃəhɑrdə pɑnzdə ʃanzdə hivdə hiʒdə nuzdə"),
    I("dah/da bist si t͡ʃehel/t͡ʃəel pənd͡ʒɑ ʃəst haftɑd haʃtɑd nəvəd"),
    I("səd/sad"),
    u("-ə-"),
)
lat(
    "tly",
    I("iː dɨ seː t͡ʃʰoː pænd͡ʒ ʃæʃ hɑft hæʃt næv"),
    I("joⁿzæ doⁿzæ seⁿzæ t͡ʃʰɔrzæ pɔⁿza ʃoⁿza hɑfdæ hæʃtæ nɔⁿzæ"),
    I("dæ βiːst si t͡ʃɨl pænd͡ʒo ʃɛʃt hɑfto hæʃto nævæ"),
    I("sæ"),
    u("ə"),
    upto=29,
)
BR = S("yakk dō sai čār panč šašš hapt hašt nō yāzdah dwāzdah sēzdah čārdah pānzdah šānzdah habdah haždah nōzdah")
BS = S("یک دو سے چار پنچ شش ھپت ھشت نہ یازدہ دوازدہ سیزدہ چاردہ پانزدہ شانزدہ ھبدہ ھژدہ نوزدہ")
BT = dict(
    zip(
        range(10, 101, 10),
        zip(S("دہ بیست سی چل پنجاہ شست ھپتاد ھشتاد نود سد"), S("dah bīst sī čill panjāh šast haptād haštād nawad sad")),
    )
)
BV = {
    2: "du",
    3: "sē",
    5: "panj",
    7: "haft",
    9: "nuh",
    20: "gīst",
    40: "čihil",
    60: "sai-gīst",
    70: "sai-gīst-u-dah",
    80: "čyār-gīst",
    90: "čyār-gīst-u-dah",
}
for i in range(9):
    put("bal", i + 1, BS[i], BR[i])
    put("bal", i + 11, BS[i + 9], BR[i + 9])
for t, (w, r) in BT.items():
    put("bal", t, w, r)
    if 20 <= t < 100:
        for i in range(9):
            put("bal", t + i + 1, w + " و " + BS[i], r + " u " + ("yak" if i == 0 else BR[i]), int(t > 20))
for n, v in BV.items():
    L["bal"][n][6] = [["", v, v]]
# ---- Pashto: Windfuhr's forms (sh = š); script from Wiktionary, compounds spelled out here
P = {int(k): g(v[0])[0] for k, v in W["ps"].items()}
P[9] = "نهه"
PU = S("yaw dwa dre tsalor pindzə špag wə atə nəhə")
PT = S("yawolas dolas dyarlas tswarlas pindzəlas špāṛas wəlas atəlas nunas")
PD = S("las šəl ders tsalwext pəndzos špetə awyā atyā nawi səl")
P[17] = "اوولس"
for i in range(9):
    put("ps", i + 1, P[i + 1], PU[i])
    put("ps", i + 11, P[i + 11], PT[i])
for i in range(10):
    put("ps", i * 10 + 10, P[i * 10 + 10], PD[i])
put("ps", 0, P[0], "sifr")
P20 = S("yawist dwawist dərwist tsalerist pindzəwist špəgwist wəwist atəwist nəhəwist")
S20 = "يوويشت|دوه ويشت|درويشت|څلېرويشت|پنځه ويشت|شپږويشت|اووه ويشت|اته ويشت|نهه ويشت".split("|")
P30 = S("yaw du dri tsalor pindzə špəg wə atə nəhə")
P70 = S("yaw dwa dre tsalor pindzə špəg wə atə nəhə")
for i in range(9):
    put("ps", 21 + i, S20[i], P20[i], 1)
    for t in range(3, 10):
        put("ps", t * 10 + i + 1, P[i + 1] + " " + P[t * 10], (P30 if t < 7 else P70)[i] + "-" + PD[t - 1], 1)
# ---- Ossetic (Iron)
OC = dict(zip("абвгдзийклмнопрстуфхцыӕ", "a b v g d z i y k l m n o p r s t u f x c ə æ".split()))
oc = lambda w: "".join(OC[c] if c != " " else c for c in w)
O = {int(k): v[0].replace("æ", "ӕ") for k, v in W["os"].items()}
O.update({20: "ыссӕдз", 30: "ӕртын", 40: "цыппор", 50: "фӕндзай", 60: "ӕхсай", 70: "ӕвдай", 80: "ӕстай", 90: "нӕуӕдз"})
for n in range(1, 101):
    if n in O:
        put("os", n, O[n], oc(O[n]))
    else:
        w = ("дыууын" if n < 30 else O[n // 10 * 10]) + " " + O[n % 10]
        put("os", n, w, oc(w), int(n > 22))
L["os"][20][6] = [["дыууын", oc("дыууын"), oc("дыууын")]]
# ---- East
lat(
    "yai",
    I("i du saɾai/tiɾai tᵊfoɾ pant͡ʃ uxʃ avd aʃt naw"),
    I("jozdah duvozdah sɛnzdah t͡ʃoɾdah ponzdah ʃonzdah habdah haʒdah nuzdah"),
    I("das bist si t͡ʃil pand͡ʒoh ʃast haftod haʃtod navad"),
    I("sad"),
    u("u"),
    units=I("jak du sɛ t͡ʃoɾ pant͡ʃ ʃaʃ haft haʃt nuh"),
)
sh = S("yīw δiyůn aray cavōr pīnj xōɣ̌ wūvd wāx̌t nōw")
lat(
    "sgh",
    "yīw/yi δiyůn/δu aray cavōr pīnj xōγ̌ wūvd wāx̌t nōw",
    "δīs-at_yīw/yōzdā δīs-at_δiyůn/duwozdā δīs-at_aray/sezdā δīs-at_cavōr/čorzdā δīs-at_pīnj/půnzdā δīs-at_xōγ̌/šůnzdā δīs-at_wūvd/avdā δīs-at_wāx̌t/aždā δīs-at_nōw/yīw_kam_δu_δīs/nūzdā",
    "δīs δu_δīs/bīst aray_δīs/sī cavōr_δīs/čil pīnj_δīs/panjo xōγ̌_δīs/šast wūvd_δīs/aftōd wāx̌t_δīs/aštōd nōw_δīs/nawad",
    "δīs-δīs/sad",
    u("-at "),
)
lat(
    "srh",
    I("ʔiw ðɔu arɔij tsavur pinz χejl ɯvd wɔxt njɛw"),
    I("ðɛs_at_ʔiw ðɛs_at_ðɔu ðɛs_at_arɔij ðɛs_at_tsavur ðɛs_at_pinz ðɛs_at_χejl ðɛs_at_ɯvd ðɛs_at_wɔxt ðɛs_at_njɛw"),
    I("ðɛs wist si t͡ʃal pind͡ʒu ɔltmiʃ yɛtmiʃ sɛksɛn tɔqsan").replace("ɛtmiš", "ɛtmiš"),
    I("sad"),
    u(" at "),
)
wu = "yiw buy truy tsəbɯr pandz šaδ hɯb hat naw"
lat(
    "wbl",
    "yiw/yi buy/bu truy/tru tsəbɯr pandz šaδ hɯb/ɯb hat/at naw",
    " ".join("δas-" + x for x in S(wu)),
    "δas bist/wist bist-ət-δas/si bu-bist/čil bu-bist-ət-δas/pinjo truy-bist truy-bist-ət-δas tsəbɯr-bist tsəbɯr-bist-ət-δas",
    "pandz-bist/sad",
    u("-ət-"),
    upto=29,
)
mu = S(I("ju lə çrai t͡ʃfiɾ pɔnd͡ʒ ɔxʂə ɔvdə ɔʃcʲə naw"))
lat(
    "mnj",
    " ".join(mu),
    " ".join("yu_u_" + x for x in mu),
    "da/sɛfr " + " ".join(x + "_u_sɛfr" for x in mu[1:]),
    "yu_u_lə_sɛfr",
    lambda t, x: t.replace("_u_sɛfr", "") + " u " + x,
)
lat(
    "ydg",
    I("ju loh ɕɪɾoːi t͡ɕiːɾ pãːɲt͡ɕ ʊχʂo avdo aht͡ɕo noːʊ"),
    I("lesju leslo lesɕʉɾoːi lesɕiːɾ lespãːɲt͡ɕ lesʊχʂo lesavdo lesaht͡ɕo lesnoːʊ"),
    I("les ʉsto ʉstʉles ləwist lʉwistʊles ɕʉɾoːjist ɕʉɾoːjistles t͡ɕiːɾwist t͡ɕiːɾwistʊles"),
    I("ɕoːɾ"),
    comp={
        21 + i: x
        for i, x in enumerate(
            S(I("ʉstʉju ʉstʉloh ʉstʉɕɪɾoːi ʉstʉt͡ɕiːɾ ʉstʉpãːɲt͡ɕ ʉstʉwɔχʂo ʉstʉwavdo ʉstʉwaht͡ɕo ʉstʉnoːʊ"))
        )
    },
)
lat(
    "oru",
    I("səh dioː r̥i t͡saːr pẽːd͡z ʃəh woː hãːʃt nəh"),
    I("sə̃dɜs dwaːs r̥æs t͡səres pand͡zeːs ʃwəles aweːs aʃteːs aneːs"),
    I("dɜs d͡ʒiːstu r̥iːstu t͡saːʃtu pəd͡zaːstu ʃostu/ʃwaiʃtu awai/awitu aʃtaiː aʃtaiː_wi_dɜs"),
    I("so"),
    lambda t, x: x + " wi " + t,
    upto=89,
    units=I("səh du r̥i t͡saːr pẽːd͡z ʃəh woː hãːʃt nəh"),
)
lat(
    "prc",
    "žū dī šī čōr pōnč xī hōt ōšt nō",
    "žūwōs dowās šidōs čadōs paes xodōs hatōs aštōs nams",
    "dōs γošt šos čhel penjā šīγoštak/šast šī_nīm_γoštak/haftād čōr_γoštak/haštād čōr_nīm_γoštak/navad",
    "sō",
    u(" o "),
    upto=59,
)
B = "https://lingweb.eva.mpg.de/channumerals/"
V = "https://en.wiktionary.org/wiki/Module:number_list/data/"
K = "https://github.com/unicode-org/cldr/blob/main/common/rbnf/"
w = lambda p: f"Windfuhr 2009, p. {p}"
ST = "Compounds above 29 are starred: built on the pattern the source shows for the twenties."
M = [
    (
        "ave",
        "Avestan",
        "",
        "ave-Avst",
        "rtl",
        48,
        w("84–86") + "; Emmerick 1992, pp. 300–336",
        "",
        "oo",
        "The Avestan script is my conversion from the transliteration. 11, 13, 14 and 16–19 are known only from ordinals. The tens from 30 to 90 are accusatives, the form that occurs in the texts. For 21–99 Emmerick gives the rule, ones + -ca “and” + tens, with 25 and 99 as examples; 33 and 75 are from Windfuhr. The rest are starred: I built them on that rule. Attested examples vary, with -ca on the ones alone or on both words.",
    ),
    (
        "peo",
        "Old Persian",
        "",
        "peo-Xpeo",
        "ltr",
        48,
        "Kent 1953, pp. 19, 69–70, 215; Emmerick 1992, pp. 301–332",
        "",
        "ot",
        "The inscriptions write numbers as figures, so the figure is the native form here. Unstarred figures are in Kent’s list of attested ones; the starred ones are composed from the same signs (1, 2, 10, 20, 100). Only “one” is ever spelled out, as accusative aivam. A word with an asterisk in front is reconstructed: 5, 8, 9 and 10 from Elamite spellings, 7 from an Aramaic title, 3 and 13 from Persian sizdah, 40 from Persian čehel, and 100 from the province name Θatagu. 20 and 30 are the forms used in compounds. The source has no word for the others.",
    ),
    (
        "pal",
        "Middle Persian",
        "Pārsīg",
        "pal-Latn",
        "ltr",
        48,
        w("211–212"),
        "",
        "ot",
        "Transcribed only: Pahlavi usually writes numbers as figures. The vowels of 30 and 40 are uncertain. The pattern is from šast ud hašt, 68; the other compounds are built on it.",
    ),
    (
        "xpr",
        "Parthian",
        "Pahlawānīg",
        "xpr-Latn",
        "ltr",
        48,
        w("211–212"),
        "",
        "ot",
        "Transcribed only. 13, 15, 30, 40 and 9 are reconstructed in the source. It gives 24 with the tens first and 25 with the ones first. The printed table is misaligned from 7 down, so 17–19, 70 and 90 are left blank.",
    ),
    (
        "sog",
        "Sogdian",
        "",
        "sog-Latn",
        "ltr",
        48,
        w("295"),
        "",
        "oo",
        "Transcribed only. 7, 8, 9 also have forms without -a. 49 is “one less fifty”. The source has no 13 and few compounds.",
    ),
    (
        "kho",
        "Khotanese",
        "hvatanau",
        "kho-Latn",
        "ltr",
        48,
        w("390"),
        "",
        "oo",
        "Old Khotanese, in transliterated Brahmi. Compounds are ones + *parah “beyond” + tens, built from the source’s table; 21, 25 and 37 are its own examples.",
    ),
    (
        "fa",
        "Persian",
        "فارسی",
        "fa-Arab",
        "rtl",
        0x6F0,
        "CLDR",
        K + "fa.xml",
        "ot",
        "The Latin is Wiktionary’s reading, of Iranian Persian. Dari spells 19 نزده.",
    ),
    (
        "tg",
        "Tajik",
        "тоҷикӣ",
        "tg-Cyrl",
        "ltr",
        48,
        "Wiktionary; " + w("445"),
        V + "tg",
        "ot",
        "0–19 and 100 from Wiktionary, and the tens and the pattern from Windfuhr. The compounds are spelled out by me.",
    ),
    (
        "bhh",
        "Bukhori",
        "buxorī",
        "bhh-Latn",
        "ltr",
        48,
        "Wiktionary",
        V + "bhh",
        "ot",
        "In the source’s Latin spelling. The variants are Hebrew loans. " + ST,
    ),
    (
        "jdt",
        "Juhuri",
        "",
        "jdt-Latn",
        "ltr",
        48,
        "Wiktionary",
        V + "jdt",
        "ot",
        "In the Latin alphabet of the source, where c is č and ç is j. " + ST,
    ),
    (
        "lrc",
        "Northern Luri",
        "لۊری شومالی",
        "lrc-Arab",
        "rtl",
        0x6F0,
        "CLDR",
        K + "lrc.xml",
        "ot",
        "The Latin is my reading of the vowelled spelling. CLDR has شٱصد for 60, which looks more like “600”; I left it as it is.",
    ),
    ("bqi", "Bakhtiari", "", "bqi-Latn", "ltr", 48, "Chan (Zolfaghari 2012)", B + "Bakhtiari.htm", "ot", ST),
    (
        "ku",
        "Kurmanji Kurdish",
        "Kurdî",
        "ku-Latn",
        "ltr",
        48,
        "CLDR",
        K + "ku.xml",
        "ot",
        "In Kurdish spelling: c is j, ç is č, ş is š, ê î û are long.",
    ),
    (
        "ckb",
        "Central Kurdish",
        "سۆرانی",
        "ckb-Arab",
        "rtl",
        0x660,
        w("603"),
        "",
        "ot",
        "The source is in transcription, so the Kurdish spelling is mine. The pattern bis u yek is from Chan’s Numeral Systems (Izadifar 2013). "
        + ST,
    ),
    ("hac", "Hawrami (Gurani)", "Hewramî", "hac-Latn", "ltr", 48, "Chan (Taher 2020)", B + "Gurani.htm", "ot", ST),
    (
        "zza",
        "Zazaki",
        "",
        "zza-Latn",
        "ltr",
        48,
        w("554"),
        "",
        "ot",
        "In the source’s transcription, not everyday Zazaki spelling. " + ST,
    ),
    ("glk", "Gilaki", "", "glk-Latn", "ltr", 48, "Chan (Esmailpour 2002)", B + "Gilaki.htm", "ot", ST),
    (
        "tly",
        "Talysh",
        "tolışə",
        "tly-Latn",
        "ltr",
        48,
        "Chan (Schulze 2002)",
        B + "Talysh.htm",
        "ot",
        "The source gives no compounds above 29.",
    ),
    (
        "bal",
        "Balochi",
        "بلۏچی",
        "bal-Arab",
        "rtl",
        0x6F0,
        w("658"),
        "",
        "ot",
        "The first variant of each number in a table that covers several dialects. The script is my spelling. Eastern Balochi counts by twenties above 50 (variants). "
        + ST,
    ),
    (
        "ps",
        "Pashto",
        "پښتو",
        "ps-Arab",
        "rtl",
        0x6F0,
        w("737") + "; Wiktionary",
        V + "ps",
        "oo",
        "The Latin is Windfuhr’s, with sh as š. The script for 1–20 and the tens is Wiktionary’s, and for the compounds my own, so they are starred.",
    ),
    (
        "os",
        "Ossetic (Iron)",
        "ирон",
        "os-Cyrl",
        "ltr",
        48,
        "Wiktionary; Chan (Ivanov 2002)",
        B + "Ossetic.htm",
        "ot",
        "The decimal count. Ossetic also counts by twenties, with the ones first. 20–90 are respelled in Cyrillic from the source’s Latin. Compounds above 22 are built on its pattern.",
    ),
    (
        "yai",
        "Yaghnobi",
        "yaγnobī",
        "yai-Latn",
        "ltr",
        48,
        "Chan (Bird 2006)",
        B + "Yaghnobi.htm",
        "ot",
        "From 11 up the words are Tajik. The source prints daʃ for 10; I read it as das, and pandʃoh for 50 as panjoh. "
        + ST,
    ),
    (
        "sgh",
        "Shughni",
        "xuγ̌nůn",
        "sgh-Latn",
        "ltr",
        48,
        w("797") + "; Chan (Davlatnazarov 1991)",
        B + "Shughni.htm",
        "tt",
        "The older native count, on tens alone; the Tajik loans that most speakers now use above 10 are variants. "
        + ST,
    ),
    (
        "srh",
        "Sarikoli",
        "",
        "srh-Latn",
        "ltr",
        48,
        "Chan (Arlund 2013)",
        B + "Sarikoli.htm",
        "tt",
        "60–90 are Uyghur loans. " + ST,
    ),
    (
        "wbl",
        "Wakhi",
        "x̌ikwor",
        "wbl-Latn",
        "ltr",
        48,
        w("833") + "; Chan (Li Bing 2019)",
        B + "Wakhi.htm",
        "tt",
        "Counts by twenties: 70 is three twenties and ten. I left 31–99 blank rather than guess how the ones attach.",
    ),
    (
        "mnj",
        "Munji",
        "",
        "mnj-Latn",
        "ltr",
        48,
        "Chan (Williamson 2012)",
        B + "Munji.htm",
        "tt",
        "Reads out the digits: 37 is “three and seven”, with sɛfr “zero” for a final 0. " + ST,
    ),
    (
        "ydg",
        "Yidgha",
        "",
        "ydg-Latn",
        "ltr",
        48,
        "Chan (Liljegren 2019)",
        B + "Yidgha.htm",
        "tt",
        "Counts by twenties. The source gives no compounds above 29.",
    ),
    (
        "oru",
        "Ormuri",
        "",
        "oru-Latn",
        "ltr",
        48,
        "Chan (Baart 1999)",
        B + "Ormuri.htm",
        "oo",
        "90 is eighty + ten, so I built nothing above 89. " + ST,
    ),
    (
        "prc",
        "Parachi",
        "Parāčī",
        "prc-Latn",
        "ltr",
        48,
        w("700"),
        "",
        "ot",
        "60–90 count by twenties: 70 is “three and a half twenties”. Persian loans for them (Chan, Coyle 2020) are variants. 31–59 are built on γošt o žū, 21.",
    ),
]
langs = [dict(zip("id name auto tag dir zero src url ord note".split(), m)) for m in M]
if __name__ == "__main__":
    rows = [L[m[0]][n] for m in M for n in sorted(L[m[0]])]
    assert set(L) == {m[0] for m in M}
    assert all(N(r[2]) == r[2] and N(r[3]) == r[3] and "_" not in r[2] + r[3] and r[2] for r in rows)
    assert not any(ord(c) < 32 or 0xE000 <= ord(c) < 0xF900 for r in rows for c in json.dumps(r, ensure_ascii=False))
    open("page/iranian.json", "w").write(
        "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]"
    )
    open("build/out/iranian.js", "w").write("[" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in langs) + "]")
    for m in M:
        l = m[0]
        same = m[3].endswith("Latn")
        print(
            "##",
            l,
            len(L[l]),
            " ".join(
                f"{n}:{L[l][n][3] if same else L[l][n][2] + '=' + L[l][n][3]}{'*' * L[l][n][5]}"
                for n in sorted(L[l])
                if n in (37, 72) or n < 24 or n % 10 == 0
            ),
        )
