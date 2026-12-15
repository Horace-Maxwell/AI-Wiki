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
