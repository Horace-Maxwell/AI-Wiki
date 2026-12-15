# Batch 40 round 1 (check findings)

Where this file gives wording, use it exactly.

## domain-adaptation
1. reweighting: card rows "[0,0]: 9/50 → 41/50" and "Const best: 0 → 1" appear (yellow) already in step 0. Reveal and highlight both in step 1, whose caption says the winner flips.
2. Add a legend to both figures, and keep one colour per meaning across them (source, weighted, World 1, World 2).
3. Step 2 caption and the "Bayes stays fixed" bar: restore the article's condition: en "under the same classification loss, where the conditionals agree, the pointwise Bayes rule is unchanged"; zh 在相同分类损失下、条件分布一致时，逐点贝叶斯规则不变.
4. Step 3: use the article's sentence: "Reweighting can still matter for a restricted model family, regularization, finite data or evaluation." (zh: 对受限模型族、正则化、有限数据或评估，重加权仍可能有影响。)
5. two-worlds step 3: "labeled target checks" → "additional assumptions or target information" (zh 额外假设或目标域信息).
6. zh intuition: delete the added 只 in "并只使用…" and "只有目标输入".

## pac-learning
1. exact-failure figure: zoom the y axis to 0–0.25 so 0.0576, 0.0404, 0.0498 and the δ line separate; move the "δ=1/20" label off the curve.
2. en row "PAC bound: m=15" → "Sufficient bound: m=15".
3. zh step 1: use "（只是充分界，并未声称最优）".
4. bad-interval step 3: the caption cites (1 − q)ᵐ ≤ exp(−mε); put that inequality on stage and highlight it in step 3.
5. Row "Fail = (7/10)^m" → "Fail = (7/10)ᵐ".
6. Add a legend: blue = negatives, teal = positives.
7. Restore the bold on the key term in the intuition (en and zh).

## vc-dimension
1. planar step 2: "…proving VC = 3" overclaims from one case. Use "…the convex-quadrilateral case; with the convex-hull case this gives VC = 3" (zh 这是凸四边形情形；加上凸包情形才得到 VC = 3).
2. growth step 2: drop "rows 0, 5, 1, 2" (that output is not on stage).
3. zh row: remove the added "(1,1)" so it matches en.
4. zh bar: delete 碰巧.
5. en intuition: restore "successful" ("one successful optimization run") and the bold on "shattering".

## artificial-neuron
1. XOR step 1: the example boundary y = 2x passes through (0,0). Shift it so it passes through no data point.
2. XOR step 3 and zh row "多层非线性才能表示 XOR": use the article's claim only: en "Stacking units changes the available functions"; zh 堆叠单元会改变可表示的函数.
3. XOR step 2: drop the crossing-at-(0.5, 0.5) argument (not in the article).
4. forward step 0: hide "δ=−0.125" until step 1.
5. zh step 1: name the error factor and the slope factor, as en does.
6. zh bar: "一条超平面" → "一个超平面".
