# Batch 24 round 2 and batch 26 round 1

Claude already fixed these; keep the edits exactly:
- empirical-risk step 4: "so absolute risk ≤ 0.20 only when R(h*) = 0" (zh likewise).
- generalization: bt1 "Size-20 IID draw from P misses ornate …%"; bt2 "Fixed conditionals only; no new groups or in-group shifts".
- lasso intuition: "exactly at zero", "invented example"; scene: elastic net "can remove" the degeneracy.
- elastic-net intuition: "can tie for best", "still set coefficients to zero" (zh 把系数压到零).
- polynomial-regression: intuition zh 可能, en "can describe it"; title 外推飙升; alt "rises"; "helps the arithmetic".
- logistic-regression card: "MLE 估计 w".

## Batch 24 round 2
1. semi-supervised-learning: derive unit_exact and short_exact from f_unit / f_short (Fraction(v).limit_denominator(100) plus an assert); they feed lu-3, ls-3, bt1 and the step 2–4 captions.
2. empirical-risk: the zh figcaption and zh alt still say none/high-only/from-middle/all; make them match the zh stage (全 0/仅高档/中高档/全 1). Uniform step 1: stroke the named curve yellow.
3. unsupervised-learning: nonidentifiable steps 4–5: the dashed box10 right edge (x≈290) runs through the "5/12" label; widen the box or move the label. Step 3: replace "Status is fitted" / 状态为 fitted with plain words ("All 3 mixtures fit and tie…").
4. generalization: derive q_Q = 50.0 and F(19, 20) from Q's and P's ornate mass.

## lasso
1. duplicate-columns: λ=1, J=5/2 and the (2,0) start come from a dataset the article never states. Put the data in the step 1 caption, or drop the J values.
2. Lasso path step 2: the caption says w₂ is clipped at λ = 1/4; highlight that point.
3. duplicate-columns step 3: the l1-q2 / l1-q4 stubs appear but no caption names them; name them or show them later.
4. Placement: move the first figure after the "In the opening example… λ_max" paragraph.

## elastic-net
1. KKT scene step 3 says "29 sweeps" but the yellow dot is sweep 10 on a 0–10 axis. Mark it "s=10" or say the axis is cut off.
2. Placement: the KKT figure after the "The predictions happen to match… one-sweep result" paragraph.

## polynomial-regression
1. Extrapolation step 2: the caption names degree 1 at 4.60; make the d1 curve and its card line yellow.

## logistic-regression
1. Separation step 3: say the L2 curve is "on the separated pair".
