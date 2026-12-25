"""Wiktionary's Turkic numerals -> sources/wiktionary-turkic.json: the number modules (raw/turkic/mods.json) as
{language: {n: [forms]}} under "modules", and the words listed as descendants in the Proto-Turkic entries and as
translations in the English ones (raw/turkic/desc.json, trans.json), as written there, under "entries"."""

import json, re, unicodedata as U

N = lambda s: U.normalize("NFC", s).strip()
mods = {}
for lang, src in json.load(open("raw/turkic/mods.json")).items():
    if lang in ("kaa", "trk-pro"):  # the Karakalpak module is a copy of the Crimean Tatar one
        continue
    mods[lang] = {}
    for part in re.split(r"numbers\[(?=\d+\]\s*=)", src)[1:]:
        n, c = int(part.split("]")[0]), re.search(r'cardinal\s*=\s*(\{.*?\}|".*?")', part, re.S)
        if n <= 100 and c and n not in mods[lang]:
            mods[lang][n] = [N(w) for w in re.findall(r'"(.*?)"', c[1])]
entries = {}
for f in ("desc", "trans"):
    for lang, d in json.load(open(f"raw/turkic/{f}.json")).items():
        for n, forms in d.items():
            forms = [N(x) for x in forms if x]
            if forms:
                entries.setdefault(lang, {}).setdefault(n, []).extend(forms)
json.dump(
    {"modules": mods, "entries": entries}, open("sources/wiktionary-turkic.json", "w"), ensure_ascii=False, indent=0
)
