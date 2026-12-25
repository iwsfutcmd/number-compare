import icu, json, re, html, unicodedata as U

wk = json.load(open("sources/wiktionary-indo-aryan.json"))
out = {}
for l in "hi ur pa bn or gu mr ne".split():
    x = open(f"raw/cldr/{l}.xml").read()
    m = re.search(r"<rbnfRules>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</rbnfRules>", x, re.S)
    r = html.unescape(m[1])
    f = icu.RuleBasedNumberFormat(r, icu.Locale(l))
    d = {n: U.normalize("NFC", f.format(n, "%spellout-cardinal")) for n in range(101)}
    out[l] = d
    s = lambda w: re.sub("[\u064b-\u0655\u0658\u0670\u200c]", "", w) if l == "ur" else w
    diff = [
        f"{n} {d[n]}≠{'/'.join(wk[l].get(str(n), ['—']))}"
        for n in d
        if s(d[n]) not in [s(re.sub("<.*?>", "", v)) for v in wk[l].get(str(n), [])]
    ]
    print("##", l, len(diff), " | ".join(diff))
json.dump(out, open("sources/cldr-indo-aryan.json", "w"), ensure_ascii=False)
