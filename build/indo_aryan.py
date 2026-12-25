"""Indo-Aryan: transliteration, hand readings and language list -> page/data.json"""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
wk = json.load(open("sources/wiktionary-indo-aryan.json"))
cl = json.load(open("sources/cldr-indo-aryan.json"))
kok = json.load(open("sources/konkani.json"))
CONS = dict(
    zip(
        range(0x15, 0x3A), "k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n ṉ p ph b bh m y r ṟ l ḷ ḻ v ś ṣ s h".split()
    )
)
VOW = {5: "a", 6: "ā", 7: "i", 8: "ī", 9: "u", 10: "ū", 11: "r̥", 0xF: "e", 0x10: "ai", 0x13: "o", 0x14: "au"}
SIGN = {0x3E: "ā", 0x3F: "i", 0x40: "ī", 0x41: "u", 0x42: "ū", 0x43: "r̥", 0x47: "e", 0x48: "ai", 0x4B: "o", 0x4C: "au"}
SI_C = dict(
    zip(
        "කගඟචජඤටඩණඬතදනඳපබමඹයරලවශෂසහළඛඝඡඨඪථධඵභ",
        "k g n̆g c j ñ ṭ ḍ ṇ n̆ḍ t d n n̆d p b m m̆b y r l v ś ṣ s h ḷ kh gh ch ṭh ḍh th dh ph bh".split(),
    )
)
SI_V = dict(zip("අආඇඈඉඊඋඌඑඒඔඕ", "a ā æ ǣ i ī u ū e ē o ō".split()))
SI_S = dict(zip("ාැෑිීුූෙේොෝ", "ā æ ǣ i ī u ū e ē o ō".split()))
STOP = {
    "k": "ṅ",
    "g": "ṅ",
    "c": "ñ",
    "j": "ñ",
    "ṭ": "ṇ",
    "ḍ": "ṇ",
    "t": "n",
    "d": "n",
    "p": "m",
    "b": "m",
    "m": "m",
    "n": "n",
}


def seg(w):
    out = []
    w = N(w)
    i = 0
    dbl = False  # tokens: [kind, text, inherent]
    for ch in w:
        o = ord(ch)
        b = (o - 0x900) & 0x7F if 0x900 <= o < 0xB80 else None
        if ch in " ":
            out.append(["S", " ", 0])
            continue
        if ch in "\u200c\u200d":
            continue
        if o in SIC:
            out += [["C", SIC[o], 0], ["V", "a", 1]]
            continue
        if o in SIV:
            out.append(["V", SIV[o], 0])
            continue
        if o in SIS:
            out[-1] = ["V", SIS[o], 0]
            continue
        if ch == "්":
            out.pop()
            continue
        if ch == "ං":
            out.append(["N", "ṁ", 0])
            continue
        if ch == "ੰ":
            out.append(["N", "ṁ", 0])
            continue
        if ch == "ੱ":
            dbl = True
            continue
        c = None
        if ch == "ৰ":
            c = "r"
        elif ch == "ৱ":
            c = "v"
        elif ch == "ऱ":
            c = "r"
        elif ch in "\u09df\u0b5f":
            c = "ẏ"
        elif ch in "\u09dc\u0b5c\u0a5c":
            c = "ṛ"
        elif b in CONS:
            c = CONS[b]
        if c:
            if ch == "ਵ":
                c = "v"
            if dbl:
                out.append(["C", c[0] if len(c) > 1 and c[-1] == "h" else c, 0])
                dbl = False
            out += [["C", c, 0], ["V", "a", 1]]
        elif b == 0x3C:
            p = out[-2][1]
            out[-2][1] = {"ḍ": "ṛ", "ḍh": "ṛh", "y": "ẏ", "ph": "f", "l": "ḷ", "j": "z", "s": "ś"}[p]
            if len(out) > 2 and out[-3][0] == "C" and out[-3][1] == p:
                out[-3][1] = out[-2][1]
        elif b in VOW:
            out.append(["V", VOW[b], 0])
        elif b in SIGN:
            assert out[-1][2], w
            out[-1] = ["V", SIGN[b], 0]
        elif b == 0x4D:
            assert out[-1][2], w
            out.pop()
        elif b == 1:
            out.append(["N", "m̐", 0])
        elif b == 2:
            out.append(["N", "ṁ", 0])
        elif b == 3:
            out.append(["C", "ḥ", 0])
        else:
            raise ValueError((w, hex(o)))
    return out


