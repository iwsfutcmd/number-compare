"""Fill the language lists into template.html -> page/index.html"""

p = open("template.html").read()
for mark, family in (("LANGS", "indo-aryan"), ("DLANGS", "dravidian"), ("ILANGS", "iranian"), ("NLANGS", "nuristani")):
    mark = f"/*{mark}*/"
    assert p.count(mark) == 1, mark
    p = p.replace(mark, open(f"build/out/{family}.js").read())
open("page/index.html", "w").write(p)
