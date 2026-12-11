# Batch 15, round 1

Claude already fixed these; keep the edits:
- beta-dirichlet: negative covariance is now stated for a Dirichlet, not as a consequence of the sum-to-one constraint; "to 11/101 of its value"; α₀ in the title.
- law-large-numbers: "hold under", not "require"; the step-1 bound is described as capped at 1.
- central-limit-theorem: zh step 2 now names the same ratio as en.
- concentration-inequalities: the ladder caption says union bound for selection and sequential bounds for peeking.
- X̄_n is now M_n everywhere: combining marks render misplaced. The kit now warns about combining marks, and about raw "_" in titles, since titles are drawn as plain text.

## beta-dirichlet
1. beta-shapes: "area = 11/16" sits on the Beta(0.5,0.5) curve. Lower it to about y = 0.3. "Beta(1,1)" overlaps the purple and blue curves; move it to about x = 0.6, above the line.

## law-large-numbers
1. The exact-tail bar label "0.12" is the 0.125 bound rounded down. Show 0.125, formatted from the value.
2. "0.0057" touches "0.12" at n = 200. Move it left or above.

## central-limit-theorem
1. clt-sqrt-n-scaling, left panel: the normal curves are approximations. Label the panel "≈ N(0, 1/n), illustrative" (zh 示意).
2. The "Φ(z)" y-label nearly touches the "Rescaled Zₙ" header.

## concentration-inequalities
1. The crossover plot clips both bounds at 0.55, which draws a false flat stretch in the Hoeffding curve for ε < 0.18. Use a y range of 0–1 and clip at 1 as the article does, or start ε at 0.18.
2. The "0.012" label overlaps "0.055" at ε = 0.3. Put the exact-tail labels to the left of their points.
3. Ladder zh: only the Hoeffding row says 上界. Make the rows consistent.
4. Placement: put the crossover figure after "For ε=1/5, Chebyshev is 0.3125…" (en and zh).
