# Batch 31 round 2 (numbers only)

Claude already fixed these; keep the edits exactly:
- stacking step 4 uses {oof_mse}.
- svm card r4 now reads "witness rows (1, 0)" / 见证行 (1, 0), built from hard_inf.

Change no wording. Only build these hand-typed numbers from the code:
1. catboost:
   - line 89, "Δ = 0 (3/4) … Δ = 1/4";
   - line 199, "1, 1/2, 2/3, 1/2";
   - line 209, residuals "(1, −1, 1/2, −2/3)" and "2, 1/2, 5/6".
   Build them from res / res_flip and the round-2 outputs. Use true minus signs (−).
2. svm: card r5 "w=2, b=−3". Build it from the free-intercept fit.

## linear-regression (highlights only, no wording)
1. In ols-fit, the bar "Aᵀr = 0 proves global optimality with no noise model" first appears in step 4, but step 4's caption is about extrapolation. Reveal bar and bt in step 3, whose caption states it.
2. In ols-fit, "b=0, w=3/2" shows at step 1, before the fit. Reveal it with the fit.
3. In interpolation step 1, make ho-pt yellow (the caption names (4, 5)). In step 3, make r2 ("Line held-out: 1") yellow.
