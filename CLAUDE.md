# number-compare

See README.md for the layout, the data format and how to add a family.

- Never edit `page/` by hand: change `template.html`, `build/` or `sources/`, then run `./build.sh` and
  `node tests/check.js`, and commit `page/` with the change.
- Star (flag `1`) every form that the source doesn't give, and explain it in the language's note.
  Leave a gap rather than guess an irregular form.
- Prefer CLDR's number rules, then Wiktionary's number modules, then grammars and Chan's lists.
- Text is NFC. Write invisible characters as `\u` escapes. Language tags are BCP 47 with the script.
- This repo is public: number words with citations only, never text or images from a copyrighted book.
- The page is also a Claude artifact, whose files are exactly those in `page/`.
