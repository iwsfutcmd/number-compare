"""Fill the language lists into template.html -> page/index.html"""

import glob, json, unicodedata as U, urllib.parse

p = open("template.html").read()
for mark, family in (
    ("INDOEUROPEAN", "indo-european"),
    ("LANGS", "indo-aryan"),
    ("DLANGS", "dravidian"),
    ("ILANGS", "iranian"),
    ("NLANGS", "nuristani"),
    ("GERMANIC", "germanic"),
    ("ITALIC", "italic"),
    ("SLAVIC", "slavic"),
    ("BALTIC", "baltic"),
    ("CELTIC", "celtic"),
    ("GREEK", "greek"),
    ("ALBANIAN", "albanian"),
    ("ARMENIAN", "armenian"),
    ("TOCHARIAN", "tocharian"),
    ("ANATOLIAN", "anatolian"),
    ("SEMITIC", "semitic"),
    ("TURKIC", "turkic"),
):
    mark = f"/*{mark}*/"
    assert p.count(mark) == 1, mark
    p = p.replace(mark, open(f"build/out/{family}.js").read())

# Google splits a font by Unicode range, which cuts a combining mark off its letter: the ring of m̥ lands beside it.
# Asking for the letters of such words by name brings them and their marks in one piece.
text = set()
for f in sorted(glob.glob("page/*.json")):
    for r in json.load(open(f)):
        for w in [*r[2:5], *(x for v in r[6] for x in v)]:
            if any(U.category(c) == "Mn" or c in "₁₂₃" for c in w) and any(
                U.name(c, "").startswith("LATIN") for c in w
            ):
                text |= set(w) - {" "}
url = "https://fonts.googleapis.com/css2?family=Gentium+Plus:wght@400;700&display=swap&text="
assert p.count("<!--MARKS-->") == 1
p = p.replace(
    "<!--MARKS-->",
    f'<link rel="stylesheet" href="{(url + urllib.parse.quote("".join(sorted(text)))).replace("&", "&amp;")}">',
)
open("page/index.html", "w").write(p)
