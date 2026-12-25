"""CLDR spelling rules -> sources/cldr-turkic.json. Needs PyICU and raw/turkic/cldr-<lang>.xml
(https://github.com/unicode-org/cldr/tree/main/common/rbnf)."""

import glob, html, icu, json, os, re, unicodedata as U

out = {}
for f in sorted(glob.glob("raw/turkic/cldr-*.xml")):
    lang = os.path.basename(f)[5:-4]
    m = re.search(r"<rbnfRules>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</rbnfRules>", open(f).read(), re.S)
    r = icu.RuleBasedNumberFormat(html.unescape(m[1]), icu.Locale(lang))
    names = [r.getRuleSetName(i) for i in range(r.getNumberOfRuleSetNames())]
    out[lang] = {
        k[10:]: [U.normalize("NFC", r.format(n, k)).strip() for n in range(101)]
        for k in names
        if k.startswith("%spellout-") and "ordinal" not in k and "year" not in k
    }
json.dump(out, open("sources/cldr-turkic.json", "w"), ensure_ascii=False, indent=0)
