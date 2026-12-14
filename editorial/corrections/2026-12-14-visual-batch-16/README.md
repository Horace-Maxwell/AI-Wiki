# Visual and readability pass: batch 16 (2026-12-14)

- **Topics.** Three topics, each in en and zh: `learning-to-rank`, `local-outlier-factor` and `online-learning`.
- **What changed in each article.** This follows the approved pilot standard and batches 01–15:
  - the opening intuition section is rewritten in plainer words, keeping every fact, number, hedge, citation and link;
  - two stepped animations are added;
  - theory, code and exercises are unchanged.
- **Who wrote it.** The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).
- **Claude's fixes after the checks.** Fix lists `editorial/visual-pass/fixes/batch-44.md`–`batch-47.md`, applied by Gemini with Claude's exact wording:
  - learning-to-rank: the NDCG-vs-loss caption now shows the computed unregularized pairwise loss next to J at 2w*, so the rise in J is attributed to the λ penalty; the per-query averaging is shown on the stage; the all-zero-grades case has its own step; card labels reworded.
  - local-outlier-factor: tie neighbors written as values (1 and −1), not row indices; the duplicates label and the group-centre claim (centres 1 and 22 also score 4/3) corrected and computed; the zh density wording fixed; the density/LOF figure moved right after the record-60 trace; label collisions removed.
  - online-learning: y-limit raised so the q = 2 curve's 4/3 peak fits; the takeaway states the O(√T) bound for fixed K; pre-update scene labels shortened and revealed together with their bars.
- **Check.** Separate Claude subagents checked every topic, following `editorial/visual-pass/CHECKER.md`. These are AI checks, not human review.
  - Each topic went through two to three rounds.
  - Every step was rendered in en and zh and inspected.
  - The final re-check passed all three topics.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (c2b61d0e), and that the 6 changed files are exactly `exact.patch`. Every published scene regenerates byte-identically with the current kit.
