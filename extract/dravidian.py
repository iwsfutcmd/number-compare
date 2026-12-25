import icu, re, html, json, unicodedata as U

o = {}
for p in json.load(open("raw/wd.json"))["query"]["pages"]:
    if "revisions" not in p:
        continue
    l = p["title"].split("/")[-1]
    c = p["revisions"][0]["slots"]["main"]["content"]
    d = {}
    for m in re.finditer(r'numbers\[(\d+)\]\s*=\s*\{\s*cardinal\s*=\s*(\{[^}]*\}|"[^"]*")', c):
        if int(m[1]) <= 100:
            d[int(m[1])] = [U.normalize("NFC", x.strip()) for x in re.findall(r'"([^"]*)"', m[2])]
    o[l] = d
json.dump(o, open("sources/wiktionary-dravidian.json", "w"), ensure_ascii=False)
if __name__ == "__main__":
    for l in ("tcy", "brh", "kfa", "kn"):
        print("##", l, len(o[l]), " | ".join(f"{n} {'/'.join(v)}" for n, v in o[l].items()))
    print({l: len(d) for l, d in o.items()})
out = {}
for l in "ta te kn ml".split():
    x = open(f"raw/cldr/{l}.xml").read()
    r = html.unescape(re.search(r"<rbnfRules>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</rbnfRules>", x, re.S)[1])
    f = icu.RuleBasedNumberFormat(r, icu.Locale(l))

    def g(n, s):
        # [a|b]: a when there is a remainder, b when there is none. This ICU drops the bracket on 0 and prints 'a|b' otherwise.
        w = f.format(n, s)
        if "|" in w:
            return U.normalize("NFC", re.sub(r"\|.*", "", w))
        if n and n % 10 == 0 and "|" in f.format(n + 1, s):
            w += f.format(n + 1, s).split("|")[1]
        return U.normalize("NFC", w)

    a = {n: g(n, "%spellout-numbering") for n in range(101)}
    b = {n: g(n, "%spellout-cardinal") for n in range(101)}
    out[l] = dict(num=a, car=b)
    if __name__ == "__main__":
        print("##", l, "numbering≠cardinal", [(n, a[n], b[n]) for n in a if a[n] != b[n]][:14])
        print(" vs wikt", [(n, a[n], "/".join(o[l][n])) for n in a if n in o[l] and a[n] not in o[l][n]][:60])
        print([a[n] for n in (1, 10, 20, 21, 30, 40, 50, 60, 70, 80, 90, 91, 100)])
json.dump(out, open("sources/cldr-dravidian.json", "w"), ensure_ascii=False)
