# Batch 17 leftovers and batch 19, round 1

Claude already fixed these; keep the edits:
- permutation-tests: the title and figcaption now say "unequal group sizes". The (0) vs (1,3) example gives 2/3 under both conventions, so "asymmetric two-sided" was false.
- sampling-bias: the HT title is "HT here: zero bias, larger one-draw MSE", "in this design" is added, and the zh-only Census claim is gone.
- cross-entropy: the zh 非零下界 is gone, and the text says "overflow or underflow".
- central-limit-theorem: c-pt is purple in step 4.

The kit now warns about negative zero (−0). entropy shows it in several places: format with abs() or + 0.0.

## Batch 17 leftovers (layout)
1. concentration-inequalities crossover: the Chebyshev curve runs through "0.012" (y 176) and through "0.055" (300, 186). Put both labels in clear space above the curves, each with a short leader line to its own dot. "0.012" now reads as the blue dot's label.
2. posterior-predictive: the en legend text "Predictive" touches the top of the k=2 plug-in bar. Move the legend up about 8 px.
3. confidence-intervals, step 1: the "Wald k=0 …" label touches the x-axis and starts 78 px from its dot. Raise it to about y 170 and start it near x 70.
4. hypothesis-testing:
   - type1-error-vs-power: label the curves (H₀ and q = 3/4).
   - exact-binomial-pvalues: the "α = 0.05" card is yellow in every step. Make it grey.

## permutation-tests
1. Step 3: "counts 2/3 = 2/3" should read "counts 2 of 3: p = 2/3" (zh to match).
2. Step 2 zh: "只有 1/6 种分配" should read "6 种分配中只有 1 种".
3. Step 4 describes [2,2] vs [2], which the stage never shows. Add a mini panel or cut that clause.
4. Format "counts 1, 4, 1", "3 distinct sums", "tie at 0" and card "A=(4,5,6)…" from counts2, diffs3, a1 and b1.

## sampling-bias
1. HT step 2 names 10/3 and bias 0, but neither appears on stage, and the 16 bar stays yellow. Add an "E = 10/3" marker and reset the bar.
2. Format the title "(y = 0, 2, 8)" and "HT = y / (3π)" from vals and N.

## entropy
1. Negative zero, see above.
2. The en step 1 caption shows literal backticks "(`0`)". Remove them. The zh caption drops the 100..111 codewords; add them.
3. Parity: the en x labels read "0.9 / 0.1" but zh reads 常见/罕见; make them match and format the numbers from the values. The en title "Conditioning lowers entropy on average" lacks zh's "but specific conditions can raise it"; add that to en.
4. Surprisal:
   - Step 2 names the fixed 3 bits; highlight r1.
   - Step 3 mentions a point mass that is not drawn. Draw it, or cut the clause.
   - Step 4: the caption makes a prediction-correctness claim the stage doesn't show, and the bar's "dyadic p attains H exactly" is in no caption. Align them.

## cross-entropy
1. Placement: zero-support-and-shifted-logits sits between "This complete program…" and its code block. Anchor it after a paragraph that follows the code, or after the paragraph before "This complete program" (en and zh).
2. Format p=[1,0], q=[1,0] and p=[0,1] from the computed vectors.
