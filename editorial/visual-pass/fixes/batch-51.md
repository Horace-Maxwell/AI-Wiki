# Batch 39 round 2 (re-check findings)

Where this file gives wording, use it exactly.

## cost-sensitive-learning
1. double-counting, zh card row touches both borders: use "仅理想情况；需检查校准".

## multi-label-learning
1. hamming-subset: one label under each bar group, on one row, no staggering. Wording: en "Hamming loss ↓", "Subset accuracy ↑", "Micro-F1 ↑", "Macro-F1 ↑"; zh 汉明损失 ↓、子集准确率 ↑、微平均 F1 ↑、宏平均 F1 ↑. Legend: en "all-negative", zh 全负基线. Make room (smaller font or wider chart) rather than abbreviating.
2. marginal-vs-joint alt text (en and zh): remove the clause about the dropped step 0 ("Beta-smoothed training counts (3, 3, 1) … predicting [1, 1, 0]").
3. en card header: "↓ lower better · ↑ higher better" must fit inside the card; shorten to "↓ lower · ↑ higher is better" or widen the card.

## multi-task-learning
1. exact-risk: reveal the row "Mean MSE (not y_new)" in step 3 and add to the step-3 caption en "averaged over training noise, not a new y" / zh 对训练噪声取平均，不含新样本 y; keep it out of step 2.

## transfer-learning
1. finetune step 1, zh: add 使 w₁ 衰减、w₂ 增长 to match en "decaying w₁ while growing w₂".

# Batches 34/36/37/38 round 3–4 (re-check findings)

online-learning is ready to ship; don't touch it.

## active-learning
1. Noise-trap steps 3–4: the label is still too wide. Use exactly "3 (θ=4)" (zh 3 次（θ=4）).

## imbalanced-learning
1. zh axis title: use "ROC AUC / AP" with an ASCII slash and spaces, as in en.
2. pr-vs-roc: the bar label "19/20" touches the y-axis line; move it right.
3. pr-vs-roc step 1: reveal each tick label (Rec, Prec, AUC, AP) together with its bar, not before.

## manifold-learning
1. Square-cycle step 4, en takeaway: use "Splitting a tied block can change the subspace".
2. Card line: "reordered 1D d(0,2)=0" → "reordered d(0,2)=0".

## umap
1. Cross-entropy strip: put "−2.25" at ep-0 and "+2.29" at ep-5 (the end points they name), not on the middle points.

## robust-regression
1. Leverage scene, zh card line: "杠杆Hub: 99997/10000" → "Huber: 99997/10000".
