# Batch 17, round 1

The interpretations passed: confidence intervals are described as the procedure's coverage, credible intervals as posterior probability, and p-values as a tail probability under H₀.

Claude already fixed these; keep the edits:
- posterior-predictive: the bar says "can overshoot" / 可能含额外概率;
- confidence-intervals: the zh bars say 区间随计数 K 变化 and 近似 Wilson 区间可能高于或低于名义 95%.

The general rules apply: format every number on stage from computed values, and write sets as {0, 1, 2}, not [0, 1, 2].

## posterior-predictive
1. betabinom-vs-plugin-pmf: add a legend for blue = plug-in and teal = predictive.
2. Format "(3,10,18,21,14)/66", "K=4" and zh "4 次" from the computed values. Card r4 "7/33 vs 0.153" mixes a fraction and a decimal: use "7/33 vs 625/4096".

## confidence-intervals
1. wilson-vs-wald-boundary, step 4: the k=3 lower end (0.052) sits about 1 px from the p=0.05 line, and it is yellow like the intervals that cover p. Colour it red and label "0.052 > 0.05" at that end.
2. Change "Wald k=0: [0,0] (misses 0.36)" to "… P(K=0)=0.36".
3. Write "k ∈ {0, 1, 2}" (step-3 caption, bottom bar, wilson-actual-coverage step 2).
4. wilson-actual-coverage: the bars start at 0.88, so bar length is not proportional to coverage. Use dots or lollipops, or mark the axis break.

## credible-intervals
1. Format "9/10", "2⁻⁶⁰", "60 steps" and "3 successes and 1 failure" from target_mass, steps and the data.
2. beta42-equal-tail-interval, step 4 names P(θ>1/2|D)=13/16. Shade θ>1/2 under the curve in that step.
3. Write "q(0.05)", not "q₀.05".

## hypothesis-testing
1. exact-binomial-pvalues, step 4: the two-sided p uses both tails. Highlight bars 10–12 as well as X≤2.
2. The tail bars are 1.5–9 px tall. Add a bracket or label over each tail.
3. Derive "X ≤ 2" and "At 9 wins" / 赢 9 次 from n_trials and x_obs.
4. type1-error-vs-power step 1: write "k ∈ {10, 11, 12}" (en and zh).
5. Card "H₀: p = 0.5" sits next to p-values. Write "H₀: win prob = 1/2".
6. Placement: put type1-error-vs-power right after the code block, not after the cost paragraph (en and zh).
