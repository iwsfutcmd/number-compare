# number-compare

A page that compares the numbers 0–100 across languages, in native script and in Latin. Beside each
word it can show an “isolating” version made from the language's own smaller numbers (37 → seven +
thirty, 40 → four + ten), so you can see how far the real word has fused.

There is one tab per family, and a Compare tab that mixes languages from any of them.

## Use it

`page/` is the finished page. It loads its data with `fetch`, so serve it over HTTP:

```bash
python3 -m http.server --directory page
```

## Build and check

```bash
./build.sh
```

```bash
node tests/check.js
```

The build needs only Python 3.12 or later. The check needs Playwright with Chromium.

| Path | What it is |
|---|---|
| `template.html` | The page: styles, script and notes, without the language lists |
| `build/<family>.py` | A family's words, its transliteration and its language list with sources |
| `build/europe.py` | The same for the other branches of Indo-European |
| `build/proto.py` | The reconstructed languages, added after the family builds to each family's files |
| `build/page.py` | Puts the language lists into the template, and asks for the letters that carry combining marks |
| `sources/` | Word lists extracted from CLDR, Wiktionary and others, which the build reads |
| `extract/` | How those lists were extracted. Needs PyICU and the original downloads in `raw/` (not kept) |
| `page/` | Build output. Don't edit by hand |

A data row is `[language, number, native, Latin, strict transliteration or "", flag, variants]`.
Flag `1` puts a star on the word.

## What the star means

A starred word was built by rule or read by hand, and is not given in that form by the source. Each
language's note on the page says which words these are and why. A dash means the source has no form.
Some scripts are conversions from a romanised source, and the notes say so.

## Add a family

1. Write `build/<family>.py` (or add to `build/europe.py`), which writes `page/<family>.json` and `build/out/<family>.js`. Language
   ids must be unique across families.
2. Add it to `build.sh` and `build/page.py`.
3. In `template.html`, add the list placeholder, one entry in `FAM`, a `[data-hue=…]` colour set and
   the `data-fam="…"` notes. The tab and its place in Compare follow from that.
4. Add its data file to `FAMILIES` in `tests/check.js`.

## Sources and licences

Every language names and links its source on the page. The main ones:

- [CLDR](https://github.com/unicode-org/cldr) number spelling rules, © Unicode, Inc., under the
  [Unicode License](https://www.unicode.org/license.txt)
- [Wiktionary](https://en.wiktionary.org/wiki/Module:number_list) number modules, by Wiktionary's
  contributors, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); changed here by
  normalising, transliterating and correcting. Data taken from them stays under that licence
- [Numeral Systems of the World's Languages](https://lingweb.eva.mpg.de/channumerals/), ed. Eugene
  Chan; the linguist who supplied each list is named on the page
- [Wikivoyage](https://en.wikivoyage.org/wiki/Sinhala_phrasebook) (Sinhala, CC BY-SA 4.0) and
  [Dhyas Konkani](https://dhyaskonkani.com/)
- Duroiselle 2007, *Pali grammar*; Emmerick, Eichner and Winter 1992, in Gvozdanović (ed.), *Indo-European
  Numerals*; Kent 1953, *Old Persian*; Kloekhorst 2008, *Etymological
  Dictionary of the Hittite Inherited Lexicon*; Windfuhr (ed.) 2009, *The Iranian Languages*; van
  Emde Boas et al. 2019, *The Cambridge Grammar of Classical Greek*
- For Semitic: Beeston 1962, *A Descriptive Grammar of Epigraphic South Arabian*; Bordreuil & Pardee 2009, *A Manual
  of Ugaritic*; Krahmalkov 2000, *A Phoenician-Punic Grammar*; Lambdin 1978, *Introduction to Classical Ethiopic*;
  Muraoka 2005, *Classical Syriac*; Sivan 2001, *A Grammar of the Ugaritic Language*; Ungnad & Matouš 1992, *Akkadian
  Grammar*
- For the proto-languages: Wiktionary's reconstructions; Beekes 2011, *Comparative Indo-European Linguistics*;
  Comrie in Gvozdanović 1992; Huehnergard 2019 in *The Semitic Languages*; Johanson 2021, *Turkic*; Krishnamurti
  2003, *The Dravidian Languages*; Ringe 2017, *From Proto-Indo-European to Proto-Germanic*
- For Turkic: Eckmann 1966, *Chagatay Manual*; Erdal 2004, *A Grammar of Old Turkic*; Johanson 2021, *Turkic*;
  Schluessel 2018, *An Introduction to Chaghatay*. Page numbers are on the page

No licence has been chosen yet for the code.
