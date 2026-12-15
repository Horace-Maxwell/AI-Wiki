# Batch 39 round 1 (check findings)

Where this file gives wording, use it exactly.

## cost-sensitive-learning
1. action-risks step 0: the caption says "at p = 1/5, flagging (4/5) beats passing (9/5)" but nothing is drawn at p = 1/5. Draw the two points at p = 1/5 (from the article's code).
2. Card header: use "pass 0,9 · flag 1,0 · review 3/10" (zh 放行 0,9 · 标记 1,0 · 复核 3/10).
3. double-counting step 3: restore the article's condition: en "If a threshold is selected empirically, tune it on validation data"; zh 若阈值通过经验选定，应在验证数据上调整.
4. Card "Ideal only; check cal" → "Ideal only; check calibration"; zh "仅在理想情况成立；需检查校准".
5. Final frame: the "th 1/10" label sits right above "1/20" and reads as one label. Move it onto the dashed threshold line.
6. zh intuition: restore 预测目标 (not 预测结果), and drop "高达" (the original has no emphasis there).

## multi-label-learning
1. hamming-subset step 2, en and zh: "(0/0 → 0)" and the card row "0/0 → 0 (explicit)" are wrong for this example (no label is 0/0 here). Use en "the 0/0 → 0 convention is not triggered here"; zh "这里不会触发 0/0 → 0 约定".
2. Add a legend: blue = fitted [1,1,0], red = all-negative. Mark which metrics are lower-is-better (Hamming loss) vs higher-is-better. Write the tick labels out: Hamming loss, Subset accuracy, Micro-F1, Macro-F1 (zh 汉明损失、子集准确率、微平均 F1、宏平均 F1).
3. marginal-vs-joint: the unlabeled dashed 0.5 line applies to marginals, not to these joint probabilities. Remove it.
4. Step 0 uses the training fit, which the article introduces only after this figure, and a 3-label example in a 2-label chart. Drop step 0.
5. The en intuition is barely plainer than the original. Make it plainer (shorter sentences, everyday words), keeping every fact and hedge.

## multi-task-learning
1. The article defines Δ = θ₁ − θ₂, so the means (0, 4) give Δ = −4. Use "|Δ| = 0 vs |Δ| = 4" in the title and step-2 caption (en and zh).
2. soft-coupling step 1 en: "shrinks the difference by 1/3" → "scales the difference by 1/3".
3. Step 2 names the Hessian eigenvalues but they are not on stage. Show them (computed from the code) or drop them from the caption.
4. exact-risk step 2 highlights "Mean MSE (not y_new)", which no caption mentions. Dim it, and make the zh label readable: 平均 MSE（不含新样本噪声）.
5. en intuition: restore "possible" ("ignores possible similarity").

## transfer-learning
1. finetune trajectory: the point labels "(0,0)" and "(1,0)" sit on the x-axis line. Move them up.
2. Captions: write "2^(−t)" (or "1/2ᵗ"), not "2⁻ᵗ", whose superscript minus is nearly invisible.
