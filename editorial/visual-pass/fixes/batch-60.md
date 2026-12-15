# Batch 50 round 1 (check findings)

bidirectional-rnn still needs intuition-en.md and intuition-zh.md. General: the en rewrites are barely plainer; keep every fact, link and hedge.

## bptt
1. full-vs-cut step 1: reveal "states & loss unchanged" in step 2. Caption: "Full BPTT gives dw…, dh₀…" / 完整 BPTT 得到… (dh₀ = wδ₁ is not a three-step sum).
2. Delete the added "only" / 仅因 (card and en figcaption).
3. Alt: drop the states and the loss 53/96, or show them.
4. Full BPTT needs its own colour (blue is "future term"); totals white.
5. adjoint step 1: caption the states and loss, or drop them.
6. zh intuition: 独立的可学习权重.

## lstm
1. cell-vs-hidden: h values of rows t2 and t3 appear and highlight in step 3, not step 2. Row text white.
2. Format "log 3", "3/4", "27/64", "(3/4)²⁰" and step counts from biases and f_val.
3. retention-decay: move the "20" tick clear of the card.
4. retention figcaption: add "gates here do not depend on the previous state" / 本例门不依赖前态.
5. zh legend: add dcₜ/dc₀. zh figcaption 1: 使可见 h 较小，约为….

## gru
1. Reset scene step 4 and bar: add "In this example" / 本例中 (with U = identity both orders agree).
2. Jacobian card: diag(1−z), and "here D_z = 0" / 本例 D_z = 0. Step 4 and bar: scope to "here" / 本例.
3. Jacobian step 3 en: "differentiating the reset-after order".
4. Ticks: "new h[0]", "new h[1]"; "pre₀"/"pre₁" through bi() (2 LAYOUT warnings).
5. scenes.py: remove the numpy fallback; compute h = (1, 2) and (2, 1).
6. Intuition en: restore "an old state", "a recurrent matrix multiplication", "defines". zh: restore 使用 and 改变.

# Batches 41–49, last small items (re-check at eb0d71b3)

Ready to ship, don't touch: skip-connections, early-stopping, batch-normalization, layer-normalization, group-normalization, exploding-gradients, convolution, pooling, rnn, forward-pass, backpropagation, gradient-checking, loss-functions.

- residual-connections: trajectory step 3 zh 终值损失约为 0.255001556.
- parameter-sharing: tied-vs-independent step 4 en bar: move "parameter;" to line 2.
- embedding-layers: scatter zh title (factual error): 重复 ID 1 与排除 ID 0 的位置时的各行梯度.
- gradient-clipping: clipping-order step 4 zh: 可能引入偏差.
- receptive-fields: binomial step 3 zh 潜在支持 [0,1,2]; qualify card row r4 in both languages; name the top x-axis from step 1.
- domain-adaptation: reweighting [0,1] row white; reveal the card in S2.
- weight-decay: keep ticks "coupled" and "20" clear of the card; move the rows "diff = ηλ(I − P)θ" and "Isolates decay (g = 0)" to S4.
- minibatches: draw the zero-variance "full" bar at zero height; compute "FPC … = 2/3".
- initialization: symmetry x-tick "40" clear of the card.
- activation-functions: non-red for "x=−2: both slope < 0" and Var(H).
- imbalanced-learning: Prec 4/9 non-red, BalAcc white, the π = 1/100 point non-red.
