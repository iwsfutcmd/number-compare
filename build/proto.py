"""Reconstructed languages. Runs after the family builds: writes page/indo-european.json and build/out/indo-european.js,
and puts the other proto-languages first in their family's files. Every word carries the asterisk of a reconstruction."""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s)
WIKT = json.load(open("sources/wiktionary-proto.json"))
KEYS = [*range(1, 10), *range(10, 101, 10)]
L = {}


def put(l, n, *forms, star=0):
    f = list(dict.fromkeys(N("*" + w.lstrip("*")) for w in forms))
    L.setdefault(l, {})[n] = [l, n, f[0], f[0], "", star, [[w, w, w] for w in f[1:]]]


def words(l, text):
    """ "one ... ten twenty ... hundred", variants after |, _ for a space and - for a gap; may stop early"""
    for n, w in zip(KEYS, text.split()):
        if w != "-":
            put(l, n, *(x.replace("_", " ") for x in w.split("|")))


for l, d in WIKT.items():
    for n, f in d.items():
        put(l, int(n), *f)


def also(l, n, *more):
    put(l, n, *(L[l][n][2:3] + [v[0] for v in L[l][n][6]] if n in L[l] else ()), *more)


# ---- Indo-European --------------------------------------------------------------------------------------
words(
    "ine-beekes",
    "Hoi(H)nos duoh₁ treies kʷetuōr penkʷe (s)uéks séptm h₃eḱteh₃ (h₁)néun déḱmt duidḱmti trih₂dḱomth₂ "
    "kʷeturdḱomth₂ penkʷedḱomth₂ ueksdḱomth₂ septmdḱomth₂ h₃eḱth₃dḱomth₂ h₁neundḱomth₂ dḱmtóm",
)
for n in range(40, 100, 10):  # the table gives the first half, with a hyphen
    L["ine-beekes"][n][5] = 1
words(
    "ine-ringe",
    "sḗm|óynos dwóh₁|dwó tréyes kʷetwóres pénkʷe swéḱs septḿ̥ oḱtṓw (h₁)néwn̥ déḱm̥d wī́ḱm̥tih₁ - - - - - - - ḱm̥tóm",
)
words("ine-ana-pro", "- - trḗs gʷetʷóres - - septam - ʔnū́n")
also("ine-toc-pro", 30, "täryākā")
also("cel-pro", 90, "nounākonts")
also("gem-pro", 14, "feþurtehun")
also("gem-pro", 80, "ahtō(tē)hundą")
words("iir-nur-pro", "eka dū tre čatwāra panča ṣowa satta actā̆ no daca wī̆cati")
# Comrie's Common Slavonic: the dual, the plural and, from 50 up, the genitive plural of ten
ONES = "edinъ dъva trьje četyre pętь šestь sedmь osmь devętь desętь".split()
for n, w in enumerate(ONES, 1):
    put("sla-pro", n, w)
    if n < 10:
        put("sla-pro", 10 + n, w + " na desęte")
        if n > 1:
            put("sla-pro", 10 * n, w + " " + ("desęti" if n == 2 else "desęte" if n < 5 else "desętъ"))
also("sla-pro", 90, "devę(t)nosъto")

# ---- Dravidian, Semitic, Turkic -------------------------------------------------------------------------
L["dra-pro"] = {}
words(
    "dra-pro",
    "on-ṯu|ōr ir-aṇ-ṭu|īr mū-nṯu|muH- nāl|nāl-nk(k)V|nān-k(k)V cay-m-tu cāṯ-u ēẓ|eẓ-V eṇ-ṭṭu toḷ|toṇ paH-tu - - - - - - - - nūṯ",
)
also("sem-pro", 2, "ṯin(ā)-")
also("sem-pro", 5, "ḫamiš-")
for n in (8, 9, 30, 60, 70, 80, 90, 100):  # the module's other forms only write r₂ and l₂ differently
    L["trk-pro"][n][6] = []
for n in (80, 90):
    put("trk-pro", n, L["trk-pro"][n][2].replace("-", " "))
put("trk-pro", 70, "yẹtmil₂")
words(
    "trk-cmn-pro",
    "biːr|bīr ekːi|eki üč töːrt|tȫrt bäːš|bēš altï|altï̄ yetːi|yeti säkːịz toḳːụz oːn yegirmi (h)otːụz ḳïr(ï)ḳ älːig "
    "altmịš|altmïš yetmịš säkịz_oːn tokụz_oːn yüːz",
)

# ---- languages -------------------------------------------------------------------------------------------
M = "https://en.wiktionary.org/wiki/Module:number_list/data/"
C = "https://en.wiktionary.org/wiki/Category:"


def lang(id, name, tag, src, url="", note="", ord="ot"):
    return dict(id=id, name=name, auto="", tag=tag, dir="ltr", zero=48, src=src, url=url, ord=ord, note=note)


