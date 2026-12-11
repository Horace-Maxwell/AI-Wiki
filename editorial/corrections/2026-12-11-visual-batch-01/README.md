# Visual and readability pass: batch 01 (2026-12-11)

- **Scope.** Twelve linear-algebra topics, each in en and zh:
  - `scalars-vectors`, `matrix-multiplication`, `linear-transformations`, `vector-spaces`
  - `orthogonal-projection`, `orthogonal-matrices`, `determinants`, `eigenvalues`
  - `spectral-theorem`, `svd`, `pseudoinverse`, `positive-definite`
- **What changed in each article.** This follows the approved pilot standard (`2026-12-11-visual-pass-pilot`).
  - The opening intuition section was rewritten in plainer words. Every fact, number, hedge, citation and link is kept.
  - Two stepped animations were added.
  - Theory, code and exercises are unchanged.
- **Who wrote it.**
  - The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).
  - Claude wrote the kit changes in `scripts/animkit.py`. These add:
    - strict attribute names
    - equal-scale axes
    - exact tick labels
    - `article_ns`
    - the layout lint: text overlaps, size, untranslated labels, long titles, hidden text and uneven ticks
    - the number-provenance lint
  - After the checks, Claude also made small layout and wording fixes in some scenes. These moved labels, made tick spacing even, shortened titles, put a hedge back, and removed two claims the article does not make. The fix lists that went to Gemini are in `editorial/visual-pass/fixes/`.
- **Where the numbers come from.** Every number a scene shows comes from the article's own code, run with the pinned `.venv` (numpy 1.26.4), or is stated in the article. The kit's number lint finds no untraceable number in these twelve topics.
- **Check.** Separate Claude subagents checked every topic, as an AI check, not human review. They followed `editorial/visual-pass/CHECKER.md`, which covers:
  - numbers and geometry
  - teaching order
  - legibility
  - en/zh parity
  - placement
  - whether the intuition rewrite preserves the original

  Each topic went through one to three rounds of fixes and re-checks. A final subagent pass rendered the last frames and confirmed Claude's own late fixes. All twelve topics passed.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (8b85a34e). The 27 changed files are exactly `exact.patch`. The new files are the scene packages, `public/anim/<topic>/`, the fix lists and this record.
