# Batches 40/44/46 round 2–4 (re-check findings)

epochs-steps, dropout, sigmoid-tanh, pac-learning, mean-squared-error and xavier-initialization are ready to ship; don't touch them.

## weight-decay
1. en x-axis ticks run together. Use two-line labels or "P=I", "decoupled", "coupled" with enough spacing.
2. zh takeaway: 预条件只缩放耦合 L2，不作用于解耦衰减 (not 放大).

## domain-adaptation
1. reweighting: reveal the "weighted" legend entry in S2 (with the purple bars) and the [0,1] tick in S3 (where h(x)=x is named).
2. two-target: World 1 in teal (#7ee787 is not in the palette).

## minibatches
1. reshuffling: the "rem" bar, its legend entry and the rows "rem a=1: g = −3/2" / "Not fresh-uniform" in a non-red colour (the caption says reshuffling is not invalid).
2. replacement S3 en: "scales Var by 2/3".

## initialization
1. symmetry S3 en: "Different units drop from ≈ 0.385 to ≈ 0.023 with w₁ ≠ w₂; …" (match zh).

# Batch 48 round 1 (check findings)

General for all four: (a) the intuition rewrites are barely plainer than the original — rewrite them in genuinely plainer words, keeping every fact, link and hedge; (b) take every number and vector from the article's namespace (ns), never typed by hand; (c) name every category axis; (d) caption and bar text must say the same thing.

## residual-connections
1. Drop "L₀ ≈ 1.516" (step 3 and row r5); not in the article or its output.
2. Trajectory step 1 legend: "b=1 (fixed)"; add "learned" in step 2.
3. Step 4 bar: use the article's sentence that this does not prove a universal advantage.
4. Move the trajectory figure after the code output (or after "For a fairer comparison…").
5. Alt text: fractions only (drop ≈ 0.266, ≈ 0.00026).
6. projection-merge-shapes: axis "coordinate" / 坐标.
7. x_in, branch, proj, η = 1/17, x = (2, −1): from ns.

## skip-connections
1. twenty-block step 2 en: drop "(log₁₀ ≈ 3.52)".
2. Step 4: keep the article's sentence verbatim (drop the added "showing that skip chains can grow or shrink").
3. zh bar: drop 指数; bar and caption must match.
4. two-block: bar and step-4 caption must match.
5. Alt: "0.000000954" (no caret), drop the log₁₀ values.
6. Card and caption use one value (3325.257 or ≈ 3325.26, not both).
7. Path chart axis: "path" / 路径.
8. "1, 2, 3, 6", "1, −1, 3, −3", "3/2", "a=0: 1": format from p_pos, p_can and d_*.

## parameter-sharing
1. zh card: "不是软件故障" (drop 或求导).
2. conflicting step 3 zh: 抵消 (drop 恰好).
3. "prediction is 4", "= 4.5", "η = 1/20", "Avg copies ≠ 7/5", "(1,−1)", "−1 + 1 = 0": from the code.
4. Name the start/copies/tied axis.
5. Card: "target = 1" (not "y=1").

## embedding-layers
1. table-update step 3: "under this particular plain-SGD rule" (drop "no decay or momentum").
2. scatter step 3: "ID 0's position is excluded from the loss" (not "padding row 0").
3. scatter step 2: drop "at position 1 with residual (1, 0)" or show it as computed arithmetic.
4. Row text on the card in grey/white (teal/blue are the gradient-coordinate colours).
5. Move the "r3" label off its dot.
6. Name the r0–r3 axis.
7. table, ids, targets, "(0, −2)", "÷3", "K = 3", "r0=(0,0)…", "4×2": from ns.
