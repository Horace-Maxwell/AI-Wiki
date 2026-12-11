# Batch 9: fixes from the independent check

The check found a real data bug, which I have fixed. In newton-method, `rows[i]['x']` is the point *before* step i; the new point is `rows[i]['next_x']`. The scene showed x₁ = −4.00 where the true value is −0.65. Read the article's data structures carefully before you use them.

## gradient-descent
1. stability-boundary `c-div`: the third point (y₃ = −9.83) is clipped at −6. Widen the y range to ±10, or end the line at t = 2 with an off-scale arrow.
2. Step 3: "forcing slow progress along x" goes beyond the article. Write "so one shared rate is a compromise between the two directions" (zh to match).
3. step-size-overshoot step 2 and stability step 2: make the element the caption names yellow.

## newton-method
1. With the corrected x₁ = −0.65, label `l-t1` collides with the path and dot d-3. Move it.
2. flat-curvature step 3: write "backtracking checks the real objective before accepting a step". The article only says that damping "can help".
3. Intuition (en and zh): restore the fact "On a quadratic bowl … one exact step". In zh, write 就可能失准, not 就会失准.

## coordinate-descent
1. nonsmooth step 3 en: "coordinate-wise optimality no longer implies a joint minimum".
2. Put label `ld` next to its point `pd`.
3. cyclic step 3: split it into two steps (the stair-steps, then the takeaway bar).
4. Intuition: "useful progress" / 取得进展, not "steady progress". In zh, write 可能要解一个代价很高的方程组, keeping 可能.

## proximal-methods
1. Intuition: "encourages small weights to become exactly zero" / 会鼓励小系数变成精确零, not "pushes … all the way".
2. soft-thresholding `l-dz`: put it next to the flat segment and label it "|v| ≤ 1 → 0".
3. Step 1: highlight the element the caption names in yellow.
4. sparsity `bar-t`: write "→ approaches", not "→ exact optimum".
