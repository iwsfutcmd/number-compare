"""Wiktionary's reconstructed numerals -> sources/wiktionary-proto.json, {code: {n: [forms]}}, from its number modules
(raw/proto/mods.json, {code: Lua source}). Proto-Slavic's module builds its compounds in code: see build/proto.py."""

import json, re, unicodedata as U

out = {}
for lang, src in json.load(open("raw/proto/mods.json")).items():
    if lang in ("sit-pro", "inc-pro"):  # no such family on the page; one word only
        continue
    d = out[lang] = {}
    for part in re.split(r"numbers\[(?=\d+\]\s*=)", src)[1:]:
        n, c = int(part.split("]")[0]), re.search(r'cardinal\s*=\s*(\{.*?\}|"[^"]*")(?!\s*\.\.)\s*[,}\n]', part, re.S)
        if n <= 100 and c:
            d[n] = [U.normalize("NFC", re.sub("<.*?>", "", w)) for w in re.findall(r'"(.*?)"', c[1])]
json.dump(out, open("sources/wiktionary-proto.json", "w"), ensure_ascii=False, indent=0)
