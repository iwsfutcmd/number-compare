import icu, re, html, json, unicodedata as U

N = lambda s: U.normalize("NFC", s)
W = {}
for p in json.load(open("raw/wi.json"))["query"]["pages"]:
    if "revisions" not in p:
        continue
    c = p["revisions"][0]["slots"]["main"]["content"]
    l = p["title"].split("/")[-1]
    d = {}
    for m in re.finditer(r'numbers\[(\d+)\]\s*=\s*\{\s*cardinal\s*=\s*(\{[^}]*\}|"[^"]*")', c):
        if int(m[1]) <= 100:
            d[int(m[1])] = [N(x) for x in re.findall(r'"([^"]*)"', m[2])]
    W[l] = d
C = {}
for l in "fa fa_AF ku lrc".split():
    x = open(f"raw/cldr/{l}.xml").read()
    m = re.search(r"<rbnfRules>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</rbnfRules>", x, re.S)
    f = icu.RuleBasedNumberFormat(html.unescape(m[1]), icu.Locale(l))
    C[l] = {n: N(f.format(n, "%spellout-numbering")) for n in range(101)}
json.dump([C, W], open("sources/iranian.json", "w"), ensure_ascii=False)
if __name__ == "__main__":
    for l, d in C.items():
        print("## CLDR", l, " | ".join(f"{n} {d[n]}" for n in d if n < 24 or n % 10 == 0 or n in (37, 99)))
    print("fa vs AF", [(n, C["fa"][n], C["fa_AF"][n]) for n in range(101) if C["fa"][n] != C["fa_AF"][n]][:20])
    print(
        "fa vs wikt",
        [
            (n, C["fa"][n], W["fa"][n])
            for n in range(101)
            if n in W["fa"] and C["fa"][n] not in [re.sub("<.*?>", "", x) for x in W["fa"][n]]
        ][:20],
    )
    for l, d in W.items():
        if l != "ira-pro":
            print(
                "## W",
                l,
                len(d),
                " | ".join(f"{n} {'/'.join(v)}" for n, v in d.items() if l != "fa" or n < 24 or n % 10 == 0 or n == 37),
            )
