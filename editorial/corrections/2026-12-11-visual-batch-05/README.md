# Visual and readability pass: batch 05 (2026-12-11)

## New topics

Four probability topics, each in en and zh: `probability-axioms`, `conditional-probability`, `independence` and `monte-carlo-integration`.

What changed in each article follows the approved pilot standard and batches 01–04:
- the opening intuition section is rewritten in plainer words, keeping every fact, number, hedge, citation and link;
- two stepped animations are added;
- theory, code and exercises are unchanged.

Who wrote what:
- The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).
- Claude then fixed these problems:
  - Hand-typed numbers in probability-axioms and conditional-probability; they are now formatted from the article's computed values.
  - Claims stronger than the article:
    - monte-carlo-integration: 4× N now "roughly" halves SE;
    - the conditional-probability zh title no longer has 必须;
    - probability-axioms: the bar now reads "may need structure or approximation", and the O(k) clause is dropped.
  - A probability-axioms card that showed English text in zh.
  - Highlight timing in monte-carlo-integration.

## Corrections to live topics

These four topics fix symbols that rendered badly in the static and animated figures:
- `hessian` and `jacobian`: the titles showed a raw "h_a" and "J_f", because titles are drawn as plain text. hessian now uses hₐ, and the jacobian title is reworded.
- `eigenvalues`: the combining hat in λ̂ sat beside the letter, so the Rayleigh quotient is now written ρ. The step caption and the figcaption introduce it.
- `linear-systems`: the combining hat in x̂ sat beside the letter, so the candidate is now c. Step 2 introduces it.

The meaning of each figure is unchanged.

`scripts/animkit.py` now warns about all of these problems:
- combining marks, including in text set by later steps;
- raw subscripts or TeX in titles.

## Checks

These are AI checks, not human review:
- Separate Claude subagents checked every topic following `editorial/visual-pass/CHECKER.md`. Each new topic went through two or three rounds.
- A final subagent pass confirmed Claude's own late fixes and the four live corrections. It rendered every step in en and zh.
- `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (74cbe4c1), and that the 28 changed files are exactly `exact.patch`.
- Every published scene regenerates byte-identically with the current kit.