def wikt(id, name, tag, note="", ord="ot"):
    return lang(id, name, tag, "Wiktionary", M + id, note, ord)


FAMILIES = {
    "indo-european": [
        wikt(
            "ine-pro",
            "Proto-Indo-European",
            "ine-Latn-x-proto",
            "The version Wiktionary builds its etymologies on. There were two words for “one”: *h₁óynos gave Latin ūnus and English one, and *sḗm gave Greek heîs. The other two columns are the same language as two textbooks reconstruct it.",
            "oo",
        ),
        lang(
            "ine-beekes",
            "Proto-Indo-European (Beekes)",
            "ine-Latn-x-proto-beekes",
            "Beekes 2011, p. 238",
            "",
            "In the book’s own notation, which writes u and i for w and y, and mostly leaves syllabic consonants unmarked. The table gives 40–90 as a first half with a hyphen, and the starred words add the ending of its 30.",
            "oo",
        ),
        lang(
            "ine-ringe",
            "Proto-Indo-European (Ringe)",
            "ine-Latn-x-proto-ringe",
            "Ringe 2017, pp. 66–68",
            "",
            "The masculine forms. Ringe takes *sḗm as the basic word for “one”, and *óynos as “single”. The higher tens are said to end in *dḱṓmd, but no whole word is given.",
            "oo",
        ),
        wikt(
            "iir-pro",
            "Proto-Indo-Iranian",
            "iir-Latn-x-proto",
            "The ancestor of the Indo-Aryan, Iranian and Nuristani tabs. ć and č are two different sounds, and H is a laryngeal, a throat consonant that the daughters mostly lost.",
            "oo",
        ),
        wikt(
            "ine-bsl-pro",
            "Proto-Balto-Slavic",
            "ine-Latn-x-proto-bsl",
            "The ancestor of the Baltic and Slavic tabs. ˀ marks a glottal catch in the syllable.",
        ),
    ],
    "iranian": [
        wikt(
            "ira-pro",
            "Proto-Iranian",
            "ira-Latn-x-proto",
            "c is a “ts”. The source has no word for 30, 70, 80, 90 or 100, and of the compounds only 11.",
            "oo",
        )
    ],
    "nuristani": [
        lang(
            "iir-nur-pro",
            "Proto-Nuristani",
            "iir-Latn-x-proto-nur",
            "Wiktionary",
            C + "Proto-Nuristani_numerals",
            "The least certain list here. It rests largely on Strand’s lexicon of today’s languages, and Wiktionary’s editors have proposed deleting the entries for 8 and 20. *ṣowa is probably a loan from Indo-Aryan.",
        )
    ],
    "tocharian": [
        wikt(
            "ine-toc-pro",
            "Proto-Tocharian",
            "ine-Latn-x-proto-toc",
            "ä is a short central vowel. The source has no word for 7. 30 is from its Proto-Indo-European entry.",
            "tt",
        )
    ],
    "anatolian": [
        lang(
            "ine-ana-pro",
            "Proto-Anatolian",
            "ine-Latn-x-proto-ana",
            "Wiktionary, Proto-Indo-European entries",
            C + "Proto-Indo-European_numerals",
            "Only these four have been reconstructed there. 4 rests on a Lycian word alone: Hittite and Luwian have an unrelated one, mēyawas in Hittite, and Ringe 2017 (p. 67) thinks that leaves the original word for 4 open.",
        )
    ],
    "greek": [
        wikt(
            "grk-pro",
            "Proto-Hellenic",
            "grk-Latn-x-proto",
            "ə is the vowel that became Greek a, from an older syllabic n or m.",
            "oo",
        )
    ],
    "albanian": [wikt("sqj-pro", "Proto-Albanian", "sqj-Latn-x-proto", "The source stops at 20.")],
    "slavic": [
        lang(
            "sla-pro",
            "Proto-Slavic",
            "sla-Latn-x-proto",
            "Wiktionary; Comrie in Gvozdanović 1992, pp. 764, 774",
            M + "sla-pro",
            "ь and ъ are the two very short vowels. The teens are “one on ten”. The tens are Comrie’s: 20 has “ten” in the dual, 30 and 40 in the plural, and 50–90 in the genitive plural. Wiktionary’s list ends most of them all in desęte. No compounds above 20 are given.",
        )
    ],
    "germanic": [
        wikt(
            "gem-pro",
            "Proto-Germanic",
            "gem-Latn-x-proto",
            "þ is the “th” of thing. The tens up to 60 are phrases, “two decades” and so on, and those above are single words. Ringe 2017 (p. 320) agrees except for the variants of 14 and 80, but has no zero, and doubts the endings of 11 and 12.",
        ),
        wikt(
            "gmw-pro",
            "Proto-West Germanic",
            "gmw-Latn-x-proto",
            "The ancestor of English, Frisian, Dutch and German. ʀ is an r-like sound from older z. The source has no word for 16–20 or 60.",
        ),
    ],
    "celtic": [
        wikt(
            "cel-pro",
            "Proto-Celtic",
            "cel-Latn-x-proto",
            "V in 40 is a vowel that can’t be recovered. The two words for 90 are from different pages of the source.",
        ),
        wikt(
            "cel-bry-pro",
            "Proto-Brythonic",
            "cel-Latn-x-proto-bry",
            "The ancestor of Welsh, Cornish and Breton. 2, 3 and 4 have a feminine form, shown second. The source has no teens, and no tens but 20.",
        ),
    ],
    "italic": [
        wikt(
            "itc-pro",
            "Proto-Italic",
            "itc-Latn-x-proto",
            "The ancestor of Latin, Oscan and Umbrian. The source has no word for 30–80.",
        )
    ],
    "dravidian": [
        lang(
            "dra-pro",
            "Proto-Dravidian",
            "dra-Latn-x-proto",
            "Krishnamurti 2003, pp. 260–266",
            M + "dra-pro",
            "The forms used for counting things. Hyphens divide the root from its endings. H is a laryngeal, a throat consonant, and V is any vowel. For 1–3 the variants are the forms used before a noun. 9 is known only as such a form.",
        )
    ],
    "semitic": [
        lang(
            "sem-pro",
            "Proto-Semitic",
            "sem-Latn-x-proto",
            "Wiktionary; Huehnergard 2019, p. 61",
            M + "sem-pro",
            "Stems without an ending, in the form used with feminine nouns. Huehnergard has the variants of 2 and 5. 20 was the dual of ten. The daughters disagree on whether 30–90 were duals or plurals of 3–9, so no forms are given.",
        )
    ],
    "turkic": [
        wikt(
            "trk-pro",
            "Proto-Turkic",
            "trk-Latn-x-proto",
            "The ancestor of all the languages here, Chuvash included. r₂ and l₂, also written ŕ and ĺ, are the sounds that came out as r and l in Chuvash but z and š everywhere else. For 60 and 70 the Siberian languages point to *altï ōn and *yẹti ōn, “six tens” and “seven tens”. The e, a closer vowel than ä, is disputed. Wiktionary reconstructs it, and writes it ẹ in 70. Johanson (2021, pp. 330, 338–339) has only ä and long äː, with *bäːš for 5, and Erdal (2004, pp. 50–52) derives the Old Turkic e from long äː, or from ä after y, which may be its source in 7 and 70. No compounds are given.",
            "tt",
        ),
        lang(
            "trk-cmn-pro",
            "Proto-Common Turkic",
            "trk-Latn-x-proto-cmn",
            "Johanson 2021, pp. 530–534; Wiktionary",
            C + "Proto-Turkic_numerals",
            "The ancestor of every language here except Chuvash and Volga Bulghar. The first form is Johanson’s, who calls these the oldest known Turkic numerals. They have the Common Turkic z and š. ː marks length and ḳ is a back k, and the dots under vowels are as printed. The variants are Wiktionary’s Common Turkic forms, which it has for 1–7 and 60. The e of 2, 7, 20 and 70 is as Johanson prints it, but he does not reconstruct a separate e for Proto-Turkic: see the note there. No compounds are given.",
            "tt",
        ),
    ],
}

