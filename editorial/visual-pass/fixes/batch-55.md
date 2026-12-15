# Batch 43 round 2 (re-check findings)

Where this file gives wording, use it exactly.

## forward-pass
1. row-wise: the permutation [2,0,1] is hand-typed. Compute it in scenes.py (from a seeded permutation or a fixed list asserted against the article's check), or drop the specific order and say "permuting rows".

## backpropagation (one real error)
1. chain-rule en card: "Sum at u: (2u+3)x" is wrong. Use "Sum at w: (2u+3)x".
2. Step 3: draw node b in yellow (being added), not red (red = omitted).
3. Give the label "∂L/∂a = 1 → 2u" clear space from the "reverse grad" legend entry.
4. tangent, en: move "ε enlarged for visibility" off the L(w) curve.

## gradient-checking
1. step-size: colour the small-h side of the U curve red and add a legend entry "rounding error" (zh 舍入误差); keep blue for "O(h²) truncation".
2. coordinate, zh: tick "ReLU 零点" → "ReLU 0" (clear of the card).

## loss-functions
1. stable-bce: the z = 0.7 point, label and card row use purple with no legend entry; use the gradient curve's colour.
2. Step 1 zh: include the formula max(z,0) − yz + ln(1 + e^(−|z|)) as en does.
3. masked: make the card rows neutral (white/grey); teal and red are the bar-legend colours.

# Batch 45 round 1 (check findings)

General for all four: reveal each legend entry in the step whose caption names it, not in step 1.

## he-initialization (one real error)
1. second-moment-vs-variance bar, en: wrong formula label. Use "He sets weight variance v = 2/(n(1+a²)); ReLU output is not zero-mean" (zh 何恺明初始化设权重方差 v = 2/(n(1+a²))；ReLU 输出均值不为零).
2. One colour per meaning: separate E[H], a = 1/4 and the Z = 0 atom (now all purple), and Var(H) vs weight variance v (now both teal).
3. discrete step 1: highlight the three probability bars too.
4. Intuition en: restore "explicitly separates" and "But the response now has positive mean" (drop the added "Because the output is nonnegative").

## vanishing-gradients
1. same-norm step 1 zh: drop 精确.
2. same-norm step 2: drop "largest singular direction" (not in the article).
3. centered step 2 zh: "即便每层都居中".
4. Intuition zh: "可能很小" (not 可能非常小).

## exploding-gradients
1. transient: point pt8 (on the q curve) and row "q = 1/4194304" in purple, the q colour.
2. shared bar en: "can overshoot without any NaN".
3. Step 1 zh: add the formula dL/dw = T·w^(2T−1), as en has.
4. Intuition zh: restore "常与深度或时间距离有关". en: drop "at once".

## gradient-clipping
1. clipping-order step 4: drop row r5 and its clause (overflow example and "exact norm 1" go beyond the article).
2. ball bar: "box & separate clip do not keep direction here" (add "here"; zh 这里).
3. clipping-order en bar text touches its border; shorten.
4. Intuition en and zh: "defines a norm" (zh 一种范数), not "that norm".

# Batches 39/41 round 3 (re-check findings)

perceptron, multilayer-perceptron, universal-approximation, cost-sensitive-learning and multi-label-learning are ready to ship; don't touch them.

## activation-functions
1. Alt text en and zh: the plotted range is now x from −2.5 to 1.8 (update both).
2. Step 5: zh adds 不保证收敛; add ", not a convergence guarantee" to en so they match.

## imbalanced-learning
1. Figcaptions and alt (en and zh): "≈ 0.9642", "≈ 0.5789", "≈ 93.8%", "≈ 13.3%".

## robust-regression
1. zh card row: "杠杆 Hub: 99997/10000" (keep 杠杆 to match en "Lev Huber").
