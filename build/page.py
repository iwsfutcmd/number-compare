"""Makes page/ from the number words in katantra/numbers/ and template.html. Standard library only.

families.json says which languages the page shows, and in what order; everything said of a language is Katantra's."""

import json
import unicodedata
from pathlib import Path
from urllib.parse import quote

# Unicode's first digit of each numbering system the languages use (BCP 47 -u-nu-).
ZERO = {
    "latn": 0x30, "arab": 0x660, "arabext": 0x6F0, "deva": 0x966, "beng": 0x9E6, "guru": 0xA66, "gujr": 0xAE6, "orya": 0xB66,
    "tamldec": 0xBE6, "telu": 0xC66, "knda": 0xCE6, "mlym": 0xD66, "sinh": 0xDE6,
}  # fmt: skip
RTL = {"Arab", "Avst", "Hebr", "Mand", "Orkh", "Ougr", "Phnx", "Sarb", "Syrc", "Thaa"}
FLAG = {"word": 1, "latin": 2}
MARK = {"indo-european": "INDOEUROPEAN", "indo-aryan": "LANGS", "dravidian": "DLANGS", "iranian": "ILANGS", "nuristani": "NLANGS"}
FILE = {"indo-aryan": "data"}


def compact(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def language(d):
    """A language as the page lists it."""
    order = d.get("order", {})
    return {
        "id": d["id"],
        "name": d["name"],
        "auto": d.get("autonym", ""),
        "tag": d["tag"],
        "dir": "rtl" if d["tag"].split("-")[1] in RTL else "ltr",
        "zero": ZERO[d.get("digits", "latn")],
        "src": "; ".join(s["cite"] for s in d["sources"]),
        "url": next((s["url"] for s in d["sources"] if "url" in s), ""),
        **({"branch": d["group"]} if "group" in d else {}),
        **({"ord": "".join(order.get(k, "-")[0] for k in ("teens", "above"))} if order else {}),
        "note": d.get("notes", ""),
    }


def rows(d):
    """[language, number, native, Latin, strict transliteration or "", flag, variants]"""
    latin = d["tag"].split("-")[1] == "Latn"

    def form(x):
        text = x.get("text", "")
        return text, x.get("latin", text if latin else "")

    for n, w in d["words"].items():
        also = [[*form(v), v.get("strict", form(v)[1])] for v in w.get("also", [])]
        yield [d["id"], int(n), *form(w), w.get("strict", ""), FLAG.get(w.get("built"), 0), also]


def combining(row):
    """The letters of a row's words where a word has a combining mark or a subscript on Latin letters."""
    for w in (*row[2:5], *(x for v in row[6] for x in v)):
        if any(unicodedata.category(c) == "Mn" or c in "₁₂₃" for c in w) and any(unicodedata.name(c, "").startswith("LATIN") for c in w):
            yield from w


letters = set()
languages = {d["id"]: d for d in (json.loads(p.read_text(encoding="utf-8")) for p in Path("katantra/numbers").glob("*.json"))}
page = Path("template.html").read_text(encoding="utf-8")
for family, ids in json.loads(Path("families.json").read_text(encoding="utf-8")).items():
    data = [languages[i] for i in ids]
    wrong = [d["id"] for d in data if d["family"] != family]
    assert not wrong, f"{family}: {wrong} are of another family"
    letters.update(c for d in data for r in rows(d) for c in combining(r))
    Path(f"page/{FILE.get(family, family)}.json").write_text(
        "[\n" + ",\n".join(compact(r) for d in data for r in rows(d)) + "\n]", encoding="utf-8"
    )
    mark = f"/*{MARK.get(family, family.upper())}*/"
    assert page.count(mark) == 1, mark
    page = page.replace(mark, "[" + ",\n".join(json.dumps(language(d), ensure_ascii=False) for d in data) + "]")
# Google splits a font by Unicode range, which cuts a combining mark off its letter: the ring of m\u0325 lands beside it.
# Asking for the letters of such words by name brings them and their marks in one piece.
url = "https://fonts.googleapis.com/css2?family=Gentium+Plus:wght@400;700&display=swap&text="
assert page.count("<!--MARKS-->") == 1
page = page.replace(
    "<!--MARKS-->", f'<link rel="stylesheet" href="{(url + quote("".join(sorted(letters - {" "})))).replace("&", "&amp;")}">'
)
Path("page/index.html").write_text(page, encoding="utf-8")
