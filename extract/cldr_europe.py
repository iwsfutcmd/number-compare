"""CLDR spelling rules -> sources/cldr-europe.json. Needs PyICU and raw/cldr/<lang>.xml
(https://github.com/unicode-org/cldr/tree/main/common/rbnf). Soft hyphens, CLDR's break hints, are dropped."""

import glob, html, icu, json, os, re, unicodedata as U

out = {}
for f in sorted(glob.glob("raw/cldr/*.xml")):
    lang = os.path.basename(f)[:-4]
    m = re.search(r"<rbnfRules>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</rbnfRules>", open(f).read(), re.S)
    if not m or lang == "root":
        continue
    r = icu.RuleBasedNumberFormat(html.unescape(m[1]), icu.Locale(lang))
    names = [r.getRuleSetName(i) for i in range(r.getNumberOfRuleSetNames())]
    spell = lambda n, s: U.normalize("NFC", r.format(n, s)).replace("\u00ad", "").strip()
    out[lang] = {
        k: [spell(n, "%spellout-" + k) for n in range(101)]
        for k in ("numbering", "cardinal", "cardinal-masculine", "cardinal-common", "cardinal-reale")
        if "%spellout-" + k in names
    }
json.dump(out, open("sources/cldr-europe.json", "w"), ensure_ascii=False, indent=0)
