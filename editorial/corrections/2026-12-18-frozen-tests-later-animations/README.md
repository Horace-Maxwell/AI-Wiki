# Frozen article tests and later animations (2026-12-18)

- **Why.** From 2026-12-18 an article that already had a still picture can gain one stepped animation
  (records `2026-12-18-animate-still-*`). 248 articles are guarded by frozen tests that compared the article
  word for word with a frozen copy, so any added figure failed them.
- **What changed.** Each of those test files received one mechanical edit, defined in `tests/later_animation.py`
  (`EDITS`) and applied by `scripts/edit-frozen-tests-for-animations.py`. `read(locale)` now returns the article
  without whole `<figure data-anim="/anim/<topic>/...">` blocks, which must still equal the frozen copy exactly;
  the review binding hashes the full article as served; hashes from earlier corrections are checked against the
  article without those blocks; and a test that checks its own file checks it with the edit undone, after proving
  that redoing the edit gives the file back byte for byte.
- **What did not change.** No frozen copy, `sha256.json` file, review hash or other assertion was changed.
  `manifest.json` lists every edited test with its sha256 before and after.
- **Check.** `npm run test:classical-math` shows no failure in these frozen checks. The failures left on the
  local machine (missing sentencepiece 0.2.1, numeric tolerances) fail identically at the commit before this change.
