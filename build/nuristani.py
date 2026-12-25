"""Nuristani -> page/nuristani.json"""

import json, unicodedata as U

N = lambda s: U.normalize("NFC", s)
S = str.split
L = {}


def put(l, n, x, f=0):
    v = [N(y.replace("_", " ")) for y in x.split("/")]
    assert n not in L.setdefault(l, {})
    L[l][n] = [l, n, v[0], v[0], "", f, [["", y, y] for y in dict.fromkeys(v[1:]) if y != v[0]]]


def lst(l, start, s):
    [put(l, start + i, x) for i, x in enumerate(S(s))]


def tens(l, s):
    [put(l, 40 + 10 * i, x) for i, x in enumerate(S(s))]


def build(l, link):
    "link[k]: the twenties as they stand before a lower number. 31-39 = 20 + 11..19 and so on; starred"
    for n in range(31, 100):
        if n not in L[l]:
            put(l, n, link[n // 20] + L[l][n % 20][2], 1)


lst("bsh", 1, "ɛw dʲu trɛ štwa puč ṣ̌u sut uṣṭ nu duc yænic dic tric štruc/štuṛic pcic/pčic ṣ̌ɛc stic ṣ̌ṭic nɛc wəcə")
lst("bsh", 21, " ".join("wəca_" + x for x in S("ɛw dʲu trɛ štwa puč ṣ̌u sut uṣṭ nu duc")))
tens("bsh", "dʲu_wəcə dʲu_wəca_duc trɛ_wəcə trɛ_wəca_duc štwa_wəcə štwa_wəca_duc puč_wəcə")
build("bsh", {1: "wəca ", 2: "dʲu wəca ", 3: "trɛ wəca ", 4: "štwa wəca "})
lst("xvi", 1, "ev dü tre što puc ṣ̌u sut uṣṭ nu duc iânic dic tric štrec pâcic ṣ̌ec sâtic âṣ̌ṭic nec vici")
lst("xvi", 21, " ".join("vicâ_" + x for x in S("ev dü tre što puc ṣ̌u sut uṣṭ nu duc")))
tens("xvi", "dü_vici dü_vicâ_duc tre_vici tre_vicâ_duc što_vici što_vicâ_duc pucci")
build("xvi", {1: "vicâ ", 2: "dü vicâ ", 3: "tre vicâ ", 4: "što vicâ "})
z = lambda a, b: " ".join(x + "/" + y for x, y in zip(S(a), S(b), strict=True))
lst(
    "wbk",
    1,
    z(
        "ew dü tre čatā ponč ṣ̌u sot oṣṭ nu doš yāš bāš trõš čadis pačiš ṣẽš satāš ṣṭaš ẽši wiši",
        "ek du tre čata puč ṣ̌u sot oṣ̌t nũ doš yɑš bɑš trũš čadẽš pačẽš ṣ̌əš satɑš eṣ̌tɑš ẽši viši",
    ),
)
lst(
    "wbk",
    21,
    z(
        " ".join("wiše_" + x for x in S("ew dü tre čatā ponč ṣ̌u sot oṣṭ nu doš")),
        " ".join("višiẽ_" + x for x in S("eke du tre čata puč ṣ̌u sot oṣ̌t nũ doše")),
    ),
)
tens(
    "wbk",
    z(
        "dü-wiši dü-wiše-doši tre-wiši tre-wiše-doši čatā-wiši čatā-wiše-doši ponč-wiši",
        "du_viši du_višiẽ_doše tre_viši tre_viši_doše čata_viši čata_viši_doše puč_viši/e_sava",
    ),
)
build("wbk", {1: "wiše ", 2: "dü-wiše-", 3: "tre-wiše-", 4: "čatā-wiše-"})
lst(
    "ask",
    1,
    z(
        "âč du tra câtâː põc ṣ̌o sot ōṣṭ no dos čanus bâs traus caudus pâcaus ṣ̌aṛus sâtâːs âṣ̌ṭâːs osã viši",
        "ač du trə cəta pʊñc šo sot ošṭ no dʊs čənɪs baɪs treɪs cudɪs pɐceɪs šoṛɪs sɐtaɪs ašṭaɪs vəsõ viši",
    ),
)
lst(
    "ask",
    21,
    z(
        " ".join("višiâ_" + x for x in S("âč du tra câtâː põc ṣ̌o sot ōṣṭ no dos")),
        " ".join("viša_" + x for x in S("ač du trə cəta pʊñc šo sot ošṭ no dʊs")),
    ),
)
tens(
    "ask",
    z(
        "du-viši du-višiâ-dos tra-viši tra-višiâ-dos câtâː-viši câtâː-višiâ-dos põc-viši",
        "duši duša_dʊs treši treša_dʊs cətaši cətaša_dʊs pʊñči",
    ),
)
build("ask", {1: "višiâ ", 2: "du-višiâ-", 3: "tra-višiâ-", 4: "câtâː-višiâ-"})
lst(
    "prn",
    1,
    "ɪ/ʊpün lü tči čpu wʊču wuṣ̌u/wuṣ̌ sətə/sət astə nʊ/nu ləzə/ləz jüz/jüzo/züz/züzu wüz/wüzo čəzə čplʊz wɪšlɪz wʊṣ̌ʊlc/ʊṣ̌ʊlz sɛtlɪz astliz/asliz/ašlis nālc/nālɪz ẓ̌u/zu wɪkyæž/ɪkyæɪž lüæž čšež/čež čɔež wʊčež wʊṣ̌ež/wʊṣ̌uež sətež āstež/astež nuež/nuwež ləẓ̌ʊwæž/lezæɪž ẓ̌uẓ̌wæž",
)
tens("prn", "lyɔgẓ̌ʊ/žɪbəze lejebüz/ledzebɪz čəčeg-zu/ščɔgzʊ ščɔgzʊalɛz čpagẓ̌ʊ/čpagzʊ čpagẓ̌ʊalɛz wučegẓ̌u/wučegzu")
lst("trm", 1, "yo du tre čātā põč")
B = "https://lingweb.eva.mpg.de/channumerals/"
BU = "The source gives 21–30 and the tens. 31–39 and the compounds above 40 are starred: I built them as twenties plus 1–19, the way the source’s own 30, 50, 70 and 90 are made."
M = [
    (
        "bsh",
        "Kati",
        "Kâta-vari",
        "Chan (Jan Mohammad 2002)",
        B + "Kati.htm",
        "ot",
        "Western Kati. Stress marks are left off. " + BU,
    ),
    (
        "xvi",
        "Kamviri",
        "Kâmviri",
        "Chan (Strand 1999)",
        B + "Kamviri.htm",
        "ot",
        "Closely related to Kati, and often counted as one language with it. Pitch accents are left off. " + BU,
    ),
    (
        "wbk",
        "Waigali",
        "Kalaṣa-alâ",
        "Chan (Degener 1999; Carrera 2018)",
        B + "Waigali.htm",
        "ot",
        "The main forms are Degener’s and the variants Carrera’s. Carrera confirms that 21–39 run as twenty plus 1–19. "
        + BU,
    ),
    (
        "ask",
        "Ashkun",
        "Saňu-viri",
        "Chan (Strand 1999; Coyle 2020)",
        B + "Ashkun.htm",
        "ot",
        "The main forms are Strand’s and the variants Coyle’s. âː is a long ə, and Strand’s č is retroflex. " + BU,
    ),
    (
        "prn",
        "Prasuni",
        "Vâsi-vari",
        "Chan (Degener 2013)",
        B + "Prasun.htm",
        "oo",
        "Here the ones come before the twenty, as in lüæž, 22. The source stops at 31 and then gives the tens. The compounds are too fused to extend by rule, so I left the rest blank.",
    ),
    (
        "trm",
        "Tregami",
        "",
        "Wiktionary (Swadesh list)",
        "https://en.wiktionary.org/wiki/Appendix:Nuristani_Swadesh_lists",
        "ot",
        "I found only 1–5.",
    ),
]
rows = [L[m[0]][n] for m in M for n in sorted(L[m[0]])]
assert all(N(r[2]) == r[2] and "_" not in json.dumps(r) and r[2] for r in rows)
open("page/nuristani.json", "w").write(
    "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]"
)
open("build/out/nuristani.js", "w").write(
    "["
    + ",\n".join(
        json.dumps(
            dict(id=i, name=n, auto=a, tag=i + "-Latn", dir="ltr", zero=48, src=s, url=u, ord=o, note=t),
            ensure_ascii=False,
        )
        for i, n, a, s, u, o, t in M
    )
    + "]"
)
for m in M:
    print(
        m[0],
        len(L[m[0]]),
        " ".join(
            f"{n}:{L[m[0]][n][2]}{'*' * L[m[0]][n][5]}"
            for n in sorted(L[m[0]])
            if n < 32 or n in (37, 45, 59, 72, 99) or n % 10 == 0
        ),
    )
