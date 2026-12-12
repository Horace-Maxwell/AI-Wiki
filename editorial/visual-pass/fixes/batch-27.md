# Batch 27 round 1

Claude already fixed these; keep the edits exactly:
- multinomial-logistic: intuition-en is the article's original. The rewrite added claims (three or more classes, explicit weight decay), dropped the chapter sentence and the CS229 attribution, and changed the setting. Leave both intuition files alone.
- generalized-linear-models: the gradient shows as printed (0.0); 降到最低; "The Poisson likelihood accepts y = 0".
- linear-discriminant-analysis: the ridge alt text now has the computed 0.545 vs 0.455; step 4 reads "not a measured result from a sorting system".
- quadratic-discriminant: "prior B 8/9".

## multinomial-logistic
1. softmax-vs-one-vs-rest step 4: the stage never shows the claim "shifting all logits by the same constant leaves softmax unchanged", and nothing is yellow. Drop the clause and highlight bt2.
2. The zh legend "softmax 概率" runs into the red swatch. Shorten the label or move lg2.
3. three-class-fit-and-origin, final frame: the probability vector is split into green and purple, so class 0's value appears in class 1's colour. Use one neutral colour.

## generalized-linear-models
1. poisson-exposure-offset step 3: the caption names counts 4 and 6, but only 6 is highlighted. Highlight pt-1 as well.
2. Placement: put the Poisson figure after the "An observation period is a known offset" paragraph, in en and zh.

## linear-discriminant-analysis
1. shared-covariance-and-prior-shift: A's points (0,−1) and (2,1) sit exactly under B's points. Offset them, or use hollow markers.
2. lda-priors-ridge-and-fisher step 4: nothing is yellow. Highlight bt1 and bt2.
3. The en tick "B=0.8 (γ=0)" and zh "B先验 0.8" don't match; add γ=0 to zh.

## quadratic-discriminant
1. distance-vs-volume-term: "−0.125" touches the A bar, the "−0.50" total overlaps the B total bar, and "−1.51" sits on the x-axis line. Move the labels.
2. circular-boundary-and-prior-vanishing: the (2,0) marker sits on the circle (r* ≈ 1.923). Make it readable, e.g. a small offset label saying it lies just outside.
