# Correction 15: true minus signs in figure text (2026-12-11)

- **What changed.** In the alt text and figcaptions of the stepped animations in 31 live topics, negative numbers written with an ASCII hyphen-minus (`-2`, `(1,-1)`) now use the true minus sign (`−2`, `(1,−1)`).
  - The same change is made in each topic's `editorial/visual-pass/<topic>/placement.json`, so a regenerated article matches.
  - One CatBoost scene caption in zh now reads 步长 η = 1 (it read 步长为 1), matching en "unit step η = 1" and the article.
- **Why.** An AI check of the batch-14 topics found hyphen-minus in alt text. A scan then found the same issue in live topics. Screen readers and fonts treat the hyphen as punctuation, not a minus.
- **Scope.**
  - Only figure alt text and figcaptions changed in the articles. Prose, equations, code and exercises are untouched.
  - The conversion touches only a hyphen that precedes a digit and follows `(`, `[`, `{`, `,`, `=` or whitespace.
  - Binary minus (`x - 1`), ranges and words are left as they are.
- **Check.**
  - A script confirmed that each of the 166 changed lines differs from `main` only by `-` → `−` substitutions.
  - Before the conversion, an AI review of the listed matches confirmed that every match is a negative number. This is an AI check, not human review.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (c828e036), and that the 89 changed files are exactly `exact.patch`.