if __name__ == "__main__":
    ids = [m["id"] for f in FAMILIES.values() for m in f]
    assert len(ids) == len(set(ids)) and set(ids) == set(L), set(ids) ^ set(L)
    dump = lambda r: json.dumps(r, ensure_ascii=False, separators=(",", ":"))
    for f, langs in FAMILIES.items():
        rows = [L[m["id"]][n] for m in langs for n in sorted(L[m["id"]])]
        for r in rows:
            for w in [r[2]] + [v[0] for v in r[6]]:
                assert N(w) == w and re.fullmatch(r"\*[^\s*<>~/|\[\]]+( [^\s*<>~/|\[\]]+)*", w), r
                for c in w:
                    assert not U.category(c).startswith("L") or U.name(c).startswith(
                        ("LATIN", "GREEK", "MODIFIER", "CYRILLIC SMALL LETTER HARD", "CYRILLIC SMALL LETTER SOFT")
                    ), (r, c)
        old, js = [], []
        if f != "indo-european":
            old, js = json.load(open(f"page/{f}.json")), json.load(open(f"build/out/{f}.js"))
            assert not set(ids) & {m["id"] for m in js}, f + ": run the family builds first"
        open(f"page/{f}.json", "w").write("[\n" + ",\n".join(map(dump, rows + old)) + "\n]")
        open(f"build/out/{f}.js", "w").write(
            "[" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in langs + js) + "]"
        )
        for m in langs:
            print(
                "##",
                m["id"],
                *(
                    f"{n}:{'/'.join([r[2]] + [v[0] for v in r[6]])}{'(star)' if r[5] else ''}"
                    for n, r in sorted(L[m["id"]].items())
                ),
            )
