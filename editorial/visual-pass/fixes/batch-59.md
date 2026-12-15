# Batches 45/47 round 2–3 (re-check findings)

Where this file gives wording, use it exactly. he-initialization and vanishing-gradients are ready to ship; don't touch them.

## early-stopping
1. ridge: orange is "val target 1"; give the t = 3–4 iterate points (overshoot) their own colour or neutral grey.

## batch-normalization
1. Jacobian step 4: "eval: rows independent" (drop "diagonal only"), or drop the row.

## layer-normalization (one real hedge from the plainer rewrite)
1. Intuition en: "Both can be written as LayerNorm calls" (not "Both fit the same LayerNorm call").
2. feature-slice step 4 zh: "若跨时间归约且切片同时含过去与未来，就会混合二者".
3. offset bar en: "not an invertible rescaling of arbitrary inputs".
4. zh legend: add (ε>0) to "缩放 2x".

## group-normalization (one real hedge from the plainer rewrite)
1. Intuition en: "while a training batch may hold only that one image".

## exploding-gradients
1. shared: red only for the overshoot; the other raw-gradient bars in a non-error hue.

## gradient-clipping
1. clipping-order en bar: "Clip-then-average generally differs from average-then-clip".

# Batch 49 round 1 (check findings)

General: make the intuition genuinely plainer while keeping every fact, link and hedge.

## receptive-fields
1. binomial step 4, figcaption and bar: "In these chains, connected inputs do not contribute equally"; "cancellation" (drop "exact").
2. The cancellation bars are unreadable at height 1 on a 0–20 axis; give them their own panel or axis.
3. strided-boundary step 1: en and zh say the same thing (either both list the derivatives 1,2,1,1 or neither); zh bar drops 采样位置 unless en has it.

## convolution (one factual error)
1. correlate2d step 4, eq-line2 and bar (en and zh): the sign flip holds only for this antisymmetric kernel. Use "here, flipping [1, −1] gives [2, 5] instead of [−2, −5]" / 这里翻转 [1, −1] 得到 [2, 5] 而不是 [−2, −5].
2. zh legend keeps k=3; zh label shows the formula "k_eff = 2(3−1)+1 = 5" like en.
3. Draw grid cells as squares.
4. "padded length 9" and "offsets 0, 2, 4": compute them in the code or drop them.

## pooling
1. zh step 4 and bar: 可能改变输出 (the article says "can flip").
2. zh: 规则, not 政策.
3. Split step 3 so each step makes one change (negative max, then the shift).
4. "divides 6": compute it or drop it.

## rnn
1. Bar: "Resetting may still run without a shape error, but drops context."
2. Bar en and zh: add "provided the parameters and all relevant state remain unchanged".
3. Labels: h[0], not h0 (h0 is the initial state).
4. Highlight row r2 in step 2, not step 1.
5. One meaning for blue across both figures.
6. zh labels: "t2 传递" / "t2 重置".
7. Move chunk-carry-and-readout to right after the code output.
8. zh intuition: 重置 (not 清零).
