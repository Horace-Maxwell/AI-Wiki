# Batch 42 round 1 (check findings)

Where this file gives wording, use it exactly.

## sigmoid-tanh
1. Dots at the wrong z: shapes S3 draws tail dots at z = ±4.5 while the caption names z = 20 and z = 40; bce-vs-mse draws dots at ±5 labelled ±40. Write "far tails (off-plot, z = ±40)" and drop those dots.
2. Write ≈ on rounded values: shapes S3 "tanh slope ≈ 1.70×10^(−17)"; bce S2 "BCE stays ≈ −1", card row r4 and the figcaption "keeps gradient ≈ −1".
3. bce bar text is wrong: use "BCE cancels σ′(z); MSE keeps it" (zh BCE 抵消 σ′(z)；MSE 保留它).
4. bce S4: after "keeps a strong signal" add "for this output logit; hidden sigmoids can still shrink gradients upstream" (zh 仅对这个输出 logit 成立；隐藏层的 sigmoid 仍可能让上游梯度变小).
5. shapes S4 zh: "去掉权重边界则不成立" → "去掉权重边界，就不能直接得到同样结论"; en use "derivative magnitude".
6. Parity: shapes S3 zh add 数值舍入为 1; bce S2 zh add 损失 0.5 对 40.

## relu
1. zh intuition: restore 可以 ("损失可以要求…").
2. relu-stuck S2: draw the leaky path only up to step 1; the zero-crossing and b = 1 appear in S3, which names them.
3. relu-stuck S4: use "for this target and slope, a smooth descent bound cannot be applied across that corner"; also say it "checks that the loss decreases at each step" (as zh already does).
4. relu-stuck S4: highlight the b = 0 line in yellow; add "here" to the bar text.
5. Move the step-0 dot off the "−1" tick label.

## gelu-silu
1. Intuition: restore the original fact "Negative inputs are partly retained" (not "Small negative inputs").
2. stationary-points S4: "is part of these activations, not a bug" → "can be part of these activations, not necessarily a coding error" (zh 可能是这些激活函数本身的性质，不一定是代码错误).
3. random-gate S2: drop "near x ≈ 2.70".
4. Write ≈ in en: stationary S2/S3 −0.170 and −0.278; random-gate S2 0.000473 and S3 variance 0.1335; figcaptions and alt "Var ≈ 0.1335"; random-gate figcaption "max ≈ 0.000473" (not "at most").
5. zh legend: keep "GELU 曲线" off the SiLU legend line.

## softmax
1. Temperature values (0.307, 0.506, 0.186) and (0.117, 0.867, 0.016) are not in the article. Compute them in scenes.py from the article's softmax function (no hand-typed numbers) and label them as worked examples.
2. Drop "without altering ranking" (figcaption) and "not rank" (bar); the article doesn't say it.
3. Write ≈ in en: shift S1 caption, temperature S2/S3, the 0.333 values, both figcaptions.
4. shift S3 zh: add 在真实类别上为负.
5. Card rows must not touch the card border; rename "log_sm[1]" so its index matches the 1-based class axis.
6. Move the shift scene after the theory section's cross-entropy paragraph.

# Batch 40 round 2 (re-check findings)

## domain-adaptation
1. reweighting: reveal the "Bayes unchanged" bar in step 2 (its caption), not step 3. en bar text: use the full condition "Same loss, same conditionals ⇒ pointwise Bayes unchanged".
2. two-worlds en bar touches its edges: use "Marginal alignment alone can't certify accuracy".
3. Use one colour per meaning across both figures (teal is h(x)=x in figure 1 but World 1 in figure 2); recolour World 1.

## pac-learning
1. exact-failure: keep the x tick "16" off the card border.
2. Alt text: the axis now shows m = 4 to 16; fix "m = 0 to 15" (en and zh).
3. bad-interval: add a legend entry for the red bar: "critical negative" (zh 关键负例).

## vc-dimension
1. planar: add a legend for the point colours (teal = label 1, red = label 0; zh 青色 = 1，红色 = 0).

## artificial-neuron
1. XOR step 3: drop the s(0,0)+s(1,1)=s(1,0)+s(0,1) argument (not in the article). Use the article's sentence: en "No choice of weights in this unit can implement XOR on two Boolean inputs."; zh 这个单元无论取什么权重，都无法在两个布尔输入上实现 XOR。
2. XOR en bar text touches its edges; shorten or widen.
3. forward: reveal the "three factors" bar only in a step whose caption names the three factors.