SIC = {ord(k): v for k, v in SI_C.items()}
SIV = {ord(k): v for k, v in SI_V.items()}
SIS = {ord(k): v for k, v in SI_S.items()}


def join(t):
    r = ""
    p = None
    for x in t:
        if p and p[0] == "V" == x[0] and p[1] == "a" and x[1] in ("i", "u"):
            r += ":"
        if p and p[0] == "C" == x[0] and x[1] == "h" and p[1] in "kgcjtdṭḍpb":
            r += ":"
        r += x[1]
        p = x
    return N(r)


def nas(v):
    return v[0] + "\u0303" if len(N(v)) == 1 else v[0] + v[1] + "\u0303"


def read(t, keepclu, keepfin):
    t = [x[:] for x in t]
    o = []
    for i, x in enumerate(t):
        if x[0] == "N":
            nx = t[i + 1] if i + 1 < len(t) else None
            v = o[-1]
            if x[1] == "ṁ" and nx and nx[0] == "C" and nx[1][0] in STOP and v[1] in ("a", "i", "u", "e"):
                o.append(["C", STOP[nx[1][0]], 0])
            else:
                v[1] = nas(v[1])
                v[2] = 0
        else:
            o.append(x)
    res = []
    words = [[]]
    for x in o:
        if x[0] == "S":
            words.append([])
        else:
            words[-1].append(x)
    for w in words:
        vs = sum(x[0] == "V" for x in w)
        if (
            vs > 1
            and w[-1][2]
            and not keepfin
            and not (len(w) > 2 and w[-3][0] == "C" and (keepclu or w[-2][1] in ("y", "v")))
        ):
            w.pop()
        j = 0
        while j < len(w) - 1:
            if w[j][2] and w[j + 1][0] == "V" and w[j + 1][1][0] in ("a", "ā", "ã", "ẽ"):
                del w[j]
            else:
                j += 1
        i = len(w) - 1
        while i > 1:
            if (
                w[i][2]
                and w[i - 1][0] == "C"
                and (
                    w[i - 2][0] == "V"
                    or (
                        i > 3
                        and w[i - 2][1] in ("n", "ñ")
                        and w[i - 1][1] in ("d", "dh", "c", "j")
                        and w[i - 3][0] == "V"
                    )
                )
                and i + 2 < len(w)
                and w[i + 1][0] == "C"
                and (w[i + 2][0] == "V" or (w[i + 2][1] in ("r", "y") and i + 3 < len(w) and w[i + 3][0] == "V"))
            ):
                del w[i]
            i -= 1
        res.append(join(w))
    return " ".join(res)


KEEPCLU = {"mr", "ne", "bn", "as", "kok"}
NODEL = {"sa", "or", "si"}


def tr(w, l, n):
    t = seg(w)
    s = join(t)
    if l == "si":
        return s, s
    if l in ("sa", "or"):
        return s, s
    if l == "as" and 11 <= n <= 18:
        return s, s
    r = read(t, l in KEEPCLU, l == "ne" and 11 <= n <= 18).replace("ṭhṭh", "ṭṭh")
    return {"ogṇapcās": "ogaṇpacās", N("ogṇaẽsī"): N("ogaṇẽsī")}.get(r, r), s


L = {}


def put(l, n, native, rd=None, st=None, flag=0, alts=()):
    L.setdefault(l, {})[n] = dict(w=native, r=rd, s=st or rd, f=flag, a=list(alts))


clean = lambda v: N(re.sub("<.*?>", "", v).strip())
BAD = {"caudha", "ਛਿਾਨ੍ਹਵੇਂ", "ଚଉରାଁଲବେ"}


