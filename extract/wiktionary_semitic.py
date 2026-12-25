"""Cardinals 0-100 from Wiktionary's Module:number list/data/<lang> -> sources/wiktionary-semitic.json, as [word, romanisation,
gender]. raw/sem.json holds the module sources by language code. Forms the modules build in a loop are not
read here; build/semitic.py makes them. Moroccan romanisations come from the entries (wiktionary_arabic_dialects.py)."""

import json, re, unicodedata as U

src = json.load(open("raw/sem.json"))
out = {}
for l in ("he", "arc", "myz", "tru", "aii", "am", "ar", "arz", "ajp", "ary", "ti", "gez"):
    out[l] = {}
    for part in re.split(r"\nnumbers\[(?=\d+\]\s*=)", src[l])[1:]:
        n, c = int(part.split("]")[0]), re.search(r'cardinal\s*=\s*(\{.*?\}|".*?")', part, re.S)
        if n > 100 or not c or n in out[l]:
            continue
        forms = []
        for w in re.findall(r'"(.*?)"', c[1]):
            tag = dict(re.findall(r"<(tr|g|alt):(.*?)>", w))
            forms.append([U.normalize("NFC", x) for x in (re.sub("<.*", "", w), tag.get("tr", ""), tag.get("g", ""))])
        out[l][n] = forms
pages = json.load(open("raw/ar-dial-pages.json"))
for i, w in enumerate("عشرين تلاتين ربعين خمسين ستين سبعين تمانين تسعين".split(), 2):
    out["ary"][i * 10] = [[w, "", ""]]
for n, forms in out["ary"].items():
    for f in forms:
        m = re.search(r"\n==Moroccan Arabic==\n(.*?)(?=\n==[^=]|\Z)", "\n" + pages.get(f[0], ""), re.S)
        t = m and re.search(r"\{\{ary-(?:numeral|adj)[^{}]*?\|tr=([^|}]+)", m[1])
        f[1] = U.normalize("NFC", t[1]) if t else ""
json.dump(out, open("sources/wiktionary-semitic.json", "w"), ensure_ascii=False, indent=0)
