# Batches 10 and 14: last round (highlights and layout only)

Claude already fixed the wording; keep these edits:
- constrained-optimization: figcaption "in the objective ½‖x − a‖²";
- numerical-stability: step 1 says "below 10⁻⁸";
- floating-point: "fsum reduces error";
- categorical-multinomial: "it vanishes if";
- gaussian: no "wider"; title "logs avoid underflow";
- bernoulli-binomial: "one sixth".

## numerical-stability
1. forward-vs-backward-error: make tol-t yellow in step 2, where the caption names 5×10⁻¹⁶. In step 4, ax-yl should be the only yellow element.

## floating-point
1. binary64-spacing-and-ties: mid-l, mid-d, mid-t, snap and snap-t start yellow and are never reset. Make them yellow only in the step that names the tie, and grey them in step 4.
2. nonassociative-addition: the arrows la1, la2 and ra1 fill the 14 px gaps exactly, so they touch the boxes. Shorten them by 3 px at each end.

## bernoulli-binomial
1. dp-update step 3: the caption names the variance going from 0.50 to 0.18. Make r2 and r4 yellow too.
2. sequence-vs-count step 1: the caption names the masses, but nothing is yellow. Highlight the bars.
3. Format "Bin(2, 1/2)", "average 1/2" and "2 indep. trials" from the article's values.

## categorical-multinomial
1. negative-count-covariance: the x-axis title "service" / 服务类别 sits right under the "calc" tick. Lower it or drop it.
2. Format "2!1!0!" from counts_ex.

## gaussian
1. standardize step 1: the caption cites the peak ≈ 0.199, but nothing on stage labels it. Add a small peak label, highlighted in that step.

## exponential-poisson
1. Format "(F_T = 0.5)" and "e⁻¹" from the article's values where possible.