def alts(l, n, main):
    r = []
    for v in map(clean, wk.get(l, {}).get(str(n), [])):
        if v != main and v not in BAD and v not in [a[0] for a in r]:
            r.append([v, *tr(v, l, n)])
    return r


for l in "hi pa bn gu mr ne or".split():
    for n in range(101):
        w = cl[l][str(n)]
        put(l, n, w, *tr(w, l, n), alts=alts(l, n, w))
for n in range(101):
    a = [clean(x) for x in wk["as"][str(n)]]
    put("as", n, a[0], *tr(a[0], "as", n), alts=alts("as", n, a[0]))
    if str(n) in wk["doi"]:
        w = wk["doi"][str(n)][0]
        put("doi", n, w, *tr(w, "doi", n))
    if str(n) in kok:
        w = kok[str(n)].split(" (")[0]
        put("kok", n, w, *tr(w, "kok", n), alts=[["अकरा", "akrā", "akarā"]] if n == 11 else [])
# Sanskrit
for k, v in json.load(open("sources/wiktionary-sanskrit.json")).items():
    n = int(k)
    v = [N(x) for x in v]
    put("sa", n, v[0], *tr(v[0], "sa", n), alts=[[x, *tr(x, "sa", n)] for x in v[1:]])
# hand romanisations
g = lambda s: [N(x.replace("_", " ")) for x in s.split()]
hr = [L["hi"][n]["r"] for n in range(101)]
for n, v in {
    0: "sifar",
    6: "cha",
    23: "teīs",
    44: "cavālīs",
    54: "cavvan",
    64: "caũsaṭh",
    79: "unyāsī",
    90: "navve",
    91: "ikyānve",
    92: "bānve",
    93: "tirānve",
    94: "caurānve",
    95: "pacānve",
    96: "chiyānve",
    97: "sattānve",
    98: "aṭṭhānve",
    99: "ninnānve",
}.items():
    hr[n] = N(v)
