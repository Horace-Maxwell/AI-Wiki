# Batches 40/42 round 2–3 (re-check findings)

Where this file gives wording, use it exactly. softmax is ready to ship; don't touch it.

## vc-dimension (real error)
1. planar S2 has the labels backwards. Under x + y − 1 ≥ 0, (0,0) is label 0 (red) and (2,0), (0,2) are label 1 (teal). Compute each point's label from the rule in scenes.py and colour from that; then make S3 (diag1/diag2, p3) consistent.

## sigmoid-tanh
1. shapes S3 en: "(off-plot, z = ±40)" exactly (drop ", 20").
2. bce S4 en: "keeps a strong signal on the wrong side (z = −40) for this output logit; hidden sigmoids can still shrink gradients upstream".
3. Shapes figcaption en: "bounding the input derivative magnitude of an L-layer … chain by 4^(−L)".
4. bce card header "far tails (off-plot)": reveal it in S2.

## relu
1. relu-stuck S4 en: start with "At b = 0 the derivative jumps; for this target and slope…".

## gelu-silu
1. random-gate: separate the x tick "−5" and y tick "0" at the corner.

## domain-adaptation
1. reweighting bar text: "Same loss & conditionals ⇒ Bayes rule unchanged" (fits with margin).
2. reweighting S3: highlight card row "Same η=(1/10, 9/10)" (the caption names the conditionals).

## pac-learning
1. Write ≈ before 0.0576, 0.0404 and 0.0132 everywhere (captions S1 and S3, card rows, alt, figcaption; en and zh).
2. bad-interval: keep bar 3 blue until S3, where the caption names it critical.

## artificial-neuron
1. Forward figcaption: "≈ 0.679" and "≈ 0.0515" (en and zh).
2. XOR en bar: "One thresholded sigmoid unit only cuts by a hyperplane".

# Batch 44 round 1 (check findings)

## binary-cross-entropy
1. weighted-optimum-shift step 3: the threshold claim (1/2 ↔ 1/(c+1)) is not on stage. Add a threshold row computed from the code, or cut the clause.
2. Intuition en: "evaluation quantity" (not "evaluation metric"). zh: restore 也可以是…评测量 and 强烈惩罚.
3. One colour per meaning across both figures (purple is c = 3 in figure 1 but sums/loss in figure 2). Align card r3: en "shared-intercept gradient sum = 0" to match zh 共享截距梯度 = 0.

## mean-squared-error
1. Legend: "c = 2 (lower MAE)" / "c = 2（MAE 更低）" (not "MAE min").
2. Show the c = 4 curve and its legend entry in step 2, not step 1.
3. Step 2 caption: "accepts two small errors to shrink one large miss" (zh 接受两个小误差来缩小一个大偏差).
4. Gradients step 1: drop "larger residual gives twice the pull" / 拉力翻倍, or state it as plain arithmetic on the shown numbers.
5. One colour per meaning across figures (teal is c = 4 in figure 1 but g > 0 in figure 2).

## initialization
1. Intuition: restore "avoiding such symmetry traps"; drop the added "distinct", "exact copies" and zh 完全一样.
2. symmetry step 1 zh: add the missing parenthetical (vⱼ = 0 阻断隐藏层梯度，残差相互抵消). Step 4 en: "not a theorem that every zero-initialized model fails".
3. Step 3: add the article's "or that random initialization must outperform a structured one" (zh 或随机初始化必然优于结构化初始化).
4. unequal-outgoing step 4: "units stay copies only if whole (w, b, v) triples match" (zh 只有整组 (w, b, v) 完全相同时单元才保持为副本); zh "差 3 倍" → "是 3 倍".
5. Reveal the legend entries "matched"/"different" in the steps that name them; write "≈0.495→≈0.341".

## xavier-initialization
1. forward-backward: reveal the dashed y = 1 line, the "mean" legend entry and axis label in step 3 (which names them); use separate colours for v/std/bound and the mean bar.
2. Alt and figcaption: use the same symbols (nᵢₙ, m_f) in both.
3. zh final banner: remove the added 不等宽时各自不为 1 (en lacks it).
