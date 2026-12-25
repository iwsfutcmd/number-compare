"""Fill the language lists into template.html -> page/index.html"""

p = open("template.html").read()
for mark, family in (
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
open("page/index.html", "w").write(p)
