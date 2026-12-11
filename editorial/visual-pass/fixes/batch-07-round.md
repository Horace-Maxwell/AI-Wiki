# Round after batch 7: remaining fixes (batches 2, 3 and 5)

I already fixed these myself: the uneven ticks (norms, positive-definite, quadratic-forms, orthogonal-projection, orthogonal-matrices), the label p, sign → 符号, and the lv2 position. The kit now warns about uneven ticks. Please do the items below.

## basis-rank
1. pivot-elimination step 6: make `r-res` yellow; the caption names "nullity 1".

## linear-systems
1. three-outcomes `sum-t` is 45 bold characters. Shorten it to under 40.
2. three-outcomes step 2: show the equation "2x₁ + 4x₂ = 6" on the stage. The caption names it.
3. residual-vs-error step 2: `l-cand` and `l-err` must not turn RED unless the caption calls them an error.
4. residual-vs-error step 3:
   - Use smaller dots (r = 3) so the `r-res` segment shows.
   - Put "‖r‖ = ε" next to the segment, with a short pointer line if needed.
   - Label Ax̂ = (1, 0).

## norms
1. Intuition (en and zh): remove "tested on two tasks". The original says only that both coordinates are in the same units. Keep the original word "methods"; do not change it to "models".
2. three-norms-compare: label the bars a and b. In the final frame, a and b need different colours.

## inner-products
1. Shorten `b-wgt` to under 40 characters.
2. Move `lv-10` "10x (not to scale)" clear of the dot-product card and the arrow tip, for example below the arrow.
3. The faded right-angle mark `ra-mark` must move with the vectors, or be hidden once they move.
4. `fm-t` is too wide for its 156 px box. Shorten it or widen the box.
5. dot-vs-cosine: the figcaption must describe what the final frame shows (it ends at −5 / −1). Remove "始终保持 +1" in zh, because the cosine becomes −1 later.

## quadratic-forms
1. Put the yellow `(−1,1)/√2` label next to the arrow tip, about at `axL.X(-0.75), axL.Y(0.95)`, anchor end.

## matrix-calculus
1. Intuition (en and zh): restore in simple words "Matrix calculus packages those four partial derivatives without hiding which input controls which output". Make the whole section plainer, not just the same length.

## tensors
1. Intuition (en and zh): make it actually plainer. It is almost word for word the original. Restore the original strength: "weaker than", not "much safer than" (zh "不如…清楚", not "远比…安全").
2. transpose-vs-reshape: build the flat-memory boxes from `ns['x'].ravel().tolist()`, not `str(i)`.

## tensor-products (failed: needs a real rework)
1. Every number in a caption or label must be formatted from the article's arrays: AX, Y, VEC_X, VEC_Y, ns['shape'], B[i][j] and K's shape. No hand-typed matrices, "6×4" or "(24 entries)". Remove the unused imports.
2. compact-vs-kronecker top lane: label the three boxes X, AX and AXBᵀ.
3. zh: write "vec_F(X)" and "vec_F(Y)", dropping "列".
4. kronecker-blocks shows B⊗A but sits under the A⊗B definition. Say in step 1 that the roles are swapped, or move the scene after the vec identity.
5. Intuition (en and zh): restore four things:
   - "Tensor products explain why these descriptions agree"
   - the contraction point ("later contractions may sum…; forming a product does not")
   - the advice to read the prerequisites first, with the matrix-multiplication link backing only what it backed before
   - the scope: finite-dimensional real spaces with a chosen basis
   
   Then make the whole section plainer than the original.

## jacobian
1. Scene 1, last step: add the takeaway "J_f h is the first-order prediction; the leftover shrinks faster than h" (zh to match).

## hessian
1. Raise the curvature plot's ylim to 0.45, because the curve reaches 0.411. Lower the dashed line's ylim to −0.8, because it reaches −0.74.
2. Step 1 says "gradient is 0", but the stage does not show it. Show it, or drop it.
3. Move `lgap` next to the yellow gap line.
4. zh step 2 says "沿 (1, 0)". Add "along (1, 0)" in en too.
5. The article never states a = −1/3. Compute it in code and say on the stage where it comes from ("where f″ = 0"), or drop it.

Note: the kit now prints `NUMBER` warnings for numbers it cannot trace to the article, its code output, or a scene variable. Clear them, or tell me why a number is right.
