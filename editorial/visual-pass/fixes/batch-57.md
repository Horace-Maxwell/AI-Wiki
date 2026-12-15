# Batches 39/41/43 round 3–4 (re-check findings)

robust-regression is ready to ship; don't touch it. General rule again: every legend entry appears in the step whose caption introduces its item, not in step 1.

## forward-pass
1. batch-shapes: reveal the Z / H / O legend entries with their matrices; row-wise: reveal "single-row concat" in step 2.
2. Card "b₁=(0,1,0), b₂=(0.5,−0.5)": build it from B1 and B2 in the code.

## backpropagation
1. chain-rule: "reverse grad" in step 2, "omitted" in step 3. tangent: "tangent" in step 2, "w ± ε" in step 3.

## gradient-checking
1. coordinate: "wrong" in step 2, "kink" in step 3; name the category x-axis "check" / 检查项.

## loss-functions
1. stable-bce: reveal the |∂ℓ/∂z| legend with the gradient curve (step 2); masked: reveal "unmasked mean" in step 3.
2. stable-bce card: row "bce(1000,1) = 0" in the loss colour (blue) or neutral; row r5 neutral (red has no legend entry).

## activation-functions
1. second-moment: name the category x-axis "quantity" / 统计量.

## imbalanced-learning
1. prevalence card rows: "(≈ 44.4%)" and "(≈ 93.8%)" in en and zh.

# Batch 47 round 1 (check findings)

General: the four intuition rewrites are almost word for word the original. Make them genuinely plainer (short sentences, everyday words), keeping every fact, link and hedge.

## early-stopping
1. Reveal epochs 3–4 of both curves only in the step that names them.
2. Don't use red for validation loss/target/stop point (red = errors); pick another hue.
3. ridge: add a legend entry for the dashed training-target line (θ = 2).
4. ridge card: give "t=3: 37/32, t=4: 175/128" a margin; write (3/4)ᵗ.
5. ridge step 4 en: restore "between early stopping and one scalar L2 penalty".
6. Legend: "train loss" (not broken subscripts).
7. zh title: 早停 (the article's term).
8. Place the figure that quotes 6561/32768 after the code output that prints it.

## batch-normalization (one factual slip)
1. Move the Jacobian figure after the "Actual output" block (its numbers come from the code).
2. Jacobian step 3: drop the ε clause (the article makes the ε point about training) or give it its own step.
3. "Corner entries are 0" is wrong; say "entries (0,2) and (2,0) are 0".
4. Rename so card "x₀=(1,2,3)" (channel-0 column) and matrix header "x0" (row 0) can't be confused.
5. Off-diagonal cells: non-red; legend "nonzero off-diagonal".
6. "unbiased ×3/2" → "×m/(m−1) = 3/2".
7. Step-4 caption and bar text must say the same thing.
8. One colour per meaning across both figures (blue is diagonal in one, training in the other).

## layer-normalization (one real dropped hedge)
1. feature-slice step 3 en: add "(if the batch axis is not reduced)" — zh keeps it.
2. Step-4 caption and stage must match (causal mixing vs affine-count bar).
3. Only show values the article states or its code prints (≈1.155, v/(v+ε) = 2/3, the joint zε values); compute or drop.
4. State ε = 1/3 on the card and captions where used, or use the article's default ε.
5. Label and caption agree (≈1.155).
6. Parity: "tok 0" ↔ 位置 0; legend "x & x+10" ↔ zh must name both.
7. One colour per meaning across figures.

## group-normalization
1. Per-channel affine bars: non-red.
2. Affine step 3 en: restore "general" ("a general LayerNorm(C, S) has 2CS"); caption and figcaption: restore "This also assumes the same ε and variance convention" (zh 还假设 ε 与方差约定相同).
3. Highlight "1 sample only" in step 4 (its caption), not step 3.
4. groups takeaway touches its border; shorten.
5. Drop "preserving the ordering across all four channels" (not in the article).
6. Place the figure with G = 1 values and ≈ −0.45 after the code output that prints them.
7. Affine step 4 caption and bar text must match.

# Batch 45 round 2 (re-check findings)

General: red only for errors. Ticks at the plot edge must not touch the card border.

## he-initialization
1. discrete-zero-atom-audit step 2: keep bars b-1 and b-2 grey until step 3.
2. "Z > 0 active": non-red colour.
3. second-moment step 4 en: add "automatically" (zh 自动); make the caption also name the "not zero-mean" takeaway.

## vanishing-gradients
1. same-norm step 4: highlight row "norm bound: 2¹⁰ = 1024".
2. Keep the "10" and "20" x ticks clear of the card border.
3. Shrinking path and w = 2: non-red.

## exploding-gradients
1. shared step 1: show only g; move the "L≈328.42" row to step 2.
2. transient: keep the "12" x tick clear of the card border.

## gradient-clipping
1. ball: coordinate/box clipping in a non-red colour.
2. clipping-order: x-axis title names the categories (e.g. "quantity" / 量); put the category labels below the axis line.
