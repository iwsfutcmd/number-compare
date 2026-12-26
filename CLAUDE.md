# number-compare

See README.md for the layout, the data format and how to add a language.

- The number words are Katantra's ([iwsfutcmd/katantra](https://github.com/iwsfutcmd/katantra), `numbers/`): `katantra/` is that repository,
  a Git submodule. Its `numbers/README.md` has the rules (what is starred, which sources come first).
  Edit it in place. First `git -C katantra switch main && git -C katantra pull` (a fresh checkout is on no branch); then
  `npm test` there, commit and push there, straight to its main; then `git add katantra` here names the new commit. Push there
  before here: nobody can fetch a commit that is only on this machine. In a cloud session, `add_repo` iwsfutcmd/katantra to push.
  An empty `katantra/` (a plain clone, a new worktree) needs `git submodule update --init`; after a pull, `git submodule update`.
- Never edit `page/` by hand: change `template.html`, `families.json` or `build/page.py`, then run `./build.sh` and
  `node tests/check.js`, and commit `page/` with the change.
- Text is NFC. Write invisible characters as `\u` escapes. Language tags are BCP 47 with the script.
- This repo is public: number words with citations only, never text or images from a copyrighted book.
- The page is also a Claude artifact, whose files are exactly those in `page/`.
