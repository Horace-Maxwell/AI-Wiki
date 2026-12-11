# Batch 5: fixes from the independent check

Intuition rewrites keep losing content: terms, advice sentences, the purpose of a link, and the exact scope of a citation. Before you finish an intuition file, compare it sentence by sentence with the original first section. Every claim, term and link-purpose must still be there, and a citation may back only what it backed before. Plainer means shorter sentences and simpler words, not fewer facts.

## quadratic-forms
1. Values typed by hand (`A`, `x_pt`, `M_ind`): the article's loop overwrites `ns['a']`, so assert that each typed value equals what the article's own check uses.
2. bowl-vs-saddle step 1: the minimum is exactly 3 − √5 ≈ 0.76, and the 3° grid overshoots. Compute it exactly, or drop the number.
3. Change the axis label from `uᵀAu` to `q(u)`, because the curves are S and M. Put the yellow `(−1,1)/√2` label next to the arrow tip.
4. Intuition (en and zh):
   - Remove the new claim that the two errors "reinforce each other"; the cross term can also cancel.
   - Restore the point that adding linear or constant terms makes it no longer a pure (homogeneous) quadratic form, and that this keeps the gradient and curvature formulas clear.
5. zh alt: add "沿 (−1,1)/√2 方向降到 −1".

## matrix-calculus
1. Format the step-1 caption matrix from `E`.
2. linear-vs-quadratic-step: show the coefficient as 3/2 (a `Fraction`), not 1.5, to match the article.
3. Move linear-vs-quadratic-step after the theory paragraph "For this fixture the residual rows are … exactly the quadratic term", in both languages.
4. Step 3: use one index convention, either 1-based everywhere or 0-based everywhere.
5. With d = n = p = 2, the n axis that cancels cannot be seen. Say so in the caption, or use a non-square example.
6. Intuition (en and zh): restore the training question ("how should each weight move…") and the advice "read these first if indices feel unfamiliar" on the two links. Make it plainer than the original, not denser.

## tensors
1. Intuition:
   - The Deep Learning §2.1 citation must back only what it backed before, not the claim that naming axes prevents bugs.
   - Remove "coordinate-free algebraic objects".
   - Restore "padded", "normalize across the wrong axis", "extends scalar/vector/matrix" and "this chapter uses that ML convention".
2. Draw the `b=0`/`b=1` and `[0]`–`[2]` labels in GREY, not DIM.
3. einsum step 4: highlight the new outputs in yellow.
