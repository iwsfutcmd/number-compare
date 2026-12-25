"""Romanised numerals of Moroccan and Tunisian Arabic from Wiktionary entries -> raw/ar-dial-pages.json.
Polite: one batched request at a time, and it waits as long as retry-after asks (up to a minute)."""

import json, re, time, urllib.error, urllib.parse, urllib.request

T = """واحد تنين زوج جوج تلاتة ربعة أربعة خمسة ستة سبعة تمنية تسعود تسعة عشرة حداش تناش تلتاش ربعتاش خمستاش ستاش سبعتاش تمنتاش
تسعتاش عشرين تلاتين ربعين خمسين ستين سبعين تمانين تسعين مية صفر ثنين تلاثة ثلاثة اربعة ثمنية ثناش تلتاش ثلتاش اربعتاش ثمنتاش
ثلاثين تلاثين اربعين أربعين ثمانين""".split()
T = sorted(set(T))
pages = {}
for i in range(0, len(T), 25):
    q = dict(
        action="query", prop="revisions", rvprop="content", rvslots="main", format="json", formatversion=2, maxlag=5
    )
    u = "https://en.wiktionary.org/w/api.php?" + urllib.parse.urlencode(q | {"titles": "|".join(T[i : i + 25])})
    for _ in range(3):
        try:
            r = urllib.request.Request(u, headers={"User-Agent": "numerals-research/1.0"})
            d = json.load(urllib.request.urlopen(r, timeout=20))
            break
        except urllib.error.HTTPError as e:
            wait = min(int(e.headers.get("retry-after") or 10), 60)
            print(e.code, "waiting", wait)
            time.sleep(wait)
    else:
        raise SystemExit("still refused; try later")
    for p in d["query"]["pages"]:
        if "revisions" in p:
            pages[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
    time.sleep(3)
json.dump(pages, open("raw/ar-dial-pages.json", "w"), ensure_ascii=False)
for name, l in (("Moroccan Arabic", "ary"), ("Tunisian Arabic", "aeb")):
    print("##", name)
    for t in T:
        m = re.search(r"\n==%s==\n(.*?)(?=\n==[^=]|\Z)" % name, "\n" + pages.get(t, ""), re.S)
        if m:
            print(t, re.findall(r"\{\{(?:%s|head\|%s|IPA|%s-IPA)[^{}]*\}\}" % (l, l, l), m[1])[:4])
