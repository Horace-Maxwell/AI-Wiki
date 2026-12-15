# Visual and readability pass: batch 17 (2026-12-14)

- **Topics.** Five topics, each in en and zh: `multi-task-learning`, `transfer-learning`, `active-learning`, `manifold-learning` and `umap`.
- **What changed in each article.** This follows the approved pilot standard and batches 01–16:
  - the opening intuition section is rewritten in plainer words, keeping every fact, number, hedge, citation and link;
  - two stepped animations are added;
  - theory, code and exercises are unchanged.
- **Who wrote it.** The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).
- **Claude's fixes after the checks.** Fix lists `editorial/visual-pass/fixes/batch-43.md`, `batch-45.md`–`batch-48.md` and `batch-51.md`, applied by Gemini with Claude's exact wording:
  - multi-task-learning: the difference is written |Δ| = 0 vs |Δ| = 4, since the article defines Δ = θ₁ − θ₂; "scales the difference by 1/3" replaces "shrinks"; the Hessian eigenvalues, which the stage did not show, are dropped from the caption; the mean-MSE row is revealed in step 3 with a caption saying it averages over training noise, not a new y; "possible" restored in the en intuition.
  - transfer-learning: point labels lifted off the x-axis; 2^(−t) written so the minus sign is visible; the zh fine-tune caption now says w₁ decays while w₂ grows, matching en.
  - active-learning: the 1-flip bar is labelled 3 (θ=4) and centred over its bar; the 5-to-3 mean-label claim states its uniform prior; the at-most-4-transcripts count is shown on the stage.
  - manifold-learning: square-cycle claims hedged to "can" (can make the distance 0, can change the subspace), matching the article; "reordered" replaces "rot", since rotation preserves geometry; the u-walkway draws radius 3 with its 21 edges on equal axes and moves after the paragraph that states the radius; zh strain wording aligned with en.
  - umap: the unsupported 2.539 floor removed; captions and alt text say the reported loss need not approach zero, in en and zh; the 1D layout is drawn and its split into two groups is named in the caption; the t-SNE contrast is removed from the fuzzy-union step; the −2.25 and +2.29 labels sit on the end points they name.
- **Check.** Separate Claude subagents checked every topic, following `editorial/visual-pass/CHECKER.md`. These are AI checks, not human review.
  - Each topic went through two to five rounds.
  - Every step was rendered in en and zh and inspected.
  - The final re-check passed all five topics.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (c090eb0c), and that the 10 changed files are exactly `exact.patch`. Every published scene regenerates byte-identically with the current kit.