R = {
    "ur": hr,
    "pnb": g(
        "sifar ikk do tinn cār panj che satt aṭṭh naũ das gyārah bārah terah caudah pandrah solah satārah aṭhārah unnīh vīh ikkīh bāīh teīh cauvīh panjīh chabbīh satāīh aṭhāīh uṇattīh tīh ikattīh battīh tetīh cautīh paĩtīh chattīh saĩtīh aṭhattīh uṇtālīh cālīh iktālīh bātālīh traitālīh cautālīh paĩtālīh chatālīh saĩtālīh aṭhtālīh uṇanjāh panjāh ikvanjāh bāvanjāh trivanjāh cauvanjāh pacvanjāh chapanjāh satvanjāh aṭhvanjāh uṇāhaṭh saṭṭh ikāhaṭh bāhaṭh tihaṭh cauhaṭh paĩhaṭh chyāhaṭh satāhaṭh aṭhāhaṭh uṇhattar sattar ik:hattar bāhattar tihattar cauhattar paj:hattar chihattar sat:hattar aṭhhattar uṇāsī assī ikyāsī byāsī tryāsī caurāsī pacāsī chyāsī satāsī aṭhāsī uṇānve navve ikānve bānve tryānve caurānve pacānve chyānve satānve aṭhānve naṛnave sau"
    ),
    "skr": g(
        "sifar hik d̤ū tarāe cār panj chī̃ sat aṭh naũ d̤ah yārhā̃ b̤ārhā̃ terhā̃ caud̤ā̃ pandhrā̃ solhā̃ satārhā̃ aṭhārhā̃ unvīh vīh ikkī b̤āvī trevī cavvī panjī chab̤b̤ī satāvī aṭhāvī unattī trīh ikattī b̤attī taĩtī caũtī paĩtī chattī saĩtī aṭhattī untālī cālīh iktālī b̤itālī tirtālī cutālī pintālī chitālī santālī aṭhtālī unanjhā panjhā ikvanjhā b̤avanjhā tirvanjhā curanjhā pacvanjhā chivanjhā satvanjhā aṭhvanjhā unaiṭh saṭh ikaiṭh b̤iaiṭh tiraiṭh caũṭh paĩṭh chiaiṭh sataiṭh aṭhaiṭh unhattar sattar ik:hattar b̤ahattar tihattar cuhattar panjhattar chihattar satattar aṭhattar unāsī assī ikānsī b̤iyānsī tiryānsī curānsī panj̈ānsī chiyānsī satānsī aṭhānsī unānve navve ikānve b̤iyānve tirānve curānve pacānve chiyānve satānve aṭhānve niṛānve sau"
    ),
    "sd": g(
        "b̤uṛī hiku b̤a ṭī cāri panja chaha sata aṭha nava d̤aha yārahan b̤ārahan terahan cod̤ahan pandrahan sorahan satrahan arṛahan uṇīha vīha ekīha b̤āvīha ṭevīha covīha panjvīha chavīha satāvīha aṭhāvīha uṇṭīha ṭīha ekṭīha b̤aṭīha ṭeṭīha coṭīha panjṭīha chaṭīha sataṭīha aṭhaṭīha āṇtālīha cālīha ektālīha b̤āetālīha ṭetālīha coetālīha panjetālīha chāetālīha satetālīha aṭhetālīha uṇvanjāha panjāha ekvanjāha b̤āvanjāha ṭevanjāha covanjāha panjvanjāha chāvanjāha satvanjāha aṭhvanjāha uṇhaṭhi saṭhi ekahaṭhi b̤āhaṭhi ṭehaṭhi cohaṭhi panjahaṭhi chāhaṭhi satahaṭhi aṭhahaṭhi uṇhatari satari ekahatari b̤āhatari ṭehatari cohatari panjahatari chāhatari satahatari aṭhahatari uṇāsī asī ekāsī b̤iyāsī ṭiyāsī corāsī panjāsī chahāsī satāsī aṭhāsī uṇānave nave ekānave b̤iyānave ṭiānave corānave panjānave chahānave satānave aṭhānave navānave sau"
    ),
}
ks = g(
    "sifar akh zɨ trʸe tsōr pāntsh śe sath ə̄ṭh nav dəh kah bah truvāh tsodāh pandāh śurāh sadāh arɨdāh kunɨ_vuh vuh akɨ_vuh zɨtōvuh trʸɔvuh tsɔvuh pɨntsɨh śatɨ_vuh satōvuh aṭhōvuh kunɨ_trɨh trɨh"
)
A = ["akɨ ", "doyi ", "teyi ", "tsoyi ", "pə̄ntsɨ ", "śeyi ", "satɨ ", "arɨ"]
B = ["akɨ ", "du", "tru", "tsu", "pə̄ntsɨ ", "śu", "satɨ ", "arɨ"]
ks += (
    [a + "trɨh" for a in A]
    + ["kunɨ tə̄jih", "tsatjih"]
    + [a + "tə̄jih" for a in A]
    + ["kunɨ vanzāh", "pantsāh"]
    + [a + "vanzāh" for a in B]
    + ["kunɨ hə̄ṭh", "śeṭh"]
    + [a + "hə̄ṭh" for a in B]
    + ["kunɨ satath", "satath"]
    + [a + "satath" for a in B]
    + ["kunɨ śīth", "śīth"]
    + [a + "śīth" for a in A[:2] + ["trʸeyi "] + A[3:]]
    + ["kunɨ namath", "namath"]
    + [a + "namath" for a in B]
    + ["namɨ namath", "hath"]
)
ks[62] = "du hə̄ṭh"
R["ks"] = [N(x) for x in ks]
for l, r in R.items():
    assert len(r) == 101, (l, len(r))
    for n in range(101):
        v = [clean(x) for x in wk[l][str(n)]]
        w = cl["ur"][str(n)] if l == "ur" else v[0]
        sk = lambda x: re.sub("[\u064b-\u0658\u0670]", "", x)
        al = [x for x in v if (sk(x) != sk(w) if l == "ur" else x != w)]
        put(
            l,
            n,
            w,
            r[n],
            flag=2 if l == "sd" and (31 <= n < 100 and n % 10 or False) else 0,
            alts=[[x, "", ""] for x in al],
        )
