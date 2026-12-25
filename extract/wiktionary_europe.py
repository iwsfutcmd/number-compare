import json, re, unicodedata as U, sys, glob

N = lambda s: U.normalize("NFC", s)
W = {}
for f in ("w1.json", "w2.json"):
    try:
        d = json.load(open("raw/" + f))
    except Exception:
        continue
    for p in d["query"]["pages"]:
        if "revisions" not in p:
            continue
        c = re.sub(r"--\[\[.*?\]\]|--[^\n]*", "", p["revisions"][0]["slots"]["main"]["content"], flags=re.S)
        l = p["title"].split("/")[-1]
        o = {}
        for m in re.finditer(r"numbers\[(\d+)\]\s*=\s*\{(.*?)(?=\n\s*(?:export\.)?numbers\[|\Z)", c, re.S):
            if int(m[1]) > 100:
                continue
            k = re.search(r'\bcardinal\s*=\s*(\{.*?\}|"[^"]*")', m[2], re.S)
            if k:
                v = [N(re.sub(r"<.*?>", "", x)) for x in re.findall(r'"([^"]*)"', k[1])]
                if v:
                    o[int(m[1])] = v
        W[l] = o
json.dump(W, open("sources/wiktionary-europe.json", "w"), ensure_ascii=False)
