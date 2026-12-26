# numbers/

The number words of 259 languages, 21 of them reconstructed, 0 to 100 as far as their sources go, one file a language (`schemas/numbers.schema.json`; how to
read one: `spec/README.md`). From [number-compare](https://github.com/iwsfutcmd/number-compare), whose page compares them.

- Edit a file directly. Anything no source gives in that form is `"built": "word"` (or `"latin"`, where only its reading is), and
  `notes` says why. Leave a gap rather than guess an irregular form.
- A reconstructed language is `ine-pro`, `gem-pro`: Wiktionary's code, or whose reconstruction it is (`ine-beekes`). Its tag says
  `-x-proto`, and its words have the asterisk. `notes` says whose version it is, since scholars differ.
- Prefer CLDR's number rules, then Wiktionary's number modules, then grammars and Chan's lists. Cite what a file rests on.
- Text is NFC, invisible characters as `\u` escapes.

## Licence

CC BY-SA 4.0 (`LICENSE-CC-BY-SA`), all of the folder: much of it is from
[Wiktionary's number modules](https://en.wiktionary.org/wiki/Module:number_list), by Wiktionary's contributors, changed by
normalising, transliterating and correcting. Forms from [CLDR](https://github.com/unicode-org/cldr)'s number spelling rules are
© Unicode, Inc., under the Unicode License (`LICENSE-UNICODE`). Sinhala is from
[Wikivoyage](https://en.wikivoyage.org/wiki/Sinhala_phrasebook) (CC BY-SA 4.0). The rest are facts cited from grammars and from
[Numeral Systems of the World's Languages](https://lingweb.eva.mpg.de/channumerals/), ed. Eugene Chan; each file names the
linguist who supplied its list.

The grammars and tables are CC BY 4.0 and hold none of this.
