# Batch 46 round 1 (check findings)

Where this file gives wording, use it exactly. General: bar charts of categories must name their categories on the x axis (no "1/2/3" or "1:fetched 2:used" ticks).

## minibatches
1. Intuition en: "make array operations efficient" (not "keep").
2. Name the bar categories (no 1/2/3 ticks).
3. zh card: 全批量 / 放回 / 不放回 instead of "full", "WR", "WOR".
4. First figure alt text: "bars of gradient variance; the card lists expected loss" (zh 柱形显示梯度方差，卡片列出期望损失).
5. reshuffling legend: don't use the dimmed-context grey for the "step 1" chip.

## epochs-steps
1. Restore "actual" ("performs actual rational-valued updates") and zh 真正执行.
2. "weighted" line: use teal (#7ee787 is not in the palette).
3. "discards 4 examples" / "丢弃 4 条样本" (the counter is examples).
4. Drop "overweighting the 2-example tail" (step 2 caption and figcaption); the article only says the unweighted average matches when sizes are equal.
5. Drop "true" from "recovers the true union mean".
6. Name the x-axis groups (fetched, used).

## weight-decay
1. Draw coupled L2 in a non-error colour (the article says neither alone identifies a bug).
2. en takeaway touches its box; shorten (e.g. "Preconditioning scales coupled L2 only").
3. zh schedule card: "1 步: 49/50 = 0.98".
4. Name the x-axis categories (identity, decoupled, coupled); legend "diag(1,4)" not "P=(1,4)".

## dropout (one real dropped hedge)
1. Intuition: restore verbatim en "Its basic convention rescales outgoing weights for inference" and zh 基本约定是在推理时缩放输出权重.
2. ReLU figcaption: restore "generally" / 一般 ("expectation generally does not commute with a nonlinear layer"; zh 期望一般不能穿过非线性层).
3. en: "extra uncertainty" (not "extra spread").
4. One colour per meaning: negative predictions not red; expected losses/gradient not purple (parameter colour); teal not both mean and "ord loss".
5. en takeaway: "adds Var(ŷ)/2 to the half squared loss".

# Batches 40/42 round 3–4 (re-check findings)

vc-dimension, relu, gelu-silu and artificial-neuron are ready to ship; don't touch them. (zh 约 in place of ≈ in prose captions is fine.)

## sigmoid-tanh
1. bce S4 zh: add (z = −40) after 错侧.

## domain-adaptation
1. reweighting: reveal the card header "Weights w=(1/9, 9)" in S2.
2. two-target: reveal "World 1" / "World 2" legend entries in S2 and S3 (where named).
3. reweighting card rows: one neutral colour for both rows (blue and purple are legend colours).

## pac-learning
1. exact-failure en bar: "PAC bounds failure probability over samples" (fits with margin).
2. exact-failure alt: "m = 4 to 15" (the curves end at 15).
3. bad-interval: row "Fail = (7/10)ᵐ" in a neutral colour (teal = positives).

# Batch 44 round 2 (re-check findings)

binary-cross-entropy is ready to ship; don't touch it.

## mean-squared-error
1. gradients figure: rows "g≈1.33,1.33,−2.67" and "sum(g) = 0" in neutral grey (red/green are the g<0 / g>0 colours).

## initialization
1. symmetry step 3 en: "…does not show that every asymmetric start converges or that random initialization must outperform a structured one".
2. Placement: put the 40-step loss figure after "The zero case remains at loss 1/2…" and the unequal-v figure after "Matching only incoming weights is insufficient…" (en; same paragraphs in zh).

## xavier-initialization
1. One colour per meaning: teal is "mean" in forward-backward but "uniform draw" in uniform-sample; recolour one.
2. forward-backward: reveal the "forward"/"backward" legend entries and fwd/bwd tick labels in step 2.
