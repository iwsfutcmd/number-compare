"""Chan's Turkic lists, as printed on the page -> sources/chan-turkic.json. raw/turkic/chan.txt holds the transcripts, one
"## code" heading per list and "n: form" items separated by semicolons or line breaks."""

import json, re, unicodedata as U

out = {}
for part in re.split(r"^## ", open("raw/turkic/chan.txt").read(), flags=re.M)[1:]:
    code, text = part.split("\n", 1)
    out[code] = {}
    for item in re.split(r"[;\n]", text):
        m = re.match(r"\s*(\d+): (.*)", item)
        if m and int(m[1]) <= 100:
            out[code][m[1]] = U.normalize("NFC", re.sub(r"\s*\[\?.*", "", m[2]).strip(" ."))
json.dump(out, open("sources/chan-turkic.json", "w"), ensure_ascii=False, indent=0)
print({k: len(v) for k, v in out.items()})
