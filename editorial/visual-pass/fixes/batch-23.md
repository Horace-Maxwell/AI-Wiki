# Batch 23, round 1

Claude already fixed these; keep the edits:
- gaussian-processes:
  - "says little about" / 很少能说明 (the hedge is restored);
  - the grid is queried in chunks within the article's 64-input cap.
- bayesian-decision-theory:
  - step 4: "would instead use a 1/2 threshold under zero-one loss";
  - bt2: "Under stated assumptions gross EVSI ≥ 0; net can be < 0".
- machine-learning:
  - "That separation is central to machine learning" / 这是理解机器学习的一条重要线索 is restored in the intuition;
  - the bar reads "no guarantee for future data".
- supervised-learning:
  - "once" is dropped;
  - step 4: "Zero training error, yet test error 1/4";
  - en intuition: "need not be available" and "is part of the task definition" are restored.

## gaussian-processes
1. Format "ℓ ≈ 0.849" in step 1 from `length`.
2. Format the −2/3 label from m_noisy[1], not `−{m0_frac}`.
3. Variance scene, step 4 and bt2: zh says "nor guaranteed coverage under misspecification" and en doesn't. Keep that clause in both languages only if the article says it; otherwise drop it from zh.
4. Variance scene, step 1: also highlight bar b-0, which the caption names.

## bayesian-decision-theory
1. The thresholds 1/11, 1/20 and 1/2 are typed by hand. Derive them from the loss rows and confirm the ties with decision(). Format the title's "1/5" from p_def.
2. Risk scene, step 1: the caption cites p = 1/5, but the p marker only appears in step 2. Show it in step 1.
3. The dashed gross-value line grazes the Inspect "1/2" label. Move the label.

## machine-learning
1. Hand-typed: the title "2/3 … (b − 2)", the bar labels fit(2)/shift(2)/refit(6), and the step-1 pairs and differences. Format them all from computed values.
2. Step 2 says "predict leaves b at 2", but nothing on stage shows that until step 4. Show it in step 2.

## supervised-learning
1. Hand-typed: the title "x > 3" and the step-1 training pairs. The alt text uses hand-rounded 0.50/0.67; format those from computed values too.
2. Threshold scene, step 2: highlight the validation points.
