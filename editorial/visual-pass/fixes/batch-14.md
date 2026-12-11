# Batch 14, round 1

Claude already fixed these; keep the edits:
- bernoulli-binomial caption: the means add without independence;
- categorical-multinomial: the "unless … meaningful order or distance" hedge and zh 相互牵连的计数;
- gaussian: peak 0.199 in the captions and alt, and zh 仍可表示.

The general rule applies to all four topics: format every number on stage from the article's computed values, never type it by hand.

## bernoulli-binomial
1. Format "masses 81, 108, 54, 12, 1", "9/100, 82/100, 9/100", "0.50 to 0.18" and "Var 0.18 vs 0.50" from mass, pb_mass and the two variances.
2. Placement: put dp-update after the first "limitations" paragraph, which explains the Poisson-binomial idea (en and zh).
3. Card r1 in the sequence scene stays yellow in every later step. Reset its colour after step 2.

## categorical-multinomial
1. Placement: put negative-count-covariance after the covariance-matrix paragraph that follows "For the router, n=3…" (en and zh).
2. Format "prob 1/4", "(1/2, 1/3, 1/6)" and "(1/2)²(1/3)" from p_cnt and p.
3. r1 ("X₁ + X₂ + X₃ = 3") stays yellow to the end. Reset it.

## gaussian
1. The logpdf card: zh shows "σ=2: peak 0.199". Translate it (峰值).
2. Format "μ=10, σ=2 (σ²=4)", "N(10, 2²)" and "Z = (X−10)/2" from the article's values. The zh bar's "0.6827/0.9545" has no en counterpart: make both bars say the same.
3. "exp(−801) underflows to 0" is not in the article. Keep it only if the article's code shows it; otherwise say "underflows to 0" without the number.

## exponential-poisson
1. counts-and-wait-bridge: "Poisson(μ = 1)" sits 12 px above "P(N=k)" and overlaps it, and "Exp(λ = 2/min)" and "P(T>t)" are just as tight. Raise the headers or drop the y-labels.
2. Format "F_T(0.5) = 0.632", "0.5" and "λ = 2" from cdf_half, duration and rate.
3. Step 4 names the complement 0.6321, but nothing on the plot marks it. Mark it. The k=0 bar turning teal is not mentioned in any caption: mention it or keep its colour.
4. Mark the memoryless conditional (T > 1, then 1.5) on the curve.
5. Card unit: "min", not "m".
