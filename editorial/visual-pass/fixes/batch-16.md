# Batch 16, round 1

The intuition rewrites and placements passed. Fix these scene items.

## likelihood
1. sequence-vs-count, step 4: the bar says ∫L dp = 1/20, but both curves are on stage and the count curve integrates to 1/5. Write ∫p³(1−p) dp = 1/20 (formatted from the computed value) and highlight c-seq in this step.
2. uniform-support-boundary, step 4: d-open is drawn over the closed dot d-eq, so the attained point disappears. Offset the open circle, or draw it in a small inset.
3. "1.5625 is approached from above" is ambiguous, since L rises toward 1.5625. Write "approached as θ ↓ 0.8 but never attained" (zh to match).
4. The bar text "L > 1 is valid for densities" appears in no caption. Add it to the step-4 caption or drop it from the bar.

## maximum-likelihood
1. bernoulli step 4: d2-open hides the d2 dot and the right panel's "1" y-tick label. Offset the circle.
2. gaussian-mle-vs-grid-ties: "argmax is a set: ties, bias, or empty" treats bias as a property of the argmax set. Write "Argmax can tie or be empty; MLE variance 14/3 is biased low" (numbers formatted from the code; zh to match).
3. Step 4 leaves out the article's condition. Write "with μ = 2 and v → 0", or "setting μ to the common value".
4. Format 'L(p): h=3, n=4', '[2,2]' and 'Gaussian [1, 2, 6]' from h_obs and g_data.

## map-estimation
1. gaussian-shrinkage, step 3: the n=10 MAP dot sits at a hard-coded density of 0.50, which is on no curve. Drop the dot and keep the vertical marker.
2. Step 4 adds a contrast ("not 1") that the article never states. Remove it.
3. beta-map-mean-mle, step 2: the MLE dot sits on the posterior curve, but no likelihood curve is drawn. Say it is marked at its posterior density, or drop the dot.
4. Parity: the zh step-3 caption says 唯一 but en does not. Add "unique" to en, if the article says so.

## conjugate-priors
1. dirichlet, step 1: the caption names all three means, but only two bars are yellow. Highlight all three.
2. Step 4 mentions a "window count" mistake that the stage never shows. Show the wrong rate, or cut the clause.
3. beta-sequential-vs-batch: "+(1,1)" and "+(2,0)" overlap the box edges, and the tuple order (successes, failures) is never labelled. Fix both.
4. Step 4 drops the article's condition. Write "fixed p and conditionally independent trials" (zh to match).
