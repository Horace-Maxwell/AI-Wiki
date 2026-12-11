# Visual and readability pass: batch 06 (2026-12-11)

## Scope

Five topics, each in en and zh: `bayes-theorem`, `random-variables`, `expectation-variance`, `covariance-correlation` and `constrained-optimization`.

## What changed

The changes follow the approved pilot standard and batches 01–05:
- The opening intuition section is rewritten in plainer words. Every fact, number, hedge, citation and link is kept.
- Two stepped animations are added.
- Theory, code and exercises are unchanged.

## Who did what

The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).

Claude then made these fixes:
- **Hand-typed numbers.** They are now formatted from the article's computed values, or dropped. Examples:
  - bayes-theorem: an unstated "5×" ratio.
  - numerical bounds in other scenes.
- **Hedges the rewrite had lost:**
  - "are expected to produce";
  - unbiasedness conditions for ddof = 1, which name the pairs they apply to.
- **Notation.** The sample mean is written M, not X̄, because the combining macron renders beside the letter.
- **constrained-optimization figcaption.** It now names the objective ½‖x − a‖² that the 1/1936 gap refers to. It previously said "squared distance", which would be off by a factor of 2.

## Checks

These are AI checks, not human review:
- Separate Claude subagents checked every topic, following `editorial/visual-pass/CHECKER.md`. Each topic went through two to four rounds.
- A final subagent pass confirmed Claude's own late fixes against the articles. It rendered every step in en and zh.

## Preservation

`preservation-report.json` confirms that every other baseline file is byte-identical to `main` (95ba480e). The 10 changed files are exactly `exact.patch`. Every published scene regenerates byte-identically with the current kit.
