# Batch 32 round 1

Claude already fixed these; keep the edits exactly:
- kernel-trick intuition: "may be too restrictive", "If a model's…" / 如果模型的…; centering title "raw, centered & self-centering".
- kernel-ridge zh card labels: λ=1，含截距 / 求和: / 平均:; legend zh 重复点 K_c=0.
- support-vector-regression: step 4 "says nothing by itself about new-data error"; banner "Boundary point may have β = 0; …" / 边界点的 β 可为 0；…; zh card labels; the step-1 caption (slope in parentheses, true minus signs).
- one-class-svm: step 4 "at an optimum, not future fault or alert rates" (zh 故障或警报的比例); zh step 2 "（2 个支持向量）"; banner "Boundary ⇏ support vector; …" / 边界点未必是支持向量.

## kernel-trick
1. psd scene: the 3-point "det = −31/50" (step 3, r4 and figcaption) is not in the article. Drop it.
2. psd step 2: the caption names S's entries (9/10, 0, unit diagonal), but the stage shows only "2×2 minors ≥ 0". Show the matrix entries.

## kernel-ridge
1. summed-vs-averaged step 3: the captions show a literal "K_c". Use K꜀ or a subscript, as the figcaption does.
2. Fit step 2 cites ‖w‖² = 2/3, which is not on the stage. Add it to the card.

## support-vector-regression
1. Tube scene: the C=2 lower tube line (hi-d) starts below the x-axis and crosses the "0" tick. Clip it to the plot, or extend the y-range.
2. Step 2's "2x −1/2" needs a space after the minus.
3. Build the "gap = 0" in both card headers from the model. Label the dual card "C=1/4: …".

## one-class-svm
1. In ν step 3 zh, change "（inside）" to "（内部）".
2. Hand-typed numbers in scenes.py: "(4/3)x − 8/3", "1/4 ≤ ν=3/8", "sup: 1/2", "(1/4)", "α = (1, 0, 0)" and the trailing "0, 0". Take them all from the model.
3. Replace the cryptic labels "bnd", "sup", 外 and 支 with readable words.
