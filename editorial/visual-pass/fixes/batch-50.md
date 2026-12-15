# Batch 41 round 1 (check findings)

Where this file gives wording, use it exactly.

## perceptron
1. scenes.py hard-codes "sep: True", "≤ 2", "(3, 1, 1, 1)" and "4 updates". Compute all of them from the article's code (cert_scores exists but is unused).
2. xor step 4: "requires the algebraic sign contradiction" → "the algebraic contradiction supplies the proof" (zh 代数矛盾给出了证明).
3. en card header "Linear separation proof" → "Nonseparability proof" (matches zh 线性不可分证明).
4. AND step 1 names R² = 3 and step 3 names the scores (3,1,1,1); put both on stage in those steps.
5. Draw the θ boundary in purple (parameters), not blue.
6. Intuition: restore the bold on "perceptron learning rule" (zh too) and the words "eventually" / 不断.

## multilayer-perceptron
1. en intuition: restore the original sentence verbatim: "The name does not mean that each unit is trained with the classical perceptron update." Also restore "can" in "can first detect".
2. hidden-space scene: drop "cleanly" and the claim that (1/4,3/4) lands at (0,1/2) (not in the article, and that point lies on the line).
3. relu-xor: make the identity outputs visible and add a legend (teal vs red); move the "(1/4,3/4)" tick label clear of the card.
4. Reveal the rows "f(x)=|x₁−x₂|" and "Hand-set weights" only in the steps that name them.
5. hidden-space step 2 changes three things at once: split it, and keep the dashed separator off the "(0,0)&(1,1)" label.
6. Compute "W₁ = [[1, −1], [−1, 1]]", "4 + 2 + 2 + 1", "1/2" and "(0,1/2)" from the code, not by hand.

## universal-approximation
1. Step 3: "With m = 4 hinges" → "With m = 4 intervals" (zh 区间).
2. Label the x² curve (or add a legend).
3. Reveal "For x² only" and "Grid alone ≠ proof" in step 4, which names them; either name the takeaway "Separate approximation, optimization & statistics" in a caption or drop it.
4. Draw the m = 8 bar at its true height.
5. zh "缩 1/4" → "缩为 1/4".
6. zh takeaway: remove the added "中点达到" so it matches en.
7. Compute "m = 6", "1/100" and "2/m = 1" from the code.

## activation-functions
1. Restore the hedge: en "need not merely switch" (not "does not"); zh 激活函数不一定只是开关. Restore the bold on "preactivation".
2. Step 2 and figcaption: write ≈ before 0.841345 and 0.731059; remove "Exact"/"精确" from the card header.
3. Add a legend identifying ReLU, SiLU and GELU; separate the overlapping GELU and SiLU points at x = 1.
4. variance scene: reveal the "He init" row in step 4; add one bar per step.
5. Step 3 names GELU's slope 1.08 at x = 1; show it on stage or drop it.
