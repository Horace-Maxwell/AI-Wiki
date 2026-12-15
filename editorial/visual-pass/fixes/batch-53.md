# Batch 41 round 2 (re-check findings)

Where this file gives wording, use it exactly.

## perceptron
1. Don't print raw Python booleans: "(sep: True)" / "(separated = False)" → en "separated" / "not separated" (zh 已分离 / 未分离).

## multilayer-perceptron
1. en figcaption in placement.json still says "cleanly separates"; drop "cleanly".
2. scenes.py: read W1 and W2 from the article's xor_network (or assert they equal it) so "4 + 2 + 2 + 1" is computed, not typed.
3. hidden-space: move the "(0,0)&(1,1)" label off the x-axis line (left of the origin, inside the plot).
4. relu-xor: the legend says teal = ReLU output but the (1/4,3/4) bar is purple and zero bars grey. Make the colours and legend agree.

## universal-approximation
1. en takeaway: use "Analytic proof puts x²'s maxima at midpoints; arbitrary nets need more" (matches zh and the article).
2. chords step 4: 1/(4m²) is the error bound, not a size bound: en "error bound", zh 误差界. (The article's size bound is m > 1/(2√ε).)
3. Compute slope_jump_2 from the code (no hand-typed F(2, 2)).

## activation-functions
1. Separate the GELU and SiLU dots at x = 1 (taller plot or small horizontal offset).
2. Curves rise above the plot area: use ylim (−0.4, 2.3) or end xlim at 1.8.
3. Step 5 caption: add the article's conditions: en "with zero-mean independent weights, symmetric preactivations and zero biases"; zh 在权重零均值且独立、预激活对称、偏置为零时.

# Batch 43 round 1 (check findings)

## forward-pass
1. Intuition: restore "a tiny scalar reference therefore belong near the start of debugging" (en); zh "调试开始阶段" (not 调试最前面).
2. batch-shapes: show "O needs no labels" in step 4 (where O is computed), not step 3; draw O in teal, not red.
3. Step 5: align en and zh: en "check the cached Z and H first"; zh 应先核对缓存的 Z 与 H.
4. row-wise step 4: use "…check row equality and permutation; they do not apply blindly…" (no "catch subtle broadcasting bugs"); show the permutation on stage or drop it from the caption.

## backpropagation
1. Alt and figcaption (en and zh): "≈ −0.200249" (computed), not the typed −0.200248.
2. Label the w±ε dots "ε enlarged for visibility" (zh ε 已放大以便观察).
3. Clip the tangent line at the x-axis.
4. Chain-rule step 4: draw "(2u+3)x" in teal; red means "omitted" in the legend.
5. zh intuition: "比如，一次预测可能会…" (restore the hedge).
6. en intuition: "a small increase" (not "a small nudge").

## gradient-checking
1. Step-size step 4: "…not a proof for every function and dtype" (zh 也不能证明对每个函数和数据类型都成立).
2. coordinate step 4: "test smooth points or explicitly account for the convention" (drop "Always…" and anything about randomness not shown).
3. Figcaption: "A check at a ReLU kink returns 0.5 vs a common convention's 0, which does not by itself prove a bug." (zh 在 ReLU 折点处数值检查给出 0.5，常见约定给 0，这本身不能证明有错误。)
4. Add a legend entry for the blue "num y" bar.
5. zh: "不可微点 ≠ 代码错误".
6. Placement: put the step-size scene after the "Try a range of perturbations… dtype." paragraph; put the coordinate scene right after the code block.
7. zh intuition: "学习率较小时" (not 只要学习率够小).

## loss-functions
1. stable-bce step 1: delete "grows linearly for negative z".
2. Step 2: place the highlighted z = 0.7 point on the gradient curve (at |σ−1|), not the loss curve.
3. Step 4 / figcaption: drop "smooth" and the clipping description (not shown, not in the article).
4. zh axis: "logit z" (not 逻辑值 z).
5. Separate the "−4" x-tick and "0" y-tick at the corner.
6. masked scene: draw bars to scale (no 5 px minimum) and give the bars their own legend (they are reductions, not valid/padded).
7. Placement: masked scene right after the code block, before the O(n) paragraph.
8. Intuition: en "differ" (not "very different"); zh 分别约为 (not 差别很大).

# Batches 37/38/39 round 3–5 (re-check findings)

multi-task-learning, transfer-learning, active-learning, manifold-learning and umap are ready to ship; don't touch them.

## cost-sensitive-learning
1. double-counting en banner: "Don't apply the 9:1 weights and 9:1 threshold twice" (fits with margin).
2. en card row "Ideal only; check calibration": give it a comfortable margin (wider card or smaller font).

## multi-label-learning
1. hamming-subset: space the four bar groups evenly so "Hamming loss ↓" and "Subset accuracy ↑" don't nearly touch.
2. Step 2: keep the "Subset ↑" row highlighted (the caption names subset accuracy 1/4).

## imbalanced-learning
1. pr-vs-roc: reveal the x-axis title "ROC AUC / AP" only in step 3 (or use a neutral title from step 1).
2. Write "≈ 0.96" and "≈ 0.58" (rounded values).
3. zh tick: 全负准确率 (to match en "Acc₀").

## robust-regression
1. leverage: write "≈ 10.00" on both bar labels.
2. zh ticks "杠杆OLS" / "杠杆Hub": stagger or shorten so they don't nearly touch.
3. Reveal the row "ψ bounded, aᵢ is not" only in step 4.
4. en card row "Lev Huber: 99997/10000": more margin.
5. huber-score zh steps 3–4: move the label "平区间 [−9,9]" off the blue G curve.
