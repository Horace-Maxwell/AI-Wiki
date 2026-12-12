# Batch 30 round 2

Claude already fixed these; keep the edits exactly:
- bagging zh step 4 drops 也无法创造缺失信息 (now matches en).
- adaboost zh step 2: 分错 x=2.
- gradient-boosting step 4: "does not mutate or truncate" / 不会修改或截断.
- xgboost: regularized-stump-rounds now sits after the "The next rounds recompute…" paragraph.

## Items
1. adaboost: in exp-loss-vs-zero-one-mistakes, step 1 zh leaves out the five-point dataset tuple that en lists. Add it.
2. gradient-boosting:
   - In train-vs-validation-prefix-curve, step 2 already draws the whole validation line. Reveal it only up to stage 2 in step 2, and the rest in step 3.
   - The card row "(7/8, 25/8)" needs a label: "pred t=2:" / "预测 t=2:".
   - Build the "−(9/8)" in the title and step 1 from sum_h2/(2n).