# Sinhala
siu = "එක දෙක තුන හතර පහ හය හත අට නමය".split()
si = dict(
    enumerate(
        ["බින්දු"] + siu + "දහය එකොළහ දොළහ".split() + ["දහ තුන", "දාහතර", "පහළොව", "දාසය", "දාහත", "දහ අට", "දහ නමය", "විස්ස"]
    )
)
wsi = wk["si"]
tens = {
    2: ("විස්ස", "විසි"),
    3: ("තිහ", "තිස්"),
    4: ("හතළිහ", "හතළිස්"),
    5: ("පනහ", "පනස්"),
    6: ("හැට", "හැට"),
    7: ("හැත්තෑව", "හැත්තෑ"),
    8: ("අසූව", "අසූ"),
    9: ("අනූව", "අනූ"),
}
for t, (full, st) in tens.items():
    si[t * 10] = full
    for u in range(1, 10):
        si[t * 10 + u] = st + " " + siu[u - 1]
si[100] = "සීය"
for n, w in si.items():
    put(
        "si",
        n,
        w,
        *tr(w, "si", n),
        flag=1 if n > 31 and n % 10 > 1 else 0,
        alts=[[x, *tr(x, "si", n)] for x in map(clean, wsi.get(str(n), [])) if x != w],
    )
# Dhivehi
dl = "sumeh ekeh dheyh thineh hathareh faheh haeh hatheh asheh nuvaeh dhihaeh egaara baara theyra saadha fanara soalha sathaara ashaara navaara vihi ekaavees baavees theyvees sauvees fansavees sabbees hathaavees ashaavees onathirees thirees".split()
dt = "ސުމެއް އެކެއް ދޭއް ތިނެއް ހަތަރެއް ފަހެއް ހައެއް ހަތެއް އަށެއް ނުވައެއް ދިހައެއް އެގާރަ ބާރަ ތޭރަ ސާދަ ފަނަރަ ސޯޅަ ސަތާރަ އަށާރަ ނަވާރަ ވިހި އެކާވީސް ބާވީސް ތޭވީސް ސައުވީސް ފަންސަވީސް ސައްބީސް ހަތާވީސް އަށާވީސް އޮނަތިރީސް ތިރީސް".split()
assert len(dl) == len(dt) == 31
T = {
    3: ("thirees", "ތިރީސް"),
    4: ("saalhees", "ސާޅީސް"),
    5: ("fansaas", "ފަންސާސް"),
    6: ("fasdholhas", "ފަސްދޮޅަސް"),
    7: ("haiydhiha", "ހަތްދިހަ"),
    8: ("addiha", "އައްޑިހަ"),
    9: ("nuvadhiha", "ނުވަދިހަ"),
}
old = {int(k): v for k, v in json.load(open("sources/dhivehi-older.json")).items()}
for n in range(31):
    put("dv", n, dt[n], dl[n], flag=3 if n == 0 else 0)
for t, (a, b) in T.items():
    put("dv", t * 10, b, a, alts=[["", old[t * 10], old[t * 10]]] if t >= 6 else [])
    for u in range(1, 10):
        put("dv", t * 10 + u, b + " " + dt[u], a + " " + dl[u], flag=1, alts=[["", old[t * 10 + u], old[t * 10 + u]]])
put("dv", 100, "ސަތޭކަ", "satheyka")
# Pali
pi = "suñña;eka;dve;tayo;cattāro;pañca;cha;satta;aṭṭha;nava;dasa;ekārasa/ekādasa;bārasa/dvārasa;terasa/tedasa/telasa;catuddasa/cuddasa/coddasa;paṇṇarasa/pañcadasa/pannarasa;soḷasa/sorasa;sattadasa/sattarasa;aṭṭhādasa/aṭṭhārasa;ekūnavīsati/ekūnavīsaṁ;vīsati/vīsaṁ;ekavīsati/ekavīsaṁ;dvāvīsati;tevīsati;catuvīsati;pañcavīsati;chabbīsati;sattavīsati/sattabīsati;aṭṭhavīsaṁ;ekūnatiṁsati/ekūnatiṁsaṁ;tiṁsati/tiṁsaṁ;ekatiṁsati;dvattiṁsati".split(
    ";"
)
P = dict(enumerate(pi))
P.update(
    {
        40: "cattālīsaṁ/cattārīsaṁ",
        50: "paññāsa/paññāsaṁ",
        60: "saṭṭhi",
        70: "sattati",
        80: "asīti",
        90: "navuti",
        100: "sataṁ",
    }
)


