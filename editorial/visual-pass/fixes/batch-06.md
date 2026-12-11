# Batch 6: fixes from the independent check

General: an intuition rewrite must be clearly plainer than the original. Use shorter sentences, everyday words, and a concrete picture first. Swapping a few words is not enough, and merging two sentences into one longer one makes it less plain.

## partial-derivatives
1. gradient-steepest-descent, final step: add the takeaway "the gradient gives the first-order change; the 0.0016 gap is second-order" (zh to match).
2. Same step: the zh text must also give the change "−0.1". Use U+2212 in en, not "-0.1".
3. Step 2: drop "of norm √10 ≈ 3.16"; the norm is not shown until step 3.
4. Step 3 en: "The unit vector u = −∇f/‖∇f‖, opposite ∇f, gives the steepest…".
5. partials-not-enough step 3: write "(away from the origin)".
6. Redo the intuition rewrite in both languages so that it is clearly plainer, keeping every fact.

## chain-rule
1. two-stage-multiply step 3: make node `nu` yellow.
2. Step 4: move the clause "dropping the inner 2 gives 27" to the figcaption, so the step makes one point.
3. Intuition: split the merged sentence and drop "stage by stage". Make the zh text plainer too.

## limits-continuity
1. The kit now prints exact tick labels (0.995, 1.000, 1.005); nothing for you to do here.
2. Move `δ = 1/300` clear of the dashed ε line.
3. gap-vs-jump: make the sample dots r=3 so the hole stays visible.
4. en figcaption: "keeps x² for every x in the strip inside the ε-band".
5. Redo the intuition rewrite in both languages so that it is clearly plainer.

## derivatives
1. secant-to-tangent: the plot is too narrow to show anything. Widen it, or add a magnified inset at the tangent point, so that the secants and the 0.01 gap are visible.
2. Step 4: make the 3.21 vs 3.2 difference visible (a red bracket or an inset).
3. central-diff-traps: label the sample points "h = 0.001 (not to scale)".
4. en alt: replace "floating-point underflow" with "rounding (the step is below float64 resolution)".
5. Step 3 zh: write 割线斜率趋于切线斜率 f'(4) = 2. Add "(error 0.01)" to the en figcaption to match zh.
6. Redo the intuition rewrite in both languages so that it is clearly plainer.
