import json, re, unicodedata as U

out = {}
for f in ["wikt.json", "wk1.json", "wk2.json", "wk3.json"]:
    for p in json.load(open("raw/" + f))["query"]["pages"]:
        if "revisions" not in p:
            continue
        l = p["title"].split("/")[-1]
        c = p["revisions"][0]["slots"]["main"]["content"]
        d = out.setdefault(l, {})
        for m in re.finditer(r"^numbers\[(\d+)\]\s*=\s*\{(.*?)^\}", c, re.S | re.M):
            n = int(m[1])
            if n > 100:
                continue
            b = m[2]
            k = re.search(r'\bcardinal\s*=\s*(\{.*?\}(?=\s*,?\s*(?:\n|$))|"[^"]*")', b, re.S)
            if k:
                d[n] = [U.normalize("NFC", x) for x in re.findall(r'"([^"]*)"', k[1])]
json.dump(out, open("sources/wiktionary-indo-aryan.json", "w"), ensure_ascii=False)
for l, d in out.items():
    print("##", l, len(d), "missing", [n for n in range(101) if n not in d] if len(d) > 40 else "")
    if len(d) > 9:
        print(" | ".join(f"{n} {'/'.join(v)}" for n, v in sorted(d.items())))