def deva(x):  # Pali -> Devanagari, own mapping, checked by round trip
    x = N(x)
    C = {v: chr(0x900 + k) for k, v in CONS.items()}
    out = ""
    i = 0
    pc = False
    V = {"a": "", "ā": "ा", "i": "ि", "ī": "ी", "u": "ु", "ū": "ू", "e": "े", "o": "ो"}
    I = {"a": "अ", "ā": "आ", "i": "इ", "ī": "ई", "u": "उ", "ū": "ऊ", "e": "ए", "o": "ओ"}
    while i < len(x):
        if x[i : i + 2] in C:
            c = x[i : i + 2]
        elif x[i] in C:
            c = x[i]
        else:
            c = None
        if c:
            out += ("्" if pc else "") + C[c]
            pc = True
            i += len(c)
        elif x[i] == "ṁ":
            out += "ं"
            pc = False
            i += 1
        else:
            out += V[x[i]] if pc else I[x[i]]
            pc = False
            i += 1
    assert join(seg(out)) == x, (x, out, join(seg(out)))
    return out


for n, w in P.items():
    a = w.split("/")
    put("pi", n, deva(a[0]), a[0], alts=[[deva(x), x, x] for x in a[1:]])
for n, v in wk["rom"].items():
    put("rom", int(n), v[0], v[0], alts=[[x, x, x] for x in v[1:]])
