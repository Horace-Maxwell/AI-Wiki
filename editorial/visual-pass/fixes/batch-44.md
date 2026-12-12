# Batch 37 round 1

Claude has already fixed these; keep the edits exactly:
- survival-analysis:
  - The alt text and figcaption now give the censored-as-failure RMST as 10/3, which is what the scene computes. 19/6 was wrong.
  - The final bar now reads "Censoring as failure drops this curve to 0 at t = 5" / 把删失当故障，这条曲线在 t = 5 跌到 0.
- pca zh figcaption: 移到原点周围.

Use the exact wording below. Keep every other caption as it is.

## local-outlier-factor
1. The tie step caption and label say "keeps both neighbors (1, 2)" / "Ties k=1: (1, 2)". These are row indices; write the values: "neighbors 1 and −1".
2. The duplicates label "k=2 finite (finite)" is garbled. Use "k=2 finite (changes model)".
3. Step 4: "Even ordinary group centers score 4/3 > 1" becomes "Group centers 1 and 22 also score 4/3 > 1" (zh: 组中心 1 与 22 的得分也是 4/3 > 1). Compute the values.
4. zh figcaption: change 密度相差两倍 to 密度只有一半.
5. The bar label "7/8, 4/3" drops a score. Use "7/8, 4/3, 7/8", computed.
6. Placement: the density/LOF figure sits after the refit paragraph. Move it to right after the record-60 trace paragraph, in en and zh.

## robust-regression
1. The Huber flat-interval step names the interval [−9, 9], but the β axis only runs from −2 to 4. Widen the axis, or add an inset that shows the interval.
2. Step 2 cites OLS "104/5 to 10004/5", but neither number is on the stage. Add a label with both, computed.
3. Placement: move the breakpoint-search figure after the "Collect those rational breakpoints" paragraph, in en and zh.

## quantile-regression
1. The labels show "y=1x". Format a slope of 1 as "y=x".
2. Step 1 en: "ignoring how far (4, 10) rises" becomes "not pulled up by (4, 10)", which matches the zh.
3. Step 4: "two valid solvers can return different lines (such as y = 0 vs y = 1)" is not in the article. Replace it with "the returned line is one chosen representative of the optimal set" (zh: 返回的直线只是最优解集中的一个代表).
4. zh: replace 全凸包 with 最优解集.

## survival-analysis
1. In Kaplan–Meier step 3, the caption names the shaded area. Make the area yellow for that step only. Reset the median dot to its normal colour. Don't turn the t=4 row red unless the caption explains why.
2. Kaplan–Meier step 4: add "under independent censoring" (zh 在独立删失假设下), the article's assumption.
