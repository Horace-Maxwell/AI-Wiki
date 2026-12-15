# Visual and readability pass: batch 19 (2026-12-14)

- **Topics.** Six topics, each in en and zh: `vc-dimension`, `relu`, `gelu-silu`, `artificial-neuron`, `binary-cross-entropy` and `robust-regression`.
- **What changed in each article.** This follows the approved pilot standard and batches 01–18:
  - the opening intuition section is rewritten in plainer words, keeping every fact, number, hedge, citation and link;
  - two stepped animations are added;
  - theory, code and exercises are unchanged.
- **Who wrote it.** The Gemini app (Neon model) wrote the rewrites, the scenes and their placement (`editorial/visual-pass/<topic>/`).
- **Claude's fixes after the checks.** Fix lists `editorial/visual-pass/fixes/batch-44.md`, `batch-46.md`, `batch-47.md`, `batch-49.md` and `batch-51.md`–`batch-55.md`, applied by Gemini with Claude's exact wording; `batch-56.md` and `batch-57.md` record the final sign-offs. `batch-49.md`, `batch-56.md` and `batch-57.md` ship here; the others are already on `main`.
  - vc-dimension: the planar step no longer claims VC = 3 from the quadrilateral case alone; the S2 labels, which were backwards, are now computed from the rule x + y − 1 ≥ 0 and coloured from it, with a legend; the growth-function step drops output rows not on stage; "successful" and the bold on "shattering" restored in the en intuition; zh wording aligned with en.
  - relu: the leaky path is drawn up to each step that names it, so the zero crossing and b = 1 appear together; the corner step says the smooth descent bound cannot be applied there for this target and slope, and that the program checks the loss decreases at each step; the b = 0 line highlighted; 可以 restored in the zh intuition.
  - gelu-silu: "Negative inputs are partly retained" restored; the stationary-point claim hedged ("can be part of these activations, not necessarily a coding error"); ≈ written where values are rounded; the unsupported "x ≈ 2.70" dropped; legend and corner tick labels separated.
  - artificial-neuron: the XOR example boundary moved off the data points; the XOR steps use the article's own sentences instead of arguments it does not make; δ and the "three factors" bar revealed only in the steps that name them; ≈ 0.679 and ≈ 0.0515 in the figcaption; zh wording fixed (一个超平面, both gradient factors named).
  - binary-cross-entropy: the threshold claim 1/2 ↔ 1/(c+1) shown on stage from the code; "evaluation quantity" restored in en and 也可以是…评测量 and 强烈惩罚 in zh; one colour per meaning across both figures; the shared-intercept card row aligned with zh.
  - robust-regression: the flat interval [−9, 9] and the OLS values 104/5 to 10004/5 shown on stage; the breakpoint figure placed after the "If some breakpoints have score zero…" paragraph so it no longer splits a lead-in from its equation; the leverage row "ψ bounded, aᵢ is not" revealed only in step 4; "≈ 10.00" bar labels; zh card and tick labels corrected and spaced.
- **Check.** Separate Claude subagents checked every topic, following `editorial/visual-pass/CHECKER.md`. These are AI checks, not human review.
  - Each topic went through two or more rounds; binary-cross-entropy took two, robust-regression the most.
  - Every step was rendered in en and zh and inspected.
  - The final re-check passed all six topics.
- **Preservation.** `preservation-report.json` confirms that every other baseline file is byte-identical to `main` (1206874a), and that the 12 changed files are exactly `exact.patch`. Every published scene regenerates byte-identically with the current kit.