W = "https://en.wiktionary.org/wiki/Module:number_list/data/"
C = "https://github.com/unicode-org/cldr/blob/main/common/rbnf/"
# id, name, autonym, branch, bcp47, dir, digit zero, source label, url, note
M = [
    (
        "sa",
        "Sanskrit",
        "संस्कृतम्",
        "Old and Middle",
        "sa-Deva",
        "ltr",
        0x966,
        "Wiktionary",
        W + "sa",
        "Stem forms. 19, 29 … 99 also have “one less than” forms, listed as variants.",
    ),
    (
        "pi",
        "Pali",
        "पालि",
        "Old and Middle",
        "pi-Deva",
        "ltr",
        0x966,
        "Duroiselle 2007, §251 (pp. 42–43)",
        "",
        "The grammar lists 0–32 and the tens only, and gives no zero; “suñña” is from Wiktionary. Devanagari is converted from its Latin text.",
    ),
    (
        "ks",
        "Kashmiri",
        "کٲشُر",
        "Northwest",
        "ks-Arab",
        "rtl",
        0x6F0,
        "Wiktionary",
        W + "ks",
        "Broad romanisation: ɨ ə̄ ɔ for the central and open vowels, ʸ for palatalisation, ts for ژ.",
    ),
    (
        "sd",
        "Sindhi",
        "سنڌي",
        "Northwest",
        "sd-Arab",
        "rtl",
        0x660,
        "Wiktionary",
        W + "sd",
        "The source leaves vowels unmarked from 31 up, apart from the tens, so the vowels in those romanisations are my reading.",
    ),
    ("skr", "Saraiki", "سرائیکی", "Northwest", "skr-Arab", "rtl", 0x6F0, "Wiktionary", W + "skr", ""),
    ("pnb", "Punjabi (Shahmukhi)", "پنجابی", "Northwest", "pnb-Arab", "rtl", 0x6F0, "Wiktionary", W + "pnb", ""),
    (
        "pa",
        "Punjabi (Gurmukhi)",
        "ਪੰਜਾਬੀ",
        "Northwest",
        "pa-Guru",
        "ltr",
        0xA66,
        "CLDR",
        C + "pa.xml",
        "77 is spelled ਸਤੱਤਰ੍ਹ in CLDR; Wiktionary has ਸਤੱਤਰ.",
    ),
    (
        "doi",
        "Dogri",
        "डोगरी",
        "Northwest",
        "doi-Deva",
        "ltr",
        0x966,
        "Wiktionary",
        W + "doi",
        "The source stops at 50 and has no zero.",
    ),
    (
        "ne",
        "Nepali",
        "नेपाली",
        "North",
        "ne-Deva",
        "ltr",
        0x966,
        "CLDR",
        C + "ne.xml",
        "CLDR has short i in the twenties to forties (बिस); the older spelling with long ī is a variant.",
    ),
    ("hi", "Hindi", "हिन्दी", "Central", "hi-Deva", "ltr", 0x966, "CLDR", C + "hi.xml", ""),
    ("ur", "Urdu", "اردو", "Central", "ur-Arab", "rtl", 0x6F0, "CLDR", C + "ur.xml", ""),
    ("gu", "Gujarati", "ગુજરાતી", "West and South", "gu-Gujr", "ltr", 0xAE6, "CLDR", C + "gu.xml", ""),
    ("mr", "Marathi", "मराठी", "West and South", "mr-Deva", "ltr", 0x966, "CLDR", C + "mr.xml", ""),
    (
        "kok",
        "Konkani",
        "कोंकणी",
        "West and South",
        "kok-Deva",
        "ltr",
        0x966,
        "Dhyas Konkani",
        "https://dhyaskonkani.com/",
        "One website list, not cross-checked. It has no zero.",
    ),
    ("bn", "Bengali", "বাংলা", "East", "bn-Beng", "ltr", 0x9E6, "CLDR", C + "bn.xml", ""),
    (
        "as",
        "Assamese",
        "অসমীয়া",
        "East",
        "as-Beng",
        "ltr",
        0x9E6,
        "Wiktionary",
        W + "as",
        "Transliterated by letter: ছ is written ch but said s, and শ ষ স are said x.",
    ),
    (
        "or",
        "Odia",
        "ଓଡ଼ିଆ",
        "East",
        "or-Orya",
        "ltr",
        0xB66,
        "CLDR",
        C + "or.xml",
        "CLDR’s forms are more regular than Wiktionary’s, which are listed as variants.",
    ),
    (
        "si",
        "Sinhala",
        "සිංහල",
        "Islands",
        "si-Sinh",
        "ltr",
        0xDE6,
        "Wikivoyage",
        "https://en.wikivoyage.org/wiki/Sinhala_phrasebook#Numbers",
        "Starred forms, and 24–29, are built on the pattern the source shows for 21–23, 31, 41 … 91.",
    ),
    (
        "dv",
        "Dhivehi",
        "ދިވެހި",
        "Islands",
        "dv-Thaa",
        "rtl",
        0x30,
        "Chan, Numeral Systems",
        "https://lingweb.eva.mpg.de/channumerals/Maldivian.htm",
        "Malé Latin. The source is romanised only, so the Thaana is my conversion. Starred forms are the modern “ten + unit” type; the older inherited forms are variants, in the spelling of a learners’ blog.",
    ),
    (
        "rom",
        "Romani",
        "Romani ćhib",
        "Europe",
        "rom-Latn",
        "ltr",
        0x30,
        "Wiktionary",
        W + "rom",
        "Written in Latin script. The source lists 1–23 and the tens.",
    ),
]
langs = [dict(zip("id name auto branch tag dir zero src url note".split(), m)) for m in M]
rows = []
for m in M:
    d = L[m[0]]
    for n in range(101):
        x = d.get(n)
        if x:
            rows.append(
                [
                    m[0],
                    n,
                    x["w"],
                    x["r"],
                    x["s"] if x["s"] != x["r"] else "",
                    1 if x["f"] in (1,) else 2 if x["f"] in (2, 3) else 0,
                    x["a"],
                ]
            )
open("page/data.json", "w").write(
    "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]"
)
open("build/out/indo-aryan.js", "w").write(
    json.dumps(langs, ensure_ascii=False, indent=0).replace("\n", "").replace("}, {", "},\n{")
)
print(len(rows))
