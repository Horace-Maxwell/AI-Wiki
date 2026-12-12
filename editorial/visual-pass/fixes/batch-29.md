# Batch 28 round 1

Claude already fixed these; keep the edits exactly:
- naive-bayes: "smoothing cannot automatically fix wrong dependence"; bar "smoothing won’t auto-fix it".
- knn: "an exact formula for a random Euclidean kNN ball"; zh 随机欧氏 kNN 球的精确公式.
- nearest-centroid: step 3 "A mean minimizes within-class squared reconstruction error; that does not prove the fewest classification mistakes."; bar "not misclassifications".
- decision-trees: zh intuition 选出 (no 自动); gini en "at a given complexity".

## naive-bayes
1. smoothed: the en axis says "novel" while the card says "None: 10/21". Use one name ("unknown") in both places, en and zh.

## knn
1. unit-cube step 0 shows the axes, the dashed ℓ=1 line, the curve and the card all at once, and no caption mentions the dashed line. Add "dashed line = ℓ=1", or reveal the line in its own step.

## nearest-centroid
1. Row 0 writes the 1-D data as "outer(−2,2) & inner(−1,1)", which reads like 2-D points. Use {−2, 2} and {−1, 1}. The zh title mixes in "(same-center)"; translate it.
2. centroids step 2 makes two changes at once (the scaling flip and the (3,1) tie). Split it into two steps. The scaled query turns green, which is not B's red; use B's colour.
3. zh card "4.04 vs 0.16": use 对.

## decision-trees
1. threshold step 2 changes three facts at once; split it. Step 3, "Equal gains keep the first threshold", highlights nothing; highlight the two 0.167 bars.
2. zh step 0 is missing en's "leave one mixed child".
3. The zh card drops "(×)".
