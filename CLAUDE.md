# number-compare

See README.md for the layout, the data format and how to add a language.

- The number words are Katantra's (iwsfutcmd/katantra, `numbers/`), copied into `katantra/`: change them there and run
  `python3 katantra/vendor.py update katantra --from ../katantra`. Its `numbers/README.md` has the rules (what is starred, which sources
  come first).
- Never edit `page/` by hand: change `template.html`, `families.json` or `build/page.py`, then run `./build.sh` and
  `node tests/check.js`, and commit `page/` with the change.
- Text is NFC. Write invisible characters as `\u` escapes. Language tags are BCP 47 with the script.
- This repo is public: number words with citations only, never text or images from a copyrighted book.
- The page is also a Claude artifact, whose files are exactly those in `page/`.
