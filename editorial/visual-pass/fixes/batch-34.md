# Batches 25 and 27, round 4 (highlights only)

Claude has already made these changes. Keep them exactly as they are:
- The x-axis titles "class k", "model setting" and "data split" are now hidden; the tick labels already name the categories.
- generalized-linear-models zh: 使 J 下降.
- linear-discriminant-analysis zh title: 先验与岭项.
- supervised-learning zh: 优于常数基线.
- bias-variance zh alt: 预知真值最优.

Do not change any wording. Fix only these highlight and layout items:
1. multinomial-logistic: bt2 ("Renormalizing sigmoids ≠ joint categorical likelihood") appears in step 3 of softmax-vs-one-vs-rest. Show it in step 4.
2. generalized-linear-models: in poisson step 2, make r3 ("rates: 2, 3/h") yellow.
3. quadratic-discriminant:
   - In step 4 of the circular scene, the caption says B wins even at (0, 0). Make q0 yellow.
   - In distance-vs-volume, the x-axis title "score component at (1, 0)" reads as a second line of the middle tick. Move it about 10px lower.
4. bias-variance, tradeoff scene:
   - Step 3: make p1-te and r3 yellow (test 3/2).
   - Step 4: make po-tr yellow (train 5/6).
5. ridge-regression: in redundant step 3, the dashed L₂ circle is clipped at the frame, which draws straight dashed edges. Draw only the first-quadrant arc.
6. bayesian-decision-theory: posterior step 1 cites "shipping (2)" at p = 1/5, but the ship line leaves the plot near p ≈ 0.13. Add an off-chart label such as "ship: 2 ↑".
