# Correction to batch 08: central-limit-theorem caveat wording (2026-12-11)

- **What was wrong.** The batch-08 intuition rewrite for `central-limit-theorem` (en) said the theorem "does not claim that individual observations themselves become normal". The meaning was right, but the inserted word "themselves" dropped the article's exact caveat sentence, which the end-to-end test `probability chapters connect exact CDFs, assumptions, and bilingual knowledge checks` checks for. That test failed in CI for 2fdbed13 (shard e2e 4/4).
- **Fix.** The article's original wording is restored: "it does not claim that individual observations become normal". The same change is made in `editorial/visual-pass/central-limit-theorem/intuition-en.md`. The test is unchanged.
- **Process change.** From now on, the full end-to-end suite runs locally before every publish push.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to the batch-09 commit, and that the 2 changed files are exactly `exact.patch`.
