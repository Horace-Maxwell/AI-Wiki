# Batch 23 leftovers and batch 25, round 1

Claude already fixed these; keep the edits exactly as they are:
- bias-variance intuition (en and zh) restores three things: the teaching-experiment disclaimer, the definitions of bias and variance, and "Neither is the error of one particular prediction". The Deep Learning citation is back on that paragraph. Scene: "do not automatically share it", "These lines", 测试/训练.
- regularization: the intuition is the article's original. Your rewrite added claims the article doesn't make ("weaker coordinates", "without matching any single L2 penalty" in general, "cancels huge opposing coefficients"), so leave the intuition alone. Scene: hᵢ/(hᵢ+λ) wording, "Early stopping ≈ shrinkage; here no single λ matches", "This curve".
- linear-regression: "not automatically the causal effect"; the bar reads "never raise train SSE; test error can rise".
- ridge-regression: zh bar matches en.
- gaussian-processes bt2: "Not simultaneous; no coverage guarantee if misspecified".
- machine-learning title: "Fit, predict separately, handle shift".
- bayesian-decision-theory: en step 4 adds "not general EVSI".

## Batch 23 leftovers
1. bayesian-decision-theory:
   - Step 4: derive the zero-one threshold from a zero-one loss table, e.g. decision(..., [[0,1],[1,0]]), not from the inspect/block tie.
   - Risk scene, step 1: highlight the p-blk dot, which the caption names.
   - Info scene, step 1: highlight the Ship bar (2).
2. machine-learning:
   - Step 1: highlight b-0 (baseline 5).
   - Step 4: highlight bt2 (the reused-data 0).
3. supervised-learning:
   - Format the label "2.5 (y=1) missed", 'p-te-3', the step-3 caption "reading 2.5 has label 1" and bt2 "4 invented" from test, the misclassified point and len(test).
   - Split scene (en): move the legend so it clears the "error rate" y-label.

## bias-variance
1. The tradeoff-curve scene has no curve labels, and step 1 turns both bias and variance yellow. Label the four curves, and highlight only what each caption names.

## regularization
1. The λ values 1 and 4 in the captions are hand-typed. Format them from computed values.

## linear-regression
1. interpolation-vs-extrapolation, step 3: en drops "or a large number of observations", which zh keeps. Restore it in en.
2. The card labels "Line tr / Line ho" and 直线训/留 are cryptic. Spell out "train" and "held-out" (训练/留出).
3. The alt text has "-1"; use "−1". Format the job tuples and the "x=4" in captions from computed values.

## ridge-regression
1. duplication-halves-effective-penalty: card row r4 is yellow by default. Make it grey unless a caption names it.
2. redundant-features-and-ridge-optimum: w₁ and w₂ use different scales (76.9 vs 56.9 px per unit), so the norm ball is an ellipse and the ray doesn't look perpendicular. Use equal scales.
3. Spell out "2c/1c" as "2 cols / 1 col".
4. Format "λ=2", "λ/2 = 1" and "w₁+w₂=2" from computed values.

## maximum-entropy / variational-inference (minor)
1. VI zh legend: the swatch gaps differ. Make them even.
2. mcmc detailed-balance step 4: the caption starts with "noise around the wrong target", but those bars turn red. Use yellow for what the caption names.
