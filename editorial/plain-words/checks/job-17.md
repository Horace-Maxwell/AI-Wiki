- proximal-methods: "smooth loss", "proximal cleanup", "soft thresholding", "L1" unexplained → downhill step then snapping small values to zero
- constrained-optimization: weight triples, "clipping and rescaling", "ad-hoc" → splitting a budget three ways
- numerical-stability: "10 to the -16", "rewriting keeps x intact near" garbled → a tiny number lost next to 1
- floating-point: "movable exponent", "binary64" unexplained
- conditioning: two equations with x = b1 and 0.000001 y = b2, Chinese "1 百万分之一" wrong → one direct reading and one reading times 1000000
- log-sum-exp: "powers of e", "log scores", "-1 and 0" unexplained → two huge scores and the shift told step by step
- finite-differences: "black-box functions", "x cubed", "step h" → cube volume with a checked sum
- fourier-transform: "flat offset", "total energy 28", "cycle" unexplained → three layers in an 8-reading signal
- differential-equations: "explicit Euler stays stable only if step under 1" → cooling-style drain with step sizes
- monte-carlo-integration: "integral", "u squared", "standard error" → area under a curve by random points
- probability-axioms: like did not show the rules; red-or-blue sums confusing → spinner with three colours
- conditional-probability: "100 machines include..." unclear about what 100 covers; "denominator" → counts in words
- independence: like about "X plus Y even" unreadable; "marginals", "correlation" → two coin flips and a "match" light
- bayes-theorem: "base rates" and counts without "of 10000" → 100 faulty, 9900 fine, checked
- random-variables: "cache", "density curve" in text; "combining cache and compute" garbled → delivery waits
- expectation-variance: "variance 9 ... misses a 5-minute deadline" mixed two ideas; "dependent variables" → two bus-like jobs
- covariance-correlation: number pairs and "uncorrelated or opposite" errors → three days of height pairs
- bernoulli-binomial: "Sequence 1, 1, 0, 0" → requests that fail
- categorical-multinomial: "router", "3 different orders... count chance" garbled; "categories compete" → requests sent to three places
- gaussian: "spread table controls width and tilt" unclear; "68% and 95% rules" → heights under a bell curve
Checked 20 topics, changed 20. AI check, not a human review.

## Last pass
- log-sum-exp: zh 把“e 乘这么多次方”说错了 → 算 e 的这么多次方
- bernoulli-binomial: "any 2 failing" (reads as at least 2) → exactly 2
Read 20 topics, corrected 2. AI check, not a human review.
