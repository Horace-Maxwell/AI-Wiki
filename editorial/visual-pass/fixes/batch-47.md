# Batch 38 round 2 (re-check findings)

Where this file gives wording, use it exactly. learning-to-rank is ready to ship; don't touch it.

## online-learning
1. Pre-update scene, zh: the x labels "第1轮有效" and "第2轮有效" touch. Shorten them to "第1轮" / "第2轮".
2. The "R2 valid" tick label already shows in step 1, before its bar. Reveal it in step 2, together with the bar (en and zh).

## active-learning
1. Noise-trap steps 3–4, en and zh: the "3 queries (θ=4)" label crosses the blue "random" bar. Centre it over the 1-flip bar (x ≈ 189).

## imbalanced-learning
1. pr-vs-roc, zh: the tick "全负准确率" collides with the y-axis "0". Shorten it to "全负".
2. Axis title: use exactly "ROC AUC / AP" in en and zh, as batch-45 said (drop "& rules" / "与规则").
3. Prevalence step 4, en: the takeaway fills its box and touches both borders. Use "Same (FPR, TPR), very different precision" (zh keep its meaning, shorten if it also touches).

# Batches 34/36/37 round 3 (re-check findings)

local-outlier-factor is ready to ship; don't touch it.

## manifold-learning
1. Square-cycle takeaway, zh: "…可能改变保留子空间与点对距离" adds a claim the en lacks. Use "…可能改变保留子空间" (drop 与点对距离).
2. Step 4, zh: use exactly "切开并列特征值块，可能在相同 strain 下产生不同的两两距离".

## umap
1. Fuzzy-union scene, step 4: "no global norm" is yellow again but the caption is about stages 1 and 2. Dim it in step 4.
2. Cross-entropy scene, step 3: the 1D points are recoloured into two groups without the caption saying so. Add to the step-3 caption: en "the layout splits into two groups", zh "布局分成两组".

## robust-regression
1. Leverage scene: "ψ bounded, aᵢ is not" is yellow in step 3 (caption doesn't mention it) and grey in step 4 (caption says exactly this). Dim it in step 3 and highlight it in step 4.
